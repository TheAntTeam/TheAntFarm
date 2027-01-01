import logging
import sys
import traceback
from typing import Optional

from grbl_simulator import SIMULATOR_PORT_NAME, SimulatedSerialPort
from PySide6.QtCore import QIODevice, QObject, Signal, Slot
from PySide6.QtSerialPort import QSerialPort, QSerialPortInfo

logger = logging.getLogger(__name__)


class SerialWorker(QObject):
    open_port_s = Signal(bool)
    update_console_text_s = Signal(str)
    rx_queue_not_empty_s = Signal()
    refresh_port_list_s = Signal()
    get_port_list_s = Signal(list, list)
    close_for_error_s = Signal()
    set_simulator_s = Signal(bool, float)
    set_error_thresholds_s = Signal(int, int)

    def __init__(self, serial_rx_queue, serial_tx_queue):
        super(SerialWorker, self).__init__()
        self.serial_port = QSerialPort(self)
        self.serial_port.readyRead.connect(self.receive)
        self.serial_port.errorOccurred.connect(self.serial_error_manager)
        self.refresh_port_list_s.connect(self.get_port_list)

        self._hardware_port = self.serial_port
        self.simulated_port: Optional[SimulatedSerialPort] = None
        self.simulator_enabled = False
        self.simulator_speed = 1.0
        self.set_simulator_s.connect(self.set_simulator)

        self.serialRxQueue = serial_rx_queue  # FIFO RX Queue to pass data to control thread
        self.serialTxQueue = serial_tx_queue  # FIFO TX Queue to get data from control thread
        self.residual_string = ""

        self.count_queue_sent = 0
        self.count_sent = 0

        # Error handling configuration
        self._consecutive_errors = 0
        self._warning_threshold = 3  # Log errors after this many consecutive errors
        self._critical_threshold = 10  # Close port after this many consecutive errors
        self._last_error_type = None
        self.set_error_thresholds_s.connect(self.set_error_thresholds)

    @Slot()
    def get_port_list(self):
        """Return serial port list."""
        port_l = QSerialPortInfo().availablePorts()
        port_name_l = []
        for port in port_l:
            if port.hasVendorIdentifier():
                port_name_l.append(port.portName())
            else:
                port_name = port.portName()
                if sys.platform.startswith("linux"):
                    if port_name.startswith(("ttyUSB", "ttyACM", "ttyAMA")):
                        port_name_l.append(port_name)
                elif sys.platform.startswith("darwin"):
                    if "usb" in port_name.lower():
                        port_name_l.append(port_name)
                else:  # Windows — show all
                    port_name_l.append(port_name)
        port_name_l.sort()
        if self.simulator_enabled:
            port_name_l.append(SIMULATOR_PORT_NAME)
        bauds_ls = port_l[0].standardBaudRates() if port_l else QSerialPortInfo.standardBaudRates()
        self.get_port_list_s.emit(port_name_l, bauds_ls)

    @Slot(bool, float)
    def set_simulator(self, enabled: bool, speed: float) -> None:
        """List the GRBL simulator among the ports, or not, and set its speed."""
        if enabled != self.simulator_enabled:
            logger.info(f"{SIMULATOR_PORT_NAME} {'listed among' if enabled else 'removed from'} the serial ports.")
        self.simulator_enabled = enabled
        self.simulator_speed = speed
        if self.simulated_port is not None:
            self.simulated_port.speed = speed

    @Slot(int, int)
    def set_error_thresholds(self, warning: int, critical: int) -> None:
        """Set after how many consecutive errors to warn and to close the port; 0 acts on the first, as 1 does."""
        self._warning_threshold = warning
        self._critical_threshold = critical

    def _select_port(self, port: str) -> None:
        """Use the simulator for its port name and the hardware port for any other."""
        if port == SIMULATOR_PORT_NAME and self.simulator_enabled:
            if self.simulated_port is None:
                self.simulated_port = SimulatedSerialPort(self, speed=self.simulator_speed)
                self.simulated_port.readyRead.connect(self.receive)
            if self.serial_port is not self.simulated_port:
                self._hardware_port = self.serial_port
                self.serial_port = self.simulated_port
        elif self.serial_port is self.simulated_port:
            self.serial_port = self._hardware_port

    def open_port(self, port, baud_rate):
        """Open passed serial port. Return outcome of operation. True if success, otherwise False."""
        if port:
            logger.debug("Opening " + port)
            self.update_console_text_s.emit("Opening " + port)
            try:
                self._select_port(port)
                self._discard_unsent()
                self.serial_port.setPortName(port)
                if self.serial_port.open(QIODevice.ReadWrite):
                    self.serial_port.setBaudRate(baud_rate)
                    self.open_port_s.emit(True)
                else:
                    self.update_console_text_s.emit("COM port could not be opened." + self.serial_port.errorString())
                    self.open_port_s.emit(False)
            except IOError:
                logger.debug("COM port already in use.")
                self.update_console_text_s.emit("COM port already in use.")
                self.open_port_s.emit(False)
        else:
            self.update_console_text_s.emit("No port selected.")
            self.open_port_s.emit(False)

    def _discard_unsent(self) -> None:
        """Forget the lines queued while the port was closed: they belong to a job of the last connection."""
        while not self.serialTxQueue.empty():
            self.serialTxQueue.get()
        self.residual_string = ""

    @Slot()
    def close_port(self):
        """Close serial port."""
        logger.debug("Closing " + self.serial_port.portName())
        self.update_console_text_s.emit("Closing " + self.serial_port.portName())
        self.reset_error_count()
        self.serial_port.close()

    @Slot()
    def receive(self):
        if self.serial_port.canReadLine():
            data_out_not_decoded = self.serial_port.readAll().data()
            try:
                data_out = data_out_not_decoded.decode()
            except UnicodeDecodeError as e:
                logger.error(f"Invalid Serial Data, unable to decoding [{data_out_not_decoded}], error: {e}")
                data_out = ""
            if data_out:
                # logger.debug("data in: " + data_out)
                self.residual_string = self.residual_string + data_out
                # logger.debug("Residual string: " + self.residual_string)
                res_split = self.residual_string.splitlines(True)
                self.residual_string = ""
                while res_split:
                    element = res_split.pop(0)
                    if "\n" in element:
                        self.serialRxQueue.put(element)
                        # logger.debug("RXelem: " + element)
                        self.rx_queue_not_empty_s.emit()
                    else:
                        self.residual_string = element
                # logger.debug("Final residual string: " + self.residual_string)

    @Slot(bytes)
    def send(self, data):
        if self.serial_port.isOpen():
            try:
                # logger.debug("data sent: " + str(data))
                self.count_sent += 1
                # logger.debug("Sent count: " + str(self.count_sent))
                if isinstance(data, bytes):
                    self.serial_port.write(data)
                    self.serial_port.waitForBytesWritten(msecs=200)
                elif isinstance(data, int):
                    pass  # do nothing, this should not happen
                else:
                    self.serial_port.write(data.encode())
                    self.serial_port.waitForBytesWritten(msecs=200)
            except AttributeError as e:
                logger.error(e, exc_info=True)
            except Exception:
                logger.error("Uncaught exception: %s", traceback.format_exc())

    @Slot()
    def send_from_queue(self):
        if self.serial_port.isOpen():
            try:
                if not self.serialTxQueue.empty():
                    data = self.serialTxQueue.get()
                    # logger.debug("data sent: " + str(data))
                    self.count_queue_sent += 1
                    logger.debug("Sent count: " + str(self.count_queue_sent))
                    if isinstance(data, bytes):
                        self.serial_port.write(data)
                        self.serial_port.waitForBytesWritten(msecs=1000)
                    elif isinstance(data, int):
                        pass  # do nothing, this should not happen
                        # self.serial_port.write(data)
                    else:
                        self.serial_port.write(data.encode("utf-8"))
                        self.serial_port.waitForBytesWritten(msecs=1000)
                    # if not self.serial_port.waitForBytesWritten(msecs=10):
                    #     logger.debug("data not completely sent: " + str(data))
                    self.serial_port.flush()
            except AttributeError as e:
                logger.error(e, exc_info=True)
            except Exception:
                logger.error("Uncaught exception: %s", traceback.format_exc())

    @Slot()
    def serial_error_manager(self):
        error_type = self.serial_port.error()
        if error_type != QSerialPort.SerialPortError.NoError:
            error_msg = self.serial_port.errorString()

            # Reset counter if error type changes
            if error_type != self._last_error_type:
                self._consecutive_errors = 0
                self._last_error_type = error_type

            self._consecutive_errors += 1

            # Handle different error thresholds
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

    def reset_error_count(self):
        """Reset error counters when connection is manually managed"""
        self._consecutive_errors = 0
        self._last_error_type = None
