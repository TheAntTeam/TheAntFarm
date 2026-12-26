import html
import logging
from collections import deque
from typing import Deque, Tuple

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QPlainTextEdit


class LogConsole(QPlainTextEdit):
    """Read-only console of the application log, with colours for each theme and a zoom.

    The messages are kept beside the text, because the colours of the lines already written change with the theme.
    """

    zoom_changed = Signal(int)

    MAX_MESSAGES = 20000
    ZOOM_MIN = -4  # points below the size of the application font
    ZOOM_MAX = 24
    MIN_POINT_SIZE = 5.0

    # Readable on the Base colour of the palettes of StyleManager
    DARK_COLORS = {
        logging.DEBUG: "#a8a8a8",
        logging.INFO: "#9cdcfe",
        logging.WARNING: "#ffb347",
        logging.ERROR: "#ff7b72",
        logging.CRITICAL: "#ff8cff",
    }
    LIGHT_COLORS = {
        logging.DEBUG: "#5f5f5f",
        logging.INFO: "#0b5394",
        logging.WARNING: "#8f4e00",
        logging.ERROR: "#c00000",
        logging.CRITICAL: "#8b008b",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._messages: Deque[Tuple[int, str]] = deque(maxlen=self.MAX_MESSAGES)
        self._dark = True
        self._zoom = 0
        self._wheel_delta = 0
        self._at_end = True
        self.verticalScrollBar().valueChanged.connect(self._note_scroll_position)
        self.verticalScrollBar().rangeChanged.connect(self._stay_at_end)
        self._apply_font()

    @property
    def zoom(self) -> int:
        """Points added to the size of the application font."""
        return self._zoom

    def set_zoom(self, zoom: int) -> None:
        zoom = max(self.ZOOM_MIN, min(self.ZOOM_MAX, zoom))
        changed = zoom != self._zoom
        self._zoom = zoom
        self._apply_font()
        if changed:
            self.zoom_changed.emit(zoom)

    def zoom_in(self) -> None:
        self.set_zoom(self._zoom + 1)

    def zoom_out(self) -> None:
        self.set_zoom(self._zoom - 1)

    def reset_zoom(self) -> None:
        self.set_zoom(0)

    def set_dark_theme(self, dark: bool) -> None:
        """Use the colours of the theme, also for the messages already shown."""
        if dark == self._dark:
            return
        self._dark = dark
        scroll_bar = self.verticalScrollBar()
        position = scroll_bar.value()
        at_end = self._at_end
        self.setPlainText("")
        if self._messages:
            self.appendHtml("".join(self._to_html(level, text) for level, text in self._messages))
        scroll_bar.setValue(scroll_bar.maximum() if at_end else position)

    def append_message(self, level: int, text: str) -> None:
        self._messages.append((level, text))
        self.appendHtml(self._to_html(level, text))

    def wheelEvent(self, event) -> None:
        if not event.modifiers() & Qt.ControlModifier:
            super().wheelEvent(event)
            return
        # A touchpad sends many small steps: one zoom step for each notch of a wheel (120)
        self._wheel_delta += event.angleDelta().y()
        steps = int(self._wheel_delta / 120)
        self._wheel_delta -= steps * 120
        if steps:
            self.set_zoom(self._zoom + steps)
        event.accept()

    def _note_scroll_position(self, value: int) -> None:
        self._at_end = value == self.verticalScrollBar().maximum()

    def _stay_at_end(self, _minimum: int, maximum: int) -> None:
        # Fewer lines fit after a zoom or a resize: without this the last ones are hidden and new ones are not followed
        if self._at_end:
            self.verticalScrollBar().setValue(maximum)

    def _apply_font(self) -> None:
        # Only the family is set at zoom 0: the size follows the one of the window
        font = QFont()
        font.setFamilies(QFontDatabase.systemFont(QFontDatabase.FixedFont).families())
        font.setStyleHint(QFont.Monospace)
        self.setFont(font)
        if self._zoom:
            font.setPointSizeF(max(self.MIN_POINT_SIZE, self.font().pointSizeF() + self._zoom))
            self.setFont(font)

    def _to_html(self, level: int, text: str) -> str:
        colors = self.DARK_COLORS if self._dark else self.LIGHT_COLORS
        color = colors.get(level)
        style = "margin:0;white-space:pre-wrap;" + (f"color:{color};" if color else "")
        return f'<p style="{style}">{html.escape(text)}</p>'
