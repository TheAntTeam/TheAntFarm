import logging

from PySide6.QtCore import QEvent, Qt, QTimer, Signal
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QSizePolicy, QToolButton, QWidget


class LogConsoleBar(QWidget):
    """Fields to filter what the log console displays and to search in it (see ``LogConsole``)."""

    filter_changed = Signal(int, str)  # lowest level displayed, text
    search_changed = Signal(str)
    find_requested = Signal(bool)  # True to search backwards

    TYPING_DELAY_MS = 200  # a long log is not filtered again at each key

    LEVELS = (
        ("All levels", logging.NOTSET),
        ("Info and above", logging.INFO),
        ("Warning and above", logging.WARNING),
        ("Error and above", logging.ERROR),
        ("Critical", logging.CRITICAL),
    )

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

        self.level_cb = QComboBox()
        for text, level in self.LEVELS:
            self.level_cb.addItem(text, level)
        self.level_cb.setToolTip(
            "Levels displayed, among the messages collected.\nConsole > Set Level chooses which messages are collected."
        )
        self.filter_le = self._make_field("Filter", "Display only the messages with this text")
        self.search_le = self._make_field("Search", "Enter: next match, Shift+Enter: previous match")
        self.previous_tb = self._make_button(Qt.UpArrow, "Previous match (Shift+Enter)")
        self.next_tb = self._make_button(Qt.DownArrow, "Next match (Enter)")
        self.result_la = QLabel()
        self.result_la.setMinimumWidth(self.result_la.fontMetrics().horizontalAdvance("Not found"))

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.level_cb)
        layout.addWidget(self.filter_le, 1)
        layout.addSpacing(12)
        layout.addWidget(self.search_le, 1)
        self.detach_tb = QToolButton()  # its text and its action are those of the menu entry
        for widget in (self.previous_tb, self.next_tb, self.result_la, self.detach_tb):
            layout.addWidget(widget)

        self._filter_timer = self._make_timer(self._emit_filter)
        self._search_timer = self._make_timer(self._emit_search)
        self.level_cb.currentIndexChanged.connect(self._emit_filter)
        self.filter_le.textChanged.connect(self._filter_timer.start)
        self.filter_le.returnPressed.connect(self._emit_filter)
        self.search_le.textChanged.connect(self._search_timer.start)
        self.search_le.installEventFilter(self)
        self.previous_tb.clicked.connect(lambda: self._find(True))
        self.next_tb.clicked.connect(lambda: self._find(False))

    def focus_search(self) -> None:
        self.search_le.setFocus(Qt.ShortcutFocusReason)
        self.search_le.selectAll()

    def show_result(self, found: bool) -> None:
        """Say when the searched text is not in the messages displayed."""
        self.result_la.setText("" if found or not self.search_le.text() else "Not found")

    def eventFilter(self, watched, event) -> bool:
        if watched is self.search_le and event.type() == QEvent.KeyPress:
            if event.key() in (Qt.Key_Return, Qt.Key_Enter):
                self._find(bool(event.modifiers() & Qt.ShiftModifier))
                return True
            if event.key() == Qt.Key_Escape:
                self.search_le.clear()
                return True
        return super().eventFilter(watched, event)

    def _find(self, backward: bool) -> None:
        if self._search_timer.isActive():
            self._emit_search()  # the text just typed: this already goes to its first match
        else:
            self.find_requested.emit(backward)

    def _emit_filter(self) -> None:
        self._filter_timer.stop()
        self.filter_changed.emit(self.level_cb.currentData(), self.filter_le.text())

    def _emit_search(self) -> None:
        self._search_timer.stop()
        self.search_changed.emit(self.search_le.text())

    def _make_timer(self, slot) -> QTimer:
        timer = QTimer(self)
        timer.setSingleShot(True)
        timer.setInterval(self.TYPING_DELAY_MS)
        timer.timeout.connect(slot)
        return timer

    @staticmethod
    def _make_field(placeholder: str, tooltip: str) -> QLineEdit:
        field = QLineEdit()
        field.setPlaceholderText(placeholder)
        field.setToolTip(tooltip)
        field.setClearButtonEnabled(True)
        return field

    @staticmethod
    def _make_button(arrow, tooltip: str) -> QToolButton:
        button = QToolButton()
        button.setArrowType(arrow)
        button.setToolTip(tooltip)
        return button
