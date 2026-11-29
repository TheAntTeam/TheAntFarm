import logging
import os
import time
import traceback
from collections import OrderedDict as Od
from typing import Dict, List, Optional, Union

from machine_link.dialects import Grbl11, MessageKind, detect_dialect
from PySide6.QtCore import QThread, QTimer, Slot
from shape_core import GCodeMacro, GCoder, MacroError

from .controller_align import AlignController
from .controller_control import ControlController
from .controller_signals import ControllerSignals
from .controller_view import ViewController

logger = logging.getLogger(__name__)


class ControllerWorker(ControllerSignals):
    # The real-time bytes and limits are the same in GRBL 1.1 and FluidNC.
    REMOTE_RX_BUFFER_MAX_SIZE = Grbl11.RX_BUFFER_SIZE
    SPINDLE_STOP_TOGGLE = Grbl11.SPINDLE_STOP_TOGGLE
    OVERRIDE_MIN = 10
    OVERRIDE_MAX = 200
    OVERRIDE_STEPS = Grbl11.OVERRIDE_STEPS
    OVERRIDE_REPORT_KEYS = {"feed": "OvFeed", "spindle": "OvSpindle"}
    RAPID_OVERRIDES = Grbl11.RAPID_OVERRIDES
    FEED_HOLD = Grbl11.FEED_HOLD
    SOFT_RESET = Grbl11.SOFT_RESET
    MOVING_STATES = ("run", "jog", "hold:1")
    STOP_RESET_TIMEOUT_MS = 5000
    HOMING_COMMAND = Grbl11.HOMING_COMMAND
    ALARMS_KEEPING_POSITION = Grbl11.ALARMS_KEEPING_POSITION

    def __init__(self, serial_rx_queue, serial_tx_queue, settings):
        super(ControllerWorker, self).__init__()

        self.serialRxQueue = serial_rx_queue
        self.serialTxQueue = serial_tx_queue
        self.settings = settings

        self.connected = False  # Flag to know if the controller is connected

        self.view_controller = ViewController(self.settings)
        self.control_controller = ControlController(self.settings)
        self.align_controller = AlignController(self.settings)
        self.dialect = Grbl11()
        self.control_controller.set_dialect(self.dialect)

        self.poll_timer = None
        self.camera_timer = None
        self.progress_timer = None
        self.stop_reset_timer: Optional[QTimer] = None
        self.reset_pending = False
        self.reset_reports_seen = 0
        self.logged_state = ""
        self._homed = False
        self.homing_requested = False
        self.homing_seen = False

        self.align_active = False
        self.override_targets: Dict[str, int] = {}

        self.status_to_ack = 0
        self.buffered_cmds = []
        self.buffered_line_numbers: List[int] = []
        self.cmds_to_ack = 0
        self.wait_tag_decoding = False
        self.dro_status_updated = False

        self.abl_apply_active = True
        self.align_apply_active = True
        self.prb_activated = False
        self.abl_activated = False
        self.prb_updated = False
        self.abl_updated = False
        self.prb_val = []
        self.abl_cmd_ls = []
        self.prb_num_todo = 0
        self.prb_num_done = 0
        self.prb_reps_todo = 1
        self.prb_reps_done = 0

        self.sending_file = False
        self.file_content = []
        self.file_line_numbers: List[int] = []
        self.content_line = 0
        self.file_progress = 0.0
        self.sent_lines = 0
        self.ack_lines = 0
        self.tot_lines = 0
        self.buffered_size = 0
        self.max_buffered_lines = 100
        self.min_buffer_threshold = 80
        self.eof_wait_for_idle = False
        self.job_aborted = False
        self.rejected_line_pending = False
        self.rejected_line_prompted = False
        self.rejected_line_resuming = False
        self.rejected_line_error = ""
        self.start_time = None

        self.active_gcode_path = ""

        self.gcr = GCoder("dummy", "commander")
        self.update_gerber_cfg()
        self.macro_on = False
        self.macro_obj = None

        self.send_soft_reset = True

        self.camera_zoom = 1

    @Slot(bool)
    def on_controller_connection(self, connected):
        self.connected = connected
        self._forget_homing()
        if connected:
            self.buffered_size = 0
            self.poll_timer.start()
        else:
            self.poll_timer.stop()
            self._clear_rejected_line()
            self.override_targets.clear()
            self.logged_state = ""
            self._use_dialect(Grbl11)
            if self.reset_pending:
                self._finish_stop(send_reset=False)

    def init_timers(self):
        self.poll_timer = QTimer()
        self.poll_timer.timeout.connect(self.on_poll_timeout)
        self.poll_timer.setInterval(120)
        # self.poll_timer.setSingleShot(True)
        # self.poll_timer.start()

        self.camera_timer = QTimer()
        self.camera_timer.timeout.connect(self.on_camera_timeout)
        self.camera_timer.setInterval(120)
        self.camera_timer.start()

    def stop_timers(self) -> None:
        """Stop the timers that belong to the calling thread.

        A timer can only be stopped from its own thread. ``AntFarmCore`` runs ``init_timers`` in the control
        thread, so the poll, camera, progress and stop timers belong to it, and they are stopped right before
        that thread finishes. The core also calls it from its own thread when the application closes, which
        stops nothing of the control thread.
        """
        for timer in (self.poll_timer, self.camera_timer, self.progress_timer, self.stop_reset_timer):
            if timer is not None and timer.thread() is QThread.currentThread():
                timer.stop()

    def on_progress_timeout(self):
        elapsed_time = self._get_elapsed_time_str()
        self.update_file_progress_s.emit(-1.0, elapsed_time)

    def _get_elapsed_time_str(self):
        """Calculate elapsed time since start_time and return as HH:MM:SS format."""
        if self.start_time is None:
            return "00:00:00"
        elapsed_seconds = int(time.time() - self.start_time)
        hours = elapsed_seconds // 3600
        minutes = (elapsed_seconds % 3600) // 60
        seconds = elapsed_seconds % 60
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    # ***************** VIEW related functions. ***************** #

    @Slot(str, str)
    def load_new_layer(self, layer, layer_path):
        [loaded_layer, exc_flag] = self.view_controller.load_new_layer(layer, layer_path)
        if loaded_layer is not None:
            self.update_layer_s.emit(loaded_layer, layer, layer_path, exc_flag)
        else:
            logger.warning("Invalid file data. No geometries found in file: " + str(layer_path))
            self.update_layer_s.emit(None, layer, "", False)

    @Slot(str, Od, str)
    def generate_new_path(self, tag, cfg, machining_type):
        new_paths = self.view_controller.generate_new_path(tag, cfg, machining_type)
        self.view_controller.generate_new_gcode_file(tag, cfg, machining_type, new_paths)
        self.update_path_s.emit(tag, new_paths)

    # ***************** CONTROL related functions. ***************** #
    def check_eof_and_idle(self):
        if self.eof_wait_for_idle and self.cmds_to_ack == 0:
            sta = self.control_controller.status_report_od["state"].lower()
            if "idle" in sta:
                self.stop_send_s.emit()
                self.eof_wait_for_idle = False

    def reset_dro_status_updated(self):
        self.dro_status_updated = False

    def send_to_tx_queue(self, data):
        parsed_cmd_str = self.decode_tag(data)
        # logger.info(data)
        self.serialTxQueue.put(parsed_cmd_str)
        self.serial_tx_available_s.emit()

    def on_poll_timeout(self):
        status_poll = self.dialect.STATUS_QUERY
        if not self.dro_status_updated:
            self.serial_send_s.emit(status_poll)
            # self.send_to_tx_queue(status_poll)
        else:
            self.serial_send_s.emit(status_poll)
            # self.send_to_tx_queue(status_poll)

    @Slot()
    def parse_rx_queue(self):
        """Handle the next line received, by kind (see ``machine_link.dialects.MessageKind``)."""
        if not self.serialRxQueue.empty():
            try:
                element = self.serialRxQueue.get(block=False)
                if element:
                    self._rx_handlers[self.dialect.classify(element)](self, element)
            except BlockingIOError as e:
                logger.error(e, exc_info=True)
            except Exception:
                logger.error("Uncaught exception: %s", traceback.format_exc())

    def _on_status_report(self, element: str) -> None:
        self.update_status_s.emit(self.control_controller.parse_bracket_angle(element))
        self._log_state_change()
        self._track_homing_state()
        if "|Ov:" in element:
            self._step_overrides()
        # This variable should be set to true the first time an ack is received.
        if not self.dro_status_updated:
            self.dro_status_updated = True
        self.check_eof_and_idle()
        self._prompt_when_held()
        self._reset_when_stopped()

    def _on_report(self, element: str) -> None:
        self._recognise_firmware(element)
        self.control_controller.parse_bracket_square(element)
        [ack_prb_flag, ack_abl_flag, send_next, other_cmd_flag] = self.control_controller.process_probe_and_abl()
        if ack_prb_flag:
            self.touched_probe_s.emit()
            self.ack_probe()
        if ack_abl_flag:
            self.ack_auto_bed_levelling()
        if send_next:
            self.send_next_abl()
        if other_cmd_flag:
            self.update_console_text_s.emit(element)
            logger.debug(element)

    def _on_ok(self, element: str) -> None:
        logger.debug("buffered size: " + str(self.buffered_size))
        self.update_console_text_s.emit(element)
        if self.homing_requested:
            self._set_homed()
        if self.sending_file and self.cmds_to_ack > 0 and not self.rejected_line_pending:
            self._ack_line_and_send_next()

    def _on_alarm(self, element: str) -> None:
        self.update_console_text_s.emit(element)
        logger.error(element)
        self._forget_homing_on_alarm(element)
        if self.sending_file or self.eof_wait_for_idle:
            self.abort_stream(f"Machine alarm ({element.strip()})")

    def _on_error(self, element: str) -> None:
        self.update_console_text_s.emit(element)
        logger.error(element)
        logger.debug(self.buffered_size)
        logger.debug(self.sent_lines)
        logger.debug(self.ack_lines)
        if self.sending_file and self.cmds_to_ack > 0 and not self.rejected_line_pending:
            self._handle_rejected_line(element.strip())

    def _on_other_line(self, element: str) -> None:
        self._recognise_firmware(element)
        self.update_console_text_s.emit(element)
        logger.debug(element)

    _rx_handlers = {
        MessageKind.STATUS: _on_status_report,
        MessageKind.REPORT: _on_report,
        MessageKind.OK: _on_ok,
        MessageKind.ALARM: _on_alarm,
        MessageKind.ERROR: _on_error,
        MessageKind.OTHER: _on_other_line,
    }

    def _machine_busy(self) -> bool:
        """A job, a held job, a homing or a move is under way: a lost link cannot be resumed."""
        state = str(self.control_controller.status_report_od.get("state", "")).lower()
        return (
            self.sending_file
            or self.eof_wait_for_idle
            or self.rejected_line_pending
            or self.macro_on
            or self.homing_requested
            or state in self.MOVING_STATES
            or state.startswith("hold")
            or state == "home"
        )

    @Slot(str)
    def on_link_lost(self, message: str) -> None:
        """Stop a job and give the link up; reconnect when the machine was idle.

        After a break GRBL's count of buffered bytes and the position of the job cannot be trusted, so
        a job is never resumed: it is stopped and the port closed, as on dev.
        """
        if self._machine_busy():
            if self.sending_file or self.eof_wait_for_idle:
                self.abort_stream(f"Connection lost ({message})")
            self.give_up_link_s.emit()
        else:
            self.reconnect_link_s.emit()

    @Slot()
    def on_link_restored(self) -> None:
        """Start again from what the machine says: no bytes in flight, homing to be redone, status and modes."""
        self.buffered_size = 0
        self._forget_homing()
        self.dro_status_updated = False
        self.serial_send_s.emit(self.dialect.STATUS_QUERY)
        self.serial_send_s.emit(self.dialect.PARSER_STATE_QUERY)

    def _recognise_firmware(self, line: str) -> None:
        """Switch to the dialect that a welcome banner or a version report names."""
        dialect = detect_dialect(line)
        if dialect is not None:
            self._use_dialect(dialect)
            self.dialect_changed_s.emit(dialect.name)

    def _use_dialect(self, dialect) -> None:
        if type(self.dialect) is not dialect:
            logger.info(f"Machine firmware: {dialect.name}")
            self.dialect = dialect()
            self.control_controller.set_dialect(self.dialect)

    def _ack_line_and_send_next(self) -> None:
        """Close the line in flight and send the next one of the job."""
        # Update progress #
        self.cmds_to_ack -= 1
        self.ack_lines += 1
        self.buffered_size -= len(self.buffered_cmds[0])
        self.buffered_cmds.pop(0)
        self.buffered_line_numbers.pop(0)
        self.file_progress = (self.content_line / self.tot_lines) * 100
        logger.debug("Acknowledged lines: " + str(self.ack_lines))
        self.update_file_progress_s.emit(self.file_progress, "")

        # all lines have been sent?

        # print("End Of File: " + str(end_of_file))

        buff_available = False
        line_number = 0

        if self.macro_on:
            cmd_to_send = self.get_next_macro_line()
            if cmd_to_send is None and self.macro_on:
                # the macro is finished: go on with the file
                self.macro_on = False
                self.macro_obj = None
                self.wait_tag_decoding = False
                self.tot_lines -= 1
            elif cmd_to_send is not None:
                # self.tot_lines += 1
                buff_available = (self.buffered_size + len(cmd_to_send)) < self.REMOTE_RX_BUFFER_MAX_SIZE

        end_of_file = self.content_line >= self.tot_lines or self.job_aborted

        if not end_of_file:
            if not self.macro_on:
                cmd_to_send = self.file_content[self.content_line]
                cmd_to_send = self.macro_check(cmd_to_send)
                if cmd_to_send is None:
                    # Nothing to send: either the macro has to
                    # wait for the machine to become idle (the
                    # same line is retried on the next ack) or
                    # the job has been aborted.
                    end_of_file = self.job_aborted
                else:
                    line_number = self.file_line_numbers[self.content_line]
                    self.content_line += 1
                    logger.debug(str(self.ack_lines) + " <-> " + str(self.sent_lines))
                    # does data fit the buffer?
                    buff_available = (self.buffered_size + len(cmd_to_send)) < self.REMOTE_RX_BUFFER_MAX_SIZE

        if end_of_file:
            self.wait_tag_decoding = False
            buff_available = False

        logger.debug("wait: " + str(self.wait_tag_decoding))

        if not end_of_file and buff_available and not self.wait_tag_decoding:
            # cmd_to_send = self.file_content[self.sent_lines]
            self.send_to_tx_queue(cmd_to_send)
            self.buffered_cmds.append(cmd_to_send)
            self.buffered_line_numbers.append(line_number)
            logger.debug("TX:" + cmd_to_send)
            self.update_console_text_s.emit(cmd_to_send)
            self.buffered_size += len(cmd_to_send)
            self.sent_lines += 1
            self.cmds_to_ack += 1

        # if self.ack_lines == self.tot_lines:
        if end_of_file:
            self.eof_wait_for_idle = True
            self.sending_file = False

            self.file_progress = (self.content_line / self.tot_lines) * 100
            self.update_file_progress_s.emit(self.file_progress, "")

            logger.info("End of File sending.")

    def _handle_rejected_line(self, error: str) -> None:
        """Hold the machine so that the user can decide, or stop if it cannot go on."""
        line = self.buffered_cmds[0].strip()
        number = self.buffered_line_numbers[0]
        if error.lower() == "error:9":
            self.abort_stream(f"Machine locked ({error}) on line {number}: {line}")
        elif self.macro_on:
            self.abort_stream(f"Macro line rejected by the machine ({error}): {line}")
        else:
            message = f"Line {number} rejected by the machine ({error}): {line}. Feed hold."
            logger.error(message)
            self.update_console_text_s.emit(message)
            self.rejected_line_pending = True
            self.rejected_line_error = error
            self.execute_gcode_cmd(b"!")

    def _prompt_when_held(self) -> None:
        """Stop the spindle and ask the user once the hold is complete.

        GRBL ignores the spindle stop out of the hold state and the cycle start
        until the hold is complete, so both wait for the ``Hold:0`` status.
        """
        if not self.rejected_line_pending or self.rejected_line_prompted:
            return
        if self.control_controller.status.lower() == "hold:0":
            self.rejected_line_prompted = True
            self.execute_gcode_cmd(self.SPINDLE_STOP_TOGGLE)
            self.line_rejected_s.emit(
                self.rejected_line_error, self.buffered_cmds[0].strip(), self.buffered_line_numbers[0]
            )

    @Slot()
    def resume_after_rejected_line(self) -> None:
        """Restart the spindle, then go on with the job without the rejected line.

        GRBL does not wait for the spindle when a cycle start restores it, so the
        spindle is restored first and the cycle start follows after the spindle
        restart delay of the machine settings.
        """
        if self.rejected_line_prompted and not self.rejected_line_resuming:
            self.rejected_line_resuming = True
            delay_s = self.settings.machine_settings.spindle_restart_delay
            self.update_console_text_s.emit(
                f"Restarting the spindle, the job continues in {delay_s:g} s without the rejected line."
            )
            self.execute_gcode_cmd(self.SPINDLE_STOP_TOGGLE)
            QTimer.singleShot(int(delay_s * 1000), self._finish_resume)

    def _finish_resume(self) -> None:
        """Release the hold, unless the job has been stopped in the meantime."""
        if self.rejected_line_resuming:
            self._clear_rejected_line()
            self.execute_gcode_cmd(b"~")
            self._ack_line_and_send_next()

    def _clear_rejected_line(self) -> None:
        self.rejected_line_pending = False
        self.rejected_line_prompted = False
        self.rejected_line_resuming = False
        self.rejected_line_error = ""

    def abort_stream(self, reason: str) -> None:
        """Stop the job now and reset the machine through the regular stop path."""
        message = f"{reason}. Job stopped."
        logger.error(message)
        self.update_console_text_s.emit(message)
        self._clear_rejected_line()
        self.macro_on = False
        self.macro_obj = None
        self.wait_tag_decoding = False
        self.job_aborted = True
        self.sending_file = False
        self.eof_wait_for_idle = False
        self.send_soft_reset = True
        self.stop_send_s.emit()

    def macro_check(self, cmd_to_send):
        """Start the macro contained in ``cmd_to_send``, if it is one.

        Returns
        -------
        str | None
            The line to send to the machine (the command itself, or the ``$#``
            request that freezes the machine state for the macro). ``None`` means
            that nothing has to be sent now: either the machine still has to
            execute the previous lines (the same command is retried with the next
            ack) or the job has been aborted because the macro cannot run.
        """
        ret_cmd_to_send = cmd_to_send

        if self.gcr.is_macro(cmd_to_send):
            macro_type = cmd_to_send.strip()
            if self.ack_lines != self.sent_lines:
                # wait that the machine execute all previous lines
                # to be able to decode the tag
                self.wait_tag_decoding = True
                return None

            # DUMMY ELEMENT FREEZE WPO and MPO
            freeze_dro = {
                "WPO": self.control_controller.wpos_a.copy(),
                "MPO": self.control_controller.mpos_a.copy(),
            }

            self.wait_tag_decoding = False
            local_path = self.settings.local_path
            self.macro_obj = GCodeMacro(freeze_dro, macro_type, self.gcr, local_path=local_path)
            if not self.macro_obj.ok:
                self.abort_job_for_macro_error(macro_type, self.macro_obj.error)
                return None

            self.tot_lines += 1
            self.macro_on = True
            return "$#\n"
        return ret_cmd_to_send

    def get_next_macro_line(self):
        """Return the next line of the running macro, or None when it is finished."""
        if self.macro_obj is None:
            return None
        probe_data = self.control_controller.prb_val
        wsp = self.get_workspace_parameters()
        try:
            return self.macro_obj.get_next_line(wsp, probe_data)
        except MacroError as exc:
            self.abort_job_for_macro_error(self.macro_obj.macro_type, exc)
            return None

    def abort_job_for_macro_error(self, macro_type, error):
        """Stop the job when a macro cannot be executed.

        Skipping the macro would continue the job with the wrong tool or with the
        wrong tool length offset, so the streaming is stopped and the user is
        informed instead.
        """
        message = f"Macro {macro_type} cannot be executed: {error}. Job stopped."
        logger.error(message)
        self.update_console_text_s.emit(message)
        self.macro_on = False
        self.macro_obj = None
        self.wait_tag_decoding = False
        self.job_aborted = True
        self.sending_file = False
        self.eof_wait_for_idle = True

    def decode_tag(self, gcode_str):
        # status = self.control_controller.status
        # probe_data = self.control_controller.prb_val
        # wsp = self.get_workspace_parameters()
        # ret_str = self.gcr.compute_tag(gcode_str, wsp, probe_data)
        #
        # if self.gcr.TAG in str(gcode_str):
        #     logger.info("Tag Found: " + str(ret_str) + " [" + gcode_str + "]" )
        return gcode_str

    @Slot(str, tuple)
    def execute_user_interface_cmd(self, cmd_key, cmd_data_values):

        str_l = self.gcr.user_cmd.get_command_str(cmd_key, cmd_data_values)

        if len(str_l) == 1:
            logger.info("Sending Short User Command")
            self._note_homing_command(str_l[0])
            self.update_console_text_s.emit(str(str_l[0]))  # To string because it can be a byte.
            self.serial_send_s.emit(str_l[0])
        elif len(str_l) > 1:
            logger.info("Sending Long User Command")
            self.send_soft_reset = False
            self.send_gcode_lines(str_l)

    @Slot(str, int)
    def set_override(self, kind: str, value: int) -> None:
        """Bring the ``kind`` override (feed, spindle or rapid) to ``value`` percent, also during a job.

        GRBL only takes steps of 10 % and 1 %, and merges equal steps that arrive together, so the
        feed and spindle overrides move one step per status report that carries the override values,
        until the reported value is the target.
        """
        if kind == "rapid":
            cmd = self.RAPID_OVERRIDES.get(value)
            if cmd is None:
                logger.error(f"Invalid rapid override: {value}")
                return
            logger.info(f"Rapid override: {value}%")
            self.serial_send_s.emit(cmd)
            return
        if kind not in self.OVERRIDE_STEPS:
            logger.error(f"Unknown override: {kind}")
            return
        target = min(max(int(value), self.OVERRIDE_MIN), self.OVERRIDE_MAX)
        logger.info(f"{kind.capitalize()} override: {target}%")
        self.override_targets[kind] = target
        self._step_override(kind)

    def _step_overrides(self) -> None:
        for kind in list(self.override_targets):
            self._step_override(kind)

    def _step_override(self, kind: str) -> None:
        """Send the next step towards the target, or reset to 100 % while the value is unknown."""
        target = self.override_targets[kind]
        steps = self.OVERRIDE_STEPS[kind]
        reported = self.control_controller.status_report_od.get(self.OVERRIDE_REPORT_KEYS[kind])
        if reported is None:
            self.serial_send_s.emit(steps[0])
            return
        diff = target - reported
        if diff == 0:
            del self.override_targets[kind]
            logger.info(f"{kind.capitalize()} override reached: {target}%")
            return
        size = 10 if abs(diff) >= 10 else 1
        self.serial_send_s.emit(steps[size if diff > 0 else -size])

    def execute_gcode_cmd(self, cmd_str):
        """Send generic G-CODE command coming from elsewhere."""
        logger.debug("Execute Gcode")
        parsed_cmd_str = self.decode_tag(cmd_str)
        logger.info("Sent GCODE: " + str(parsed_cmd_str))
        self._note_homing_command(parsed_cmd_str)
        self.serial_send_s.emit(parsed_cmd_str)

    def _note_homing_command(self, cmd: Union[str, bytes]) -> None:
        """Remember a homing command: its ``ok`` comes once the homing cycle has ended."""
        text = cmd.decode(errors="ignore") if isinstance(cmd, bytes) else str(cmd)
        if text.strip().upper() == self.HOMING_COMMAND:
            self.homed = False
            self.homing_requested = True

    @property
    def homed(self) -> bool:
        return self._homed

    @homed.setter
    def homed(self, homed: bool) -> None:
        """Every change is published with ``homed_changed_s`` (the front end must not read it from here)."""
        if homed != self._homed:
            self._homed = homed
            self.homed_changed_s.emit(homed)

    def _track_homing_state(self) -> None:
        """Count a homing cycle that ends in ``Idle`` as a homing, also when its ``ok`` was not tied to it."""
        state = self.control_controller.status.lower()
        if state.startswith("home"):
            self.homing_seen = True
        elif self.homing_seen:
            self.homing_seen = False
            if state == "idle":
                self._set_homed()

    def _set_homed(self) -> None:
        self.homing_requested = False
        self.homing_seen = False
        if not self.homed:
            logger.info("Machine homed")
        self.homed = True

    def _forget_homing(self) -> None:
        self.homed = False
        self.homing_requested = False
        self.homing_seen = False

    def _forget_homing_on_alarm(self, alarm: str) -> None:
        """An alarm loses the machine position, except a failed probe."""
        code = alarm.strip().split(":", 1)[-1].strip()
        if code in self.ALARMS_KEEPING_POSITION:
            return
        if self.homed:
            logger.info(f"Homing lost ({alarm.strip()})")
        self._forget_homing()

    def cmd_probe(self, probe_z_min):
        self.control_controller.cmd_probe()
        self.execute_user_interface_cmd("probe", (None, None, probe_z_min))

    def ack_probe(self):
        prb_val = self.control_controller.get_probe_value()
        logger.info("Probe: " + str(prb_val))
        self.update_probe_s.emit(prb_val)

    def cmd_auto_bed_levelling(self, bbox_t, steps_t):
        probe_feed_rate = self.settings.machine_settings.feedrate_probe
        self.control_controller.cmd_auto_bed_levelling(bbox_t, steps_t, probe_feed_rate)
        self.send_next_abl()  # Send first probe command.

    def send_next_abl(self):
        next_abl_cmd = self.control_controller.get_next_abl_cmd()
        logger.info(next_abl_cmd)
        self.serial_send_s.emit(next_abl_cmd)  # Execute next Probe of Auto-Bed-Levelling

    def ack_auto_bed_levelling(self):
        abl_val = self.control_controller.get_abl_value()
        logger.debug("ABL values: " + str(abl_val))
        # self.update_abl_s.emit(abl_val)
        self.select_active_gcode(self.active_gcode_path)

    def set_abl_active(self, abl_active=True):
        self.abl_apply_active = abl_active
        self.select_active_gcode(self.active_gcode_path)

    def set_align_active(self, align_active=True, align_data=()):
        self.control_controller.set_align_data(align_data)
        self.align_apply_active = align_active
        self.select_active_gcode(self.active_gcode_path)

    def vectorize_new_gcode_file(self, gcode_path):
        self.control_controller.load_gcode_file({}, gcode_path)
        self._publish_gcode_info(gcode_path)
        self.gcode_vectorized_s.emit(gcode_path)

    def _publish_gcode_info(self, gcode_path: str) -> None:
        """Send the tag, vectors and bounding box of a loaded file, for the front end to keep."""
        tag, vectors = self.control_controller.get_gcode_tag_and_v(gcode_path)
        self.gcode_info_s.emit(gcode_path, tag, vectors, self.get_gcode_bbox(gcode_path))

    def select_active_gcode(self, gcode_path):
        if os.path.isfile(gcode_path):
            self.active_gcode_path = gcode_path
            redraw = False
            visible = True

            abl_val = self.control_controller.get_abl_value()
            logger.debug("ABL_val " + str(abl_val))
            logger.debug("ABL_active " + str(self.abl_apply_active))

            align_data = self.control_controller.get_align_data()
            logger.debug("Align_val " + str(align_data))
            logger.debug("Align_active " + str(self.align_apply_active))

            if align_data != [] and self.align_apply_active:
                logger.debug("Apply Alignment")
                self.control_controller.apply_alignment(gcode_path)
                redraw_align = True
            else:
                logger.debug("Remove Alignment")
                redraw_align = self.control_controller.remove_alignment(gcode_path)

            if abl_val != [] and self.abl_apply_active:
                logger.debug("Apply ABL")
                self.control_controller.apply_abl(gcode_path)
                redraw_abl = True
            else:
                logger.debug("Remove ABL")
                redraw_abl = self.control_controller.remove_abl(gcode_path)
            redraw = redraw_abl or redraw_align
            logger.debug("ABL Done")
            tag, v = self.control_controller.get_gcode_tag_and_v(gcode_path)
            self._publish_gcode_info(gcode_path)
            logger.debug("Update Gcode View: " + str(redraw))
            self.update_gcode_s.emit(tag, v, visible, redraw)
        else:
            logger.warning("No GCode Data Available. Please select a valid gcode file.")

    def get_gcode_data(self, gcode_path):
        return self.control_controller.get_gcode_tag_and_v(gcode_path)

    def get_gcode_bbox(self, gcode_path: str) -> Optional[tuple]:
        """The bounding box of a loaded G-code file (x, y, z minima, then the maxima), or None when unknown."""
        try:
            return self.control_controller.get_boundary_box(gcode_path)
        except KeyError:
            return None

    @Slot(str)
    def remove_gcode(self, gcode_path):
        self.control_controller.remove_gcode_file(gcode_path)

    @Slot(str)
    def send_gcode_file(self, gcode_path):
        numbered_lines = self.control_controller.get_gcode_numbered_lines(gcode_path)
        logger.info("Sending file: " + str(gcode_path))
        self.send_gcode_lines([line for line, _ in numbered_lines], [number for _, number in numbered_lines])

    def send_gcode_lines(self, lines: List[str], line_numbers: Optional[List[int]] = None) -> None:
        """Send a job; ``line_numbers`` are the file line numbers of ``lines``, by default their positions."""
        self.file_content = lines
        self.file_line_numbers = line_numbers if line_numbers is not None else list(range(1, len(lines) + 1))
        # with open(gcode_path+".abl", "w") as f:
        #     f.writelines(self.file_content)
        # with open(gcode_path) as f:            # DEBUG: take directly from file
        #     self.file_content = f.readlines()
        logger.debug(self.file_content)
        if self._refuse_too_long_line():
            return
        if self.file_content:
            self.start_time = time.time()
            self.progress_timer = QTimer()
            self.progress_timer.timeout.connect(self.on_progress_timeout)
            self.progress_timer.setInterval(500)
            self.progress_timer.start()
            self.file_progress = 0.0
            self.cmds_to_ack = 0
            self.sent_lines = 0
            self.content_line = 0
            self.ack_lines = 0
            self.tot_lines = len(self.file_content)
            self.macro_on = False
            self.macro_obj = None
            self.eof_wait_for_idle = False
            self.job_aborted = False
            self._clear_rejected_line()
            self.wait_tag_decoding = False
            logger.info("Total lines: " + str(self.tot_lines))

            if (
                self.sent_lines < self.tot_lines
                and (self.buffered_size + len(self.file_content[self.content_line])) < self.REMOTE_RX_BUFFER_MAX_SIZE
            ):
                cmd_to_send = self.file_content[self.content_line]
                cmd_to_send = self.macro_check(cmd_to_send)
                if cmd_to_send is not None:
                    self.send_to_tx_queue(cmd_to_send)
                    self.buffered_cmds.append(cmd_to_send)
                    self.buffered_line_numbers.append(self.file_line_numbers[self.content_line])
                    self.update_console_text_s.emit(cmd_to_send)
                    logger.debug(cmd_to_send)
                    self.buffered_size += len(cmd_to_send)
                    self.sent_lines += 1
                    self.content_line += 1
                    self.cmds_to_ack += 1

            logger.debug("Buffered size: " + str(self.buffered_size))
            self.sending_file = not self.job_aborted

    def _refuse_too_long_line(self) -> bool:
        """Refuse a job with a line that can never fit the buffer of the machine."""
        for number, line in zip(self.file_line_numbers, self.file_content):
            if len(line) >= self.REMOTE_RX_BUFFER_MAX_SIZE:
                message = (
                    f"Line {number} is too long for the machine buffer "
                    f"({len(line)} of {self.REMOTE_RX_BUFFER_MAX_SIZE} characters). Job not started."
                )
                logger.error(message)
                self.update_console_text_s.emit(message)
                self.send_soft_reset = False
                self.stop_send_s.emit()
                return True
        return False

    @Slot()
    def stop_job_for_close(self) -> None:
        """Stop the job and reset the machine, also during a tool change, before the application closes.

        The Stop button does not reset the machine during a tool change or a long user command, but after
        the application has closed nothing would stop the moves the machine has already received.
        """
        self.send_soft_reset = True
        self.stop_gcode_file()

    def stop_gcode_file(self):
        self.sending_file = False
        self._clear_rejected_line()
        if self.progress_timer is not None:
            self.progress_timer.stop()
        if self.send_soft_reset:
            self._hold_then_reset()
        else:
            self.stop_done_s.emit()
        self.send_soft_reset = True
        self.file_progress = 0.0
        self.cmds_to_ack = 0
        self.sent_lines = 0
        self.ack_lines = 0
        self.tot_lines = 0
        self.buffered_cmds = []
        self.buffered_line_numbers = []
        self.buffered_size = 0
        self.wait_tag_decoding = False

    def _hold_then_reset(self) -> None:
        """Put the machine on feed hold now, and reset it once it has stopped.

        A reset during the slow-down of the hold stops the motors abruptly and GRBL loses its position
        (``ALARM:3``). The reset waits for a status report that shows the machine stopped; the first report
        is skipped, as it may have been sent before the hold. Without such a report the reset goes after
        ``STOP_RESET_TIMEOUT_MS``.
        """
        self.execute_gcode_cmd(self.FEED_HOLD)
        if self.reset_pending:
            return
        self.reset_pending = True
        self.reset_reports_seen = 0
        if self.stop_reset_timer is None:
            self.stop_reset_timer = QTimer()
            self.stop_reset_timer.setSingleShot(True)
            self.stop_reset_timer.setInterval(self.STOP_RESET_TIMEOUT_MS)
            self.stop_reset_timer.timeout.connect(self._on_stop_reset_timeout)
        self.stop_reset_timer.start()
        logger.info("Feed hold: the machine is reset once it has stopped")

    def _reset_when_stopped(self) -> None:
        """Send the pending reset on the first status report, after the skipped one, of a stopped machine."""
        if not self.reset_pending:
            return
        self.reset_reports_seen += 1
        if self.reset_reports_seen < 2:
            return
        state = self.control_controller.status
        if state.lower() not in self.MOVING_STATES:
            logger.info(f"Machine stopped ({state}): soft reset")
            self._finish_stop(send_reset=True)

    def _log_state_change(self) -> None:
        state = self.control_controller.status
        if state != self.logged_state:
            logger.debug(f"Machine state: {self.logged_state or '-'} -> {state}")
            self.logged_state = state

    def _on_stop_reset_timeout(self) -> None:
        if self.reset_pending:
            message = (
                f"The machine did not report a stop within {self.STOP_RESET_TIMEOUT_MS / 1000:g} s of the feed hold: "
                "reset anyway, the position may be lost."
            )
            logger.warning(message)
            self.update_console_text_s.emit(message)
            self._finish_stop(send_reset=True)

    def _finish_stop(self, send_reset: bool) -> None:
        self.reset_pending = False
        if self.stop_reset_timer is not None:
            self.stop_reset_timer.stop()
        if send_reset:
            self.execute_gcode_cmd(self.SOFT_RESET)
        self.stop_done_s.emit()

    def pause_resume(self):
        if self.rejected_line_pending:
            logger.warning("Pause/resume ignored: the job is on hold for a rejected line.")
            return
        logger.info("Status: " + str(self.control_controller.status))
        if "hold" in self.control_controller.status.lower():
            logger.info("UnHold")
            self.execute_gcode_cmd(b"~")
        else:
            logger.info("Hold")
            self.execute_gcode_cmd(b"!")

    def get_boundary_box(self):
        if not self.active_gcode_path == "":
            bbox_t = self.control_controller.get_boundary_box(self.active_gcode_path)
            if bbox_t is not None:
                self.update_bbox_s.emit(bbox_t)

    def get_status_report(self):
        return self.control_controller.status_report_od

    @Slot()
    def report_status_report(self):
        self.report_status_report_s.emit(self.control_controller.status_report_od)

    def get_workspace_parameters(self):
        return self.control_controller.workspace_params_od

    @Slot()
    def start_tool_change(self):
        logger.info("Tool change is starting!")
        lines = self.control_controller.get_change_tool_lines()
        # print(lines)
        self.send_soft_reset = False
        self.send_gcode_lines(lines)

    # ***************** ALIGN related functions. ***************** #

    @Slot(str, str)
    def load_new_align_layer(self, layer, layer_path):
        [loaded_layer, exc_flag] = self.align_controller.load_new_align_layer(layer, layer_path)
        if loaded_layer is not None:
            self.update_align_layer_s.emit(loaded_layer, layer, layer_path, exc_flag)
        else:
            logger.warning("Invalid file data. No geometries found in file: " + str(layer_path))
            self.update_align_layer_s.emit(None, layer, "", False)

    @Slot(bool)
    def flip_align_layer_horizontally(self, flipped):
        self.align_controller.flip_align_layer_horizontally(flipped)
        # todo: emit signal here to update align layer
        self.update_align_layer_view_s.emit(self.align_controller.flipping_view)

    @Slot(bool)
    def flip_align_layer_vertically(self, flipped):
        self.align_controller.flip_align_layer_vertically(flipped)
        # todo: emit signal here to update align layer
        self.update_align_layer_view_s.emit(self.align_controller.flipping_view)

    @Slot(list, tuple)
    def add_new_align_point(self, geometry_point, offset_flag):
        if self.connected:
            status = self.get_status_report()
            if status:
                if "wpos" in status.keys():
                    working_position_coords = status["wpos"]
                    working_position_point = [working_position_coords[0], working_position_coords[1]]
                    if offset_flag:
                        ox = self.settings.machine_settings.tool_camera_offset_x
                        oy = self.settings.machine_settings.tool_camera_offset_y
                        offset_info = (ox, oy)
                        working_position_point[0] -= offset_info[0]
                        working_position_point[1] -= offset_info[1]
                    flipping_info = self.align_controller.flipping_view
                    if flipping_info[0]:
                        geometry_point[0] *= -1.0
                    if flipping_info[1]:
                        geometry_point[1] *= -1.0
                    align_data = self.align_controller.add_new_align_point(geometry_point, working_position_point)
                    self.update_align_points_s.emit(align_data)
                else:
                    logger.warning("Invalid Working Position Information")
            else:
                logger.warning("Invalid Machine Status Information")
        else:
            logger.warning("Machine Disconnected")

    @Slot(list)
    def remove_align_points(self, selected_rows):
        align_data = self.align_controller.remove_align_points(selected_rows)
        self.update_align_points_s.emit(align_data)

    def on_camera_timeout(self):
        if self.align_active:
            # A numpy RGB frame, or None: the front end builds the image (QPixmap belongs to the GUI thread).
            self.update_camera_image_s.emit(self.align_controller.camera_new_frame(self.camera_zoom))

    def refresh_camera_list(self):
        cam_list = self.align_controller.get_camera_list()
        self.update_camera_list_s.emit(cam_list)

    def update_camera_selected(self, index):
        # Take in account that index 0 indicates NO CAMERA
        self.align_controller.update_camera_selected(index - 1)

    @Slot(int)
    def update_camera_zoom_value(self, zoom_value):
        self.camera_zoom = zoom_value

    @Slot(float)
    def set_camera_rotation(self, angle):
        """Set camera rotation angle."""
        self.align_controller.set_camera_rotation(angle)

    @Slot(bool)
    def set_camera_flip_h(self, flip_h):
        """Set camera horizontal flip."""
        self.align_controller.set_camera_flip_h(flip_h)

    @Slot(bool)
    def set_camera_flip_v(self, flip_v):
        """Set camera vertical flip."""
        self.align_controller.set_camera_flip_v(flip_v)

    @Slot(bool)
    def set_align_is_active(self, align_is_active):
        self.align_active = align_is_active

    @Slot(int)
    def update_threshold_value(self, new_threshold):
        self.align_controller.update_threshold_value(new_threshold)

    # ******* SETTINGS/PREFERENCES related functions. ******** #

    @Slot()
    def update_gerber_cfg(self):
        machine_sets = self.settings.machine_settings
        probe_working = machine_sets.tool_probe_rel_flag
        if probe_working:
            probe_pos = (
                machine_sets.tool_probe_offset_x_wpos,
                machine_sets.tool_probe_offset_y_wpos,
                machine_sets.tool_probe_offset_z_wpos,
            )
        else:
            probe_pos = (
                machine_sets.tool_probe_offset_x_mpos,
                machine_sets.tool_probe_offset_y_mpos,
                machine_sets.tool_probe_offset_z_mpos,
            )
        change_pos = (
            machine_sets.tool_change_offset_x_mpos,
            machine_sets.tool_change_offset_y_mpos,
            machine_sets.tool_change_offset_z_mpos,
        )
        cfg = Od(
            {
                "tool_probe_pos": probe_pos,
                "tool_probe_working": probe_working,  # False: machine pos or True: working pos
                "tool_probe_min": machine_sets.tool_probe_z_limit,
                "tool_change_pos": change_pos,
                "tool_probe_feedrate": (machine_sets.feedrate_xy, machine_sets.feedrate_z, machine_sets.feedrate_probe),
                "tool_probe_hold": machine_sets.hold_on_probe_flag,
                "tool_probe_zero": machine_sets.zeroing_after_probe_flag,
                "safe_pos": (0.0, 0.0, machine_sets.safe_z),  # only the Z is used by the macros
                "tool_change_mode": machine_sets.tool_change_mode,
                "tool_setter_pos": (machine_sets.tool_setter_x, machine_sets.tool_setter_y),
                "tool_setter_working": machine_sets.tool_setter_rel_flag,
                "tool_probe_backoff": machine_sets.tool_probe_backoff,
                "spindle_stop_dwell": machine_sets.spindle_stop_dwell,
            }
        )
        self.gcr.load_cfg(cfg)
