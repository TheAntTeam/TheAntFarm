"""Descriptions of the settings, shown by the help panel of the Settings/Preferences tab.

The defaults come from the settings handlers, so the texts cannot disagree with them.
"""

from dataclasses import dataclass
from typing import Tuple, Union

from settings_manager.settings_app import AppSettingsHandler as App
from settings_manager.settings_job import JobSettingsHandler as Job
from settings_manager.settings_machine import MachineSettingsHandler as Machine


@dataclass(frozen=True)
class SettingDescription:
    """What the help panel says about one setting.

    ``widgets`` are the names of the widgets of its row, labels included. ``default`` is None when there is no
    single value to show, as for buttons.
    """

    title: str
    widgets: Tuple[str, ...]
    text: str
    default: Union[bool, float, str, None] = None
    unit: str = ""
    warning: str = ""


def _layer_color_widgets() -> Tuple[str, ...]:
    return tuple(f"{tag}_layer_color_{kind}" for tag in App.LAYER_TAGS for kind in ("pb", "la"))


APPLICATION_SETTINGS = (
    SettingDescription(
        "Layer colors",
        ("layer_colors_section_la", *_layer_color_widgets()),
        "Color of each layer in the views. The dark and the light theme have their own colors: "
        "the ones shown here belong to the theme in use.",
    ),
    SettingDescription(
        "Serial Error Warning Threshold",
        ("allignment_drill_diameter_la_2", "serial_error_warning_threshold_sb"),
        "How many serial errors in a row are accepted before a warning is written in the console. "
        "It cannot be higher than the critical threshold.",
        App.SERIAL_ERROR_WARNING_THRESHOLD_DEFAULT,
        "errors",
    ),
    SettingDescription(
        "Serial Error Critical Threshold",
        ("allignment_drill_diameter_la_3", "serial_error_critical_threshold_sb"),
        "How many serial errors in a row are accepted before the serial port is closed.",
        App.SERIAL_ERROR_CRITICAL_THRESHOLD_DEFAULT,
        "errors",
    ),
    SettingDescription(
        "GRBL Simulator",
        ("grbl_simulator_la", "grbl_simulator_chb"),
        "Adds a simulated GRBL 1.1 controller at the end of the serial port list, to try the application "
        "without a machine.",
        App.GRBL_SIMULATOR_ENABLED_DEFAULT,
    ),
    SettingDescription(
        "GRBL Simulator Speed",
        ("grbl_simulator_speed_la", "grbl_simulator_speed_dsb"),
        "How many times faster than real time the simulated machine moves. It has no effect on a real machine.",
        App.GRBL_SIMULATOR_SPEED_DEFAULT,
        "x",
    ),
    SettingDescription(
        "Confirm Play",
        ("confirm_play_la", "confirm_play_chb"),
        "Asks before a job starts, showing the area of the job and the current position.",
        App.CONFIRM_DEFAULT,
    ),
    SettingDescription(
        "Confirm Homing",
        ("confirm_homing_la", "confirm_homing_chb"),
        "Asks before a homing cycle, which moves the axes to their limit switches.",
        App.CONFIRM_DEFAULT,
    ),
    SettingDescription(
        "Confirm Tool Change",
        ("confirm_tool_change_la", "confirm_tool_change_chb"),
        "Asks before a tool change started with the TOOL CHANGE button. "
        "A tool change inside a job starts without asking.",
        App.CONFIRM_DEFAULT,
    ),
    SettingDescription(
        "Confirm Work Zero",
        ("confirm_zero_la", "confirm_zero_chb"),
        "Asks before the X = 0, Y = 0 and Z = 0 buttons move the work zero to the current position.",
        App.CONFIRM_DEFAULT,
    ),
)

JOBS_MACHINE_SETTINGS = (
    SettingDescription(
        "Mirroring axis",
        ("mirroring_axis_la", "x_axis_la", "x_la_2", "x_mirror_rb", "y_mirror_rb"),
        "How the jobs of the bottom side are mirrored: X for a board turned over top-down, "
        "Y for a board turned over left-right. It is used when the G-code is generated: "
        "generate again the jobs made before a change.",
        Job.MIRROR_AXIS_DEFAULT.upper(),
        warning="With the wrong axis the bottom side does not match the holes and the top side.",
    ),
    SettingDescription(
        "Hold On Probe",
        ("hold_on_probe_chb",),
        "Waits for cycle start (PAUSE/RESUME) before probing, so there is time to attach the probe clip. "
        "It applies to the PROBE button and to the tool change modes wcs and tlo.",
        Machine.HOLD_ON_PROBE_FLAG_DEFAULT,
    ),
    SettingDescription(
        "Z=0 After Probe",
        ("zeroing_after_probe_chb",),
        "After the PROBE button, sets Z = 0 at the touched height and raises the tool by 1 mm.",
        Machine.ZEROING_AFTER_PROBE_FLAG_DEFAULT,
    ),
    SettingDescription(
        "XY feedrate",
        ("xy_feedrate_la", "feedrate_xy_dsb"),
        "Speed of the X and Y jog moves. The jobs have their own feed rates, in the Create Job tab.",
        Machine.FEEDRATE_XY_DEFAULT,
        "mm/min",
    ),
    SettingDescription(
        "Z feedrate",
        ("z_feedrate_la", "feedrate_z_dsb"),
        "Speed of the Z jog moves and, in a tool change, of the first, fast probing move.",
        Machine.FEEDRATE_Z_DEFAULT,
        "mm/min",
        "Too fast, the tool can break before the machine stops on the contact.",
    ),
    SettingDescription(
        "Probe feedrate",
        ("probe_feedrate_la", "feedrate_probe_dsb"),
        "Speed of the measuring moves: the PROBE button, the bed levelling and the second, slow probing move "
        "of a tool change. Slower is more precise.",
        Machine.FEEDRATE_PROBE_DEFAULT,
        "mm/min",
        "Too fast, the tool can break before the machine stops on the contact.",
    ),
    SettingDescription(
        "Tool Probe MPos",
        ("tool_probe_mpos_la", "tool_probe_x_mpos_dsb", "tool_probe_y_mpos_dsb", "tool_probe_z_mpos_dsb"),
        "Where the tool is measured during a tool change in the modes wcs and tlo, in machine coordinates. "
        "It is used when Working Position is off. The probing move uses X and Y; Z is only stored.",
        Machine.TOOL_PROBE_OFFSET_MPOS_X_DEFAULT,
        "mm",
        "The tool goes down here: the point must be on the board, away from the clamps.",
    ),
    SettingDescription(
        "Tool Probe WPos",
        ("tool_probe_wpos_la", "tool_probe_x_wpos_dsb", "tool_probe_y_wpos_dsb", "tool_probe_z_wpos_dsb"),
        "Where the tool is measured during a tool change in the modes wcs and tlo, from the work zero. "
        "It is used when Working Position is on. The probing move uses X and Y; Z is only stored.",
        Machine.TOOL_PROBE_OFFSET_WPOS_X_DEFAULT,
        "mm",
        "The tool goes down here: the point must be on the board, away from the clamps.",
    ),
    SettingDescription(
        "Working Position (Tool Probe)",
        ("tool_probe_wm_pos_chb",),
        "Chooses the coordinates of the Tool Probe position: on for the work position (WPos), "
        "off for the machine position (MPos).",
        Machine.TOOL_PROBE_REL_FLAG_DEFAULT,
    ),
    SettingDescription(
        "Get Tool Probe Position",
        ("get_tool_probe_pb",),
        "Copies the current position of the machine into the Tool Probe row in use, MPos or WPos. "
        "It needs a connected machine.",
    ),
    SettingDescription(
        "Tool Probe Z Limit",
        ("tool_probe_z_limit_la", "tool_probe_z_limit_dsb"),
        "Lowest Z of the probing moves of a tool change, from the work zero. "
        "If nothing is touched before it, the machine raises an alarm and the job stops.",
        Machine.TOOL_PROBE_Z_LIMIT_DEFAULT,
        "mm",
        "Too low, a probe that does not make contact pushes the tool into the board or the bed.",
    ),
    SettingDescription(
        "Tool Change MPos",
        ("tool_change_la", "tool_change_x_mpos_dsb", "tool_change_y_mpos_dsb", "tool_change_z_mpos_dsb"),
        "Where the machine waits for the new tool, in machine coordinates. "
        "In setter mode only X and Y are used, and the machine waits at Safe Z.",
        Machine.TOOL_CHANGE_OFFSET_MPOS_X_DEFAULT,
        "mm",
        "The machine first moves to this Z, then to X and Y: at this height it must pass over the board "
        "and the clamps.",
    ),
    SettingDescription(
        "Get Tool Change Position",
        ("get_tool_change_pb",),
        "Copies the current machine position into Tool Change MPos. It needs a connected machine.",
    ),
    SettingDescription(
        "Tool Change Mode",
        ("tool_change_mode_la", "tool_change_mode_cb"),
        "How the new tool is measured and its length corrected:"
        "<ul><li><b>wcs</b>: measured on the board, the Z of the work zero is changed;</li>"
        "<li><b>tlo</b>: measured on the board, the work zero stays and a tool length offset is applied;</li>"
        "<li><b>setter</b>: measured on a tool setter fixed on the machine, the work zero stays and a tool "
        "length offset is applied.</li></ul>",
        Machine.TOOL_CHANGE_MODE_DEFAULT,
    ),
    SettingDescription(
        "Tool Setter",
        ("tool_setter_la", "tool_setter_x_dsb", "tool_setter_y_dsb"),
        "Position of the fixed tool setter. It is used only in setter mode.",
        Machine.TOOL_SETTER_X_DEFAULT,
        "mm",
        "The tool goes down here: with a wrong position it hits what it finds instead of the setter.",
    ),
    SettingDescription(
        "Working Position (Tool Setter)",
        ("tool_setter_wpos_chb",),
        "Chooses the coordinates of the Tool Setter position: on for the work position, off for the machine "
        "position. A setter fixed on the machine keeps its machine position when the work zero moves.",
        Machine.TOOL_SETTER_REL_FLAG_DEFAULT,
    ),
    SettingDescription(
        "Safe Z MPos",
        ("safe_z_la", "safe_z_dsb"),
        "Height of the moves over the board during a tool change, in machine coordinates. "
        "On most machines Z = 0 is the top, so the value is negative and close to 0.",
        Machine.SAFE_Z_DEFAULT,
        "mm",
        "Too low, the tool hits the board or the clamps while it moves in X and Y.",
    ),
    SettingDescription(
        "Probe Backoff",
        ("tool_probe_backoff_la", "tool_probe_backoff_dsb"),
        "How much the tool goes up between the fast and the slow probing move of a tool change. "
        "It must be enough to open the contact.",
        Machine.TOOL_PROBE_BACKOFF_DEFAULT,
        "mm",
    ),
    SettingDescription(
        "Spindle Stop Dwell",
        ("spindle_stop_dwell_la", "spindle_stop_dwell_dsb"),
        "Wait after the spindle is switched off for a tool change, before the machine moves.",
        Machine.SPINDLE_STOP_DWELL_DEFAULT,
        "s",
        "Too short, the tool is still turning when it is measured.",
    ),
    SettingDescription(
        "Spindle Restart Delay",
        ("spindle_restart_delay_la", "spindle_restart_delay_dsb"),
        "Time given to the spindle to get back to speed when a job is resumed after a rejected line, "
        "before the motion restarts.",
        Machine.SPINDLE_RESTART_DELAY_DEFAULT,
        "s",
        "Too short, the tool enters the copper before the spindle is at speed and can break.",
    ),
    SettingDescription(
        "Warn If Not Homed",
        ("tool_change_homing_warning_la", "tool_change_homing_warning_chb"),
        "Asks before the TOOL CHANGE button starts when the machine has not been homed since the connection: "
        "the tool change moves to machine positions, which are right only after homing. "
        "Turn it on for a machine with homing switches.",
        Machine.TOOL_CHANGE_HOMING_WARNING_DEFAULT,
    ),
)

ALIGNMENT_SETTINGS = (
    SettingDescription(
        "Alignment Drill diameter",
        ("allignment_drill_diameter_la", "alignment_drill_diameter_dsb"),
        "Diameter of the alignment holes. It is stored, but the application does not use it yet.",
        Machine.ALIGNMENT_DRILL_DIAMETER_DEFAULT,
        "mm",
    ),
    SettingDescription(
        "Tool-Camera Offset",
        ("tool_camera_offset_la", "x_tool_camera_offset_dsb", "y_tool_camera_offset_dsb"),
        "Distance in X and Y between the tool and the center of the camera image. "
        "It corrects the alignment points measured with the camera.",
        Machine.TOOL_CAMERA_OFFSET_X_DEFAULT,
        "mm",
        "A wrong offset shifts every job sent with the alignment applied.",
    ),
    SettingDescription(
        "Get Tool Camera Offset",
        ("get_tool_camera_offset_pb",),
        "Copies the current work position into Tool-Camera Offset. First put the tool on a mark and set the "
        "work zero there, then move the camera over the same mark and press the button.",
    ),
    SettingDescription(
        "Rotate Camera",
        ("rotate_cam_la", "camera_rotation_dsb"),
        "Turns the camera image, counterclockwise for positive values, to match the movements of the machine.",
        App.CAMERA_ROTATION_ANGLE_DEFAULT,
        "degrees",
    ),
    SettingDescription(
        "Flip Camera Horizontally",
        ("flip_cam_h_la", "flip_cam_h_chb"),
        "Mirrors the camera image left-right, after the rotation.",
        App.CAMERA_FLIP_H_DEFAULT,
    ),
    SettingDescription(
        "Flip Camera Vertically",
        ("flip_cam_v_la", "flip_cam_v_chb"),
        "Mirrors the camera image top-bottom, after the rotation.",
        App.CAMERA_FLIP_V_DEFAULT,
    ),
)

SETTINGS_DESCRIPTIONS = APPLICATION_SETTINGS + JOBS_MACHINE_SETTINGS + ALIGNMENT_SETTINGS
