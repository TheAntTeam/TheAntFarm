import logging
import math
import os
import re
import time
from datetime import datetime
from typing import Any, List, Optional, Tuple

import numpy as np
import scipy.interpolate as spi
from shapely.geometry import LineString

from .align_manager import AlignManager
from .commands_manager import CommandManager
from .config import default_config, merge_config
from .macros_manager import MacroError, Macros
from .path_types import ToolPath

logger = logging.getLogger(__name__)

# Decimals used when a G-code point is written back to a file (rewriting after
# an alignment or a bed levelling): 3 decimals is the 1 um resolution that GRBL
# and FluidNC work with, while new files are generated with GCoder.DIGITS.
POSITION_DIGITS = 3


class GCoder:
    """This class could be the parent class
    which will then be used to diversify the
    gcode based on the controller that will have to interpret it
    of course this will be based on The Ant
    so it will natively support the grbl mod that
    we use as firmware."""

    DIGITS = 4
    STEPS = 3
    CHANGE_TOOL_COMMAND = "M6"

    def __init__(self, tag, machining_type="gerber", parent=None, units="ms", mirror_type="x"):

        self.parent = parent
        self.tag = tag

        self.mill = True

        # units:
        # ms -> metric system
        # is -> imperial system
        # todo: check the functionalities of unit conversion

        self.units = units
        self.mirror_type = mirror_type
        self.macro = None
        self.user_cmd = None

        self.geom_list = []
        self.cfg = default_config("gcode", machining_type)
        if machining_type == "commander":
            self.macro = Macros(parent=self)
            self.macro.load_cfg(self.cfg)
            self.user_cmd = CommandManager(parent=self)
            self.user_cmd.load_cfg(self.cfg)

        self.type = machining_type
        self.path = None
        self.gcode = []

    def load_cfg(self, cfg):
        """Merge the configuration of the job on top of the defaults.

        A partial configuration (a job type that does not list every key, or a
        settings file with an empty value) cannot raise ``KeyError`` while the
        G-code is generated.
        """
        self.cfg = merge_config("gcode", self.type, cfg)
        if self.macro is not None:
            self.macro.load_cfg(self.cfg)
        if self.user_cmd is not None:
            self.user_cmd.load_cfg(self.cfg)

    def format_float(self, f):
        ff = round(f, self.DIGITS)
        if ff == 0.0:
            # round() keeps the sign of a negative zero: "-0.0000" is valid but
            # confusing in a G-code file
            ff = 0.0
        fs = "{:." + str(self.DIGITS) + "f}"
        return fs.format(ff)

    def load_path(self, path):
        """Set the toolpaths to machine (a list of :class:`ToolPath`)."""
        self.path = path

    @property
    def path(self):
        """The toolpaths to machine, a list of :class:`ToolPath`."""
        return self._path

    @path.setter
    def path(self, value):
        if value and not isinstance(value[0], ToolPath):
            raise TypeError(
                f"Expected a list of ToolPath, got {type(value[0]).__name__}: "
                "the ((tool, type), paths, invalid_ids) tuple is no longer supported"
            )
        self._path = value

    def compute(self):
        mirror = self.cfg.get("mirror", False)
        if self.type in ("gerber", "profile", "pocketing", "drill") and not self._speeds_and_feeds_are_valid():
            return False
        if self.type == "gerber":
            self.compute_gerber(mirror=mirror)
        elif self.type in ("profile", "pocketing"):
            if not self.compute_pocketing(mirror=mirror):
                return False
        elif self.type == "drill":
            if not self.compute_drill(mirror=mirror):
                return False
        elif self.type == "commander":
            logger.info("Nothing to do for the commander machining type")
        else:
            logger.error(f"Machining Type not supported: {self.type}")
            return False
        return True

    def _speeds_and_feeds_are_valid(self) -> bool:
        """GRBL rejects a move with a zero (error:22) or negative (error:4) feed rate, and a negative spindle
        speed (error:4). A spindle speed of 0 is valid: it keeps the spindle stopped."""
        valid = True
        for key in ("xy_feedrate", "z_feedrate"):
            feed = self.cfg.get(key)
            if feed is None or feed <= 0:
                logger.error(f"The {key} of the {self.type} job must be greater than 0, not {feed}")
                valid = False
        speed = self.cfg.get("spindle")
        if speed is None or speed < 0:
            logger.error(f"The spindle speed of the {self.type} job must be 0 or more, not {speed}")
            valid = False
        return valid

    def compute_drill(self, mirror=False):
        # compute GCode from a drill path

        cut = self.cfg.get("cut", 0.0)
        if cut == 0:
            logger.error("Cut depth is 0: nothing could be drilled")
            return False

        self.gcode = []
        self.create_header()
        self.add_job_info()
        self.add_init()

        self.go_travel()
        self.spindle_on(True)

        logger.info("Compute Drill:")
        tool_change = -1
        for tool_path in self.path:
            diameter = tool_path.tool_diameter
            if tool_path.machining_type == "pocketing":
                logger.info(f" - Pocketing, bit diameter {diameter}")
                self.insert_comment("Pocketing Section in Drill Procedure")
                self.insert_comment("Tool Diameter: " + str(diameter))
                sign = cut / abs(cut)
                n = int(abs(cut) // diameter) + 1
                depth_per_pass = abs(cut) / n
                pass_list = [sign * depth_per_pass * x for x in range(1, n)] + [cut]
                pass_list.sort(reverse=True)
                self.compute_pocketing_paths(tool_path.paths, pass_list, mirror=mirror)
            else:
                logger.info(f" - Drilling, bit diameter {diameter}")
                self.insert_comment("Drill Section in Drill Procedure")
                self.insert_comment("Tool Diameter: " + str(diameter))
                self.compute_drill_paths(tool_path.paths, tool_change=tool_change, mirror=mirror)
            tool_change += 1

        self.spindle_on(False)
        self.go_to((0.0, 0.0))
        return True

    def compute_gerber(self, mirror=False):
        # essentially it's about following the points indicated by the paths
        # joining them with fast movements.
        # the format of the gcode, the info contained and the file type
        # can be chosen in the settings

        self.gcode = []
        self.create_header()
        self.add_job_info()
        self.add_init()

        # todo: add user head and foot

        self.go_travel()
        self.spindle_on(True)

        # for each available path
        # reach the starting point
        # go into mill mode
        # follow the path and finally
        # return in travel mode

        for tool_path in self.path:
            self.compute_gerber_paths(tool_path.paths, mirror=mirror)

        self.spindle_on(False)
        self.go_to((0.0, 0.0))

    def compute_pocketing(self, mirror=False):
        # same concept of the milling method
        # in addition, in case there is a valid multipass cfg
        # execute the n necessary passes
        # the format of the gcode, the info contained and the file type
        # can be chosen in the settings

        self.gcode = []
        self.create_header()
        self.add_job_info()
        self.add_init()

        # todo: add user header and footer

        self.go_travel()
        self.spindle_on(True)

        # for each available path
        # reach the starting point
        # go into mill mode
        # follow the path and finally
        # return in travel mode

        multi_pass = bool(self.cfg.get("multi_depth", False))
        if multi_pass:
            multi_pass = self.cfg.get("depth_per_pass", 0.0) > 0.0

        cut = self.cfg.get("cut", 0.0)
        if cut == 0:
            logger.error("Cut depth is 0: nothing could be milled")
            return False

        for tool_path in self.path:
            paths = tool_path.paths
            if multi_pass:
                pass_list = self._depth_passes(cut, self.cfg["depth_per_pass"])
                self.compute_pocketing_paths(paths, pass_list, mirror=mirror)
            else:
                self.compute_gerber_paths(paths, mirror=mirror)

        self.spindle_on(False)
        self.go_to((0.0, 0.0))
        return True

    @staticmethod
    def _depth_passes(cut: float, depth_per_pass: float) -> List[float]:
        """The depth of every pass down to ``cut``: no pass removes more than ``depth_per_pass``.

        The last pass removes what is left, so it can be thinner than the others.
        """
        # The tolerance absorbs the floating point error of the division: 1.05 / 0.15 is slightly more than 7
        # and must not add another pass.
        n = max(1, math.ceil(abs(cut) / depth_per_pass - 1e-6))
        step = math.copysign(depth_per_pass, cut)
        return [step * i for i in range(1, n)] + [cut]

    def mirror_coords(self, cs):
        csa = np.array(cs)
        if self.mirror_type == "y":
            # X mirror
            csa[:, 0] *= -1.0
        else:
            # Y mirror
            csa[:, 1] *= -1.0
        return csa.tolist()

    def compute_drill_paths(self, paths, tool_change=-1, mirror=False):

        # set the working feed rate
        # of the Z axis
        zf = self.cfg["z_feedrate"]
        zf_str = self.format_float(zf)
        self.gcode.append("G01 F" + zf_str + "\n")

        # insert tool change command if needed
        if tool_change >= 0:
            self.go_tool_change(tool_id=tool_change)

        for p in paths:
            cs = list(p.coords)
            if mirror:
                cs = self.mirror_coords(cs)
            previous = None
            for c in cs:
                # A single hole drill path is a zero length segment: the same
                # coordinate must not be drilled twice.
                if previous is not None and tuple(c) == tuple(previous):
                    continue
                self.go_to(c)
                self.make_drill()
                self.go_travel()
                previous = c

    def compute_gerber_paths(self, paths, mirror=False):
        for p in paths:
            cs = list(p.coords)
            if mirror:
                cs = self.mirror_coords(cs)
            self.go_to(cs.pop(0))
            self.go_mill()
            for c in cs:
                self.go_to(c)
            self.go_travel()

    def compute_pocketing_paths(self, paths, pass_list, mirror=False):
        for p in paths:
            rev = True
            orig_cs = list(p.coords)
            cs = orig_cs.copy()
            if mirror:
                cs = self.mirror_coords(cs)
            self.go_to(cs.pop(0))
            for cp in pass_list:
                self.go_mill(cp)
                for c in cs:
                    self.go_to(c)
                cs = orig_cs.copy()
                if mirror:
                    cs = self.mirror_coords(cs)
                if rev:
                    cs.reverse()
                rev = not rev
            self.go_travel()

    def go_to(self, p):
        gc = ""
        x, y = p
        x_str = self.format_float(x)
        y_str = self.format_float(y)
        if self.mill:
            gc += "G01 X" + x_str + " Y" + y_str + "\n"
        else:
            gc += "G00 X" + x_str + " Y" + y_str + "\n"
        self.gcode.append(gc)

    def compute_tag(self, gc_str, wsp, probe_data, dro):
        replaced = gc_str
        if self.macro is not None:
            replaced = self.macro.compute_tag(gc_str, wsp, probe_data, dro)
        return replaced

    def go_tool_change(self, tool_id=0):
        gc = "T" + str(int(tool_id)) + "\n"
        gc += self.CHANGE_TOOL_COMMAND + "\n"
        self.gcode.append(gc)

    def make_drill(self):
        steps = self.STEPS
        gc = ""

        # drill the hole in n steps
        # drilling and returning to zero for
        # unload the tip

        z_zero_str = self.format_float(0.0)
        z_drill = self.cfg["cut"]
        delta_z = z_drill / (steps * 1.0)
        z = 0.0
        # The feed rate is written on every plunge: a tool change macro leaves
        # its own XY feed rate as the modal one.
        zf_str = self.format_float(self.cfg["z_feedrate"])

        for i in range(steps):
            z += delta_z
            zt_str = self.format_float(z)
            gc += "G01 Z" + zt_str + " F" + zf_str + "\n"
            gc += "G00 Z" + z_zero_str + "\n"
        self.gcode.append(gc)

    def go_travel(self):
        zt = self.cfg["travel"]
        zt_str = self.format_float(zt)
        self.gcode.append("G00 Z" + zt_str + "\n")
        self.mill = False

    def go_mill(self, z=None):
        gc = ""
        zf = self.cfg["z_feedrate"]
        if z is None:
            zt = self.cfg["cut"]
        else:
            zt = z
        zf_str = self.format_float(zf)
        gc += "G01 F" + zf_str + "\n"
        zt_str = self.format_float(zt)
        gc += "G01 Z" + zt_str + "\n"
        xyf = self.cfg["xy_feedrate"]
        xyf_str = self.format_float(xyf)
        gc += "G01 F" + xyf_str + "\n"
        self.gcode.append(gc)
        self.mill = True

    def spindle_on(self, on=True):
        gc = ""
        if on:
            ten_str = self.format_float(10.0)
            gc += "M3 S" + ten_str + "\n"  # activate splindle
            one_str = self.format_float(1.0)
            gc += "G4 P" + one_str + "\n"  # just a little pause
            spindle_speed = self.cfg["spindle"]
            spindle_speed_str = self.format_float(spindle_speed)
            gc += "M3 S" + spindle_speed_str + "\n"  # spindle at the full speed
            gc += "\n"
        else:
            zero_str = self.format_float(0.0)
            gc += "M3 S" + zero_str + "\n"  # set speed to 0
            one_str = self.format_float(1.0)
            gc += "G4 P" + one_str + "\n"  # just a little pause
            gc += "M5\n"  # just a little pause
            gc += "\n"
        self.gcode.append(gc)

    def add_init(self):
        gc = ""
        # units
        if self.units == "ms":
            gc += "G21\n"
        else:
            gc += "G20\n"

        # absolute positioning
        gc += "G90\n"

        # plane section xy
        gc += "G17\n"

        # feed rate mode as units per minutes
        gc += "G94\n"

        gc += "\n"
        self.gcode.append(gc)

    def create_header(self):
        gc = self.gcode_comment("GCode generated by The Ant Controller")
        if self.parent is not None:
            cv = self.parent.get_core_version()
            gv = self.parent.get_gui_version()
            gc += self.gcode_comment("Core version: " + cv)
            gc += self.gcode_comment("GUI version: " + gv)
        fn = self.get_file_name()
        gc += "\n"
        gc += self.gcode_comment("File name: " + fn)
        gc += self.gcode_comment("Machining type: " + self.type.lower())
        gc += "\n"

        # date
        now = datetime.now()
        d = now.today().strftime("%A")
        D = now.today().strftime("%d %B, %Y at %H:%M:%S")

        gc += self.gcode_comment("Create on " + d + ", " + D)
        gc += "\n"

        self.gcode.append(gc)

    def add_job_info(self):
        gc = self.gcode_comment("Job Info:")
        for k in self.cfg.keys():
            gc += self.gcode_comment(k + ": " + str(self.cfg[k]))
        gc += "\n"
        self.gcode.append(gc)

    @staticmethod
    def gcode_comment(txt):
        c = ""
        lines = txt.split("\n")
        for ln in lines:
            c += "(" + ln + ")\n"
        return c

    def insert_comment(self, txt):
        self.gcode.append(self.gcode_comment(txt))

    def get_autobed_leveling_code(self, xy_c_l, travel_z, probe_z_min, probe_feed_rate):
        # todo: change this part using methods to create the GCode
        abl_cmd_ls = []
        abl_cmd_s = ""
        abl_cmd_s += "G01 F" + str(probe_feed_rate) + "\n"  # set probe feed rate

        prb_num_todo = 0
        for coord in xy_c_l:
            prb_num_todo += 1
            abl_cmd_s += "G00 Z" + str(travel_z) + "\n"  # get to safety Z Travel
            abl_cmd_s += "G00 X" + str(coord[0]) + "Y" + str(coord[1]) + "\n"  # go to XY coordinate
            abl_cmd_s += "G38.2 Z" + str(probe_z_min) + "F" + str(probe_feed_rate) + "\n"  # set probe command
            abl_cmd_s += "G00 Z" + str(travel_z) + "\n"  # get to safety Z Travel
            abl_cmd_ls.append(abl_cmd_s)
            abl_cmd_s = ""

        abl_cmd_s = ""
        abl_cmd_s += "G00 Z" + str(travel_z) + "\n"  # get to safety Z Travel
        abl_cmd_s += (
            "G00 X" + str((xy_c_l[0][0] + xy_c_l[-1][0]) / 2.0) + "Y" + str((xy_c_l[0][1] + xy_c_l[-1][1]) / 2.0) + "\n"
        )
        abl_cmd_s += "G38.2 Z" + str(probe_z_min) + "F" + str(probe_feed_rate) + "\n"  # set probe command
        prb_num_todo += 1
        abl_cmd_s += "G10 P1 L20 Z0\n"  # set Z zero
        abl_cmd_s += "G00 Z" + str(travel_z) + "\n"  # get to safety Z Travel
        abl_cmd_s += "G00 X" + str(xy_c_l[0][0]) + "Y" + str(xy_c_l[0][1]) + "\n"  # go 1st XY coordinate
        abl_cmd_ls.append(abl_cmd_s)

        return abl_cmd_ls, prb_num_todo

    def get_macro_code(self, macro_type="M6", to_comment="", local_path=""):
        logger.debug(f"Loading the {macro_type} macro template")
        s = ""
        if to_comment != "":
            s += self.gcode_comment(to_comment)
        if self.macro is not None:
            s += self.macro.get_macro_string(macro_type, local_path=local_path)
        return s

    def get_file_name(self):
        return self.tag.lower() + "_" + self.type.lower() + ".gcode"

    def write(self, file_path):
        logger.info(f"Writing G-code file: {os.path.abspath(file_path)}")
        with open(file_path, "w") as f:
            f.write("".join(self.gcode))
        logger.info("G-code file written")

    # macro section

    def is_macro(self, cmd):
        if self.macro is not None:
            return self.macro.is_macro(cmd)
        else:
            return False


class GCodeMacro:
    def __init__(self, freezed_dro, macro_type="M6", gcr=None, local_path=""):
        self.id = 0
        self.macro_type = macro_type
        self.freezed_dro = freezed_dro
        self.error = None
        if gcr is None:
            self.gcc = GCoder("dummy", machining_type="commander")
        else:
            self.gcc = gcr
        try:
            macro_code = self.gcc.get_macro_code(macro_type, local_path=local_path)
        except MacroError as exc:
            # The caller decides what to do: a tool change that cannot run must
            # not be silently skipped, the tool length would be wrong.
            self.error = exc
            macro_code = ""
        self.macro_lines = macro_code.splitlines()

    @property
    def ok(self):
        """True when the macro could be loaded and can be streamed."""
        return self.error is None

    def get_next_line(self, wsp, probe_data):
        if self.id < len(self.macro_lines):
            line = self.macro_lines[self.id] + "\n"
            self.id += 1
            try:
                return self.gcc.compute_tag(line, wsp, probe_data, self.freezed_dro)
            except MacroError as exc:
                logger.error(f"Macro line {self.id} ({line.strip()!r}) cannot be resolved: {exc}")
                self.error = exc
                raise
        return None


class GcodeLine:
    """A line of a G-code file, divided into words.

    A line that is not made of G-code words only (a ``$`` command, a macro tag, a typing error) is not
    interpreted: ``raw`` is True and the line is sent as it is written in the file.
    """

    WORD = re.compile(r"([A-Z])([+-]?(?:\d+\.?\d*|\.\d+))")
    LINE = re.compile(rf"(?:{WORD.pattern})+")
    COMMENT = re.compile(r"\(([^)]*)\)?|[;%](.*)")

    def __init__(self, text="", file_line=0):
        self.file_line = file_line
        self.comment = " ".join("".join(c).strip() for c in self.COMMENT.findall(text.strip()))
        #: the line without the comments
        self.data = self.COMMENT.sub(" ", text.strip()).strip()
        #: True when the line contains the tag of a macro
        self.tag = "@" in self.data
        #: the (letter, number) couples: the numbers are the text of the file, so no digit is lost
        self.words = []
        #: True for a line in relative mode, set by GCodeParser.vectorize
        self.relative = False

        compact = re.sub(r"\s+", "", self.data).upper()
        if not self.data.startswith("$") and not self.tag and self.LINE.fullmatch(compact):
            # the line numbers have no effect on the machine
            self.words = [word for word in self.WORD.findall(compact) if word[0] != "N"]
            self.raw = False
        else:
            self.raw = bool(self.data)

    @staticmethod
    def get_code(number):
        """The number of a G or M command as a tuple: (1,) for ``01``, (38, 2) for ``38.2``."""
        integer, _, decimals = number.lstrip("+").partition(".")
        decimals = decimals.rstrip("0")
        return (int(integer or 0), int(decimals)) if decimals else (int(integer or 0),)

    @property
    def g_codes(self):
        return [self.get_code(number) for letter, number in self.words if letter == "G"]

    @property
    def axes(self):
        """The values of the X, Y and Z words, None for the missing ones."""
        values = dict(self.words)
        return [float(values[axis]) if axis in values else None for axis in "XYZ"]

    @classmethod
    def join_words(cls, words):
        """Write the words, with the commands in the short form (``G1`` for ``G01``)."""
        return " ".join(
            letter + (".".join(map(str, cls.get_code(number))) if letter in "GM" else number)
            for letter, number in words
        )

    def get_string(self):
        """The line to send to the machine, without the comments, or an empty string for a comment."""
        if self.raw:
            return (self.data.upper() if self.tag else self.data) + "\n"
        return self.join_words(self.words) + "\n" if self.words else ""

    def __repr__(self):
        return f"GcodeLine({self.file_line}: {self.get_string().strip()!r}, comment={self.comment!r})"


class GcodePoint:
    """
    Represents a point in G-code with coordinates, type, position, and additional parameters.
    """

    # Constants for point types and positions
    TRAVEL = "t"
    WORKING = "w"
    WORKING_POS = "wp"
    MACHINE_POS = "mp"

    def __init__(self):
        """
        Initializes a GcodePoint with default values.
        """
        self.coords = np.zeros((3,))
        self.line = -1
        self.sub_line = 0
        self.type = self.WORKING  # w working t travel
        self.pos = self.WORKING_POS  # wp working mp machine
        # The axes whose position is known: the others are not written, the machine must not move them
        self.axes = (True, True, True)
        # True when the move starts exactly from the previous point of the model
        self.linked = False

    def __repr__(self):
        """
        Returns a string representation of the GcodePoint.
        """
        s = "GcodeVector (\n"
        s += " coords = " + str(self.coords) + "," + "\n"
        s += " type  = " + str("working" if self.type == self.WORKING else "travel") + "\n"
        s += " line  = " + str(self.line) + "\n"
        if self.sub_line > 0:
            s += " sub_line  = " + str(self.sub_line) + "\n"
        s += ")\n"
        return s

    def copy(self):
        """
        Creates a copy of the current GcodePoint.
        """
        cnp = GcodePoint()
        if isinstance(self.coords, tuple):
            cnp.coords = list(self.coords).copy()
        else:
            cnp.coords = self.coords.copy()
        cnp.line = self.line
        cnp.sub_line = self.sub_line
        cnp.type = self.type
        cnp.pos = self.pos
        cnp.axes = self.axes
        cnp.linked = self.linked
        return cnp

    def get_string(self):
        """
        Returns a string representation of the G-code command for this point.
        """
        s = ""
        if self.pos == self.MACHINE_POS:
            s += "G53 "

        if self.type == self.TRAVEL:
            s += "G0"
        else:
            s += "G1"
        for axis, value, known in zip("XYZ", self.coords, self.axes):
            if known:
                s += f" {axis}{value:.{POSITION_DIGITS}f}"
        s += "\n"
        return s


class GCode:
    def __init__(self, lines):
        self.original_lines = lines
        self.modified_lines = []
        self.gcll = []
        self.original_vectors = []
        self.aligned_vectors = []
        self.modified_vectors = []
        self.bb = None
        self.aligned_bb = None

    def get_gcode_original_vectors_copy(self):
        govc = []
        for p in self.original_vectors:
            nwp = p.copy()
            govc.append(nwp)
        return govc

    def get_bbox(self, which: Optional[str] = None) -> Optional[Any]:
        """Return the bounding box of the vectors.

        Parameters
        ----------
        which : str, optional
            ``"original"`` for the bounding box of the loaded file, ``None``
            (or ``"aligned"`` / ``"modified"``) for the bounding box of the
            vectors that will be written, i.e. the aligned ones when an
            alignment has been applied.
        """
        if which == "original" or not self.aligned_vectors:
            return self.bb
        return self.aligned_bb


class _MachineState:
    """Follows the position and the modes of the machine through the lines of a file."""

    LINEAR_MOTIONS = ((0,), (1,))
    ARC_MOTIONS = ((2,), (3,))
    # First number of the commands that stay active for the next lines and use the axis words
    MODAL_MOTIONS = frozenset((0, 1, 2, 3, 5, 38, 73, 76, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89))
    # Commands that neither move the tool nor change the meaning of the axis words
    STILL = frozenset(
        ((4,), (17,), (18,), (19,), (20,), (21,), (40,), (49,), (61,), (64,), (90,), (91,), (91, 1), (94,))
    )
    WORK_COORDINATES = range(54, 60)

    def __init__(self):
        self.position = np.zeros(3)
        self.known = np.zeros(3, dtype=bool)
        self.motion = None
        self.relative = False
        # True when the last point of the model is the position of the tool
        self.linked = False

    def forget_position(self):
        self.known[:] = False
        self.linked = False

    def execute(self, gcl):
        """Execute a line. Return its point when it is a G0 or G1 move, otherwise None."""
        others = self._set_modes(gcl.g_codes)
        gcl.relative = self.relative
        if gcl.raw or others:
            self.forget_position()
            return None

        values = gcl.axes
        if values == [None, None, None]:
            return None
        if self.motion in self.LINEAR_MOTIONS:
            linked = self.linked and bool(self.known.all())
            self.linked = self._move(values)
            return self._make_point(linked) if self.linked else None
        if self.motion in self.ARC_MOTIONS:
            # The arcs are not part of the model, but the next move starts from their end
            self._move(values)
            self.linked = False
        else:
            self.forget_position()
        return None

    def _set_modes(self, codes):
        """Update the modes, return True when a command moves the tool or the origin in its own way."""
        others = False
        for code in codes:
            if code[0] in self.MODAL_MOTIONS:
                self.motion = code
            elif code[0] in self.WORK_COORDINATES:
                self.forget_position()
            elif code not in self.STILL:
                others = True
            if code in ((90,), (91,)):
                self.relative = code == (91,)
        return others

    def _move(self, values):
        """Move the axes, return False when a relative move starts from an unknown position."""
        valid = True
        for i, value in enumerate(values):
            if value is None:
                continue
            if not self.relative:
                self.position[i] = value
                self.known[i] = True
            elif self.known[i]:
                self.position[i] += value
            else:
                valid = False
        return valid

    def _make_point(self, linked):
        point = GcodePoint()
        point.coords = self.position.copy()
        point.type = point.TRAVEL if self.motion == (0,) else point.WORKING
        point.axes = tuple(self.known.tolist())
        point.linked = linked
        return point


class GCodeParser:
    CHANGE_TOOL_COMMAND = ("m", 6)
    # Commands that stop the program after the move of their line
    STOP_COMMANDS = ((0,), (1,), (2,), (30,))
    # Words that a rewritten move replaces
    MOVE_CODES = ((0,), (1,), (90,), (91,))

    def __init__(self, cfg):
        self.gcode_path = ""
        self.cfg = cfg
        self.gc = None

    def load_gcode_file(self, gcode_path):
        logger.info(f"Loading G-code file: {gcode_path}")
        if os.path.isfile(gcode_path):
            self.gcode_path = gcode_path
            with open(self.gcode_path, encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
                if lines:
                    # GCode file loaded
                    self.gc = GCode(lines)
        else:
            logger.error(f"Invalid G-code file path: {gcode_path}")

    def interp(self):
        """Divide the lines of the file into words; the blank lines are skipped."""
        if self.gc is None:
            return []
        lines = self.gc.modified_lines or self.gc.original_lines
        gcll = [GcodeLine(text, number) for number, text in enumerate(lines, start=1) if text.strip()]
        for gcl in gcll:
            if gcl.raw and not gcl.tag and not gcl.data.startswith("$"):
                logger.warning(f"Line {gcl.file_line} is not valid G-code, it is sent as it is: {gcl.data!r}")
        self.gc.gcll = gcll
        return gcll

    def recode_gcode(self) -> List[str]:
        return [line for line, _ in self.recode_gcode_numbered()]

    def recode_gcode_numbered(self) -> List[Tuple[str, int]]:
        """The lines to send to the machine, each with the number of the file line it comes from.

        Without an alignment or a bed levelling the lines are the ones of the file, without the comments.
        Otherwise the G0 and G1 moves are written again, in absolute coordinates, and the other lines are kept.
        """
        moves = {}
        if self.gc.modified_vectors or self.gc.aligned_vectors:
            # the first vector is the conventional origin, it does not come from a line
            for point in self.get_gcode_vectors()[1:]:
                moves.setdefault(point.line, []).append(point)

        lines = []
        # the distance mode the machine is in, after the lines written so far
        relative = False
        for i, gcl in enumerate(self.gc.gcll):
            if i in moves:
                new_lines = self._rewrite_move(gcl, moves[i], set_absolute=relative)
                relative = False
            else:
                line = gcl.get_string()
                if not line:
                    continue
                new_lines = [line]
                if gcl.relative and not relative and (91,) not in gcl.g_codes:
                    new_lines.insert(0, "G91\n")
                relative = gcl.relative
            lines += [(line, gcl.file_line) for line in new_lines]
        return lines

    def _rewrite_move(self, gcl, points, set_absolute):
        """Write the points of a move, keeping the other words of its line (F, S, M3, G17, ...)."""
        before, after, end = [], [], []
        for letter, number in gcl.words:
            code = gcl.get_code(number) if letter in "GM" else None
            if letter in "XYZ" or (letter == "G" and code in self.MOVE_CODES):
                set_absolute = set_absolute or code == (90,)
            elif letter == "G":
                before.append((letter, number))
            elif letter == "M" and code in self.STOP_COMMANDS:
                end.append((letter, number))
            else:
                after.append((letter, number))
        if set_absolute:
            before.insert(0, ("G", "90"))

        lines = [[point.get_string().strip()] for point in points]
        # the modes are valid for all the parts of a divided move, a stop only follows the last one
        lines[0] = [gcl.join_words(before), *lines[0], gcl.join_words(after)]
        lines[-1].append(gcl.join_words(end))
        return [" ".join(part for part in line if part) + "\n" for line in lines]

    def get_change_tool_gcode(self):
        ctc = self.CHANGE_TOOL_COMMAND
        ctc_str = ctc[0].upper() + str(ctc[1]) + "\n"
        return ["T0\n", ctc_str]

    def vectorize(self):
        """Build the points of the G0 and G1 moves, in absolute working coordinates."""
        if not self.gc.gcll:
            return
        state = _MachineState()
        vl = [GcodePoint()]
        bb_max = [-1e6, -1e6, -1e6]
        bb_min = [1e6, 1e6, 1e6]
        for i, gcl in enumerate(self.gc.gcll):
            point = state.execute(gcl)
            if point is None:
                continue
            point.line = i
            vl.append(point)
            for axis, value in enumerate(gcl.axes):
                if value is not None:
                    bb_max[axis] = max(bb_max[axis], point.coords[axis])
                    bb_min[axis] = min(bb_min[axis], point.coords[axis])

        if len(vl) > 1:
            self.gc.original_vectors = vl
            self.gc.bb = tuple(bb_min + bb_max)

    def get_gcode(self):
        return self.gc

    def get_gcode_vectors(self):
        if self.gc.modified_vectors:
            return self.gc.modified_vectors
        else:
            if self.gc.aligned_vectors:
                return self.gc.aligned_vectors
            else:
                return self.gc.original_vectors

    def get_bbox(self):
        return self.gc.get_bbox()


class GCodeAlignment:
    def __init__(self, gc):
        self.gc = gc
        self.am = AlignManager()

    def update_align_info(self, align_point_data):
        self.am.load_sampled_points(align_point_data)

    def apply_align(self):
        logger.info("G-code alignment start")

        new_coords = None
        if self.gc is not None and self.am.is_sampled_point_loaded():
            logger.debug("Sampled points loaded")
            coords = [p.coords.copy() for p in self.gc.original_vectors]
            new_coords = self.am.compute_points_transform(coords)

        if self.gc is None or new_coords is None:
            # No G-code loaded, not enough sampled points or degenerate samples
            # (collinear/duplicated points): the alignment cannot be applied.
            logger.error("Alignment not applied: sampled points missing or invalid")
            if self.gc is not None:
                self.gc.aligned_vectors = []
                self.gc.aligned_bb = None
            return False
            return False

        avl = self.gc.get_gcode_original_vectors_copy()
        bb_max = [-1e6, -1e6, -1e6]
        bb_min = [1e6, 1e6, 1e6]
        for i, p in enumerate(avl):
            nc = np.array(new_coords[i])
            for z, e in enumerate(nc):
                bb_max[z] = max(bb_max[z], nc[z])
                bb_min[z] = min(bb_min[z], nc[z])
            p.coords = nc

        self.gc.aligned_vectors = avl
        self.gc.aligned_bb = tuple(bb_min + bb_max)
        logger.info("G-code alignment done")
        return True


class GCodeLeveler:
    def __init__(self, gc, grid_data=None):
        self.gc = gc
        if grid_data is not None:
            self.grid_data = grid_data
        else:
            self.grid_data = self.get_dummy_grid_data()
        self.grid_lines, self.grid_step = self.get_grid_lines()
        self.ig = None

    def get_grid_lines(self):
        x = list(set(self.grid_data[0].ravel().tolist()))
        x.sort()
        y = list(set(self.grid_data[1].ravel().tolist()))
        y.sort()
        x_step = abs(x[1] - x[0])
        y_step = abs(y[1] - y[0])
        x_min = min(x)
        x_max = max(x)
        y_min = min(y)
        y_max = max(y)
        vectors = []
        for yc in y:
            vectors.append(LineString(((x_min, yc), (x_max, yc))))
        for xc in x:
            vectors.append(LineString(((xc, y_min), (xc, y_max))))
        return vectors, (x_step, y_step)

    def get_dummy_grid_data(self):
        grid_steps = 10
        if self.gc is not None:
            bb = self.gc.get_bbox()
            if bb is not None:
                x_min = bb[0]
                y_min = bb[1]
                delta_x = bb[3] - bb[0]
                delta_y = bb[4] - bb[1]
                delta_i = np.sqrt(delta_x * delta_x + delta_y * delta_y)
                delta_z = 0.2
                delta_z0 = -0.1
                xi = np.linspace(0.0, delta_x, grid_steps)
                yi = np.linspace(0.0, delta_y, grid_steps)
                X, Y = np.meshgrid(xi, yi)
                Z = np.sqrt(np.square(X) + np.square(Y)) / delta_i * delta_z + delta_z0
                X += x_min
                Y += y_min
                return X, Y, Z

    def get_grid_data(self, probe_results, steps, last_probe, wco_offset=(0, 0, 0)):
        x, y, z = zip(*probe_results)
        X = np.array(x).reshape(steps[0], steps[1]) - wco_offset[0]
        Y = np.array(y).reshape(steps[0], steps[1]) - wco_offset[1]
        Z = np.array(z).reshape(steps[0], steps[1]) - last_probe[2]
        self.grid_data = [X, Y, Z]
        return X, Y, Z

    def interp_grid_data(self):
        if self.grid_data is not None:
            X, Y, Z = self.grid_data
            # self.ig = spi.interp2d(X, Y, Z, kind='cubic')
            # interp2d is deprecated
            # r = spi.bisplrep(X, Y, Z, kx=3, ky=3, s=0)
            r = spi.bisplrep(X, Y, Z, kx=3, ky=3)
            self.ig = lambda xnew, ynew: spi.bisplev(xnew, ynew, r).T

    def apply_abl(self):
        # this routine puts in place strategies to fit the whole
        # GCode to the surface defined by the ABL
        # analyzing the segments of the gcode and not just its points.
        # following the trend of surface of ABL under each segment,
        # in case it has not a linear trend, the segment is divided
        # into sub-segments in which the ABL variation can be considered linear.

        if self.gc is not None and self.ig is not None:
            ta = time.time()
            logger.info("Advanced auto bed levelling start")
            mvl = []
            pre_pc = None
            min_step = min(self.grid_step)
            logger.debug(f"Minimum grid step: {min_step}")

            if self.gc.aligned_vectors:
                logger.debug("Applying the ABL to the aligned vectors")
                data = self.gc.aligned_vectors
            else:
                logger.debug("Applying the ABL to the original vectors")
                data = self.gc.original_vectors

            for p in data:
                np_l = []
                nwp = p.copy()
                delta = self.ig(nwp.coords[0], nwp.coords[1])
                nwp.coords[2] += delta
                if pre_pc is not None:
                    pc = np.array(nwp.coords[:2])
                    seg_len = np.linalg.norm(pc - pre_pc)
                    sub_line = 0
                    if min_step >= seg_len > 0.1:
                        i_l = self.get_grid_intersection(pc, pre_pc)
                        if i_l:
                            for i in i_l:
                                x = i.xy[0][0]
                                y = i.xy[1][0]
                                # if intersection differ from segment vertex
                                if (x != pc[0] and y != pc[1]) or (x != pre_pc[0] and y != pre_pc[1]):
                                    nip = nwp.copy()
                                    nip.coords[0] = x
                                    nip.coords[1] = y
                                    delta = self.ig(nip.coords[0], nip.coords[1])
                                    nip.coords[2] += delta
                                    nip.sub_line = sub_line
                                    np_l.append(nip)
                                    sub_line += 1
                    nwp.sub_line = sub_line
                    np_l.append(nwp)
                else:
                    np_l = [nwp]
                mvl += np_l
                pre_pc = np.array(p.coords[:2])
            self.gc.modified_vectors = mvl
            logger.info("Advanced auto bed levelling done")
            tb = time.time()
            logger.info(f"Advanced auto bed levelling completed in {tb - ta:.3f} s")
            return True
        else:
            return False

    def get_grid_intersection(self, a1, a2):
        i_l = []
        line1 = LineString([a1, a2])
        for s in self.grid_lines:
            line2 = s
            i = line1.intersection(line2)
            if i:
                i_l.append(i)
        return i_l
