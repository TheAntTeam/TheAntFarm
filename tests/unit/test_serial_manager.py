"""SerialWorker: picks a transport for the address, splits what arrives into lines, writes what the controller sends."""

from queue import Queue

import pytest
from PySide6.QtCore import QObject

from TheAntFarm.grbl_simulator import SIMULATOR_PORT_NAME
from TheAntFarm.machine_link.transports import Transport
from TheAntFarm.serial_manager import SerialWorker


class FakeTransport(Transport):
    """A transport that records what it is asked to do."""

    def __init__(self, kind: str, parent: QObject = None) -> None:
        super().__init__(parent)
        self.kind = kind
        self.opened_with = None
        self.open_result = True
        self.open_error = None
        self._open = False
        self.written = []
        self.closed = 0
        self.speed = 1.0

    def open(self, address, baud_rate):
        if self.open_error:
            raise self.open_error
        self.address = address
        self.opened_with = (address, baud_rate)
        self._open = self.open_result
        return self.open_result

    def close(self):
        self.closed += 1
        self._open = False

    def is_open(self):
        return self._open

    def write(self, data, timeout_ms):
        if isinstance(self.written, Exception):
            raise self.written
        self.written.append(data)
        return True

    def error_string(self):
        return "Permission denied"


class Factory:
    def __init__(self):
        self.made = []

    def __call__(self, kind, parent, serial_backend):
        transport = FakeTransport(kind, parent)
        transport.serial_backend = serial_backend
        self.made.append(transport)
        return transport


@pytest.fixture
def factory():
    return Factory()


@pytest.fixture
def worker(qapp, factory):
    return SerialWorker(Queue(), Queue(), transport_factory=factory)


@pytest.fixture
def open_worker(worker, qtbot):
    with qtbot.waitSignal(worker.open_port_s, timeout=1000):
        worker.open_port("COM1", 115200)
    return worker


def a_real_port(mocker, name="COM3"):
    real = mocker.Mock()
    real.portName.return_value = name
    real.hasVendorIdentifier.return_value = True
    real.standardBaudRates.return_value = [9600, 115200]
    mocker.patch("PySide6.QtSerialPort.QSerialPortInfo.availablePorts", return_value=[real])


def _failing(kind, parent, error):
    transport = FakeTransport(kind, parent)
    transport.open_error = error
    return transport


def _refusing(kind, parent):
    transport = FakeTransport(kind, parent)
    transport.open_result = False
    return transport


class TestOpenAndClose:
    def test_a_serial_port_is_opened_with_its_baud_rate(self, worker, factory, qtbot):
        with qtbot.waitSignal(worker.open_port_s, timeout=1000) as blocker:
            worker.open_port("COM1", 115200)

        assert blocker.args == [True]
        assert [t.kind for t in factory.made] == ["serial"]
        assert factory.made[0].opened_with == ("COM1", 115200)

    def test_close(self, open_worker, factory):
        open_worker.close_port()

        assert factory.made[0].closed == 1

    def test_close_without_a_port_does_nothing(self, worker):
        worker.close_port()

    def test_the_serial_transport_is_reused(self, open_worker, factory):
        open_worker.close_port()
        open_worker.open_port("COM2", 9600)

        assert len(factory.made) == 1
        assert factory.made[0].opened_with == ("COM2", 9600)

    def test_no_port_selected(self, worker, qtbot):
        with qtbot.waitSignal(worker.open_port_s, timeout=1000) as blocker:
            worker.open_port("", 115200)

        assert blocker.args == [False]

    def test_a_port_in_use(self, worker, qtbot):
        worker._transport_factory = lambda kind, parent, backend: _failing(kind, parent, IOError("in use"))
        with qtbot.waitSignal(worker.open_port_s, timeout=1000) as blocker:
            worker.open_port("COM1", 115200)

        assert blocker.args == [False]

    def test_a_port_that_does_not_open(self, worker, qtbot):
        messages = []
        worker.update_console_text_s.connect(messages.append)
        worker._transport_factory = lambda kind, parent, backend: _refusing(kind, parent)

        with qtbot.waitSignal(worker.open_port_s, timeout=1000) as blocker:
            worker.open_port("COM1", 115200)

        assert blocker.args == [False]
        assert messages[-1] == "COM port could not be opened.Permission denied"


class TestTransportChoice:
    def test_a_network_address_opens_a_tcp_transport(self, worker, factory):
        worker.open_port("tcp://fluidnc.local:23", 115200)

        assert factory.made[-1].kind == "tcp"
        assert factory.made[-1].opened_with == ("tcp://fluidnc.local:23", 115200)

    def test_every_network_connection_gets_a_new_socket(self, worker, factory):
        worker.open_port("tcp://a.local", 115200)
        worker.close_port()
        worker.open_port("tcp://a.local", 115200)

        assert [t.kind for t in factory.made] == ["tcp", "tcp"]

    def test_the_serial_backend_reaches_the_factory(self, worker, factory):
        worker.set_link_options("pyserial", [])
        worker.open_port("COM1", 115200)

        assert factory.made[-1].serial_backend == "pyserial"

    def test_a_new_backend_replaces_a_closed_serial_transport(self, open_worker, factory):
        open_worker.close_port()
        open_worker.set_link_options("pyserial", [])
        open_worker.open_port("COM1", 115200)

        assert len(factory.made) == 2
        assert factory.made[-1].serial_backend == "pyserial"

    def test_an_unknown_backend_falls_back_to_qt(self, worker):
        worker.set_link_options("usb-magic", [])

        assert worker.serial_backend == "qt"


class TestPortList:
    def test_serial_ports_then_network_addresses(self, worker, mocker, qtbot):
        a_real_port(mocker)
        worker.set_link_options("qt", ["fluidnc.local", " ", "tcp://10.0.0.2:2323"])

        with qtbot.waitSignal(worker.get_port_list_s, timeout=1000) as blocker:
            worker.get_port_list()

        assert blocker.args == [["COM3", "tcp://fluidnc.local", "tcp://10.0.0.2:2323"], [9600, 115200]]

    def test_without_any_port(self, worker, mocker, qtbot):
        """With no port at all the empty list is still sent, so the UI does not keep a stale port."""
        mocker.patch("PySide6.QtSerialPort.QSerialPortInfo.availablePorts", return_value=[])

        with qtbot.waitSignal(worker.get_port_list_s, timeout=1000) as blocker:
            worker.get_port_list()

        assert blocker.args[0] == []
        assert 115200 in blocker.args[1]

    def test_pyserial_lists_its_own_ports(self, worker, mocker, qtbot):
        port = mocker.Mock(device="/dev/ttyUSB0", vid=0x10C4)
        mocker.patch("serial.tools.list_ports.comports", return_value=[port])
        worker.set_link_options("pyserial", [])

        with qtbot.waitSignal(worker.get_port_list_s, timeout=1000) as blocker:
            worker.get_port_list()

        assert blocker.args[0] == ["ttyUSB0"]


class TestReceive:
    def test_complete_lines_reach_the_queue(self, worker, qtbot):
        with qtbot.waitSignals([worker.rx_queue_not_empty_s] * 2, timeout=1000):
            worker.receive(b"ok\r\n<Idle|MPos:0.000,0.000,0.000>\r\n")

        received = [worker.serialRxQueue.get(), worker.serialRxQueue.get()]
        assert received == ["ok\r\n", "<Idle|MPos:0.000,0.000,0.000>\r\n"]
        assert worker.residual == b""

    def test_a_partial_line_waits_for_the_rest(self, worker):
        worker.receive(b"partial da")
        assert worker.serialRxQueue.empty()

        worker.receive(b"ta\nnext")

        assert worker.serialRxQueue.get() == "partial data\n"
        assert worker.residual == b"next"

    def test_a_character_split_between_two_reads(self, worker):
        text = "[MSG:Température]\n".encode()
        cut = text.index("é".encode()) + 1

        worker.receive(text[:cut])
        worker.receive(text[cut:])

        assert worker.serialRxQueue.get() == "[MSG:Température]\n"

    def test_an_undecodable_line_is_dropped_alone(self, worker):
        worker.receive(b"\xff\xfe invalid\nok\n")

        assert worker.serialRxQueue.get() == "ok\n"
        assert worker.serialRxQueue.empty()

    def test_opening_forgets_the_rest_of_the_last_connection(self, worker):
        worker.receive(b"half a li")
        worker.open_port("COM1", 115200)
        worker.receive(b"ok\n")

        assert worker.serialRxQueue.get() == "ok\n"


class TestSend:
    def test_text_is_encoded(self, open_worker, factory):
        open_worker.send("G0 X0 Y0")

        assert factory.made[0].written == [b"G0 X0 Y0"]

    def test_bytes_are_sent_as_they_are(self, open_worker, factory):
        open_worker.send(b"\x18")

        assert factory.made[0].written == [b"\x18"]

    def test_int_data_is_ignored(self, open_worker, factory):
        open_worker.send(123)

        assert factory.made[0].written == []

    def test_nothing_is_sent_on_a_closed_port(self, open_worker, factory):
        open_worker.close_port()
        open_worker.send("G0 X0")
        open_worker.serialTxQueue.put("G0 X0")
        open_worker.send_from_queue()

        assert factory.made[0].written == []

    def test_nothing_is_sent_without_a_port(self, worker):
        worker.send("G0 X0")

    def test_the_queue(self, open_worker, factory):
        open_worker.serialTxQueue.put("G0 X10 Y10")
        open_worker.serialTxQueue.put(b"G1 X1")
        open_worker.serialTxQueue.put(456)

        for _ in range(3):
            open_worker.send_from_queue()

        assert factory.made[0].written == [b"G0 X10 Y10", b"G1 X1"]
        assert open_worker.count_queue_sent == 3

    @pytest.mark.parametrize("error", [AttributeError("Port closed"), Exception("Unknown error")])
    def test_a_write_error_is_logged(self, open_worker, factory, error, caplog):
        factory.made[0].written = error

        open_worker.send("G0 X0")
        open_worker.serialTxQueue.put("G0 X0")
        open_worker.send_from_queue()

        assert str(error) in caplog.text


class TestErrors:
    def _errors(self, worker, count, kind="ResourceError"):
        for _ in range(count):
            worker.serial_error_manager(kind, "Test Error Message")

    def test_below_the_warning_threshold(self, worker, caplog):
        self._errors(worker, 1)

        assert worker._consecutive_errors == 1
        assert "Serial error:" not in caplog.text

    def test_at_the_warning_threshold(self, worker, qtbot):
        with qtbot.waitSignal(worker.update_console_text_s, timeout=1000) as blocker:
            self._errors(worker, 3)

        assert worker._consecutive_errors == 3
        assert blocker.args == ["Warning: Test Error Message"]

    def test_at_the_critical_threshold(self, worker, qtbot, caplog):
        with qtbot.waitSignal(worker.close_for_error_s, timeout=1000):
            self._errors(worker, 10)

        assert "Critical error:" in caplog.text

    def test_a_new_kind_restarts_the_count(self, worker):
        self._errors(worker, 2)
        self._errors(worker, 1, kind="TimeoutError")

        assert worker._consecutive_errors == 1
        assert worker._last_error_type == "TimeoutError"

    def test_the_end_of_an_error_resets_the_count(self, worker):
        self._errors(worker, 2)
        worker.serial_error_manager("", "")

        assert worker._consecutive_errors == 0
        assert worker._last_error_type is None

    def test_closing_resets_the_count(self, open_worker):
        self._errors(open_worker, 5)

        open_worker.close_port()

        assert open_worker._consecutive_errors == 0

    def test_errors_of_the_transport_are_counted(self, open_worker, factory):
        factory.made[0].error_s.emit("ResourceError", "unplugged")

        assert open_worker._consecutive_errors == 1

    def test_received_data_of_the_transport_reaches_the_queue(self, open_worker, factory):
        factory.made[0].data_received_s.emit(b"ok\n")

        assert open_worker.serialRxQueue.get() == "ok\n"


@pytest.mark.usefixtures("qapp")
class TestWithTheSimulator:
    """The real simulator transport, created by the default factory."""

    @pytest.fixture
    def sim_worker(self):
        worker = SerialWorker(Queue(), Queue())
        worker.set_simulator(True, 20.0)
        yield worker
        if worker.simulator_transport is not None:
            worker.simulator_transport.close()

    def test_the_simulator_is_listed_last(self, sim_worker, mocker, qtbot):
        a_real_port(mocker)
        sim_worker.set_link_options("qt", ["fluidnc.local"])

        with qtbot.waitSignal(sim_worker.get_port_list_s, timeout=1000) as blocker:
            sim_worker.get_port_list()

        assert blocker.args == [["COM3", "tcp://fluidnc.local", SIMULATOR_PORT_NAME], [9600, 115200]]

    def test_the_simulator_answers(self, sim_worker, qtbot):
        with qtbot.waitSignal(sim_worker.open_port_s, timeout=1000) as blocker:
            sim_worker.open_port(SIMULATOR_PORT_NAME, 115200)

        assert blocker.args == [True]
        assert sim_worker.transport is sim_worker.simulator_transport
        assert sim_worker.simulator_transport.speed == 20.0
        qtbot.waitUntil(lambda: sim_worker.serialRxQueue.qsize() >= 2, timeout=1000)
        received = [sim_worker.serialRxQueue.get() for _ in range(2)]
        assert [line.strip() for line in received] == ["", "Grbl 1.1h ['$' for help]"]

    def test_the_simulator_is_created_only_when_opened(self, sim_worker):
        assert sim_worker.simulator_transport is None

    def test_the_simulator_is_kept_between_connections(self, sim_worker, factory):
        sim_worker.open_port(SIMULATOR_PORT_NAME, 115200)
        simulator = sim_worker.simulator_transport
        sim_worker.close_port()
        sim_worker._transport_factory = factory
        sim_worker.open_port("COM3", 115200)
        sim_worker.close_port()
        sim_worker.open_port(SIMULATOR_PORT_NAME, 115200)

        assert sim_worker.transport is simulator
        assert [t.kind for t in factory.made] == ["serial"]

    def test_a_new_speed_reaches_the_open_simulator(self, sim_worker):
        sim_worker.open_port(SIMULATOR_PORT_NAME, 115200)

        sim_worker.set_simulator(True, 5.0)

        assert sim_worker.simulator_transport.speed == 5.0

    def test_a_disabled_simulator_is_not_listed_or_opened(self, sim_worker, mocker, qtbot, factory):
        a_real_port(mocker)
        sim_worker.set_simulator(False, 1.0)
        sim_worker._transport_factory = factory

        with qtbot.waitSignal(sim_worker.get_port_list_s, timeout=1000) as blocker:
            sim_worker.get_port_list()
        sim_worker.open_port(SIMULATOR_PORT_NAME, 115200)

        assert blocker.args[0] == ["COM3"]
        assert [t.kind for t in factory.made] == ["serial"]
        assert sim_worker.simulator_transport is None

    def test_no_simulator_by_default(self, mocker, qtbot):
        a_real_port(mocker)
        worker = SerialWorker(Queue(), Queue())

        with qtbot.waitSignal(worker.get_port_list_s, timeout=1000) as blocker:
            worker.get_port_list()

        assert not worker.simulator_enabled
        assert blocker.args[0] == ["COM3"]

    def test_the_signal_sets_the_simulator(self, sim_worker):
        sim_worker.set_simulator_s.emit(False, 3.0)

        assert not sim_worker.simulator_enabled
        assert sim_worker.simulator_speed == 3.0


class TestLinkLoss:
    """Every transport reports a lost link the same way; the controller chooses reconnect or give up."""

    @pytest.fixture
    def lost_worker(self, open_worker, factory, qtbot):
        open_worker.RECONNECT_DELAYS_MS = (10, 20, 30)
        transport = factory.made[0]
        with qtbot.waitSignal(open_worker.link_lost_s, timeout=1000) as blocker:
            transport.connection_lost_s.emit("cable pulled")
        assert blocker.args == ["cable pulled"]
        return open_worker

    def test_the_port_is_closed_and_the_controller_asked(self, lost_worker, factory):
        assert factory.made[0].closed == 1
        assert lost_worker.link_lost

    def test_nothing_closes_before_the_controller_answers(self, open_worker, factory, qtbot):
        closed = []
        open_worker.close_for_error_s.connect(lambda: closed.append(1))

        factory.made[0].connection_lost_s.emit("cable pulled")
        qtbot.wait(50)

        assert closed == []

    def test_a_loss_is_reported_once(self, lost_worker, factory):
        reports = []
        lost_worker.link_lost_s.connect(reports.append)

        factory.made[0].connection_lost_s.emit("cable pulled")

        assert reports == []

    def test_giving_up_disconnects(self, lost_worker, qtbot):
        with qtbot.waitSignal(lost_worker.close_for_error_s, timeout=1000):
            lost_worker.give_up_link()

        assert not lost_worker.link_lost

    def test_reconnecting_opens_the_same_address(self, lost_worker, factory, qtbot):
        transport = factory.made[0]
        transport.opened_with = None

        with qtbot.waitSignal(lost_worker.link_restored_s, timeout=2000):
            lost_worker.reconnect_link()

        assert transport.opened_with == ("COM1", 115200)
        assert not lost_worker.link_lost
        assert len(factory.made) == 1

    def test_each_failure_waits_longer_then_it_gives_up(self, lost_worker, factory, qtbot):
        messages = []
        lost_worker.update_console_text_s.connect(messages.append)
        factory.made[0].open_result = False

        with qtbot.waitSignal(lost_worker.close_for_error_s, timeout=2000):
            lost_worker.reconnect_link()

        waits = [m for m in messages if m.startswith("Reconnecting in")]
        assert waits == ["Reconnecting in 0.01 s", "Reconnecting in 0.02 s", "Reconnecting in 0.03 s"]
        assert messages[-1] == "Could not reconnect to COM1."

    def test_a_later_attempt_can_succeed(self, lost_worker, factory, qtbot):
        transport = factory.made[0]
        transport.open_result = False
        restored = []
        lost_worker.link_restored_s.connect(lambda: restored.append(1))
        lost_worker.reconnect_link()
        qtbot.wait(15)

        transport.open_result = True
        qtbot.waitUntil(lambda: bool(restored), timeout=2000)

        assert lost_worker._reconnect_attempt >= 2

    def test_disconnecting_stops_the_attempts(self, lost_worker, factory, qtbot):
        transport = factory.made[0]
        transport.opened_with = None
        lost_worker.reconnect_link()

        lost_worker.close_port()
        qtbot.wait(100)

        assert transport.opened_with is None
        assert not lost_worker.link_lost

    def test_a_qt_serial_resource_error_takes_the_same_path(self, qapp, mocker, qtbot):
        from PySide6.QtSerialPort import QSerialPort

        from TheAntFarm.machine_link.transports import QtSerialTransport

        port = mocker.Mock(spec=QSerialPort)
        port.open.return_value = True
        port.isOpen.return_value = True
        worker = SerialWorker(
            Queue(), Queue(), transport_factory=lambda kind, parent, backend: QtSerialTransport(parent, port)
        )
        worker.open_port("COM1", 115200)
        port.error.return_value = QSerialPort.SerialPortError.ResourceError
        port.errorString.return_value = "The device was removed"

        with qtbot.waitSignal(worker.link_lost_s, timeout=1000) as blocker:
            worker.transport._error()

        assert blocker.args == ["The device was removed"]
        assert worker._consecutive_errors == 0
        port.close.assert_called()
