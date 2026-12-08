"""The window as a client of the daemon: routing of the split core, and a job through a real daemon."""

import re
from collections import OrderedDict as Od
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QObject, Signal

from tests.integration.test_reference_stream import make_settings

SRC = Path(__file__).parent.parent.parent / "src" / "TheAntFarm"
TOP = Path(__file__).parent.parent / "test_data" / "reference_gcode" / "top_gerber.gcode"


class FakeSide(QObject):
    """A local core or a remote client that records the calls and has every event."""

    update_layer_s = Signal(Od, str, str, bool)
    update_path_s = Signal(str, list)
    update_status_s = Signal(object)
    update_console_text_s = Signal(str)
    update_file_progress_s = Signal(float, str)
    touched_probe_s = Signal()
    update_probe_s = Signal(list)
    line_rejected_s = Signal(str, str, int)
    stop_send_s = Signal()
    stop_done_s = Signal()
    report_status_report_s = Signal(object)
    homed_changed_s = Signal(bool)
    link_lost_s = Signal(str)
    link_restored_s = Signal()
    firmware_changed_s = Signal(str)
    gcode_info_changed_s = Signal(str)
    update_bbox_s = Signal(tuple)
    update_gcode_s = Signal(str, list, bool, bool)
    gcode_vectorized_s = Signal(str)
    update_align_layer_s = Signal(Od, str, str, bool)
    update_align_layer_view_s = Signal(list)
    update_align_points_s = Signal(list)
    update_camera_image_s = Signal(object)
    update_camera_list_s = Signal(list)
    get_port_list_s = Signal(list, list)
    open_port_s = Signal(bool)
    close_for_error_s = Signal()
    ready_s = Signal(str)
    role_changed_s = Signal(str)
    refused_s = Signal(str)
    failed_s = Signal(str)

    def __init__(self):
        super().__init__()
        self.calls = []
        self.role = ""
        self.link_open = False
        self.url = "ws://test"

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return lambda *args: self.calls.append((name, args))

    def names(self):
        return [name for name, _ in self.calls]


@pytest.fixture
def split(qapp):
    from remote.split_core import SplitCore

    local, remote = FakeSide(), FakeSide()
    core = SplitCore(MagicMock(), "ws://test", local_core=local, remote=remote)
    return core, local, remote


class TestRouting:
    def test_every_call_of_the_window_has_a_side(self):
        """Each ``self.core.<name>`` of the user interface is routed, or answered by the split core itself."""
        from remote import split_core

        used = set()
        for path in list((SRC / "ui_manager").glob("*.py")) + [SRC / "the_ant_farm.py"]:
            used |= set(re.findall(r"self\.core\.([a-z_]+)", path.read_text(encoding="utf-8")))
        events = {name for name in used if name.endswith("_s")}
        methods = used - events
        own = {"start", "shutdown", "homed", "gcode_data", "gcode_bbox", "reset_status", "set_connected"}
        own |= {"set_link_options"}
        routed = set(split_core.REMOTE) | set(split_core.LOCAL) | set(split_core.BOTH) | own

        assert methods - routed == set()
        assert events - set(split_core.REMOTE_EVENTS) - set(split_core.LOCAL_EVENTS) == set()

    def test_every_event_of_the_core_comes_from_one_side(self):
        from core.app_core import AntFarmCore
        from remote import split_core

        signals = {name for name in dir(AntFarmCore) if name.endswith("_s") and not name.startswith("_")}

        assert signals == set(split_core.REMOTE_EVENTS) | set(split_core.LOCAL_EVENTS)
        assert not set(split_core.REMOTE_EVENTS) & set(split_core.LOCAL_EVENTS)

    def test_the_machine_goes_to_the_daemon(self, split):
        core, local, remote = split

        core.start_job("/a.gcode")
        core.machine_command("homing", (None, None, None))
        core.set_override("feed", 110)

        assert remote.names() == ["start_job", "machine_command", "set_override"]
        assert local.names() == []

    def test_cam_and_camera_stay_here(self, split):
        core, local, remote = split

        core.load_layer("top", "/top.gbr")
        core.select_camera(0)

        assert local.names() == ["load_layer", "select_camera"]
        assert remote.names() == []

    def test_gcode_files_go_to_both_when_the_window_drives(self, split):
        core, local, remote = split
        remote.role = "driver"

        core.load_gcode("/a.gcode")
        core.set_align_active(True, [[(0, 0), (1, 1)]])

        assert local.names() == ["load_gcode", "set_align_active"]
        assert remote.names() == ["load_gcode", "set_align_active"]

    def test_a_watching_window_loads_files_only_here(self, split):
        core, local, remote = split
        remote.role = "observer"

        core.load_gcode("/a.gcode")

        assert local.names() == ["load_gcode"] and remote.names() == []

    def test_events_from_each_side(self, split, qtbot):
        core, local, remote = split
        statuses, layers = [], []
        core.update_status_s.connect(statuses.append)
        core.update_path_s.connect(lambda tag, paths: layers.append(tag))

        remote.update_status_s.emit({"state": "Idle"})
        local.update_path_s.emit("top", [])
        local.update_status_s.emit({"state": "nothing: the local core has no machine"})

        assert statuses == [Od(state="Idle")] and isinstance(statuses[0], Od)
        assert layers == ["top"]

    def test_the_local_link_options_are_not_used(self, split):
        core, local, remote = split

        core.set_link_options("pyserial", ["a.local"])

        assert local.names() == [] and remote.names() == []


class TestJoiningTheDaemon:
    def test_it_asks_to_drive(self, split):
        core, local, remote = split

        remote.ready_s.emit("observer")

        assert remote.names() == ["take_control"]

    def test_an_open_link_is_shown_without_a_new_connection(self, split):
        core, local, remote = split
        remote.link_open = True
        shown = []

        def window_connects(ok):  # what the Control tab does when the port opens
            shown.append(ok)
            core.reset_status()
            core.set_connected(True)

        core.open_port_s.connect(window_connects)
        remote.role_changed_s.emit("driver")

        assert shown == [True]
        assert "reset_status" not in remote.names() and "set_connected" not in remote.names()
        assert "refresh_ports" in remote.names()

    def test_a_new_link_is_set_up_as_usual(self, split):
        core, local, remote = split
        remote.role_changed_s.emit("driver")

        core.open_port("GRBL simulator", 115200)
        core.reset_status()
        core.set_connected(True)

        assert remote.names()[-3:] == ["open_port", "reset_status", "set_connected"]

    def test_losing_the_daemon_closes_the_link_in_the_window(self, split, qtbot):
        core, local, remote = split
        remote.link_open = True

        with qtbot.waitSignal(core.close_for_error_s, timeout=1000):
            remote.failed_s.emit("Daemon at ws://test: connection closed")

    def test_refusals_reach_the_console(self, split):
        core, local, remote = split
        console = []
        core.update_console_text_s.connect(console.append)

        remote.refused_s.emit("another client drives the machine")

        assert console == ["Refused by the daemon: another client drives the machine"]


class TestAgainstARealDaemon:
    """The split core with a real local core and a real daemon (core, server, simulator) in this process."""

    @pytest.fixture
    def daemon(self, qapp, tmp_path):
        from core import AntFarmCore
        from remote.server import RemoteServer

        core = AntFarmCore(make_settings())
        core.start()
        core.set_simulator(True, 200.0)
        server = RemoteServer(core, str(tmp_path / "uploads"))
        assert server.listen("127.0.0.1", 0)
        yield core, server
        server.close()
        core.shutdown()

    @pytest.fixture
    def window_core(self, daemon, qtbot):
        from remote.split_core import SplitCore

        _, server = daemon
        core = SplitCore(make_settings(), f"ws://127.0.0.1:{server.port}")
        core.start()
        qtbot.waitUntil(lambda: core.remote.role == "driver", timeout=5000)
        yield core
        core.shutdown()

    def test_a_job_from_the_window(self, daemon, window_core, qtbot):
        from grbl_simulator import SIMULATOR_PORT_NAME

        daemon_core, server = daemon
        core = window_core
        states, done, progress, console = [], [], [], []
        core.update_file_progress_s.connect(lambda percent, text: progress.append(percent))
        core.update_console_text_s.connect(console.append)
        core.update_status_s.connect(lambda status: states.append(status["state"]))
        core.stop_send_s.connect(core.stop_job)  # what the Control tab does
        core.stop_done_s.connect(lambda: done.append(1))

        with qtbot.waitSignal(core.open_port_s, timeout=5000):
            core.open_port(SIMULATOR_PORT_NAME, 115200)
        core.reset_status()
        core.set_connected(True)
        qtbot.waitUntil(lambda: "Idle" in states, timeout=5000)

        with qtbot.waitSignal(core.gcode_vectorized_s, timeout=5000):
            core.load_gcode(str(TOP))
        tag, vectors = core.gcode_data(str(TOP))  # drawn from the window's own core
        assert vectors
        qtbot.waitUntil(lambda: core.remote.gcode_bbox(str(TOP)) is not None, timeout=5000)  # loaded on the daemon
        core.select_gcode(str(TOP))
        core.start_job(str(TOP))
        qtbot.waitUntil(lambda: bool(done), timeout=60000)

        assert max(progress) == 100.0, console[-20:]
        assert not [line for line in console if "error" in line.lower() or "refused" in line.lower()]
        assert server.link_open
        assert not core.local.serial_worker.transport  # the window never opened a port itself

    def test_a_watching_window_follows_the_machine(self, daemon, qtbot):
        """Another client (the pendant) drives: the window only watches, and still shows every status."""
        from grbl_simulator import SIMULATOR_PORT_NAME
        from remote.client import RemoteCore
        from remote.split_core import SplitCore

        _, server = daemon
        url = f"ws://127.0.0.1:{server.port}"
        pendant = RemoteCore(url)
        pendant.ready_s.connect(lambda role: pendant.take_control())
        pendant.connect_to_daemon()
        qtbot.waitUntil(lambda: pendant.role == "driver", timeout=5000)

        window = SplitCore(make_settings(), url)
        states, opened = [], []
        window.update_status_s.connect(lambda status: states.append(status["state"]))
        window.open_port_s.connect(opened.append)
        window.start()
        try:
            qtbot.waitUntil(lambda: window.remote.role == "observer", timeout=5000)
            with qtbot.waitSignal(pendant.open_port_s, timeout=5000):
                pendant.open_port(SIMULATOR_PORT_NAME, 115200)
            pendant.reset_status()
            pendant.set_connected(True)
            qtbot.waitUntil(lambda: "Idle" in states, timeout=5000)

            assert opened == [True]
        finally:
            window.shutdown()
            pendant.disconnect_from_daemon()


def test_the_window_picks_the_split_core(qapp, tmp_path, monkeypatch):
    """``MainWindow(daemon_url=...)`` builds the split core; it closes cleanly with no daemon there."""
    from the_ant_farm import MainWindow, daemon_token_from, daemon_url_from

    window = MainWindow(local_path=str(tmp_path), daemon_url="ws://127.0.0.1:9", daemon_token="T1")
    try:
        from remote.split_core import SplitCore

        assert isinstance(window.core, SplitCore)
        assert window.core.remote.token == "T1"  # the command line wins over app_config.ini
    finally:
        window.confirm_close = lambda: True
        window.ui_manager.ui_settings_tab_m.has_unsaved_changes = lambda: False
        window.close()

    assert daemon_url_from(["app", "--daemon", "ws://h:1"]) == "ws://h:1"
    assert daemon_url_from(["app"]) is None
    assert daemon_token_from(["app", "--daemon", "ws://h:1", "--token", "T2"]) == "T2"
    assert daemon_token_from(["app", "--daemon", "ws://h:1"]) is None
