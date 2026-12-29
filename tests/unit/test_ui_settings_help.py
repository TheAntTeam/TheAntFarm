import pytest
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QFocusEvent
from PySide6.QtWidgets import QAbstractButton, QAbstractSpinBox, QApplication, QComboBox, QLabel, QMainWindow, QWidget

# Titles of groups of settings and column headers, which are not a setting of their own
SECTION_LABELS = {
    "layer_colors_section_la_2",
    "jobs_common_settings_section_la",
    "probe_settings_section_la",
    "feedrates_section_la",
    "tool_change_procedure_section_la",
    "alignment_drill_section_la",
    "alignment_camera_tool_offset_section_la",
    "x_la",
    "y_la",
    "z_la",
}


@pytest.fixture
def ui(qapp):
    from ui_the_ant_farm import Ui_MainWindow

    window = QMainWindow()
    form = Ui_MainWindow()
    form.setupUi(window)
    yield form
    window.deleteLater()


@pytest.fixture
def settings_help(ui):
    from TheAntFarm.ui_manager.ui_settings_help import UiSettingsHelp

    return UiSettingsHelp(ui)


def enter(widget):
    QApplication.sendEvent(widget, QEvent(QEvent.Enter))


def focus(widget, reason):
    QApplication.sendEvent(widget, QFocusEvent(QEvent.FocusIn, reason))


def test_every_setting_of_the_pages_is_described(ui, settings_help):
    """A setting added to the tab without a description fails here."""
    kinds = (QAbstractButton, QAbstractSpinBox, QComboBox, QLabel)
    pages = (ui.application_settings_tab, ui.jobs_machine_settings_tab, ui.alignment_settings_tab)
    names = {
        widget.objectName()
        for page in pages
        for widget in page.findChildren(QWidget)
        if isinstance(widget, kinds) and widget.objectName() and not widget.objectName().startswith("qt_")
    }
    assert names - {widget.objectName() for widget in settings_help.descriptions} == SECTION_LABELS


def test_each_widget_belongs_to_one_description():
    from TheAntFarm.ui_manager.settings_descriptions import SETTINGS_DESCRIPTIONS

    names = [name for description in SETTINGS_DESCRIPTIONS for name in description.widgets]
    assert len(names) == len(set(names))


def test_the_panel_starts_with_a_hint(settings_help):
    assert settings_help.text_la.text() == settings_help.HINT


def test_the_panel_is_beside_the_pages_and_above_the_buttons(ui, settings_help):
    tab_layout = ui.settings_tab.layout()
    row = tab_layout.itemAt(0).layout()
    assert [row.itemAt(i).widget() for i in range(row.count())] == [ui.settings_sub_tab, settings_help.frame]
    assert tab_layout.itemAt(1).layout() is ui.horizontalLayout_16


@pytest.mark.parametrize("name", ["safe_z_la", "safe_z_dsb"])
def test_hovering_the_label_or_the_field_shows_the_description(ui, settings_help, name):
    enter(getattr(ui, name))
    text = settings_help.text_la.text()
    assert "Safe Z MPos" in text
    assert "Warning:" in text
    assert "-1 mm</p>" in text


def test_a_disabled_setting_is_described_too(ui, settings_help):
    ui.tool_setter_x_dsb.setEnabled(False)
    enter(ui.tool_setter_x_dsb)
    assert "Position of the fixed tool setter" in settings_help.text_la.text()


def test_the_description_stays_when_the_mouse_leaves(ui, settings_help):
    enter(ui.safe_z_dsb)
    QApplication.sendEvent(ui.safe_z_dsb, QEvent(QEvent.Leave))
    assert "Safe Z MPos" in settings_help.text_la.text()


def test_the_keyboard_focus_shows_the_description(ui, settings_help):
    focus(ui.feedrate_z_dsb, Qt.TabFocusReason)
    assert "Z feedrate" in settings_help.text_la.text()


@pytest.mark.parametrize("reason", [Qt.ActiveWindowFocusReason, Qt.PopupFocusReason])
def test_focus_given_back_by_a_window_does_not_change_the_description(ui, settings_help, reason):
    enter(ui.safe_z_dsb)
    focus(ui.feedrate_z_dsb, reason)
    assert "Safe Z MPos" in settings_help.text_la.text()


def test_a_button_has_no_default(ui, settings_help):
    enter(ui.get_tool_probe_pb)
    text = settings_help.text_la.text()
    assert "Get Tool Probe Position" in text
    assert "Default:" not in text


def test_the_tooltips_do_not_repeat_the_panel(settings_help):
    assert not [widget.objectName() for widget in settings_help.descriptions if widget.toolTip()]


@pytest.mark.parametrize("value, shown", [(True, "on"), (False, "off"), (300.0, "300"), (1.5, "1.5"), ("wcs", "wcs")])
def test_format_default(value, shown):
    from TheAntFarm.ui_manager.ui_settings_help import UiSettingsHelp

    assert UiSettingsHelp.format_default(value) == shown


def test_the_panel_does_not_make_the_window_wider(ui, settings_help):
    """The settings and the panel fit in the default window (1160 px, less the margins of the tab)."""
    assert ui.settings_tab.minimumSizeHint().width() <= 1100
