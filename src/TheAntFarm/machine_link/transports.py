"""Byte streams to a machine controller: serial ports, network sockets and the GRBL simulator.

A :class:`Transport` knows nothing of G-code or of the firmware: it opens an address, writes bytes and
emits the bytes it receives. The serial worker splits them into lines and the controller reads them
through a dialect. Every transport lives in the thread of the serial worker.

Addresses:

- ``tcp://<host>[:<port>]``: a network connection (FluidNC answers on port 23);
- the simulator port name: the GRBL simulator;
- any other name: a serial port, opened with ``QSerialPort`` or ``pyserial`` (the serial backend).
"""

import logging
import sys
import threading
from typing import Callable, List, Optional, Tuple

from grbl_simulator import SIMULATOR_PORT_NAME, SimulatedSerialPort
from PySide6.QtCore import QIODevice, QObject, QTimer, Signal
from PySide6.QtNetwork import QAbstractSocket, QTcpSocket
from PySide6.QtSerialPort import QSerialPort, QSerialPortInfo

logger = logging.getLogger(__name__)

TCP_PREFIX = "tcp://"
TCP_DEFAULT_PORT = 23
TCP_CONNECT_TIMEOUT_MS = 3000
SERIAL_BACKENDS = ("qt", "pyserial")
DEFAULT_SERIAL_BACKEND = "qt"


class Transport(QObject):
    """A byte stream to a controller.

    Every transport reports trouble in the same two ways:

    - ``error_s(kind, message)``: an error that may pass, such as a slow write; the worker counts them and
      closes after too many. An empty ``kind`` says that the error is over.
    - ``connection_lost_s(message)``: the link is gone (cable pulled, device vanished, socket closed,
      network silent). Emitted once per connection; the worker then tries to reconnect or closes.
    """

    data_received_s = Signal(bytes)
    error_s = Signal(str, str)
    connection_lost_s = Signal(str)

    kind = ""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self.address = ""

    def open(self, address: str, baud_rate: int) -> bool:
        raise NotImplementedError

    def close(self) -> None:
        raise NotImplementedError

    def is_open(self) -> bool:
        raise NotImplementedError

    def write(self, data: bytes, timeout_ms: int) -> bool:
        """Write ``data`` and wait up to ``timeout_ms`` for it to leave; False when it could not."""
        raise NotImplementedError

    def error_string(self) -> str:
        return ""


def keep_serial_port(name: str, has_vendor_id: bool, platform: str = "") -> bool:
    """Whether a serial port is worth listing: USB adapters, not the internal ports of Linux and macOS."""
    platform = platform or sys.platform
    if has_vendor_id:
        return True
    if platform.startswith("linux"):
        return name.startswith(("ttyUSB", "ttyACM", "ttyAMA"))
    if platform.startswith("darwin"):
        return "usb" in name.lower()
    return True  # Windows: show all


def qt_serial_ports() -> Tuple[List[str], List[int]]:
    """The serial ports and baud rates that ``QSerialPortInfo`` knows."""
    ports = QSerialPortInfo().availablePorts()
    names = sorted(port.portName() for port in ports if keep_serial_port(port.portName(), port.hasVendorIdentifier()))
    bauds = ports[0].standardBaudRates() if ports else QSerialPortInfo.standardBaudRates()
    return names, list(bauds)


def pyserial_ports() -> Tuple[List[str], List[int]]:
    """The serial ports that ``pyserial`` finds, named as ``QSerialPort`` names them."""
    from serial.tools import list_ports

    names = []
    for port in list_ports.comports():
        name = port.device.rsplit("/", 1)[-1]
        if keep_serial_port(name, port.vid is not None):
            names.append(name)
    return sorted(names), list(QSerialPortInfo.standardBaudRates())


def list_serial_ports(backend: str) -> Tuple[List[str], List[int]]:
    return pyserial_ports() if backend == "pyserial" else qt_serial_ports()


class QtSerialTransport(Transport):
    """A serial port through ``QSerialPort``."""

    kind = "serial"
    # Qt reports a pulled cable as ResourceError, sometimes only once: it is a lost link, not a count.
    LINK_GONE = (QSerialPort.SerialPortError.ResourceError, QSerialPort.SerialPortError.DeviceNotFoundError)

    def __init__(self, parent: Optional[QObject] = None, port: Optional[QSerialPort] = None) -> None:
        super().__init__(parent)
        self.port = port if port is not None else QSerialPort(self)
        self.port.readyRead.connect(self._read)
        self.port.errorOccurred.connect(self._error)

    def open(self, address: str, baud_rate: int) -> bool:
        self.address = address
        self.port.setPortName(address)
        if not self.port.open(QIODevice.ReadWrite):
            return False
        self.port.setBaudRate(baud_rate)
        return True

    def close(self) -> None:
        self.port.close()

    def is_open(self) -> bool:
        return self.port.isOpen()

    def write(self, data: bytes, timeout_ms: int) -> bool:
        self.port.write(data)
        written = self.port.waitForBytesWritten(msecs=timeout_ms)
        self.port.flush()
        return bool(written)

    def error_string(self) -> str:
        return self.port.errorString()

    def _read(self) -> None:
        data = self.port.readAll().data()
        if data:
            self.data_received_s.emit(bytes(data))

    def _error(self, *args) -> None:
        error = self.port.error()
        if error == QSerialPort.SerialPortError.NoError:
            self.error_s.emit("", "")
        elif error in self.LINK_GONE and self.port.isOpen():
            self.connection_lost_s.emit(self.port.errorString() or getattr(error, "name", str(error)))
        else:
            self.error_s.emit(getattr(error, "name", str(error)), self.port.errorString())


class PySerialTransport(Transport):
    """A serial port through ``pyserial``, read by a thread of its own."""

    kind = "serial"
    READ_TIMEOUT_S = 0.05

    def __init__(self, parent: Optional[QObject] = None, serial_factory: Optional[Callable] = None) -> None:
        super().__init__(parent)
        self._serial_factory = serial_factory
        self._serial = None
        self._reader: Optional[threading.Thread] = None
        self._closing = threading.Event()
        self._error = ""

    def _device(self, address: str) -> str:
        if sys.platform.startswith("win") or "/" in address:
            return address
        return "/dev/" + address

    def open(self, address: str, baud_rate: int) -> bool:
        import serial

        self.address = address
        factory = self._serial_factory or serial.Serial
        try:
            self._serial = factory(self._device(address), baud_rate, timeout=self.READ_TIMEOUT_S, write_timeout=1.0)
        except (serial.SerialException, OSError, ValueError) as e:
            self._error = str(e)
            self._serial = None
            return False
        self._closing.clear()
        self._reader = threading.Thread(target=self._read_loop, name=f"pyserial {address}", daemon=True)
        self._reader.start()
        return True

    def close(self) -> None:
        self._closing.set()
        if self._serial is not None and hasattr(self._serial, "cancel_read"):
            self._serial.cancel_read()
        if self._reader is not None:
            self._reader.join(timeout=1.0)
            self._reader = None
        if self._serial is not None:
            self._serial.close()
            self._serial = None

    def is_open(self) -> bool:
        return self._serial is not None and self._serial.is_open

    def write(self, data: bytes, timeout_ms: int) -> bool:
        import serial

        try:
            self._serial.write(data)
            self._serial.flush()
            return True
        except serial.SerialTimeoutException as e:
            self.error_s.emit("WriteTimeout", str(e))
        except (serial.SerialException, OSError) as e:
            self._lost(str(e))
        return False

    def error_string(self) -> str:
        return self._error

    def _read_loop(self) -> None:
        import serial

        port = self._serial
        while not self._closing.is_set():
            try:
                data = port.read(port.in_waiting or 1)
            except (serial.SerialException, OSError, TypeError, AttributeError) as e:
                self._lost(str(e))
                return
            if data:
                self.data_received_s.emit(bytes(data))

    def _lost(self, message: str) -> None:
        if not self._closing.is_set():
            self._closing.set()
            self._error = message
            self.connection_lost_s.emit(message)


class SimulatorTransport(Transport):
    """The GRBL simulator, behind the part of ``QSerialPort`` it imitates."""

    kind = "simulator"

    def __init__(self, parent: Optional[QObject] = None, speed: float = 1.0) -> None:
        super().__init__(parent)
        self.port = SimulatedSerialPort(self, speed=speed)
        self.port.readyRead.connect(self._read)

    @property
    def speed(self) -> float:
        return self.port.speed

    @speed.setter
    def speed(self, speed: float) -> None:
        self.port.speed = speed

    def open(self, address: str, baud_rate: int) -> bool:
        self.address = address
        self.port.setBaudRate(baud_rate)
        return self.port.open(QIODevice.ReadWrite)

    def close(self) -> None:
        self.port.close()

    def is_open(self) -> bool:
        return self.port.isOpen()

    def write(self, data: bytes, timeout_ms: int) -> bool:
        return self.port.write(data) >= 0

    def _read(self) -> None:
        data = self.port.readAll().data()
        if data:
            self.data_received_s.emit(bytes(data))


def parse_tcp_address(address: str) -> Tuple[str, int]:
    """``tcp://host[:port]`` → ``(host, port)``; ValueError when it is not one."""
    if not address.startswith(TCP_PREFIX):
        raise ValueError(f"Not a network address: {address}")
    rest = address[len(TCP_PREFIX) :].strip().rstrip("/")
    host, sep, port = rest.rpartition(":")
    if not sep:
        host, port = rest, str(TCP_DEFAULT_PORT)
    host = host.strip("[]")
    if not host or not port.isdigit() or not 0 < int(port) < 65536:
        raise ValueError(f"Invalid network address: {address}")
    return host, int(port)


class TcpTransport(Transport):
    """A network connection, as FluidNC offers over WiFi or Ethernet (telnet port 23)."""

    kind = "tcp"
    # The controller asks for a status report every 120 ms and the firmware always answers, so this much
    # silence means a network that dropped without closing the socket (WiFi out of range, board off).
    SILENCE_TIMEOUT_MS = 5000

    def __init__(self, parent: Optional[QObject] = None, socket: Optional[QTcpSocket] = None) -> None:
        super().__init__(parent)
        self.socket = socket if socket is not None else QTcpSocket(self)
        self.socket.readyRead.connect(self._read)
        self.socket.disconnected.connect(self._disconnected)
        self._closing = False
        self._error = ""
        # Armed by the first data received, restarted by each one.
        self._silence = QTimer(self)
        self._silence.setSingleShot(True)
        self._silence.timeout.connect(self._silent)

    def open(self, address: str, baud_rate: int) -> bool:
        self.address = address
        try:
            host, port = parse_tcp_address(address)
        except ValueError as e:
            self._error = str(e)
            return False
        self._closing = False
        self.socket.connectToHost(host, port)
        if not self.socket.waitForConnected(TCP_CONNECT_TIMEOUT_MS):
            self._error = self.socket.errorString()
            self.socket.abort()
            return False
        self.socket.setSocketOption(QAbstractSocket.SocketOption.LowDelayOption, 1)
        self.socket.setSocketOption(QAbstractSocket.SocketOption.KeepAliveOption, 1)
        return True

    def close(self) -> None:
        self._closing = True
        self._silence.stop()
        self.socket.disconnectFromHost()
        if self.socket.state() != QAbstractSocket.SocketState.UnconnectedState:
            self.socket.abort()

    def is_open(self) -> bool:
        return self.socket.state() == QAbstractSocket.SocketState.ConnectedState

    def write(self, data: bytes, timeout_ms: int) -> bool:
        if self.socket.write(data) < 0:
            return False
        return bool(self.socket.waitForBytesWritten(timeout_ms))

    def error_string(self) -> str:
        return self._error or self.socket.errorString()

    def _read(self) -> None:
        data = self.socket.readAll().data()
        if data:
            if not self._closing:
                self._silence.start(self.SILENCE_TIMEOUT_MS)
            self.data_received_s.emit(bytes(data))

    def _disconnected(self) -> None:
        self._lost(f"{self.address} closed the connection")

    def _silent(self) -> None:
        self._lost(f"no answer from {self.address} for {self.SILENCE_TIMEOUT_MS / 1000:g} s")
        self.socket.abort()

    def _lost(self, message: str) -> None:
        if not self._closing:
            self._closing = True
            self._silence.stop()
            self.connection_lost_s.emit(message)


def default_transport_factory(kind: str, parent: QObject, serial_backend: str = DEFAULT_SERIAL_BACKEND) -> Transport:
    """A new transport of ``kind`` (``serial``, ``tcp`` or ``simulator``)."""
    if kind == "tcp":
        return TcpTransport(parent)
    if kind == "simulator":
        return SimulatorTransport(parent)
    return PySerialTransport(parent) if serial_backend == "pyserial" else QtSerialTransport(parent)


def transport_kind(address: str, simulator_enabled: bool) -> str:
    if address.startswith(TCP_PREFIX):
        return "tcp"
    if address == SIMULATOR_PORT_NAME and simulator_enabled:
        return "simulator"
    return "serial"


__all__: List[str] = [
    "DEFAULT_SERIAL_BACKEND",
    "PySerialTransport",
    "QtSerialTransport",
    "SERIAL_BACKENDS",
    "SimulatorTransport",
    "TCP_PREFIX",
    "TcpTransport",
    "Transport",
    "default_transport_factory",
    "keep_serial_port",
    "list_serial_ports",
    "parse_tcp_address",
    "transport_kind",
]
