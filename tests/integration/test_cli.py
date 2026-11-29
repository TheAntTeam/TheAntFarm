"""The command line: generate gives the reference G-code, run streams a job headless, the runner's decisions."""

import os
import subprocess
import sys
import time
from argparse import Namespace
from pathlib import Path

import pytest
from PySide6.QtCore import QObject, Signal

from tests.integration.test_reference_gcode import BOARD, JOBS, REFERENCE, normalise

SRC = Path(__file__).parent.parent.parent / "src" / "TheAntFarm"
TOP = REFERENCE / "top_gerber.gcode"


@pytest.fixture
def cli():
    import antfarm_cli

    return antfarm_cli


def _sets(tag):
    """The ``--set`` arguments that give the reference configuration of ``tag``."""
    _, _, cfg = JOBS[tag]
    args = []
    for key, value in cfg.items():
        if key == "bits_names" or (tag == "profile" and key == "overlap"):  # computed, as by the tab
            continue
        text = ",".join(str(v) for v in value) if isinstance(value, list) else str(value)
        args += ["--set", f"{tag}.{key}={text}"]
    return args


class TestGenerate:
    def test_the_reference_files(self, cli, tmp_path, capsys):
        argv = ["--data-dir", str(tmp_path), "generate", "-o", str(tmp_path / "out")]
        for tag, (file_name, _, _) in JOBS.items():
            argv += [f"--{tag}", str(BOARD / file_name)] + _sets(tag)

        assert cli.main(argv) == cli.EXIT_OK

        for name in ("top_gerber.gcode", "bottom_gerber.gcode", "profile_profile.gcode", "drill_drill.gcode"):
            made = normalise((tmp_path / "out" / name).read_text())
            expected = (REFERENCE / name).read_text().splitlines()
            # The header lists the parameters in the order of the settings, as the Create Job tab builds them
            # (the profile overlap last); the reference test lists them in its own order. Moves: identical.
            assert [line for line in made if not line.startswith("(")] == [
                line for line in expected if not line.startswith("(")
            ], name
            assert sorted(line for line in made if line.startswith("(")) == sorted(
                line for line in expected if line.startswith("(")
            ), name
        assert "top: " in capsys.readouterr().out

    def test_the_app_settings_are_the_default(self, cli, tmp_path):
        """Without --out the files go to the G-code folder of the settings."""
        assert cli.main(["--data-dir", str(tmp_path), "generate", "--top", str(BOARD / "top.gbr")]) == cli.EXIT_OK

        assert (tmp_path / "gcode_temp_dir" / "top_gerber.gcode").is_file()
        assert not (tmp_path / "configurations" / "app_config.ini").exists()

    def test_nothing_to_do(self, cli, tmp_path):
        assert cli.main(["--data-dir", str(tmp_path), "generate"]) == cli.EXIT_USAGE

    def test_an_unknown_setting(self, cli, tmp_path, capsys):
        argv = ["--data-dir", str(tmp_path), "generate", "--top", str(BOARD / "top.gbr"), "--set", "top.depth=1"]

        assert cli.main(argv) == cli.EXIT_USAGE
        assert "top: cut" in capsys.readouterr().err

    def test_drill_without_bits(self, cli, tmp_path, capsys):
        argv = ["--data-dir", str(tmp_path), "generate", "--drill", str(BOARD / "drill.drl"), "-o", str(tmp_path)]

        assert cli.main(argv) == cli.EXIT_FAILED
        assert "No drill bits" in capsys.readouterr().err

    def test_a_missing_file(self, cli, tmp_path, capsys):
        argv = ["--data-dir", str(tmp_path), "generate", "--top", str(tmp_path / "none.gbr"), "-o", str(tmp_path)]

        assert cli.main(argv) == cli.EXIT_FAILED
        assert "No such file" in capsys.readouterr().err

    @pytest.mark.parametrize(
        "pair,expected",
        [
            ("top.cut=-0.1", {"top": {"cut": -0.1}}),
            ("top.passages=3", {"top": {"passages": 3}}),
            ("top.mirror=yes", {"top": {"mirror": True}}),
            ("drill.bits_diameter=0.8, 1.0", {"drill": {"bits_diameter": [0.8, 1.0]}}),
        ],
    )
    def test_overrides(self, cli, pair, expected):
        jobs = {
            "top": {"cut": -0.07, "passages": 1, "mirror": False},
            "drill": {"bits_diameter": [], "bits_names": []},
        }

        assert cli.parse_overrides([pair], jobs) == expected

    @pytest.mark.parametrize("pair", ["top.cut", "cut=1", "nc.cut=1", "top.mirror=maybe", "top.passages=1.5"])
    def test_bad_overrides(self, cli, pair):
        with pytest.raises(ValueError):
            cli.parse_overrides([pair], {"top": {"cut": -0.07, "passages": 1, "mirror": False}})


class TestRunOnTheSimulator:
    def test_a_job_headless(self, tmp_path):
        """In a process of its own: QCoreApplication, no GUI module loaded, exit code 0."""
        script = (
            "import sys; sys.path.insert(0, sys.argv[1]); import antfarm_cli; "
            "code = antfarm_cli.main(['--data-dir', sys.argv[2], 'run', sys.argv[3], '--simulator', "
            "'--speed', '100']); "
            "gui = [m for m in ('PySide6.QtGui', 'PySide6.QtWidgets', 'PySide6.QtMultimedia', 'vispy') "
            "if m in sys.modules]; print('GUI', gui); sys.exit(code)"
        )
        env = {k: v for k, v in os.environ.items() if k != "QT_QPA_PLATFORM"}
        result = subprocess.run(
            [sys.executable, "-c", script, str(SRC), str(tmp_path), str(TOP)],
            capture_output=True,
            text=True,
            timeout=180,
            env=env,
        )

        assert result.returncode == 0, result.stdout + result.stderr
        assert "Job done." in result.stdout
        assert "GUI []" in result.stdout

    def test_a_missing_file(self, cli, tmp_path):
        assert cli.main(["--data-dir", str(tmp_path), "run", str(tmp_path / "x.gcode"), "--simulator"]) == 2

    def test_no_target(self, cli, tmp_path):
        assert cli.main(["--data-dir", str(tmp_path), "run", str(TOP)]) == cli.EXIT_USAGE


class FakeCore(QObject):
    open_port_s = Signal(bool)
    update_status_s = Signal(object)
    update_console_text_s = Signal(str)
    homed_changed_s = Signal(bool)
    gcode_vectorized_s = Signal(str)
    update_file_progress_s = Signal(float, str)
    line_rejected_s = Signal(str, str, int)
    stop_send_s = Signal()
    stop_done_s = Signal()
    close_for_error_s = Signal()
    link_lost_s = Signal(str)

    link_open = False  # a local core: the runner opens the link

    def __init__(self):
        super().__init__()
        self.calls = []

    def __getattr__(self, name):
        if name.startswith("_") or name in ("calls",):
            raise AttributeError(name)
        return lambda *args: self.calls.append((name, args))

    def gcode_bbox(self, path):
        return (0.0, 0.0, -0.1, 10.0, 5.0, 1.0)

    def names(self):
        return [name for name, _ in self.calls]


class TestRunner:
    @pytest.fixture
    def make(self, cli, qapp):
        runners = []

        def make(answers=("y",), **options):
            core = FakeCore()
            args = Namespace(file=str(TOP), baud=115200, simulator=False, yes=False, home=False, verbose=False)
            vars(args).update(options)
            asked = []

            def ask(prompt):
                asked.append(prompt)
                return answers[min(len(asked), len(answers)) - 1]

            runner = cli._make_runner(core, args, "COM9", ask)
            runner.asked = asked
            runners.append(runner)
            runner.start()
            return core, runner

        yield make
        # A runner left waiting would time out in a later test: stop its timer.
        for runner in runners:
            runner.timeout.stop()

    def test_a_timeout_ends_the_run_but_not_the_event_loop(self, make, qtbot, cli):
        """The runner announces its end; it never quits the application, whose loops belong to others."""
        from PySide6.QtCore import QEventLoop, QTimer

        core, runner = make()
        ended = []
        runner.finished_s.connect(ended.append)
        runner.timeout.start(50)  # no answer from the machine
        loop = QEventLoop()
        QTimer.singleShot(400, loop.quit)
        started = time.monotonic()
        loop.exec()

        assert ended == [cli.EXIT_USAGE]
        assert time.monotonic() - started >= 0.35  # the loop ran to its own end

    def _idle(self, core, state="Idle"):
        core.open_port_s.emit(True)
        core.update_status_s.emit({"state": state})

    def _loaded(self, core, qtbot, runner):
        core.gcode_vectorized_s.emit(str(TOP))
        qtbot.waitUntil(lambda: "start_job" in core.names() or runner.code is not None, timeout=2000)

    def test_connect_wait_load_confirm_start(self, make, qtbot):
        core, runner = make()
        self._idle(core)
        self._loaded(core, qtbot, runner)

        assert core.names()[:5] == ["open_port", "reset_status", "set_connected", "load_gcode", "select_gcode"]
        assert core.calls[-1] == ("start_job", (str(TOP),))
        assert "Start the job?" in runner.asked[0]

    def test_no_means_not_started(self, make, qtbot, cli):
        core, runner = make(answers=("n",))
        self._idle(core)
        self._loaded(core, qtbot, runner)

        assert "start_job" not in core.names()
        assert runner.code == cli.EXIT_OK

    def test_the_simulator_does_not_ask(self, make, qtbot):
        core, runner = make(answers=("n",), simulator=True)
        self._idle(core)
        self._loaded(core, qtbot, runner)

        assert runner.asked == []
        assert "start_job" in core.names()

    def test_an_alarm_is_refused(self, make, cli):
        core, runner = make()
        self._idle(core, "Alarm")

        assert runner.code == cli.EXIT_USAGE
        assert "load_gcode" not in core.names()

    def test_an_alarm_is_homed_when_asked(self, make):
        core, runner = make(home=True)
        self._idle(core, "Alarm")
        core.homed_changed_s.emit(True)
        core.update_status_s.emit({"state": "Idle"})

        assert ("machine_command", ("homing", (None, None, None))) in core.calls
        assert "load_gcode" in core.names()

    def test_a_port_that_does_not_open(self, make, cli):
        core, runner = make()
        core.open_port_s.emit(False)

        assert runner.code == cli.EXIT_USAGE

    def _running(self, make, qtbot, **options):
        core, runner = make(**options)
        self._idle(core)
        self._loaded(core, qtbot, runner)
        core.update_status_s.emit({"state": "Run"})
        return core, runner

    def test_the_end_of_the_file(self, make, qtbot, cli):
        core, runner = self._running(make, qtbot)

        core.stop_send_s.emit()
        assert core.names()[-1] == "stop_job"
        core.stop_done_s.emit()

        assert runner.code == cli.EXIT_OK

    def test_a_rejected_line_stops_the_job(self, make, qtbot, cli):
        core, runner = self._running(make, qtbot)

        core.line_rejected_s.emit("error:20", "M6 T1", 12)
        core.stop_done_s.emit()

        assert core.names().count("stop_job") == 1
        assert runner.code == cli.EXIT_FAILED

    def test_an_alarm_during_the_job(self, make, qtbot, cli):
        core, runner = self._running(make, qtbot)

        core.update_console_text_s.emit("ALARM:1\r\n")
        core.stop_send_s.emit()
        core.stop_done_s.emit()

        assert runner.code == cli.EXIT_FAILED

    def test_a_hold_asks_and_resumes(self, make, qtbot):
        core, runner = self._running(make, qtbot, answers=("y", ""))

        core.update_status_s.emit({"state": "Hold:1"})
        core.update_status_s.emit({"state": "Hold:0"})
        qtbot.waitUntil(lambda: "pause_resume" in core.names(), timeout=2000)

        assert "Press Enter to resume" in runner.asked[-1]
        assert core.names().count("pause_resume") == 1

    def test_ctrl_c_stops_the_job(self, make, qtbot, cli):
        core, runner = self._running(make, qtbot)

        runner.interrupt()
        core.stop_done_s.emit()

        assert "stop_job" in core.names()
        assert runner.code == cli.EXIT_FAILED

    def test_a_closed_link_during_the_job(self, make, qtbot, cli):
        core, runner = self._running(make, qtbot)

        core.close_for_error_s.emit()
        core.stop_done_s.emit()

        assert runner.code == cli.EXIT_FAILED


class TestServeAndRunRemote:
    def test_a_job_through_a_daemon(self, tmp_path):
        """Two processes: antfarm serve, then antfarm run --remote; the job ends well and the daemon goes on."""
        import socket
        import time

        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        env = {k: v for k, v in os.environ.items() if k != "QT_QPA_PLATFORM"}
        cli = str(SRC / "antfarm_cli.py")
        daemon = subprocess.Popen(
            [sys.executable, cli, "--data-dir", str(tmp_path), "serve", "--listen", str(port), "--simulator"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
        )
        try:
            assert "Serving The Ant Farm" in daemon.stdout.readline()
            run = [sys.executable, cli, "--data-dir", str(tmp_path), "run", str(TOP)]
            run += ["--remote", f"ws://127.0.0.1:{port}", "--simulator", "--speed", "100"]
            started = time.monotonic()
            result = subprocess.run(run, capture_output=True, text=True, timeout=180, env=env)

            assert result.returncode == 0, result.stdout + result.stderr
            assert "Job done." in result.stdout
            assert time.monotonic() - started < 120
            assert daemon.poll() is None
        finally:
            daemon.terminate()
            daemon.wait(10)

    def test_no_daemon(self, cli, tmp_path):
        argv = ["--data-dir", str(tmp_path), "run", str(TOP), "--remote", "ws://127.0.0.1:9", "--simulator"]

        assert cli.main(argv) == cli.EXIT_USAGE
