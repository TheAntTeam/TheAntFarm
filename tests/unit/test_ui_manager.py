from unittest.mock import MagicMock, patch


class TestUiManagerConstants:
    def test_l_tags(self):
        from TheAntFarm.ui_manager.ui_manager import UiManager

        assert UiManager.L_TAGS == ("top", "bottom", "profile", "drill", "nc_top", "nc_bottom")

    def test_l_names(self):
        from TheAntFarm.ui_manager.ui_manager import UiManager

        assert UiManager.L_NAMES == ("TOP", "BOTTOM", "PROFILE", "DRILL", "NO COPPER TOP", "NO COPPER BOTTOM")

    def test_log_colors(self):
        from TheAntFarm.ui_manager.ui_manager import UiManager

        assert UiManager.LOG_COLORS[10] == "white"
        assert UiManager.LOG_COLORS[20] == "light blue"
        assert UiManager.LOG_COLORS[30] == "orange"
        assert UiManager.LOG_COLORS[40] == "red"
        assert UiManager.LOG_COLORS[50] == "purple"


class TestHideShowConsole:
    def test_hide_show_console_checked(self):
        mock_ui = MagicMock()
        mock_ui.actionHide_Show_Console.isChecked.return_value = True
        from TheAntFarm.ui_manager.ui_manager import UiManager

        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = mock_ui
        ui_manager.hide_show_console()
        mock_ui.logging_plain_te.show.assert_called_once()

    def test_hide_show_console_not_checked(self):
        mock_ui = MagicMock()
        mock_ui.actionHide_Show_Console.isChecked.return_value = False
        from TheAntFarm.ui_manager.ui_manager import UiManager

        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = mock_ui
        ui_manager.hide_show_console()
        mock_ui.logging_plain_te.hide.assert_called_once()


class TestHideShowAlignTab:
    def test_hide_show_align_tab_visible(self):
        mock_ui = MagicMock()
        mock_ui.actionHide_Show_Align_Tab.isChecked.return_value = True
        mock_ui.main_tab_widget.indexOf.return_value = 2
        from TheAntFarm.ui_manager.ui_manager import UiManager

        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = mock_ui
        ui_manager.hide_show_align_tab()
        mock_ui.main_tab_widget.setTabVisible.assert_called_with(2, True)

    def test_hide_show_align_tab_hidden(self):
        mock_ui = MagicMock()
        mock_ui.actionHide_Show_Align_Tab.isChecked.return_value = False
        mock_ui.main_tab_widget.indexOf.return_value = 2
        from TheAntFarm.ui_manager.ui_manager import UiManager

        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = mock_ui
        ui_manager.hide_show_align_tab()
        mock_ui.main_tab_widget.setTabVisible.assert_called_with(2, False)


class TestHideShowPreferencesTab:
    def test_hide_show_preferences_visible(self):
        mock_ui = MagicMock()
        mock_ui.actionSettings_Preferences.isChecked.return_value = True
        mock_ui.main_tab_widget.indexOf.return_value = 3
        from TheAntFarm.ui_manager.ui_manager import UiManager

        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = mock_ui
        ui_manager.hide_show_preferences_tab()
        mock_ui.main_tab_widget.setTabVisible.assert_called_with(3, True)

    def test_hide_show_preferences_hidden(self):
        mock_ui = MagicMock()
        mock_ui.actionSettings_Preferences.isChecked.return_value = False
        mock_ui.main_tab_widget.indexOf.return_value = 3
        from TheAntFarm.ui_manager.ui_manager import UiManager

        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = mock_ui
        ui_manager.hide_show_preferences_tab()
        mock_ui.main_tab_widget.setTabVisible.assert_called_with(3, False)


class TestOnMainTabChanged:
    """Test UiManager._on_main_tab_changed with unsaved settings."""

    def setup_ui_manager(self, settings_tab_index=2, previous_index=0, dirty=True):
        mock_ui = MagicMock()
        mock_ui.main_tab_widget.indexOf.return_value = settings_tab_index
        mock_ui.settings_tab = MagicMock()

        from TheAntFarm.ui_manager.ui_manager import UiManager

        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = mock_ui
        ui_manager.main_win = MagicMock()
        ui_manager.main_win.ui = mock_ui
        ui_manager._previous_main_tab_index = previous_index
        ui_manager._settings_switch_in_progress = False
        ui_manager.ui_settings_tab_m = MagicMock()
        ui_manager.ui_settings_tab_m.has_unsaved_changes.return_value = dirty

        return ui_manager, mock_ui

    @patch("TheAntFarm.ui_manager.ui_manager.QMessageBox")
    def test_no_dialog_when_not_leaving_settings(self, mock_msgbox):
        ui_manager, mock_ui = self.setup_ui_manager(settings_tab_index=2, previous_index=0, dirty=True)
        ui_manager._on_main_tab_changed(1)

        mock_msgbox.assert_not_called()
        assert ui_manager._previous_main_tab_index == 1

    @patch("TheAntFarm.ui_manager.ui_manager.QMessageBox")
    def test_no_dialog_when_clean(self, mock_msgbox):
        ui_manager, mock_ui = self.setup_ui_manager(settings_tab_index=2, previous_index=2, dirty=False)
        ui_manager._on_main_tab_changed(1)

        mock_msgbox.assert_not_called()
        assert ui_manager._previous_main_tab_index == 1

    @patch("TheAntFarm.ui_manager.ui_manager.QMessageBox")
    def test_save_saves_and_switches(self, mock_msgbox):
        ui_manager, mock_ui = self.setup_ui_manager(settings_tab_index=2, previous_index=2, dirty=True)

        mock_dialog = MagicMock()
        mock_msgbox.return_value = mock_dialog

        save_btn = MagicMock()
        discard_btn = MagicMock()
        cancel_btn = MagicMock()
        mock_dialog.addButton.side_effect = [save_btn, discard_btn, cancel_btn]
        mock_dialog.clickedButton.return_value = save_btn

        ui_manager._on_main_tab_changed(1)

        ui_manager.ui_settings_tab_m.save_settings_preferences.assert_called_once()
        ui_manager.ui_settings_tab_m.restore_initial_settings.assert_not_called()
        assert ui_manager._previous_main_tab_index == 1

    @patch("TheAntFarm.ui_manager.ui_manager.QMessageBox")
    def test_discard_restores_and_switches(self, mock_msgbox):
        ui_manager, mock_ui = self.setup_ui_manager(settings_tab_index=2, previous_index=2, dirty=True)

        mock_dialog = MagicMock()
        mock_msgbox.return_value = mock_dialog

        save_btn = MagicMock()
        discard_btn = MagicMock()
        cancel_btn = MagicMock()
        mock_dialog.addButton.side_effect = [save_btn, discard_btn, cancel_btn]
        mock_dialog.clickedButton.return_value = discard_btn

        ui_manager._on_main_tab_changed(1)

        ui_manager.ui_settings_tab_m.restore_initial_settings.assert_called_once()
        ui_manager.ui_settings_tab_m.save_settings_preferences.assert_not_called()
        assert ui_manager._previous_main_tab_index == 1

    @patch("TheAntFarm.ui_manager.ui_manager.QMessageBox")
    def test_cancel_stays(self, mock_msgbox):
        ui_manager, mock_ui = self.setup_ui_manager(settings_tab_index=2, previous_index=2, dirty=True)

        mock_dialog = MagicMock()
        mock_msgbox.return_value = mock_dialog

        save_btn = MagicMock()
        discard_btn = MagicMock()
        cancel_btn = MagicMock()
        mock_dialog.addButton.side_effect = [save_btn, discard_btn, cancel_btn]
        mock_dialog.clickedButton.return_value = cancel_btn

        ui_manager._on_main_tab_changed(1)

        mock_ui.main_tab_widget.setCurrentIndex.assert_called_once_with(2)
        assert ui_manager._previous_main_tab_index == 2


class TestStyleActions:
    """Dark and Light are exclusive and also set the background of the three canvases."""

    @staticmethod
    def _ui_manager(style_manager):
        from TheAntFarm.ui_manager.ui_manager import UiManager

        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = MagicMock()
        ui_manager.main_win = MagicMock()
        ui_manager.style_manager = style_manager
        ui_manager.vis_layer = MagicMock()
        ui_manager.ctrl_layer = MagicMock()
        ui_manager.vis_align_layer = MagicMock()
        ui_manager.ui_settings_tab_m = MagicMock()
        return ui_manager

    @staticmethod
    def _trigger(action):
        for call in action.triggered.connect.call_args_list:
            call.args[0]()

    def _layers(self, ui_manager):
        return [ui_manager.vis_layer, ui_manager.ctrl_layer, ui_manager.vis_align_layer]

    @patch("TheAntFarm.ui_manager.ui_manager.QActionGroup")
    def test_dark_sets_the_dark_background_on_every_canvas(self, mock_group):
        ui_manager = self._ui_manager(MagicMock())

        ui_manager.make_style_action_mutually_exclusive()
        self._trigger(ui_manager.ui.actionDark)

        for layer in self._layers(ui_manager):
            layer.set_dark_background.assert_called_once_with(True)
        ui_manager.ui_settings_tab_m.set_dark_theme.assert_called_once_with(True)

    @patch("TheAntFarm.ui_manager.ui_manager.QActionGroup")
    def test_light_sets_the_light_background_on_every_canvas(self, mock_group):
        ui_manager = self._ui_manager(MagicMock())

        ui_manager.make_style_action_mutually_exclusive()
        self._trigger(ui_manager.ui.actionLight)

        for layer in self._layers(ui_manager):
            layer.set_dark_background.assert_called_once_with(False)
        ui_manager.ui_settings_tab_m.set_dark_theme.assert_called_once_with(False)

    @patch("TheAntFarm.ui_manager.ui_manager.QActionGroup")
    def test_actions_are_exclusive_and_given_to_the_style_manager(self, mock_group):
        style_manager = MagicMock()
        ui_manager = self._ui_manager(style_manager)

        ui_manager.make_style_action_mutually_exclusive()

        mock_group.return_value.setExclusive.assert_called_once_with(True)
        style_manager.connect_palette_actions.assert_called_once_with(
            ui_manager.ui.actionDark, ui_manager.ui.actionLight
        )

    @patch("TheAntFarm.ui_manager.ui_manager.QActionGroup")
    def test_without_style_manager_nothing_is_connected(self, mock_group):
        ui_manager = self._ui_manager(None)

        ui_manager.make_style_action_mutually_exclusive()

        ui_manager.ui.actionDark.triggered.connect.assert_not_called()
        ui_manager.ui.actionLight.triggered.connect.assert_not_called()


class TestSetupThemedIcons:
    """Every button of THEMED_ICONS is given to the style manager with its icon; a missing button is reported."""

    @staticmethod
    def _ui_manager(ui):
        from TheAntFarm.ui_manager.ui_manager import UiManager

        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = ui
        ui_manager.style_manager = MagicMock()
        return ui_manager

    def test_every_themed_button_gets_its_icon(self):
        from TheAntFarm.ui_manager.ui_manager import UiManager

        ui_manager = self._ui_manager(MagicMock())

        ui_manager._setup_themed_icons()

        calls = ui_manager.style_manager.set_themed_icon.call_args_list
        assert [call.args for call in calls] == [
            (getattr(ui_manager.ui, attr), name) for attr, name in UiManager.THEMED_ICONS.items()
        ]

    def test_a_missing_button_is_reported_and_skipped(self, caplog):
        ui_manager = self._ui_manager(object())

        ui_manager._setup_themed_icons()

        ui_manager.style_manager.set_themed_icon.assert_not_called()
        assert "No widget" in caplog.text


class TestSerialErrorThresholds:
    def test_saved_thresholds_are_passed_to_the_control_tab(self, qapp):
        from TheAntFarm.ui_manager.ui_manager import UiManager

        managers = ("VisualLayer", "UiViewLoadLayerTab", "UiCreateJobLayerTab", "UiControlTab", "UiAlignTab")
        patches = [
            patch(f"TheAntFarm.ui_manager.ui_manager.{name}")
            for name in (*managers, "UiSettingsPreferencesTab", "UiAbout")
        ]
        for started in patches:
            started.start()
        try:
            with patch.object(UiManager, "apply_initial_window_settings"):
                manager = UiManager(MagicMock(), MagicMock(), MagicMock(), MagicMock(), MagicMock())
        finally:
            for started in patches:
                started.stop()

        manager.ui_settings_tab_m.serial_error_thresholds_changed_s.connect.assert_called_once_with(
            manager.ui_control_tab_m.apply_serial_error_thresholds
        )
