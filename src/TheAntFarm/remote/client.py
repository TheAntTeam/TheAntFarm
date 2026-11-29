"""A client of the daemon that looks like ``AntFarmCore``: the same commands, the same events.

The job runner (``core.job_runner``) drives it as it drives the core of its own process. Local G-code files
are uploaded before they are loaded, and their paths are translated both ways, so the caller only sees
its own paths.
"""

import logging
import os
from collections import OrderedDict
from typing import Callable, Dict, Optional

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtWebSockets import QWebSocket

from . import protocol

logger = logging.getLogger(__name__)


class RemoteCore(QObject):
    # The events of AntFarmCore that the daemon forwards (protocol.EVENTS), with the same arguments.
    update_status_s = Signal(object)
    update_console_text_s = Signal(str)
    update_file_progress_s = Signal(float, str)
    touched_probe_s = Signal()
    update_probe_s = Signal(list)
    update_bbox_s = Signal(list)
    gcode_vectorized_s = Signal(str)
    line_rejected_s = Signal(str, str, int)
    stop_send_s = Signal()
    stop_done_s = Signal()
    report_status_report_s = Signal(object)
    homed_changed_s = Signal(bool)
    firmware_changed_s = Signal(str)
    get_port_list_s = Signal(list, list)
    open_port_s = Signal(bool)
    close_for_error_s = Signal()
    link_lost_s = Signal(str)
    link_restored_s = Signal()
    gcode_info_changed_s = Signal(str)

    # The client's own events.
    ready_s = Signal(str)  # welcome: the role, "driver" or "observer"
    role_changed_s = Signal(str)
    failed_s = Signal(str)  # could not connect, or the daemon went away
    refused_s = Signal(str)  # a command the daemon refused

    def __init__(self, url: str, token: Optional[str] = None, parent=None) -> None:
        super().__init__(parent)
        self.url = url
        self.token = token
        self.role = ""
        self.state: dict = {}
        self.link_open = False
        self._homed = False
        self._firmware = ""
        self._bboxes: Dict[str, Optional[tuple]] = {}
        self._to_remote: Dict[str, str] = {}
        self._to_local: Dict[str, str] = {}
        self._next_id = 0
        self._replies: Dict[int, Callable[[dict], None]] = {}
        self.socket = QWebSocket()
        self.socket.setParent(self)
        self.socket.connected.connect(self._on_connected)
        self.socket.disconnected.connect(self._on_disconnected)
        self.socket.textMessageReceived.connect(self._receive)

    # ---- connection ---- #
    def connect_to_daemon(self) -> None:
        self.socket.open(QUrl(self.url))

    def disconnect_from_daemon(self) -> None:
        self.socket.close()

    def take_control(self) -> None:
        self._send({"type": "take_control"})

    def release_control(self) -> None:
        self._send({"type": "release_control"})

    def _on_connected(self) -> None:
        hello = {"type": "hello"}
        if self.token:
            hello["token"] = self.token
        self._send(hello)

    def _on_disconnected(self) -> None:
        reason = self.socket.closeReason() or self.socket.errorString() or "connection closed"
        self.failed_s.emit(f"Daemon at {self.url}: {reason}")

    # ---- state, as AntFarmCore gives it ---- #
    @property
    def homed(self) -> bool:
        return self._homed

    @property
    def firmware(self) -> str:
        return self._firmware

    def gcode_bbox(self, path: str) -> Optional[tuple]:
        return self._bboxes.get(self._to_remote.get(path, path))

    # ---- commands ---- #
    def _send(self, message: dict) -> None:
        self.socket.sendTextMessage(protocol.encode(message))

    def command(self, name: str, *args, on_reply: Optional[Callable[[dict], None]] = None) -> None:
        self._next_id += 1
        if on_reply is not None:
            self._replies[self._next_id] = on_reply
        self._send({"type": "command", "id": self._next_id, "name": name, "args": list(args)})

    def _remote(self, path: str) -> str:
        return self._to_remote.get(os.path.abspath(path), path)

    def send_command(self, cmd) -> None:
        if isinstance(cmd, bytes):
            self.command("send_realtime", cmd.hex())
        else:
            self.command("send_command", cmd)

    def machine_command(self, key: str, values) -> None:
        self.command("machine_command", key, list(values))

    def load_gcode(self, path: str) -> None:
        """Upload the local file, then load it on the daemon."""
        local = os.path.abspath(path)
        with open(local, encoding="utf-8") as f:
            text = f.read()
        self._next_id += 1

        def uploaded(answer: dict) -> None:
            remote = answer["result"]
            self._to_remote[local], self._to_local[remote] = remote, local
            self.command("load_gcode", remote)

        self._replies[self._next_id] = uploaded
        self._send({"type": "upload", "id": self._next_id, "name": os.path.basename(local), "text": text})

    def __getattr__(self, name: str):
        """Every other command of ``protocol.COMMANDS`` by its name: ``remote.start_job(path)``."""
        if name in protocol.COMMANDS:

            def call(*args):
                if name in protocol.PATH_COMMANDS:
                    args = (self._remote(args[0]),) + args[1:]
                self.command(name, *args)

            return call
        raise AttributeError(name)

    # ---- messages ---- #
    def _receive(self, text: str) -> None:
        try:
            message = protocol.decode(text)
        except protocol.ProtocolError as e:
            logger.error(f"Bad message from the daemon: {e}")
            return
        kind = message["type"]
        if kind == "welcome":
            self.state = message.get("state", {})
            self.link_open = bool(self.state.get("link_open"))
            self._homed = bool(self.state.get("homed"))
            self._firmware = self.state.get("firmware", "")
            self.role = message.get("role", "observer")
            self.ready_s.emit(self.role)
        elif kind == "role":
            self.role = message["role"]
            self.role_changed_s.emit(self.role)
        elif kind == "reply":
            handler = self._replies.pop(message.get("id"), None)
            if not message.get("ok"):
                self.refused_s.emit(message.get("error", "refused"))
            elif handler is not None:
                handler(message)
        elif kind == "event":
            self._event(message.get("name"), message.get("args", []))

    def _event(self, name: str, args: list) -> None:
        if name == protocol.GCODE_INFO_EVENT:
            path, bbox = args
            self._bboxes[path] = tuple(bbox) if bbox is not None else None
            self.gcode_info_changed_s.emit(self._to_local.get(path, path))
            return
        if name not in protocol.EVENTS:
            return
        if name == "gcode_vectorized_s":
            args = [self._to_local.get(args[0], args[0])]
        elif name in ("update_status_s", "report_status_report_s"):
            args = [OrderedDict(args[0])]
        elif name == "homed_changed_s":
            self._homed = bool(args[0])
        elif name == "firmware_changed_s":
            self._firmware = args[0]
        elif name == "open_port_s":
            self.link_open = bool(args[0])
        elif name == "close_for_error_s":
            self.link_open = False
        getattr(self, name).emit(*args)
