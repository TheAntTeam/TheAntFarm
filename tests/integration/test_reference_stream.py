"""The reference G-code streamed to the GRBL simulator, compared line by line.

Each file of ``tests/test_data/reference_gcode`` is sent with ``ControllerWorker.send_gcode_file``, the call
behind the Play button, to a ``GrblSimulator``. The lines the simulator received (tool change macro
included) must match ``tests/test_data/reference_stream``, the job must end without an error, a prompt or
a stop, and the machine must end idle with the spindle off. A refactor of the controller or of the machine
link can prove with it that the machine still receives the same commands.

The lines are the ones the application sends, not the file's: ``recode_gcode_numbered`` writes every motion
with X, Y and Z from the start point it assumes, the work origin. So the first ``G00 Z1.0000`` of a file
goes out as ``G0 X0.000 Y0.000 Z1.000``. This is the behaviour on ``dev`` at 038e4e4, recorded as it is.

When a change is intended, check the new lines by hand, then rewrite the files with::

    THEANTFARM_UPDATE_REFERENCE=1 python -m pytest tests/integration/test_reference_stream.py
"""

import os
import queue
from pathlib import Path
from unittest.mock import MagicMock

import pytest

DATA = Path(__file__).parent.parent / "test_data"
GCODE = DATA / "reference_gcode"
STREAM = DATA / "reference_stream"
UPDATE = os.environ.get("THEANTFARM_UPDATE_REFERENCE") == "1"

FILES = ["top_gerber.gcode", "bottom_gerber.gcode", "profile_profile.gcode", "drill_drill.gcode"]
STEP_S = 0.1
MAX_SIMULATED_S = 3600.0

# Known failures on dev 038e4e4, recorded so that a fix shows up as a failing test (update the reference).
# #75: the tool change macro sends ``$#`` while the machine still moves; GRBL answers error:8 and the job
# stops at the first M6 (fix on ``bugfix/tool-change-wait-idle``, not on dev yet).
KNOWN_PROBLEMS = {"drill_drill.gcode": ["error:8", "stop"]}


def make_settings():
    """Machine settings of a WCS tool change with a relative tool probe (as in test_controller_manager)."""
    settings = MagicMock()
    settings.local_path = ""
    machine = MagicMock()
    machine.tool_probe_rel_flag = True
    machine.tool_probe_offset_x_wpos = 10.0
    machine.tool_probe_offset_y_wpos = 20.0
    machine.tool_probe_offset_z_wpos = -5.0
    machine.tool_probe_offset_x_mpos = 10.0
    machine.tool_probe_offset_y_mpos = 20.0
    machine.tool_probe_offset_z_mpos = -5.0
    machine.tool_change_offset_x_mpos = -41.2
    machine.tool_change_offset_y_mpos = -120.88
    machine.tool_change_offset_z_mpos = -1.0
    machine.tool_probe_z_limit = -11.0
    machine.feedrate_xy = 300.0
    machine.feedrate_z = 80.0
    machine.feedrate_probe = 50.0
    machine.hold_on_probe_flag = False
    machine.zeroing_after_probe_flag = False
    machine.safe_z = -1.0
    machine.tool_change_mode = "wcs"
    machine.tool_setter_x = -200.0
    machine.tool_setter_y = -150.0
    machine.tool_setter_rel_flag = False
    machine.tool_probe_backoff = 1.5
    machine.spindle_stop_dwell = 1.0
    machine.spindle_restart_delay = 4.0
    settings.machine_settings = machine
    return settings


@pytest.fixture
def settings():
    return make_settings()


@pytest.fixture
def worker(settings, qapp):
    from controller.controller_manager import ControllerWorker

    return ControllerWorker(queue.Queue(), queue.Queue(), settings)


def stream(worker, gcode_path):
    """Stream a file to the simulator; return the received lines, the simulator and what went wrong."""
    from grbl_simulator import GrblSimulator

    sim = GrblSimulator()
    sim.read_output()
    received = []
    problems = []

    def to_simulator(data):
        data = data if isinstance(data, bytes) else data.encode()
        received.append(data.decode("latin-1"))
        sim.receive(data)

    worker.serial_send_s.connect(to_simulator)

    def on_stop():
        # What the Control tab does (``UiControlTab.stop_send_file``): hold, then soft reset.
        problems.append("stop")
        worker.stop_gcode_file()

    worker.stop_send_s.connect(on_stop)
    worker.line_rejected_s.connect(lambda error, line, number: problems.append(f"{error} at {number}: {line}"))

    def deliver():
        for line in sim.read_output().decode().splitlines(True):
            if line.lower().startswith(("error", "alarm")):
                problems.append(line.strip())
            worker.serialRxQueue.put(line)
            worker.parse_rx_queue()

    # The Control tab's order: load the file, select it (applies or removes alignment and ABL), then Play.
    worker.vectorize_new_gcode_file(str(gcode_path))
    worker.select_active_gcode(str(gcode_path))
    worker.send_gcode_file(str(gcode_path))
    for _ in range(round(MAX_SIMULATED_S / STEP_S)):
        while not worker.serialTxQueue.empty():
            to_simulator(worker.serialTxQueue.get())
        deliver()
        sim.receive(b"?")
        sim.advance(STEP_S)
        deliver()
        if not worker.sending_file and sim.state == "Idle" and sim.planner_blocks == 0:
            break
    else:
        problems.append(f"not finished after {MAX_SIMULATED_S} simulated seconds")
    text = "".join(received)
    # Real-time bytes (soft reset 0x18, overrides 0x90-0xA1, ...) written readably.
    text = "".join(c if c == "\n" or 32 <= ord(c) < 127 else f"<0x{ord(c):02X}>" for c in text)
    return text.splitlines(), sim, problems


@pytest.mark.parametrize("file_name", FILES)
def test_streamed_lines_match_reference(worker, file_name):
    lines, sim, problems = stream(worker, GCODE / file_name)

    assert problems == KNOWN_PROBLEMS.get(file_name, [])
    assert worker.job_aborted is (file_name in KNOWN_PROBLEMS)
    assert sim.state == "Idle"
    assert sim.spindle_running is False

    reference_file = STREAM / (Path(file_name).stem + ".txt")
    if UPDATE:
        reference_file.parent.mkdir(exist_ok=True)
        reference_file.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        pytest.skip(f"reference rewritten: {reference_file.name}")

    assert reference_file.is_file(), f"missing {reference_file}; run with THEANTFARM_UPDATE_REFERENCE=1"
    assert lines == reference_file.read_text(encoding="utf-8").splitlines()
