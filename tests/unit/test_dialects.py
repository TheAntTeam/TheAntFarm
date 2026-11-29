"""The GRBL 1.1 and FluidNC dialects, and how the controller switches between them."""

import re
from collections import OrderedDict as Od
from queue import Queue
from unittest.mock import MagicMock

import pytest
from machine_link.dialects import FluidNc, Grbl11, MessageKind, detect_dialect

GRBL = Grbl11()

# Lines as they arrive from the serial worker, newline included.
LINES = [
    ("<Idle|MPos:0.000,0.000,0.000|FS:0,0>\r\n", MessageKind.STATUS),
    ("<Run|MPos:1.000,2.000,-0.100|Bf:15,128|FS:300,10000|Ov:100,100,100>\n", MessageKind.STATUS),
    ("[PRB:1.000,2.000,-3.000:1]\r\n", MessageKind.REPORT),
    ("[MSG:'$H'|'$X' to unlock]\r\n", MessageKind.REPORT),
    ("[GC:G0 G54 G17 G21 G90 G94 M5 M9 T0 F0 S0]\r\n", MessageKind.REPORT),
    ("ok\r\n", MessageKind.OK),
    ("ok\n", MessageKind.OK),
    ("ALARM:3\r\n", MessageKind.ALARM),
    ("alarm:1\n", MessageKind.ALARM),
    ("error:20\r\n", MessageKind.ERROR),
    ("Grbl 1.1h ['$' for help]\r\n", MessageKind.OTHER),
    ("Grbl 3.7 [FluidNC v3.7.8 (wifi) '$' for help]\r\n", MessageKind.OTHER),
    ("$0=10\r\n", MessageKind.OTHER),
    ("\r\n", MessageKind.OTHER),
    ("<Idle|MPos:0.000,0.000,0.000>", MessageKind.OTHER),  # no newline: not a whole status line
    ("okay\n", MessageKind.OTHER),
]


def old_classify(element):
    """The tests of ``parse_rx_queue`` before the dialects, in their order."""
    if re.match(r"^<.*>\s*$\s", element):
        return MessageKind.STATUS
    if re.match(r"^\[.*\]\s*$\s", element):
        return MessageKind.REPORT
    if re.match(r"ok\s*$\s", element):
        return MessageKind.OK
    if re.match(r"alarm:", element, re.IGNORECASE):
        return MessageKind.ALARM
    if "error" in element.lower():
        return MessageKind.ERROR
    return MessageKind.OTHER


@pytest.mark.parametrize("line,kind", LINES)
def test_classify(line, kind):
    assert GRBL.classify(line) is kind
    assert old_classify(line) is kind


class TestStatus:
    def test_every_field(self):
        report = GRBL.parse_status(
            "<Run|MPos:1.000,2.000,-0.100|Bf:15,120|FS:300,10000|Ov:110,50,90|WCO:0.500,0.250,-1.000|Pn:PZ>\r\n"
        )

        assert report == {
            "state": "Run",
            "pins": "PZ",
            "mpos": [1.0, 2.0, -0.1],
            "planner": 15,
            "rxbytes": 120,
            "curfeed": 300.0,
            "curspindle": 10000.0,
            "OvFeed": 110,
            "OvRapid": 50,
            "OvSpindle": 90,
            "wco": [0.5, 0.25, -1.0],
        }

    def test_no_pin_is_an_empty_pin_field(self):
        assert GRBL.parse_status("<Idle|MPos:0.000,0.000,0.000>")["pins"] == ""

    def test_feed_only(self):
        assert GRBL.parse_status("<Idle|MPos:0.000,0.000,0.000|F:500>")["curfeed"] == 500.0

    def test_a_bad_field_is_left_out(self, caplog):
        report = GRBL.parse_status("<Idle|MPos:a,b,c|FS:10,0>")

        assert "mpos" not in report
        assert report["curfeed"] == 10.0
        assert "could not convert" in caplog.text

    def test_unknown_fields_are_ignored(self):
        report = GRBL.parse_status("<Hold:0|MPos:0.000,0.000,0.000|A:S|Ln:12>")

        assert report["state"] == "Hold:0"
        assert set(report) == {"state", "pins", "mpos"}


class TestReports:
    def test_split(self):
        assert GRBL.split_report("[PRB:1.000,2.000,3.000:1]\r\n") == ["PRB", "1.000", "2.000", "3.000", "1"]

    @pytest.mark.parametrize(
        "line,expected",
        [
            ("[PRB:1.0,2.0,3.0:1]", ([1.0, 2.0, 3.0], True)),
            ("[PRB:1.0,2.0,3.0:0]", ([1.0, 2.0, 3.0], False)),
            ("[PRB:1.0,2.0,3.0]", ([1.0, 2.0, 3.0], True)),
        ],
    )
    def test_probe(self, line, expected):
        assert GRBL.probe_report(GRBL.split_report(line)) == expected

    def test_a_bad_probe_report(self):
        with pytest.raises(ValueError):
            GRBL.probe_report(GRBL.split_report("[PRB:x,2.0,3.0:1]"))

    @pytest.mark.parametrize("line,offset", [("[TLO:8.250]", 8.25), ("[TLO:0.000,0.000,8.250]", 8.25)])
    def test_tool_length_offset(self, line, offset):
        for dialect in (Grbl11(), FluidNc()):
            assert dialect.tool_length_offset(dialect.split_report(line)) == offset

    def test_an_empty_tool_length_offset(self):
        with pytest.raises(ValueError):
            GRBL.tool_length_offset(GRBL.split_report("[TLO:]"))

    def test_coordinates(self):
        assert GRBL.coordinate_report(GRBL.split_report("[G54:1.0,2.0,3.0]")) == ("G54", [1.0, 2.0, 3.0])
        assert GRBL.coordinate_report(GRBL.split_report("[G92:0.0,0.0,0.0]")) == ("G92", [0.0, 0.0, 0.0])
        assert GRBL.coordinate_report(GRBL.split_report("[MSG:Caution: Unlocked]")) is None


@pytest.mark.parametrize(
    "line,dialect",
    [
        ("Grbl 1.1h ['$' for help]\r\n", Grbl11),
        ("Grbl 1.1f ['$' for help]\r\n", Grbl11),
        ("Grbl 3.7 [FluidNC v3.7.8 (wifi) '$' for help]\r\n", FluidNc),
        ("[VER:3.7 FluidNC v3.7.8:]\r\n", FluidNc),
        ("[MSG:INFO: FluidNC v3.7.8 https://github.com/bdring/FluidNC]\r\n", FluidNc),
        ("ok\r\n", None),
        ("[MSG:'$H'|'$X' to unlock]\r\n", None),
    ],
)
def test_detect(line, dialect):
    assert detect_dialect(line) is dialect


def test_fluidnc_keeps_the_grbl_real_time_bytes():
    for name in ("STATUS_QUERY", "FEED_HOLD", "CYCLE_START", "SOFT_RESET", "SPINDLE_STOP_TOGGLE", "RX_BUFFER_SIZE"):
        assert getattr(FluidNc, name) == getattr(Grbl11, name), name


class TestTheControllerSwitches:
    @pytest.fixture
    def worker(self, qapp):
        from controller.controller_manager import ControllerWorker

        settings = MagicMock()
        settings.local_path = ""
        worker = ControllerWorker(Queue(), Queue(), settings)
        worker.poll_timer = MagicMock()
        return worker

    def _receive(self, worker, line):
        worker.serialRxQueue.put(line)
        worker.parse_rx_queue()

    def test_grbl_by_default(self, worker):
        assert type(worker.dialect) is Grbl11
        assert worker.control_controller.dialect is worker.dialect

    def test_a_fluidnc_banner(self, worker, qtbot):
        console = []
        worker.update_console_text_s.connect(console.append)

        with qtbot.waitSignal(worker.dialect_changed_s, timeout=1000) as blocker:
            self._receive(worker, "Grbl 3.7 [FluidNC v3.7.8 (wifi) '$' for help]\r\n")

        assert blocker.args == ["FluidNC"]
        assert type(worker.dialect) is FluidNc
        assert worker.control_controller.dialect is worker.dialect
        assert console == ["Grbl 3.7 [FluidNC v3.7.8 (wifi) '$' for help]\r\n"]

    def test_a_version_report(self, worker):
        self._receive(worker, "[VER:3.7 FluidNC v3.7.8:]\r\n")

        assert type(worker.dialect) is FluidNc

    def test_a_grbl_banner_is_announced_too(self, worker, qtbot):
        with qtbot.waitSignal(worker.dialect_changed_s, timeout=1000) as blocker:
            self._receive(worker, "Grbl 1.1h ['$' for help]\r\n")

        assert blocker.args == ["GRBL 1.1"]

    def test_a_disconnection_goes_back_to_grbl(self, worker):
        self._receive(worker, "Grbl 3.7 [FluidNC v3.7.8 (wifi) '$' for help]\r\n")

        worker.on_controller_connection(False)

        assert type(worker.dialect) is Grbl11

    def test_status_reports_are_read_by_the_dialect(self, worker, qtbot):
        with qtbot.waitSignal(worker.update_status_s, timeout=1000) as blocker:
            self._receive(worker, "<Idle|MPos:1.000,2.000,3.000|WCO:0.500,0.500,0.500>\r\n")

        status = blocker.args[0]
        assert isinstance(status, Od)
        assert list(status["wpos"]) == [0.5, 1.5, 2.5]


def test_the_core_keeps_the_firmware(qapp, qtbot):
    from core import AntFarmCore

    settings = MagicMock()
    settings.local_path = ""
    core = AntFarmCore(settings)
    assert core.firmware == ""

    with qtbot.waitSignal(core.firmware_changed_s, timeout=1000) as blocker:
        core.control_worker.dialect_changed_s.emit("FluidNC")

    assert blocker.args == ["FluidNC"]
    assert core.firmware == "FluidNC"
