import logging
from collections import OrderedDict as Od

from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QColorDialog
from shape_core import MACROS

logger = logging.getLogger(__name__)


class UiSettingsPreferencesTab(QObject):
    """Class dedicated to UI <--> Settings interactions on Settings/Preferences Tab."""

    ask_status_report_s = Signal()
    load_gcoder_cfg_s = Signal()
    save_all_settings_s = Signal()
    grbl_simulator_settings_changed_s = Signal(bool, float)
    serial_error_thresholds_changed_s = Signal(int, int)

    LAYER_TAGS = ("top", "bottom", "profile", "drill", "nc_top", "nc_bottom")
    LAYER_COLORS_TITLE = "LAYER COLORS ({} THEME)"

    def __init__(self, ui, control_worker, settings):
        """
        Initialize ui elements of Settings/Preferences tab.

        Parameters
        ----------
        ui: Ui_MainWindow
            User interface object. Contains all user interface's children objects.
        control_worker: ControllerWorker
            Control thread worker object.
        settings: SettingsHandler
            Handler object that allows the access all the settings.
        """
        super(UiSettingsPreferencesTab, self).__init__()
        self.ui = ui
        self.control_wo = control_worker
        self.settings = settings
        self.app_settings = settings.app_settings
        self.jobs_settings = settings.jobs_settings
        self.machine_settings = settings.machine_settings

        self.get_tool_change_flag = False
        self.get_tool_probe_flag = False
        self.get_tool_camera_offset_flag = False
        self.settings_dirty = False
        self.dark_theme = True

        self.reset_tool_probe_initial_enables()

        self.ui.tool_change_mode_cb.addItems(list(MACROS["M6"].variants))

        self.ui.tool_probe_wm_pos_chb.clicked.connect(self.tool_probe_wm_pos_checked)
        self.ui.get_tool_probe_pb.clicked.connect(self.ask_tool_probe_position)
        self.ask_status_report_s.connect(self.control_wo.report_status_report)
        self.control_wo.report_status_report_s.connect(self.get_and_manage_status_report)
        self.ui.get_tool_change_pb.clicked.connect(self.ask_tool_change_position)
        self.load_gcoder_cfg_s.connect(self.control_wo.update_gerber_cfg)
        self.ui.save_settings_preferences_pb.clicked.connect(self.save_settings_preferences)
        self.ui.get_tool_camera_offset_pb.clicked.connect(self.ask_tool_camera_offset)

        self.ui_tool_probe_set_enabling(enable=False)
        self.ui_tool_change_set_enabling(enable=False)

        self.reset_probe_initial_settings()
        self.reset_tool_machine_initial_settings()
        self.reset_jobs_common_initial_settings()
        self.ui.tool_probe_x_mpos_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_probe_y_mpos_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_probe_z_mpos_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_probe_x_wpos_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_probe_y_wpos_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_probe_z_wpos_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_change_x_mpos_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_change_y_mpos_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_change_z_mpos_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_probe_z_limit_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.hold_on_probe_chb.clicked.connect(self.set_focus_lost)
        self.ui.zeroing_after_probe_chb.clicked.connect(self.set_focus_lost)
        self.ui.tool_change_mode_cb.currentIndexChanged.connect(self.tool_change_mode_changed)
        self.ui.tool_setter_x_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_setter_y_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_setter_wpos_chb.clicked.connect(self.set_focus_lost)
        self.ui.safe_z_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_probe_backoff_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.spindle_stop_dwell_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.spindle_restart_delay_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.tool_change_homing_warning_chb.clicked.connect(self.set_focus_lost)
        self.ui.feedrate_xy_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.feedrate_z_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.feedrate_probe_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.x_mirror_rb.clicked.connect(self.set_focus_lost)
        self.ui.y_mirror_rb.clicked.connect(self.set_focus_lost)
        self.ui.alignment_drill_diameter_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.x_tool_camera_offset_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.y_tool_camera_offset_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.camera_rotation_dsb.valueChanged.connect(self.set_focus_lost)
        self.ui.flip_cam_h_chb.clicked.connect(self.set_focus_lost)
        self.ui.flip_cam_v_chb.clicked.connect(self.set_focus_lost)
        self.ui.restore_settings_preferences_pb.clicked.connect(self.restore_initial_settings)

        self.reset_application_settings()
        self.reset_serial_error_thresholds()
        self.reset_grbl_simulator_settings()
        self.ui.grbl_simulator_chb.clicked.connect(self.grbl_simulator_checked)
        self.ui.grbl_simulator_speed_dsb.valueChanged.connect(self.set_focus_lost)
        self.reset_confirmation_settings()
        for name in self.app_settings.CONFIRMATIONS:
            getattr(self.ui, name + "_chb").clicked.connect(self.set_focus_lost)
        self.ui.top_layer_color_pb.clicked.connect(lambda: self.layer_color_choice("top"))
        self.ui.bottom_layer_color_pb.clicked.connect(lambda: self.layer_color_choice("bottom"))
        self.ui.profile_layer_color_pb.clicked.connect(lambda: self.layer_color_choice("profile"))
        self.ui.drill_layer_color_pb.clicked.connect(lambda: self.layer_color_choice("drill"))
        self.ui.nc_top_layer_color_pb.clicked.connect(lambda: self.layer_color_choice("nc_top"))
        self.ui.nc_bottom_layer_color_pb.clicked.connect(lambda: self.layer_color_choice("nc_bottom"))

        self.ui.serial_error_warning_threshold_sb.valueChanged.connect(
            lambda: self.set_serial_error_thresholds(
                self.ui.serial_error_warning_threshold_sb.value(), self.ui.serial_error_critical_threshold_sb.value()
            )
        )
        self.ui.serial_error_critical_threshold_sb.valueChanged.connect(
            lambda: self.set_serial_error_thresholds(
                self.ui.serial_error_warning_threshold_sb.value(), self.ui.serial_error_critical_threshold_sb.value()
            )
        )

    def reset_application_settings(self):
        """Resets ui elements values according to application settings."""
        # Colours being edited, per theme (True: dark), until they are saved
        self.pending_layer_colors = {
            True: dict(self.app_settings.layer_color),
            False: dict(self.app_settings.layer_color_light),
        }
        self._show_layer_colors()

    def _show_layer_colors(self) -> None:
        """Show the colours of the current theme in the swatches, and the theme in the section title."""
        colors = self.pending_layer_colors[self.dark_theme]
        for tag in self.LAYER_TAGS:
            getattr(self.ui, f"{tag}_layer_color_la").setStyleSheet(f"background-color: {colors[tag]}")
        self.ui.layer_colors_section_la.setText(self.LAYER_COLORS_TITLE.format("DARK" if self.dark_theme else "LIGHT"))

    def set_dark_theme(self, dark: bool) -> None:
        """Show and edit the layer colours of the dark theme, or of the light one."""
        self.dark_theme = dark
        self._show_layer_colors()

    def reset_serial_error_thresholds(self):
        """Reset serial error threshold UI elements according to application settings."""
        self.ui.serial_error_warning_threshold_sb.setValue(self.app_settings.serial_error_warning_threshold)
        self.ui.serial_error_critical_threshold_sb.setValue(self.app_settings.serial_error_critical_threshold)

    def reset_grbl_simulator_settings(self) -> None:
        """Reset the GRBL simulator UI elements according to application settings."""
        self.ui.grbl_simulator_chb.setChecked(self.app_settings.grbl_simulator_enabled)
        self.ui.grbl_simulator_speed_dsb.setValue(self.app_settings.grbl_simulator_speed)
        self.ui.grbl_simulator_speed_dsb.setEnabled(self.app_settings.grbl_simulator_enabled)

    def reset_confirmation_settings(self) -> None:
        """Reset the confirmation UI elements according to application settings."""
        for name in self.app_settings.CONFIRMATIONS:
            getattr(self.ui, name + "_chb").setChecked(getattr(self.app_settings, name))

    def grbl_simulator_checked(self) -> None:
        """Enable the simulator speed only when the simulator is listed."""
        self.ui.grbl_simulator_speed_dsb.setEnabled(self.ui.grbl_simulator_chb.isChecked())
        self.set_focus_lost()

    def reset_jobs_common_initial_settings(self):
        """Reset status of common jobs settings."""
        mirror_axis = self.jobs_settings.jobs_settings_od["common"]["mirroring_axis"]
        if mirror_axis.lower() == "x":
            self.ui.x_mirror_rb.setChecked(True)
        elif mirror_axis.lower() == "y":
            self.ui.y_mirror_rb.setChecked(True)

    def reset_tool_probe_initial_enables(self):
        """Reset status of tool probe checkbox checked (or not) and wpos/mpos fields enabled or disabled."""
        self.ui.tool_probe_wm_pos_chb.setChecked(self.machine_settings.tool_probe_rel_flag)
        self.enable_disable_tool_probe_wpos_mpos(self.machine_settings.tool_probe_rel_flag)

    def reset_probe_initial_settings(self):
        """Initialize or re-initialize ui value from initial probe machine settings."""
        self.ui.hold_on_probe_chb.setChecked(self.machine_settings.hold_on_probe_flag)
        self.ui.zeroing_after_probe_chb.setChecked(self.machine_settings.zeroing_after_probe_flag)

    def reset_tool_machine_initial_settings(self):
        """Initialize or re-initialize ui value from initial machine settings."""
        self.ui.tool_probe_x_mpos_dsb.setValue(self.machine_settings.tool_probe_offset_x_mpos)
        self.ui.tool_probe_y_mpos_dsb.setValue(self.machine_settings.tool_probe_offset_y_mpos)
        self.ui.tool_probe_z_mpos_dsb.setValue(self.machine_settings.tool_probe_offset_z_mpos)
        self.ui.tool_probe_x_wpos_dsb.setValue(self.machine_settings.tool_probe_offset_x_wpos)
        self.ui.tool_probe_y_wpos_dsb.setValue(self.machine_settings.tool_probe_offset_y_wpos)
        self.ui.tool_probe_z_wpos_dsb.setValue(self.machine_settings.tool_probe_offset_z_wpos)

        self.ui.tool_change_x_mpos_dsb.setValue(self.machine_settings.tool_change_offset_x_mpos)
        self.ui.tool_change_y_mpos_dsb.setValue(self.machine_settings.tool_change_offset_y_mpos)
        self.ui.tool_change_z_mpos_dsb.setValue(self.machine_settings.tool_change_offset_z_mpos)

        self.ui.tool_probe_z_limit_dsb.setValue(self.machine_settings.tool_probe_z_limit)

        self.reset_tool_change_procedure_settings()

        self.ui.feedrate_xy_dsb.setValue(self.machine_settings.feedrate_xy)
        self.ui.feedrate_z_dsb.setValue(self.machine_settings.feedrate_z)
        self.ui.feedrate_probe_dsb.setValue(self.machine_settings.feedrate_probe)

        self.ui.alignment_drill_diameter_dsb.setValue(self.machine_settings.alignment_drill_diameter)
        self.ui.x_tool_camera_offset_dsb.setValue(self.machine_settings.tool_camera_offset_x)
        self.ui.y_tool_camera_offset_dsb.setValue(self.machine_settings.tool_camera_offset_y)
        self.ui.camera_rotation_dsb.setValue(self.app_settings.camera_rotation_angle)
        self.ui.flip_cam_h_chb.setChecked(self.app_settings.camera_flip_h)
        self.ui.flip_cam_v_chb.setChecked(self.app_settings.camera_flip_v)

    def reset_tool_change_procedure_settings(self):
        """Initialize or re-initialize ui value from initial tool change procedure settings."""
        self.ui.tool_change_mode_cb.setCurrentText(self.machine_settings.tool_change_mode)
        self.ui.tool_setter_x_dsb.setValue(self.machine_settings.tool_setter_x)
        self.ui.tool_setter_y_dsb.setValue(self.machine_settings.tool_setter_y)
        self.ui.tool_setter_wpos_chb.setChecked(self.machine_settings.tool_setter_rel_flag)
        self.ui.safe_z_dsb.setValue(self.machine_settings.safe_z)
        self.ui.tool_probe_backoff_dsb.setValue(self.machine_settings.tool_probe_backoff)
        self.ui.spindle_stop_dwell_dsb.setValue(self.machine_settings.spindle_stop_dwell)
        self.ui.spindle_restart_delay_dsb.setValue(self.machine_settings.spindle_restart_delay)
        self.ui.tool_change_homing_warning_chb.setChecked(self.machine_settings.tool_change_homing_warning)
        self.ui_tool_setter_set_enabling(self.ui.tool_change_mode_cb.currentText() == "setter")

    def restore_initial_settings(self):
        """Restore initial settings in ui fields."""
        self.reset_application_settings()
        self.reset_serial_error_thresholds()
        self.reset_grbl_simulator_settings()
        self.reset_confirmation_settings()
        self.reset_jobs_common_initial_settings()
        self.reset_probe_initial_settings()
        self.reset_tool_machine_initial_settings()
        self.reset_tool_probe_initial_enables()
        self.reset_focus_lost()
        self.ui.status_bar.showMessage("Settings/Preferences restored.")

    def ui_tool_probe_set_enabling(self, enable=False):
        """Enable or disable tool probe get button."""
        self.ui.get_tool_probe_pb.setEnabled(enable)

    def ui_tool_change_set_enabling(self, enable=False):
        """Enable or disable tool change get button."""
        self.ui.get_tool_change_pb.setEnabled(enable)

    def ui_tool_setter_set_enabling(self, enable=False):
        """Enable or disable tool setter fields."""
        self.ui.tool_setter_x_dsb.setEnabled(enable)
        self.ui.tool_setter_y_dsb.setEnabled(enable)
        self.ui.tool_setter_wpos_chb.setEnabled(enable)

    @Slot()
    def tool_change_mode_changed(self):
        """Enable the tool setter fields only when the setter procedure is selected."""
        self.ui_tool_setter_set_enabling(self.ui.tool_change_mode_cb.currentText() == "setter")
        self.set_focus_lost()

    @Slot()
    def tool_probe_wm_pos_checked(self):
        """Update tool probe field passing from relative to absolute position and vice-versa."""
        wpos_flag = self.ui.tool_probe_wm_pos_chb.isChecked()
        self.enable_disable_tool_probe_wpos_mpos(wpos_flag)
        self.set_focus_lost()

    def enable_disable_tool_probe_wpos_mpos(self, wpos_flag):
        """
        Enable/disable tool probe wpos ui fields or mpos ui fields.

        Parameters
        ----------
        wpos_flag

        Returns
        -------

        """
        if wpos_flag:
            self.ui.tool_probe_x_mpos_dsb.setEnabled(False)
            self.ui.tool_probe_y_mpos_dsb.setEnabled(False)
            self.ui.tool_probe_z_mpos_dsb.setEnabled(False)
            self.ui.tool_probe_x_wpos_dsb.setEnabled(True)
            self.ui.tool_probe_y_wpos_dsb.setEnabled(True)
            self.ui.tool_probe_z_wpos_dsb.setEnabled(True)
        else:
            self.ui.tool_probe_x_mpos_dsb.setEnabled(True)
            self.ui.tool_probe_y_mpos_dsb.setEnabled(True)
            self.ui.tool_probe_z_mpos_dsb.setEnabled(True)
            self.ui.tool_probe_x_wpos_dsb.setEnabled(False)
            self.ui.tool_probe_y_wpos_dsb.setEnabled(False)
            self.ui.tool_probe_z_wpos_dsb.setEnabled(False)

    def ask_status_report(self):
        """Emit a signal asking asynchronously the controller status report."""
        self.ask_status_report_s.emit()

    @Slot(Od)
    def get_and_manage_status_report(self, actual_status_report):
        """Asynchronously get status report and call function relative to function that asked for it."""
        if self.get_tool_probe_flag:
            self.get_tool_probe_flag = False
            self.get_tool_probe_position(actual_status_report)
        elif self.get_tool_change_flag:
            self.get_tool_change_flag = False
            self.get_tool_change_position(actual_status_report)
        elif self.get_tool_camera_offset_flag:
            self.get_tool_camera_offset_flag = False
            self.get_tool_camera_offset(actual_status_report)

    def ask_tool_probe_position(self):
        """Set get_tool_probe_flag at true and ask controller status report."""
        self.get_tool_probe_flag = True
        self.ask_status_report()

    def ask_tool_change_position(self):
        """Set get_tool_probe_flag at true and ask controller status report."""
        self.get_tool_change_flag = True
        self.ask_status_report()

    def ask_tool_camera_offset(self):
        """Set get_tool_camera_offset_flag at true and ask controller status report."""
        self.get_tool_camera_offset_flag = True
        self.ask_status_report()

    def get_tool_probe_position(self, actual_status_report):
        """Get tool offset mpos and wpos and update corresponding ui fields."""
        wpos_flag = self.ui.tool_probe_wm_pos_chb.isChecked()
        if wpos_flag:
            tool_probe_wpos = actual_status_report["wpos"]
            self.ui.tool_probe_x_wpos_dsb.setValue(tool_probe_wpos[0])
            self.ui.tool_probe_y_wpos_dsb.setValue(tool_probe_wpos[1])
            self.ui.tool_probe_z_wpos_dsb.setValue(tool_probe_wpos[2])
        else:
            tool_probe_mpos = actual_status_report["mpos"]
            self.ui.tool_probe_x_mpos_dsb.setValue(tool_probe_mpos[0])
            self.ui.tool_probe_y_mpos_dsb.setValue(tool_probe_mpos[1])
            self.ui.tool_probe_z_mpos_dsb.setValue(tool_probe_mpos[2])

    def get_tool_change_position(self, actual_status_report):
        """Get tool change mpos and wpos and update corresponding ui fields."""
        tool_change_mpos = actual_status_report["mpos"]
        self.ui.tool_change_x_mpos_dsb.setValue(tool_change_mpos[0])
        self.ui.tool_change_y_mpos_dsb.setValue(tool_change_mpos[1])
        self.ui.tool_change_z_mpos_dsb.setValue(tool_change_mpos[2])

        self.load_gcoder_cfg_s.emit()

    def get_tool_camera_offset(self, actual_status_report):
        tool_camera_offset_wpos = actual_status_report["wpos"]
        self.ui.x_tool_camera_offset_dsb.setValue(tool_camera_offset_wpos[0])
        self.ui.y_tool_camera_offset_dsb.setValue(tool_camera_offset_wpos[1])

    def save_settings_preferences(self):
        """Save settings preferences from UI to settings."""
        if self.ui.x_mirror_rb.isChecked():
            self.jobs_settings.jobs_settings_od["common"]["mirroring_axis"] = "x"
        elif self.ui.y_mirror_rb.isChecked():
            self.jobs_settings.jobs_settings_od["common"]["mirroring_axis"] = "y"

        self.machine_settings.tool_probe_rel_flag = self.ui.tool_probe_wm_pos_chb.isChecked()

        self.machine_settings.tool_probe_offset_x_mpos = self.ui.tool_probe_x_mpos_dsb.value()
        self.machine_settings.tool_probe_offset_y_mpos = self.ui.tool_probe_y_mpos_dsb.value()
        self.machine_settings.tool_probe_offset_z_mpos = self.ui.tool_probe_z_mpos_dsb.value()

        self.machine_settings.tool_probe_offset_x_wpos = self.ui.tool_probe_x_wpos_dsb.value()
        self.machine_settings.tool_probe_offset_y_wpos = self.ui.tool_probe_y_wpos_dsb.value()
        self.machine_settings.tool_probe_offset_z_wpos = self.ui.tool_probe_z_wpos_dsb.value()

        self.machine_settings.tool_change_offset_x_mpos = self.ui.tool_change_x_mpos_dsb.value()
        self.machine_settings.tool_change_offset_y_mpos = self.ui.tool_change_y_mpos_dsb.value()
        self.machine_settings.tool_change_offset_z_mpos = self.ui.tool_change_z_mpos_dsb.value()

        self.machine_settings.tool_probe_z_limit = self.ui.tool_probe_z_limit_dsb.value()
        self.machine_settings.hold_on_probe_flag = self.ui.hold_on_probe_chb.isChecked()
        self.machine_settings.zeroing_after_probe_flag = self.ui.zeroing_after_probe_chb.isChecked()

        self.machine_settings.tool_change_mode = self.ui.tool_change_mode_cb.currentText()
        self.machine_settings.tool_setter_x = self.ui.tool_setter_x_dsb.value()
        self.machine_settings.tool_setter_y = self.ui.tool_setter_y_dsb.value()
        self.machine_settings.tool_setter_rel_flag = self.ui.tool_setter_wpos_chb.isChecked()
        self.machine_settings.safe_z = self.ui.safe_z_dsb.value()
        self.machine_settings.tool_probe_backoff = self.ui.tool_probe_backoff_dsb.value()
        self.machine_settings.spindle_stop_dwell = self.ui.spindle_stop_dwell_dsb.value()
        self.machine_settings.spindle_restart_delay = self.ui.spindle_restart_delay_dsb.value()
        self.machine_settings.tool_change_homing_warning = self.ui.tool_change_homing_warning_chb.isChecked()

        self.machine_settings.feedrate_xy = self.ui.feedrate_xy_dsb.value()
        self.machine_settings.feedrate_z = self.ui.feedrate_z_dsb.value()
        self.machine_settings.feedrate_probe = self.ui.feedrate_probe_dsb.value()

        self.machine_settings.alignment_drill_diameter = self.ui.alignment_drill_diameter_dsb.value()
        self.machine_settings.tool_camera_offset_x = self.ui.x_tool_camera_offset_dsb.value()
        self.machine_settings.tool_camera_offset_y = self.ui.y_tool_camera_offset_dsb.value()

        self.app_settings.layer_color.update(self.pending_layer_colors[True])
        self.app_settings.layer_color_light.update(self.pending_layer_colors[False])

        self.save_serial_error_thresholds()
        self.save_grbl_simulator_settings()
        for name in self.app_settings.CONFIRMATIONS:
            setattr(self.app_settings, name, getattr(self.ui, name + "_chb").isChecked())

        # Save camera rotation and flip settings to app settings
        self.app_settings.camera_rotation_angle = self.ui.camera_rotation_dsb.value()
        self.app_settings.camera_flip_h = self.ui.flip_cam_h_chb.isChecked()
        self.app_settings.camera_flip_v = self.ui.flip_cam_v_chb.isChecked()

        self.load_gcoder_cfg_s.emit()
        # Emit a signal to write all settings
        self.save_all_settings_s.emit()
        self.ui.status_bar.showMessage("Settings/Preferences saved.")
        self.reset_focus_lost()

    def save_serial_error_thresholds(self) -> None:
        """Store the serial error thresholds and announce them when they change."""
        warning = self.ui.serial_error_warning_threshold_sb.value()
        critical = self.ui.serial_error_critical_threshold_sb.value()
        saved = (self.app_settings.serial_error_warning_threshold, self.app_settings.serial_error_critical_threshold)
        if (warning, critical) != saved:
            self.app_settings.serial_error_warning_threshold = warning
            self.app_settings.serial_error_critical_threshold = critical
            self.serial_error_thresholds_changed_s.emit(warning, critical)

    def save_grbl_simulator_settings(self) -> None:
        """Store the GRBL simulator settings and announce them when they change."""
        enabled = self.ui.grbl_simulator_chb.isChecked()
        speed = self.ui.grbl_simulator_speed_dsb.value()
        if (enabled, speed) != (self.app_settings.grbl_simulator_enabled, self.app_settings.grbl_simulator_speed):
            self.app_settings.grbl_simulator_enabled = enabled
            self.app_settings.grbl_simulator_speed = speed
            self.grbl_simulator_settings_changed_s.emit(enabled, speed)

    def set_focus_lost(self):
        """When a setting is changed but not saved the focus is lost. We signal it coloring pushbutton in red."""
        self.settings_dirty = True
        self.ui.save_settings_preferences_pb.setStyleSheet("background-color:red")
        self.ui.status_bar.showMessage("Settings/Preferences modified but still not saved.")

    def reset_focus_lost(self):
        """Reset lost focus to False, the changed settings have been saved or restored."""
        self.settings_dirty = False
        self.ui.save_settings_preferences_pb.setStyleSheet("")

    def has_unsaved_changes(self):
        """Return True if settings have been modified but not saved."""
        return self.settings_dirty

    def layer_color_choice(self, layer):
        """
        Choose a different color for the given layer.

        Parameters
        ----------
        layer: string
            Name of the layer for which the new color is chosen.

        """
        if layer not in self.LAYER_TAGS:
            return
        colors = self.pending_layer_colors[self.dark_theme]
        color = QColorDialog.getColor(initial=QColor(colors[layer]))
        if color.isValid():
            logger.debug("color " + str(color.name()))
            colors[layer] = color.name()
            getattr(self.ui, f"{layer}_layer_color_la").setStyleSheet(f"background-color: {color.name()}")
            self.set_focus_lost()

    def set_serial_error_thresholds(self, warning_threshold, critical_threshold):
        # Ensure both thresholds are at least 0
        if warning_threshold < 0:
            self.ui.serial_error_warning_threshold_sb.setValue(0)
            warning_threshold = 0
        if critical_threshold < 0:
            self.ui.serial_error_critical_threshold_sb.setValue(0)
            critical_threshold = 0
        # Ensure warning threshold is less than or equal to critical threshold
        if warning_threshold > critical_threshold:
            self.ui.serial_error_warning_threshold_sb.setValue(critical_threshold)
            warning_threshold = critical_threshold
        self.set_focus_lost()
