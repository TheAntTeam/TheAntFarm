"""The console of the application log: colours of each theme, zoom and format of the lines."""

import configparser
import logging
import sys
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QColor, QPalette, QTextCursor, QWheelEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMainWindow

from TheAntFarm.log_console import LogConsole
from TheAntFarm.log_manager import LogHandler
from TheAntFarm.settings_manager.settings_app import AppSettingsHandler
from TheAntFarm.style_manager import StyleManager
from TheAntFarm.ui_manager.ui_manager import UiManager


@pytest.fixture
def console(qapp):
    console = LogConsole()
    console.setMaximumBlockCount(20000)
    console.resize(600, 120)
    console.show()
    qapp.processEvents()
    yield console
    console.deleteLater()


def lines(console):
    """The text and the colour of each block."""
    result = []
    block = console.document().begin()
    while block.isValid():
        result.append((block.text(), block.begin().fragment().charFormat().foreground().color().name()))
        block = block.next()
    return result


def turn_wheel(console, delta, modifiers=Qt.ControlModifier):
    position = QPointF(5, 5)
    event = QWheelEvent(position, position, QPoint(), QPoint(0, delta), Qt.NoButton, modifiers, Qt.NoScrollPhase, False)
    QApplication.sendEvent(console.viewport(), event)


def contrast(first, second):
    def luminance(color):
        channels = [
            v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
            for v in (color.redF(), color.greenF(), color.blueF())
        ]
        return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]

    dark, light = sorted((luminance(first), luminance(second)))
    return (light + 0.05) / (dark + 0.05)


class TestColors:
    @pytest.mark.parametrize("dark", [True, False])
    def test_every_level_is_readable_on_the_background_of_the_theme(self, dark):
        app = MagicMock()
        style_manager = StyleManager(app)
        (style_manager.set_dark_palette if dark else style_manager.set_light_palette)()
        background = app.setPalette.call_args.args[0].color(QPalette.Base)

        for color in (LogConsole.DARK_COLORS if dark else LogConsole.LIGHT_COLORS).values():
            assert contrast(QColor(color), background) >= 4.5
        placeholder = app.setPalette.call_args.args[0].color(QPalette.PlaceholderText)
        assert contrast(placeholder, background) >= 4.5

    def test_a_theme_change_colours_the_messages_already_shown(self, console):
        console.append_message(logging.INFO, "first")
        console.append_message(logging.ERROR, "second\n  File x\nthird")
        dark = lines(console)

        console.set_dark_theme(False)

        light = lines(console)
        assert [text for text, _ in light] == [text for text, _ in dark] == ["first", "second", "  File x", "third"]
        info, error = LogConsole.LIGHT_COLORS[logging.INFO], LogConsole.LIGHT_COLORS[logging.ERROR]
        assert [color for _, color in light] == [info, error, error, error]

    def test_a_theme_change_of_an_empty_console(self, console):
        console.set_dark_theme(False)

        assert console.toPlainText() == ""

    def test_the_same_theme_again_keeps_the_text_and_the_selection(self, console):
        console.append_message(logging.INFO, "first")
        console.selectAll()

        console.set_dark_theme(True)

        assert console.textCursor().selectedText() == "first"

    def test_a_theme_change_keeps_the_scroll_position(self, console):
        for number in range(100):
            console.append_message(logging.INFO, f"line {number}")
        scroll_bar = console.verticalScrollBar()

        console.set_dark_theme(False)
        assert scroll_bar.value() == scroll_bar.maximum() > 0

        scroll_bar.setValue(10)
        console.set_dark_theme(True)
        assert scroll_bar.value() == 10

    def test_markup_and_unknown_levels_are_shown_as_plain_text(self, console):
        console.append_message(5, "<Idle|MPos:0> &lt; a  b")

        assert console.toPlainText() == "<Idle|MPos:0> &lt; a  b"


class TestZoom:
    def test_steps_and_reset(self, console):
        size = console.font().pointSizeF()
        zooms = []
        console.zoom_changed.connect(zooms.append)

        console.zoom_in()
        console.zoom_in()
        assert console.font().pointSizeF() == size + 2
        console.zoom_out()
        assert console.font().pointSizeF() == size + 1
        console.reset_zoom()
        assert console.font().pointSizeF() == size
        assert zooms == [1, 2, 1, 0]

    def test_limits(self, console):
        console.set_zoom(1000)
        assert console.zoom == LogConsole.ZOOM_MAX
        console.set_zoom(-1000)
        assert console.zoom == LogConsole.ZOOM_MIN
        assert console.font().pointSizeF() >= LogConsole.MIN_POINT_SIZE

    def test_the_last_line_stays_visible(self, console, qapp):
        for number in range(100):
            console.append_message(logging.INFO, f"line {number}")

        console.set_zoom(8)
        qapp.processEvents()

        assert console.verticalScrollBar().value() == console.verticalScrollBar().maximum()

    def test_the_zoom_does_not_leave_the_line_being_read(self, console, qapp):
        for number in range(100):
            console.append_message(logging.INFO, f"line {number}")
        console.verticalScrollBar().setValue(10)

        console.set_zoom(8)
        qapp.processEvents()

        assert console.verticalScrollBar().value() == 10

    def test_ctrl_and_wheel(self, console):
        turn_wheel(console, 120)
        assert console.zoom == 1
        turn_wheel(console, -240)
        assert console.zoom == -1

    def test_the_small_steps_of_a_touchpad_add_up(self, console):
        for _ in range(3):
            turn_wheel(console, 30)
        assert console.zoom == 0
        turn_wheel(console, 30)
        assert console.zoom == 1

    def test_the_wheel_alone_scrolls(self, console):
        for number in range(100):
            console.append_message(logging.INFO, f"line {number}")
        end = console.verticalScrollBar().value()

        turn_wheel(console, 120, Qt.NoModifier)

        assert console.zoom == 0
        assert console.verticalScrollBar().value() < end


class TestWindow:
    @pytest.fixture
    def ui_manager(self, qapp):
        from ui_the_ant_farm import Ui_MainWindow

        window = QMainWindow()
        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = Ui_MainWindow()
        ui_manager.ui.setupUi(window)
        ui_manager.main_win = window
        ui_manager._add_console_panel()
        yield ui_manager
        window.deleteLater()

    def test_the_saved_zoom_is_restored_and_the_menu_changes_it(self, ui_manager):
        settings = MagicMock(console_zoom=3)
        ui = ui_manager.ui

        ui_manager._setup_console_zoom(settings)

        assert ui.logging_plain_te.zoom == 3
        ui.action_console_zoom_in.trigger()
        assert settings.console_zoom == 4
        ui.action_console_zoom_out.trigger()
        ui.action_console_zoom_out.trigger()
        assert settings.console_zoom == 2
        ui.action_console_reset_zoom.trigger()
        assert settings.console_zoom == 0

    @pytest.mark.parametrize("visible", [True, False])
    def test_the_zoom_entries_need_the_console(self, ui_manager, visible):
        ui = ui_manager.ui
        ui.actionHide_Show_Console.setChecked(visible)

        ui_manager.hide_show_console()

        for action in (ui.action_console_zoom_in, ui.action_console_zoom_out, ui.action_console_reset_zoom):
            assert action.isEnabled() is visible

    def test_a_log_record_reaches_the_console(self, ui_manager):
        record = logging.LogRecord("name", logging.WARNING, "path", 1, "Door open", None, None)

        ui_manager.update_logging_status("Door open", record)

        color = LogConsole.DARK_COLORS[logging.WARNING]
        assert lines(ui_manager.ui.logging_plain_te) == [("Door open", color)]


class TestLineFormat:
    def test_time_level_and_message(self):
        handler = LogHandler(lambda status, record: None)
        handler.set_handler_features()
        record = logging.LogRecord("name", logging.INFO, "path", 1, "Threads %s", ("started",), None)

        time, level, message = handler.format(record).split(None, 2)

        assert len(time) == len("22:16:39") and time.count(":") == 2
        assert (level, message) == ("INFO", "Threads started")

    def test_a_traceback_is_kept(self):
        handler = LogHandler(lambda status, record: None)
        handler.set_handler_features()
        try:
            raise ValueError("bad value")
        except ValueError:
            record = logging.LogRecord("name", logging.ERROR, "path", 1, "Failed", None, sys.exc_info())

        assert "ValueError: bad value" in handler.format(record)


class TestZoomSetting:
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

    def test_the_zoom_is_written_and_read_again(self, app_settings):
        app_settings.read_all_app_settings()
        assert app_settings.console_zoom == 0
        app_settings.console_zoom = 5
        app_settings.write_all_app_settings()
        app_settings.console_zoom = 0

        config = configparser.ConfigParser()
        config.read(app_settings.app_config_path)
        assert config["GENERAL"]["console_zoom"] == "5"

    @pytest.mark.parametrize("saved, zoom", [("7", 7), ("large", 0)])
    def test_the_saved_value_is_checked(self, app_settings, saved, zoom):
        config = configparser.ConfigParser()
        config["GENERAL"] = {"console_zoom": saved}
        with open(app_settings.app_config_path, "w") as config_file:
            config.write(config_file)

        app_settings.read_all_app_settings()

        assert app_settings.console_zoom == zoom


MESSAGES = (
    (logging.DEBUG, "TX: G1 X1"),
    (logging.INFO, "Threads started"),
    (logging.ERROR, "ALARM:1\nTraceback"),
    (logging.INFO, "Machine homed"),
    (logging.WARNING, "Alarm cleared"),
)


@pytest.fixture
def filled(console):
    for level, text in MESSAGES:
        console.append_message(level, text)
    return console


class TestFilter:
    @pytest.mark.parametrize(
        "level, text, expected",
        [
            (logging.WARNING, "", ["ALARM:1", "Traceback", "Alarm cleared"]),
            (logging.NOTSET, "alarm", ["ALARM:1", "Traceback", "Alarm cleared"]),
            (logging.ERROR, "alarm", ["ALARM:1", "Traceback"]),
            (logging.NOTSET, "no such text", [""]),
        ],
    )
    def test_only_the_matching_messages_are_displayed(self, filled, level, text, expected):
        filled.set_filter(level, text)

        assert filled.toPlainText().split("\n") == expected

    def test_the_same_filter_again_keeps_the_selection(self, filled):
        filled.set_search("homed")

        filled.set_filter(logging.NOTSET, "")

        assert filled.textCursor().selectedText() == "homed"

    def test_hidden_messages_come_back(self, filled):
        everything = filled.toPlainText()
        filled.set_filter(logging.CRITICAL, "")
        filled.append_message(logging.INFO, "arrived while hidden")

        assert filled.toPlainText() == ""
        filled.set_filter(logging.NOTSET, "")
        assert filled.toPlainText() == everything + "\narrived while hidden"

    def test_new_messages_and_a_theme_change_follow_the_filter(self, filled):
        filled.set_filter(logging.ERROR, "")
        filled.append_message(logging.INFO, "hidden")
        filled.append_message(logging.ERROR, "error:9")
        filled.set_dark_theme(False)

        assert filled.toPlainText().split("\n") == ["ALARM:1", "Traceback", "error:9"]

    @pytest.fixture
    def long_log(self, console):
        for number in range(300):
            console.append_message(logging.ERROR if number == 100 else logging.INFO, f"line {number}\nmore")
        return console

    def test_a_match_found_in_the_filtered_messages_stays_in_view(self, long_log, qapp):
        long_log.set_filter(logging.ERROR, "")
        assert long_log.set_search("more")

        long_log.set_filter(logging.NOTSET, "")
        qapp.processEvents()

        assert long_log.firstVisibleBlock().text() == "line 100"

    def test_the_first_message_in_view_stays_in_view(self, long_log, qapp):
        long_log.verticalScrollBar().setValue(80)

        long_log.set_filter(logging.NOTSET, "line")
        qapp.processEvents()

        assert long_log.firstVisibleBlock().text() == "line 40"

    def test_the_end_is_still_followed(self, long_log, qapp):
        long_log.set_filter(logging.INFO, "")
        qapp.processEvents()

        assert long_log.verticalScrollBar().value() == long_log.verticalScrollBar().maximum()

    def test_the_place_is_kept_when_the_console_is_full(self, console, qapp):
        console.setMaximumBlockCount(50)
        for number in range(80):
            console.append_message(logging.INFO, f"line {number}")
        console.verticalScrollBar().setValue(20)
        line = console.firstVisibleBlock().text()

        console.set_filter(logging.INFO, "")
        qapp.processEvents()

        assert console.firstVisibleBlock().text() == line

    def test_a_line_whose_message_is_no_longer_kept(self, qapp, monkeypatch):
        monkeypatch.setattr(LogConsole, "MAX_MESSAGES", 30)
        console = LogConsole()
        console.resize(600, 120)
        console.show()
        for number in range(60):
            console.append_message(logging.INFO, f"line {number}")
        console.verticalScrollBar().setValue(5)

        console.set_filter(logging.INFO, "")
        qapp.processEvents()

        assert console.firstVisibleBlock().text() == "line 30"


class TestSearch:
    @staticmethod
    def _highlighted(console):
        result = []
        block = console.document().begin()
        while block.isValid():
            result += [block.text()[f.start : f.start + f.length] for f in block.layout().formats()]
            block = block.next()
        return result

    def test_every_match_is_highlighted_also_in_new_messages(self, filled):
        filled.set_search("alarm")
        filled.append_message(logging.INFO, "Alarm (again)")
        assert self._highlighted(filled) == ["ALARM", "Alarm", "Alarm"]

        filled.set_search("(")
        assert self._highlighted(filled) == ["("]
        filled.set_search("")
        assert self._highlighted(filled) == []

    def test_next_and_previous_go_round(self, filled):
        filled.moveCursor(QTextCursor.Start)

        def selected():
            return filled.textCursor().selectedText()

        assert filled.set_search("alarm") and selected() == "ALARM"
        assert filled.find_match() and selected() == "Alarm"
        assert filled.find_match() and selected() == "ALARM"
        assert filled.find_match(backward=True) and selected() == "Alarm"

    def test_typing_more_letters_stays_on_the_same_match(self, filled):
        filled.moveCursor(QTextCursor.Start)
        filled.set_search("alarm")
        filled.set_search("alarm:")

        assert filled.textCursor().selectedText() == "ALARM:"

    def test_a_new_search_starts_from_the_lines_in_view(self, console):
        for number in range(100):
            console.append_message(logging.INFO, f"line {number}")
        console.verticalScrollBar().setValue(50)

        console.set_search("line")

        assert console.textCursor().block().text() == "line 50"

    def test_clearing_the_search_does_not_scroll(self, console):
        for number in range(100):
            console.append_message(logging.INFO, f"line {number}")
        console.set_search("line 3")
        console.verticalScrollBar().setValue(60)

        assert not console.set_search("")
        assert not console.find_match()
        assert console.verticalScrollBar().value() == 60

    def test_nothing_found_does_not_scroll(self, console):
        for number in range(100):
            console.append_message(logging.INFO, f"line {number}")
        console.verticalScrollBar().setValue(10)

        assert not console.set_search("no such text")
        assert console.verticalScrollBar().value() == 10


class TestBar:
    @pytest.fixture
    def window(self, qapp):
        from ui_the_ant_farm import Ui_MainWindow

        window = QMainWindow()
        ui_manager = UiManager.__new__(UiManager)
        ui_manager.ui = Ui_MainWindow()
        ui_manager.ui.setupUi(window)
        ui_manager.main_win = window
        ui_manager._add_console_panel()
        ui_manager.hide_show_console()
        for level, text in MESSAGES:
            ui_manager.ui.logging_plain_te.append_message(level, text)
        yield ui_manager.ui
        window.deleteLater()

    def test_it_is_added_when_the_window_is_built(self, qapp):
        from ui_the_ant_farm import Ui_MainWindow

        module = "TheAntFarm.ui_manager.ui_manager"
        parts = ("VisualLayer", "UiViewLoadLayerTab", "UiCreateJobLayerTab", "UiControlTab", "UiAlignTab")
        parts += ("UiSettingsPreferencesTab", "UiAbout")
        main_window = QMainWindow()
        ui = Ui_MainWindow()
        ui.setupUi(main_window)
        with patch.multiple(module, **{name: MagicMock() for name in parts}):
            with patch.object(UiManager, "apply_initial_window_settings"):
                UiManager(main_window, ui, MagicMock(), MagicMock(), MagicMock())

        assert ui.status_bar.isAncestorOf(ui.log_console_panel.bar)
        main_window.deleteLater()

    def test_the_smallest_window_has_room_for_the_machine_column(self, window, qapp):
        window.main_tab_widget.setCurrentWidget(window.control_tab)
        window.action_console_search.trigger()
        main_window = window.central_widget.window()
        main_window.resize(main_window.minimumSize())
        main_window.show()
        qapp.processEvents()

        assert window.log_console_panel.bar.isVisible()
        assert window.connection_box.height() >= window.connection_box.sizeHint().height()

    def test_the_level_filters_at_once(self, window):
        bar = window.log_console_panel.bar
        bar.level_cb.setCurrentIndex(bar.level_cb.findData(logging.ERROR))

        assert window.logging_plain_te.toPlainText() == "ALARM:1\nTraceback"

    def test_the_text_filters_after_a_pause_or_with_enter(self, window, qtbot):
        console, bar = window.logging_plain_te, window.log_console_panel.bar
        everything = console.toPlainText()
        bar.filter_le.setText("homed")
        assert console.toPlainText() == everything
        qtbot.waitUntil(lambda: console.toPlainText() == "Machine homed", timeout=3000)

        bar.filter_le.setText("cleared")
        QTest.keyClick(bar.filter_le, Qt.Key_Return)
        assert console.toPlainText() == "Alarm cleared"

    def test_search_keys_and_buttons(self, window):
        console, bar = window.logging_plain_te, window.log_console_panel.bar

        def line():
            return console.textCursor().block().text()

        console.moveCursor(QTextCursor.Start)
        bar.search_le.setText("alarm")
        QTest.keyClick(bar.search_le, Qt.Key_Return)
        assert line() == "ALARM:1"
        QTest.keyClick(bar.search_le, Qt.Key_Return)
        assert line() == "Alarm cleared"
        QTest.keyClick(bar.search_le, Qt.Key_Return, Qt.ShiftModifier)
        assert line() == "ALARM:1"
        bar.next_tb.click()
        assert line() == "Alarm cleared"
        bar.previous_tb.click()
        assert line() == "ALARM:1"

    def test_not_found_is_said_and_escape_clears(self, window, qtbot):
        bar = window.log_console_panel.bar
        bar.search_le.setText("no such text")
        qtbot.waitUntil(lambda: bar.result_la.text() == "Not found", timeout=3000)

        QTest.keyClick(bar.search_le, Qt.Key_Escape)

        assert bar.search_le.text() == ""
        qtbot.waitUntil(lambda: bar.result_la.text() == "", timeout=3000)

    def test_the_search_entry_shows_a_hidden_console(self, window):
        assert window.log_console_panel.bar.isHidden()

        window.action_console_search.trigger()

        assert window.actionHide_Show_Console.isChecked()
        assert not window.log_console_panel.bar.isHidden() and not window.logging_plain_te.isHidden()

        window.log_console_panel.bar.search_le.setText("old")
        window.action_console_search.trigger()
        assert window.log_console_panel.bar.search_le.selectedText() == "old"
