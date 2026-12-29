import logging
import os
import time
from collections import OrderedDict as Od
from typing import Dict, Optional, Tuple

from PySide6.QtCore import QItemSelectionModel, QObject, QPersistentModelIndex, Qt, QTimer, Signal, Slot
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QFileDialog,
    QHeaderView,
    QLabel,
    QMessageBox,
    QRadioButton,
)
from style_manager import StyleManager

logger = logging.getLogger(__name__)


class UiControlTab(QObject):
    """Class dedicated to UI <--> Control interactions on Control Tab."""

    controller_connected_s = Signal(bool)
    ui_serial_send_s = Signal(str)
    ui_serial_open_s = Signal(str, int)
    ui_serial_close_s = Signal()

    send_gcode_s = Signal(str)  # Signal to start sending a gcode file
    stop_gcode_s = Signal()  # Signal to stop sending a gcode file
    pause_resume_gcode_s = Signal()  # Signal to pause/resume sending a gcode file
    resume_rejected_line_s = Signal()  # Signal to go on with a job on hold for a rejected line

    precalc_gcode_s = Signal(str)
    select_gcode_s = Signal(str)
    remove_gcode_s = Signal(str)

    ui_send_cmd_s = Signal(str, tuple)
    override_s = Signal(str, int)

    OVERRIDE_KINDS = ("feed", "spindle", "rapid")
    OVERRIDE_REPORT_KEYS = {"feed": "OvFeed", "spindle": "OvSpindle", "rapid": "OvRapid"}
    RAPID_VALUES = (25, 50, 100)
    OVERRIDE_SEND_DELAY_MS = 200
    OVERRIDE_PENDING_S = 5.0
    NO_VALUE = "-"
    TURN_OFF_NOTE = "This question can be turned off in the settings."
    HOMING_WARNING_NOTE = (
        "This warning can be turned off with Warn If Not Homed, in the Tool Change Procedure of the machine settings."
    )

    def __init__(self, ui, control_worker, serial_worker, ctrl_layer, settings, style_manager=None):
        """
        Initialize ui elements of Control tab and connect signals coming and going to other classes/workers.

        Parameters
        ----------
        ui: Ui_MainWindow
            User interface object. Contains all user interface's children objects.
        control_worker: ControllerWorker
            Control thread worker object.
        serial_worker: SerialWorker
            Serial thread worker object.
        ctrl_layer: VisualLayer
            VisualLayer object that contain the openGL canvas.
        settings: SettingsHandler
            Handler object that allows the access to all the settings.
        style_manager: StyleManager, optional
            Draws the icons in the colours of the theme.
        """
        super(UiControlTab, self).__init__()
        self.ui = ui
        self.controlWo = control_worker
        self.serialWo = serial_worker
        self.ctrl_layer = ctrl_layer
        self.app_settings = settings.app_settings
        self.gcf_settings = settings.gcf_settings
        self.machine_settings = settings.machine_settings
        self.style_manager = style_manager

        self.holding_status = False
        self.job_running = False  # a G-code file or a tool change is being sent to the machine
        self.rejected_line_prompt = None
        self.serial_connection_status = False
        self.serial_ports_name_ls = []
        self.serial_ports_baudrate_ls = []
        self.ui_serial_send_s.connect(self.controlWo.execute_gcode_cmd)
        self.ui_serial_open_s.connect(self.serialWo.open_port)
        self.ui_serial_close_s.connect(self.serialWo.close_port)
        self.controlWo.reset_controller_status_s.connect(self.controlWo.reset_dro_status_updated)
        self.controlWo.update_status_s.connect(self.update_status)
        self.controlWo.touched_probe_s.connect(self.touched_probe)
        self.controlWo.update_probe_s.connect(self.update_probe)
        self.controlWo.send_abl_s.connect(self.controlWo.cmd_auto_bed_levelling)
        self.controlWo.update_bbox_s.connect(self.update_bbox)
        self.controlWo.update_console_text_s.connect(self.update_console_text)
        self.controlWo.update_file_progress_s.connect(self.update_progress_bar)

        self.send_gcode_s.connect(self.controlWo.send_gcode_file)
        self.stop_gcode_s.connect(self.controlWo.stop_gcode_file)
        self.pause_resume_gcode_s.connect(self.controlWo.pause_resume)
        self.resume_rejected_line_s.connect(self.controlWo.resume_after_rejected_line)
        self.controlWo.line_rejected_s.connect(self.show_rejected_line_prompt)

        # From Controller Manager to Serial Manager
        self.controlWo.gcode_vectorized_s.connect(self.enable_gcode_cb)
        self.controlWo.serial_send_s.connect(self.serialWo.send)
        self.controlWo.serial_tx_available_s.connect(self.serialWo.send_from_queue)

        # From Serial Manager to UI Manager
        self.serialWo.get_port_list_s.connect(self.get_ports_and_bauds)
        self.serialWo.open_port_s.connect(self.act_on_connection)
        self.serialWo.close_for_error_s.connect(self.close_for_error)
        self.serialWo.update_console_text_s.connect(self.update_console_text)

        # From Serial Manager to Control Manager
        self.serialWo.rx_queue_not_empty_s.connect(self.controlWo.parse_rx_queue)

        self.ui.open_gcode_tb.clicked.connect(self.open_gcode_files)

        combobox_ss = (
            "QComboBox::drop-down {border-width: 0px;} QComboBox::down-arrow {image: url(noimg); border-width: 0px;}"
        )
        self.ui.send_cb.setStyleSheet(combobox_ss)
        self.enable_connection_elements(connected=False)

        # Set x and y bbox step initial values.
        self.ui.x_num_step_sb.setValue(self.machine_settings.x_bbox_step)
        self.ui.y_num_step_sb.setValue(self.machine_settings.y_bbox_step)

        self.ui.refresh_pb.clicked.connect(self.handle_refresh_button)
        self.ui.connect_pb.clicked.connect(self.handle_connect_button)
        self.ui.clear_terminal_pb.clicked.connect(self.handle_clear_terminal)
        self.ui.send_pb.clicked.connect(self.send_input)
        self.ui.send_cb.key_event_cb.connect(self.send_input)
        self.ui.soft_reset_tb.clicked.connect(self.handle_soft_reset)
        self.ui.unlock_tb.clicked.connect(self.handle_unlock)
        self.ui.homing_tb.clicked.connect(self.handle_homing)
        self.ui.tool_change_tb.clicked.connect(self.handle_tool_change_start)
        self.ui.zero_xy_pb.clicked.connect(self.handle_xy_0)
        self.ui.zero_x_pb.clicked.connect(self.handle_x_0)
        self.ui.zero_y_pb.clicked.connect(self.handle_y_0)
        self.ui.zero_z_pb.clicked.connect(self.handle_z_0)
        self.ui.center_tb.clicked.connect(self.handle_center_jog)
        self.ui.x_minus_pb.clicked.connect(self.handle_x_minus)
        self.ui.x_plus_pb.clicked.connect(self.handle_x_plus)
        self.ui.y_minus_pb.clicked.connect(self.handle_y_minus)
        self.ui.y_plus_pb.clicked.connect(self.handle_y_plus)
        self.ui.x_plus_y_plus_pb.clicked.connect(self.handle_xy_plus)
        self.ui.x_plus_y_minus_pb.clicked.connect(self.handle_x_plus_y_minus)
        self.ui.x_minus_y_minus_pb.clicked.connect(self.handle_xy_minus)
        self.ui.x_minus_y_plus_pb.clicked.connect(self.handle_x_minus_y_plus)
        self.ui.z_minus_pb.clicked.connect(self.handle_z_minus)
        self.ui.z_plus_pb.clicked.connect(self.handle_z_plus)

        self.ui.center_tb_2.clicked.connect(self.handle_center_jog)
        self.ui.x_minus_pb_2.clicked.connect(self.handle_x_minus)
        self.ui.x_plus_pb_2.clicked.connect(self.handle_x_plus)
        self.ui.y_minus_pb_2.clicked.connect(self.handle_y_minus)
        self.ui.y_plus_pb_2.clicked.connect(self.handle_y_plus)
        self.ui.x_plus_y_plus_pb_2.clicked.connect(self.handle_xy_plus)
        self.ui.x_plus_y_minus_pb_2.clicked.connect(self.handle_x_plus_y_minus)
        self.ui.x_minus_y_minus_pb_2.clicked.connect(self.handle_xy_minus)
        self.ui.x_minus_y_plus_pb_2.clicked.connect(self.handle_x_minus_y_plus)
        self.ui.z_minus_pb_2.clicked.connect(self.handle_z_minus)
        self.ui.z_plus_pb_2.clicked.connect(self.handle_z_plus)

        self.ui.xy_plus_1_pb.clicked.connect(lambda: self.handle_xy_plus_1(self.ui.xy_step_val_dsb))
        self.ui.xy_minus_1_pb.clicked.connect(lambda: self.handle_xy_minus_1(self.ui.xy_step_val_dsb))
        self.ui.xy_div_10_pb.clicked.connect(lambda: self.handle_xy_div_10(self.ui.xy_step_val_dsb))
        self.ui.xy_mul_10_pb.clicked.connect(lambda: self.handle_xy_mul_10(self.ui.xy_step_val_dsb))
        self.ui.z_plus_1_pb.clicked.connect(lambda: self.handle_z_plus_1(self.ui.z_step_val_dsb))
        self.ui.z_minus_1_pb.clicked.connect(lambda: self.handle_z_minus_1(self.ui.z_step_val_dsb))
        self.ui.z_div_10_pb.clicked.connect(lambda: self.handle_z_div_10(self.ui.z_step_val_dsb))
        self.ui.z_mul_10_pb.clicked.connect(lambda: self.handle_z_mul_10(self.ui.z_step_val_dsb))

        self.ui.xy_plus_1_pb_2.clicked.connect(lambda: self.handle_xy_plus_1(self.ui.xy_step_val_dsb_2))
        self.ui.xy_minus_1_pb_2.clicked.connect(lambda: self.handle_xy_minus_1(self.ui.xy_step_val_dsb_2))
        self.ui.xy_div_10_pb_2.clicked.connect(lambda: self.handle_xy_div_10(self.ui.xy_step_val_dsb_2))
        self.ui.xy_mul_10_pb_2.clicked.connect(lambda: self.handle_xy_mul_10(self.ui.xy_step_val_dsb_2))
        self.ui.z_plus_1_pb_2.clicked.connect(lambda: self.handle_z_plus_1(self.ui.z_step_val_dsb_2))
        self.ui.z_minus_1_pb_2.clicked.connect(lambda: self.handle_z_minus_1(self.ui.z_step_val_dsb_2))
        self.ui.z_div_10_pb_2.clicked.connect(lambda: self.handle_z_div_10(self.ui.z_step_val_dsb_2))
        self.ui.z_mul_10_pb_2.clicked.connect(lambda: self.handle_z_mul_10(self.ui.z_step_val_dsb_2))

        self.ui.probe_pb.clicked.connect(self.handle_probe_cmd)
        self.ui.ABL_pb.clicked.connect(self.handle_auto_bed_levelling)
        self.ui.abl_active_chb.stateChanged.connect(
            lambda: self.controlWo.set_abl_active(self.ui.abl_active_chb.isChecked())
        )
        self.ui.get_bbox_pb.clicked.connect(self.controlWo.get_boundary_box)
        self.ui.x_min_dsb.valueChanged.connect(self.update_bbox_x_steps)
        self.ui.x_max_dsb.valueChanged.connect(self.update_bbox_x_steps)
        self.ui.x_num_step_sb.valueChanged.connect(self.update_bbox_x_num_steps)
        self.ui.y_min_dsb.valueChanged.connect(self.update_bbox_y_steps)
        self.ui.y_max_dsb.valueChanged.connect(self.update_bbox_y_steps)
        self.ui.y_num_step_sb.valueChanged.connect(self.update_bbox_y_num_steps)

        self.enable_control_jog_elements(False)
        self.ui.soft_reset_tb.setEnabled(False)
        self.ui.unlock_tb.setEnabled(False)
        self.ui.homing_tb.setEnabled(False)
        self.ui.play_tb.setEnabled(False)
        self.ui.pause_resume_tb.setEnabled(False)
        self.ui.stop_tb.setEnabled(False)
        self.ui.tool_change_tb.setEnabled(False)

        self.ui.ABL_pb.setEnabled(False)
        self.ui.abl_active_chb.setEnabled(False)
        self.ui.get_bbox_pb.setEnabled(False)

        # todo: place the column behavior settings somewhere else
        self.ui.gcode_tw.setColumnWidth(0, 200)
        self.ui.gcode_tw.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.ui.gcode_tw.setColumnWidth(1, 100)
        self.ui.gcode_tw.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        # To Select Rows by clicking column 0 (filename) only, not column 1 (radio button)
        self.ui.gcode_tw.setSelectionMode(QAbstractItemView.NoSelection)
        self.ui.gcode_tw.cellClicked.connect(self._handle_table_cell_click)

        self.ui.upload_temp_tb.clicked.connect(self.update_temporary_gcode_files)
        self.ui.remove_gcode_tb.clicked.connect(self.remove_gcode_files)
        self.remove_gcode_s.connect(self.controlWo.remove_gcode)

        self.gcode_rb_group = QButtonGroup()
        self.gcode_rb_group.setExclusive(True)

        self.controller_connected_s.connect(lambda connected: self.controlWo.on_controller_connection(connected))
        self.ui.play_tb.clicked.connect(self.play_send_file)
        self.ui.stop_tb.clicked.connect(self.stop_send_file)
        self.ui.pause_resume_tb.clicked.connect(self.pause_resume)
        self.controlWo.stop_send_s.connect(self.stop_send_file)
        self.controlWo.stop_done_s.connect(self.end_stop)

        self.precalc_gcode_s.connect(self.controlWo.vectorize_new_gcode_file)
        self.select_gcode_s.connect(self.controlWo.select_active_gcode)
        self.controlWo.update_gcode_s.connect(self.visualize_gcode)

        self.ui_send_cmd_s.connect(self.controlWo.execute_user_interface_cmd)

        self.init_overrides()
        self.override_s.connect(self.controlWo.set_override)

        self.init_xy_jog_step_value()
        self.init_z_jog_step_value()

        self.init_serial_port_cb()

        self.ui.z_min_dsb.setValue(self.machine_settings.probe_z_min)
        self.ui.z_max_dsb.setValue(self.machine_settings.probe_z_max)
        self.ui.z_min_dsb.valueChanged.connect(self.handle_z_min_changed)
        self.ui.z_max_dsb.valueChanged.connect(self.handle_z_max_changed)

        self.ui.progress_bar.setRange(0.0, 100.0)

    def enable_control_jog_elements(self, enable_flag=True):
        """
        Enable or disable ui elements of the control jog and related.

        Parameters
        ----------
        enable_flag enable ui elements if true
        """
        self.ui.x_minus_y_plus_pb.setEnabled(enable_flag)
        self.ui.x_plus_y_minus_pb.setEnabled(enable_flag)
        self.ui.x_minus_y_minus_pb.setEnabled(enable_flag)
        self.ui.x_plus_y_plus_pb.setEnabled(enable_flag)
        self.ui.x_minus_pb.setEnabled(enable_flag)
        self.ui.x_plus_pb.setEnabled(enable_flag)
        self.ui.y_minus_pb.setEnabled(enable_flag)
        self.ui.y_plus_pb.setEnabled(enable_flag)
        self.ui.center_tb.setEnabled(enable_flag)
        self.ui.z_plus_pb.setEnabled(enable_flag)
        self.ui.z_minus_pb.setEnabled(enable_flag)
        self.ui.probe_pb.setEnabled(enable_flag)
        self.ui.zero_x_pb.setEnabled(enable_flag)
        self.ui.zero_y_pb.setEnabled(enable_flag)
        self.ui.zero_z_pb.setEnabled(enable_flag)
        self.ui.zero_xy_pb.setEnabled(enable_flag)

    def _confirm(self, title: str, text: str, details: str = "", accept_label: str = "OK") -> bool:
        """Ask the user to confirm an action on the machine; Cancel is the default answer."""
        prompt = QMessageBox(self.ui.stop_tb.window())
        prompt.setIcon(QMessageBox.Question)
        prompt.setWindowTitle(title)
        prompt.setText(text)
        if details:
            prompt.setInformativeText(details)
        accept_button = prompt.addButton(accept_label, QMessageBox.AcceptRole)
        cancel_button = prompt.addButton("Cancel", QMessageBox.RejectRole)
        prompt.setDefaultButton(cancel_button)
        prompt.setEscapeButton(cancel_button)
        prompt.exec()
        return prompt.clickedButton() is accept_button

    def _work_position_text(self) -> str:
        """The work position shown in the Sender tab, as one line."""
        return "X {}  Y {}  Z {}".format(self.ui.wpos_x_l.text(), self.ui.wpos_y_l.text(), self.ui.wpos_z_l.text())

    def _job_area_text(self, gcode_path: str) -> Optional[str]:
        """The area covered by a G-code file, one axis per line, or None when it is not known."""
        bbox = self.controlWo.get_gcode_bbox(gcode_path)
        if bbox is None:
            return None
        return "\n".join(
            "{} from {:.3f} to {:.3f}".format(axis, bbox[i], bbox[i + 3]) for i, axis in enumerate(("X", "Y", "Z"))
        )

    def _machine_is_idle(self) -> bool:
        return self.ui.status_l.text().lower().startswith("idle")

    def enable_connection_elements(self, connected: bool) -> None:
        """Let the user choose the port while disconnected, and send commands while connected.

        While connected the port stays in view, greyed out, and the baud rate and Refresh are hidden.
        """
        self.ui.serial_ports_cb.setEnabled(not connected)
        self.ui.serial_baud_cb.setVisible(not connected)
        self.ui.refresh_pb.setVisible(not connected)
        self.ui.send_cb.setEnabled(connected)
        self.ui.send_pb.setEnabled(connected)

    def deselect_all_gcode_row(self):
        """Clear all selections"""
        self.ui.gcode_tw.clearSelection()

    def select_gcode_row(self, index):
        """Toggle row selection - deselect only the clicked row if selected, or select it if not"""
        selected_rows = [idx.row() for idx in self.ui.gcode_tw.selectionModel().selectedRows()]
        selectionModel = self.ui.gcode_tw.selectionModel()
        if index in selected_rows:
            # Deselect only this row, keep others selected
            selectionModel.select(
                self.ui.gcode_tw.model().index(index, 0), QItemSelectionModel.Deselect | QItemSelectionModel.Rows
            )
        else:
            self.ui.gcode_tw.selectRow(index)

    def _handle_table_cell_click(self, row, column):
        """Only select row when clicking column 0 (filename), ignore column 1 (radio button)"""
        if column == 0:
            # Enable selection mode temporarily to select the row
            self.ui.gcode_tw.setSelectionMode(QAbstractItemView.MultiSelection)
            self.ui.gcode_tw.setSelectionBehavior(QAbstractItemView.SelectRows)
            self.select_gcode_row(row)
            self.ui.gcode_tw.setSelectionMode(QAbstractItemView.NoSelection)

    def init_xy_jog_step_value(self):
        """Initialize XY step and value ui fields."""
        self.ui.xy_step_cb.setCurrentIndex(self.machine_settings.xy_step_idx)
        self.ui.xy_step_cb_2.setCurrentIndex(self.machine_settings.xy_step_idx)
        self.xy_update_step()
        self.xy_update_step_2()
        self.ui.xy_step_val_dsb.setValue(self.machine_settings.xy_step_value)
        self.ui.xy_step_cb.currentTextChanged.connect(self.xy_update_step)
        self.ui.xy_step_val_dsb.valueChanged.connect(lambda: self.xy_update_value(self.ui.xy_step_val_dsb))

        self.ui.xy_step_val_dsb_2.setValue(self.machine_settings.xy_step_value)
        self.ui.xy_step_cb_2.currentTextChanged.connect(self.xy_update_step_2)
        self.ui.xy_step_val_dsb_2.valueChanged.connect(lambda: self.xy_update_value(self.ui.xy_step_val_dsb_2))

    def init_z_jog_step_value(self):
        """Initialize Z step and value ui fields."""
        self.ui.z_step_cb.setCurrentIndex(self.machine_settings.z_step_idx)
        self.ui.z_step_cb_2.setCurrentIndex(self.machine_settings.z_step_idx)
        self.z_update_step()
        self.z_update_step_2()
        self.ui.z_step_val_dsb.setValue(self.machine_settings.z_step_value)
        self.ui.z_step_val_dsb_2.setValue(self.machine_settings.z_step_value)
        self.ui.z_step_cb.currentTextChanged.connect(self.z_update_step)
        self.ui.z_step_cb_2.currentTextChanged.connect(self.z_update_step_2)
        self.ui.z_step_val_dsb.valueChanged.connect(lambda: self.z_update_value(self.ui.z_step_val_dsb))
        self.ui.z_step_val_dsb_2.valueChanged.connect(lambda: self.z_update_value(self.ui.z_step_val_dsb_2))

    def init_serial_port_cb(self):
        """Initialize the serial ports' ui elements and pass the serial settings to the serial worker."""
        self.apply_simulator_settings(self.app_settings.grbl_simulator_enabled, self.app_settings.grbl_simulator_speed)
        self.apply_serial_error_thresholds(
            self.app_settings.serial_error_warning_threshold, self.app_settings.serial_error_critical_threshold
        )

    @Slot(bool, float)
    def apply_simulator_settings(self, enabled: bool, speed: float) -> None:
        """Pass the GRBL simulator settings to the serial worker and refresh the port list."""
        self.serialWo.set_simulator_s.emit(enabled, speed)
        self.handle_refresh_button()

    @Slot(int, int)
    def apply_serial_error_thresholds(self, warning: int, critical: int) -> None:
        """Pass the limits of consecutive serial errors to the serial worker."""
        self.serialWo.set_error_thresholds_s.emit(warning, critical)

    @Slot(Od)
    def update_status(self, status_od):
        status_text = status_od["state"]
        if "pins" in status_od.keys():
            status_text += "\n" + status_od["pins"]
        self.ui.status_l.setText(status_text)
        self.update_status_colors(status_od["state"])
        self.update_status_buttons(status_od["state"])
        self.ui.mpos_x_l.setText("{:.3f}".format(status_od["mpos"][0]))
        self.ui.mpos_y_l.setText("{:.3f}".format(status_od["mpos"][1]))
        self.ui.mpos_z_l.setText("{:.3f}".format(status_od["mpos"][2]))
        self.ui.wpos_x_l.setText("{:.3f}".format(status_od["wpos"][0]))
        self.ui.wpos_y_l.setText("{:.3f}".format(status_od["wpos"][1]))
        self.ui.wpos_z_l.setText("{:.3f}".format(status_od["wpos"][2]))

        self.ui.mpos_x_l_2.setText("{:.3f}".format(status_od["mpos"][0]))
        self.ui.mpos_y_l_2.setText("{:.3f}".format(status_od["mpos"][1]))
        self.ui.mpos_z_l_2.setText("{:.3f}".format(status_od["mpos"][2]))
        self.ui.wpos_x_l_2.setText("{:.3f}".format(status_od["wpos"][0]))
        self.ui.wpos_y_l_2.setText("{:.3f}".format(status_od["wpos"][1]))
        self.ui.wpos_z_l_2.setText("{:.3f}".format(status_od["wpos"][2]))

        self.ctrl_layer.update_pointer(coords=status_od["wpos"])
        self.update_override_readout(status_od)

    def init_overrides(self) -> None:
        """Connect the override sliders and text fields; a change is sent once it has settled."""
        self.override_pending: Dict[str, Tuple[int, float]] = {}
        self.override_timers: Dict[str, QTimer] = {}
        for kind in self.OVERRIDE_KINDS:
            timer = QTimer(self)
            timer.setSingleShot(True)
            timer.setInterval(self.OVERRIDE_SEND_DELAY_MS)
            timer.timeout.connect(lambda k=kind: self._send_override(k))
            self.override_timers[kind] = timer
            slider = self._override_slider(kind)
            if kind != "rapid":
                spin_box = self._override_spin_box(kind)
                slider.valueChanged.connect(spin_box.setValue)
                spin_box.valueChanged.connect(slider.setValue)
            slider.valueChanged.connect(lambda _value, k=kind: self._override_edited(k))
        self.ui.rapid_ov_sl.valueChanged.connect(
            lambda index: self.ui.rapid_ov_l.setText(f"{self.RAPID_VALUES[index]}%")
        )
        self.enable_override_elements(False)
        self.clear_override_readout()

    def _override_slider(self, kind: str):
        return getattr(self.ui, kind + "_ov_sl")

    def _override_spin_box(self, kind: str):
        return getattr(self.ui, kind + "_ov_sb")

    def _override_value(self, kind: str) -> int:
        if kind == "rapid":
            return self.RAPID_VALUES[self.ui.rapid_ov_sl.value()]
        return self._override_spin_box(kind).value()

    def _override_edited(self, kind: str) -> None:
        self.override_timers[kind].start()

    def _send_override(self, kind: str) -> None:
        value = self._override_value(kind)
        self.override_pending[kind] = (value, time.monotonic())
        self.override_s.emit(kind, value)

    def _show_override(self, kind: str, value: int) -> None:
        """Show ``value`` without sending it back to the machine."""
        slider = self._override_slider(kind)
        if kind == "rapid":
            if value not in self.RAPID_VALUES:
                return
            slider.blockSignals(True)
            slider.setValue(self.RAPID_VALUES.index(value))
            slider.blockSignals(False)
            self.ui.rapid_ov_l.setText(f"{value}%")
            return
        spin_box = self._override_spin_box(kind)
        for widget in (slider, spin_box):
            widget.blockSignals(True)
            widget.setValue(value)
            widget.blockSignals(False)

    def _follow_override_report(self, kind: str, reported: int) -> None:
        """Move the slider to the value of the machine, unless the user is changing it."""
        if self.override_timers[kind].isActive() or self._override_slider(kind).isSliderDown():
            return
        if kind != "rapid" and self._override_spin_box(kind).hasFocus():
            return
        pending = self.override_pending.get(kind)
        if pending is not None:
            target, sent_at = pending
            if reported != target and time.monotonic() - sent_at < self.OVERRIDE_PENDING_S:
                return
            del self.override_pending[kind]
        self._show_override(kind, reported)

    def enable_override_elements(self, enable_flag: bool = True) -> None:
        """Enable or disable the override controls, which stay usable during a job."""
        for kind in self.OVERRIDE_KINDS:
            self._override_slider(kind).setEnabled(enable_flag)
            if kind != "rapid":
                self._override_spin_box(kind).setEnabled(enable_flag)

    def clear_override_readout(self) -> None:
        for kind in self.OVERRIDE_KINDS:
            self.override_timers[kind].stop()
            self._show_override(kind, 100)
        self.override_pending.clear()
        self.ui.cur_feed_l.setText("F " + self.NO_VALUE)
        self.ui.cur_spindle_l.setText("S " + self.NO_VALUE)

    def update_override_readout(self, status_od: Od) -> None:
        """Show the current feed rate, spindle speed and overrides of the last status reports."""
        for kind in self.OVERRIDE_KINDS:
            key = self.OVERRIDE_REPORT_KEYS[kind]
            if key in status_od:
                self._follow_override_report(kind, status_od[key])
        if "curfeed" in status_od:
            self.ui.cur_feed_l.setText(f"F {status_od['curfeed']:.0f}")
        if "curspindle" in status_od:
            self.ui.cur_spindle_l.setText(f"S {status_od['curspindle']:.0f}")

    def update_status_buttons(self, status):
        sta = status.lower()
        enabled = False
        holding = False
        if "alarm" in sta:
            pass
        elif "run" in sta:
            enabled = True
        elif "jog" in sta:
            enabled = True
        elif "idle" in sta:
            enabled = True
        elif "hold" in sta:
            enabled = True
            holding = True
        elif "not connected" in sta:
            pass

        if holding:
            if not self.holding_status:
                self.holding_status = True
                self._set_pause_resume_icon("play-and-pause-button")
        else:
            if self.holding_status:
                self.holding_status = False
                self._set_pause_resume_icon("pause-multimedia-big-gross-symbol-lines")

        self.ui.pause_resume_tb.setEnabled(enabled)

    def _set_pause_resume_icon(self, name: str) -> None:
        """Show the icon ``name`` on the pause/resume button, in the colours of the theme."""
        if self.style_manager is not None:
            self.style_manager.set_themed_icon(self.ui.pause_resume_tb, name)
        else:
            self.ui.pause_resume_tb.setIcon(QIcon(f":/resources/resources/icons/{name}.svg"))
        self.ui.pause_resume_tb.setToolButtonStyle(Qt.ToolButtonIconOnly)

    def update_status_colors(self, status):
        sta = status.lower()
        bkg_c = "gray"
        txt_c = "white"
        if "alarm" in sta:
            bkg_c = "red"
            txt_c = "white"
        elif "run" in sta:
            bkg_c = "green"
            txt_c = "white"
        elif "jog" in sta:
            bkg_c = "blue"
            txt_c = "white"
        elif "idle" in sta:
            bkg_c = "yellow"
            txt_c = "black"
        elif "not connected" in sta:
            self.ui.status_l.setStyleSheet("")  # the colours of the theme
            return

        self.ui.status_l.setStyleSheet("QLabel { background-color : " + bkg_c + "; color : " + txt_c + "; }")

    def element_not_in_table(self, element):
        """
        Search if there is an element in the gcode table.

        Parameters
        ----------
        element: str
            gcode path string.

        Returns
        -------
        bool
                True if element is not in table, False if element is in table.
        """
        num_rows = self.ui.gcode_tw.rowCount()
        for row in range(0, num_rows):
            if element == self.ui.gcode_tw.cellWidget(row, 0).toolTip():
                return False
        return True

    def element_in_table(self, element):
        """
        Search if there is an element in the gcode table.

        Parameters
        ----------
        element: str
            gcode path string.

        Returns
        -------
        bool
                True if element is not in table, False if element is in table.
        """
        num_rows = self.ui.gcode_tw.rowCount()
        for row in range(0, num_rows):
            tool_t = self.ui.gcode_tw.cellWidget(row, 0).toolTip()
            if element == tool_t:
                return row
        return -1

    def open_gcode_files(self):
        load_gcode = QFileDialog.getOpenFileNames(
            None,
            "Load G-Code File(s)",  # todo: add other file extensions?
            self.app_settings.gcode_last_dir,
            "G-Code Files (*.gcode *.nc)" + ";;All files (*.*)",
        )
        logger.debug(load_gcode)
        gcode_actual_l = []
        load_gcode_paths = []

        # Actual gcode list paths are re-calculated here.
        num_rows = self.ui.gcode_tw.rowCount()
        for row in range(0, num_rows):
            gcode_actual_l.append(self.ui.gcode_tw.cellWidget(row, 0).toolTip())

        for elem in load_gcode[0]:
            norm_elem = os.path.normpath(elem)
            if norm_elem not in gcode_actual_l:  # Avoid re-loading the same gcode.
                load_gcode_paths.append(norm_elem)

        if load_gcode_paths:
            self.app_settings.gcode_last_dir = os.path.dirname(load_gcode_paths[0])  # update setting
            self._open_gcode_file(load_gcode_paths)

    def _open_gcode_file(self, load_gcode_paths):
        if load_gcode_paths:
            for elem_not_norm in load_gcode_paths:
                elem = os.path.normpath(elem_not_norm)
                elem_row = self.element_in_table(elem)
                if elem_row < 0:
                    num_rows = self.ui.gcode_tw.rowCount()
                    self.ui.gcode_tw.insertRow(num_rows)
                    # The total path is just in the ToolTip while the name shown is only the name
                    new_la = QLabel(os.path.basename(elem))
                    new_la.setToolTip(elem)
                    self.ui.gcode_tw.setCellWidget(num_rows, 0, new_la)
                    column = 1
                    row = num_rows
                    new_rb = QRadioButton()
                    new_rb.setStyleSheet(StyleManager.set_radio_btn_style_sheet())
                    new_rb.setEnabled(False)
                    self.gcode_rb_group.addButton(new_rb)
                    self.ui.gcode_tw.setCellWidget(row, column, new_rb)
                    index = QPersistentModelIndex(self.ui.gcode_tw.model().index(row, column))
                    new_rb.toggled.connect(lambda *args, index=index: self.gcode_item_selected(index))
                else:
                    if self.ui.gcode_tw.cellWidget(elem_row, 1).isChecked():
                        tag, ov = self.controlWo.get_gcode_data(elem)
                        self.visualize_gcode(tag, ov, visible=True, redraw=True)

                self.precalc_gcode_s.emit(elem)

    @Slot(str)
    def enable_gcode_cb(self, gcode_path):
        row = self.element_in_table(gcode_path)
        if row >= 0:
            self.ui.gcode_tw.cellWidget(row, 1).setEnabled(True)

    @Slot(int)
    def gcode_item_selected(self, index):
        if index.isValid():
            row = index.row()
            gcode_path = self.ui.gcode_tw.cellWidget(row, 0).toolTip()
            if self.ui.gcode_tw.cellWidget(row, 1).isChecked():
                # read the tooltip
                logger.debug(gcode_path)
                self.select_gcode_s.emit(gcode_path)
                self.ui.ABL_pb.setEnabled(True)
                self.ui.abl_active_chb.setEnabled(True)
                self.ui.get_bbox_pb.setEnabled(True)
                if self.serial_connection_status:
                    self.ui.play_tb.setEnabled(True)
            else:
                tag, ov = self.controlWo.get_gcode_data(gcode_path)
                self.visualize_gcode(tag, ov, visible=False)

    def update_temporary_gcode_files(self):
        temp_dir = self.gcf_settings.gcode_folder
        gcode_l = []
        gcode_actual_l = []

        num_rows = self.ui.gcode_tw.rowCount()
        for row in range(0, num_rows):
            gcode_actual_l.append(self.ui.gcode_tw.cellWidget(row, 0).toolTip())

        for file in os.listdir(temp_dir):
            if file.endswith(".gcode") or file.endswith(".nc"):
                new_elem = os.path.join(temp_dir, file)
                if new_elem not in gcode_actual_l:
                    gcode_l.append(new_elem)

        if gcode_l:
            self._open_gcode_file(gcode_l)

    def remove_gcode_files(self):
        rows = set([x.row() for x in self.ui.gcode_tw.selectedIndexes()])
        for row in sorted(rows, reverse=True):
            gcode_path = self.ui.gcode_tw.cellWidget(row, 0).toolTip()
            tag, _ = self.controlWo.get_gcode_data(gcode_path)
            self.remove_gcode_s.emit(gcode_path)
            self.ctrl_layer.remove_gcode(tag)
            self.ui.gcode_tw.removeRow(row)

    def visualize_gcode(self, tag, ov, visible=True, redraw=False):
        if tag not in list(self.ctrl_layer.get_paths_tag()):
            self.ctrl_layer.add_gcode(tag, ov)
        elif redraw:
            self.ctrl_layer.remove_gcode(tag)
            self.ctrl_layer.add_gcode(tag, ov)

        self.ctrl_layer.set_gcode_visible(tag, visible)

    def get_selected_file(self):
        num_rows = self.ui.gcode_tw.rowCount()
        checked_row = -1
        for row in range(0, num_rows):
            if self.ui.gcode_tw.cellWidget(row, 1).isChecked() and checked_row < 0:
                checked_row = row
        return checked_row

    def disable_during_send(self):
        self.job_running = True
        self.ui.play_tb.setEnabled(False)
        self.ui.stop_tb.setEnabled(True)
        self.ui.unlock_tb.setEnabled(False)
        self.ui.homing_tb.setEnabled(False)
        self.ui.tool_change_tb.setEnabled(False)
        self.enable_gcode_rb(False)

    def enable_after_send(self):
        self.job_running = False
        self.ui.stop_tb.setEnabled(False)
        self.ui.unlock_tb.setEnabled(self.serial_connection_status)
        self.ui.homing_tb.setEnabled(self.serial_connection_status)
        self.ui.tool_change_tb.setEnabled(self.serial_connection_status)
        checked_row = self.get_selected_file()
        if self.serial_connection_status and checked_row >= 0:
            self.ui.play_tb.setEnabled(True)

    def play_send_file(self):
        if self.serial_connection_status:
            checked_row = self.get_selected_file()
            if checked_row >= 0:
                gcode_path = self.ui.gcode_tw.cellWidget(checked_row, 0).toolTip()
                if not self._confirm_play(gcode_path):
                    return
                self.send_gcode_s.emit(gcode_path)
                self.disable_during_send()

    def _confirm_play(self, gcode_path: str) -> bool:
        """Show what is about to be sent and where, and ask to start, unless the setting turns the question off."""
        if not self.app_settings.confirm_play:
            return True
        area = self._job_area_text(gcode_path)
        details = "Coordinates of the job, from the work zero [mm]:\n{}\n\n".format(area) if area else ""
        details += "Current work position [mm]:\n{}\n\n".format(self._work_position_text())
        details += "Check the work zero, the tool and the spindle before starting.\n\n" + self.TURN_OFF_NOTE
        return self._confirm("Start the job", "Send {}?".format(os.path.basename(gcode_path)), details, "Start")

    def stop_send_file(self):
        """Stop the job; the controls of a job stay as they are until the machine has been reset (``end_stop``)."""
        self.close_rejected_line_prompt()
        self.stop_gcode_s.emit()

    @Slot()
    def end_stop(self) -> None:
        """Enable the controls again once a stopped job has ended, so a new job cannot meet a delayed reset."""
        self.enable_gcode_rb(True)
        self.enable_after_send()

    def pause_resume(self):
        self.pause_resume_gcode_s.emit()

    @Slot(str, str, int)
    def show_rejected_line_prompt(self, error: str, line: str, number: int) -> None:
        """Ask the user how to go on with a job on hold for a rejected line, ``number`` in the G-code file."""
        self.close_rejected_line_prompt()
        prompt = QMessageBox(self.ui.stop_tb.window())
        prompt.setIcon(QMessageBox.Warning)
        prompt.setWindowTitle("Line rejected by the machine")
        prompt.setText(f"The machine rejected line {number} ({error}):\n\n{line}")
        prompt.setInformativeText(
            "The machine is on hold and the spindle is stopped.\n\n"
            "Resume: restart the spindle and, after a few seconds, go on WITHOUT this line. "
            "The machine moves straight to the next point.\n\n"
            "Stop: end the job."
        )
        prompt.addButton("Resume", QMessageBox.AcceptRole)
        stop_button = prompt.addButton("Stop", QMessageBox.RejectRole)
        prompt.setDefaultButton(stop_button)
        prompt.setEscapeButton(stop_button)
        prompt.setWindowModality(Qt.WindowModal)
        prompt.buttonClicked.connect(self._on_rejected_line_prompt_clicked)
        self.rejected_line_prompt = prompt
        prompt.open()

    def _on_rejected_line_prompt_clicked(self, button) -> None:
        resume = self.rejected_line_prompt.buttonRole(button) == QMessageBox.AcceptRole
        self.close_rejected_line_prompt()
        if resume:
            self.resume_rejected_line_s.emit()
        else:
            self.stop_send_file()

    def close_rejected_line_prompt(self) -> None:
        if self.rejected_line_prompt is not None:
            self.rejected_line_prompt.hide()
            self.rejected_line_prompt.deleteLater()
            self.rejected_line_prompt = None

    def enable_gcode_rb(self, enabling):
        num_rows = self.ui.gcode_tw.rowCount()
        for row in range(0, num_rows):
            self.ui.gcode_tw.cellWidget(row, 1).setEnabled(enabling)

    def is_gcode_rb_selected(self):
        num_rows = self.ui.gcode_tw.rowCount()
        for row in range(0, num_rows):
            if self.ui.gcode_tw.cellWidget(row, 1).isChecked():
                return True
        return False

    @Slot()
    def touched_probe(self):
        self.ui.probe_led_la.set_led_color("green")

    @Slot(list)
    def update_probe(self, probe_l):
        self.ui.probe_led_la.set_led_color("grey")

    @Slot(str)
    def update_console_text(self, new_text):
        pruned_text = new_text.strip()
        self.ui.serial_te.append(pruned_text)

    def send_input(self):
        """Send input to the serial port."""
        ct_cb = self.ui.send_cb.currentText()

        if not ct_cb == "":
            if self.ui.send_cb.count() == 0:
                self.ui.send_cb.addItem(ct_cb)
            else:
                self.ui.send_cb.setItemText(self.ui.send_cb.count() - 1, ct_cb)

            self.ui.send_cb.addItem("")
            self.ui.send_cb.setCurrentIndex(self.ui.send_cb.count() - 1)

            self.ui_serial_send_s.emit(ct_cb + "\n")

    @Slot(list, list)
    def get_ports_and_bauds(self, port_names, baudrates):
        self.serial_ports_name_ls = port_names
        self.serial_ports_baudrate_ls = baudrates
        current_port = self.ui.serial_ports_cb.currentText()
        current_baud = self.ui.serial_baud_cb.currentText()
        if self.serial_ports_name_ls:
            logger.debug("Available ports: " + str(self.serial_ports_name_ls))
            self.ui.serial_ports_cb.clear()
            self.ui.serial_ports_cb.addItems(self.serial_ports_name_ls)
            self.ui.serial_baud_cb.clear()
            self.ui.serial_baud_cb.addItems([str(baud) for baud in baudrates])
        else:
            logger.info("No serial ports available.")
            self.ui.serial_te.append("No serial ports available.")
            self.ui.serial_ports_cb.clear()
            self.ui.serial_baud_cb.clear()

        idx_last_serial = self.ui.serial_ports_cb.findText(current_port) if current_port else -1
        idx_last_baud = self.ui.serial_baud_cb.findText(current_baud) if current_baud else -1
        if idx_last_serial != -1:
            self.ui.serial_ports_cb.setCurrentIndex(idx_last_serial)
        else:
            lsp = self.app_settings.last_serial_port
            idx_last_serial = self.ui.serial_ports_cb.findText(lsp)
            if idx_last_serial != -1:
                self.ui.serial_ports_cb.setCurrentIndex(idx_last_serial)

        if idx_last_baud != -1:
            self.ui.serial_baud_cb.setCurrentIndex(idx_last_baud)
        else:
            idx_default_baud = self.ui.serial_baud_cb.findText(str(self.app_settings.last_serial_baud))
            if idx_default_baud != -1:
                self.ui.serial_baud_cb.setCurrentIndex(idx_default_baud)

    def handle_refresh_button(self):
        """Get list of serial ports available."""
        self.serialWo.refresh_port_list_s.emit()

    def handle_connect_button(self):
        """Connect/Disconnect button opens/closes the selected serial port and
        creates the serial worker thread. If the thread was
        already created previously and paused, it revives it."""
        if not self.serial_connection_status:
            port = self.ui.serial_ports_cb.currentText()
            baud = self.ui.serial_baud_cb.currentText()
            if not port or not baud.isdigit():
                self.ui.serial_te.append("No serial port selected: connect the machine and press Refresh.")
                return
            self.ui_serial_open_s.emit(port, int(baud))
        elif not self.job_running or self._confirm_disconnection():
            self.disconnect_machine()

    def _confirm_disconnection(self) -> bool:
        """Ask before a disconnection that ends the running job."""
        return self._confirm(
            "Disconnect",
            "A job is running. Disconnect and end it?",
            "The job cannot be resumed. Disconnecting does not stop the machine: it may finish the moves it has "
            "already received, and the spindle may stay on.\n\nTo stop the machine, press Cancel and then Stop.",
            "Disconnect",
        )

    def disconnect_machine(self) -> None:
        """Close the port; the connection may already be lost, also while the user was being asked."""
        if self.serial_connection_status:
            self.ui_serial_close_s.emit()
            self.act_on_disconnection()

    @Slot()
    def close_for_error(self) -> None:
        """Disconnect after too many serial errors; never connect, even if the signal arrives late."""
        self.disconnect_machine()

    @Slot(bool)
    def act_on_connection(self, connection_status):
        if connection_status:
            self.serial_connection_status = True
            self.controlWo.reset_controller_status_s.emit()
            self.ui.connect_pb.setText("Disconnect")
            self.enable_connection_elements(connected=True)
            self.ui.soft_reset_tb.setEnabled(True)
            self.ui.unlock_tb.setEnabled(True)
            self.ui.homing_tb.setEnabled(True)
            self.ui.tool_change_tb.setEnabled(True)
            if self.is_gcode_rb_selected():
                self.ui.play_tb.setEnabled(True)
            self.enable_control_jog_elements(True)
            self.enable_override_elements(True)
            self.controller_connected_s.emit(True)
            self.ctrl_layer.create_pointer(coords=(0, 0, 0))
            self.ui.get_tool_probe_pb.setEnabled(True)
            self.ui.probe_led_la.set_led_color("grey")
            self.ui.get_tool_change_pb.setEnabled(True)

    def act_on_disconnection(self):
        self.close_rejected_line_prompt()
        self.controlWo.reset_controller_status_s.emit()
        self.serial_connection_status = False
        self.job_running = False
        self.enable_gcode_rb(True)
        self.ui.connect_pb.setText("Connect")
        self.enable_connection_elements(connected=False)
        self.ui.status_l.setText("Not Connected")
        self.update_status_colors("Not Connected")
        self.ui.soft_reset_tb.setEnabled(False)
        self.ui.unlock_tb.setEnabled(False)
        self.ui.homing_tb.setEnabled(False)
        self.ui.play_tb.setEnabled(False)
        self.ui.stop_tb.setEnabled(False)
        self.ui.pause_resume_tb.setEnabled(False)
        self.ui.tool_change_tb.setEnabled(False)
        self.enable_control_jog_elements(False)
        self.enable_override_elements(False)
        self.clear_override_readout()
        self.controller_connected_s.emit(False)
        self.ctrl_layer.remove_pointer()
        self.ui.get_tool_probe_pb.setEnabled(False)
        self.ui.probe_led_la.set_led_color("grey")
        self.ui.get_tool_change_pb.setEnabled(False)

    def handle_clear_terminal(self):
        self.ui.serial_te.clear()

    def hide_show_console(self):
        if self.ui.actionHide_Show_Console.isChecked():
            self.ui.logging_plain_te.show()
        else:
            self.ui.logging_plain_te.hide()

    def handle_tool_change_start(self):
        if not self._confirm_tool_change():
            return
        logger.debug("Tool change")
        self.controlWo.send_tool_change_s.emit()
        self.disable_during_send()

    def _confirm_tool_change(self) -> bool:
        """Ask before a tool change; a machine not homed since the connection is always asked, with a warning."""
        if self.machine_settings.tool_change_homing_warning and not self.controlWo.homed:
            return self._confirm(
                "Tool change",
                "The machine has not been homed since the connection. Start the tool change anyway?",
                "The tool change moves to absolute machine positions, which are only right after a homing cycle.\n\n"
                + self.HOMING_WARNING_NOTE,
                "Start anyway",
            )
        if not self.app_settings.confirm_tool_change:
            return True
        return self._confirm(
            "Tool change",
            "Start a tool change?",
            "The machine moves to the tool change position.\n\n" + self.TURN_OFF_NOTE,
            "Start",
        )

    def handle_soft_reset(self):
        """Reset the controller; confirmed only at rest, since a reset is also the way to abort a move."""
        if self._machine_is_idle() and not self.job_running:
            if not self._confirm("Soft reset", "Reset the controller?", "", "Reset"):
                return
        logger.info("Soft Reset Command")
        self.ui_send_cmd_s.emit("soft_reset", (None, None, None))

    def handle_unlock(self):
        logger.debug("Unlock Command")
        self.ui_send_cmd_s.emit("unlock", (None, None, None))

    def handle_homing(self):
        if self.app_settings.confirm_homing and not self._confirm(
            "Homing", "Home the machine?", "The axes move to their limit switches.\n\n" + self.TURN_OFF_NOTE, "Home"
        ):
            return
        logger.debug("Homing Command")
        self.ui_send_cmd_s.emit("homing", (None, None, None))

    def _confirm_zero(self, axes: str) -> bool:
        """Ask before moving the work zero of ``axes``, unless the setting turns the question off."""
        if not self.app_settings.confirm_zero:
            return True
        details = "Current work position [mm]:\n{}\n\n{}".format(self._work_position_text(), self.TURN_OFF_NOTE)
        return self._confirm(
            "Set work zero", "Set the work zero of {} at the current position?".format(axes), details, "Set zero"
        )

    def handle_xy_0(self):
        if not self._confirm_zero("X and Y"):
            return
        logger.debug("XY = 0")
        self.ui_send_cmd_s.emit("set_wps", (0.0, 0.0, None))

    def handle_x_0(self):
        if not self._confirm_zero("X"):
            return
        logger.debug("X = 0")
        self.ui_send_cmd_s.emit("set_wps", (0.0, None, None))

    def handle_y_0(self):
        if not self._confirm_zero("Y"):
            return
        logger.debug("Y = 0")
        self.ui_send_cmd_s.emit("set_wps", (None, 0.0, None))

    def handle_z_0(self):
        if not self._confirm_zero("Z"):
            return
        logger.debug("Z = 0")
        self.ui_send_cmd_s.emit("set_wps", (None, None, 0.0))

    def handle_center_jog(self):
        logger.debug("Go to XY working 0")
        self.ui_send_cmd_s.emit("goto", (0.0, 0.0, None))

    def z_update_step(self):
        current_index = self.ui.z_step_cb.currentIndex()
        self.machine_settings.z_step_idx = current_index
        new_step_str = self.ui.z_step_cb.currentText()
        new_step_fl = float(new_step_str)  # try-except for the cast? No, because cb is not editable, up to now.
        self.ui.z_step_val_dsb.setSingleStep(new_step_fl)
        self.ui.z_plus_1_pb.setText("+" + new_step_str)
        self.ui.z_minus_1_pb.setText("-" + new_step_str)

        self.ui.z_step_cb_2.setCurrentIndex(current_index)  # This shall trigger the update of the other dro control

    def z_update_step_2(self):
        current_index = self.ui.z_step_cb_2.currentIndex()
        self.machine_settings.z_step_idx = current_index
        new_step_str = self.ui.z_step_cb_2.currentText()
        new_step_fl = float(new_step_str)  # try-except for the cast? No, because cb is not editable, up to now.

        self.ui.z_step_val_dsb_2.setSingleStep(new_step_fl)
        self.ui.z_plus_1_pb_2.setText("+" + new_step_str)
        self.ui.z_minus_1_pb_2.setText("-" + new_step_str)

        self.ui.z_step_cb.setCurrentIndex(current_index)  # This shall trigger the update of the other dro control

    @Slot(float)
    def z_update_value(self, dsb):
        """Update current value of Z STEP in the machine settings."""
        self.machine_settings.z_step_value = dsb.value()
        self.update_all_z_dsb_value(dsb.value())

    def handle_x_minus(self):
        logger.debug("X_minus Command")
        x_min_val = -self.ui.xy_step_val_dsb.value()
        self.ui_send_cmd_s.emit("jog", (x_min_val, None, None))

    def handle_x_plus(self):
        logger.debug("X_plus Command")
        x_plus_val = self.ui.xy_step_val_dsb.value()
        self.ui_send_cmd_s.emit("jog", (x_plus_val, None, None))

    def handle_y_minus(self):
        logger.debug("Y_minus Command")
        y_min_val = -self.ui.xy_step_val_dsb.value()
        self.ui_send_cmd_s.emit("jog", (None, y_min_val, None))

    def handle_y_plus(self):
        logger.debug("Y_plus Command")
        y_plus_val = self.ui.xy_step_val_dsb.value()
        self.ui_send_cmd_s.emit("jog", (None, y_plus_val, None))

    def handle_xy_plus(self):
        logger.debug("XY_plus Command")
        xy_plus_val = self.ui.xy_step_val_dsb.value()
        self.ui_send_cmd_s.emit("jog", (xy_plus_val, xy_plus_val, None))

    def handle_x_plus_y_minus(self):
        logger.debug("X_plus_Y_minus Command")
        x_p_y_m_val = self.ui.xy_step_val_dsb.value()
        self.ui_send_cmd_s.emit("jog", (x_p_y_m_val, -x_p_y_m_val, None))

    def handle_xy_minus(self):
        logger.debug("XY_minus Command")
        xy_minus_val = -self.ui.xy_step_val_dsb.value()
        self.ui_send_cmd_s.emit("jog", (xy_minus_val, xy_minus_val, None))

    def handle_x_minus_y_plus(self):
        logger.debug("X_minus_y_plus Command")
        x_m_y_p_val = self.ui.xy_step_val_dsb.value()
        self.ui_send_cmd_s.emit("jog", (-x_m_y_p_val, x_m_y_p_val, None))

    def handle_z_minus(self):
        logger.debug("Z_minus Command")
        z_minus_val = self.ui.z_step_val_dsb.value()
        self.ui_send_cmd_s.emit("jog", (None, None, -z_minus_val))

    def handle_z_plus(self):
        logger.debug("Z_plus Command")
        z_plus_val = self.ui.z_step_val_dsb.value()
        self.ui_send_cmd_s.emit("jog", (None, None, z_plus_val))

    def xy_update_step(self):
        current_index = self.ui.xy_step_cb.currentIndex()
        self.machine_settings.xy_step_idx = current_index
        new_step_str = self.ui.xy_step_cb.currentText()
        new_step_fl = float(new_step_str)  # try-except for the cast? No, because cb is not editable, up to now.
        self.ui.xy_step_val_dsb.setSingleStep(new_step_fl)
        self.ui.xy_plus_1_pb.setText("+" + new_step_str)
        self.ui.xy_minus_1_pb.setText("-" + new_step_str)

        self.ui.xy_step_cb_2.setCurrentIndex(current_index)  # This shall trigger the update of the other dro control

    def xy_update_step_2(self):
        current_index = self.ui.xy_step_cb_2.currentIndex()
        self.machine_settings.xy_step_idx = current_index
        new_step_str = self.ui.xy_step_cb_2.currentText()
        new_step_fl = float(new_step_str)  # try-except for the cast? No, because cb is not editable, up to now.

        self.ui.xy_step_val_dsb_2.setSingleStep(new_step_fl)
        self.ui.xy_plus_1_pb_2.setText("+" + new_step_str)
        self.ui.xy_minus_1_pb_2.setText("-" + new_step_str)

        self.ui.xy_step_cb.setCurrentIndex(current_index)  # This shall trigger the update of the other dro control

    def xy_update_value(self, dsb):
        """Update current value of XY STEP in the machine settings."""
        self.machine_settings.xy_step_value = dsb.value()
        self.update_all_xy_dsb_value(dsb.value())

    def update_all_xy_dsb_value(self, new_xy_value):
        self.ui.xy_step_val_dsb.setValue(new_xy_value)
        self.ui.xy_step_val_dsb_2.setValue(new_xy_value)

    def handle_xy_plus_1(self, dsb):
        new_xy_value = round(dsb.value() + dsb.singleStep(), 2)
        if new_xy_value <= dsb.maximum():
            self.update_all_xy_dsb_value(new_xy_value)
        else:
            logger.warning(f"Cannot set value higher than maximum: {dsb.maximum()}")

    def handle_xy_minus_1(self, dsb):
        new_xy_value = round(dsb.value() - dsb.singleStep(), 2)
        if new_xy_value >= dsb.minimum():
            self.update_all_xy_dsb_value(new_xy_value)
        else:
            logger.warning(f"Cannot set value less than minimum: {dsb.minimum()}")

    def handle_xy_div_10(self, dsb):
        xy_value = dsb.value()
        new_xy_value = round(xy_value / 10.0, 2)
        if new_xy_value >= dsb.minimum():
            self.update_all_xy_dsb_value(new_xy_value)
        else:
            logger.warning(f"Cannot set value less than minimum: {dsb.minimum()}")

    def handle_xy_mul_10(self, dsb):
        xy_value = dsb.value()
        new_xy_value = round(xy_value * 10.0, 2)
        if new_xy_value <= dsb.maximum():
            self.update_all_xy_dsb_value(new_xy_value)
        else:
            logger.warning(f"Cannot set value higher than maximum: {dsb.maximum()}")

    def update_all_z_dsb_value(self, new_z_value):
        self.ui.z_step_val_dsb.setValue(new_z_value)
        self.ui.z_step_val_dsb_2.setValue(new_z_value)

    def handle_z_plus_1(self, dsb):
        new_z_value = round(dsb.value() + dsb.singleStep(), 2)
        if new_z_value <= dsb.maximum():
            self.update_all_z_dsb_value(new_z_value)
        else:
            logger.warning(f"Cannot set value higher than maximum: {dsb.maximum()}")

    def handle_z_minus_1(self, dsb):
        new_z_value = round(dsb.value() - dsb.singleStep(), 2)
        if new_z_value >= dsb.minimum():
            self.update_all_z_dsb_value(new_z_value)
        else:
            logger.warning(f"Cannot set value less than minimum: {dsb.minimum()}")

    def handle_z_div_10(self, dsb):
        new_z_value = round(dsb.value() / 10.0, 2)
        if new_z_value >= dsb.minimum():
            self.update_all_z_dsb_value(new_z_value)
        else:
            logger.warning(f"Cannot set value less than minimum: {dsb.minimum()}")

    def handle_z_mul_10(self, dsb):
        new_z_value = round(dsb.value() * 10.0, 2)
        if new_z_value <= dsb.maximum():
            self.update_all_z_dsb_value(new_z_value)
        else:
            logger.warning(f"Cannot set value higher than maximum: {dsb.maximum()}")

    def handle_z_min_changed(self):
        self.machine_settings.probe_z_min = self.ui.z_min_dsb.value()

    def handle_z_max_changed(self):
        self.machine_settings.probe_z_max = self.ui.z_max_dsb.value()

    def handle_probe_cmd(self):
        logger.debug("Probe Command")
        self.ui.probe_led_la.set_led_color("yellow")
        probe_z_min = self.ui.z_min_dsb.value()
        self.controlWo.cmd_probe(probe_z_min)

    def handle_auto_bed_levelling(self):
        logger.debug("Auto Bed Levelling Command")
        bbox_t, steps_t = self.get_abl_inputs()
        self.controlWo.send_abl_s.emit(bbox_t, steps_t)

    @Slot(float, str)
    def update_progress_bar(self, prog_percentage, elapsed_time):
        logger.debug(f"Progress: {prog_percentage:.2f}%, Elapsed: {elapsed_time}")
        prog_text = self.ui.progress_bar.text()
        prog_text_split = prog_text.split("-")
        prog_value = float(prog_text.split("%")[0].strip())
        if len(prog_text_split) < 2:
            prog_time = "00:00:00"
        else:
            prog_time = prog_text.split("-")[1].strip()
        if prog_percentage < 0:
            self.ui.progress_bar.setFormat(f"{prog_value:.2f}% - {elapsed_time}")
        elif elapsed_time == "":
            self.ui.progress_bar.setFormat(f"{prog_percentage:.2f}% - {prog_time}")
            self.ui.progress_bar.setValue(prog_percentage)

    @Slot()
    def update_bbox_x_num_steps(self):
        self.machine_settings.x_bbox_step = self.ui.x_num_step_sb.value()
        self.update_bbox_x_steps()

    @Slot()
    def update_bbox_x_steps(self):
        x_steps = abs(self.ui.x_max_dsb.value() - self.ui.x_min_dsb.value()) / self.ui.x_num_step_sb.value()
        self.ui.x_step_dsb.setValue(x_steps)

    @Slot()
    def update_bbox_y_num_steps(self):
        self.machine_settings.y_bbox_step = self.ui.y_num_step_sb.value()
        self.update_bbox_y_steps()

    @Slot()
    def update_bbox_y_steps(self):
        y_steps = abs(self.ui.y_max_dsb.value() - self.ui.y_min_dsb.value()) / self.ui.y_num_step_sb.value()
        self.ui.y_step_dsb.setValue(y_steps)

    def update_bbox_steps(self):
        self.update_bbox_x_steps()
        self.update_bbox_y_steps()

    @Slot(tuple)
    def update_bbox(self, bbox_t):
        logger.debug(bbox_t)
        self.ui.x_min_dsb.setValue(bbox_t[0])
        self.ui.y_min_dsb.setValue(bbox_t[1])
        self.ui.x_max_dsb.setValue(bbox_t[3])
        self.ui.y_max_dsb.setValue(bbox_t[4])
        self.update_bbox_steps()

    def get_abl_inputs(self):
        bbox_t = (
            self.ui.x_min_dsb.value(),
            self.ui.y_min_dsb.value(),
            self.ui.z_min_dsb.value(),
            self.ui.x_max_dsb.value(),
            self.ui.y_max_dsb.value(),
            self.ui.z_max_dsb.value(),
        )
        steps_t = (self.ui.x_num_step_sb.value(), self.ui.y_num_step_sb.value())
        return bbox_t, steps_t
