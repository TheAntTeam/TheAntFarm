"""The daemon side: the core of the process, served to clients over WebSocket, with a little HTTP.

One TCP port serves both: a request that asks for a WebSocket upgrade is handed to ``QWebSocketServer``,
any other is answered as HTTP: the pendant page (``GET /``), ``GET /api/state`` and ``GET /api/commands``.
Commands come only over the WebSocket and only from the driver: the first client that asks for control
gets it and keeps it until it releases it or goes; the others watch. A job keeps running when its driver
goes, as it would on the desktop.

Files are uploaded into one folder and the path commands only accept files from it. While no client
drives, the daemon answers ``stop_send_s`` as the Control tab does, so a job whose driver went still ends
with the hold and the reset of the Stop button.
"""

import hmac
import json
import logging
import os
from typing import Dict, Optional
from urllib.parse import parse_qs, urlsplit

from PySide6.QtCore import QObject, Signal
from PySide6.QtNetwork import QHostAddress, QTcpServer, QTcpSocket
from PySide6.QtWebSockets import QWebSocket, QWebSocketServer

from . import protocol

logger = logging.getLogger(__name__)

MAX_REQUEST_HEAD = 8192
MAX_UPLOAD_BYTES = 32 * 1024 * 1024
UPLOAD_SUFFIXES = (".gcode", ".nc", ".ngc", ".tap", ".txt")


def _pendant_page() -> bytes:
    with open(os.path.join(os.path.dirname(__file__), "pendant.html"), "rb") as f:
        return f.read()


class _Client:
    def __init__(self, socket: QWebSocket, number: int) -> None:
        self.socket = socket
        self.number = number
        self.greeted = False

    def send(self, message: dict) -> None:
        self.socket.sendTextMessage(protocol.encode(message))


class RemoteServer(QObject):
    clients_changed_s = Signal(int)

    def __init__(self, core, upload_dir: str, token: Optional[str] = None, parent=None) -> None:
        super().__init__(parent)
        self.core = core
        self.upload_dir = os.path.realpath(upload_dir)
        os.makedirs(self.upload_dir, exist_ok=True)
        self.token = token or None
        self.clients: Dict[QWebSocket, _Client] = {}
        self.driver: Optional[_Client] = None
        self._count = 0
        self.link_open = False
        self.port_name = ""
        self._pending_port = ""
        self.last_status: dict = {}

        self.tcp = QTcpServer(self)
        self.tcp.newConnection.connect(self._accept_tcp)
        self.ws = QWebSocketServer("The Ant Farm", QWebSocketServer.SslMode.NonSecureMode, self)
        self.ws.newConnection.connect(self._accept_ws)

        for name in protocol.EVENTS:
            getattr(core, name).connect(lambda *args, name=name: self._broadcast(protocol.event(name, *args)))
        core.gcode_info_changed_s.connect(self._on_gcode_info)
        core.open_port_s.connect(self._on_open_port)
        core.close_for_error_s.connect(self._on_link_closed)
        core.stop_send_s.connect(self._stop_without_driver)
        core.update_status_s.connect(lambda status: setattr(self, "last_status", protocol.to_json(status)))

    # ------------------------------------------------------------------ #
    def listen(self, host: str = "127.0.0.1", port: int = 0) -> bool:
        return self.tcp.listen(QHostAddress(host), port)

    @property
    def port(self) -> int:
        return self.tcp.serverPort()

    def close(self) -> None:
        for client in list(self.clients.values()):
            client.socket.close()
        self.tcp.close()
        self.ws.close()

    def state(self) -> dict:
        files = {path: self.core.gcode_bbox(path) for path in self._uploaded_paths()}
        return protocol.to_json(
            {
                "version": protocol.PROTOCOL_VERSION,
                "link_open": self.link_open,
                "port": self.port_name,
                "homed": self.core.homed,
                "firmware": self.core.firmware,
                "status": self.last_status,
                "driver": self.driver is not None,
                "clients": len(self.clients),
                "files": files,
            }
        )

    # ---- one port, two protocols ---- #
    def _accept_tcp(self) -> None:
        while self.tcp.hasPendingConnections():
            socket = self.tcp.nextPendingConnection()
            socket.readyRead.connect(lambda socket=socket: self._route(socket))

    def _route(self, socket: QTcpSocket) -> None:
        head = socket.peek(MAX_REQUEST_HEAD).data()
        if b"\r\n\r\n" not in head:
            if len(head) >= MAX_REQUEST_HEAD:
                self._http_answer(socket, 431, {"error": "request head too large"})
            return
        socket.readyRead.disconnect()
        if b"upgrade: websocket" in head.lower():
            self.ws.handleConnection(socket)
        else:
            self._http(socket, head.split(b"\r\n\r\n", 1)[0].decode("latin-1"))

    def _authorised(self, token: Optional[str]) -> bool:
        return self.token is None or (token is not None and hmac.compare_digest(token, self.token))

    def _http(self, socket: QTcpSocket, head: str) -> None:
        lines = head.split("\r\n")
        parts = lines[0].split(" ")
        if len(parts) != 3:
            self._http_answer(socket, 400, {"error": "bad request"})
            return
        method, target, _ = parts
        headers = {k.strip().lower(): v.strip() for k, _, v in (line.partition(":") for line in lines[1:])}
        url = urlsplit(target)
        token = parse_qs(url.query).get("token", [None])[0]
        auth = headers.get("authorization", "")
        if auth.lower().startswith("bearer "):
            token = auth[7:].strip()
        if method != "GET":
            self._http_answer(socket, 405, {"error": "only GET; commands go over the WebSocket"})
        elif url.path in ("/", "/pendant"):
            # The page holds no data and gives the token itself, from its own address (?token=...).
            self._http_send(socket, 200, "text/html; charset=utf-8", _pendant_page())
        elif not self._authorised(token):
            self._http_answer(socket, 401, {"error": "token required"})
        elif url.path == "/api/state":
            self._http_answer(socket, 200, self.state())
        elif url.path == "/api/commands":
            self._http_answer(socket, 200, {"commands": sorted(protocol.COMMANDS), "events": list(protocol.EVENTS)})
        else:
            self._http_answer(socket, 404, {"error": f"no {url.path}"})

    @classmethod
    def _http_answer(cls, socket: QTcpSocket, code: int, body: dict) -> None:
        cls._http_send(socket, code, "application/json", json.dumps(body).encode())

    @staticmethod
    def _http_send(socket: QTcpSocket, code: int, content_type: str, data: bytes) -> None:
        reasons = {200: "OK", 400: "Bad Request", 401: "Unauthorized", 404: "Not Found", 405: "Method Not Allowed"}
        head = (
            f"HTTP/1.1 {code} {reasons.get(code, 'Error')}\r\nContent-Type: {content_type}\r\n"
            f"Content-Length: {len(data)}\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n"
        )
        socket.write(head.encode() + data)
        socket.disconnectFromHost()

    # ---- WebSocket clients ---- #
    def _accept_ws(self) -> None:
        while self.ws.hasPendingConnections():
            socket = self.ws.nextPendingConnection()
            self._count += 1
            client = _Client(socket, self._count)
            self.clients[socket] = client
            socket.textMessageReceived.connect(lambda text, client=client: self._receive(client, text))
            socket.disconnected.connect(lambda client=client: self._gone(client))
            logger.info(f"Client {client.number} connected from {socket.peerAddress().toString()}")
            self.clients_changed_s.emit(len(self.clients))

    def _gone(self, client: _Client) -> None:
        self.clients.pop(client.socket, None)
        logger.info(f"Client {client.number} gone")
        if self.driver is client:
            self.driver = None
            self._broadcast({"type": "driver", "present": False})
        client.socket.deleteLater()
        self.clients_changed_s.emit(len(self.clients))

    def _broadcast(self, message: dict) -> None:
        for client in self.clients.values():
            if client.greeted:
                client.send(message)

    def _receive(self, client: _Client, text: str) -> None:
        message_id = None
        try:
            message = protocol.decode(text)
            message_id = message.get("id")
            kind = message["type"]
            if kind == "hello":
                self._hello(client, message)
            elif not client.greeted:
                raise protocol.ProtocolError("say hello first")
            elif kind == "take_control":
                self._take_control(client)
            elif kind == "release_control":
                if self.driver is client:
                    self.driver = None
                    client.send({"type": "role", "role": "observer"})
                    self._broadcast({"type": "driver", "present": False})
            elif kind == "command":
                self._require_driver(client)
                client.send(protocol.reply(message_id, result=self._command(*protocol.check_command(message))))
            elif kind == "upload":
                self._require_driver(client)
                client.send(protocol.reply(message_id, result=self._upload(message)))
            else:
                raise protocol.ProtocolError(f"unknown message type {kind!r}")
        except protocol.ProtocolError as e:
            client.send(protocol.reply(message_id, ok=False, error=str(e)))
            if not client.greeted:
                client.socket.close()

    def _hello(self, client: _Client, message: dict) -> None:
        if not self._authorised(message.get("token")):
            raise protocol.ProtocolError("wrong or missing token")
        client.greeted = True
        client.send({"type": "welcome", "role": self._role(client), "state": self.state()})

    def _role(self, client: _Client) -> str:
        return "driver" if self.driver is client else "observer"

    def _take_control(self, client: _Client) -> None:
        if self.driver is not None and self.driver is not client:
            raise protocol.ProtocolError("another client drives the machine")
        self.driver = client
        client.send({"type": "role", "role": "driver"})
        self._broadcast({"type": "driver", "present": True})

    def _require_driver(self, client: _Client) -> None:
        if self.driver is not client:
            raise protocol.ProtocolError("only the driver can send commands: take control first")

    # ---- commands ---- #
    def _command(self, name: str, args: list):
        if name in protocol.PATH_COMMANDS:
            args = [self._uploaded(args[0])]
        if name == "send_realtime":
            self.core.send_command(bytes.fromhex(args[0]))
        elif name == "machine_command":
            self.core.machine_command(args[0], tuple(args[1]))
        elif name == "auto_bed_levelling":
            self.core.auto_bed_levelling(tuple(args[0]), tuple(args[1]))
        else:
            if name == "open_port":
                self._pending_port = args[0]
            elif name == "close_port":
                self._on_link_closed()
            getattr(self.core, name)(*args)
        return None

    def _uploaded(self, path: str) -> str:
        real = os.path.realpath(path)
        if os.path.dirname(real) != self.upload_dir or not os.path.isfile(real):
            raise protocol.ProtocolError(f"not an uploaded file: {path}")
        return real

    def _uploaded_paths(self):
        return [os.path.join(self.upload_dir, name) for name in sorted(os.listdir(self.upload_dir))]

    def _upload(self, message: dict) -> str:
        name, text = message.get("name"), message.get("text")
        if not isinstance(name, str) or not isinstance(text, str):
            raise protocol.ProtocolError("upload takes a 'name' and a 'text'")
        name = os.path.basename(name.replace("\\", "/"))
        if not name.lower().endswith(UPLOAD_SUFFIXES) or name.startswith("."):
            raise protocol.ProtocolError(f"not a G-code file name: {name!r}")
        data = text.encode("utf-8")
        if len(data) > MAX_UPLOAD_BYTES:
            raise protocol.ProtocolError(f"file larger than {MAX_UPLOAD_BYTES // (1024 * 1024)} MB")
        path = os.path.join(self.upload_dir, name)
        with open(path, "wb") as f:
            f.write(data)
        logger.info(f"Uploaded {name} ({len(data)} bytes)")
        return path

    # ---- state from the core ---- #
    def _on_open_port(self, ok: bool) -> None:
        self.link_open = ok
        self.port_name = self._pending_port if ok else ""

    def _on_link_closed(self) -> None:
        self.link_open = False
        self.port_name = ""

    def _stop_without_driver(self) -> None:
        """At the end of a job, or when it must stop, the Control tab calls stop_job: so does the daemon
        while no client drives (the driver went during the job), so that the machine is held and reset."""
        if self.driver is None:
            logger.info("Job ended without a driver: stopping it as the Stop button does")
            self.core.stop_job()

    def _on_gcode_info(self, path: str) -> None:
        self._broadcast(protocol.event(protocol.GCODE_INFO_EVENT, path, self.core.gcode_bbox(path)))
