"""The place of the log console: under the tabs with a border to drag, or in a window of its own."""

import base64
import configparser
import logging
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QMainWindow

from TheAntFarm.settings_manager.settings_app import AppSettingsHandler
from TheAntFarm.ui_manager.ui_manager import UiManager


def build(**settings):
    """The window of the application with its console shown, without the other parts of the interface."""
    from ui_the_ant_farm import Ui_MainWindow

    window = QMainWindow()
    manager = UiManager.__new__(UiManager)
    manager.main_win = window
    manager.ui = Ui_MainWindow()
    manager.ui.setupUi(window)
    manager._add_console_panel()
    saved = {"console_detached": False, "console_height": 110, "console_window_geometry": "", **settings}
    manager.settings = MagicMock(app_settings=SimpleNamespace(**saved))
    manager.ui_create_job_m = MagicMock()
    manager.ui.log_console_panel.restore(*saved.values())
    manager._show_console(True)
    window.resize(1300, 1100)
    return manager


@pytest.fixture
def start(qapp):
    managers = []

    def _start(**settings):
        manager = build(**settings)
        managers.append(manager)
        manager.main_win.show()
        qapp.processEvents()
        return manager

    yield _start
    for manager in managers:
        manager.ui.log_console_panel.window.hide()
        manager.main_win.hide()
        manager.main_win.deleteLater()
    qapp.processEvents()


def drag_border(manager, distance):
    """Drag the border above the console up by ``distance`` pixels."""
    splitter = manager.ui.log_console_panel.splitter
    splitter.moveSplitter(splitter.sizes()[0] - distance, 1)


class TestUnderTheTabs:
    def test_the_saved_height_is_restored(self, start):
        assert start(console_height=250).ui.logging_plain_te.height() == 250

    def test_dragging_the_border_changes_the_height_and_saves_it(self, start):
        manager = start()

        drag_border(manager, 60)
        manager.save_all_settings()

        assert manager.ui.logging_plain_te.height() == 170
        assert manager.settings.app_settings.console_height == 170

    def test_the_console_and_the_tabs_cannot_be_dragged_away(self, start):
        manager = start()
        console, tabs = manager.ui.logging_plain_te, manager.ui.main_tab_widget

        drag_border(manager, -1000)
        assert console.height() == console.minimumHeight()
        drag_border(manager, 5000)
        assert tabs.height() >= tabs.minimumSizeHint().height()

    def test_a_taller_window_gives_its_space_to_the_tabs(self, start, qapp):
        manager = start()

        manager.main_win.resize(1300, 1250)
        qapp.processEvents()

        assert manager.ui.logging_plain_te.height() == 110

    def test_hiding_and_showing_keeps_the_height(self, start, qapp):
        manager = start(console_height=200)
        manager._show_console(False)
        qapp.processEvents()
        manager._show_console(True)
        qapp.processEvents()

        assert manager.ui.logging_plain_te.height() == 200

    def test_a_height_that_is_not_valid_is_ignored(self, start):
        assert start(console_height=-5).ui.logging_plain_te.height() == 110


class TestDetached:
    def test_the_console_and_its_fields_go_to_the_window_and_back(self, start, qapp):
        manager = start(console_height=150)
        ui, panel = manager.ui, manager.ui.log_console_panel
        ui.logging_plain_te.append_message(logging.INFO, "Machine homed")
        tabs_height = ui.main_tab_widget.height()

        ui.action_console_detach.trigger()
        qapp.processEvents()

        assert panel.window.isVisible()
        for widget in (ui.logging_plain_te, panel.bar):
            assert widget.isVisible() and widget.window() is panel.window
        assert ui.main_tab_widget.height() > tabs_height
        assert ui.logging_plain_te.toPlainText() == "Machine homed"
        assert ui.action_console_detach.text() == "Attach Console"
        assert panel.bar.detach_tb.text() == "Attach"

        panel.bar.detach_tb.click()
        qapp.processEvents()

        assert not panel.window.isVisible()
        assert ui.status_bar.isAncestorOf(panel.bar) and panel.bar.isVisible()
        assert ui.logging_plain_te.window() is manager.main_win
        assert ui.logging_plain_te.height() == 150
        assert panel.bar.detach_tb.text() == "Detach"

    def test_closing_the_window_hides_the_console(self, start):
        manager = start(console_detached=True)
        ui, panel = manager.ui, manager.ui.log_console_panel

        panel.window.close()

        assert not panel.window.isVisible()
        assert not ui.actionHide_Show_Console.isChecked()
        assert not ui.action_console_detach.isEnabled()

        ui.actionHide_Show_Console.setChecked(True)
        manager.hide_show_console()
        assert panel.detached and panel.window.isVisible()

    def test_a_hidden_console_stays_hidden_at_startup(self, qapp):
        manager = build(console_detached=True)
        panel = manager.ui.log_console_panel
        assert not panel.window.isVisible()  # not before the main window

        manager._show_console(False)
        manager.main_win.show()
        qapp.processEvents()

        assert not panel.window.isVisible()
        manager.main_win.hide()
        manager.main_win.deleteLater()

    def test_the_shortcuts_work_in_the_window(self, start, qapp):
        manager = start(console_detached=True)
        ui, panel = manager.ui, manager.ui.log_console_panel
        panel.window.activateWindow()
        qapp.processEvents()

        QTest.keyClick(panel.window, Qt.Key_F, Qt.ControlModifier)
        assert panel.window.focusWidget() is panel.bar.search_le
        QTest.keyClick(panel.window, Qt.Key_0, Qt.ControlModifier)
        QTest.keyClick(panel.window, Qt.Key_F4, Qt.ShiftModifier)
        assert not panel.detached
        assert ui.logging_plain_te.window() is manager.main_win

    def test_the_place_of_the_window_is_saved_and_restored(self, start, qapp):
        manager = start(console_detached=True)
        manager.ui.log_console_panel.window.setGeometry(QRect(60, 70, 620, 310))
        qapp.processEvents()
        manager.save_all_settings()
        saved = vars(manager.settings.app_settings)
        assert saved["console_detached"] is True

        again = start(**saved)

        assert again.ui.log_console_panel.window.geometry() == QRect(60, 70, 620, 310)

    def test_the_place_is_kept_when_the_window_is_not_used(self, start):
        manager = start(console_window_geometry="AAAA")

        manager.save_all_settings()

        assert manager.settings.app_settings.console_window_geometry == "AAAA"

    def test_a_window_saved_on_a_missing_screen_comes_back(self, start, qapp):
        manager = start(console_detached=True)
        window = manager.ui.log_console_panel.window
        window.setGeometry(QRect(6000, 4000, 620, 310))
        qapp.processEvents()
        manager.save_all_settings()
        geometry = manager.settings.app_settings.console_window_geometry
        assert base64.b64decode(geometry)

        again = start(console_detached=True, console_window_geometry=geometry)

        screen = QGuiApplication.primaryScreen().availableGeometry()
        assert screen.contains(again.ui.log_console_panel.window.geometry())


class TestSettings:
    @pytest.fixture
    def app_settings(self, tmp_path):
        config_folder = tmp_path / "configurations"
        config_folder.mkdir()
        main_window = MagicMock()
        main_window.local_path = str(tmp_path)
        for action in ("actionHide_Show_Align_Tab", "actionSettings_Preferences", "actionHide_Show_Console"):
            getattr(main_window.ui, action).isChecked.return_value = False
        main_window.ui.actionDark.isChecked.return_value = True
        return AppSettingsHandler(str(config_folder), main_window)

    def test_the_panel_is_written_and_read_again(self, app_settings):
        app_settings.read_all_app_settings()
        assert (app_settings.console_detached, app_settings.console_height) == (False, 110)
        app_settings.console_detached = True
        app_settings.console_height = 240
        app_settings.console_window_geometry = "AdnQywADAAA="
        app_settings.write_all_app_settings()

        config = configparser.ConfigParser()
        config.read(app_settings.app_config_path)
        general = config["GENERAL"]
        assert general.getboolean("console_detached") is True
        assert general.getint("console_height") == 240
        assert general["console_window_geometry"] == "AdnQywADAAA="
