"""What the controller does when the link drops: give up during a job, reconnect when idle, then re-sync."""

from queue import Queue
from unittest.mock import MagicMock, Mock

import pytest


@pytest.fixture
def worker(qapp):
    from controller.controller_manager import ControllerWorker

    settings = MagicMock()
    settings.local_path = ""
    worker = ControllerWorker(Queue(), Queue(), settings)
    worker.poll_timer = MagicMock()
    worker.choices = []
    worker.reconnect_link_s.connect(lambda: worker.choices.append("reconnect"))
    worker.give_up_link_s.connect(lambda: worker.choices.append("give up"))
    worker.sent = []
    worker.serial_send_s.connect(worker.sent.append)
    return worker


def _state(worker, state):
    worker.control_controller.status_report_od["state"] = state


def test_idle_reconnects(worker):
    _state(worker, "Idle")

    worker.on_link_lost("cable pulled")

    assert worker.choices == ["reconnect"]


def test_an_alarm_reconnects(worker):
    _state(worker, "Alarm")

    worker.on_link_lost("cable pulled")

    assert worker.choices == ["reconnect"]


def test_a_running_job_is_stopped_and_given_up(worker, qtbot):
    _state(worker, "Run")
    worker.sending_file = True
    console = []
    worker.update_console_text_s.connect(console.append)

    with qtbot.waitSignal(worker.stop_send_s, timeout=1000):
        worker.on_link_lost("cable pulled")

    assert worker.choices == ["give up"]
    assert worker.job_aborted and not worker.sending_file
    assert console == ["Connection lost (cable pulled). Job stopped."]


def test_the_end_of_a_job_is_given_up_too(worker):
    _state(worker, "Idle")
    worker.eof_wait_for_idle = True

    worker.on_link_lost("cable pulled")

    assert worker.choices == ["give up"]


@pytest.mark.parametrize("state", ["Run", "Jog", "Hold:0", "Hold:1", "Home"])
def test_a_moving_machine_is_given_up(worker, state):
    _state(worker, state)

    worker.on_link_lost("cable pulled")

    assert worker.choices == ["give up"]


def test_a_homing_is_given_up(worker):
    _state(worker, "Idle")
    worker.homing_requested = True

    worker.on_link_lost("cable pulled")

    assert worker.choices == ["give up"]


def test_a_restored_link_resyncs(worker):
    worker.homed = True
    worker.buffered_size = 40

    worker.on_link_restored()

    assert worker.sent == [b"?", b"$G\n"]
    assert worker.buffered_size == 0
    assert worker.homed is False


def test_the_control_tab_shows_the_reconnection(qapp):
    from TheAntFarm.ui_manager.ui_control_tab import UiControlTab

    tab = UiControlTab.__new__(UiControlTab)
    tab.ui = Mock()
    tab.serial_connection_status = True

    tab.show_link_lost("cable pulled")

    tab.ui.status_l.setText.assert_called_once_with("Reconnecting...")


def test_the_control_tab_ignores_a_loss_when_disconnected(qapp):
    from TheAntFarm.ui_manager.ui_control_tab import UiControlTab

    tab = UiControlTab.__new__(UiControlTab)
    tab.ui = Mock()
    tab.serial_connection_status = False

    tab.show_link_lost("cable pulled")

    tab.ui.status_l.setText.assert_not_called()
