"""Tests for the macro start flow of the controller worker.

A tool change must start only when the machine has executed every previously
streamed line (every line acknowledged, then the machine reported idle), and a
macro that cannot run must stop the job instead of being silently skipped (the
tool length offset would be wrong).
"""

import logging
import queue
from typing import Any, List, Optional, Tuple
from unittest.mock import MagicMock

import pytest
from PySide6.QtTest import QTest


@pytest.fixture
def settings():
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
def worker(settings, qapp):
    # imported here on purpose: importing the controller package at collection
    # time changes the import order that test_controller_align relies on
    from controller.controller_manager import ControllerWorker

    return ControllerWorker(queue.Queue(), queue.Queue(), settings)


IDLE = "<Idle|MPos:0.000,0.000,0.000|FS:0,0>\n"
RUN = "<Run|MPos:1.000,0.000,0.000|FS:300,0>\n"


def _start_macro(worker):
    """Put the worker in the state where the next file line is processed."""
    worker.ack_lines = worker.sent_lines = 0
    worker.tot_lines = 10
    worker.macro_idle_reports = worker.MACRO_IDLE_REPORTS
    return worker.macro_check("M6")


def _receive(worker, *elements):
    for element in elements:
        worker.serialRxQueue.put(element)
        worker.parse_rx_queue()


def _sent(worker):
    lines = []
    while not worker.serialTxQueue.empty():
        lines.append(worker.serialTxQueue.get())
    return lines


class TestMacroStart:
    def test_regular_line_is_returned_unchanged(self, worker):
        assert worker.macro_check("G21") == "G21"
        assert worker.macro_on is False

    def test_macro_waits_for_the_machine_to_be_idle(self, worker):
        """The M6 line must not be consumed while unacked lines are pending."""
        worker.ack_lines = 1
        worker.sent_lines = 3

        assert worker.macro_check("M6") is None
        assert worker.macro_on is False
        assert worker.wait_tag_decoding is True

    def test_acknowledged_lines_are_not_enough(self, worker):
        """GRBL acknowledges a line when it is queued: the machine may still move."""
        worker.ack_lines = worker.sent_lines = 3

        assert worker.macro_check("M6") is None
        assert worker.macro_on is False
        assert worker.wait_tag_decoding is True

    def test_macro_starts_when_the_machine_is_idle(self, worker):
        assert _start_macro(worker) == "$#\n"
        assert worker.macro_on is True
        assert worker.macro_obj is not None
        assert worker.macro_obj.ok is True
        assert worker.wait_tag_decoding is False
        # the $# line is sent in addition to the file lines
        assert worker.tot_lines == 11

    def test_macro_lines_are_streamed_and_the_file_goes_on(self, worker):
        _start_macro(worker)

        first_line = worker.get_next_macro_line()
        assert first_line.rstrip("\n") == "(The Ant Tool Change)"

        worker.macro_obj.id = len(worker.macro_obj.macro_lines)
        assert worker.get_next_macro_line() is None
        assert worker.job_aborted is False


class TestBrokenMacro:
    @pytest.fixture
    def broken_macro_folder(self, tmp_path):
        macros = tmp_path / "macros"
        macros.mkdir()
        (macros / "tool_change_wcs.gcode").write_text("G01 Z@NOT_A_TAG@\n", encoding="utf-8")
        return tmp_path

    def test_broken_template_aborts_the_job(self, worker, broken_macro_folder):
        worker.settings.local_path = str(broken_macro_folder)
        messages = []
        worker.update_console_text_s.connect(messages.append)

        assert _start_macro(worker) is None

        assert worker.job_aborted is True
        assert worker.macro_on is False
        assert worker.macro_obj is None
        assert worker.sending_file is False
        assert messages and "NOT_A_TAG" in messages[-1]

    def test_no_macro_line_is_streamed_after_the_abort(self, worker, broken_macro_folder):
        worker.settings.local_path = str(broken_macro_folder)
        _start_macro(worker)

        assert worker.get_next_macro_line() is None
        assert worker.job_aborted is True

    def test_unresolvable_line_mid_macro_aborts_the_job(self, worker):
        _start_macro(worker)
        worker.macro_obj.macro_lines = ["G01 Z@NOT_A_TAG@"]
        worker.macro_obj.id = 0

        assert worker.get_next_macro_line() is None
        assert worker.job_aborted is True
        assert worker.macro_on is False

    def test_file_streaming_stops_when_the_macro_is_broken(self, worker, broken_macro_folder, qapp):
        worker.settings.local_path = str(broken_macro_folder)
        worker.send_gcode_lines(["G21", "M6", "G00 X10"])

        # the first line is streamed and the machine acknowledges it
        assert worker.serialTxQueue.qsize() == 1
        assert worker.job_aborted is False

        _receive(worker, "ok\n", IDLE, IDLE)

        # the M6 line is reached, the machine is idle, the macro cannot start and the job is stopped
        assert worker.job_aborted is True
        assert worker.sending_file is False
        assert worker.content_line == 1  # the M6 line has not been consumed
        assert worker.serialTxQueue.qsize() == 1  # nothing else has been queued


JOB = [
    "G21\n",
    "M3 S1000.0\n",
    "G0 X1.000 Y1.000 Z1.000\n",
    "G1 F100.0\n",
    "G1 X1.000 Y1.000 Z-0.100\n",
    "G1 F300.0\n",
    "G1 X2.000 Y1.000 Z-0.100\n",
    "G1 X2.000 Y2.000 Z-0.100\n",
    "G1 X3.000 Y2.000 Z-0.100\n",
    "G1 X3.000 Y3.000 Z-0.100\n",
    "G1 X4.000 Y3.000 Z-0.100\n",
    "G1 X4.000 Y4.000 Z-0.100\n",
    "G0 X4.000 Y4.000 Z1.000\n",
    "M5\n",
]
FEED_HOLD = b"!"
CYCLE_START = b"~"
SOFT_RESET = b"\030"
SPINDLE_STOP_TOGGLE = b"\x9e"
STATUS_LINE = "<{}|MPos:0.000,0.000,0.000|FS:0,0|WCO:0.000,0.000,0.000>\n"


def _wait_for_cycle_start(rig: "StreamRig", timeout_ms: int = 2000) -> None:
    """Process events until the delayed cycle start of a resume is sent."""
    waited = 0
    while CYCLE_START not in rig.realtime and waited < timeout_ms:
        QTest.qWait(5)
        waited += 5


class StreamRig:
    """Drive the real streaming code with the responses of the machine."""

    def __init__(
        self, worker: Any, lines: Optional[List[str]] = None, line_numbers: Optional[List[int]] = None
    ) -> None:
        self.worker = worker
        self.stops: List[int] = []
        self.console: List[str] = []
        self.prompts: List[Tuple[str, str, int]] = []
        self.realtime: List[bytes] = []
        worker.stop_send_s.connect(lambda: self.stops.append(1))
        worker.update_console_text_s.connect(self.console.append)
        worker.line_rejected_s.connect(lambda error, line, number: self.prompts.append((error, line, number)))
        worker.serial_send_s.connect(self.realtime.append)
        if lines is not None:
            worker.send_gcode_lines(list(lines), line_numbers)

    def feed(self, *responses: str) -> None:
        for response in responses:
            self.worker.serialRxQueue.put(response)
            self.worker.parse_rx_queue()

    def run_until_line(self, line_index: int) -> None:
        self.feed(*["ok\n"] * line_index)

    def status(self, state: str) -> None:
        self.feed(STATUS_LINE.format(state))

    def hold_and_prompt(self, line_index: int = 7) -> None:
        self.run_until_line(line_index)
        self.feed("error:20\n")
        self.status("Hold:0")

    def sent(self) -> List[str]:
        lines = []
        while not self.worker.serialTxQueue.empty():
            lines.append(self.worker.serialTxQueue.get())
        return lines


class TestRejectedLine:
    """A line rejected by the machine holds the job until the user decides."""

    @pytest.mark.parametrize("line_index", range(len(JOB)))
    def test_any_line_holds_the_machine(self, worker, line_index):
        rig = StreamRig(worker, JOB)
        rig.run_until_line(line_index)

        rig.feed("error:20\n")

        assert rig.realtime == [FEED_HOLD]
        assert rig.sent()[-1] == JOB[line_index]
        assert worker.sending_file is True
        assert worker.job_aborted is False
        assert rig.stops == []

    def test_prompt_and_spindle_stop_wait_for_the_end_of_the_hold(self, worker):
        rig = StreamRig(worker, JOB)
        rig.run_until_line(7)
        rig.feed("error:20\n")

        rig.status("Hold:1")
        assert rig.prompts == []
        assert rig.realtime == [FEED_HOLD]

        rig.status("Hold:0")
        assert rig.prompts == [("error:20", JOB[7].strip(), 8)]
        assert rig.realtime == [FEED_HOLD, SPINDLE_STOP_TOGGLE]

    def test_prompt_and_console_give_the_line_number_of_the_file(self, worker):
        file_lines = [2 * number + 10 for number in range(len(JOB))]
        rig = StreamRig(worker, JOB, file_lines)
        rig.run_until_line(7)

        rig.feed("error:20\n")
        rig.status("Hold:0")

        assert rig.prompts == [("error:20", JOB[7].strip(), file_lines[7])]
        assert any(message.startswith(f"Line {file_lines[7]} rejected") for message in rig.console)

    def test_line_number_follows_the_job_after_resuming(self, worker):
        worker.settings.machine_settings.spindle_restart_delay = 0.001
        file_lines = [3 * number + 1 for number in range(len(JOB))]
        rig = StreamRig(worker, JOB, file_lines)
        rig.hold_and_prompt(3)
        worker.resume_after_rejected_line()
        _wait_for_cycle_start(rig)

        rig.feed("ok\n", "ok\n", "error:20\n")
        rig.status("Hold:0")

        assert rig.prompts[-1] == ("error:20", JOB[6].strip(), file_lines[6])

    def test_spindle_toggle_is_sent_only_once(self, worker):
        rig = StreamRig(worker, JOB)
        rig.hold_and_prompt()

        rig.status("Hold:0")
        rig.status("Hold:0")

        assert rig.realtime == [FEED_HOLD, SPINDLE_STOP_TOGGLE]
        assert len(rig.prompts) == 1

    def test_ok_during_the_hold_does_not_advance_the_job(self, worker):
        rig = StreamRig(worker, JOB)
        rig.hold_and_prompt()
        rig.sent()

        rig.feed("ok\n", "error:20\n")

        assert rig.sent() == []
        assert rig.realtime == [FEED_HOLD, SPINDLE_STOP_TOGGLE]

    def test_error_without_a_job_changes_nothing(self, worker):
        rig = StreamRig(worker)

        rig.feed("error:20\n")

        assert rig.realtime == []
        assert worker.job_aborted is False
        assert rig.stops == []

    def test_locked_machine_stops_the_job(self, worker):
        rig = StreamRig(worker, JOB)
        rig.run_until_line(7)

        rig.feed("error:9\n")

        assert worker.job_aborted is True
        assert rig.stops == [1]
        assert rig.realtime == []
        assert any("on line 8:" in message for message in rig.console)

    def test_rejected_macro_line_stops_the_job(self, worker):
        rig = StreamRig(worker, ["G21\n", "M6\n", "G1 X1.000 Y1.000 Z-0.100\n"])
        rig.feed("ok\n")
        rig.status("Idle")
        rig.status("Idle")
        assert rig.sent()[-1] == "$#\n"

        rig.feed("error:20\n")

        assert worker.job_aborted is True
        assert worker.macro_on is False
        assert rig.stops == [1]

    def test_pause_button_cannot_release_the_hold(self, worker):
        rig = StreamRig(worker, JOB)
        rig.run_until_line(7)
        rig.feed("error:20\n")
        rig.status("Hold:1")

        worker.pause_resume()

        assert rig.realtime == [FEED_HOLD]

    def test_alarm_during_the_hold_stops_the_job(self, worker):
        rig = StreamRig(worker, JOB)
        rig.hold_and_prompt()

        rig.feed("ALARM:1\n")

        assert worker.job_aborted is True
        assert worker.rejected_line_pending is False
        assert rig.stops == [1]

    def test_disconnection_clears_the_hold(self, worker):
        worker.poll_timer = MagicMock()
        rig = StreamRig(worker, JOB)
        rig.hold_and_prompt()

        worker.on_controller_connection(False)

        assert worker.rejected_line_pending is False


class TestResumeAfterRejectedLine:
    @pytest.fixture
    def rig(self, worker):
        worker.settings.machine_settings.spindle_restart_delay = 0.001
        rig = StreamRig(worker, JOB)
        rig.hold_and_prompt()
        return rig

    def test_spindle_restarts_before_any_motion(self, worker, rig):
        rig.sent()
        worker.settings.machine_settings.spindle_restart_delay = 60.0

        worker.resume_after_rejected_line()

        assert rig.realtime == [FEED_HOLD, SPINDLE_STOP_TOGGLE, SPINDLE_STOP_TOGGLE]
        assert rig.sent() == []

    def test_cycle_start_waits_for_the_spindle_restart_delay_setting(self, worker, rig, monkeypatch):
        delays = []
        monkeypatch.setattr("controller.controller_manager.QTimer.singleShot", lambda ms, callback: delays.append(ms))
        worker.settings.machine_settings.spindle_restart_delay = 2.5

        worker.resume_after_rejected_line()

        assert delays == [2500]
        assert CYCLE_START not in rig.realtime

    def test_job_continues_without_the_rejected_line(self, worker, rig):
        rig.sent()

        worker.resume_after_rejected_line()
        _wait_for_cycle_start(rig)

        assert rig.realtime == [FEED_HOLD, SPINDLE_STOP_TOGGLE, SPINDLE_STOP_TOGGLE, CYCLE_START]
        assert rig.sent() == [JOB[8]]
        assert worker.rejected_line_pending is False

    def test_job_finishes_after_resuming(self, worker, rig):
        worker.resume_after_rejected_line()
        _wait_for_cycle_start(rig)

        rig.feed(*["ok\n"] * (len(JOB) - 8))
        rig.status("Idle")

        assert rig.sent() == JOB
        assert rig.stops == [1]
        assert worker.job_aborted is False

    def test_rejected_last_line_ends_the_job_after_resuming(self, worker):
        worker.settings.machine_settings.spindle_restart_delay = 0.001
        rig = StreamRig(worker, JOB)
        rig.hold_and_prompt(len(JOB) - 1)

        worker.resume_after_rejected_line()
        _wait_for_cycle_start(rig)
        rig.status("Idle")

        assert rig.stops == [1]

    def test_resume_is_ignored_before_the_prompt(self, worker):
        rig = StreamRig(worker, JOB)
        rig.run_until_line(7)
        rig.feed("error:20\n")

        worker.resume_after_rejected_line()

        assert rig.realtime == [FEED_HOLD]

    def test_second_resume_is_ignored(self, worker, rig):
        worker.resume_after_rejected_line()
        worker.resume_after_rejected_line()
        _wait_for_cycle_start(rig)

        assert rig.realtime.count(SPINDLE_STOP_TOGGLE) == 2
        assert rig.realtime.count(CYCLE_START) == 1

    def test_stop_during_the_spindle_restart_cancels_the_resume(self, worker, rig):
        rig.sent()
        worker.resume_after_rejected_line()

        worker.stop_gcode_file()
        QTest.qWait(20)

        assert CYCLE_START not in rig.realtime
        assert rig.sent() == []
        assert worker.rejected_line_pending is False

    def test_stop_from_the_prompt_resets_the_machine(self, worker, rig):
        worker.stop_gcode_file()
        rig.status("Hold:0")
        rig.status("Hold:0")

        assert rig.realtime[-2:] == [FEED_HOLD, SOFT_RESET]
        assert worker.rejected_line_pending is False
        assert worker.buffered_cmds == []
        assert worker.cmds_to_ack == 0


class TestAlarm:
    def test_alarm_always_resets_the_machine(self, worker):
        rig = StreamRig(worker)
        worker.send_soft_reset = False
        worker.send_gcode_lines(["G21\n", "M3 S1000.0\n"])

        rig.feed("ALARM:1\n")
        worker.stop_gcode_file()
        rig.status("Alarm")
        rig.status("Alarm")

        assert rig.realtime == [FEED_HOLD, SOFT_RESET]

    def test_alarm_during_the_job_stops_it(self, worker):
        rig = StreamRig(worker, JOB)
        rig.run_until_line(7)

        rig.feed("ALARM:1\n")

        assert worker.job_aborted is True
        assert worker.sending_file is False
        assert rig.stops == [1]
        assert any("ALARM:1" in message and "job stopped" in message.lower() for message in rig.console)

    def test_alarm_while_waiting_for_the_last_moves_stops_the_job(self, worker):
        rig = StreamRig(worker, JOB)
        rig.feed(*["ok\n"] * len(JOB))
        assert worker.eof_wait_for_idle is True

        rig.feed("ALARM:1\n")

        assert worker.eof_wait_for_idle is False
        assert rig.stops == [1]

    def test_alarm_without_a_job_changes_nothing(self, worker):
        rig = StreamRig(worker)

        rig.feed("ALARM:1\n")

        assert worker.job_aborted is False
        assert rig.stops == []
        assert "ALARM:1\n" in rig.console

    def test_an_error_9_after_the_alarm_is_only_shown(self, worker):
        rig = StreamRig(worker, JOB)
        rig.run_until_line(7)

        rig.feed("ALARM:5\n", "error:9\n", "error:9\n")

        assert rig.stops == [1]
        assert rig.prompts == []
        assert len([text for text in rig.console if "Job stopped" in text]) == 1
        assert not any("Machine locked" in text for text in rig.console)
        assert rig.console.count("error:9\n") == 2


class TestLineTooLong:
    LONG_LINE = "G1 X1 ; " + "c" * 130 + "\n"

    def test_job_is_refused_before_anything_is_sent(self, worker):
        rig = StreamRig(worker, ["G21\n", self.LONG_LINE, "M5\n"])

        assert rig.sent() == []
        assert worker.sending_file is False
        assert rig.stops == [1]
        assert any("Line 2" in message for message in rig.console)

    def test_refusal_gives_the_line_number_of_the_file(self, worker):
        rig = StreamRig(worker, ["G21\n", self.LONG_LINE, "M5\n"], [1, 5, 6])

        assert any("Line 5 is too long" in message for message in rig.console)

    def test_refused_job_does_not_reset_the_machine(self, worker, qapp):
        rig = StreamRig(worker)

        worker.send_gcode_lines([self.LONG_LINE])
        worker.stop_gcode_file()

        assert rig.realtime == []
        assert rig.stops == [1]
        assert worker.send_soft_reset is True


class TestToolChangeSettings:
    """The tool change procedure settings reach the macro configuration."""

    def test_update_gerber_cfg_passes_the_procedure_settings(self, worker):
        settings = worker.settings.machine_settings
        settings.safe_z = 12.5
        settings.tool_change_mode = "setter"
        settings.tool_setter_x = -200.0
        settings.tool_setter_y = -150.5
        settings.tool_setter_rel_flag = False
        settings.tool_probe_backoff = 2.0
        settings.spindle_stop_dwell = 3.0

        worker.update_gerber_cfg()

        cfg = worker.gcr.cfg
        assert cfg["safe_pos"] == (0.0, 0.0, 12.5)
        assert cfg["tool_change_mode"] == "setter"
        assert cfg["tool_setter_pos"] == (-200.0, -150.5)
        assert cfg["tool_setter_working"] is False
        assert cfg["tool_probe_backoff"] == 2.0
        assert cfg["spindle_stop_dwell"] == 3.0

    def test_the_macro_configuration_matches_the_settings(self, worker):
        settings = worker.settings.machine_settings
        settings.tool_change_mode = "tlo"
        settings.safe_z = 5.0

        worker.update_gerber_cfg()

        assert worker.gcr.macro.get_mode("M6") == "tlo"
        assert worker.gcr.macro.cfg["safe_pos"] == (0.0, 0.0, 5.0)

    def test_an_invalid_mode_is_rejected_by_the_macro(self, worker):
        from shape_core.macros_manager import MacroError

        worker.settings.machine_settings.tool_change_mode = "not_a_mode"
        worker.update_gerber_cfg()

        with pytest.raises(MacroError, match="available modes"):
            worker.gcr.macro.get_macro_string("M6")


class TestStopTimers:
    """Each timer is stopped from its own thread when the application closes."""

    def test_only_the_timers_of_the_calling_thread_are_stopped(self, worker):
        worker.init_timers()
        worker.progress_timer = MagicMock()
        worker.progress_timer.thread.return_value = object()
        worker.poll_timer.start()

        worker.stop_timers()

        assert not worker.poll_timer.isActive()
        assert not worker.camera_timer.isActive()
        worker.progress_timer.stop.assert_not_called()

    def test_job_timer_is_stopped_in_the_control_thread_without_a_warning(self, worker):
        from PySide6.QtCore import Qt, QThread, QTimer, qInstallMessageHandler

        thread = QThread()
        worker.moveToThread(thread)
        thread.finished.connect(worker.stop_timers, Qt.DirectConnection)
        thread.start()
        started = []

        def start_job_timer():
            worker.progress_timer = QTimer()
            worker.progress_timer.start(500)
            started.append(1)

        warnings = []
        previous = qInstallMessageHandler(lambda mode, context, message: warnings.append(message))
        try:
            QTimer.singleShot(0, worker, start_job_timer)  # runs in the control thread, as a job start
            for _ in range(400):
                if started:
                    break
                QTest.qWait(5)
            assert worker.progress_timer.isActive()
            assert worker.progress_timer.thread() is thread

            thread.quit()
            assert thread.wait(2000)
            assert not worker.progress_timer.isActive()
            worker.progress_timer = None  # destroyed here, in the GUI thread, as at the exit of the app
        finally:
            qInstallMessageHandler(previous)

        assert [message for message in warnings if "Timer" in message] == []


class TestStopJobForClose:
    def test_machine_is_reset_also_during_a_tool_change(self, worker):
        rig = StreamRig(worker, JOB)
        worker.send_soft_reset = False  # as during a tool change or a long user command

        worker.stop_job_for_close()
        rig.status("Hold:0")
        rig.status("Hold:0")

        assert rig.realtime == [FEED_HOLD, SOFT_RESET]
        assert worker.sending_file is False


class TestStopWaitsForTheHold:
    """A stop holds the machine and resets it only once it has stopped (#112)."""

    @pytest.fixture
    def rig(self, worker):
        rig = StreamRig(worker, JOB)
        rig.run_until_line(4)
        rig.dones = []
        worker.stop_done_s.connect(lambda: rig.dones.append(1))
        return rig

    def test_the_stop_holds_the_machine_without_a_reset(self, worker, rig):
        worker.stop_gcode_file()

        assert rig.realtime == [FEED_HOLD]
        assert worker.reset_pending is True
        assert rig.dones == []

    @pytest.mark.parametrize("state", ["Run", "Jog", "Hold:1"])
    def test_no_reset_while_the_machine_moves(self, worker, rig, state):
        worker.stop_gcode_file()

        for _ in range(5):
            rig.status(state)

        assert rig.realtime == [FEED_HOLD]
        assert rig.dones == []

    @pytest.mark.parametrize("state", ["Hold:0", "Idle", "Alarm", "Door:0", "Home", "Check"])
    def test_a_stopped_machine_is_reset_once(self, worker, rig, state):
        worker.stop_gcode_file()

        rig.status("Hold:1")
        rig.status(state)
        rig.status(state)
        rig.status(state)

        assert rig.realtime == [FEED_HOLD, SOFT_RESET]
        assert worker.reset_pending is False
        assert rig.dones == [1]

    def test_the_first_report_after_the_hold_is_skipped(self, worker, rig):
        worker.stop_gcode_file()

        rig.status("Idle")

        assert rig.realtime == [FEED_HOLD]

    def test_a_second_stop_does_not_add_a_reset(self, worker, rig):
        worker.stop_gcode_file()
        rig.status("Hold:1")
        worker.stop_gcode_file()

        rig.status("Hold:0")
        rig.status("Hold:0")

        assert rig.realtime == [FEED_HOLD, FEED_HOLD, SOFT_RESET]
        assert rig.dones == [1]

    def test_the_timeout_resets_without_a_report(self, worker, rig):
        worker.STOP_RESET_TIMEOUT_MS = 50
        worker.stop_gcode_file()

        QTest.qWait(150)

        assert rig.realtime == [FEED_HOLD, SOFT_RESET]
        assert rig.dones == [1]
        assert any("position may be lost" in text for text in rig.console)

    def test_the_timeout_does_not_follow_a_reset(self, worker, rig):
        worker.STOP_RESET_TIMEOUT_MS = 50
        worker.stop_gcode_file()
        rig.status("Hold:0")
        rig.status("Hold:0")

        QTest.qWait(150)

        assert rig.realtime == [FEED_HOLD, SOFT_RESET]
        assert rig.dones == [1]

    def test_a_stop_without_a_reset_ends_at_once(self, worker, rig):
        worker.send_soft_reset = False

        worker.stop_gcode_file()

        assert rig.realtime == []
        assert worker.reset_pending is False
        assert rig.dones == [1]

    def test_a_disconnection_ends_the_stop_without_a_reset(self, worker, rig):
        worker.init_timers()
        worker.stop_gcode_file()

        worker.on_controller_connection(False)
        rig.status("Hold:0")
        rig.status("Hold:0")

        assert rig.realtime == [FEED_HOLD]
        assert rig.dones == [1]

    def test_the_reset_logs_the_state_that_allowed_it(self, worker, rig, caplog):
        worker.stop_gcode_file()

        with caplog.at_level(logging.INFO, logger="controller.controller_manager"):
            rig.status("Hold:1")
            rig.status("Hold:0")

        assert "Machine stopped (Hold:0): soft reset" in caplog.messages


class TestJobEndsOnDisconnection:
    """A job is never resumed after a disconnection (#146)."""

    @pytest.fixture
    def rig(self, worker):
        worker.init_timers()
        rig = StreamRig(worker, JOB)
        rig.run_until_line(4)
        rig.sent()
        return rig

    @staticmethod
    def _reconnect(worker) -> None:
        worker.on_controller_connection(False)
        worker.on_controller_connection(True)

    def test_an_answer_after_a_reconnection_sends_no_line(self, worker, rig):
        self._reconnect(worker)

        rig.feed("ok\n", "ok\n")

        assert rig.sent() == []
        assert worker.sending_file is False

    def test_the_elapsed_time_stops(self, worker, rig):
        assert worker.progress_timer.isActive()

        worker.on_controller_connection(False)

        assert not worker.progress_timer.isActive()

    def test_the_user_is_told_and_the_machine_gets_nothing(self, worker, rig):
        worker.on_controller_connection(False)

        assert rig.console[-1] == "Connection closed. Job ended."
        assert rig.realtime == []

    def test_nothing_is_told_without_a_job(self, worker):
        worker.init_timers()
        rig = StreamRig(worker)

        worker.on_controller_connection(False)

        assert rig.console == []

    def test_a_job_waiting_for_the_end_of_the_moves_does_not_stop_the_machine_later(self, worker, rig):
        rig.feed(*["ok\n"] * len(JOB))
        assert worker.eof_wait_for_idle is True

        self._reconnect(worker)
        rig.status("Idle")

        assert rig.stops == []
        assert worker.eof_wait_for_idle is False

    def test_a_tool_change_does_not_go_on(self, worker):
        worker.init_timers()
        rig = StreamRig(worker, ["M6\n", "G0 X1.000\n"])
        rig.status("Idle")
        rig.status("Idle")
        rig.feed("ok\n")
        assert worker.macro_on is True
        rig.sent()

        self._reconnect(worker)
        rig.feed("ok\n")

        assert worker.macro_on is False
        assert rig.sent() == []

    def test_the_stop_of_the_next_job_resets_the_machine_after_a_tool_change(self, worker, rig):
        worker.send_soft_reset = False  # as during a tool change

        worker.on_controller_connection(False)

        assert worker.send_soft_reset is True

    def test_the_next_job_starts_from_its_first_line(self, worker, rig):
        self._reconnect(worker)

        worker.send_gcode_lines(list(JOB))
        rig.feed("ok\n")

        assert rig.sent() == JOB[:2]
        assert worker.buffered_cmds == [JOB[1]]
        assert worker.buffered_line_numbers == [2]


class TestStateChangeLog:
    """The machine state is logged when it changes, not on every status report."""

    def test_only_the_changes_are_logged(self, worker, caplog):
        rig = StreamRig(worker, JOB)

        with caplog.at_level(logging.DEBUG, logger="controller.controller_manager"):
            for state in ["Idle", "Idle", "Run", "Run", "Hold:1", "Hold:0", "Hold:0"]:
                rig.status(state)

        changes = [message for message in caplog.messages if message.startswith("Machine state:")]
        assert changes == [
            "Machine state: - -> Idle",
            "Machine state: Idle -> Run",
            "Machine state: Run -> Hold:1",
            "Machine state: Hold:1 -> Hold:0",
        ]

    def test_the_state_is_logged_again_after_a_reconnection(self, worker, caplog):
        rig = StreamRig(worker, JOB)
        worker.init_timers()
        rig.status("Idle")

        worker.on_controller_connection(False)
        with caplog.at_level(logging.DEBUG, logger="controller.controller_manager"):
            rig.status("Idle")

        assert "Machine state: - -> Idle" in caplog.messages


class TestHomingTracking:
    """The Control tab warns before a tool change on a machine not homed since the connection."""

    def test_a_new_worker_is_not_homed(self, worker):
        assert worker.homed is False

    def test_a_tool_change_is_not_blocked_by_the_homing(self, worker):
        assert _start_macro(worker) == "$#\n"

    def test_the_ok_of_the_homing_button_homes_the_machine(self, worker):
        rig = StreamRig(worker)

        worker.execute_user_interface_cmd("homing", (None, None, None))
        assert worker.homed is False
        rig.feed("ok\n")

        assert worker.homed is True

    def test_homing_typed_in_the_terminal_counts(self, worker):
        rig = StreamRig(worker)

        worker.execute_gcode_cmd("$h\n")
        rig.feed("ok\n")

        assert worker.homed is True

    def test_an_ok_without_homing_does_not_home(self, worker):
        rig = StreamRig(worker)

        worker.execute_gcode_cmd("$X\n")
        rig.feed("ok\n")

        assert worker.homed is False

    def test_a_homing_cycle_seen_in_the_status_counts(self, worker):
        rig = StreamRig(worker)

        rig.status("Idle")
        assert worker.homed is False
        rig.status("Home")
        rig.status("Idle")

        assert worker.homed is True

    def test_a_homing_that_ends_in_an_alarm_does_not_count(self, worker):
        rig = StreamRig(worker)

        worker.execute_user_interface_cmd("homing", (None, None, None))
        rig.status("Home")
        rig.feed("ALARM:9\n")
        rig.status("Alarm")
        rig.feed("ok\n")

        assert worker.homed is False

    @pytest.mark.parametrize("alarm", ["ALARM:1", "ALARM:2", "ALARM:3", "ALARM:6", "ALARM:8"])
    def test_an_alarm_that_loses_the_position_forgets_the_homing(self, worker, alarm, caplog):
        worker.homed = True
        rig = StreamRig(worker)

        with caplog.at_level(logging.INFO, logger="controller.controller_manager"):
            rig.feed(alarm + "\n")

        assert worker.homed is False
        assert f"Homing lost ({alarm})" in caplog.text

    @pytest.mark.parametrize("alarm", ["ALARM:4", "ALARM:5"])
    def test_a_failed_probe_keeps_the_homing(self, worker, alarm):
        worker.homed = True
        StreamRig(worker).feed(alarm + "\n")

        assert worker.homed is True

    @pytest.mark.parametrize("connected", [True, False])
    def test_a_connection_change_forgets_the_homing(self, worker, connected):
        worker.homed = True
        worker.init_timers()

        worker.on_controller_connection(connected)

        assert worker.homed is False

    def test_the_homing_is_logged_once(self, worker, caplog):
        rig = StreamRig(worker)

        with caplog.at_level(logging.INFO, logger="controller.controller_manager"):
            rig.status("Home")
            rig.status("Idle")
            rig.status("Home")
            rig.status("Idle")

        assert caplog.messages.count("Machine homed") == 1


class TestHomingOnTheSimulator:
    """A real homing cycle of a GRBL-like controller is seen as a homing."""

    def test_the_homing_button_homes_the_machine(self, worker):
        from TheAntFarm.grbl_simulator import GrblSimulator

        sim = GrblSimulator()
        sim.read_output()
        worker.serial_send_s.connect(lambda data: sim.receive(data if isinstance(data, bytes) else data.encode()))

        def poll():
            sim.receive(b"?")
            for line in sim.read_output().decode().splitlines():
                worker.serialRxQueue.put(line + "\n")
                worker.parse_rx_queue()

        sim.receive(b"G0 X-20 Y-20 Z-3\n")
        for _ in range(50):
            sim.advance(0.5)
            poll()
        worker.execute_user_interface_cmd("homing", (None, None, None))
        states = []
        for _ in range(100):
            sim.advance(0.1)
            poll()
            states.append(worker.control_controller.status)
            if worker.homed:
                break

        assert "Home" in states
        assert worker.homed is True


PROBE_MISS_JOB = [
    "G21\n",
    "G90\n",
    "G0 X0.000 Y0.000 Z0.000\n",
    "G38.2 Z-2.000 F100.0\n",
    "G0 Z1.000\n",
    "G0 X5.000\n",
    "G0 Y5.000\n",
    "G0 X0.000\n",
    "M5\n",
]

TOOL_CHANGE_JOB = ["G21\n", "G90\n", "T2\n", "M6\n", "G0 X6.000 Y2.000 Z1.000\n", "M5\n"]


class TestAlarmWhileStreamingOnTheSimulator:
    """A failed probe raises ALARM:5; a locked machine answers error:9. Both stop the job once."""

    STEP_S = 0.05

    def _run(self, worker, lines, probe_contact_z=-5.0, locked=False, seconds=60.0):
        from grbl_simulator import GrblSimulator

        sim = GrblSimulator(probe_contact_z=probe_contact_z)
        if locked:
            sim.state = "Alarm"
        self.console: List[str] = []
        self.stops: List[int] = []
        self.prompts: List[Tuple[str, str, int]] = []

        def to_simulator(data):
            sim.receive(data if isinstance(data, bytes) else data.encode())

        def on_stop():
            self.stops.append(1)
            worker.stop_gcode_file()

        worker.serial_send_s.connect(to_simulator)
        worker.update_console_text_s.connect(self.console.append)
        worker.stop_send_s.connect(on_stop)
        worker.line_rejected_s.connect(lambda error, line, number: self.prompts.append((error, line, number)))

        def deliver():
            for line in sim.read_output().decode().splitlines(True):
                worker.serialRxQueue.put(line)
                worker.parse_rx_queue()

        worker.send_gcode_lines(list(lines))
        for _ in range(round(seconds / self.STEP_S)):
            while not worker.serialTxQueue.empty():
                to_simulator(worker.serialTxQueue.get())
            deliver()
            sim.receive(b"?")
            sim.advance(self.STEP_S)
            deliver()
        return sim

    def test_a_missed_probe_stops_the_job_once(self, worker):
        self._run(worker, PROBE_MISS_JOB)

        assert self.stops == [1]
        assert worker.job_aborted is True
        assert worker.sending_file is False
        assert any("Machine alarm (ALARM:5)" in text for text in self.console)
        assert len([text for text in self.console if "Job stopped" in text]) == 1

    def test_no_line_is_queued_behind_the_probe(self, worker):
        self._run(worker, PROBE_MISS_JOB)

        assert PROBE_MISS_JOB[4] not in self.console
        assert not any(text.strip().lower() == "error:9" for text in self.console)

    def test_a_missed_probe_in_the_tool_change_stops_the_job_once(self, worker):
        self._run(worker, TOOL_CHANGE_JOB, probe_contact_z=-50.0)

        assert self.stops == [1]
        assert worker.job_aborted is True
        assert worker.macro_on is False
        assert self.prompts == []
        assert any("Machine alarm (ALARM:5)" in text for text in self.console)
        assert len([text for text in self.console if "Job stopped" in text]) == 1

    def test_a_job_on_a_locked_machine_stops_at_the_first_line(self, worker):
        self._run(worker, PROBE_MISS_JOB, locked=True)

        assert self.stops == [1]
        assert any("Machine locked (error:9) on line 1" in text for text in self.console)
        assert self.prompts == []


OV_STATUS = "<Run|MPos:0.000,0.000,0.000|FS:300,1000|Ov:{},{},{}>\n"


class TestSetOverride:
    """A feed or spindle override moves one GRBL step per report, until the machine reports the target."""

    def report(self, rig, feed=100, rapid=100, spindle=100):
        rig.feed(OV_STATUS.format(feed, rapid, spindle))

    def test_the_value_is_unknown_so_it_starts_from_100(self, worker):
        rig = StreamRig(worker)

        worker.set_override("feed", 85)

        assert rig.realtime == [b"\x90"]

    def test_the_feed_steps_down_by_tens_then_ones(self, worker):
        rig = StreamRig(worker)
        self.report(rig)
        rig.realtime.clear()

        worker.set_override("feed", 75)
        for feed in (90, 80, 79, 78, 77, 76, 75, 75):
            self.report(rig, feed=feed)

        assert rig.realtime == [b"\x92", b"\x92", b"\x94", b"\x94", b"\x94", b"\x94", b"\x94"]
        assert worker.override_targets == {}

    def test_the_spindle_steps_up(self, worker):
        rig = StreamRig(worker)
        self.report(rig)
        rig.realtime.clear()

        worker.set_override("spindle", 112)
        self.report(rig, spindle=110)
        self.report(rig, spindle=111)
        self.report(rig, spindle=112)

        assert rig.realtime == [b"\x9a", b"\x9c", b"\x9c"]

    def test_a_report_without_the_overrides_sends_nothing(self, worker):
        rig = StreamRig(worker)
        self.report(rig)
        worker.set_override("feed", 120)
        rig.realtime.clear()

        rig.feed("<Run|MPos:0.000,0.000,0.000|FS:300,1000>\n")

        assert rig.realtime == []

    def test_a_stale_report_is_corrected(self, worker):
        rig = StreamRig(worker)
        self.report(rig)
        rig.realtime.clear()

        worker.set_override("feed", 90)
        self.report(rig, feed=100)
        self.report(rig, feed=80)
        self.report(rig, feed=90)

        assert rig.realtime == [b"\x92", b"\x92", b"\x91"]
        assert worker.override_targets == {}

    @pytest.mark.parametrize("value, target", [(5, 10), (250, 200)])
    def test_the_target_is_kept_in_the_grbl_range(self, worker, value, target):
        StreamRig(worker)

        worker.set_override("feed", value)

        assert worker.override_targets == {"feed": target}

    @pytest.mark.parametrize("value, byte", [(100, b"\x95"), (50, b"\x96"), (25, b"\x97")])
    def test_the_rapid_override_is_one_byte(self, worker, value, byte):
        rig = StreamRig(worker)

        worker.set_override("rapid", value)

        assert rig.realtime == [byte]
        assert worker.override_targets == {}

    def test_a_job_goes_on_while_the_override_changes(self, worker):
        rig = StreamRig(worker, JOB)
        rig.sent()
        self.report(rig)

        worker.set_override("feed", 50)

        assert worker.sending_file is True
        rig.feed("ok\n")
        assert rig.sent() != []

    def test_disconnecting_forgets_the_targets(self, worker):
        worker.init_timers()
        rig = StreamRig(worker)
        worker.set_override("feed", 50)

        worker.on_controller_connection(False)
        self.report(rig)

        assert worker.override_targets == {}

    @pytest.mark.parametrize("kind, value", [("coolant", 100), ("rapid", 75)])
    def test_an_invalid_override_sends_nothing(self, worker, caplog, kind, value):
        rig = StreamRig(worker)

        worker.set_override(kind, value)

        assert rig.realtime == []
        assert worker.override_targets == {}
        assert "override" in caplog.text


class TestOverrideOnTheSimulator:
    """The stepping reaches the target with the override reports of a GRBL-like controller."""

    @pytest.mark.parametrize("kind, target", [("feed", 37), ("feed", 200), ("spindle", 10), ("spindle", 154)])
    def test_the_target_is_reached(self, worker, kind, target):
        from TheAntFarm.grbl_simulator import GrblSimulator

        sim = GrblSimulator()
        sim.read_output()
        worker.serial_send_s.connect(sim.receive)

        def poll():
            sim.receive(b"?")
            for line in sim.read_output().decode().splitlines():
                if line.startswith("<"):
                    worker.serialRxQueue.put(line + "\n")
                    worker.parse_rx_queue()

        poll()
        worker.set_override(kind, target)
        for _ in range(100):
            poll()
            if not worker.override_targets:
                break

        assert worker.override_targets == {}
        assert getattr(sim, kind + "_override") == target


class TestOverrideReachedLog:
    def test_reaching_the_target_is_logged(self, worker, caplog):
        import logging

        rig = StreamRig(worker)
        rig.feed(OV_STATUS.format(100, 100, 100))
        worker.set_override("feed", 90)

        with caplog.at_level(logging.INFO):
            rig.feed(OV_STATUS.format(90, 100, 100))

        assert "Feed override reached: 90%" in caplog.text


class TestMacroWaitsForIdleReports:
    """The $# request is sent only after two idle reports that follow the last ack."""

    def test_the_macro_starts_after_two_idle_reports(self, worker):
        worker.send_gcode_lines(["G21\n", "M6\n", "G00 X10\n"])
        assert _sent(worker) == ["G21\n"]

        _receive(worker, "ok\n")
        assert _sent(worker) == []

        _receive(worker, IDLE)
        assert _sent(worker) == []

        _receive(worker, IDLE)
        assert _sent(worker) == ["$#\n"]
        assert worker.macro_on is True
        assert worker.content_line == 2
        assert worker.wait_tag_decoding is False

    def test_a_moving_machine_restarts_the_count(self, worker):
        worker.send_gcode_lines(["G00 X1\n", "M6\n"])
        _sent(worker)

        _receive(worker, "ok\n", IDLE, RUN, IDLE)
        assert _sent(worker) == []

        _receive(worker, IDLE)
        assert _sent(worker) == ["$#\n"]

    def test_reports_before_the_last_ack_are_not_counted(self, worker):
        worker.send_gcode_lines(["G00 X1\n", "M6\n"])
        _sent(worker)

        _receive(worker, IDLE, IDLE, "ok\n", IDLE)
        assert _sent(worker) == []

        _receive(worker, IDLE)
        assert _sent(worker) == ["$#\n"]

    def test_the_frozen_position_is_the_one_reported_idle(self, worker):
        stopped = IDLE.replace("0.000,0.000,0.000", "5.000,0.000,0.000")
        worker.send_gcode_lines(["G00 X5\n", "M6\n"])

        _receive(worker, "ok\n", RUN, stopped, stopped)

        assert list(worker.macro_obj.freezed_dro["MPO"]) == [5.0, 0.0, 0.0]

    def test_a_job_starting_with_the_macro_waits_too(self, worker):
        worker.send_gcode_lines(["M6\n", "G00 X10\n"])
        assert _sent(worker) == []

        _receive(worker, IDLE, IDLE)
        assert _sent(worker) == ["$#\n"]

    def test_stopping_the_job_clears_the_count(self, worker):
        worker.send_gcode_lines(["G00 X1\n", "M6\n"])
        _receive(worker, "ok\n", IDLE)

        worker.stop_gcode_file()

        assert worker.macro_idle_reports == 0
        assert worker.wait_tag_decoding is False


TOOL_CHANGE_JOB = [
    "G21\n",
    "G90\n",
    "M3 S1000.0\n",
    "G0 X1.000 Y1.000 Z1.000\n",
    "G1 F300.0\n",
    "G1 X5.000 Y1.000 Z1.000\n",
    "G0 X5.000 Y1.000 Z5.000\n",
    "T2\n",
    "M6\n",
    "G0 X6.000 Y2.000 Z1.000\n",
    "M5\n",
]


class TestToolChangeOnTheSimulator:
    """The job of #75 streamed into the GRBL simulator through the real worker."""

    STEP_S = 0.05

    def _run(self, worker, seconds):
        from grbl_simulator import GrblSimulator

        sim = GrblSimulator()
        console: List[str] = []
        stops: List[int] = []
        self.macro_start: List[Tuple[str, List[float]]] = []

        def to_simulator(data):
            data = data if isinstance(data, bytes) else data.encode()
            if data.startswith(b"$#"):
                self.macro_start.append((sim.state, list(sim.mpos)))
            sim.receive(data)

        worker.serial_send_s.connect(to_simulator)
        worker.update_console_text_s.connect(console.append)
        worker.stop_send_s.connect(lambda: stops.append(1))

        def deliver():
            for line in sim.read_output().decode().splitlines(True):
                worker.serialRxQueue.put(line)
                worker.parse_rx_queue()

        worker.send_gcode_lines(list(TOOL_CHANGE_JOB))
        for _ in range(round(seconds / self.STEP_S)):
            while not worker.serialTxQueue.empty():
                to_simulator(worker.serialTxQueue.get())
            deliver()
            if sim.state == "Hold" and sim.hold_complete:
                sim.receive(CYCLE_START)
            sim.receive(b"?")
            sim.advance(self.STEP_S)
            deliver()
            if stops:
                break
        return sim, console, stops

    def test_job_with_a_tool_change_runs_to_the_end(self, worker):
        sim, console, stops = self._run(worker, 120.0)

        assert not [text for text in console if "error" in text.lower()]
        assert stops == [1]
        assert worker.job_aborted is False
        assert sim.mpos[0] == pytest.approx(6.0)
        assert sim.state == "Idle"

    def test_macro_starts_only_once_the_machine_is_idle(self, worker):
        self._run(worker, 120.0)

        assert len(self.macro_start) == 1
        state, mpos = self.macro_start[0]
        assert state == "Idle"
        assert mpos == pytest.approx([5.0, 1.0, 5.0])
