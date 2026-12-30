"""Writing of the G-code of a job, and streaming of the macros that a job calls."""

import logging
import math
import os
from datetime import datetime
from typing import List

import numpy as np

from .commands_manager import CommandManager
from .config import default_config, merge_config
from .macros_manager import MacroError, Macros
from .path_types import ToolPath

logger = logging.getLogger(__name__)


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
        """Return the blocks of commands that probe the points, and the number of probes.

        The last block probes the centre of the grid and sets there the zero of the Z axis.
        """
        feed = " F" + self.format_float(probe_feed_rate)
        travel = "G00 Z" + self.format_float(travel_z) + "\n"
        probe = "G38.2 Z" + self.format_float(probe_z_min) + feed + "\n"

        def go_to(x, y):
            return "G00 X" + self.format_float(x) + " Y" + self.format_float(y) + "\n"

        blocks = [travel + go_to(x, y) + probe + travel for x, y in xy_c_l]
        blocks[0] = "G01" + feed + "\n" + blocks[0]

        first, last = xy_c_l[0], xy_c_l[-1]
        centre = go_to((first[0] + last[0]) / 2.0, (first[1] + last[1]) / 2.0)
        blocks.append(travel + centre + probe + "G10 P1 L20 Z0\n" + travel + go_to(*first))
        return blocks, len(blocks)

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
