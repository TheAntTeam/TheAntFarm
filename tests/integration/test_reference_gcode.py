"""Reference G-code of a small board, compared line by line.

The board in ``tests/test_data/reference_board`` (top and bottom copper, outline, two drill sizes) is turned
into G-code with the same calls the application makes (``ViewController.generate_new_path`` and
``generate_new_gcode_file``), and each file must match the one saved in ``tests/test_data/reference_gcode``.
Any change of the generated lines fails the test, so a refactor can prove it changed nothing.

When a change of the output is intended, check the new lines by hand (they move a real spindle), then
rewrite the reference files with::

    THEANTFARM_UPDATE_REFERENCE=1 python -m pytest tests/integration/test_reference_gcode.py
"""

import os
import re
from pathlib import Path

import pytest
from shape_core import GCoder, MachinePath, PcbObj

DATA = Path(__file__).parent.parent / "test_data"
BOARD = DATA / "reference_board"
REFERENCE = DATA / "reference_gcode"
UPDATE = os.environ.get("THEANTFARM_UPDATE_REFERENCE") == "1"

# The only line that changes from one run to the next.
DATE_LINE = re.compile(r"^\(Create on .*\)$")

COMMON = {"spindle": 10000.0, "travel": 1.0}

# The values the Create Job tab would send (``UiCreateJobTab.get_settings_per_*``), chosen to exercise
# multiple passes, mirroring, multi-depth profile with tabs and two drill bits.
JOBS = {
    "top": (
        "top.gbr",
        "gerber",
        {
            **COMMON,
            "tool_diameter": 0.2,
            "passages": 2,
            "overlap": 0.4,
            "cut": -0.07,
            "xy_feedrate": 250.0,
            "z_feedrate": 40.0,
            "mirror": False,
        },
    ),
    "bottom": (
        "bottom.gbr",
        "gerber",
        {
            **COMMON,
            "tool_diameter": 0.3,
            "passages": 1,
            "overlap": 0.4,
            "cut": -0.08,
            "xy_feedrate": 200.0,
            "z_feedrate": 30.0,
            "mirror": True,
        },
    ),
    "profile": (
        "profile.gbr",
        "profile",
        {
            **COMMON,
            "tool_diameter": 1.0,
            "margin": 0.1,
            "multi_depth": True,
            "depth_per_pass": 0.6,
            "cut": -1.8,
            "passages": 3,
            "overlap": 1.0,
            "xy_feedrate": 150.0,
            "z_feedrate": 20.0,
            "taps_type": 3,
            "taps_length": 1.0,
            "mirror": False,
        },
    ),
    "drill": (
        "drill.drl",
        "drill",
        {
            **COMMON,
            "bits_names": ["bit_1", "bit_2"],
            "bits_diameter": [0.8, 1.0],
            "milling_tool": False,
            "tool_diameter": 1.0,
            "cut": -1.7,
            "xy_feedrate": 250.0,
            "z_feedrate": 60.0,
            "optimize": 0,
            "mirror": False,
        },
    ),
}
MIRROR_AXIS = "x"  # jobs_settings_od["common"]["mirroring_axis"], default of JobSettingsHandler


def generate(tag):
    file_name, machining_type, cfg = JOBS[tag]
    pcb = PcbObj()
    if machining_type == "drill":
        pcb.load_excellon(str(BOARD / file_name), tag)
        layer = pcb.get_excellon_layer(tag)
    else:
        pcb.load_gerber(str(BOARD / file_name), tag)
        layer = pcb.get_gerber_layer(tag)
    assert layer is not None and layer[0], f"no geometry in {file_name}"

    path = MachinePath(tag, machining_type)
    path.load_geom(layer[0])
    path.load_cfg(dict(cfg))
    path.execute()

    gcoder = GCoder(tag, machining_type, mirror_type=MIRROR_AXIS)
    gcoder.load_cfg(dict(cfg))
    gcoder.load_path(path.get_path())
    assert gcoder.compute(), f"G-code generation failed for {tag}"
    return gcoder.get_file_name(), "".join(gcoder.gcode)


def normalise(text):
    return ["(Create on <date>)" if DATE_LINE.match(line) else line for line in text.splitlines()]


@pytest.mark.parametrize("tag", list(JOBS))
def test_generated_gcode_matches_reference(tag):
    file_name, text = generate(tag)
    reference_file = REFERENCE / file_name
    lines = normalise(text)

    if UPDATE:
        reference_file.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        pytest.skip(f"reference rewritten: {reference_file.name}")

    assert reference_file.is_file(), f"missing {reference_file}; run with THEANTFARM_UPDATE_REFERENCE=1"
    expected = reference_file.read_text(encoding="utf-8").splitlines()
    assert lines == expected


@pytest.mark.parametrize("tag", list(JOBS))
def test_generation_is_repeatable(tag):
    """Two runs give the same lines: the reference test would be flaky otherwise."""
    assert normalise(generate(tag)[1]) == normalise(generate(tag)[1])
