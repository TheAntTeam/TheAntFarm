"""AntFarmCore: commands, events and state of the machine side, for any front end.

Threads: the core lives in the thread that creates it (the GUI thread of the desktop application). The
controller and the serial workers live in their own threads. So that the front end never runs worker code in
its own thread:

- every command emits a private request signal connected to the worker (a queued call);
- every worker signal is forwarded by a core signal of the same name, delivered in the core's thread;
- the state a front end reads synchronously (homing, the data and bounding box of the loaded G-code files)
  is kept by the core from the worker's events, never read from the worker.

QtCore is kept on purpose until the headless step (decision of 2026-11-29).
"""

import logging
import queue
from collections import OrderedDict as Od
from typing import Dict, List, Optional, Tuple

from PySide6.QtCore import QDeadlineTimer, QMetaObject, QObject, Qt, QThread, Signal

logger = logging.getLogger(__name__)

# Worker signals forwarded unchanged by the core (same name, same arguments).
CONTROLLER_EVENTS = (
    "update_layer_s",
    "update_path_s",
    "update_status_s",
    "update_console_text_s",
    "update_file_progress_s",
    "touched_probe_s",
    "update_probe_s",
    "update_bbox_s",
    "update_gcode_s",
    "gcode_vectorized_s",
    "line_rejected_s",
    "stop_send_s",
    "stop_done_s",
    "report_status_report_s",
    "update_align_layer_s",
    "update_align_layer_view_s",
    "update_align_points_s",
    "update_camera_image_s",
    "update_camera_list_s",
)
SERIAL_EVENTS = ("get_port_list_s", "open_port_s", "close_for_error_s", "link_lost_s", "link_restored_s")


class AntFarmCore(QObject):
    """The machine side of The Ant Farm, seen by a front end."""

    THREAD_STOP_TIMEOUT_MS = 3000  # shared by the threads, more than a blocking serial write (1 s)

    # ---- Events (forwarded from the workers) ---- #
    # CAM
    update_layer_s = Signal(Od, str, str, bool)  # geometries, layer tag, file path, is an Excellon
    update_path_s = Signal(str, list)  # layer tag, toolpaths
    # Machine
    update_status_s = Signal(Od)
    update_console_text_s = Signal(str)  # controller and serial messages for the console
    update_file_progress_s = Signal(float, str)
    touched_probe_s = Signal()
    update_probe_s = Signal(list)
    line_rejected_s = Signal(str, str, int)  # error, line, file line number: the machine is on hold
    stop_send_s = Signal()  # the job must be stopped (the front end calls stop_job)
    stop_done_s = Signal()  # a stopped job has ended
    report_status_report_s = Signal(Od)
    homed_changed_s = Signal(bool)
    link_lost_s = Signal(str)  # the link dropped; reconnecting unless a job was running (then close_for_error_s)
    link_restored_s = Signal()
    firmware_changed_s = Signal(str)  # the firmware the machine named in its banner: "GRBL 1.1", "FluidNC"
    gcode_info_changed_s = Signal(str)  # path: gcode_data and gcode_bbox of the file are new
    # G-code files
    update_bbox_s = Signal(tuple)
    update_gcode_s = Signal(str, list, bool, bool)  # tag, vectors, visible, redraw
    gcode_vectorized_s = Signal(str)  # path
    # Align and camera
    update_align_layer_s = Signal(Od, str, str, bool)
    update_align_layer_view_s = Signal(list)
    update_align_points_s = Signal(list)
    update_camera_image_s = Signal(object)  # RGB frame as a numpy array, or None
    update_camera_list_s = Signal(list)
    # Serial link
    get_port_list_s = Signal(list, list)  # port names, baud rates
    open_port_s = Signal(bool)  # connected
    close_for_error_s = Signal()

    # ---- Requests to the workers (private: call the methods below) ---- #
    _execute_gcode_cmd_r = Signal(object)  # str or bytes (real-time commands)
    _execute_user_interface_cmd_r = Signal(str, tuple)
    _set_override_r = Signal(str, int)
    _send_gcode_file_r = Signal(str)
    _stop_gcode_file_r = Signal()
    _pause_resume_r = Signal()
    _resume_after_rejected_line_r = Signal()
    _stop_job_for_close_r = Signal()
    _start_tool_change_r = Signal()
    _reset_dro_status_updated_r = Signal()
    _on_controller_connection_r = Signal(bool)
    _cmd_probe_r = Signal(float)
    _cmd_auto_bed_levelling_r = Signal(tuple, tuple)
    _set_abl_active_r = Signal(bool)
    _vectorize_new_gcode_file_r = Signal(str)
    _select_active_gcode_r = Signal(str)
    _remove_gcode_r = Signal(str)
    _get_boundary_box_r = Signal()
    _report_status_report_r = Signal()
    _update_gerber_cfg_r = Signal()
    _load_new_layer_r = Signal(str, str)
    _generate_new_path_r = Signal(str, Od, str)
    _load_new_align_layer_r = Signal(str, str)
    _set_align_is_active_r = Signal(bool)
    _set_align_active_r = Signal(bool, list)
    _update_threshold_value_r = Signal(int)
    _flip_align_layer_horizontally_r = Signal(bool)
    _flip_align_layer_vertically_r = Signal(bool)
    _add_new_align_point_r = Signal(list, bool)
    _remove_align_points_r = Signal(list)
    _refresh_camera_list_r = Signal()
    _update_camera_selected_r = Signal(int)
    _update_camera_zoom_value_r = Signal(int)
    _set_camera_rotation_r = Signal(float)
    _set_camera_flip_h_r = Signal(bool)
    _set_camera_flip_v_r = Signal(bool)
    # to the serial worker
    _open_port_sr = Signal(str, int)
    _close_port_sr = Signal()
    _set_simulator_sr = Signal(bool, float)
    _set_link_options_sr = Signal(str, list)
    _get_port_list_sr = Signal()

    def __init__(self, settings, control_worker=None, serial_worker=None, parent=None):
        """Create the workers (or use the given ones, for tests) and wire them; ``start`` runs the threads."""
        super().__init__(parent)
        self.settings = settings
        self.rx_queue: queue.Queue = queue.Queue()
        self.tx_queue: queue.Queue = queue.Queue()
        if control_worker is None:
            from controller.controller_manager import ControllerWorker

            control_worker = ControllerWorker(self.rx_queue, self.tx_queue, settings)
        if serial_worker is None:
            from serial_manager import SerialWorker

            serial_worker = SerialWorker(self.rx_queue, self.tx_queue)
        self.control_worker = control_worker
        self.serial_worker = serial_worker
        self.control_thread = QThread(self)
        self.control_thread.setObjectName("control_T")
        self.serial_thread = QThread(self)
        self.serial_thread.setObjectName("serial_T")

        # State kept in the core's thread.
        self._homed = False
        self._firmware = ""
        self._gcode_info: Dict[str, Tuple[str, list, Optional[tuple]]] = {}

        self._wire()

    # ------------------------------------------------------------------ #
    # Wiring and lifecycle
    # ------------------------------------------------------------------ #
    def _wire(self) -> None:
        cw, sw = self.control_worker, self.serial_worker
        for name in CONTROLLER_EVENTS:
            getattr(cw, name).connect(getattr(self, name))
        for name in SERIAL_EVENTS:
            getattr(sw, name).connect(getattr(self, name))
        sw.update_console_text_s.connect(self.update_console_text_s)
        cw.homed_changed_s.connect(self._on_homed_changed)
        cw.dialect_changed_s.connect(self._on_dialect_changed)
        cw.gcode_info_s.connect(self._on_gcode_info)

        # Controller and serial link (was done by the Control tab).
        cw.serial_send_s.connect(sw.send)
        cw.serial_tx_available_s.connect(sw.send_from_queue)
        sw.link_lost_s.connect(cw.on_link_lost)
        sw.link_restored_s.connect(cw.on_link_restored)
        cw.reconnect_link_s.connect(sw.reconnect_link)
        cw.give_up_link_s.connect(sw.give_up_link)
        sw.rx_queue_not_empty_s.connect(cw.parse_rx_queue)

        # Requests: each private signal calls the worker method of the same name in the worker's thread
        # (``_<method>_r`` for the controller, ``_<method>_sr`` for the serial worker).
        for name in dir(type(self)):
            if name.startswith("_") and name.endswith("_r"):
                getattr(self, name).connect(getattr(cw, name[1:-2]))
            elif name.startswith("_") and name.endswith("_sr"):
                getattr(self, name).connect(getattr(sw, name[1:-3]))

    def start(self) -> None:
        """Move the workers to their threads and start them."""
        self.control_worker.moveToThread(self.control_thread)
        # The worker's timers are created, started and stopped in the control thread: a timer can only be
        # started or stopped from its own thread (``started`` and ``finished`` are emitted from that thread).
        self.control_thread.started.connect(self.control_worker.init_timers, Qt.DirectConnection)
        self.control_thread.finished.connect(self.control_worker.stop_timers, Qt.DirectConnection)
        self.control_thread.start()
        self.serial_worker.moveToThread(self.serial_thread)
        self.serial_thread.start()

    def shutdown(self) -> None:
        """Close the serial port and stop the worker threads, waiting for them up to a shared deadline.

        ``quit()`` does not interrupt a slot that is running: the thread stops when the slot returns. A thread
        still running at the deadline is logged and left behind rather than terminated, which could leave the
        serial port or Qt in a broken state.
        """
        QMetaObject.invokeMethod(self.serial_worker, "close_port", Qt.BlockingQueuedConnection)
        self.control_worker.stop_timers()  # those of the core's thread, if any (the others stop with the thread)
        self.serial_thread.quit()
        self.control_thread.quit()
        deadline = QDeadlineTimer(self.THREAD_STOP_TIMEOUT_MS)
        for name, thread in (("Serial", self.serial_thread), ("Control", self.control_thread)):
            if thread.wait(deadline):
                logger.info(f"{name} thread stopped")
            else:
                logger.warning(f"{name} thread still running {self.THREAD_STOP_TIMEOUT_MS} ms after the close")

    # ------------------------------------------------------------------ #
    # State
    # ------------------------------------------------------------------ #
    @property
    def homed(self) -> bool:
        """The machine has been homed since the connection and no alarm has lost its position."""
        return self._homed

    def _on_homed_changed(self, homed: bool) -> None:
        self._homed = homed
        self.homed_changed_s.emit(homed)

    @property
    def firmware(self) -> str:
        """The firmware that the machine named when it started, empty until it has."""
        return self._firmware

    def _on_dialect_changed(self, name: str) -> None:
        self._firmware = name
        self.firmware_changed_s.emit(name)

    def _on_gcode_info(self, path: str, tag: str, vectors: list, bbox: object) -> None:
        self._gcode_info[path] = (tag, vectors, bbox)
        self.gcode_info_changed_s.emit(path)

    def gcode_data(self, path: str) -> Tuple[str, list]:
        """The tag and the vectors of a loaded G-code file (``KeyError`` when the file is not loaded)."""
        tag, vectors, _ = self._gcode_info[path]
        return tag, vectors

    def gcode_bbox(self, path: str) -> Optional[tuple]:
        """The bounding box of a loaded G-code file (x, y, z minima, then the maxima), or None when unknown."""
        info = self._gcode_info.get(path)
        return None if info is None else info[2]

    # ------------------------------------------------------------------ #
    # Commands: machine
    # ------------------------------------------------------------------ #
    def send_command(self, cmd) -> None:
        """Send a G-code line or a real-time command (``bytes``) to the machine."""
        self._execute_gcode_cmd_r.emit(cmd)

    def machine_command(self, key: str, values) -> None:
        """Run a named command of the commands manager (jog, homing, zero, ...)."""
        self._execute_user_interface_cmd_r.emit(key, values)

    def set_override(self, kind: str, value: int) -> None:
        self._set_override_r.emit(kind, value)

    def start_job(self, gcode_path: str) -> None:
        self._send_gcode_file_r.emit(gcode_path)

    def stop_job(self) -> None:
        self._stop_gcode_file_r.emit()

    def pause_resume(self) -> None:
        self._pause_resume_r.emit()

    def resume_after_rejected_line(self) -> None:
        self._resume_after_rejected_line_r.emit()

    def stop_job_for_close(self) -> None:
        """Stop the running job without blocking; ``stop_done_s`` follows once the machine is reset."""
        self._stop_job_for_close_r.emit()

    def start_tool_change(self) -> None:
        self._start_tool_change_r.emit()

    def reset_status(self) -> None:
        """Forget the last position readout (after a reset or a reconnection)."""
        self._reset_dro_status_updated_r.emit()

    def set_connected(self, connected: bool) -> None:
        """Tell the controller that the link to the machine has been opened or closed."""
        self._on_controller_connection_r.emit(connected)

    def probe(self, z_min: float) -> None:
        self._cmd_probe_r.emit(z_min)

    def auto_bed_levelling(self, bbox: tuple, steps: tuple) -> None:
        self._cmd_auto_bed_levelling_r.emit(bbox, steps)

    def set_abl_active(self, active: bool) -> None:
        self._set_abl_active_r.emit(active)

    def request_status_report(self) -> None:
        """Ask for the last status report; it arrives with ``report_status_report_s``."""
        self._report_status_report_r.emit()

    def update_gerber_cfg(self) -> None:
        self._update_gerber_cfg_r.emit()

    # ------------------------------------------------------------------ #
    # Commands: G-code files
    # ------------------------------------------------------------------ #
    def load_gcode(self, path: str) -> None:
        """Read and vectorize a G-code file; ``gcode_vectorized_s`` follows."""
        self._vectorize_new_gcode_file_r.emit(path)

    def select_gcode(self, path: str) -> None:
        """Make a loaded file the active one (applies or removes alignment and ABL); ``update_gcode_s`` follows."""
        self._select_active_gcode_r.emit(path)

    def remove_gcode(self, path: str) -> None:
        self._gcode_info.pop(path, None)
        self._remove_gcode_r.emit(path)

    def request_bbox(self) -> None:
        """Ask for the bounding box of the active file; it arrives with ``update_bbox_s``."""
        self._get_boundary_box_r.emit()

    # ------------------------------------------------------------------ #
    # Commands: CAM
    # ------------------------------------------------------------------ #
    def load_layer(self, tag: str, path: str) -> None:
        self._load_new_layer_r.emit(tag, path)

    def generate_path(self, tag: str, cfg: Od, machining_type: str) -> None:
        """Compute the toolpaths of a layer and write its G-code file; ``update_path_s`` follows."""
        self._generate_new_path_r.emit(tag, cfg, machining_type)

    # ------------------------------------------------------------------ #
    # Commands: align and camera
    # ------------------------------------------------------------------ #
    def load_align_layer(self, tag: str, path: str) -> None:
        self._load_new_align_layer_r.emit(tag, path)

    def set_camera_active(self, active: bool) -> None:
        """Start or stop sending camera frames (the Align tab is shown or hidden)."""
        self._set_align_is_active_r.emit(active)

    def set_align_active(self, active: bool, align_data: List) -> None:
        self._set_align_active_r.emit(active, align_data)

    def set_threshold(self, value: int) -> None:
        self._update_threshold_value_r.emit(value)

    def flip_align_layer_horizontally(self, flipped: bool) -> None:
        self._flip_align_layer_horizontally_r.emit(flipped)

    def flip_align_layer_vertically(self, flipped: bool) -> None:
        self._flip_align_layer_vertically_r.emit(flipped)

    def add_align_point(self, geometry_point: list, offset_flag: bool) -> None:
        self._add_new_align_point_r.emit(geometry_point, offset_flag)

    def remove_align_points(self, rows: List[int]) -> None:
        self._remove_align_points_r.emit(rows)

    def refresh_camera_list(self) -> None:
        self._refresh_camera_list_r.emit()

    def select_camera(self, index: int) -> None:
        """Select a camera; index 0 is "no camera"."""
        self._update_camera_selected_r.emit(index)

    def set_camera_zoom(self, zoom: int) -> None:
        self._update_camera_zoom_value_r.emit(zoom)

    def set_camera_rotation(self, angle: float) -> None:
        self._set_camera_rotation_r.emit(angle)

    def set_camera_flip_h(self, flipped: bool) -> None:
        self._set_camera_flip_h_r.emit(flipped)

    def set_camera_flip_v(self, flipped: bool) -> None:
        self._set_camera_flip_v_r.emit(flipped)

    # ------------------------------------------------------------------ #
    # Commands: serial link
    # ------------------------------------------------------------------ #
    def refresh_ports(self) -> None:
        """List the serial ports; they arrive with ``get_port_list_s``."""
        self._get_port_list_sr.emit()

    def open_port(self, port: str, baud_rate: int) -> None:
        """Open the link to the machine; ``open_port_s`` tells whether it worked."""
        self._open_port_sr.emit(port, baud_rate)

    def close_port(self) -> None:
        self._close_port_sr.emit()

    def set_simulator(self, enabled: bool, speed: float) -> None:
        """Use the GRBL simulator instead of a serial port (takes effect at the next connection)."""
        self._set_simulator_sr.emit(enabled, speed)

    def set_link_options(self, serial_backend: str, network_hosts: list) -> None:
        """Choose the serial library (``qt`` or ``pyserial``) and the network addresses to list."""
        self._set_link_options_sr.emit(serial_backend, list(network_hosts))
