"""The core of The Ant Farm: one object between the user interface and the machine side.

The user interface talks only to :class:`AntFarmCore`: it calls its commands, connects to its events and
reads its state. The core owns the controller and serial workers and their threads, and wires them together.

Only :class:`AntFarmCore` needs Qt (QtCore, QtSerialPort, QtNetwork); it is imported on first use, so that
:mod:`core.cam` can be used with no Qt at all.
"""

__all__ = ["AntFarmCore"]


def __getattr__(name):
    if name == "AntFarmCore":
        from .app_core import AntFarmCore

        return AntFarmCore
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
