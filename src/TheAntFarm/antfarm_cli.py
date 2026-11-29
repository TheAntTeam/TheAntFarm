"""The Ant Farm on the command line, with no window.

    python antfarm_cli.py generate --top top.gbr --profile outline.gbr --drill holes.drl [--out DIR]
    python antfarm_cli.py run top_gerber.gcode --simulator [--speed 20]
    python antfarm_cli.py run top_gerber.gcode --port <serial_port> [--home]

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


def cmd_run(args, ask=input) -> int:
    from PySide6.QtCore import QCoreApplication, QTimer

    if not os.path.isfile(args.file):
        print(f"No such file: {args.file}", file=sys.stderr)
        return EXIT_USAGE
    if not args.simulator and not args.port:
        print("Give --port <port> or --simulator.", file=sys.stderr)
        return EXIT_USAGE

    app = QCoreApplication.instance() or QCoreApplication(sys.argv[:1])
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
    runner = _make_runner(core, args, port, ask)

    # Ctrl+C stops the job like the Stop button; a timer lets Python see the signal inside the Qt loop.
    previous = signal.signal(signal.SIGINT, lambda *_: QTimer.singleShot(0, runner.interrupt))
    tick = QTimer()
    tick.timeout.connect(lambda: None)
    tick.start(200)
    QTimer.singleShot(0, runner.start)
    try:
        app.exec()
    finally:
        signal.signal(signal.SIGINT, previous)
        tick.stop()
        core.shutdown()
    return runner.code if runner.code is not None else EXIT_FAILED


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
    run.add_argument("--baud", type=int, default=115200)
    run.add_argument("--speed", type=float, default=1.0, help="simulator speed (default 1)")
    run.add_argument("--home", action="store_true", help="home the machine if it starts in alarm")
    run.add_argument("-y", "--yes", action="store_true", help="start without asking (real machine)")
    run.set_defaults(func=cmd_run)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(levelname)s %(message)s")
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
