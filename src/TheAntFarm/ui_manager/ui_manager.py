import logging
from typing import Dict

from log_console_panel import LogConsolePanel
from PySide6.QtCore import QObject, Slot
from PySide6.QtGui import QActionGroup
from PySide6.QtWidgets import QMessageBox
from shape_core import VisualLayer

from .ui_about import UiAbout
from .ui_align_tab import UiAlignTab
from .ui_control_tab import UiControlTab
from .ui_create_job_tab_manager import UiCreateJobLayerTab
from .ui_settings_preferences import UiSettingsPreferencesTab
from .ui_view_load_layer_tab import UiViewLoadLayerTab

logger = logging.getLogger(__name__)


class UiManager(QObject):
    """Manage UI objects, signals and slots"""

    L_TAGS = ("top", "bottom", "profile", "drill", "nc_top", "nc_bottom")
    L_NAMES = ("TOP", "BOTTOM", "PROFILE", "DRILL", "NO COPPER TOP", "NO COPPER BOTTOM")

    def __init__(self, main_win, ui, control_worker, serial_worker, settings, style_manager=None):
        super(UiManager, self).__init__()
        self.main_win = main_win
        self.ui = ui
        self.controlWo = control_worker
        self.serialWo = serial_worker
        self.settings = settings
        self.style_manager = style_manager

        self._add_console_panel()
        self.hide_show_console()
        self.hide_show_preferences_tab()
        self._previous_main_tab_index = 0
        self._settings_switch_in_progress = False

        self.vis_layer = VisualLayer(self.ui.viewCanvasWidget)
        self.ctrl_layer = VisualLayer(self.ui.controlCanvasWidget)
        self.vis_align_layer = VisualLayer(self.ui.alignCanvasWidget, selectable=True)

        # UI Sub-Managers
        self.ui_load_layer_m = UiViewLoadLayerTab(
            main_win, control_worker, self.vis_layer, self.L_TAGS, self.L_NAMES, self.settings.app_settings
        )
        self.ui_create_job_m = UiCreateJobLayerTab(
            ui, control_worker, self.vis_layer, self.L_TAGS, self.L_NAMES, self.settings.jobs_settings
        )
        self.ui_control_tab_m = UiControlTab(
            ui, control_worker, serial_worker, self.ctrl_layer, self.settings, style_manager
        )
        self.ui_align_tab_m = UiAlignTab(
            main_win, control_worker, self.vis_align_layer, self.settings.app_settings, style_manager
        )
        self.ui_settings_tab_m = UiSettingsPreferencesTab(ui, control_worker, self.settings)
        self.ui_about_m = UiAbout(main_win, app_settings=self.settings.app_settings)

        self.ui.actionAbout.triggered.connect(self.ui_about_m.show_about_info)
        self.ui_settings_tab_m.save_all_settings_s.connect(self.save_all_settings)
        self.ui_settings_tab_m.grbl_simulator_settings_changed_s.connect(self.ui_control_tab_m.apply_simulator_settings)
        self.ui_settings_tab_m.serial_error_thresholds_changed_s.connect(
            self.ui_control_tab_m.apply_serial_error_thresholds
        )

        if self.style_manager:
            self._setup_themed_icons()

        self.apply_initial_window_settings(self.settings.app_settings)

    def apply_initial_window_settings(self, app_settings):
        """Apply initial window settings."""
        self.ui.prepare_widget.currentChanged.connect(self.from_load_to_create)
        self.ui.actionSave_Settings.triggered.connect(self.save_all_settings)
        self.make_log_action_mutually_exclusive()
        self.make_style_action_mutually_exclusive()
        self.apply_theme(app_settings.dark_theme)
        if app_settings.win_maximized:
            self.main_win.showMaximized()
        self.main_win.move(app_settings.pos)  # Restore position
        self.main_win.resize(app_settings.size)

        # Initialize tabs visibility according to the saved app settings.
        self.init_tabs_visibility_status()
        # Connect hide/show actions after the initial state has been set (to avoid re-triggering of events).
        self.ui.actionHide_Show_Align_Tab.triggered.connect(self.hide_show_align_tab)
        self.ui.actionSettings_Preferences.triggered.connect(self.hide_show_preferences_tab)

        self.ui.log_console_panel.restore(
            app_settings.console_detached, app_settings.console_height, app_settings.console_window_geometry
        )
        self._name_detach_action()
        self.main_win.ui.actionHide_Show_Console.setChecked(app_settings.console_visibility)
        self.hide_show_console()
        self._setup_console_zoom(app_settings)
        # Connect the hide show console action after the initial state has been set.
        self.ui.actionHide_Show_Console.triggered.connect(self.hide_show_console)
        self.main_win.ui.main_tab_widget.setCurrentIndex(app_settings.main_tab_index)
        self._previous_main_tab_index = app_settings.main_tab_index
        self.main_win.ui.ctrl_tab_widget.setCurrentIndex(app_settings.ctrl_tab_index)
        self.main_win.ui.settings_sub_tab.setCurrentIndex(app_settings.settings_tab_index)
        self.main_win.ui.jog_probe_tab_widget.setCurrentIndex(app_settings.jog_probe_tab_index)
        self.main_win.ui.main_tab_widget.currentChanged.connect(self._on_main_tab_changed)

    def save_all_settings(self):
        """Saves all settings in the configuration files."""
        all_settings_od = {"jobs_settings": self.ui_create_job_m.get_all_jobs_settings()}
        app_settings, panel = self.settings.app_settings, self.ui.log_console_panel
        app_settings.console_detached = panel.detached
        app_settings.console_height = panel.height
        app_settings.console_window_geometry = panel.window_geometry
        self.settings.write_all_settings(all_settings_od)

    def _on_main_tab_changed(self, new_index):
        """Prompt user to save unsaved settings when leaving the Settings/Preferences tab."""
        if self._settings_switch_in_progress:
            return

        settings_tab_idx = self.ui.main_tab_widget.indexOf(self.ui.settings_tab)
        settings_tab = self.ui_settings_tab_m

        if self._previous_main_tab_index == settings_tab_idx and settings_tab.has_unsaved_changes():
            msg = QMessageBox(self.main_win)
            msg.setWindowTitle("Unsaved Settings")
            msg.setText("You have unsaved changes in the Settings/Preferences tab.")
            msg.setInformativeText("Do you want to save your changes before leaving?")
            save_btn = msg.addButton("Save", QMessageBox.ActionRole)
            discard_btn = msg.addButton("Discard", QMessageBox.DestructiveRole)
            cancel_btn = msg.addButton("Cancel", QMessageBox.RejectRole)
            msg.setDefaultButton(cancel_btn)
            msg.exec()

            clicked = msg.clickedButton()
            if clicked == cancel_btn:
                self._settings_switch_in_progress = True
                self.ui.main_tab_widget.setCurrentIndex(self._previous_main_tab_index)
                self._settings_switch_in_progress = False
                return
            elif clicked == save_btn:
                settings_tab.save_settings_preferences()
            elif clicked == discard_btn:
                settings_tab.restore_initial_settings()

        self._previous_main_tab_index = new_index

    def from_load_to_create(self):
        """Do all actions needed to pass from layer loading sub-tab
        to job creation sub-tab and vice-versa."""
        if self.ui.prepare_widget.currentWidget().objectName() == "create_job_tab":
            self.ui_create_job_m.load_active_layers(self.ui_load_layer_m.get_loaded_layers())
        elif self.ui.prepare_widget.currentWidget().objectName() == "load_layers_tab":
            self.ui_load_layer_m.visualize_all_active_layers()

    @Slot(str, logging.LogRecord)
    def update_logging_status(self, status, record):
        """Append a formatted logging record to the console."""
        self.ui.logging_plain_te.append_message(record.levelno, status)

    def _setup_console_zoom(self, app_settings) -> None:
        """Restore the saved zoom of the console and connect its menu entries."""
        console = self.ui.logging_plain_te
        console.set_zoom(app_settings.console_zoom)
        console.zoom_changed.connect(lambda zoom: setattr(app_settings, "console_zoom", zoom))
        # The plus sign shares its key with the equals sign on many keyboards
        self.ui.action_console_zoom_in.setShortcuts(["Ctrl++", "Ctrl+="])
        self.ui.action_console_zoom_in.triggered.connect(console.zoom_in)
        self.ui.action_console_zoom_out.triggered.connect(console.zoom_out)
        self.ui.action_console_reset_zoom.triggered.connect(console.reset_zoom)

    def _add_console_panel(self) -> None:
        """Put the console in its panel, and connect the filter, the search and the detached window."""
        ui = self.ui
        console = ui.logging_plain_te
        panel = ui.log_console_panel = LogConsolePanel(self.main_win, ui.main_tab_widget, console)
        bar = panel.bar
        bar.filter_changed.connect(console.set_filter)
        bar.search_changed.connect(lambda text: bar.show_result(console.set_search(text)))
        bar.find_requested.connect(lambda backward: bar.show_result(console.find_match(backward)))
        bar.detach_tb.setDefaultAction(ui.action_console_detach)
        ui.action_console_search.triggered.connect(self.search_in_console)
        ui.action_console_detach.triggered.connect(lambda: self.detach_console(not panel.detached))
        panel.close_requested.connect(lambda: self._show_console(False))
        # The shortcuts of the main window do not work while another window is active
        panel.window.addActions([ui.actionHide_Show_Console, ui.action_console_search, *self._console_actions()])

    def _console_actions(self) -> list:
        """The menu entries that need the console to be shown."""
        names = ("zoom_in", "zoom_out", "reset_zoom", "detach")
        return [getattr(self.ui, f"action_console_{name}") for name in names]

    def _show_console(self, visible: bool) -> None:
        self.ui.actionHide_Show_Console.setChecked(visible)
        self.hide_show_console()

    def search_in_console(self) -> None:
        """Go to the search field, showing the console if it is hidden."""
        if not self.ui.actionHide_Show_Console.isChecked():
            self._show_console(True)
        self.ui.log_console_panel.focus_search()

    def detach_console(self, detached: bool) -> None:
        """Move the console to a window of its own, or back under the tabs."""
        self.ui.log_console_panel.set_detached(detached)
        self._name_detach_action()

    def _name_detach_action(self) -> None:
        detached = self.ui.log_console_panel.detached
        verb, place = ("Attach", "back under the tabs") if detached else ("Detach", "to a window of its own")
        action = self.ui.action_console_detach
        action.setText(f"{verb} Console")
        action.setIconText(verb)
        action.setToolTip(f"Move the console {place} (Shift+F4)")

    def hide_show_console(self):
        """Hide/Show logging console."""
        visible = self.ui.actionHide_Show_Console.isChecked()
        self.ui.log_console_panel.set_visible(visible)
        for action in self._console_actions():
            action.setEnabled(visible)

    def init_tabs_visibility_status(self):
        """Hide/Show Align and Settings/Preferences tabs according to the
        application settings and check the relative menu actions."""
        align_tab_visible = self.settings.app_settings.align_tab_visibility
        self.main_win.ui.actionHide_Show_Align_Tab.setChecked(align_tab_visible)
        self.hide_show_align_tab()

        settings_tab_visible = self.settings.app_settings.settings_tab_visibility
        self.main_win.ui.actionSettings_Preferences.setChecked(settings_tab_visible)
        self.hide_show_preferences_tab()

    def hide_show_align_tab(self):
        """Hide/Shows Align tab."""
        align_tab_idx = self.ui.main_tab_widget.indexOf(self.ui.align_tab)
        if self.ui.actionHide_Show_Align_Tab.isChecked():
            self.ui.main_tab_widget.setTabVisible(align_tab_idx, True)
            self.ui.main_tab_widget.setCurrentIndex(align_tab_idx)
        else:
            self.ui.main_tab_widget.setTabVisible(align_tab_idx, False)
            self.ui.main_tab_widget.setCurrentIndex(0)

    def hide_show_preferences_tab(self):
        """Hide/Shows Settings/Preferences tab."""
        setting_tab_idx = self.ui.main_tab_widget.indexOf(self.ui.settings_tab)
        if self.ui.actionSettings_Preferences.isChecked():
            self.ui.main_tab_widget.setTabVisible(setting_tab_idx, True)
            self.ui.main_tab_widget.setCurrentIndex(setting_tab_idx)
        else:
            self.ui.main_tab_widget.setTabVisible(setting_tab_idx, False)
            self.ui.main_tab_widget.setCurrentIndex(0)

    THEMED_ICONS: Dict[str, str] = {
        "homing_tb": "home",
        "unlock_tb": "unlock-padlock",
        "play_tb": "play-button-arrowhead",
        "pause_resume_tb": "pause-multimedia-big-gross-symbol-lines",
        "stop_tb": "stop-button-rounded-square",
        "tool_change_tb": "tool-change",
        "soft_reset_tb": "soft-reset",
        "upload_temp_tb": "upload-file",
        "open_gcode_tb": "open-folder",
        "remove_gcode_tb": "delete",
        "add_point_tb": "point-add",
        "remove_point_tb": "point-remove",
        "load_align_layer_tb": "open-folder",
        "camera_list_pb": "refresh",
        **{
            f"{button}{suffix}": icon
            for suffix in ("", "_2")
            for button, icon in (
                ("z_plus_pb", "north-arrow"),
                ("z_minus_pb", "south-arrow"),
                ("x_plus_y_plus_pb", "north-east-arrow"),
                ("x_plus_y_minus_pb", "south-east-arrow"),
                ("x_minus_y_plus_pb", "north-west-arrow"),
                ("x_minus_y_minus_pb", "south-west-arrow"),
                ("x_plus_pb", "east-arrow"),
                ("x_minus_pb", "west-arrow"),
                ("y_plus_pb", "north-arrow"),
                ("y_minus_pb", "south-arrow"),
                ("center_tb", "circle"),
            )
        },
    }

    def _setup_themed_icons(self) -> None:
        """Draw the icons of the buttons in the colours of the theme, also after a theme change."""
        for attr, name in self.THEMED_ICONS.items():
            widget = getattr(self.ui, attr, None)
            if widget is None:
                logger.warning(f"No widget {attr} for the themed icon {name}")
                continue
            self.style_manager.set_themed_icon(widget, name)

    def make_log_action_mutually_exclusive(self):
        """Creates an action group for the log level menu items and makes them mutually exclusive,
        to avoid to check two log levels at the same time."""
        log_level_group = QActionGroup(self.main_win)
        log_level_group.addAction(self.ui.action_critical)
        log_level_group.addAction(self.ui.action_error)
        log_level_group.addAction(self.ui.action_warning)
        log_level_group.addAction(self.ui.action_info)
        log_level_group.addAction(self.ui.action_debug)
        log_level_group.setExclusive(True)

    def make_style_action_mutually_exclusive(self):
        """Creates an action group for the style action menu items and makes them mutually exclusive."""
        style_group = QActionGroup(self.main_win)
        style_group.addAction(self.ui.actionDark)
        style_group.addAction(self.ui.actionLight)
        style_group.setExclusive(True)

        # Connect palette actions to style manager if style_manager is available
        if self.style_manager:
            self.style_manager.connect_palette_actions(self.ui.actionDark, self.ui.actionLight)
            self.ui.actionDark.triggered.connect(lambda: self.set_dark_canvases(True))
            self.ui.actionLight.triggered.connect(lambda: self.set_dark_canvases(False))

    def apply_theme(self, dark: bool) -> None:
        """Check the menu entry of the theme, and give the application and the canvases its colours."""
        (self.ui.actionDark if dark else self.ui.actionLight).setChecked(True)
        if self.style_manager:
            if dark:
                self.style_manager.set_dark_palette()
            else:
                self.style_manager.set_light_palette()
        self.set_dark_canvases(dark)

    def set_dark_canvases(self, dark: bool) -> None:
        """Give the canvases and the console the colours of the theme, and show its layer colours in the Settings."""
        for layer in (self.vis_layer, self.ctrl_layer, self.vis_align_layer):
            layer.set_dark_background(dark)
        self.ui.logging_plain_te.set_dark_theme(dark)
        self.ui_settings_tab_m.set_dark_theme(dark)
