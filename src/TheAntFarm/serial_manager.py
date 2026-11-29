"""The serial worker: the link to the machine in its own thread.

It opens a transport for the address the user picks (a serial port, a network address or the simulator),
writes what the controller sends and puts every line received into the RX queue of the controller.
"""

import logging
import traceback
from typing import Callable, List, Optional

from grbl_simulator import SIMULATOR_PORT_NAME
from machine_link.transports import (
    DEFAULT_SERIAL_BACKEND,
    SERIAL_BACKENDS,
    TCP_PREFIX,
    Transport,
    default_transport_factory,
    list_serial_ports,
    transport_kind,
)
from PySide6.QtCore import QObject, QTimer, Signal, Slot

logger = logging.getLogger(__name__)

TransportFactory = Callable[[str, QObject, str], Transport]


class SerialWorker(QObject):
    open_port_s = Signal(bool)
    update_console_text_s = Signal(str)
    rx_queue_not_empty_s = Signal()
    refresh_port_list_s = Signal()
    get_port_list_s = Signal(list, list)
    close_for_error_s = Signal()
    set_simulator_s = Signal(bool, float)
    link_lost_s = Signal(str)  # the link is gone: the controller answers with reconnect_link or give_up_link
    link_restored_s = Signal()  # reconnected after a loss

    SEND_TIMEOUT_MS = 200
    QUEUE_SEND_TIMEOUT_MS = 1000
    # Waits before each reconnection attempt: about 30 s in all, then the port is closed.
    RECONNECT_DELAYS_MS = (500, 1000, 2000, 4000, 8000, 15000)

    def __init__(self, serial_rx_queue, serial_tx_queue, transport_factory: Optional[TransportFactory] = None):
        super(SerialWorker, self).__init__()
        self.refresh_port_list_s.connect(self.get_port_list)
        self._transport_factory = transport_factory or default_transport_factory

        self.transport: Optional[Transport] = None
        self.simulator_transport: Optional[Transport] = None
        self.simulator_enabled = False
        self.simulator_speed = 1.0
        self.set_simulator_s.connect(self.set_simulator)
        self.serial_backend = DEFAULT_SERIAL_BACKEND
        self.network_hosts: List[str] = []

        self.serialRxQueue = serial_rx_queue  # FIFO RX Queue to pass data to control thread
        self.serialTxQueue = serial_tx_queue  # FIFO TX Queue to get data from control thread
        self.residual = b""

        self.count_queue_sent = 0
        self.count_sent = 0

        # Error handling configuration
        self._consecutive_errors = 0
        self._warning_threshold = 3  # Log errors after this many consecutive errors
        self._critical_threshold = 10  # Close port after this many consecutive errors
        self._last_error_type = None

        # Reconnection after a lost link
        self.link_lost = False
        self._link_baud_rate = 0
        self._reconnect_attempt = 0
        self._reconnect_timer = QTimer(self)
        self._reconnect_timer.setSingleShot(True)
        self._reconnect_timer.timeout.connect(self._try_reconnect)

    @Slot()
    def get_port_list(self):
        """Send the serial ports, then the network addresses, then the simulator if it is enabled."""
        names, bauds = list_serial_ports(self.serial_backend)
        names = names + list(self.network_hosts)
        if self.simulator_enabled:
            names.append(SIMULATOR_PORT_NAME)
        self.get_port_list_s.emit(names, bauds)

    @Slot(bool, float)
    def set_simulator(self, enabled: bool, speed: float) -> None:
        """List the GRBL simulator among the ports, or not, and set its speed."""
        if enabled != self.simulator_enabled:
            logger.info(f"{SIMULATOR_PORT_NAME} {'listed among' if enabled else 'removed from'} the serial ports.")
        self.simulator_enabled = enabled
        self.simulator_speed = speed
        if self.simulator_transport is not None:
            self.simulator_transport.speed = speed

    @Slot(str, list)
    def set_link_options(self, serial_backend: str, network_hosts: list) -> None:
        """Choose the serial library and the network addresses to list (``host[:port]``)."""
        if serial_backend not in SERIAL_BACKENDS:
            logger.warning(f"Unknown serial backend {serial_backend!r}, using {DEFAULT_SERIAL_BACKEND}.")
            serial_backend = DEFAULT_SERIAL_BACKEND
        if serial_backend != self.serial_backend and self.transport is not None and self.transport.kind == "serial":
            if not self.transport.is_open():
                self._drop_transport()
        self.serial_backend = serial_backend
        hosts = []
        for host in network_hosts:
            host = host.strip()
            if host:
                hosts.append(host if host.startswith(TCP_PREFIX) else TCP_PREFIX + host)
        self.network_hosts = hosts

    def _drop_transport(self) -> None:
        if self.transport is not None and self.transport is not self.simulator_transport:
            self.transport.deleteLater()
        self.transport = None

    def _transport_for(self, address: str) -> Transport:
        """The transport for ``address``: the simulator is kept between connections, the others are new."""
        kind = transport_kind(address, self.simulator_enabled)
        if self.transport is not None and self.transport.kind == kind and kind != "tcp":
            return self.transport
        self._drop_transport()
        if kind == "simulator":
            if self.simulator_transport is None:
                self.simulator_transport = self._connect(
                    self._transport_factory("simulator", self, self.serial_backend)
                )
                self.simulator_transport.speed = self.simulator_speed
            self.transport = self.simulator_transport
        else:
            self.transport = self._connect(self._transport_factory(kind, self, self.serial_backend))
        return self.transport

    def _connect(self, transport: Transport) -> Transport:
        transport.data_received_s.connect(self.receive)
        transport.error_s.connect(self.serial_error_manager)
        transport.connection_lost_s.connect(self.connection_lost)
        return transport

    def open_port(self, port, baud_rate):
        """Open the port ``port``; emit ``open_port_s`` with the outcome."""
        if port:
            logger.debug("Opening " + port)
            self.update_console_text_s.emit("Opening " + port)
            self._stop_reconnecting()
            self.residual = b""
            self._link_baud_rate = baud_rate
            try:
                transport = self._transport_for(port)
                if transport.open(port, baud_rate):
                    self.open_port_s.emit(True)
                else:
                    self.update_console_text_s.emit("COM port could not be opened." + transport.error_string())
                    self.open_port_s.emit(False)
            except IOError:
                logger.debug("COM port already in use.")
                self.update_console_text_s.emit("COM port already in use.")
                self.open_port_s.emit(False)
        else:
            self.update_console_text_s.emit("No port selected.")
            self.open_port_s.emit(False)

    @Slot()
    def close_port(self):
        """Close the open port, or stop trying to reconnect it."""
        self.reset_error_count()
        self._stop_reconnecting()
        if self.transport is None:
            return
        logger.debug("Closing " + self.transport.address)
        self.update_console_text_s.emit("Closing " + self.transport.address)
        self.transport.close()

    @Slot(bytes)
    def receive(self, data: bytes) -> None:
        """Put every complete line of ``data`` into the RX queue; keep the rest for the next data."""
        lines = (self.residual + data).split(b"\n")
        self.residual = lines.pop()
        for raw in lines:
            try:
                line = (raw + b"\n").decode()
            except UnicodeDecodeError as e:
                logger.error(f"Invalid Serial Data, unable to decoding [{raw}], error: {e}")
                continue
            self.serialRxQueue.put(line)
            self.rx_queue_not_empty_s.emit()

    def _write(self, data, timeout_ms: int) -> None:
        if isinstance(data, int):
            return  # do nothing, this should not happen
        if not isinstance(data, bytes):
            data = data.encode("utf-8")
        self.transport.write(data, timeout_ms)

    def _is_open(self) -> bool:
        return self.transport is not None and self.transport.is_open()

    @Slot(bytes)
    def send(self, data):
        if self._is_open():
            try:
                self.count_sent += 1
                self._write(data, self.SEND_TIMEOUT_MS)
            except AttributeError as e:
                logger.error(e, exc_info=True)
            except Exception:
                logger.error("Uncaught exception: %s", traceback.format_exc())

    @Slot()
    def send_from_queue(self):
        if self._is_open():
            try:
                if not self.serialTxQueue.empty():
                    data = self.serialTxQueue.get()
                    self.count_queue_sent += 1
                    logger.debug("Sent count: " + str(self.count_queue_sent))
                    self._write(data, self.QUEUE_SEND_TIMEOUT_MS)
            except AttributeError as e:
                logger.error(e, exc_info=True)
            except Exception:
                logger.error("Uncaught exception: %s", traceback.format_exc())

    @Slot(str, str)
    def serial_error_manager(self, error_type: str, error_msg: str) -> None:
        """Count errors of the same kind: warn after a few, close the port after too many."""
        if error_type:
            # Reset counter if error type changes
            if error_type != self._last_error_type:
                self._consecutive_errors = 0
                self._last_error_type = error_type

            self._consecutive_errors += 1

            if self._consecutive_errors >= self._critical_threshold:
                logger.error(f"Critical error: {error_type} - {error_msg}")
                logger.error("Too many consecutive errors, closing port")
                self.update_console_text_s.emit(f"Critical error: {error_msg}")
                self.close_for_error_s.emit()
            elif self._consecutive_errors >= self._warning_threshold:
                logger.error(f"Serial error: {error_type} - {error_msg}")
                self.update_console_text_s.emit(f"Warning: {error_msg}")
        else:
            # Reset counters when no error occurs
            self._consecutive_errors = 0
            self._last_error_type = None

    @Slot(str)
    def connection_lost(self, message: str) -> None:
        """The link is gone (cable out, device vanished, socket closed, network silent).

        The port is closed and the controller is asked what to do: give up during a job, reconnect when
        the machine is idle. Further reports of the same loss are ignored.
        """
        if self.link_lost or self.transport is None:
            return
        self.link_lost = True
        logger.error(f"Connection lost: {message}")
        self.update_console_text_s.emit(f"Connection lost: {message}")
        self.transport.close()
        self.residual = b""
        self.link_lost_s.emit(message)

    @Slot()
    def reconnect_link(self) -> None:
        """Try to open the same address again, waiting longer after each failure."""
        if self.link_lost and not self._reconnect_timer.isActive():
            self._reconnect_attempt = 0
            self._schedule_reconnect()

    @Slot()
    def give_up_link(self) -> None:
        """Stay closed and have the user interface disconnect."""
        if self.link_lost:
            self._stop_reconnecting()
            self.close_for_error_s.emit()

    def _schedule_reconnect(self) -> None:
        delay = self.RECONNECT_DELAYS_MS[self._reconnect_attempt]
        self.update_console_text_s.emit(f"Reconnecting in {delay / 1000:g} s")
        self._reconnect_timer.start(delay)

    def _try_reconnect(self) -> None:
        if not self.link_lost or self.transport is None:
            return
        self._reconnect_attempt += 1
        if self.transport.open(self.transport.address, self._link_baud_rate):
            logger.info(f"Reconnected to {self.transport.address}")
            self.update_console_text_s.emit(f"Reconnected to {self.transport.address}")
            self.link_lost = False
            self.reset_error_count()
            self.link_restored_s.emit()
        elif self._reconnect_attempt < len(self.RECONNECT_DELAYS_MS):
            self._schedule_reconnect()
        else:
            self.update_console_text_s.emit(f"Could not reconnect to {self.transport.address}.")
            self.give_up_link()

    def _stop_reconnecting(self) -> None:
        self._reconnect_timer.stop()
        self.link_lost = False

    def reset_error_count(self):
        """Reset error counters when connection is manually managed"""
        self._consecutive_errors = 0
        self._last_error_type = None
