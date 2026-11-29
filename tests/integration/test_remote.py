"""The daemon and its clients: the JSON protocol, one driver, uploads, HTTP, and a job driven over WebSocket."""

import json
import re
import threading
import urllib.error
import urllib.request
from argparse import Namespace
from collections import OrderedDict
from pathlib import Path

import numpy as np
import pytest

from tests.integration.test_reference_stream import make_settings

TOP = Path(__file__).parent.parent / "test_data" / "reference_gcode" / "top_gerber.gcode"


class TestProtocol:
    def test_values_of_the_core_become_json(self):
        from remote import protocol

        status = OrderedDict(state="Idle", mpos=np.array([1.0, 2.0, 3.0]), planner=np.int64(15))

        assert protocol.to_json(status) == {"state": "Idle", "mpos": [1.0, 2.0, 3.0], "planner": 15}
        assert protocol.to_json((b"\x18", (1, 2))) == ["18", [1, 2]]

    @pytest.mark.parametrize(
        "message",
        [
            {"name": "start_job", "args": ["/a.gcode"]},
            {"name": "send_realtime", "args": ["21"]},
            {"name": "machine_command", "args": ["homing", [None, None, None]]},
            {"name": "open_port", "args": ["COM3", 115200]},
            {"name": "stop_job"},
        ],
    )
    def test_good_commands(self, message):
        from remote import protocol

        assert protocol.check_command({"type": "command", **message})[0] == message["name"]

    @pytest.mark.parametrize(
        "message",
        [
            {"name": "shutdown", "args": []},
            {"name": "start_job", "args": []},
            {"name": "start_job", "args": [3]},
            {"name": "send_realtime", "args": ["zz"]},
            {"name": "send_realtime", "args": [""]},
            {"name": "open_port", "args": ["COM3", "fast"]},
            {"name": "set_connected", "args": [1]},
            {"name": "stop_job", "args": "now"},
        ],
    )
    def test_bad_commands(self, message):
        from remote import protocol

        with pytest.raises(protocol.ProtocolError):
            protocol.check_command({"type": "command", **message})

    @pytest.mark.parametrize("text", ["not json", "[1, 2]", '{"no": "type"}'])
    def test_bad_messages(self, text):
        from remote import protocol

        with pytest.raises(protocol.ProtocolError):
            protocol.decode(text)


@pytest.fixture
def core(qapp):
    from core import AntFarmCore

    core = AntFarmCore(make_settings())
    core.start()
    core.set_simulator(True, 200.0)
    yield core
    core.shutdown()


@pytest.fixture
def server(core, tmp_path):
    from remote.server import RemoteServer

    server = RemoteServer(core, str(tmp_path / "uploads"))
    assert server.listen("127.0.0.1", 0)
    yield server
    server.close()


def _client(server, qtbot, token=None):
    from remote.client import RemoteCore

    client = RemoteCore(f"ws://127.0.0.1:{server.port}", token)
    client.refusals = []
    client.refused_s.connect(client.refusals.append)
    with qtbot.waitSignal(client.ready_s, timeout=5000):
        client.connect_to_daemon()
    return client


def _driver(server, qtbot):
    client = _client(server, qtbot)
    with qtbot.waitSignal(client.role_changed_s, timeout=2000) as role:
        client.take_control()
    assert role.args == ["driver"]
    return client


def _http(server, qtbot, path, token=None, data=None, raw=False):
    """The request runs in a thread: the server answers from this thread's event loop."""
    url = f"http://127.0.0.1:{server.port}{path}" + (f"?token={token}" if token else "")
    request = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    result = []

    def fetch():
        try:
            with urllib.request.urlopen(request, timeout=5) as answer:
                body = answer.read()
                result.append((answer.status, (answer.headers, body) if raw else json.loads(body)))
        except urllib.error.HTTPError as e:
            result.append((e.code, json.loads(e.read())))

    thread = threading.Thread(target=fetch)
    thread.start()
    qtbot.waitUntil(lambda: bool(result), timeout=6000)
    thread.join()
    return result[0]


class TestRoles:
    def test_a_new_client_watches(self, server, qtbot):
        client = _client(server, qtbot)

        assert client.role == "observer"
        assert client.state["link_open"] is False

    def test_an_observer_cannot_command(self, server, qtbot):
        client = _client(server, qtbot)

        with qtbot.waitSignal(client.refused_s, timeout=2000) as refused:
            client.stop_job()

        assert "take control first" in refused.args[0]

    def test_one_driver_at_a_time(self, server, qtbot):
        first = _driver(server, qtbot)
        second = _client(server, qtbot)

        with qtbot.waitSignal(second.refused_s, timeout=2000) as refused:
            second.take_control()
        assert "another client drives" in refused.args[0]

        first.disconnect_from_daemon()
        qtbot.waitUntil(lambda: server.driver is None, timeout=2000)
        with qtbot.waitSignal(second.role_changed_s, timeout=2000) as role:
            second.take_control()
        assert role.args == ["driver"]

    def test_release(self, server, qtbot):
        client = _driver(server, qtbot)

        with qtbot.waitSignal(client.role_changed_s, timeout=2000) as role:
            client.release_control()

        assert role.args == ["observer"]
        assert server.driver is None


class TestToken:
    @pytest.fixture
    def server(self, core, tmp_path):
        from remote.server import RemoteServer

        server = RemoteServer(core, str(tmp_path / "uploads"), token="s3cret")
        assert server.listen("127.0.0.1", 0)
        yield server
        server.close()

    def test_the_right_token(self, server, qtbot):
        assert _client(server, qtbot, token="s3cret").role == "observer"

    def test_a_wrong_token_is_turned_away(self, server, qtbot):
        from remote.client import RemoteCore

        client = RemoteCore(f"ws://127.0.0.1:{server.port}", "guess")
        refused = []
        client.refused_s.connect(refused.append)
        with qtbot.waitSignal(client.failed_s, timeout=5000):
            client.connect_to_daemon()

        assert refused == ["wrong or missing token"]

    def test_http_needs_it_too(self, server, qtbot):
        assert _http(server, qtbot, "/api/state")[0] == 401
        assert _http(server, qtbot, "/api/state", token="s3cret")[0] == 200


class TestHttp:
    def test_state(self, server, qtbot):
        code, state = _http(server, qtbot, "/api/state")

        assert code == 200
        assert state["version"] == 1 and state["driver"] is False

    def test_commands(self, server, qtbot):
        code, body = _http(server, qtbot, "/api/commands")

        assert code == 200
        assert "start_job" in body["commands"] and "update_status_s" in body["events"]

    def test_unknown_path(self, server, qtbot):
        assert _http(server, qtbot, "/api/nothing")[0] == 404

    def test_only_get(self, server, qtbot):
        assert _http(server, qtbot, "/api/state", data=b"{}")[0] == 405


class TestFiles:
    def test_only_uploaded_files_are_loaded(self, server, qtbot, tmp_path):
        client = _driver(server, qtbot)
        outside = tmp_path / "elsewhere.gcode"
        outside.write_text("G0 X0\n")

        with qtbot.waitSignal(client.refused_s, timeout=2000) as refused:
            client.command("load_gcode", str(outside))

        assert "not an uploaded file" in refused.args[0]

    @pytest.mark.parametrize("name", ["../../evil.gcode", "notes.exe", ".hidden.gcode"])
    def test_upload_names(self, server, qtbot, name):
        client = _driver(server, qtbot)
        answers = []

        client._send({"type": "upload", "id": 99, "name": name, "text": "G0 X0\n"})
        qtbot.waitUntil(lambda: bool(client.refusals) or bool(list(Path(server.upload_dir).iterdir())), timeout=2000)
        answers = list(Path(server.upload_dir).iterdir())

        if name == "../../evil.gcode":  # the folders are dropped: it lands in the upload folder
            assert [p.name for p in answers] == ["evil.gcode"]
        else:
            assert answers == [] and client.refusals

    def test_a_loaded_file_has_its_bbox_on_the_client(self, server, qtbot):
        client = _driver(server, qtbot)

        with qtbot.waitSignal(client.gcode_vectorized_s, timeout=5000) as loaded:
            client.load_gcode(str(TOP))

        assert loaded.args == [str(TOP)]  # the client's own path
        qtbot.waitUntil(lambda: client.gcode_bbox(str(TOP)) is not None, timeout=2000)
        assert client.gcode_bbox(str(TOP))[2] == pytest.approx(-0.07)


def _args(**options):
    args = Namespace(file=str(TOP), baud=115200, simulator=True, yes=False, home=False, verbose=False)
    vars(args).update(options)
    return args


class TestAJobOverTheDaemon:
    def test_the_job_runner_drives_the_daemon(self, server, qtbot):
        from core.job_runner import EXIT_OK, JobRunner
        from grbl_simulator import SIMULATOR_PORT_NAME

        observer = _client(server, qtbot)
        progress = []
        observer.update_file_progress_s.connect(lambda percent, text: progress.append(percent))
        driver = _driver(server, qtbot)
        runner = JobRunner(driver, _args(), SIMULATOR_PORT_NAME, ask=lambda prompt: "y")

        runner.start()
        qtbot.waitUntil(lambda: runner.code is not None, timeout=60000)

        assert runner.code == EXIT_OK
        assert max(progress) == pytest.approx(100.0)
        assert not server.link_open  # the runner opened the link, so it closed it

    def test_a_link_of_the_daemon_is_used_and_kept(self, server, core, qtbot):
        from core.job_runner import EXIT_OK, JobRunner
        from grbl_simulator import SIMULATOR_PORT_NAME

        setup = _driver(server, qtbot)
        with qtbot.waitSignal(setup.open_port_s, timeout=5000):
            setup.open_port(SIMULATOR_PORT_NAME, 115200)
        setup.reset_status()
        setup.set_connected(True)
        setup.release_control()
        qtbot.waitUntil(lambda: server.driver is None, timeout=2000)

        driver = _driver(server, qtbot)
        assert driver.link_open
        runner = JobRunner(driver, _args(), "", ask=lambda prompt: "y")
        runner.start()
        qtbot.waitUntil(lambda: runner.code is not None, timeout=60000)

        assert runner.code == EXIT_OK
        assert server.link_open and server.port_name == SIMULATOR_PORT_NAME

    def test_a_job_whose_driver_goes_still_ends_with_a_stop(self, server, core, qtbot):
        from grbl_simulator import SIMULATOR_PORT_NAME

        observer = _client(server, qtbot)
        done = []
        observer.stop_done_s.connect(lambda: done.append(1))
        driver = _driver(server, qtbot)
        with qtbot.waitSignal(driver.open_port_s, timeout=5000):
            driver.open_port(SIMULATOR_PORT_NAME, 115200)
        driver.reset_status()
        driver.set_connected(True)
        with qtbot.waitSignal(driver.gcode_vectorized_s, timeout=5000):
            driver.load_gcode(str(TOP))
        driver.select_gcode(str(TOP))
        qtbot.waitUntil(lambda: driver.gcode_bbox(str(TOP)) is not None, timeout=5000)
        driver.start_job(str(TOP))
        qtbot.waitUntil(lambda: core.control_worker.sending_file, timeout=5000)

        driver.disconnect_from_daemon()
        qtbot.waitUntil(lambda: bool(done), timeout=60000)

        assert server.driver is None


PAGE = Path(__file__).parent.parent.parent / "src" / "TheAntFarm" / "remote" / "pendant.html"


class TestPendant:
    """The web page: served without a token (it holds no data), and in step with the protocol."""

    @pytest.fixture
    def server(self, core, tmp_path):
        from remote.server import RemoteServer

        server = RemoteServer(core, str(tmp_path / "uploads"), token="s3cret")
        assert server.listen("127.0.0.1", 0)
        yield server
        server.close()

    @pytest.mark.parametrize("path", ["/", "/pendant"])
    def test_the_page_is_served(self, server, qtbot, path):
        code, (headers, body) = _http(server, qtbot, path, raw=True)

        assert code == 200
        assert headers["Content-Type"].startswith("text/html")
        assert b"<title>The Ant Farm pendant</title>" in body

    def test_every_command_of_the_page_exists(self):
        from remote import protocol
        from shape_core.commands_manager import CommandManager

        script = PAGE.read_text(encoding="utf-8")
        commands = set(re.findall(r'command\("(\w+)"', script))
        machine = set(re.findall(r'machine\("(\w+)"', script)) | set(re.findall(r'data-cmd="(\w+)"', script))

        assert commands and commands <= set(protocol.COMMANDS), commands - set(protocol.COMMANDS)
        assert {"jog", "set_wps", "goto"} <= machine
        assert machine <= set(CommandManager.CMDS), machine - set(CommandManager.CMDS)

    def test_every_event_of_the_page_exists(self):
        from remote import protocol

        script = PAGE.read_text(encoding="utf-8")
        handlers = script[script.index("const events = {") : script.index("function receive")]
        names = set(re.findall(r"^  (\w+): ", handlers, re.MULTILINE))

        assert names <= set(protocol.EVENTS) | {protocol.GCODE_INFO_EVENT}, names
        # Like the Control tab, the driver stops the job when the controller asks for it.
        assert {"stop_send_s", "line_rejected_s", "update_status_s", "open_port_s"} <= names
