"""The window's core when a daemon owns the machine: ``AntFarmCore`` to the window, split in two behind it.

The machine (link, jobs, probing, levelling, overrides, tool change) is the daemon's: those commands and
events go through a :class:`~remote.client.RemoteCore`. CAM, the camera and the alignment layer stay in
the window's own ``AntFarmCore``, which never opens a port: they need the window's settings and camera,
and their geometries are not sent over the network. G-code files go to both: loaded here to be drawn and
measured, uploaded and loaded on the daemon to be run. The alignment measured here is sent to the daemon,
which applies it to the job.

Known limits: the levelling grid is the daemon's, so the drawing here does not show it; the daemon reads
its own machine settings when it starts.
"""

import logging
from collections import OrderedDict as Od

from PySide6.QtCore import QObject, Signal

from .client import RemoteCore

logger = logging.getLogger(__name__)

# Commands that go to the daemon, to the window's own core, or to both.
REMOTE = (
    "send_command",
    "machine_command",
    "set_override",
    "start_job",
    "stop_job",
    "pause_resume",
    "resume_after_rejected_line",
    "stop_job_for_close",
    "start_tool_change",
    "probe",
    "auto_bed_levelling",
    "set_abl_active",
    "request_status_report",
    "refresh_ports",
    "open_port",
    "close_port",
    "set_simulator",
)
LOCAL = (
    "load_layer",
    "generate_path",
    "update_gerber_cfg",
    "request_bbox",
    "load_align_layer",
    "flip_align_layer_horizontally",
    "flip_align_layer_vertically",
    "add_align_point",
    "remove_align_points",
    "set_camera_active",
    "refresh_camera_list",
    "select_camera",
    "set_camera_zoom",
    "set_camera_rotation",
    "set_camera_flip_h",
    "set_camera_flip_v",
    "set_threshold",
)
BOTH = ("load_gcode", "select_gcode", "remove_gcode", "set_align_active")

# Events, by where they come from.
REMOTE_EVENTS = (
    "update_status_s",
    "update_console_text_s",
    "update_file_progress_s",
    "touched_probe_s",
    "update_probe_s",
    "line_rejected_s",
    "stop_send_s",
    "stop_done_s",
    "report_status_report_s",
    "homed_changed_s",
    "firmware_changed_s",
    "get_port_list_s",
    "open_port_s",
    "close_for_error_s",
    "link_lost_s",
    "link_restored_s",
)
LOCAL_EVENTS = (
    "update_layer_s",
    "update_path_s",
    "update_bbox_s",
    "update_gcode_s",
    "gcode_vectorized_s",
    "gcode_info_changed_s",
    "update_align_layer_s",
    "update_align_layer_view_s",
    "update_align_points_s",
    "update_camera_image_s",
    "update_camera_list_s",
)


class SplitCore(QObject):
    update_layer_s = Signal(Od, str, str, bool)
    update_path_s = Signal(str, list)
    update_status_s = Signal(Od)
    update_console_text_s = Signal(str)
    update_file_progress_s = Signal(float, str)
    touched_probe_s = Signal()
    update_probe_s = Signal(list)
    line_rejected_s = Signal(str, str, int)
    stop_send_s = Signal()
    stop_done_s = Signal()
    report_status_report_s = Signal(Od)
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

    def __init__(self, settings, url: str, token=None, local_core=None, remote=None, parent=None) -> None:
        super().__init__(parent)
        if local_core is None:
            from core import AntFarmCore

            local_core = AntFarmCore(settings, parent=self)
        self.local = local_core
        self.remote = remote if remote is not None else RemoteCore(url, token, parent=self)
        self._adopting = False  # the daemon's link is already open: the window's connect steps are skipped
        for name in LOCAL_EVENTS:
            getattr(self.local, name).connect(getattr(self, name))
        for name in REMOTE_EVENTS:
            source = getattr(self.remote, name)
            if name in ("update_status_s", "report_status_report_s"):
                source.connect(lambda status, name=name: getattr(self, name).emit(Od(status)))
            elif name == "update_probe_s":
                source.connect(lambda values: self.update_probe_s.emit(list(values)))
            else:
                source.connect(getattr(self, name))
        self.remote.ready_s.connect(self._on_ready)
        self.remote.role_changed_s.connect(self._on_role)
        self.remote.refused_s.connect(lambda text: self.update_console_text_s.emit(f"Refused by the daemon: {text}"))
        self.remote.failed_s.connect(self._on_failed)

    # ---- lifecycle ---- #
    def start(self) -> None:
        self.local.start()
        self.update_console_text_s.emit(f"Connecting to the daemon at {self.remote.url}")
        self.remote.connect_to_daemon()

    def shutdown(self) -> None:
        if self.remote.role == "driver":
            self.remote.release_control()
        self.remote.failed_s.disconnect(self._on_failed)
        self.remote.disconnect_from_daemon()
        self.local.shutdown()

    def _on_ready(self, role: str) -> None:
        self.update_console_text_s.emit("Connected to the daemon; asking to drive the machine")
        self.remote.take_control()

    def _on_role(self, role: str) -> None:
        if role != "driver":
            self.update_console_text_s.emit("The window only watches the machine: another client drives it")
            return
        self.update_console_text_s.emit("The window drives the machine of the daemon")
        if self.remote.link_open:
            # Show the link as open, without the reset of the status and of the homing that a new
            # connection makes in the Control tab.
            self._adopting = True
            self.open_port_s.emit(True)
            self._adopting = False
        self.remote.refresh_ports()

    def _on_failed(self, message: str) -> None:
        self.update_console_text_s.emit(message)
        if self.remote.link_open:
            self.close_for_error_s.emit()

    # ---- state ---- #
    @property
    def homed(self) -> bool:
        return self.remote.homed

    @property
    def firmware(self) -> str:
        return self.remote.firmware

    def gcode_data(self, path: str):
        return self.local.gcode_data(path)

    def gcode_bbox(self, path: str):
        return self.local.gcode_bbox(path)

    # ---- commands ---- #
    def reset_status(self) -> None:
        if not self._adopting:
            self.remote.reset_status()

    def set_connected(self, connected: bool) -> None:
        if not self._adopting:
            self.remote.set_connected(connected)

    def set_link_options(self, serial_backend: str, network_hosts: list) -> None:
        """The daemon lists its own ports with its own options."""

    def __getattr__(self, name: str):
        if name in REMOTE:
            return getattr(self.remote, name)
        if name in LOCAL:
            return getattr(self.local, name)
        if name in BOTH:

            def both(*args):
                getattr(self.local, name)(*args)
                if self.remote.role == "driver":
                    getattr(self.remote, name)(*args)

            return both
        raise AttributeError(name)
