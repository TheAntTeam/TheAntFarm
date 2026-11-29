"""The core of The Ant Farm: one object between the user interface and the machine side.

The user interface talks only to :class:`AntFarmCore`: it calls its commands, connects to its events and
reads its state. The core owns the controller and serial workers and their threads, and wires them together.
"""

from .app_core import AntFarmCore

__all__ = ["AntFarmCore"]
