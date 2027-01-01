from log_console_bar import LogConsoleBar
from PySide6.QtCore import QByteArray, QObject, QSize, Qt, Signal
from PySide6.QtWidgets import QMainWindow, QSplitter, QVBoxLayout, QWidget


class ConsoleSplitter(QSplitter):
    shown = Signal()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.shown.emit()


class LogConsoleWindow(QWidget):
    """Window of the detached console. Closing it only hides the console: the log goes on."""

    close_requested = Signal()

    def __init__(self, parent: QWidget):
        super().__init__(parent, Qt.Window)
        self.setWindowTitle("Console")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)

    def sizeHint(self) -> QSize:
        return QSize(900, 400)

    def closeEvent(self, event) -> None:
        event.ignore()
        self.close_requested.emit()


class LogConsolePanel(QObject):
    """Place of the log console: under the tabs, with a border to drag, or in a window of its own.

    Under the tabs, the filter and the search are in the status bar: a row of their own would take the height of
    the machine buttons in a small window. In the window they are under the console.

    The detached console is a normal window rather than a floating QDockWidget, which is moved by the application
    itself: this does not work on Wayland.
    """

    close_requested = Signal()

    DEFAULT_HEIGHT = 110

    def __init__(self, main_window: QMainWindow, tabs: QWidget, console: QWidget):
        super().__init__(main_window)
        self._main_window = main_window
        self._console = console
        self._status_bar = main_window.statusBar()
        self._visible = False
        self._detached = False
        self._height = self.DEFAULT_HEIGHT
        self._window_geometry = ""
        self._window_shown = False
        self.bar = LogConsoleBar()

        layout = tabs.parentWidget().layout()
        self.splitter = ConsoleSplitter(Qt.Vertical)
        self.splitter.setChildrenCollapsible(False)
        layout.replaceWidget(tabs, self.splitter)
        layout.removeWidget(console)
        self.splitter.addWidget(tabs)
        self.splitter.addWidget(console)
        self.splitter.setStretchFactor(0, 1)  # a taller window gives its space to the tabs
        self.splitter.setStretchFactor(1, 0)
        self.splitter.splitterMoved.connect(self._note_height)

        self.window = LogConsoleWindow(main_window)
        self.window.close_requested.connect(self.close_requested)
        self._status_bar.addPermanentWidget(self.bar)
        # Only when the main window is on the screen the sizes are known and the other window can go over it
        self.splitter.shown.connect(self._update, Qt.QueuedConnection)
        self._update()

    @property
    def detached(self) -> bool:
        return self._detached

    @property
    def height(self) -> int:
        """Height of the console under the tabs, as chosen by dragging the border."""
        return self._height

    @property
    def window_geometry(self) -> str:
        """Place and size of the window, as text for the settings; empty if it was never shown."""
        if self._window_shown:
            self._window_geometry = bytes(self.window.saveGeometry().toBase64().data()).decode("ascii")
        return self._window_geometry

    def restore(self, detached: bool, height: int, window_geometry: str) -> None:
        """Go back to the saved place. Qt moves the window onto a screen if its own one is missing."""
        if height > 0:
            self._height = height
        self._window_geometry = window_geometry
        if window_geometry:
            self.window.restoreGeometry(QByteArray.fromBase64(window_geometry.encode("ascii", "ignore")))
        self.set_detached(detached)

    def set_visible(self, visible: bool) -> None:
        self._visible = visible
        self._update()

    def set_detached(self, detached: bool) -> None:
        if detached == self._detached:
            return
        self._detached = detached
        if detached:
            self._status_bar.removeWidget(self.bar)
            self.window.layout().addWidget(self._console, 1)
            self.window.layout().addWidget(self.bar)
        else:
            self.window.hide()
            self.splitter.addWidget(self._console)
            self.splitter.setStretchFactor(1, 0)
            self._status_bar.addPermanentWidget(self.bar)
        self._update()

    def focus_search(self) -> None:
        if self._detached:
            self.window.raise_()
            self.window.activateWindow()
        self.bar.focus_search()

    def _update(self) -> None:
        self._console.setVisible(self._visible)
        self.bar.setVisible(self._visible)
        if self._detached:
            shown = self._visible and self._main_window.isVisible()
            self._window_shown |= shown
            self.window.setVisible(shown)
        elif self._visible:
            self._apply_height()

    def _apply_height(self) -> None:
        available = self.splitter.height() - self.splitter.handleWidth()
        self.splitter.setSizes([max(0, available - self._height), self._height])

    def _note_height(self, *_args) -> None:
        self._height = self._console.height()
