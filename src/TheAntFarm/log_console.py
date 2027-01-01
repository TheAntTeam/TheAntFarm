import html
import itertools
import logging
import re
from collections import deque
from typing import Deque, Optional, Tuple

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontDatabase, QSyntaxHighlighter, QTextCharFormat, QTextCursor, QTextDocument
from PySide6.QtWidgets import QPlainTextEdit


class SearchHighlighter(QSyntaxHighlighter):
    """Mark every match of the searched text, also in the lines that arrive later."""

    def __init__(self, document: QTextDocument):
        super().__init__(document)
        self.text = ""
        self._format = QTextCharFormat()
        self._format.setBackground(QColor("#ffe066"))
        self._format.setForeground(QColor("black"))

    def set_text(self, text: str) -> None:
        if text != self.text:
            self.text = text
            self.rehighlight()

    def highlightBlock(self, line: str) -> None:
        if self.text:
            for match in re.finditer(re.escape(self.text), line, re.IGNORECASE):
                self.setFormat(match.start(), len(match.group()), self._format)


class LogConsole(QPlainTextEdit):
    """Read-only console of the application log, with colours for each theme, a zoom, a filter and a search.

    The messages are kept beside the text, because the colours of the lines already written change with the theme,
    and because the filter only hides messages.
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
        self._filter_level = logging.NOTSET
        self._filter_text = ""
        self._highlighter = SearchHighlighter(self.document())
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
        self._show_messages()
        scroll_bar.setValue(scroll_bar.maximum() if at_end else position)

    def append_message(self, level: int, text: str) -> None:
        self._messages.append((level, text))
        if self._is_displayed(level, text):
            self.appendHtml(self._to_html(level, text))

    def set_filter(self, level: int, text: str) -> None:
        """Display only the messages of at least ``level`` that contain ``text``; the others are kept.

        The selected message, or else the first one in view, stays in view: a match found in the filtered
        messages can be read among the others once the filter is removed.
        """
        text = text.casefold()
        if (level, text) == (self._filter_level, self._filter_text):
            return
        message = self._message_in_view()
        self._filter_level, self._filter_text = level, text
        self._show_messages()
        scroll_bar = self.verticalScrollBar()
        if message is None:
            scroll_bar.setValue(scroll_bar.maximum())
        else:
            block = self._block_of(message)
            self.setTextCursor(QTextCursor(self.document().findBlockByNumber(block)))
            scroll_bar.setValue(block)

    def set_search(self, text: str) -> bool:
        """Highlight ``text`` and select its first match, from the selection or else from the first line in view."""
        self._highlighter.set_text(text)
        start = self.textCursor()
        start.setPosition(start.selectionStart() if start.hasSelection() else self.firstVisibleBlock().position())
        return self._select_match(start)

    def find_match(self, backward: bool = False) -> bool:
        """Select the next match of the searched text, or the previous one."""
        return self._select_match(self.textCursor(), backward)

    def _select_match(self, start: QTextCursor, backward: bool = False) -> bool:
        """Select the first match from ``start``, going on from the other end; return False if there is none."""
        text = self._highlighter.text
        if not text:
            return False
        flags = QTextDocument.FindBackward if backward else QTextDocument.FindFlag(0)
        match = self.document().find(text, start, flags)
        if match.isNull():
            start.movePosition(QTextCursor.End if backward else QTextCursor.Start)
            match = self.document().find(text, start, flags)
        if match.isNull():
            return False
        self.setTextCursor(match)
        return True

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

    def _is_displayed(self, level: int, text: str) -> bool:
        return level >= self._filter_level and self._filter_text in text.casefold()

    def _show_messages(self) -> None:
        """Write again the messages that pass the filter, in the colours of the theme."""
        self.setPlainText("")
        shown = [self._to_html(level, text) for level, text in self._messages if self._is_displayed(level, text)]
        if shown:
            self.appendHtml("".join(shown))

    def _message_in_view(self) -> Optional[int]:
        """The index of the selected message, or of the first one in view; None when the end is followed."""
        cursor = self.textCursor()
        if cursor.hasSelection():
            block = self.document().findBlock(cursor.selectionStart()).blockNumber()
        elif self._at_end:
            return None
        else:
            block = self.firstVisibleBlock().blockNumber()
        # Counted from the end: the document drops its first lines when it is full
        first = self.blockCount()
        for index in range(len(self._messages) - 1, -1, -1):
            level, text = self._messages[index]
            if self._is_displayed(level, text):
                first -= text.count("\n") + 1
                if first <= block:
                    return index
        return 0  # its message is no longer kept

    def _block_of(self, message: int) -> int:
        """The first line of ``message``, or of the next one displayed."""
        lines = sum(
            text.count("\n") + 1
            for level, text in itertools.islice(self._messages, message, None)
            if self._is_displayed(level, text)
        )
        return max(0, self.blockCount() - max(1, lines))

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
