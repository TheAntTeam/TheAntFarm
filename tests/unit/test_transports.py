"""The transports on their own: Qt serial, pyserial, TCP and the simulator."""

import threading

import pytest
from PySide6.QtCore import QByteArray
from PySide6.QtNetwork import QHostAddress, QTcpServer
from PySide6.QtSerialPort import QSerialPort

from TheAntFarm.machine_link.transports import (
    PySerialTransport,
    QtSerialTransport,
    SimulatorTransport,
    TcpTransport,
    default_transport_factory,
    keep_serial_port,
    parse_tcp_address,
    transport_kind,
)

pytestmark = pytest.mark.usefixtures("qapp")


@pytest.mark.parametrize(
    "platform,port_name,has_vid,expected",
    [
        ("linux", "ttyS0", False, False),
        ("linux", "ttyS0", True, True),
        ("linux", "ttyUSB0", False, True),
        ("linux", "ttyACM0", False, True),
        ("linux", "ttyAMA0", False, True),
        ("darwin", "cu.usbmodem101", False, True),
        ("darwin", "cu.Bluetooth", False, False),
        ("darwin", "tty.usbserial-1234", False, True),
        ("win32", "COM1", False, True),
    ],
)
def test_which_serial_ports_are_listed(platform, port_name, has_vid, expected):
    assert keep_serial_port(port_name, has_vid, platform) is expected


@pytest.mark.parametrize(
    "address,expected",
    [
        ("tcp://fluidnc.local", ("fluidnc.local", 23)),
        ("tcp://192.168.4.1:2323", ("192.168.4.1", 2323)),
        ("tcp://[fe80::1]:23", ("fe80::1", 23)),
        ("tcp://host:23/", ("host", 23)),
    ],
)
def test_network_addresses(address, expected):
    assert parse_tcp_address(address) == expected


@pytest.mark.parametrize("address", ["fluidnc.local", "tcp://", "tcp://host:port", "tcp://host:70000"])
def test_invalid_network_addresses(address):
    with pytest.raises(ValueError):
        parse_tcp_address(address)


def test_the_kind_of_an_address():
    assert transport_kind("tcp://a", simulator_enabled=False) == "tcp"
    assert transport_kind("GRBL simulator", simulator_enabled=True) == "simulator"
    assert transport_kind("GRBL simulator", simulator_enabled=False) == "serial"
    assert transport_kind("COM3", simulator_enabled=True) == "serial"


def test_the_default_factory():
    assert isinstance(default_transport_factory("serial", None), QtSerialTransport)
    assert isinstance(default_transport_factory("serial", None, "pyserial"), PySerialTransport)
    assert isinstance(default_transport_factory("tcp", None), TcpTransport)
    assert isinstance(default_transport_factory("simulator", None), SimulatorTransport)


class TestQtSerial:
    @pytest.fixture
    def port(self, mocker):
        port = mocker.Mock(spec=QSerialPort)
        port.open.return_value = True
        port.error.return_value = QSerialPort.SerialPortError.NoError
        return port

    def test_open_sets_the_name_then_the_baud_rate(self, port):
        transport = QtSerialTransport(port=port)

        assert transport.open("COM1", 115200)

        port.setPortName.assert_called_once_with("COM1")
        port.setBaudRate.assert_called_once_with(115200)

    def test_a_port_that_does_not_open(self, port):
        port.open.return_value = False

        assert not QtSerialTransport(port=port).open("COM1", 115200)
        port.setBaudRate.assert_not_called()

    def test_write_waits_and_flushes(self, port):
        QtSerialTransport(port=port).write(b"G0\n", 200)

        port.write.assert_called_once_with(b"G0\n")
        port.waitForBytesWritten.assert_called_once_with(msecs=200)
        port.flush.assert_called_once_with()

    def test_received_bytes_are_emitted(self, port, qtbot):
        port.readAll.return_value = QByteArray(b"ok\r\n")
        transport = QtSerialTransport(port=port)

        with qtbot.waitSignal(transport.data_received_s, timeout=1000) as blocker:
            transport._read()

        assert blocker.args == [b"ok\r\n"]

    def _signals(self, transport):
        errors, lost = [], []
        transport.error_s.connect(lambda kind, message: errors.append((kind, message)))
        transport.connection_lost_s.connect(lost.append)
        return errors, lost

    def test_errors_that_may_pass_are_named(self, port):
        transport = QtSerialTransport(port=port)
        errors, lost = self._signals(transport)
        port.error.return_value = QSerialPort.SerialPortError.TimeoutError
        port.errorString.return_value = "slow"

        transport._error()
        port.error.return_value = QSerialPort.SerialPortError.NoError
        transport._error()

        assert errors == [("TimeoutError", "slow"), ("", "")]
        assert lost == []

    @pytest.mark.parametrize("error", ["ResourceError", "DeviceNotFoundError"])
    def test_a_pulled_cable_is_a_lost_link(self, port, error):
        transport = QtSerialTransport(port=port)
        errors, lost = self._signals(transport)
        port.isOpen.return_value = True
        port.error.return_value = getattr(QSerialPort.SerialPortError, error)
        port.errorString.return_value = "unplugged"

        transport._error()

        assert lost == ["unplugged"]
        assert errors == []

    def test_a_resource_error_on_a_closed_port_is_not_a_lost_link(self, port):
        """Opening a missing port also reports a ResourceError: that is a failed open, not a loss."""
        transport = QtSerialTransport(port=port)
        errors, lost = self._signals(transport)
        port.isOpen.return_value = False
        port.error.return_value = QSerialPort.SerialPortError.ResourceError
        port.errorString.return_value = "no such port"

        transport._error()

        assert lost == []


class FakeSerial:
    """The part of ``serial.Serial`` that the transport uses."""

    def __init__(self, device, baud_rate, timeout, write_timeout):
        self.device = device
        self.baud_rate = baud_rate
        self.is_open = True
        self.incoming = [b"Grbl 1.1h ['$' for help]\r\n"]
        self.written = []
        self.fail = None
        self.data_ready = threading.Event()
        self.data_ready.set()

    @property
    def in_waiting(self):
        return len(self.incoming[0]) if self.incoming else 0

    def read(self, size):
        if self.fail:
            raise self.fail
        if self.incoming:
            return self.incoming.pop(0)
        self.data_ready.wait(0.01)
        return b""

    def write(self, data):
        if self.fail:
            raise self.fail
        self.written.append(data)

    def flush(self):
        pass

    def cancel_read(self):
        pass

    def close(self):
        self.is_open = False


class TestPySerial:
    @pytest.fixture
    def transport(self):
        made = []

        def factory(*args, **kwargs):
            made.append(FakeSerial(*args, **kwargs))
            return made[-1]

        transport = PySerialTransport(serial_factory=factory)
        transport.made = made
        yield transport
        transport.close()

    def test_received_bytes_arrive_from_the_reader_thread(self, transport, qtbot):
        with qtbot.waitSignal(transport.data_received_s, timeout=2000) as blocker:
            assert transport.open("COM1", 115200)

        assert blocker.args == [b"Grbl 1.1h ['$' for help]\r\n"]
        assert transport.made[0].baud_rate == 115200

    def test_write(self, transport):
        transport.open("COM1", 115200)

        assert transport.write(b"?", 200)
        assert transport.made[0].written == [b"?"]

    def test_close(self, transport):
        transport.open("COM1", 115200)
        serial = transport.made[0]

        transport.close()

        assert not serial.is_open
        assert not transport.is_open()

    def test_a_port_that_does_not_open(self):
        import serial

        def refuse(*args, **kwargs):
            raise serial.SerialException("could not open port 'COM9'")

        transport = PySerialTransport(serial_factory=refuse)

        assert not transport.open("COM9", 115200)
        assert "COM9" in transport.error_string()

    def test_an_unplugged_port_is_lost_once(self, transport, qtbot):
        import serial

        transport.open("COM1", 115200)
        lost = []
        transport.connection_lost_s.connect(lost.append)

        with qtbot.waitSignal(transport.connection_lost_s, timeout=2000):
            transport.made[0].fail = serial.SerialException("device disconnected")
        assert not transport.write(b"?", 200)

        assert lost == ["device disconnected"]

    def test_device_names(self, transport, mocker):
        mocker.patch("TheAntFarm.machine_link.transports.sys.platform", "linux")
        assert transport._device("ttyUSB0") == "/dev/ttyUSB0"
        assert transport._device("/dev/ttyUSB0") == "/dev/ttyUSB0"
        mocker.patch("TheAntFarm.machine_link.transports.sys.platform", "win32")
        assert transport._device("COM3") == "COM3"


class TestTcp:
    """A real socket against a local server."""

    @pytest.fixture
    def server(self):
        server = QTcpServer()
        assert server.listen(QHostAddress.SpecialAddress.LocalHost, 0)
        server.clients = []
        server.newConnection.connect(lambda: server.clients.append(server.nextPendingConnection()))
        yield server
        server.close()

    @pytest.fixture
    def transport(self):
        transport = TcpTransport()
        yield transport
        transport.close()

    def _open(self, transport, server, qtbot):
        assert transport.open(f"tcp://127.0.0.1:{server.serverPort()}", 115200)
        qtbot.waitUntil(lambda: len(server.clients) == 1, timeout=2000)
        return server.clients[0]

    def test_both_ways(self, transport, server, qtbot):
        client = self._open(transport, server, qtbot)
        assert transport.is_open()

        assert transport.write(b"?", 1000)
        qtbot.waitUntil(lambda: client.bytesAvailable() > 0, timeout=2000)
        assert client.readAll().data() == b"?"

        with qtbot.waitSignal(transport.data_received_s, timeout=2000) as blocker:
            client.write(b"<Idle|MPos:0.000,0.000,0.000>\r\n")
            client.flush()
        assert blocker.args == [b"<Idle|MPos:0.000,0.000,0.000>\r\n"]

    def test_the_server_closing_is_a_lost_connection(self, transport, server, qtbot):
        client = self._open(transport, server, qtbot)

        with qtbot.waitSignal(transport.connection_lost_s, timeout=2000) as blocker:
            client.disconnectFromHost()

        assert "closed the connection" in blocker.args[0]

    def test_keep_alive_is_on(self, transport, server, qtbot):
        from PySide6.QtNetwork import QAbstractSocket

        self._open(transport, server, qtbot)

        assert transport.socket.socketOption(QAbstractSocket.SocketOption.KeepAliveOption) == 1

    def test_a_silent_network_is_a_lost_connection(self, transport, server, qtbot):
        """A WiFi drop may never close the socket: no answer to the status queries is a loss too."""
        transport.SILENCE_TIMEOUT_MS = 200
        client = self._open(transport, server, qtbot)
        lost = []
        transport.connection_lost_s.connect(lost.append)
        client.write(b"<Idle|MPos:0.000,0.000,0.000>\r\n")
        client.flush()

        qtbot.waitUntil(lambda: bool(lost), timeout=2000)
        qtbot.wait(100)

        assert lost == ["no answer from " + transport.address + " for 0.2 s"]
        assert not transport.is_open()

    def test_data_keeps_the_link_alive(self, transport, server, qtbot):
        transport.SILENCE_TIMEOUT_MS = 300
        client = self._open(transport, server, qtbot)
        lost = []
        transport.connection_lost_s.connect(lost.append)

        for _ in range(6):
            client.write(b"ok\r\n")
            client.flush()
            qtbot.wait(100)

        assert lost == []

    def test_no_silence_check_before_the_first_answer(self, transport, server, qtbot):
        transport.SILENCE_TIMEOUT_MS = 100
        self._open(transport, server, qtbot)
        lost = []
        transport.connection_lost_s.connect(lost.append)

        qtbot.wait(300)

        assert lost == []

    def test_closing_is_not_a_lost_connection(self, transport, server, qtbot):
        self._open(transport, server, qtbot)
        lost = []
        transport.connection_lost_s.connect(lost.append)

        transport.close()
        qtbot.wait(100)

        assert lost == []
        assert not transport.is_open()

    def test_nobody_listening(self, transport, server):
        port = server.serverPort()
        server.close()

        assert not transport.open(f"tcp://127.0.0.1:{port}", 115200)
        assert transport.error_string()

    def test_an_invalid_address(self, transport):
        assert not transport.open("tcp://host:port", 115200)
        assert "Invalid network address" in transport.error_string()


class TestSimulator:
    def test_the_banner_arrives_on_open(self, qtbot):
        transport = SimulatorTransport(speed=10.0)
        received = []
        transport.data_received_s.connect(received.append)

        assert transport.open("GRBL simulator", 115200)
        qtbot.waitUntil(lambda: bool(received), timeout=1000)

        assert b"Grbl 1.1" in b"".join(received)
        assert transport.write(b"?", 200)
        transport.close()
        assert not transport.is_open()
        assert not transport.write(b"?", 200)
        qtbot.wait(50)  # let the simulator deliver what it still holds while the transport exists

    def test_speed(self):
        transport = SimulatorTransport(speed=2.0)
        transport.speed = 7.0

        assert transport.port.speed == 7.0
