"""Run one G-code job through the core with no window: what the Control tab does around the Play button.

Connect, wait for the machine to be idle (or home it), load and select the file, ask before starting a
real machine, stream it, pause for the user on a hold (the tool change ends with ``M0``) and stop the way
the Stop button does, at the end of the file as on any problem. ``code`` holds the outcome and
``finished_s`` announces it; the runner never quits the application itself (``QCoreApplication.quit``
would end every event loop of the program, not only the caller's).
"""

import os
import threading
from typing import Callable, List, Optional

from PySide6.QtCore import QObject, QTimer, Signal

EXIT_OK = 0
EXIT_FAILED = 1  # the job did not end well
EXIT_NOT_READY = 2  # no machine, machine in alarm, nothing started


class JobRunner(QObject):
    """Connect, get the machine idle, stream the file, stop like the Stop button; quit with a code."""

    resume_s = Signal()  # from the thread that waits for Enter
    finished_s = Signal(int)  # the outcome is known: the caller decides what follows (the CLI quits its loop)
    READY_TIMEOUT_MS = 60000  # connect, get an idle machine and load the file (a large board takes a while)
    HOMING_TIMEOUT_MS = 120000

    def __init__(self, core, args, port: str, ask: Callable[[str], str]) -> None:
        super().__init__()
        self.core, self.args, self.port, self.ask = core, args, port, ask
        self.path = os.path.abspath(self.args.file)
        self.code: Optional[int] = None
        self.state = ""
        self.phase = "connecting"
        self.problems: List[str] = []
        self.hold_prompted = False
        self.opened_link = False
        self.last_tenth = -1
        self.resume_s.connect(self.core.pause_resume)
        self.core.open_port_s.connect(self.on_opened)
        self.core.update_status_s.connect(self.on_status)
        self.core.update_console_text_s.connect(self.on_console)
        self.core.homed_changed_s.connect(self.on_homed)
        self.core.gcode_vectorized_s.connect(self.on_loaded)
        self.core.update_file_progress_s.connect(self.on_progress)
        self.core.line_rejected_s.connect(self.on_rejected)
        self.core.stop_send_s.connect(self.on_stop_send)
        self.core.stop_done_s.connect(self.on_stop_done)
        self.core.close_for_error_s.connect(lambda: self.fail("The link to the machine is closed."))
        self.core.link_lost_s.connect(lambda message: self.say(f"Link lost ({message}), reconnecting..."))
        self.timeout = QTimer(self)
        self.timeout.setSingleShot(True)
        self.timeout.timeout.connect(lambda: self.fail(f"Timed out while {self.phase}."))

    def say(self, text: str) -> None:
        print(text, flush=True)

    def start(self) -> None:
        self.timeout.start(self.READY_TIMEOUT_MS)
        if getattr(self.core, "link_open", False):
            # A daemon already holds the link: use it as it is (its status reports keep coming), and
            # leave it open at the end.
            self.say("Using the machine link of the daemon")
            self.phase = "waiting for the machine"
            return
        self.say(f"Connecting to {self.port}")
        self.opened_link = True
        self.core.open_port(self.port, self.args.baud)

    def finish(self, code: int) -> None:
        if self.code is None:
            self.code = code
            self.timeout.stop()
            if self.opened_link:
                self.core.close_port()
                self.core.set_connected(False)
            self.finished_s.emit(code)

    def fail(self, message: str) -> None:
        if self.code is None:
            self.say(message)
            if self.phase == "running":
                self.phase = "stopping"
                self.problems.append(message)
                self.core.stop_job()  # stop_done_s ends the run
            else:
                self.finish(EXIT_NOT_READY)

    # ---- connection and machine state ---- #
    def on_opened(self, ok: bool) -> None:
        if not ok:
            self.fail(f"Could not open {self.port}.")
            return
        self.phase = "waiting for the machine"
        self.core.reset_status()
        self.core.set_connected(True)

    def on_status(self, status) -> None:
        self.state = str(status.get("state", ""))
        state = self.state.lower()
        if self.phase == "waiting for the machine":
            if state == "idle":
                self.load()
            elif state == "alarm" and self.args.home:
                self.phase = "homing"
                self.say("Homing")
                self.timeout.start(self.HOMING_TIMEOUT_MS)
                self.core.machine_command("homing", (None, None, None))
            elif state == "alarm":
                self.fail("The machine is in alarm: home it (--home) or unlock it first.")
        elif self.phase == "running":
            self.prompt_on_hold(state)

    def on_homed(self, homed: bool) -> None:
        if homed and self.phase == "homing":
            self.phase = "waiting for the machine"

    def prompt_on_hold(self, state: str) -> None:
        """The tool change macro pauses with M0: ask, and resume on Enter."""
        if state == "hold:0" and not self.hold_prompted:  # Hold:1 is still slowing down
            self.hold_prompted = True
            threading.Thread(target=self._wait_for_enter, daemon=True).start()
        elif not state.startswith("hold"):
            self.hold_prompted = False

    def _wait_for_enter(self) -> None:
        try:
            self.ask("Machine on hold (tool change or pause). Press Enter to resume, Ctrl+C to stop: ")
        except EOFError:
            return
        self.resume_s.emit()

    # ---- job ---- #
    def load(self) -> None:
        self.phase = "loading the file"
        self.core.load_gcode(self.path)

    def on_loaded(self, path: str) -> None:
        if os.path.abspath(path) != self.path or self.phase != "loading the file":
            return
        self.core.select_gcode(self.path)
        QTimer.singleShot(100, self.confirm_and_start)

    def confirm_and_start(self) -> None:
        bbox = self.core.gcode_bbox(self.path)
        if bbox is None:
            QTimer.singleShot(100, self.confirm_and_start)
            return
        self.timeout.stop()
        x0, y0, z0, x1, y1, z1 = bbox
        self.say(f"Job {os.path.basename(self.path)}: X {x0:.3f}..{x1:.3f}  Y {y0:.3f}..{y1:.3f}  Z {z0:.3f}..{z1:.3f}")
        if not self.args.simulator and not self.args.yes:
            answer = self.ask("Check the work zero, the tool and the spindle. Start the job? [y/N] ")
            if answer.strip().lower() not in ("y", "yes"):
                self.say("Not started.")
                self.finish(EXIT_OK)
                return
        self.phase = "running"
        self.say("Running")
        self.core.start_job(self.path)

    def on_progress(self, percent: float, _text: str) -> None:
        if percent < 0:  # the elapsed time comes with -1
            return
        tenth = int(percent // 10)
        if tenth != self.last_tenth:
            self.last_tenth = tenth
            self.say(f"{percent:5.1f} %")

    def on_console(self, text: str) -> None:
        line = text.rstrip()
        if self.args.verbose:
            self.say(line)
        elif line.lower().startswith(("error", "alarm")) or "job stopped" in line.lower():
            self.say(line)
            if self.phase == "running":
                self.problems.append(line)

    def on_rejected(self, error: str, line: str, number: int) -> None:
        self.fail(f"Line {number} rejected by the machine ({error}): {line}")

    def on_stop_send(self) -> None:
        # The end of the file and an abort both come here; the Control tab stops the job in both cases.
        if self.phase == "running":
            self.phase = "stopping"
            self.core.stop_job()

    def on_stop_done(self) -> None:
        if self.phase == "stopping":
            if self.problems:
                self.say("Job stopped.")
                self.finish(EXIT_FAILED)
            else:
                self.say("Job done.")
                self.finish(EXIT_OK)

    def interrupt(self) -> None:
        self.fail("Interrupted.")
