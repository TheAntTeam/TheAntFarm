from typing import Dict

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from .settings_descriptions import SETTINGS_DESCRIPTIONS, SettingDescription


class UiSettingsHelp(QObject):
    """Panel beside the pages of the Settings/Preferences tab that explains the setting under the mouse.

    It follows the keyboard focus too. The last description stays when the mouse leaves the setting.
    """

    HINT = "Move the mouse over a setting to see what it does."
    WARNING_COLOR = "#E67E22"  # readable on the dark and on the light theme
    MIN_WIDTH = 280
    # Focus that comes back by itself, when a window or a drop-down list closes, does not choose a setting
    IGNORED_FOCUS_REASONS = (Qt.ActiveWindowFocusReason, Qt.PopupFocusReason)

    def __init__(self, ui):
        """
        Add the panel to the Settings/Preferences tab and watch the widgets of the described settings.

        Parameters
        ----------
        ui: Ui_MainWindow
            User interface object. Contains all user interface's children objects.
        """
        super().__init__(ui.settings_tab)
        self.descriptions: Dict[QObject, SettingDescription] = {}

        self.frame = QFrame()
        self.frame.setFrameShape(QFrame.StyledPanel)
        self.frame.setMinimumWidth(self.MIN_WIDTH)
        self.text_la = QLabel(self.HINT)
        self.text_la.setTextFormat(Qt.RichText)
        self.text_la.setWordWrap(True)
        self.text_la.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        frame_layout = QVBoxLayout(self.frame)
        frame_layout.setContentsMargins(12, 12, 12, 12)
        frame_layout.addWidget(self.text_la)

        # The panel is added here and not in the .ui file: it shares the row of the pages, above the buttons
        tab_layout = ui.settings_tab.layout()
        index = tab_layout.indexOf(ui.settings_sub_tab)
        tab_layout.removeWidget(ui.settings_sub_tab)
        row = QHBoxLayout()
        row.addWidget(ui.settings_sub_tab, 3)
        row.addWidget(self.frame, 2)
        tab_layout.insertLayout(index, row, 1)

        for description in SETTINGS_DESCRIPTIONS:
            for name in description.widgets:
                widget = getattr(ui, name)
                widget.setToolTip("")  # the panel already says it
                widget.installEventFilter(self)
                self.descriptions[widget] = description

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        """Show the description of the setting that the mouse enters or that gets the keyboard focus."""
        chosen = event.type() == QEvent.Enter or (
            event.type() == QEvent.FocusIn and event.reason() not in self.IGNORED_FOCUS_REASONS
        )
        if chosen and watched in self.descriptions:
            self.text_la.setText(self.to_html(self.descriptions[watched]))
        return False

    @classmethod
    def to_html(cls, description: SettingDescription) -> str:
        """Return the content of the panel for ``description``."""
        parts = [f"<h3>{description.title}</h3>", f"<p>{description.text}</p>"]
        if description.warning:
            parts.append(f'<p><b style="color:{cls.WARNING_COLOR}">Warning:</b> {description.warning}</p>')
        if description.default is not None:
            default = cls.format_default(description.default)
            parts.append(f"<p><b>Default:</b> {default} {description.unit}".rstrip() + "</p>")
        return "".join(parts)

    @staticmethod
    def format_default(value) -> str:
        """Return a default value as the user reads it: on/off for a check box, no useless decimals."""
        if isinstance(value, bool):
            return "on" if value else "off"
        if isinstance(value, float):
            return f"{value:g}"
        return str(value)
