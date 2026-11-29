from collections import OrderedDict as Od

from PySide6.QtCore import QObject, Signal


class ControllerSignals(QObject):
    """Base class containing all signals for ControllerWorker."""

    # View signals
    update_layer_s = Signal(Od, str, str, bool)  # Update layer visualization
    update_align_layer_s = Signal(Od, str, str, bool)  # Update align layer visualization
    update_align_layer_view_s = Signal(list)  # Update align layer visualization (flipping)
    update_path_s = Signal(str, list)  # Update path visualization
    update_camera_image_s = Signal(object)  # Camera frame: RGB numpy array, or None
    update_camera_list_s = Signal(list)  # Update Camera list detected
    update_status_s = Signal(Od)  # Update controller status
    update_console_text_s = Signal(str)  # Send text to the console textEdit

    # Serial signals
    serial_send_s = Signal(bytes)  # Send text to the serial
    serial_tx_available_s = Signal()  # Send text to the serial

    # Alignment signals
    update_align_points_s = Signal(list)  # Update the list of alignment points

    # Probe signals
    touched_probe_s = Signal()  # Signal the probe touched
    update_probe_s = Signal(list)  # Update probe value

    # GCode signals
    update_bbox_s = Signal(tuple)
    update_gcode_s = Signal(str, list, bool, bool)
    gcode_vectorized_s = Signal(str)
    gcode_info_s = Signal(str, str, list, object)  # path, tag, vectors, bounding box (or None)
    update_file_progress_s = Signal(float, str)  # Update progress info

    # Control signals
    stop_send_s = Signal()
    stop_done_s = Signal()  # A stopped job has ended: the reset, if any, has been sent to the machine
    line_rejected_s = Signal(str, str, int)  # A line has been rejected, the machine is on hold: error, line, number
    homed_changed_s = Signal(bool)
    dialect_changed_s = Signal(str)
    reconnect_link_s = Signal()  # to the serial worker, after a lost link
    give_up_link_s = Signal()

    # Status report signal
    report_status_report_s = Signal(Od)
