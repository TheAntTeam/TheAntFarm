import configparser
import os
from collections import OrderedDict as Od

from PySide6.QtCore import QPoint, QSize

from __init__ import __version__


class AppSettingsHandler:
    # APP CONFIGURATION DEFAULT VALUES
    APP_VERSION_DEFAULT = __version__
    LOGS_DIR_DEFAULT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "app_logs"))
    LOGS_FILE_DEFAULT = os.path.normpath(os.path.join(LOGS_DIR_DEFAULT, "app_logs.log"))
    LOGS_MAX_BYTES = 1000000
    LOGS_BACKUP_COUNT = 2
    WIN_POS_X_DEFAULT = 200
    WIN_POS_Y_DEFAULT = 200
    WIN_SIZE_W_DEFAULT = 1160
    WIN_SIZE_H_DEFAULT = 720
    WIN_MAXIMIZED_DEFAULT = False
    MAIN_TAB_INDEX_DEFAULT = 0
    CTRL_TAB_INDEX_DEFAULT = 0
    SETTINGS_TAB_INDEX_DEFAULT = 0
    JOG_PROBE_TAB_INDEX_DEFAULT = 0
    SHOW_ALIGN_TAB_DEFAULT = False
    SHOW_SETTINGS_TAB_DEFAULT = False
    SHOW_CONSOLE_DEFAULT = False
    CONSOLE_ZOOM_DEFAULT = 0  # points added to the size of the application font
    CONSOLE_DETACHED_DEFAULT = False
    CONSOLE_HEIGHT_DEFAULT = 110  # under the tabs
    CONSOLE_WINDOW_GEOMETRY_DEFAULT = ""  # detached: QWidget.saveGeometry() in base64, empty to let Qt choose
    DARK_THEME_DEFAULT = True
    LAST_SERIAL_PORT_DEFAULT = ""
    LAST_SERIAL_BAUD_DEFAULT = 115200
    LAYER_LAST_DIR_DEFAULT = os.path.normpath(os.path.join(os.path.dirname(__file__), "../../.."))
    GCODE_LAST_DIR_DEFAULT = os.path.normpath(os.path.join(os.path.dirname(__file__), "../../.."))
    LAYER_TAGS = ("top", "bottom", "profile", "drill", "nc_top", "nc_bottom")
    # One colour per layer and per theme, readable on the dark (#444444) and on the light (#FFFFFF) canvas
    LAYER_COLOR_DEFAULTS = {
        "top": "#FFC300",
        "bottom": "#A3E4D7",
        "profile": "#FF8FAB",
        "drill": "#999999",
        "nc_top": "#D291FF",
        "nc_bottom": "#FF7F50",
    }
    LAYER_COLOR_LIGHT_DEFAULTS = {
        "top": "#B07800",
        "bottom": "#117A65",
        "profile": "#C2185B",
        "drill": "#707070",
        "nc_top": "#800080",
        "nc_bottom": "#A52A2A",
    }
    # Former defaults, barely visible on the dark canvas: a configuration still holding them gets the new ones
    OLD_LAYER_COLOR_DEFAULTS = {"profile": "#000000", "nc_top": "#800080", "nc_bottom": "#A52A2A"}

    CAMERA_SELECTED_OR_TOOL_DEFAULT = False  # Default selection should be tool, camera could be absent
    FLIP_HORIZONTAL_SELECTED_DEFAULT = False
    FLIP_VERTICAL_SELECTED_DEFAULT = False
    CAMERA_ROTATION_ANGLE_DEFAULT = 180.0
    CAMERA_FLIP_H_DEFAULT = False
    CAMERA_FLIP_V_DEFAULT = False
    SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT = 3
    SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT = 10
    GRBL_SIMULATOR_ENABLED_DEFAULT = False
    CONFIRMATIONS = ("confirm_play", "confirm_homing", "confirm_tool_change", "confirm_zero")
    CONFIRM_DEFAULT = True
    GRBL_SIMULATOR_SPEED_DEFAULT = 1.0
    GRBL_SIMULATOR_SPEED_MIN = 0.1
    GRBL_SIMULATOR_SPEED_MAX = 100.0

    def __init__(self, config_folder, main_win):

        if os.path.isdir(main_win.local_path):
            logs_dir_default = os.path.join(main_win.local_path, "app_logs")
            self.logs_file_default = os.path.normpath(os.path.join(logs_dir_default, "app_logs.log"))
            self.logs_folder = os.path.join(main_win.local_path, "app_logs")
            self.logs_file = self.logs_file_default

            self.layer_last_dir_default = main_win.local_path
            self.gcode_last_dir_default = main_win.local_path

        else:
            self.logs_file_default = self.LOGS_FILE_DEFAULT
            self.logs_folder = self.LOGS_DIR_DEFAULT
            self.logs_file = self.logs_file_default

            self.layer_last_dir_default = self.LAYER_LAST_DIR_DEFAULT
            self.gcode_last_dir_default = self.GCODE_LAST_DIR_DEFAULT

        if not os.path.isdir(self.logs_folder):
            os.makedirs(self.logs_folder)

        self.app_config_path = os.path.normpath(os.path.join(config_folder, "app_config.ini"))
        self.app_settings = configparser.ConfigParser()

        self.app_version = self.APP_VERSION_DEFAULT

        self.logs_max_bytes = self.LOGS_MAX_BYTES
        self.logs_backup_count = self.LOGS_BACKUP_COUNT

        self.main_win = main_win
        self.pos = QPoint(self.WIN_POS_X_DEFAULT, self.WIN_POS_Y_DEFAULT)
        self.size = QSize(self.WIN_SIZE_W_DEFAULT, self.WIN_SIZE_H_DEFAULT)
        self.win_maximized = self.WIN_MAXIMIZED_DEFAULT
        self.main_tab_index = self.MAIN_TAB_INDEX_DEFAULT
        self.ctrl_tab_index = self.CTRL_TAB_INDEX_DEFAULT
        self.settings_tab_index = self.SETTINGS_TAB_INDEX_DEFAULT
        self.jog_probe_tab_index = self.JOG_PROBE_TAB_INDEX_DEFAULT
        self.align_tab_visibility = self.SHOW_ALIGN_TAB_DEFAULT
        self.settings_tab_visibility = self.SHOW_SETTINGS_TAB_DEFAULT
        self.console_visibility = self.SHOW_CONSOLE_DEFAULT
        self.console_zoom = self.CONSOLE_ZOOM_DEFAULT
        self.console_detached = self.CONSOLE_DETACHED_DEFAULT
        self.console_height = self.CONSOLE_HEIGHT_DEFAULT
        self.console_window_geometry = self.CONSOLE_WINDOW_GEOMETRY_DEFAULT
        self.dark_theme = self.DARK_THEME_DEFAULT
        self.last_serial_port = self.LAST_SERIAL_PORT_DEFAULT
        self.last_serial_baud = self.LAST_SERIAL_BAUD_DEFAULT
        self.layer_last_dir = self.layer_last_dir_default
        self.gcode_last_dir = self.gcode_last_dir_default
        # Layer colours of the dark theme (layer_color) and of the light theme (layer_color_light)
        self.layer_color = Od(self.LAYER_COLOR_DEFAULTS)
        self.layer_color_light = Od(self.LAYER_COLOR_LIGHT_DEFAULTS)

        self.camera_selected_or_tool = self.CAMERA_SELECTED_OR_TOOL_DEFAULT
        self.flip_horizontal_selected = self.FLIP_HORIZONTAL_SELECTED_DEFAULT
        self.flip_vertical_selected = self.FLIP_VERTICAL_SELECTED_DEFAULT
        self.camera_rotation_angle = self.CAMERA_ROTATION_ANGLE_DEFAULT
        self.camera_flip_h = self.CAMERA_FLIP_H_DEFAULT
        self.camera_flip_v = self.CAMERA_FLIP_V_DEFAULT
        self.serial_error_warning_threshold = self.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT
        self.serial_error_critical_threshold = self.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT
        self.grbl_simulator_enabled = self.GRBL_SIMULATOR_ENABLED_DEFAULT
        self.grbl_simulator_speed = self.GRBL_SIMULATOR_SPEED_DEFAULT
        self.confirm_play = self.CONFIRM_DEFAULT
        self.confirm_homing = self.CONFIRM_DEFAULT
        self.confirm_tool_change = self.CONFIRM_DEFAULT
        self.confirm_zero = self.CONFIRM_DEFAULT

    @staticmethod
    def choose_version(version_s, version_default_s):
        """
        Choose between the actual version and the default version.
        The version shall be 3 integer numbers (major, minor, build).
        If both the version and default version strings are in a wrong format,
        "0.0.0" is returned.
        If one of the versions string is in a wrong format, the other one is returned.
        If both the versions are ok, the greater is returned.

        Parameters
        ----------
        version_s
        version_default_s

        Returns
        -------
        The actual cleaned-up version string.
        """
        version_wrong_format_flag = True
        version_wrong_default_format_flag = True
        try:
            version_t = tuple(map(int, (version_s.split("."))))
            if len(version_t) == 3:
                version_wrong_format_flag = False
        except ValueError as e:
            print(f"version number wrong format: {e}")  # logger is not active at this point

        try:
            version_default_t = tuple(map(int, (version_default_s.split("."))))
            if len(version_default_t) == 3:
                version_wrong_default_format_flag = False
        except Exception as e:
            print(f"default version number wrong format: {e}")

        if version_wrong_format_flag and version_wrong_default_format_flag:
            print("both version number wrong format")
            return "0.0.0"
        elif version_wrong_format_flag:
            return version_default_s
        elif version_wrong_default_format_flag:
            return version_s

        if version_t[0] < version_default_t[0]:
            return version_default_s
        elif version_t[0] == version_default_t[0]:
            if version_t[1] < version_default_t[1]:
                return version_default_s
            elif version_t[1] == version_default_t[1]:
                if version_t[2] < version_default_t[2]:
                    return version_default_s
        return version_s

    @staticmethod
    def _read_int(section, name: str, default: int) -> int:
        """Read an integer, or return ``default`` if the file holds something else."""
        try:
            return section.getint(name, default)
        except ValueError:
            return default

    def read_all_app_settings(self):
        """Read all application settings from ini files"""
        # If app settings file does NOT exist create it with default values
        if not os.path.isfile(self.app_config_path):
            self.restore_app_settings()

        # Read application ini file #
        self.app_settings.read(self.app_config_path)

        # GENERAL application settings #
        if "GENERAL" in self.app_settings:
            app_general = self.app_settings["GENERAL"]
            # The following function should choose and clean up the version.
            self.app_version = self.choose_version(__version__, self.APP_VERSION_DEFAULT)

            self.pos = QPoint(
                app_general.getint("win_position_x", self.WIN_POS_X_DEFAULT),
                app_general.getint("win_position_y", self.WIN_POS_Y_DEFAULT),
            )
            self.size = QSize(
                app_general.getint("win_width", self.WIN_SIZE_W_DEFAULT),
                app_general.getint("win_height", self.WIN_SIZE_H_DEFAULT),
            )
            self.win_maximized = app_general.getboolean("win_maximized", self.WIN_MAXIMIZED_DEFAULT)
            self.main_tab_index = app_general.getint("main_tab_index", self.MAIN_TAB_INDEX_DEFAULT)
            self.ctrl_tab_index = app_general.getint("ctrl_tab_index", self.CTRL_TAB_INDEX_DEFAULT)
            self.settings_tab_index = app_general.getint("settings_tab_index", self.SETTINGS_TAB_INDEX_DEFAULT)
            self.jog_probe_tab_index = app_general.getint("jog_probe_tab_index", self.JOG_PROBE_TAB_INDEX_DEFAULT)
            self.align_tab_visibility = app_general.getboolean("align_tab_visibility", self.SHOW_ALIGN_TAB_DEFAULT)
            self.settings_tab_visibility = app_general.getboolean(
                "settings_tab_visibility", self.SHOW_SETTINGS_TAB_DEFAULT
            )
            self.console_visibility = app_general.getboolean("console_visibility", self.SHOW_CONSOLE_DEFAULT)
            self.console_zoom = self._read_int(app_general, "console_zoom", self.CONSOLE_ZOOM_DEFAULT)
            self.console_detached = app_general.getboolean("console_detached", self.CONSOLE_DETACHED_DEFAULT)
            self.console_height = self._read_int(app_general, "console_height", self.CONSOLE_HEIGHT_DEFAULT)
            self.console_window_geometry = app_general.get(
                "console_window_geometry", self.CONSOLE_WINDOW_GEOMETRY_DEFAULT
            )
            self.dark_theme = app_general.getboolean("dark_theme", self.DARK_THEME_DEFAULT)
            self.logs_file = app_general.get("logs_file", self.logs_file_default)
            if not os.path.isdir(os.path.dirname(os.path.abspath(self.logs_file))):
                self.logs_file = self.logs_file_default  # restore logs file with the default path
            self.logs_max_bytes = app_general.getint("logs_max_bytes", self.LOGS_MAX_BYTES)
            self.logs_backup_count = app_general.getint("logs_backup_count", self.LOGS_BACKUP_COUNT)
            self.last_serial_port = app_general.get("last_serial_port", self.LAST_SERIAL_PORT_DEFAULT)
            try:
                self.last_serial_baud = app_general.getint("last_serial_baud", self.LAST_SERIAL_BAUD_DEFAULT)
            except Exception:
                self.last_serial_baud = self.LAST_SERIAL_BAUD_DEFAULT

            self.camera_selected_or_tool = app_general.getboolean(
                "camera_selected_or_tool", self.CAMERA_SELECTED_OR_TOOL_DEFAULT
            )
            self.flip_horizontal_selected = app_general.getboolean(
                "flip_horizontal_selected", self.FLIP_HORIZONTAL_SELECTED_DEFAULT
            )
            self.flip_vertical_selected = app_general.getboolean(
                "flip_vertical_selected", self.FLIP_VERTICAL_SELECTED_DEFAULT
            )
            self.camera_rotation_angle = app_general.getfloat(
                "camera_rotation_angle", self.CAMERA_ROTATION_ANGLE_DEFAULT
            )
            self.camera_flip_h = app_general.getboolean("camera_flip_h", self.CAMERA_FLIP_H_DEFAULT)
            self.camera_flip_v = app_general.getboolean("camera_flip_v", self.CAMERA_FLIP_V_DEFAULT)
            self.serial_error_warning_threshold = app_general.getint(
                "serial_error_warning_threshold", self.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT
            )
            self.serial_error_critical_threshold = app_general.getint(
                "serial_error_critical_threshold", self.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT
            )
            # Validate thresholds are >= 0
            if self.serial_error_warning_threshold < 0:
                self.serial_error_warning_threshold = self.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT
            if self.serial_error_critical_threshold < 0:
                self.serial_error_critical_threshold = self.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT
            # Ensure warning <= critical
            if self.serial_error_warning_threshold > self.serial_error_critical_threshold:
                self.serial_error_warning_threshold = self.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT
                self.serial_error_critical_threshold = self.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT
            self._read_grbl_simulator_settings(app_general)
            self._read_confirmation_settings(app_general)

        # Layers related application settings #
        if "LAYERS" in self.app_settings:
            app_layers_settings = self.app_settings["LAYERS"]
            self.layer_last_dir = app_layers_settings.get("layer_last_dir", self.layer_last_dir_default)
            self._read_layer_colors(app_layers_settings)

        if "GCODES" in self.app_settings:
            app_gcode_settings = self.app_settings["GCODES"]
            self.gcode_last_dir = app_gcode_settings.get("gcode_last_dir", self.gcode_last_dir_default)

    def _read_layer_colors(self, app_layers_settings: configparser.SectionProxy) -> None:
        """Read the dark and light colour of every layer; a former dark default becomes the new one."""
        for tag in self.LAYER_TAGS:
            dark = app_layers_settings.get(f"{tag}_layer_color", self.LAYER_COLOR_DEFAULTS[tag])
            if dark.lower() == self.OLD_LAYER_COLOR_DEFAULTS.get(tag, "").lower():
                dark = self.LAYER_COLOR_DEFAULTS[tag]
            self.layer_color[tag] = dark
            self.layer_color_light[tag] = app_layers_settings.get(
                f"{tag}_layer_color_light", self.LAYER_COLOR_LIGHT_DEFAULTS[tag]
            )

    def layer_colors_of(self, tag: str) -> tuple:
        """The (dark theme, light theme) colours of the layer ``tag``."""
        return self.layer_color[tag], self.layer_color_light[tag]

    def _layer_color_defaults(self) -> dict:
        """The default colours of every layer, under their configuration keys."""
        defaults = {}
        for tag in self.LAYER_TAGS:
            defaults[f"{tag}_layer_color"] = self.LAYER_COLOR_DEFAULTS[tag]
            defaults[f"{tag}_layer_color_light"] = self.LAYER_COLOR_LIGHT_DEFAULTS[tag]
        return defaults

    def _read_confirmation_settings(self, app_general: configparser.SectionProxy) -> None:
        """Read which actions of the Control tab ask for confirmation; an invalid value keeps the default."""
        for name in self.CONFIRMATIONS:
            try:
                setattr(self, name, app_general.getboolean(name, self.CONFIRM_DEFAULT))
            except ValueError:
                setattr(self, name, self.CONFIRM_DEFAULT)

    def _read_grbl_simulator_settings(self, app_general: configparser.SectionProxy) -> None:
        """Read the GRBL simulator settings, falling back to the defaults on an invalid value."""
        try:
            self.grbl_simulator_enabled = app_general.getboolean(
                "grbl_simulator_enabled", self.GRBL_SIMULATOR_ENABLED_DEFAULT
            )
        except ValueError:
            self.grbl_simulator_enabled = self.GRBL_SIMULATOR_ENABLED_DEFAULT
        try:
            speed = app_general.getfloat("grbl_simulator_speed", self.GRBL_SIMULATOR_SPEED_DEFAULT)
        except ValueError:
            speed = self.GRBL_SIMULATOR_SPEED_DEFAULT
        if not self.GRBL_SIMULATOR_SPEED_MIN <= speed <= self.GRBL_SIMULATOR_SPEED_MAX:
            speed = self.GRBL_SIMULATOR_SPEED_DEFAULT
        self.grbl_simulator_speed = speed

    def _update_last_serial_port(self) -> None:
        """Take the port and baud rate of the selectors, keeping the saved ones when a selector is empty."""
        port = self.main_win.ui.serial_ports_cb.currentText()
        baud = self.main_win.ui.serial_baud_cb.currentText()
        if port:
            self.last_serial_port = port
        if baud.isdigit():
            self.last_serial_baud = int(baud)

    def write_all_app_settings(self):
        """Write all application settings to ini files"""
        # Ensure the directory exists
        os.makedirs(os.path.dirname(self.app_config_path), exist_ok=True)
        self.app_settings["DEFAULT"] = {
            "win_position_x": self.WIN_POS_X_DEFAULT,
            "win_position_y": self.WIN_POS_Y_DEFAULT,
            "win_width": self.WIN_SIZE_W_DEFAULT,
            "win_height": self.WIN_SIZE_H_DEFAULT,
            "win_maximized": self.WIN_MAXIMIZED_DEFAULT,
            "main_tab_index": self.MAIN_TAB_INDEX_DEFAULT,
            "ctrl_tab_index": self.CTRL_TAB_INDEX_DEFAULT,
            "settings_tab_index": self.SETTINGS_TAB_INDEX_DEFAULT,
            "jog_probe_tab_index": self.JOG_PROBE_TAB_INDEX_DEFAULT,
            "align_tab_visibility": self.SHOW_ALIGN_TAB_DEFAULT,
            "settings_tab_visibility": self.SHOW_SETTINGS_TAB_DEFAULT,
            "console_visibility": self.console_visibility,
            "console_zoom": self.CONSOLE_ZOOM_DEFAULT,
            "console_detached": self.CONSOLE_DETACHED_DEFAULT,
            "console_height": self.CONSOLE_HEIGHT_DEFAULT,
            "console_window_geometry": self.CONSOLE_WINDOW_GEOMETRY_DEFAULT,
            "dark_theme": self.DARK_THEME_DEFAULT,
            "layer_last_dir": self.layer_last_dir_default,
            **self._layer_color_defaults(),
            "gcode_last_dir": self.gcode_last_dir_default,
            "logs_file": self.logs_file_default,
            "logs_max_bytes": self.LOGS_MAX_BYTES,
            "logs_backup_count": self.LOGS_BACKUP_COUNT,
            "last_serial_port": self.LAST_SERIAL_PORT_DEFAULT,
            "last_serial_baud": self.LAST_SERIAL_BAUD_DEFAULT,
            "camera_selected_or_tool": self.CAMERA_SELECTED_OR_TOOL_DEFAULT,
            "flip_horizontal_selected": self.FLIP_HORIZONTAL_SELECTED_DEFAULT,
            "flip_vertical_selected": self.FLIP_VERTICAL_SELECTED_DEFAULT,
            "camera_rotation_angle": self.CAMERA_ROTATION_ANGLE_DEFAULT,
            "camera_flip_h": self.CAMERA_FLIP_H_DEFAULT,
            "camera_flip_v": self.CAMERA_FLIP_V_DEFAULT,
            "serial_error_warning_threshold": self.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT,
            "serial_error_critical_threshold": self.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT,
            "grbl_simulator_enabled": self.GRBL_SIMULATOR_ENABLED_DEFAULT,
            "grbl_simulator_speed": self.GRBL_SIMULATOR_SPEED_DEFAULT,
            **{name: self.CONFIRM_DEFAULT for name in self.CONFIRMATIONS},
        }

        # GENERAL application settings #
        self.app_settings["GENERAL"] = {}
        app_general = self.app_settings["GENERAL"]
        window_pos = self.main_win.pos()
        window_geo = self.main_win.normalGeometry()
        app_general["win_position_x"] = str(window_pos.x())
        app_general["win_position_y"] = str(window_pos.y())
        app_general["win_width"] = str(window_geo.width())
        app_general["win_height"] = str(window_geo.height())
        app_general["win_maximized"] = str(self.main_win.isMaximized())
        app_general["main_tab_index"] = str(self.main_win.ui.main_tab_widget.currentIndex())
        app_general["ctrl_tab_index"] = str(self.main_win.ui.ctrl_tab_widget.currentIndex())
        app_general["settings_tab_index"] = str(self.main_win.ui.settings_sub_tab.currentIndex())
        app_general["jog_probe_tab_index"] = str(self.main_win.ui.jog_probe_tab_widget.currentIndex())
        app_general["align_tab_visibility"] = str(self.main_win.ui.actionHide_Show_Align_Tab.isChecked())
        app_general["settings_tab_visibility"] = str(self.main_win.ui.actionSettings_Preferences.isChecked())
        app_general["console_visibility"] = str(self.main_win.ui.actionHide_Show_Console.isChecked())
        app_general["console_zoom"] = str(self.console_zoom)
        app_general["console_detached"] = str(self.console_detached)
        app_general["console_height"] = str(self.console_height)
        app_general["console_window_geometry"] = self.console_window_geometry
        app_general["dark_theme"] = str(self.main_win.ui.actionDark.isChecked())
        app_general["logs_file"] = str(self.logs_file_default)
        app_general["logs_max_bytes"] = str(self.LOGS_MAX_BYTES)
        app_general["logs_backup_count"] = str(self.LOGS_BACKUP_COUNT)
        self._update_last_serial_port()
        app_general["last_serial_port"] = str(self.last_serial_port)
        app_general["last_serial_baud"] = str(self.last_serial_baud)

        app_general["camera_selected_or_tool"] = str(self.camera_selected_or_tool)
        app_general["flip_horizontal_selected"] = str(self.flip_horizontal_selected)
        app_general["flip_vertical_selected"] = str(self.flip_vertical_selected)
        app_general["camera_rotation_angle"] = str(self.camera_rotation_angle)
        app_general["camera_flip_h"] = str(self.camera_flip_h)
        app_general["camera_flip_v"] = str(self.camera_flip_v)
        app_general["serial_error_warning_threshold"] = str(self.serial_error_warning_threshold)
        app_general["serial_error_critical_threshold"] = str(self.serial_error_critical_threshold)
        app_general["grbl_simulator_enabled"] = str(self.grbl_simulator_enabled)
        app_general["grbl_simulator_speed"] = str(self.grbl_simulator_speed)
        for name in self.CONFIRMATIONS:
            app_general[name] = str(getattr(self, name))

        # Layers related application settings #
        self.app_settings["LAYERS"] = {}
        app_layers = self.app_settings["LAYERS"]
        app_layers["layer_last_dir"] = self.layer_last_dir
        for tag in self.LAYER_TAGS:
            app_layers[f"{tag}_layer_color"] = self.layer_color[tag]
            app_layers[f"{tag}_layer_color_light"] = self.layer_color_light[tag]

        # Layers related application settings #
        self.app_settings["GCODES"] = {}
        app_gcodes = self.app_settings["GCODES"]
        app_gcodes["gcode_last_dir"] = self.gcode_last_dir

        # Write application ini file #
        with open(self.app_config_path, "w") as configfile:
            self.app_settings.write(configfile)

    def restore_app_settings(self):
        """Restore all application settings to default and create ini file if it doesn't exists"""
        # Ensure config directory exists
        os.makedirs(os.path.dirname(self.app_config_path), exist_ok=True)
        self.app_settings["DEFAULT"] = {
            "win_position_x": self.WIN_POS_X_DEFAULT,
            "win_position_y": self.WIN_POS_Y_DEFAULT,
            "win_width": self.WIN_SIZE_W_DEFAULT,
            "win_height": self.WIN_SIZE_H_DEFAULT,
            "win_maximized": self.WIN_MAXIMIZED_DEFAULT,
            "main_tab_index": self.MAIN_TAB_INDEX_DEFAULT,
            "ctrl_tab_index": self.CTRL_TAB_INDEX_DEFAULT,
            "settings_tab_index": self.SETTINGS_TAB_INDEX_DEFAULT,
            "jog_probe_tab_index": self.JOG_PROBE_TAB_INDEX_DEFAULT,
            "align_tab_visibility": self.SHOW_ALIGN_TAB_DEFAULT,
            "settings_tab_visibility": self.SHOW_SETTINGS_TAB_DEFAULT,
            "console_visibility": self.console_visibility,
            "console_zoom": self.CONSOLE_ZOOM_DEFAULT,
            "console_detached": self.CONSOLE_DETACHED_DEFAULT,
            "console_height": self.CONSOLE_HEIGHT_DEFAULT,
            "console_window_geometry": self.CONSOLE_WINDOW_GEOMETRY_DEFAULT,
            "dark_theme": self.DARK_THEME_DEFAULT,
            "layer_last_dir": self.layer_last_dir_default,
            **self._layer_color_defaults(),
            "gcode_last_dir": self.gcode_last_dir_default,
            "logs_file": self.logs_file_default,
            "logs_max_bytes": self.LOGS_MAX_BYTES,
            "logs_backup_count": self.LOGS_BACKUP_COUNT,
            "last_serial_port": self.LAST_SERIAL_PORT_DEFAULT,
            "last_serial_baud": self.LAST_SERIAL_BAUD_DEFAULT,
            "flip_horizontal_selected": self.FLIP_HORIZONTAL_SELECTED_DEFAULT,
            "flip_vertical_selected": self.FLIP_VERTICAL_SELECTED_DEFAULT,
            "camera_rotation_angle": self.CAMERA_ROTATION_ANGLE_DEFAULT,
            "camera_flip_h": self.CAMERA_FLIP_H_DEFAULT,
            "camera_flip_v": self.CAMERA_FLIP_V_DEFAULT,
            "serial_error_warning_threshold": self.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT,
            "serial_error_critical_threshold": self.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT,
            "grbl_simulator_enabled": self.GRBL_SIMULATOR_ENABLED_DEFAULT,
            "grbl_simulator_speed": self.GRBL_SIMULATOR_SPEED_DEFAULT,
            **{name: self.CONFIRM_DEFAULT for name in self.CONFIRMATIONS},
        }

        # GENERAL application settings #
        self.app_settings["GENERAL"] = {}
        app_general = self.app_settings["GENERAL"]
        app_general["win_position_x"] = str(self.WIN_POS_X_DEFAULT)
        app_general["win_position_y"] = str(self.WIN_POS_Y_DEFAULT)
        app_general["win_width"] = str(self.WIN_SIZE_W_DEFAULT)
        app_general["win_height"] = str(self.WIN_SIZE_H_DEFAULT)
        app_general["win_maximized"] = str(self.WIN_MAXIMIZED_DEFAULT)
        app_general["main_tab_index"] = str(self.MAIN_TAB_INDEX_DEFAULT)
        app_general["ctrl_tab_index"] = str(self.CTRL_TAB_INDEX_DEFAULT)
        app_general["settings_tab_index"] = str(self.SETTINGS_TAB_INDEX_DEFAULT)
        app_general["align_tab_visibility"] = str(self.main_win.ui.actionHide_Show_Align_Tab.isChecked())
        app_general["settings_tab_visibility"] = str(self.main_win.ui.actionSettings_Preferences.isChecked())
        app_general["console_visibility"] = str(self.SHOW_CONSOLE_DEFAULT)
        app_general["console_zoom"] = str(self.CONSOLE_ZOOM_DEFAULT)
        app_general["console_detached"] = str(self.CONSOLE_DETACHED_DEFAULT)
        app_general["console_height"] = str(self.CONSOLE_HEIGHT_DEFAULT)
        app_general["console_window_geometry"] = self.CONSOLE_WINDOW_GEOMETRY_DEFAULT
        app_general["dark_theme"] = str(self.DARK_THEME_DEFAULT)
        app_general["logs_file"] = str(self.logs_file_default)
        app_general["logs_max_bytes"] = str(self.LOGS_MAX_BYTES)
        app_general["logs_backup_count"] = str(self.LOGS_BACKUP_COUNT)
        app_general["last_serial_port"] = str(self.LAST_SERIAL_PORT_DEFAULT)
        app_general["last_serial_baud"] = str(self.LAST_SERIAL_BAUD_DEFAULT)
        app_general["camera_selected_or_tool"] = str(self.CAMERA_SELECTED_OR_TOOL_DEFAULT)
        app_general["flip_horizontal_selected"] = str(self.flip_horizontal_selected)
        app_general["flip_vertical_selected"] = str(self.flip_vertical_selected)
        app_general["camera_rotation_angle"] = str(self.camera_rotation_angle)
        app_general["camera_flip_h"] = str(self.camera_flip_h)
        app_general["camera_flip_v"] = str(self.camera_flip_v)
        app_general["serial_error_warning_threshold"] = str(self.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT)
        app_general["serial_error_critical_threshold"] = str(self.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT)
        app_general["grbl_simulator_enabled"] = str(self.GRBL_SIMULATOR_ENABLED_DEFAULT)
        app_general["grbl_simulator_speed"] = str(self.GRBL_SIMULATOR_SPEED_DEFAULT)
        for name in self.CONFIRMATIONS:
            app_general[name] = str(self.CONFIRM_DEFAULT)

        # Layers related application settings #
        self.app_settings["LAYERS"] = {}
        app_layers = self.app_settings["LAYERS"]
        app_layers["layer_last_dir"] = str(self.layer_last_dir_default)

        # Layers related application settings #
        self.app_settings["GCODES"] = {}
        app_layers = self.app_settings["GCODES"]
        app_layers["gcode_last_dir"] = str(self.gcode_last_dir_default)

        # Write application ini file #
        with open(self.app_config_path, "w") as configfile:
            self.app_settings.write(configfile)
