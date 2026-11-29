"""The messages between the daemon and its clients: JSON objects, the same over any transport.

Client → daemon::

    {"type": "hello", "token": "..."}                       first message; the token when one is required
    {"type": "take_control"} / {"type": "release_control"}  one client drives, the others only watch
    {"type": "command", "id": 7, "name": "start_job", "args": ["/.../top_gerber.gcode"]}
    {"type": "upload", "id": 8, "name": "top_gerber.gcode", "text": "G21\\n..."}

Daemon → client::

    {"type": "welcome", "role": "observer", "state": {...}}
    {"type": "role", "role": "driver"}
    {"type": "reply", "id": 7, "ok": true, "result": null}  or  {"ok": false, "error": "..."}
    {"type": "event", "name": "update_status_s", "args": [{"state": "Idle", ...}]}

Plain Python: the Qt side (``remote.server``, ``remote.client``) only moves these objects.
"""

import json
from collections import OrderedDict
from typing import Any, Callable, Dict, List, Tuple

PROTOCOL_VERSION = 1

# Core events sent to every client. The heavy ones (geometries, tool paths, G-code vectors, camera frames)
# stay in the process: a remote client gets the bounding box of a file, not its vectors.
EVENTS = (
    "update_status_s",
    "update_console_text_s",
    "update_file_progress_s",
    "touched_probe_s",
    "update_probe_s",
    "update_bbox_s",
    "gcode_vectorized_s",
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
GCODE_INFO_EVENT = "gcode_info"  # path, bounding box: from the core's state, sent after each file loaded


def _is_str(value) -> bool:
    return isinstance(value, str)


def _is_bool(value) -> bool:
    return isinstance(value, bool)


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_list(value) -> bool:
    return isinstance(value, list)


def _is_hex_bytes(value) -> bool:
    try:
        return isinstance(value, str) and len(bytes.fromhex(value)) > 0
    except ValueError:
        return False


# Commands a client may send: name → checks of the arguments. All of them need the driver's role.
# The core method of the same name is called, except where ``CALLS`` says otherwise.
COMMANDS: Dict[str, Tuple[Callable[[Any], bool], ...]] = {
    "send_command": (_is_str,),  # a G-code line
    "send_realtime": (_is_hex_bytes,),  # real-time bytes, in hexadecimal: "21" is feed hold
    "machine_command": (_is_str, _is_list),
    "set_override": (_is_str, _is_int),
    "start_job": (_is_str,),
    "stop_job": (),
    "pause_resume": (),
    "resume_after_rejected_line": (),
    "reset_status": (),
    "set_connected": (_is_bool,),
    "probe": (_is_number,),
    "request_status_report": (),
    "load_gcode": (_is_str,),
    "select_gcode": (_is_str,),
    "remove_gcode": (_is_str,),
    "request_bbox": (),
    "refresh_ports": (),
    "open_port": (_is_str, _is_int),
    "close_port": (),
    "set_simulator": (_is_bool, _is_number),
    # What the desktop window needs beyond the pendant
    "stop_job_for_close": (),
    "start_tool_change": (),
    "auto_bed_levelling": (_is_list, _is_list),  # bounding box (6 numbers), steps (2 numbers)
    "set_abl_active": (_is_bool,),
    "set_align_active": (_is_bool, _is_list),  # alignment points measured with the window's camera
}
PATH_COMMANDS = ("start_job", "load_gcode", "select_gcode", "remove_gcode")  # their path is on the daemon


class ProtocolError(ValueError):
    """A message that cannot be understood or is not allowed."""


def to_json(value: Any) -> Any:
    """A value of a core event as JSON: dicts, lists, numbers and strings (numpy arrays become lists)."""
    if isinstance(value, (OrderedDict, dict)):
        return {str(k): to_json(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_json(v) for v in value]
    if hasattr(value, "tolist"):  # numpy array or scalar
        return value.tolist()
    if isinstance(value, bytes):
        return value.hex()
    return value


def encode(message: Dict[str, Any]) -> str:
    return json.dumps(to_json(message), separators=(",", ":"))


def decode(text: str) -> Dict[str, Any]:
    try:
        message = json.loads(text)
    except ValueError as e:
        raise ProtocolError(f"not JSON: {e}") from None
    if not isinstance(message, dict) or not isinstance(message.get("type"), str):
        raise ProtocolError("a message is a JSON object with a 'type'")
    return message


def check_command(message: Dict[str, Any]) -> Tuple[str, List[Any]]:
    """The name and the arguments of a command message, checked against ``COMMANDS``."""
    name, args = message.get("name"), message.get("args", [])
    if name not in COMMANDS:
        raise ProtocolError(f"unknown command {name!r}")
    checks = COMMANDS[name]
    if not isinstance(args, list) or len(args) != len(checks):
        raise ProtocolError(f"{name} takes {len(checks)} argument(s)")
    for index, (check, arg) in enumerate(zip(checks, args)):
        if not check(arg):
            raise ProtocolError(f"{name}: argument {index + 1} is not valid: {arg!r}")
    return name, args


def event(name: str, *args) -> Dict[str, Any]:
    return {"type": "event", "name": name, "args": list(args)}


def reply(message_id, ok: bool = True, result: Any = None, error: str = "") -> Dict[str, Any]:
    answer: Dict[str, Any] = {"type": "reply", "id": message_id, "ok": ok}
    if ok:
        answer["result"] = result
    else:
        answer["error"] = error
    return answer
