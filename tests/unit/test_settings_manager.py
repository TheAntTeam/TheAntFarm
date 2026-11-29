import os

import pytest

from TheAntFarm.settings_manager.settings_app import AppSettingsHandler


class TestAppSettingsHandler:
    @pytest.fixture
    def mock_main_window(self, mocker):
        """Fixture for mocked main window with all required attributes"""
        mock_main_win = mocker.Mock()

        # Mock window position and geometry
        mock_pos = mocker.Mock()
        mock_pos.x.return_value = 200
        mock_pos.y.return_value = 200
        mock_main_win.pos.return_value = mock_pos

        mock_geo = mocker.Mock()
        mock_geo.width.return_value = 1160
        mock_geo.height.return_value = 720
        mock_main_win.normalGeometry.return_value = mock_geo
        mock_main_win.isMaximized.return_value = False

        # Mock UI elements
        mock_ui = mocker.Mock()
        mock_ui.main_tab_widget.currentIndex.return_value = 0
        mock_ui.ctrl_tab_widget.currentIndex.return_value = 0
        mock_ui.settings_sub_tab.currentIndex.return_value = 0
        mock_ui.jog_probe_tab_widget.currentIndex.return_value = 0
        mock_ui.actionHide_Show_Align_Tab.isChecked.return_value = False
        mock_ui.actionSettings_Preferences.isChecked.return_value = False
        mock_ui.actionHide_Show_Console.isChecked.return_value = False
        mock_ui.actionDark.isChecked.return_value = True
        mock_ui.serial_ports_cb.currentText.return_value = ""
        mock_ui.serial_baud_cb.currentText.return_value = "115200"
        mock_ui.flip_horizontally_tb.isChecked.return_value = False
        mock_ui.flip_vertically_tb.isChecked.return_value = False
        mock_ui.camera_rotation_dsb.value.return_value = 180.0
        mock_ui.flip_cam_h_chb.isChecked.return_value = False
        mock_ui.flip_cam_v_chb.isChecked.return_value = False
        mock_main_win.ui = mock_ui

        return mock_main_win

    @pytest.fixture
    def app_settings_handler(self, mock_main_window, tmp_path):
        """Fixture providing AppSettingsHandler with isolated test config"""
        # Create a temporary config directory for this test
        config_folder = tmp_path / "configurations"
        config_folder.mkdir()

        # Set local path to the temporary directory
        mock_main_window.local_path = str(tmp_path)

        return AppSettingsHandler(str(config_folder), mock_main_window)

    def test_load_config(self, app_settings_handler):
        """Test loading configuration file"""
        # Ensure default values are set when no config exists
        app_settings_handler.read_all_app_settings()
        assert app_settings_handler.win_maximized == app_settings_handler.WIN_MAXIMIZED_DEFAULT
        assert app_settings_handler.main_tab_index == app_settings_handler.MAIN_TAB_INDEX_DEFAULT

    def test_save_config(self, app_settings_handler, tmp_path):
        """Test saving configuration file"""
        # Create a test config file
        config_dir = tmp_path / "test_save" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")

        # First save default settings
        app_settings_handler.restore_app_settings()

        # Modify default settings through main window mock
        app_settings_handler.main_win.ui.actionHide_Show_Align_Tab.isChecked.return_value = True
        app_settings_handler.main_win.ui.actionSettings_Preferences.isChecked.return_value = True
        app_settings_handler.flip_horizontal_selected = True

        # Write settings
        app_settings_handler.write_all_app_settings()

        # Create a new instance with the same config path
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        # Verify settings were saved and read back correctly
        assert new_settings.align_tab_visibility is True
        assert new_settings.settings_tab_visibility is True
        assert new_settings.flip_horizontal_selected is True

    def test_invalid_config(self, mock_main_window, tmp_path):
        """Test loading invalid configuration"""
        # Set up test directories
        test_root = tmp_path / "test_invalid"
        test_root.mkdir()
        mock_main_window.local_path = str(test_root)  # Set local path to our test directory

        # Create new instance with non-existent config path
        test_config_dir = test_root / "configurations"
        new_settings = AppSettingsHandler(str(test_config_dir), mock_main_window)

        # Before reading settings, directory should not exist
        assert not os.path.exists(test_config_dir)

        # Reading settings should create directory and default config
        new_settings.read_all_app_settings()

        # Verify directory and config file were created
        assert os.path.exists(test_config_dir)
        assert os.path.exists(os.path.join(test_config_dir, "app_config.ini"))

    def test_update_settings(self, app_settings_handler):
        """Test updating settings values"""
        # Test updating individual settings
        test_values = {
            "win_maximized": True,
            "main_tab_index": 2,
            "ctrl_tab_index": 1,
            "settings_tab_index": 3,
            "align_tab_visibility": True,
            "console_visibility": True,
        }

        # Update settings
        for attr, value in test_values.items():
            setattr(app_settings_handler, attr, value)

        # Verify updates
        for attr, value in test_values.items():
            assert getattr(app_settings_handler, attr) == value

    def test_serial_error_threshold_defaults(self, app_settings_handler):
        """Test that serial error thresholds are initialized with default values"""
        assert (
            app_settings_handler.serial_error_warning_threshold
            == app_settings_handler.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT
        )
        assert (
            app_settings_handler.serial_error_critical_threshold
            == app_settings_handler.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT
        )
        assert app_settings_handler.serial_error_warning_threshold == 3
        assert app_settings_handler.serial_error_critical_threshold == 10

    def test_serial_error_threshold_save_and_load(self, app_settings_handler, tmp_path):
        """Test saving and loading serial error thresholds"""
        # Set up test config directory
        config_dir = tmp_path / "test_thresholds" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")

        # Modify thresholds
        app_settings_handler.serial_error_warning_threshold = 5
        app_settings_handler.serial_error_critical_threshold = 15

        # Save settings
        app_settings_handler.write_all_app_settings()

        # Create new instance and load settings
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        # Verify modified thresholds were saved and loaded
        assert new_settings.serial_error_warning_threshold == 5
        assert new_settings.serial_error_critical_threshold == 15

    def test_serial_error_threshold_restore_defaults(self, app_settings_handler, tmp_path):
        """Test restoring default serial error thresholds"""
        # Set up test config directory
        config_dir = tmp_path / "test_restore_thresholds" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")

        # Modify thresholds
        app_settings_handler.serial_error_warning_threshold = 7
        app_settings_handler.serial_error_critical_threshold = 20

        # Save modified settings
        app_settings_handler.write_all_app_settings()

        # Restore defaults
        app_settings_handler.restore_app_settings()

        # Create new instance and load restored settings
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        # Verify thresholds are restored to defaults
        assert (
            new_settings.serial_error_warning_threshold == app_settings_handler.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT
        )
        assert (
            new_settings.serial_error_critical_threshold == app_settings_handler.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT
        )

    def test_serial_error_threshold_validation_zero_values(self, app_settings_handler, tmp_path):
        """Test that zero thresholds are accepted - valid edge case for closing on first error"""
        # Set up test config directory
        config_dir = tmp_path / "test_zero_thresholds" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")

        # Manually write config with zero values (now valid)
        import configparser

        config = configparser.ConfigParser()
        config["GENERAL"] = {"serial_error_warning_threshold": "0", "serial_error_critical_threshold": "0"}
        config_dir.mkdir(parents=True, exist_ok=True)
        with open(str(config_dir / "app_config.ini"), "w") as f:
            config.write(f)

        # Load settings - should accept (0, 0) as valid
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        # Verify thresholds are (0, 0)
        assert new_settings.serial_error_warning_threshold == 0
        assert new_settings.serial_error_critical_threshold == 0

    def test_serial_error_threshold_validation_negative_values(self, app_settings_handler, tmp_path):
        """Test that negative thresholds are rejected and reset to defaults"""
        # Set up test config directory
        config_dir = tmp_path / "test_negative_thresholds" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")

        # Manually write invalid config with negative values
        import configparser

        config = configparser.ConfigParser()
        config["GENERAL"] = {"serial_error_warning_threshold": "-5", "serial_error_critical_threshold": "-10"}
        config_dir.mkdir(parents=True, exist_ok=True)
        with open(str(config_dir / "app_config.ini"), "w") as f:
            config.write(f)

        # Load settings - should validate and reset to defaults
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        # Verify thresholds were reset to defaults
        assert new_settings.serial_error_warning_threshold == new_settings.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT
        assert new_settings.serial_error_critical_threshold == new_settings.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT

    def test_serial_error_threshold_validation_invalid_order(self, app_settings_handler, tmp_path):
        """Test that invalid threshold order (warning > critical) is rejected and reset to defaults"""
        # Set up test config directory
        config_dir = tmp_path / "test_invalid_order_thresholds" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")

        # Manually write invalid config with warning > critical
        import configparser

        config = configparser.ConfigParser()
        config["GENERAL"] = {"serial_error_warning_threshold": "10", "serial_error_critical_threshold": "5"}
        config_dir.mkdir(parents=True, exist_ok=True)
        with open(str(config_dir / "app_config.ini"), "w") as f:
            config.write(f)

        # Load settings - should validate and reset to defaults
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        # Verify thresholds were reset to defaults
        assert new_settings.serial_error_warning_threshold == new_settings.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT
        assert new_settings.serial_error_critical_threshold == new_settings.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT

    def test_serial_error_threshold_equal_non_zero_values(self, app_settings_handler, tmp_path):
        """Test that equal non-zero thresholds (5, 5) are allowed - skip warning phase"""
        # Set up test config directory
        config_dir = tmp_path / "test_equal_non_zero_thresholds" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")

        # Manually write config with equal non-zero values
        import configparser

        config = configparser.ConfigParser()
        config["GENERAL"] = {"serial_error_warning_threshold": "5", "serial_error_critical_threshold": "5"}
        config_dir.mkdir(parents=True, exist_ok=True)
        with open(str(config_dir / "app_config.ini"), "w") as f:
            config.write(f)

        # Load settings - should accept (5, 5) as valid
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        # Verify thresholds are (5, 5)
        assert new_settings.serial_error_warning_threshold == 5
        assert new_settings.serial_error_critical_threshold == 5

    def test_serial_error_threshold_valid_with_zero_warning(self, app_settings_handler, tmp_path):
        """Test that (0, 10) is valid - log warning on first error, close on 10th"""
        # Set up test config directory
        config_dir = tmp_path / "test_zero_warning_threshold" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")

        # Manually write config with (0, 10)
        import configparser

        config = configparser.ConfigParser()
        config["GENERAL"] = {"serial_error_warning_threshold": "0", "serial_error_critical_threshold": "10"}
        config_dir.mkdir(parents=True, exist_ok=True)
        with open(str(config_dir / "app_config.ini"), "w") as f:
            config.write(f)

        # Load settings - should accept (0, 10) as valid
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        # Verify thresholds are (0, 10)
        assert new_settings.serial_error_warning_threshold == 0
        assert new_settings.serial_error_critical_threshold == 10

    def test_grbl_simulator_defaults(self, app_settings_handler):
        assert app_settings_handler.grbl_simulator_enabled is False
        assert app_settings_handler.grbl_simulator_speed == 1.0

    def test_grbl_simulator_save_and_load(self, app_settings_handler, tmp_path):
        config_dir = tmp_path / "test_grbl_simulator" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")
        app_settings_handler.grbl_simulator_enabled = True
        app_settings_handler.grbl_simulator_speed = 12.5

        app_settings_handler.write_all_app_settings()
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        assert new_settings.grbl_simulator_enabled is True
        assert new_settings.grbl_simulator_speed == 12.5

    def test_grbl_simulator_restore_defaults(self, app_settings_handler, tmp_path):
        config_dir = tmp_path / "test_restore_grbl_simulator" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")
        app_settings_handler.grbl_simulator_enabled = True
        app_settings_handler.write_all_app_settings()

        app_settings_handler.restore_app_settings()
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        assert new_settings.grbl_simulator_enabled is False
        assert new_settings.grbl_simulator_speed == 1.0

    @pytest.mark.parametrize("name", AppSettingsHandler.CONFIRMATIONS)
    def test_a_confirmation_is_on_by_default(self, app_settings_handler, name):
        assert getattr(app_settings_handler, name) is True

    @pytest.mark.parametrize("name", AppSettingsHandler.CONFIRMATIONS)
    def test_a_confirmation_is_saved_and_loaded(self, app_settings_handler, tmp_path, name):
        config_dir = tmp_path / "test_confirm" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")
        setattr(app_settings_handler, name, False)

        app_settings_handler.write_all_app_settings()
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        assert [n for n in AppSettingsHandler.CONFIRMATIONS if not getattr(new_settings, n)] == [name]

    @pytest.mark.parametrize("name", AppSettingsHandler.CONFIRMATIONS)
    def test_a_confirmation_is_restored_to_on(self, app_settings_handler, tmp_path, name):
        config_dir = tmp_path / "test_restore_confirm" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")
        setattr(app_settings_handler, name, False)
        app_settings_handler.write_all_app_settings()

        app_settings_handler.restore_app_settings()
        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        assert getattr(new_settings, name) is True

    @pytest.mark.parametrize("name", AppSettingsHandler.CONFIRMATIONS)
    def test_an_invalid_confirmation_falls_back_to_on(self, app_settings_handler, tmp_path, name):
        import configparser

        config_dir = tmp_path / "test_invalid_confirm" / "configurations"
        config_dir.mkdir(parents=True)
        config = configparser.ConfigParser()
        config["GENERAL"] = {name: "maybe"}
        with open(str(config_dir / "app_config.ini"), "w") as f:
            config.write(f)

        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        assert getattr(new_settings, name) is True

    def _save_ports_and_reload(self, handler, port, baud):
        handler.main_win.ui.serial_ports_cb.currentText.return_value = port
        handler.main_win.ui.serial_baud_cb.currentText.return_value = baud
        handler.write_all_app_settings()
        reloaded = AppSettingsHandler(os.path.dirname(handler.app_config_path), handler.main_win)
        reloaded.read_all_app_settings()
        return reloaded

    @pytest.fixture
    def saved_port_handler(self, app_settings_handler, tmp_path):
        config_dir = tmp_path / "test_last_serial_port" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")
        return self._save_ports_and_reload(app_settings_handler, "COM7", "250000")

    def test_selected_port_and_baud_rate_are_saved(self, saved_port_handler):
        assert saved_port_handler.last_serial_port == "COM7"
        assert saved_port_handler.last_serial_baud == 250000

    def test_empty_selectors_keep_the_saved_port_and_baud_rate(self, saved_port_handler):
        reloaded = self._save_ports_and_reload(saved_port_handler, "", "")

        assert reloaded.last_serial_port == "COM7"
        assert reloaded.last_serial_baud == 250000

    def test_empty_selectors_keep_them_across_several_closes(self, saved_port_handler):
        once = self._save_ports_and_reload(saved_port_handler, "", "")
        twice = self._save_ports_and_reload(once, "", "")

        assert twice.last_serial_port == "COM7"
        assert twice.last_serial_baud == 250000

    def test_a_new_selection_replaces_the_saved_port(self, saved_port_handler):
        reloaded = self._save_ports_and_reload(saved_port_handler, "COM3", "115200")

        assert reloaded.last_serial_port == "COM3"
        assert reloaded.last_serial_baud == 115200

    @pytest.mark.parametrize(
        "enabled, speed",
        [("maybe", "fast"), ("yes", "0"), ("on", "-2"), ("1", "1000")],
    )
    def test_grbl_simulator_invalid_values_fall_back(self, app_settings_handler, tmp_path, enabled, speed):
        import configparser

        config_dir = tmp_path / "test_invalid_grbl_simulator" / "configurations"
        config_dir.mkdir(parents=True)
        config = configparser.ConfigParser()
        config["GENERAL"] = {"grbl_simulator_enabled": enabled, "grbl_simulator_speed": speed}
        with open(str(config_dir / "app_config.ini"), "w") as f:
            config.write(f)

        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        assert new_settings.grbl_simulator_enabled is (enabled != "maybe")
        assert new_settings.grbl_simulator_speed == new_settings.GRBL_SIMULATOR_SPEED_DEFAULT

    @pytest.mark.parametrize(
        "backend, hosts, expected_backend, expected_hosts",
        [
            ("pyserial", "fluidnc.local, 10.0.0.2:2323,", "pyserial", ["fluidnc.local", "10.0.0.2:2323"]),
            (" QT ", "", "qt", []),
            ("usb-magic", " , ", "qt", []),
        ],
    )
    def test_link_settings(self, app_settings_handler, tmp_path, backend, hosts, expected_backend, expected_hosts):
        import configparser

        config_dir = tmp_path / "test_link" / "configurations"
        config_dir.mkdir(parents=True)
        config = configparser.ConfigParser()
        config["GENERAL"] = {"serial_backend": backend, "network_hosts": hosts}
        with open(str(config_dir / "app_config.ini"), "w") as f:
            config.write(f)

        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        assert new_settings.serial_backend == expected_backend
        assert new_settings.network_hosts == expected_hosts

    def test_link_settings_are_written_back(self, app_settings_handler, tmp_path):
        config_dir = tmp_path / "test_link_write" / "configurations"
        config_dir.mkdir(parents=True)
        app_settings_handler.app_config_path = str(config_dir / "app_config.ini")
        app_settings_handler.serial_backend = "pyserial"
        app_settings_handler.network_hosts = ["a.local", "b.local:2323"]
        app_settings_handler.write_all_app_settings()

        new_settings = AppSettingsHandler(str(config_dir), app_settings_handler.main_win)
        new_settings.read_all_app_settings()

        assert new_settings.serial_backend == "pyserial"
        assert new_settings.network_hosts == ["a.local", "b.local:2323"]

    def test_choose_version_both_invalid(self):
        """Test choose_version when both version strings are invalid"""
        result = AppSettingsHandler.choose_version("invalid", "bad_version")
        assert result == "0.0.0"

    def test_choose_version_actual_invalid(self):
        """Test choose_version when actual version is invalid but default is valid"""
        result = AppSettingsHandler.choose_version("abc", "1.2.3")
        assert result == "1.2.3"

    def test_choose_version_default_invalid(self):
        """Test choose_version when default version is invalid but actual is valid"""
        result = AppSettingsHandler.choose_version("2.0.0", "bad")
        assert result == "2.0.0"

    def test_choose_version_actual_lower(self):
        """Test choose_version when actual version is lower than default"""
        result = AppSettingsHandler.choose_version("1.0.0", "2.0.0")
        assert result == "2.0.0"

    def test_choose_version_actual_equal_minor(self):
        """Test choose_version when minor version is lower"""
        result = AppSettingsHandler.choose_version("2.0.0", "2.1.0")
        assert result == "2.1.0"

    def test_choose_version_actual_equal_patch(self):
        """Test choose_version when patch version is lower"""
        result = AppSettingsHandler.choose_version("2.1.0", "2.1.5")
        assert result == "2.1.5"

    def test_choose_version_actual_higher(self):
        """Test choose_version when actual version is higher than default"""
        result = AppSettingsHandler.choose_version("3.0.0", "1.2.3")
        assert result == "3.0.0"

    def test_logs_file_invalid_directory(self, mock_main_window, tmp_path):
        """Test that invalid logs file directory falls back to default during load"""
        config_folder = tmp_path / "config"
        config_folder.mkdir()

        mock_main_window.local_path = str(tmp_path)
        app_settings = AppSettingsHandler(str(config_folder), mock_main_window)

        import configparser

        config = configparser.ConfigParser()
        config["GENERAL"] = {"logs_file": "/nonexistent/path/app_logs.log"}
        with open(str(config_folder / "app_config.ini"), "w") as f:
            config.write(f)

        app_settings.read_all_app_settings()

        assert app_settings.logs_file == app_settings.logs_file_default

    def test_invalid_serial_baud(self, mock_main_window, tmp_path):
        """Test that invalid serial baud defaults to 115200"""
        config_dir = tmp_path / "test_baud" / "configurations"
        config_dir.mkdir(parents=True)

        import configparser

        config = configparser.ConfigParser()
        config["GENERAL"] = {"last_serial_baud": "invalid_baud"}
        with open(str(config_dir / "app_config.ini"), "w") as f:
            config.write(f)

        mock_main_window.local_path = str(tmp_path)
        new_settings = AppSettingsHandler(str(config_dir), mock_main_window)
        new_settings.read_all_app_settings()

        assert new_settings.last_serial_baud == 115200

    def test_init_with_invalid_local_path(self, mock_main_window):
        """Test that invalid local path uses default directories"""
        mock_main_window.local_path = "/nonexistent/path/that/does/not/exist"

        config_folder = "/tmp/test_invalid_path_config"
        import shutil

        if os.path.exists(config_folder):
            shutil.rmtree(config_folder)
        os.makedirs(config_folder, exist_ok=True)

        app_settings = AppSettingsHandler(config_folder, mock_main_window)

        assert app_settings.logs_file_default == app_settings.LOGS_FILE_DEFAULT
        assert app_settings.layer_last_dir_default == app_settings.LAYER_LAST_DIR_DEFAULT
        assert app_settings.gcode_last_dir_default == app_settings.GCODE_LAST_DIR_DEFAULT
