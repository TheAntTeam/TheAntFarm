"""From PCB files to G-code, with no Qt: what the Create Job tab does, as plain functions.

The settings of a job are the ones of ``jobs_sets_config.ini`` (``JobSettingsHandler.jobs_settings_od``),
turned into the configuration that the tab sends (``UiCreateJobTab.get_settings_per_*``), so a file made
here is the file the application makes with the same settings.
"""

import math
import os
from dataclasses import dataclass
from typing import Dict, List, Optional

from shape_core import GCoder, MachinePath, PcbObj

# Job tag → machining type, as the Create Job tab sends them.
JOB_TYPES = {"top": "gerber", "bottom": "gerber", "profile": "profile", "drill": "drill"}
DEFAULT_MIRROR_AXIS = "x"


class CamError(Exception):
    """A job that cannot be made: no geometry in the file, or a failed generation."""


@dataclass
class GcodeJob:
    tag: str
    file_name: str
    lines: List[str]

    @property
    def text(self) -> str:
        return "".join(self.lines)


def job_config(tag: str, jobs_settings_od: Dict[str, dict], overrides: Optional[dict] = None) -> dict:
    """The configuration of job ``tag`` from the stored job settings, as the Create Job tab builds it.

    For the profile the tab ignores the stored number of passes: one pass, or as many as the cut depth
    needs with ``multi_depth``, and an overlap of 1.
    """
    if tag not in JOB_TYPES:
        raise CamError(f"Unknown job {tag!r}: use one of {', '.join(JOB_TYPES)}")
    cfg = dict(jobs_settings_od[tag])
    cfg.update(overrides or {})
    if tag == "drill":
        diameters = [float(d) for d in cfg.get("bits_diameter", [])]
        if not diameters:
            raise CamError("No drill bits in the job settings: set drill.bits_diameter (mm, comma separated)")
        names = list(cfg.get("bits_names", []))
        if len(names) != len(diameters):
            names = [f"bit_{i + 1}" for i in range(len(diameters))]
        cfg["bits_diameter"], cfg["bits_names"] = diameters, names
    if tag == "profile":
        cfg["passages"] = 1
        if cfg["multi_depth"]:
            cfg["passages"] = math.ceil(abs(cfg["cut"] / cfg["depth_per_pass"]))
        cfg["overlap"] = 1.0
    return cfg


def make_gcode(tag: str, layer_path: str, cfg: dict, mirror_axis: str = DEFAULT_MIRROR_AXIS) -> GcodeJob:
    """Load ``layer_path`` (Gerber, or Excellon for the drill), compute the tool paths and the G-code."""
    machining_type = JOB_TYPES.get(tag)
    if machining_type is None:
        raise CamError(f"Unknown job {tag!r}: use one of {', '.join(JOB_TYPES)}")
    if not os.path.isfile(layer_path):
        raise CamError(f"No such file: {layer_path}")
    pcb = PcbObj()
    if machining_type == "drill":
        pcb.load_excellon(layer_path, tag)
        layer = pcb.get_excellon_layer(tag)
    else:
        pcb.load_gerber(layer_path, tag)
        layer = pcb.get_gerber_layer(tag)
    if layer is None or not layer[0]:
        raise CamError(f"No geometry for the {tag} job in {layer_path}")

    path = MachinePath(tag, machining_type)
    path.load_geom(layer[0])
    path.load_cfg(dict(cfg))
    path.execute()

    gcoder = GCoder(tag, machining_type, mirror_type=mirror_axis)
    gcoder.load_cfg(dict(cfg))
    gcoder.load_path(path.get_path())
    if not gcoder.compute():
        raise CamError(f"G-code generation failed for the {tag} job")
    return GcodeJob(tag, gcoder.get_file_name(), list(gcoder.gcode))


def write_gcode(job: GcodeJob, folder: str) -> str:
    """Write the job into ``folder`` under the application's file name, as ``GCoder.write`` does."""
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, job.file_name)
    with open(path, "w") as f:
        f.write(job.text)
    return path
