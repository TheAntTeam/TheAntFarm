"""AntFarmCore: the one object between the user interface and the workers."""

import re
import threading
import time
from collections import OrderedDict as Od
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QObject, QThread, Signal, Slot

SRC = Path(__file__).parent.parent.parent / "src" / "TheAntFarm"
REFERENCE_GCODE = Path(__file__).parent.parent / "test_data" / "reference_gcode" / "top_gerber.gcode"


def _machine_settings():
    settings = MagicMock()
    settings.local_path = ""
    return settings


@pytest.fixture
def core(qapp):
    """A core with the real workers, not started."""
    from core import AntFarmCore

    return AntFarmCore(_machine_settings())


class TestWiring:
    def test_every_request_reaches_a_worker_method(self, core):
        """Each ``_<method>_r`` / ``_<method>_sr`` names a method of the controller or serial worker."""
        requests = [name for name in dir(type(core)) if re.match(r"_\w+_s?r$", name)]
        assert len(requests) > 30
        for name in requests:
            worker = core.serial_worker if name.endswith("_sr") else core.control_worker
            method = name[1:].rsplit("_", 1)[0]
            assert callable(getattr(worker, method)), name

    def test_every_forwarded_event_exists_on_both_sides(self, core):
        from core.app_core import CONTROLLER_EVENTS, SERIAL_EVENTS

        for name in CONTROLLER_EVENTS:
            assert hasattr(core.control_worker, name) and hasattr(core, name), name
        for name in SERIAL_EVENTS:
            assert hasattr(core.serial_worker, name) and hasattr(core, name), name

    def test_a_controller_event_is_forwarded(self, core):
        received = []
        core.update_console_text_s.connect(received.append)

        core.control_worker.update_console_text_s.emit("hello")

        assert received == ["hello"]

    def test_serial_messages_reach_the_console_once(self, core):
        received = []
        core.update_console_text_s.connect(received.append)

        core.serial_worker.update_console_text_s.emit("port closed")

        assert received == ["port closed"]

    def test_the_controller_and_the_serial_link_are_wired_by_the_core(self, qapp):
        from core import AntFarmCore

        control, serial = _FakeController(), _FakeSerial()
        AntFarmCore(_machine_settings(), control_worker=control, serial_worker=serial)
        control.serial_send_s.emit(b"?")
        serial.rx_queue_not_empty_s.emit()

        assert serial.sent == [b"?"]
        assert control.parsed == 1


class TestState:
    def test_gcode_data_and_bbox_come_from_the_worker_events(self, core):
        bbox = (0.0, 0.0, -0.1, 10.0, 5.0, 1.0)
        core.control_worker.gcode_info_s.emit("/jobs/a.gcode", "gcode_1", [1, 2], bbox)

        assert core.gcode_data("/jobs/a.gcode") == ("gcode_1", [1, 2])
        assert core.gcode_bbox("/jobs/a.gcode") == bbox
        assert core.gcode_bbox("/jobs/unknown.gcode") is None
        with pytest.raises(KeyError):
            core.gcode_data("/jobs/unknown.gcode")

    def test_a_removed_file_is_forgotten(self, qapp):
        from core import AntFarmCore

        control = _FakeController()
        core = AntFarmCore(_machine_settings(), control_worker=control, serial_worker=_FakeSerial())
        control.gcode_info_s.emit("/jobs/a.gcode", "gcode_1", [], None)

        core.remove_gcode("/jobs/a.gcode")

        assert core.gcode_bbox("/jobs/a.gcode") is None

    def test_homing_follows_the_worker(self, core):
        changes = []
        core.homed_changed_s.connect(changes.append)

        core.control_worker.homed = True
        core.control_worker.homed = True  # no change, no event
        core.control_worker.homed = False

        assert changes == [True, False]
        assert core.homed is False


class TestTheUiUsesOnlyTheCore:
    """Done criterion of step 1: no user interface module reaches a worker."""

    @pytest.mark.parametrize("path", sorted((SRC / "ui_manager").glob("*.py")) + [SRC / "the_ant_farm.py"])
    def test_no_worker_reference(self, path):
        text = path.read_text(encoding="utf-8")
        found = re.findall(r"controlWo|control_wo|serialWo|ControllerWorker|SerialWorker|serial_manager", text)
        assert found == []


class _BusyWorker(QObject):
    """A worker whose slot keeps its thread busy, like a blocking serial write."""

    busy_s = Signal(float)

    def __init__(self):
        super().__init__()
        self.started = threading.Event()
        self.busy_s.connect(self.busy)
        self.stop_timers = MagicMock()

    @Slot(float)
    def busy(self, seconds):
        self.started.set()
        time.sleep(seconds)

    @Slot()
    def close_port(self):
        pass


class TestShutdown:
    """The worker threads get a realistic shared timeout when the application closes."""

    @pytest.fixture
    def busy_core(self, qapp):
        from core import AntFarmCore

        core = AntFarmCore.__new__(AntFarmCore)
        QObject.__init__(core)
        core.serial_worker, core.control_worker = _BusyWorker(), _BusyWorker()
        core.serial_thread, core.control_thread = QThread(), QThread()
        for worker, thread in ((core.serial_worker, core.serial_thread), (core.control_worker, core.control_thread)):
            worker.moveToThread(thread)
            thread.start()
        yield core
        for thread in (core.serial_thread, core.control_thread):
            thread.quit()
            thread.wait(5000)

    def _keep_busy(self, worker, seconds):
        worker.busy_s.emit(seconds)
        assert worker.started.wait(2)

    def test_a_busy_thread_is_waited_for(self, busy_core, caplog):
        self._keep_busy(busy_core.serial_worker, 0.3)

        busy_core.shutdown()

        assert not busy_core.serial_thread.isRunning()
        assert not busy_core.control_thread.isRunning()
        assert "still running" not in caplog.text

    def test_a_stuck_thread_is_logged_and_the_close_goes_on(self, busy_core, caplog):
        busy_core.THREAD_STOP_TIMEOUT_MS = 200
        self._keep_busy(busy_core.control_worker, 1.5)

        started = time.perf_counter()
        busy_core.shutdown()

        assert time.perf_counter() - started < 1.0
        assert "Control thread still running 200 ms after the close" in caplog.text
        assert "Serial thread still running" not in caplog.text

    def test_the_timers_of_the_gui_thread_are_stopped(self, busy_core):
        busy_core.shutdown()

        busy_core.control_worker.stop_timers.assert_called_once_with()


class TestOnTheSimulator:
    """The real workers in their threads, driven only through the core, against the GRBL simulator."""

    @pytest.fixture
    def running_core(self, core):
        core.start()
        yield core
        core.shutdown()

    def _connect(self, core, qtbot):
        from grbl_simulator import SIMULATOR_PORT_NAME

        core.set_simulator(True, 20.0)
        with qtbot.waitSignal(core.open_port_s, timeout=5000) as opened:
            core.open_port(SIMULATOR_PORT_NAME, 115200)
        assert opened.args == [True]
        core.reset_status()
        core.set_connected(True)

    def test_status_reports_arrive_in_the_gui_thread(self, running_core, qtbot):
        threads = []
        running_core.update_status_s.connect(lambda status: threads.append(QThread.currentThread()))
        self._connect(running_core, qtbot)

        qtbot.waitUntil(lambda: len(threads) >= 2, timeout=5000)

        assert set(threads) == {QThread.currentThread()}

    def test_the_worker_timers_belong_to_the_control_thread(self, running_core, qtbot):
        worker = running_core.control_worker
        qtbot.waitUntil(lambda: worker.poll_timer is not None, timeout=2000)

        assert worker.poll_timer.thread() is running_core.control_thread
        assert worker.camera_timer.thread() is running_core.control_thread

    def test_homing_through_the_core(self, running_core, qtbot):
        self._connect(running_core, qtbot)

        with qtbot.waitSignal(running_core.homed_changed_s, timeout=10000) as homed:
            running_core.machine_command("homing", (None, None, None))

        assert homed.args == [True]
        assert running_core.homed is True

    def test_a_loaded_file_gives_its_data_and_bbox(self, running_core, qtbot):
        path = str(REFERENCE_GCODE)

        with qtbot.waitSignal(running_core.gcode_vectorized_s, timeout=5000):
            running_core.load_gcode(path)

        tag, vectors = running_core.gcode_data(path)
        bbox = running_core.gcode_bbox(path)
        assert tag and vectors
        assert bbox is not None and bbox[2] == pytest.approx(-0.07) and bbox[5] == pytest.approx(1.0)


class _FakeController(QObject):
    """The signals and slots of ControllerWorker that the core wires, without the controller."""

    serial_send_s = Signal(bytes)
    serial_tx_available_s = Signal()
    homed_changed_s = Signal(bool)
    dialect_changed_s = Signal(str)
    reconnect_link_s = Signal()
    give_up_link_s = Signal()
    gcode_info_s = Signal(str, str, list, object)
    update_layer_s = Signal(Od, str, str, bool)
    update_path_s = Signal(str, list)
    update_status_s = Signal(Od)
    update_console_text_s = Signal(str)
    update_file_progress_s = Signal(float, str)
    touched_probe_s = Signal()
    update_probe_s = Signal(list)
    update_bbox_s = Signal(tuple)
    update_gcode_s = Signal(str, list, bool, bool)
    gcode_vectorized_s = Signal(str)
    line_rejected_s = Signal(str, str, int)
    stop_send_s = Signal()
    stop_done_s = Signal()
    report_status_report_s = Signal(Od)
    update_align_layer_s = Signal(Od, str, str, bool)
    update_align_layer_view_s = Signal(list)
    update_align_points_s = Signal(list)
    update_camera_image_s = Signal(object)
    update_camera_list_s = Signal(list)

    def __init__(self):
        super().__init__()
        self.parsed = 0

    def parse_rx_queue(self):
        self.parsed += 1

    def __getattr__(self, name):  # every request target
        return lambda *args: None


class _FakeSerial(QObject):
    update_console_text_s = Signal(str)
    rx_queue_not_empty_s = Signal()
    get_port_list_s = Signal(list, list)
    open_port_s = Signal(bool)
    close_for_error_s = Signal()
    link_lost_s = Signal(str)
    link_restored_s = Signal()

    def __init__(self):
        super().__init__()
        self.sent = []

    def send(self, data):
        self.sent.append(data)

    def send_from_queue(self):
        pass

    def __getattr__(self, name):
        return lambda *args: None
