"""The Ant Farm on the command line, with no window.

    python antfarm_cli.py generate --top top.gbr --profile outline.gbr --drill holes.drl [--out DIR]
    python antfarm_cli.py run top_gerber.gcode --simulator [--speed 20]
    python antfarm_cli.py run top_gerber.gcode --port <serial_port> [--home]
    python antfarm_cli.py serve [--host 0.0.0.0] [--listen 8765]
    python antfarm_cli.py run top_gerber.gcode --remote ws://<host>:8765 [--token T] [--port <serial_port>]

``generate`` makes the G-code files that the Create Job tab makes, from the job settings of the
application (``--set top.cut=-0.1`` changes one for this run). ``run`` streams a file through the same
core as the application: it connects, waits for the machine to be idle, sends the job and stops it the
way the Stop button does. On a real port it asks before starting, unless ``--yes``.

The settings are read from the configuration folder of the application, or of ``--data-dir``, and never
changed; a missing job, G-code folder or machine settings file is created with its defaults, as the
application does.
"""

import argparse
import logging
import os
import signal
import sys
from argparse import Namespace
from typing import Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

logger = logging.getLogger("antfarm")

EXIT_OK = 0
EXIT_FAILED = 1  # the job or the generation failed
EXIT_USAGE = 2  # bad arguments, no machine, machine not ready


class _Paths:
    """What the settings handlers need of the main window: the data folder."""

    def __init__(self, local_path: str) -> None:
        self.local_path = local_path


def read_settings(data_dir: str):
    from settings_manager.settings_manager import SettingsHandler

    settings = SettingsHandler(_Paths(data_dir))
    # A missing app_config.ini is written by the window from its own state: here the defaults stay.
    if os.path.isfile(settings.app_settings.app_config_path):
        settings.app_settings.read_all_app_settings()
    settings.jobs_settings.read_all_jobs_settings()
    settings.gcf_settings.read_all_gcf_settings()
    settings.machine_settings.read_all_machine_settings()
    return settings


# --------------------------------------------------------------------------- #
# generate
# --------------------------------------------------------------------------- #
def _convert(text: str, current, key: str = ""):
    if key == "bits_diameter":
        return [float(item) for item in text.split(",") if item.strip()]
    if isinstance(current, bool):
        if text.lower() in ("1", "true", "yes", "on"):
            return True
        if text.lower() in ("0", "false", "no", "off"):
            return False
        raise ValueError(f"not a boolean: {text}")
    if isinstance(current, int):
        return int(text)
    if isinstance(current, float):
        return float(text)
    if isinstance(current, list):
        items = [item.strip() for item in text.split(",") if item.strip()]
        return [float(item) for item in items] if current and isinstance(current[0], float) else items
    return text


def parse_overrides(pairs: List[str], jobs_settings_od: Dict[str, dict]) -> Dict[str, dict]:
    """``["top.cut=-0.1", "drill.bits_diameter=0.8,1.0"]`` → ``{"top": {"cut": -0.1}, ...}``."""
    overrides: Dict[str, dict] = {}
    for pair in pairs:
        name, sep, value = pair.partition("=")
        tag, dot, key = name.strip().partition(".")
        if not sep or not dot or tag not in jobs_settings_od or key not in jobs_settings_od[tag]:
            known = ", ".join(sorted(jobs_settings_od.get(tag, {}))) if tag in jobs_settings_od else ""
            raise ValueError(
                f"--set {pair!r}: expected <job>.<setting>=<value>" + (f"; {tag}: {known}" if known else "")
            )
        overrides.setdefault(tag, {})[key] = _convert(value.strip(), jobs_settings_od[tag][key], key)
    return overrides


def cmd_generate(args) -> int:
    from core.cam import JOB_TYPES, CamError, job_config, make_gcode, write_gcode

    files = {tag: getattr(args, tag) for tag in JOB_TYPES if getattr(args, tag)}
    if not files:
        print("Nothing to do: give at least one of --top, --bottom, --profile, --drill.", file=sys.stderr)
        return EXIT_USAGE
    settings = read_settings(args.data_dir)
    jobs = settings.jobs_settings.jobs_settings_od
    try:
        overrides = parse_overrides(args.set or [], jobs)
    except ValueError as e:
        print(e, file=sys.stderr)
        return EXIT_USAGE
    out = args.out or settings.gcf_settings.gcode_folder
    mirror_axis = jobs.get("common", {}).get("mirroring_axis", "x")
    status = EXIT_OK
    for tag, layer_path in files.items():
        try:
            job = make_gcode(tag, layer_path, job_config(tag, jobs, overrides.get(tag)), mirror_axis)
        except CamError as e:
            print(f"{tag}: {e}", file=sys.stderr)
            status = EXIT_FAILED
            continue
        print(f"{tag}: {write_gcode(job, out)} ({len(job.lines)} lines)")
    return status


# --------------------------------------------------------------------------- #
# run
# --------------------------------------------------------------------------- #
def _make_runner(core, args, port: str, ask):
    from core.job_runner import JobRunner  # imports QtCore: only for run

    return JobRunner(core, args, port, ask)


def _run_qt_loop(app, on_interrupt) -> None:
    """Run the Qt loop; Ctrl+C calls ``on_interrupt`` (a timer lets Python see the signal in the loop)."""
    from PySide6.QtCore import QTimer

    previous = signal.signal(signal.SIGINT, lambda *_: QTimer.singleShot(0, on_interrupt))
    tick = QTimer()
    tick.timeout.connect(lambda: None)
    tick.start(200)
    try:
        app.exec()
    finally:
        signal.signal(signal.SIGINT, previous)
        tick.stop()


def _local_core(args):
    from core import AntFarmCore
    from grbl_simulator import SIMULATOR_PORT_NAME

    settings = read_settings(args.data_dir)
    core = AntFarmCore(settings)
    core.start()
    core.set_link_options(settings.app_settings.serial_backend, settings.app_settings.network_hosts)
    port = args.port
    if args.simulator:
        core.set_simulator(True, args.speed)
        port = SIMULATOR_PORT_NAME
    return core, port


def cmd_run(args, ask=input) -> int:
    from PySide6.QtCore import QCoreApplication, QTimer

    if not os.path.isfile(args.file):
        print(f"No such file: {args.file}", file=sys.stderr)
        return EXIT_USAGE
    if not args.simulator and not args.port and not args.remote:
        print("Give --port <port>, --simulator or --remote <url>.", file=sys.stderr)
        return EXIT_USAGE

    app = QCoreApplication.instance() or QCoreApplication(sys.argv[:1])
    if args.remote:
        return _run_remote(args, ask, app)
    core, port = _local_core(args)
    runner = _make_runner(core, args, port, ask)
    runner.finished_s.connect(lambda code: QTimer.singleShot(0, app.quit))
    QTimer.singleShot(0, runner.start)
    try:
        _run_qt_loop(app, runner.interrupt)
    finally:
        core.shutdown()
    return runner.code if runner.code is not None else EXIT_FAILED


def _run_remote(args, ask, app) -> int:
    """The same job runner, on the core of a daemon: take control, then run as on a local core."""
    from grbl_simulator import SIMULATOR_PORT_NAME
    from PySide6.QtCore import QTimer
    from remote.client import RemoteCore

    core = RemoteCore(args.remote, args.token)
    port = SIMULATOR_PORT_NAME if args.simulator else args.port
    runner = _make_runner(core, args, port, ask)
    runner.finished_s.connect(lambda code: QTimer.singleShot(0, app.quit))
    outcome = {"code": None}

    def give_up(message: str) -> None:
        print(message, flush=True)
        if runner.phase in ("running", "stopping"):
            runner.fail(message)
        elif runner.code is None and outcome["code"] is None:
            outcome["code"] = EXIT_USAGE
            app.quit()

    def on_role(role: str) -> None:
        if role != "driver":
            return
        if not core.link_open and not port:
            give_up("The daemon has no link to a machine: give --port or --simulator.")
            return
        if args.simulator and not core.link_open:
            core.set_simulator(True, args.speed)
        runner.start()

    core.ready_s.connect(lambda role: core.take_control())
    core.role_changed_s.connect(on_role)
    core.refused_s.connect(give_up)
    core.failed_s.connect(give_up)
    print(f"Connecting to the daemon at {args.remote}", flush=True)
    core.connect_to_daemon()
    try:
        _run_qt_loop(app, runner.interrupt)
    finally:
        if core.role == "driver":
            core.release_control()
        core.failed_s.disconnect(give_up)
        core.disconnect_from_daemon()
    if runner.code is not None:
        return runner.code
    return outcome["code"] if outcome["code"] is not None else EXIT_FAILED


def cmd_serve(args) -> int:
    import secrets

    from PySide6.QtCore import QCoreApplication
    from remote.server import RemoteServer

    app = QCoreApplication.instance() or QCoreApplication(sys.argv[:1])
    loopback = args.host in ("127.0.0.1", "localhost", "::1")
    token = args.token or (None if loopback else secrets.token_urlsafe(16))
    core, _ = _local_core(Namespace(data_dir=args.data_dir, port=None, simulator=args.simulator, speed=args.speed))
    settings_folder = read_settings(args.data_dir).gcf_settings.gcode_folder
    server = RemoteServer(core, os.path.join(settings_folder, "remote"), token)
    if not server.listen(args.host, args.listen):
        print(f"Cannot listen on {args.host}:{args.listen}: {server.tcp.errorString()}", file=sys.stderr)
        core.shutdown()
        return EXIT_USAGE
    print(f"Serving The Ant Farm on ws://{args.host}:{server.port} (state: http://{args.host}:{server.port}/api/state)")
    if token and not args.token:
        print(f"Token: {token}")
    if not loopback:
        print("Anyone on the network who has the token can move the machine.")
    sys.stdout.flush()
    try:
        _run_qt_loop(app, app.quit)
    finally:
        server.close()
        core.shutdown()
    return EXIT_OK


# --------------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="antfarm", description="The Ant Farm with no window.")
    parser.add_argument("--data-dir", default=HERE, help="folder that holds 'configurations' (default: the app's)")
    parser.add_argument("-v", "--verbose", action="store_true", help="print every line of the console")
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="PCB files to G-code, with the job settings of the application")
    gen.add_argument("--top", help="top copper Gerber")
    gen.add_argument("--bottom", help="bottom copper Gerber")
    gen.add_argument("--profile", help="board outline Gerber")
    gen.add_argument("--drill", help="Excellon drill file")
    gen.add_argument("-o", "--out", help="output folder (default: the G-code folder of the settings)")
    gen.add_argument("--set", action="append", metavar="JOB.SETTING=VALUE", help="change a job setting for this run")
    gen.set_defaults(func=cmd_generate)

    run = sub.add_parser("run", help="stream a G-code file to the machine or to the simulator")
    run.add_argument("file", help="G-code file")
    target = run.add_mutually_exclusive_group()
    target.add_argument("--port", help="serial port or tcp://host[:port]")
    target.add_argument("--simulator", action="store_true", help="use the GRBL simulator")
    run.add_argument("--remote", metavar="URL", help="drive the machine of a daemon: ws://host:port")
    run.add_argument("--token", help="token of the daemon, when it asks for one")
    run.add_argument("--baud", type=int, default=115200)
    run.add_argument("--speed", type=float, default=1.0, help="simulator speed (default 1)")
    run.add_argument("--home", action="store_true", help="home the machine if it starts in alarm")
    run.add_argument("-y", "--yes", action="store_true", help="start without asking (real machine)")
    run.set_defaults(func=cmd_run)

    serve = sub.add_parser("serve", help="own the machine link and serve it to clients (WebSocket and HTTP)")
    serve.add_argument("--host", default="127.0.0.1", help="address to listen on (default: this computer only)")
    serve.add_argument("--listen", type=int, default=8765, metavar="PORT", help="TCP port (default 8765)")
    serve.add_argument("--token", help="token the clients must give (one is made when --host is not local)")
    serve.add_argument("--simulator", action="store_true", help="list the GRBL simulator among the ports")
    serve.add_argument("--speed", type=float, default=1.0, help="simulator speed (default 1)")
    serve.set_defaults(func=cmd_serve)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(levelname)s %(message)s")
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
