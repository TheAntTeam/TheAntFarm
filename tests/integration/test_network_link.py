"""A whole job over a network connection: the core, its threads and a TCP socket, with the simulator behind.

A local ``QTcpServer`` passes the bytes between the socket and a ``SimulatedSerialPort``, as a FluidNC
board passes them between its telnet port and its controller. The job must reach the simulator line by
line, as on a serial port, and end with the machine idle.
"""

from pathlib import Path

import pytest
from PySide6.QtNetwork import QHostAddress, QTcpServer

from tests.integration.test_reference_stream import make_settings

DATA = Path(__file__).parent.parent / "test_data"
REFERENCE = DATA / "reference_gcode" / "top_gerber.gcode"
REFERENCE_STREAM = DATA / "reference_stream" / "top_gerber.txt"
SPEED = 400.0


class SimulatorBehindTcp:
    """A TCP server that answers as a GRBL controller.

    The simulator keeps running when the client goes, as a board does when its WiFi drops.
    """

    def __init__(self):
        from grbl_simulator import SimulatedSerialPort
        from PySide6.QtCore import QIODevice

        self.server = QTcpServer()
        assert self.server.listen(QHostAddress.SpecialAddress.LocalHost, 0)
        self.port = SimulatedSerialPort(speed=SPEED)
        self.port.readyRead.connect(self._to_client)
        self.client = None
        self.connections = 0
        self.mute = False  # a silent network: nothing passes, the socket stays open
        self.received = bytearray()
        self.server.newConnection.connect(self._accept)
        self._open = QIODevice.ReadWrite

    @property
    def address(self) -> str:
        return f"tcp://127.0.0.1:{self.server.serverPort()}"

    def _accept(self):
        self.client = self.server.nextPendingConnection()
        self.connections += 1
        client = self.client
        client.readyRead.connect(lambda: self._to_simulator(client))
        if not self.port.isOpen():
            self.port.open(self._open)

    def _to_simulator(self, client):
        data = client.readAll().data()
        if self.mute or client is not self.client:
            return
        self.received += data
        self.port.write(data)

    def _to_client(self):
        data = self.port.readAll().data()
        if self.client is not None and data and not self.mute:
            self.client.write(data)

    def drop(self):
        """The board closes the connection (reset, WiFi restart)."""
        self.client.abort()
        self.client = None

    def go_offline(self):
        self._port_number = self.server.serverPort()
        self.server.close()
        self.drop()

    def come_back(self):
        assert self.server.listen(QHostAddress.SpecialAddress.LocalHost, self._port_number)

    def close(self):
        self.port.close()
        if self.client is not None:
            self.client.abort()
        self.client = None
        self.server.close()


@pytest.fixture
def machine(qapp):
    machine = SimulatorBehindTcp()
    yield machine
    machine.close()


@pytest.fixture
def core(qapp):
    from core import AntFarmCore

    core = AntFarmCore(make_settings())
    core.start()
    yield core
    core.shutdown()


def test_a_job_over_tcp(core, machine, qtbot):
    console = []
    core.update_console_text_s.connect(console.append)
    states = []
    core.update_status_s.connect(lambda status: states.append(status["state"]))

    core.set_link_options("qt", [machine.address[len("tcp://") :]])
    with qtbot.waitSignal(core.get_port_list_s, timeout=2000) as listed:
        core.refresh_ports()
    assert machine.address in listed.args[0]

    with qtbot.waitSignal(core.open_port_s, timeout=5000) as opened:
        core.open_port(machine.address, 115200)
    assert opened.args == [True]
    core.reset_status()
    core.set_connected(True)
    qtbot.waitUntil(lambda: "Idle" in states, timeout=5000)
    assert core.firmware == "GRBL 1.1"
    machine.received.clear()

    path = str(REFERENCE)
    with qtbot.waitSignal(core.gcode_vectorized_s, timeout=5000):
        core.load_gcode(path)
    core.select_gcode(path)
    qtbot.waitUntil(lambda: core.gcode_bbox(path) is not None, timeout=5000)

    with qtbot.waitSignal(core.stop_send_s, timeout=120000):
        core.start_job(path)
    states.clear()
    qtbot.waitUntil(lambda: bool(states) and states[-1] == "Idle", timeout=10000)

    # The status queries come between the lines; the rest must be the lines of the serial reference.
    text = machine.received.replace(b"?", b"").decode("latin-1")
    text = "".join(c if c == chr(10) or 32 <= ord(c) < 127 else f"<0x{ord(c):02X}>" for c in text)
    assert text.splitlines() == REFERENCE_STREAM.read_text().splitlines()
    assert not [line for line in console if "error" in line.lower() or "alarm" in line.lower()]
    assert machine.port.simulator.spindle_running is False

    core.close_port()
    core.set_connected(False)


def _connect(core, machine, qtbot, states):
    core.update_status_s.connect(lambda status: states.append(status["state"]))
    with qtbot.waitSignal(core.open_port_s, timeout=5000) as opened:
        core.open_port(machine.address, 115200)
    assert opened.args == [True]
    core.reset_status()
    core.set_connected(True)
    qtbot.waitUntil(lambda: "Idle" in states, timeout=5000)


class TestALostLink:
    """The rule for every transport, here over a real socket."""

    @pytest.fixture
    def watched(self, core):
        events = []
        core.link_lost_s.connect(lambda message: events.append(("lost", message)))
        core.link_restored_s.connect(lambda: events.append(("restored",)))
        core.close_for_error_s.connect(lambda: events.append(("closed",)))
        core.serial_worker.RECONNECT_DELAYS_MS = (100, 200, 300)
        return events

    def test_idle_reconnects_and_resyncs(self, core, machine, watched, qtbot):
        states = []
        _connect(core, machine, qtbot, states)

        machine.received.clear()
        machine.drop()
        qtbot.waitUntil(lambda: ("restored",) in watched, timeout=5000)
        states.clear()
        qtbot.waitUntil(lambda: "Idle" in states, timeout=5000)

        assert watched[0] == ("lost", f"{machine.address} closed the connection")
        assert ("closed",) not in watched
        assert machine.connections == 2
        assert machine.received.replace(b"?", b"") == b"$G\n"  # the re-sync, then status queries only
        assert core.homed is False

    def test_a_silent_network_is_noticed_and_reconnected(self, core, machine, watched, qtbot, monkeypatch):
        import machine_link.transports as transports

        monkeypatch.setattr(transports.TcpTransport, "SILENCE_TIMEOUT_MS", 600)
        states = []
        _connect(core, machine, qtbot, states)

        machine.mute = True
        qtbot.waitUntil(lambda: bool(watched), timeout=5000)
        machine.mute = False
        qtbot.waitUntil(lambda: ("restored",) in watched, timeout=5000)

        assert watched[0][1].startswith("no answer from")
        assert machine.connections == 2

    def test_a_job_is_stopped_and_not_resumed(self, core, machine, watched, qtbot):
        states = []
        _connect(core, machine, qtbot, states)
        path = str(REFERENCE)
        with qtbot.waitSignal(core.gcode_vectorized_s, timeout=5000):
            core.load_gcode(path)
        core.select_gcode(path)
        qtbot.waitUntil(lambda: core.gcode_bbox(path) is not None, timeout=5000)
        machine.port.speed = 5.0  # slow enough to drop the link in the middle of the job
        core.start_job(path)
        qtbot.waitUntil(lambda: machine.received.count(b"G1") > 20, timeout=10000)

        with qtbot.waitSignal(core.stop_send_s, timeout=5000):
            machine.drop()
        qtbot.waitUntil(lambda: ("closed",) in watched, timeout=5000)
        qtbot.wait(500)

        assert ("restored",) not in watched
        assert machine.connections == 1

    def test_it_gives_up_when_the_machine_stays_away(self, core, machine, watched, qtbot):
        states = []
        _connect(core, machine, qtbot, states)

        machine.go_offline()
        qtbot.waitUntil(lambda: ("closed",) in watched, timeout=15000)

        assert ("restored",) not in watched
        assert [event[0] for event in watched] == ["lost", "closed"]

    def test_it_comes_back_after_a_failed_attempt(self, core, machine, watched, qtbot):
        console = []
        core.update_console_text_s.connect(console.append)
        states = []
        _connect(core, machine, qtbot, states)

        machine.go_offline()
        qtbot.waitUntil(lambda: sum("Reconnecting in" in line for line in console) >= 2, timeout=5000)
        machine.come_back()
        qtbot.waitUntil(lambda: ("restored",) in watched, timeout=5000)

        assert ("closed",) not in watched
