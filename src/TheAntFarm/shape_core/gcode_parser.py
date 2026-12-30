"""Reading of the G-code files: the model of a file and the lines to send to the machine."""

import logging
import os
import re
from typing import Any, List, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)

# Decimals used when a G-code point is written back to a file (rewriting after
# an alignment or a bed levelling): 3 decimals is the 1 um resolution that GRBL
# and FluidNC work with, while new files are generated with GCoder.DIGITS.
POSITION_DIGITS = 3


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
