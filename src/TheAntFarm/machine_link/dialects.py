"""What the firmware says and how to talk to it: GRBL 1.1, and FluidNC as a thin layer on top of it.

A dialect is plain Python: it sorts the lines received into kinds, parses status reports and bracket
reports, and holds the real-time bytes and limits of the firmware. The controller keeps the state and
decides what to do; the dialect only knows the protocol.

FluidNC keeps the GRBL 1.1 line protocol (it even answers as ``Grbl 3.x``). What differs and is known from
its source is in :class:`FluidNc`; anything else is to be checked on a real board before it goes here.
"""

import enum
import logging
import re
from typing import Dict, List, Optional, Tuple, Type

logger = logging.getLogger(__name__)


class MessageKind(enum.Enum):
    STATUS = "status"  # <Idle|MPos:...>
    REPORT = "report"  # [PRB:...], [G54:...], [MSG:...], [GC:...]
    OK = "ok"
    ALARM = "alarm"
    ERROR = "error"
    OTHER = "other"  # the welcome banner, settings ($0=10), anything else


class Grbl11:
    """GRBL 1.1 (gnea/grbl)."""

    name = "GRBL 1.1"

    RX_BUFFER_SIZE = 128
    STATUS_QUERY = b"?"
    PARSER_STATE_QUERY = b"$G\n"  # answered with [GC:...] and ok
    FEED_HOLD = b"!"
    CYCLE_START = b"~"
    SOFT_RESET = b"\x18"
    SPINDLE_STOP_TOGGLE = b"\x9e"
    OVERRIDE_STEPS = {
        "feed": {0: b"\x90", 10: b"\x91", -10: b"\x92", 1: b"\x93", -1: b"\x94"},
        "spindle": {0: b"\x99", 10: b"\x9a", -10: b"\x9b", 1: b"\x9c", -1: b"\x9d"},
    }
    RAPID_OVERRIDES = {100: b"\x95", 50: b"\x96", 25: b"\x97"}
    HOMING_COMMAND = "$H"
    ALARMS_KEEPING_POSITION = ("4", "5")  # probe fails: the position is still known

    _STATUS = re.compile(r"^<.*>\s*$\s")
    _REPORT = re.compile(r"^\[.*\]\s*$\s")
    _OK = re.compile(r"ok\s*$\s")
    _ALARM = re.compile(r"alarm:", re.IGNORECASE)
    SPLITPAT = re.compile(r"[:,]")

    def classify(self, line: str) -> MessageKind:
        """The kind of a received line, which still ends with its newline."""
        if self._STATUS.match(line):
            return MessageKind.STATUS
        if self._REPORT.match(line):
            return MessageKind.REPORT
        if self._OK.match(line):
            return MessageKind.OK
        if self._ALARM.match(line):
            return MessageKind.ALARM
        if "error" in line.lower():
            return MessageKind.ERROR
        return MessageKind.OTHER

    def parse_status(self, line: str) -> Dict[str, object]:
        """The fields of a ``<State|MPos:x,y,z|FS:f,s|...>`` report.

        Keys: ``state``, ``pins`` (always, empty when no pin is active) and, when reported, ``mpos``,
        ``wco`` (lists of three floats), ``curfeed``, ``curspindle``, ``planner``, ``rxbytes``, ``OvFeed``,
        ``OvRapid``, ``OvSpindle``. A field that does not parse is logged and left out.
        """
        fields = line.strip()[1:-1].split("|")
        report: Dict[str, object] = {"state": fields[0], "pins": ""}
        for field in fields[1:]:
            word = self.SPLITPAT.split(field.strip())
            parser = self._STATUS_FIELDS.get(word[0])
            if parser is None:
                continue
            try:
                report.update(parser(word))
            except (ValueError, IndexError) as e:
                logger.error(e, exc_info=True)
        return report

    _STATUS_FIELDS = {
        "MPos": lambda w: {"mpos": [float(w[1]), float(w[2]), float(w[3])]},
        "WCO": lambda w: {"wco": [float(w[1]), float(w[2]), float(w[3])]},
        "F": lambda w: {"curfeed": float(w[1])},
        "FS": lambda w: {"curfeed": float(w[1]), "curspindle": float(w[2])},
        "Bf": lambda w: {"planner": int(w[1]), "rxbytes": int(w[2])},
        "Ov": lambda w: {"OvFeed": int(w[1]), "OvRapid": int(w[2]), "OvSpindle": int(w[3])},
        "Pn": lambda w: {"pins": w[1]},
    }

    def split_report(self, line: str) -> List[str]:
        """``[PRB:1.0,2.0,3.0:1]`` → ``["PRB", "1.0", "2.0", "3.0", "1"]``."""
        return self.SPLITPAT.split(line.rstrip()[1:-1])

    def probe_report(self, words: List[str]) -> Tuple[List[float], bool]:
        """The machine position of a ``[PRB:x,y,z:success]`` report and whether the probe touched.

        The flag is optional, as some firmwares leave it out. ValueError or IndexError when the
        position does not parse.
        """
        position = [float(words[1]), float(words[2]), float(words[3])]
        flag = words[4].strip() if len(words) > 4 else "1"
        return position, flag.lower() not in ("0", "false")

    def tool_length_offset(self, words: List[str]) -> float:
        """The Z offset of a ``[TLO:z]`` report.

        GRBL 1.1 prints one value; a report with one value per axis (FluidNC) is read too, so that the
        offset is right even before the firmware has been recognised.
        """
        values = [float(item) for item in words[1:] if item.strip()]
        if not values:
            raise ValueError(f"Empty tool length offset report: {words}")
        return values[2] if len(values) > 2 else values[0]

    COORDINATE_REPORTS = ("G54", "G55", "G56", "G57", "G58", "G59", "G28", "G30", "G92")

    def coordinate_report(self, words: List[str]) -> Optional[Tuple[str, List[float]]]:
        """``(name, [x, y, z])`` of a ``[G54:x,y,z]`` (``$#``) report, None for any other report."""
        if words[0] not in self.COORDINATE_REPORTS:
            return None
        return words[0], [float(words[1]), float(words[2]), float(words[3])]


class FluidNc(Grbl11):
    """FluidNC: the GRBL 1.1 protocol, with what its source shows to be different.

    - ``[TLO:x,y,z]``: one tool length offset per axis (read by :meth:`Grbl11.tool_length_offset`);
    - ``M6`` is executed by the firmware instead of ``error:20``; the application still runs its own
      tool change macro, so nothing changes for now;
    - it introduces itself as ``Grbl 3.x [FluidNC vX.Y.Z ...]`` and in ``[VER:...]`` and ``[MSG:...]`` lines.
    """

    name = "FluidNC"


DIALECTS: Tuple[Type[Grbl11], ...] = (Grbl11, FluidNc)


def detect_dialect(line: str) -> Optional[Type[Grbl11]]:
    """The dialect that a welcome banner or a version report names, None for any other line."""
    if "fluidnc" in line.lower():
        return FluidNc
    if re.match(r"^\s*Grbl 1\.1", line):
        return Grbl11
    return None
