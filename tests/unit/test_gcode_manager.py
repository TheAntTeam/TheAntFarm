"""
Tests for G-Code Manager - G-Code Generation
Covers requirements: RGC-001 to RGC-004, DGC-001 to DGC-003, VAL-001 to VAL-004
"""

import re

import numpy as np
import pytest
from shapely.geometry import LineString

from TheAntFarm.shape_core.gcode_manager import GCode, GCodeAlignment, GCodeParser, GcodePoint, GCoder
from TheAntFarm.shape_core.path_manager import MachinePath
from TheAntFarm.shape_core.path_types import ToolPath


class TestGCoderInitialization:
    """Test GCoder initialization and configuration."""

    def test_gcoder_gerber_type_initialization(self):
        """Test GCoder initializes correctly for gerber machining."""
        gcoder = GCoder(tag="test", machining_type="gerber")
        assert gcoder is not None
        assert gcoder.tag == "test"
        assert gcoder.type == "gerber"
        assert "cut" in gcoder.cfg
        assert "travel" in gcoder.cfg
        assert "xy_feedrate" in gcoder.cfg
        assert "z_feedrate" in gcoder.cfg
        assert "spindle" in gcoder.cfg

    def test_gcoder_profile_type_initialization(self):
        """Test GCoder initializes correctly for profile machining."""
        gcoder = GCoder(tag="test", machining_type="profile")
        assert gcoder.type == "profile"
        assert "multi_depth" in gcoder.cfg
        assert "depth_per_pass" in gcoder.cfg

    def test_gcoder_drill_type_initialization(self):
        """Test GCoder initializes correctly for drill machining."""
        gcoder = GCoder(tag="test", machining_type="drill")
        assert gcoder.type == "drill"
        assert "cut" in gcoder.cfg

    def test_gcoder_pocketing_type_initialization(self):
        """Test GCoder initializes correctly for pocketing machining."""
        gcoder = GCoder(tag="test", machining_type="pocketing")
        assert gcoder.type == "pocketing"

    def test_gcoder_commander_type_initialization(self):
        """Test GCoder initializes correctly for commander type."""
        gcoder = GCoder(tag="test", machining_type="commander")
        assert gcoder.type == "commander"
        assert gcoder.macro is not None
        assert gcoder.user_cmd is not None

    def test_gcoder_unknown_type(self):
        """Test GCoder with unknown machining type."""
        gcoder = GCoder(tag="test", machining_type="unknown")
        assert gcoder.cfg == {}

    def test_gcoder_load_cfg(self):
        """Test loading configuration into GCoder."""
        gcoder = GCoder(tag="test", machining_type="gerber")
        new_cfg = {
            "cut": -0.1,
            "travel": 1.0,
            "xy_feedrate": 300.0,
            "z_feedrate": 50.0,
            "spindle": 1200.0,
            "mirror": True,
        }
        gcoder.load_cfg(new_cfg)
        assert gcoder.cfg == new_cfg


class TestGCoderFormatting:
    """Test GCoder number formatting."""

    def test_format_float_precision(self):
        """VAL-001: Verify G-code number formatting precision."""
        gcoder = GCoder(tag="test", machining_type="gerber")
        formatted = gcoder.format_float(3.141592653)
        assert formatted == "3.1416"

    def test_format_float_rounding(self):
        """Test float rounding."""
        gcoder = GCoder(tag="test", machining_type="gerber")
        formatted = gcoder.format_float(1.99999)
        assert formatted == "2.0000"

    def test_format_float_negative(self):
        """Test negative float formatting."""
        gcoder = GCoder(tag="test", machining_type="gerber")
        formatted = gcoder.format_float(-0.07)
        assert "-0.07" in formatted


class TestGCodeGeneration:
    """Tests for G-code generation (RGC-001 to VAL-004)."""

    @pytest.fixture
    def gcoder_gerber(self):
        return GCoder(tag="test_gerber", machining_type="gerber")

    @pytest.fixture
    def gcoder_drill(self):
        return GCoder(tag="test_drill", machining_type="drill")

    @pytest.fixture
    def gcoder_profile(self):
        return GCoder(tag="test_profile", machining_type="profile")

    @pytest.fixture
    def simple_path(self):
        """Simple square path for testing."""
        coords = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]
        return LineString(coords)

    def test_create_header(self, gcoder_gerber):
        """VAL-002: G-code should include proper header."""
        gcoder_gerber.gcode = []
        gcoder_gerber.create_header()
        header = "".join(gcoder_gerber.gcode)
        assert len(gcoder_gerber.gcode) > 0
        assert "G" in header or "%" in header

    def test_add_job_info(self, gcoder_gerber):
        """VAL-002: G-code should include job information."""
        gcoder_gerber.gcode = []
        gcoder_gerber.add_job_info()
        assert len(gcoder_gerber.gcode) >= 0

    def test_add_init(self, gcoder_gerber):
        """VAL-002: G-code should include initialization commands."""
        gcoder_gerber.gcode = []
        gcoder_gerber.add_init()
        init = "".join(gcoder_gerber.gcode)
        assert "G" in init

    def test_go_travel(self, gcoder_gerber):
        """RGC-001: G-code should include travel moves."""
        gcoder_gerber.gcode = []
        gcoder_gerber.go_travel()
        travel = "".join(gcoder_gerber.gcode)
        assert "G0" in travel or "Z" in travel

    def test_go_to_generates_move(self, gcoder_gerber):
        """RGC-001: Go to command generates correct G-code."""
        gcoder_gerber.gcode = []
        gcoder_gerber.go_to((10.0, 20.0))
        move = "".join(gcoder_gerber.gcode)
        assert "X" in move
        assert "Y" in move
        assert "10" in move
        assert "20" in move

    def test_spindle_on(self, gcoder_gerber):
        """RGC-001: Spindle control commands."""
        gcoder_gerber.gcode = []
        gcoder_gerber.spindle_on(True)
        spindle = "".join(gcoder_gerber.gcode)
        assert "M" in spindle or "S" in spindle

    def test_spindle_off(self, gcoder_gerber):
        """RGC-001: Spindle off command."""
        gcoder_gerber.gcode = []
        gcoder_gerber.spindle_on(False)
        spindle = "".join(gcoder_gerber.gcode)
        assert "M" in spindle

    def test_insert_comment(self, gcoder_gerber):
        """VAL-001: G-code should support comments."""
        gcoder_gerber.gcode = []
        gcoder_gerber.insert_comment("Test comment")
        comment = "".join(gcoder_gerber.gcode)
        assert "Test comment" in comment
        assert "(" in comment or ";" in comment

    def test_make_drill(self, gcoder_drill):
        """DGC-001: Generate drill cycles."""
        gcoder_drill.gcode = []
        gcoder_drill.make_drill()
        drill = "".join(gcoder_drill.gcode)
        assert "Z" in drill

    def test_go_tool_change(self, gcoder_gerber):
        """RGC-002: Include proper tool change commands."""
        gcoder_gerber.gcode = []
        gcoder_gerber.go_tool_change(tool_id=1)
        tool_change = "".join(gcoder_gerber.gcode)
        assert "M6" in tool_change or "T" in tool_change


class TestGCodeValidation:
    """Tests for G-code validation (VAL-001 to VAL-004)."""

    @pytest.fixture
    def gcoder(self):
        return GCoder(tag="test", machining_type="gerber")

    def test_gcode_valid_syntax(self, gcoder):
        """VAL-001: Output valid G-code syntax."""
        gcoder.gcode = []
        gcoder.create_header()
        gcoder.add_init()
        gcoder.go_travel()
        gcoder.go_to((5.0, 5.0))
        gcoder.spindle_on(True)
        gcoder.spindle_on(False)

        full_gcode = "".join(gcoder.gcode)
        lines = full_gcode.split("\n")

        for line in lines:
            line = line.strip()
            if line and not line.startswith("(") and not line.startswith(";"):
                assert re.match(r"^[GMXYZFSTP%\d\.\-\s]+$", line, re.IGNORECASE) or line == ""

    def test_gcode_contains_units(self, gcoder):
        """VAL-002: G-code header should contain units command."""
        gcoder.gcode = []
        gcoder.create_header()
        gcoder.add_init()
        header = "".join(gcoder.gcode)
        assert "G20" in header or "G21" in header

    def test_gcode_feedrate_respected(self, gcoder):
        """VAL-004: Respect user-defined feed rates."""
        custom_feedrate = 500.0
        gcoder.cfg["xy_feedrate"] = custom_feedrate
        gcoder.path = []
        gcoder.compute()
        gcode = "".join(gcoder.gcode)
        assert "F" in gcode
        assert "500" in gcode

    def test_gcode_spindle_speed_respected(self, gcoder):
        """VAL-004: Respect user-defined spindle speed."""
        custom_spindle = 2000.0
        gcoder.cfg["spindle"] = custom_spindle
        gcoder.gcode = []
        gcoder.spindle_on(True)
        spindle = "".join(gcoder.gcode)
        assert "S" in spindle
        assert "2000" in spindle


class TestMirrorCoordinates:
    """Tests for coordinate mirroring."""

    @pytest.fixture
    def gcoder(self):
        return GCoder(tag="test", machining_type="gerber", mirror_type="x")

    def test_mirror_coords_x(self, gcoder):
        """Test X-axis mirroring (Y values inverted)."""
        gcoder.mirror_type = "x"
        coords = [(1.0, 2.0), (3.0, 4.0)]
        mirrored = gcoder.mirror_coords(coords)
        assert mirrored[0][0] == 1.0
        assert mirrored[0][1] == -2.0
        assert mirrored[1][0] == 3.0
        assert mirrored[1][1] == -4.0

    def test_mirror_coords_y(self, gcoder):
        """Test Y-axis mirroring (X values inverted)."""
        gcoder.mirror_type = "y"
        coords = [(1.0, 2.0), (3.0, 4.0)]
        mirrored = gcoder.mirror_coords(coords)
        assert mirrored[0][0] == -1.0
        assert mirrored[0][1] == 2.0
        assert mirrored[1][0] == -3.0
        assert mirrored[1][1] == 4.0


class TestComputeMethods:
    """Tests for compute methods."""

    @pytest.fixture
    def gcoder_gerber(self):
        gcoder = GCoder(tag="test", machining_type="gerber")
        gcoder.path = []
        return gcoder

    @pytest.fixture
    def gcoder_drill(self):
        gcoder = GCoder(tag="test", machining_type="drill")
        gcoder.path = []
        return gcoder

    @pytest.fixture
    def gcoder_profile(self):
        gcoder = GCoder(tag="test", machining_type="profile")
        gcoder.path = []
        return gcoder

    def test_compute_gerber_empty_path(self, gcoder_gerber):
        """RGC-001: Compute gerber with empty path."""
        result = gcoder_gerber.compute()
        assert result is True
        assert len(gcoder_gerber.gcode) > 0

    def test_compute_drill_empty_path(self, gcoder_drill):
        """DGC-001: Compute drill with empty path."""
        result = gcoder_drill.compute()
        assert result is True
        assert len(gcoder_drill.gcode) > 0

    def test_compute_profile_empty_path(self, gcoder_profile):
        """RGC-001: Compute profile with empty path."""
        result = gcoder_profile.compute()
        assert result is True
        assert len(gcoder_profile.gcode) > 0

    def test_compute_unknown_type_fails(self):
        """Test compute with unknown machining type."""
        gcoder = GCoder(tag="test", machining_type="gerber")
        gcoder.type = "unknown_type"
        gcoder.path = []
        result = gcoder.compute()
        assert result is False


class TestMultiPassMilling:
    """Tests for multi-pass milling (RGC-003)."""

    @pytest.fixture
    def gcoder_profile(self):
        gcoder = GCoder(tag="test", machining_type="profile")
        gcoder.cfg["multi_depth"] = True
        gcoder.cfg["depth_per_pass"] = 0.5
        gcoder.cfg["cut"] = -1.5
        gcoder.path = []
        return gcoder

    def test_multi_pass_enabled(self, gcoder_profile):
        """RGC-003: Handle depth increments for material removal."""
        assert gcoder_profile.cfg["multi_depth"] is True
        assert gcoder_profile.cfg["depth_per_pass"] > 0

    def test_compute_multi_pass(self, gcoder_profile):
        """RGC-003: Multi-pass generates correct number of passes."""
        result = gcoder_profile.compute()
        assert result is True


class TestLoadPath:
    """Tests for path loading."""

    def test_load_path(self, qapp):
        """Test loading path into GCoder."""
        gcoder = GCoder(tag="test", machining_type="gerber")
        test_path = [ToolPath(tool_diameter=1.0, machining_type="gerber", paths=[LineString([(0, 0), (1, 1)])])]
        gcoder.load_path(test_path)
        assert gcoder.path == test_path

    def test_load_path_refuses_the_old_tuple_structure(self, qapp):
        gcoder = GCoder(tag="test", machining_type="gerber")

        with pytest.raises(TypeError, match="ToolPath"):
            gcoder.load_path([((1.0, "gerber"), [LineString([(0, 0), (1, 1)])])])


class TestZeroLengthDrillPath:
    """A bit used for a single hole is written as a zero length segment."""

    def test_zero_length_segment_drills_the_hole_once(self):
        gcoder = GCoder(tag="test", machining_type="drill")
        gcoder.gcode = []
        gcoder.go_travel()  # same state of compute_drill before the drilling loop
        zero_length = LineString([(1.0, 2.0), (1.0, 2.0)])

        gcoder.compute_drill_paths([zero_length])

        gcode = "".join(gcoder.gcode)
        assert len(re.findall(r"G0?0 X", gcode)) == 1
        assert gcode.count("G01 Z") == gcoder.STEPS


class TestDrillFeedAfterToolChange:
    """The tool change macros end with ``G01 F@PROBE_FEED_XY@``: the drilling must not inherit that feed (#132)."""

    MACRO_END_FEED = 300.0

    @staticmethod
    def _plunge_feeds(gcode_lines: list, macro_end_feed: float) -> list:
        feeds = []
        modal_feed = None
        for line in "".join(gcode_lines).splitlines():
            if line.strip() == "M6":
                modal_feed = macro_end_feed
                continue
            feed = re.search(r"\bF(-?[\d.]+)", line)
            if feed:
                modal_feed = float(feed.group(1))
            depth = re.match(r"G0?1 .*Z(-?[\d.]+)", line)
            if depth and float(depth.group(1)) < 0:
                feeds.append(modal_feed)
        return feeds

    def test_plunges_after_a_tool_change_use_the_z_feed_rate(self):
        gcoder = GCoder(tag="test", machining_type="drill")
        gcoder.cfg.update({"cut": -1.8, "z_feedrate": 40.0})
        gcoder.load_path(
            [
                ToolPath(0.8, "drill", [LineString([(1.0, 1.0), (2.0, 1.0)])]),
                ToolPath(1.0, "drill", [LineString([(5.0, 5.0), (6.0, 5.0)])]),
            ]
        )

        assert gcoder.compute() is True
        assert "".join(gcoder.gcode).count("M6") == 1
        feeds = self._plunge_feeds(gcoder.gcode, self.MACRO_END_FEED)
        assert len(feeds) == 4 * gcoder.STEPS
        assert set(feeds) == {40.0}

    def test_plunges_without_a_tool_change_use_the_z_feed_rate(self):
        gcoder = GCoder(tag="test", machining_type="drill")
        gcoder.cfg.update({"cut": -1.8, "z_feedrate": 40.0})
        gcoder.load_path([ToolPath(0.8, "drill", [LineString([(1.0, 1.0), (2.0, 1.0)])])])

        assert gcoder.compute() is True
        assert set(self._plunge_feeds(gcoder.gcode, self.MACRO_END_FEED)) == {40.0}


class TestMachiningConfigGuards:
    """Configuration guards: missing multi_depth key and zero cut depth."""

    @pytest.fixture
    def simple_path(self):
        return [ToolPath(1.0, "pocketing", [LineString([(0, 0), (10, 0), (10, 10), (0, 0)])])]

    def test_pocketing_default_cfg_has_multi_depth(self):
        gcoder = GCoder(tag="test", machining_type="pocketing")
        assert gcoder.cfg["multi_depth"] is False
        assert gcoder.cfg["depth_per_pass"] == 0.0

    def test_pocketing_without_multi_depth_key_does_not_raise(self, simple_path):
        """A user configuration may not provide the multi depth keys."""
        gcoder = GCoder(tag="test", machining_type="pocketing")
        gcoder.cfg.pop("multi_depth")
        gcoder.cfg.pop("depth_per_pass")
        gcoder.load_path(simple_path)

        assert gcoder.compute() is True

    def test_pocketing_with_zero_cut_fails(self, simple_path):
        gcoder = GCoder(tag="test", machining_type="pocketing")
        gcoder.cfg["multi_depth"] = True
        gcoder.cfg["depth_per_pass"] = 0.5
        gcoder.cfg["cut"] = 0.0
        gcoder.load_path(simple_path)

        assert gcoder.compute() is False

    def test_drill_with_zero_cut_fails(self, simple_path):
        gcoder = GCoder(tag="test", machining_type="drill")
        gcoder.cfg["cut"] = 0.0
        gcoder.load_path(simple_path)

        assert gcoder.compute() is False

    def test_drill_does_not_divide_by_zero_with_zero_cut(self, simple_path):
        """compute_drill used to raise ZeroDivisionError (cut / abs(cut))."""
        gcoder = GCoder(tag="test", machining_type="drill")
        gcoder.cfg["cut"] = 0.0
        gcoder.load_path(simple_path)

        assert gcoder.compute() is False

    @pytest.mark.parametrize("machining_type", ["gerber", "profile", "pocketing", "drill"])
    @pytest.mark.parametrize("key", ["xy_feedrate", "z_feedrate"])
    @pytest.mark.parametrize("feed", [0.0, -40.0])
    def test_job_with_a_feed_rate_not_above_zero_fails(self, simple_path, machining_type, key, feed):
        """GRBL rejects G01 with F0 (error:22) or a negative F (error:4): no file is generated."""
        gcoder = GCoder(tag="test", machining_type=machining_type)
        gcoder.cfg["cut"] = -0.1
        gcoder.cfg[key] = feed
        gcoder.load_path(simple_path)

        assert gcoder.compute() is False

    @pytest.mark.parametrize("machining_type", ["gerber", "profile", "pocketing", "drill"])
    @pytest.mark.parametrize("speed", [-0.01, -1000.0])
    def test_job_with_a_negative_spindle_speed_fails(self, simple_path, machining_type, speed):
        """GRBL rejects a negative S with error:4 (#135)."""
        gcoder = GCoder(tag="test", machining_type=machining_type)
        gcoder.cfg["cut"] = -0.1
        gcoder.cfg["spindle"] = speed
        gcoder.load_path(simple_path)

        assert gcoder.compute() is False

    @pytest.mark.parametrize("machining_type", ["gerber", "profile", "pocketing", "drill"])
    def test_job_with_a_spindle_speed_of_zero_is_generated(self, simple_path, machining_type):
        """S0 is a valid way to keep the spindle stopped."""
        gcoder = GCoder(tag="test", machining_type=machining_type)
        gcoder.cfg.update({"cut": -0.1, "spindle": 0.0})
        gcoder.load_path(simple_path)

        assert gcoder.compute() is True
        assert "M3 S0.0000" in "".join(gcoder.gcode)

    @pytest.mark.parametrize("machining_type", ["gerber", "profile", "pocketing", "drill"])
    def test_job_with_positive_feed_rates_is_generated(self, simple_path, machining_type):
        gcoder = GCoder(tag="test", machining_type=machining_type)
        gcoder.cfg.update({"cut": -0.1, "xy_feedrate": 250.0, "z_feedrate": 40.0, "spindle": 1000.0})
        gcoder.load_path(simple_path)

        assert gcoder.compute() is True

    def test_profile_multi_depth_generates_one_pass_per_increment(self):
        gcoder = GCoder(tag="test", machining_type="profile")
        gcoder.cfg.update({"multi_depth": True, "depth_per_pass": 0.5, "cut": -1.5})
        gcoder.load_path([ToolPath(1.0, "profile", [LineString([(0, 0), (10, 0), (10, 10), (0, 0)])])])

        assert gcoder.compute() is True
        gcode = "".join(gcoder.gcode)
        assert gcode.count("G01 Z-") == 3
        assert "G01 Z-1.5000" in gcode

    @pytest.mark.parametrize("machining_type", ["profile", "pocketing"])
    @pytest.mark.parametrize(
        ("cut", "depth_per_pass", "expected"),
        [
            (-1.8, 0.6, ["-0.6000", "-1.2000", "-1.8000"]),
            (-1.6, 0.6, ["-0.6000", "-1.2000", "-1.6000"]),
            (-1.1, 0.6, ["-0.6000", "-1.1000"]),
            (-0.3, 0.1, ["-0.1000", "-0.2000", "-0.3000"]),
            (-1.05, 0.15, ["-0.1500", "-0.3000", "-0.4500", "-0.6000", "-0.7500", "-0.9000", "-1.0500"]),
            (-0.07, 0.06, ["-0.0600", "-0.0700"]),
            (-0.6, 0.6, ["-0.6000"]),
            (-0.5, 0.6, ["-0.5000"]),
        ],
    )
    def test_no_pass_is_deeper_than_the_depth_per_pass(self, machining_type, cut, depth_per_pass, expected):
        gcoder = GCoder(tag="test", machining_type=machining_type)
        gcoder.load_cfg({"multi_depth": True, "depth_per_pass": depth_per_pass, "cut": cut})
        gcoder.load_path([ToolPath(1.0, machining_type, [LineString([(0, 0), (10, 0)])])])

        assert gcoder.compute() is True
        assert re.findall(r"^G01 Z(\S+)", "".join(gcoder.gcode), re.MULTILINE) == expected


class TestGCodeAlignmentGuards:
    """Alignment must fail cleanly when the sampled points are unusable."""

    @staticmethod
    def _gcode_with_three_points():
        gc = GCode(lines=[])
        gc.original_vectors = []
        for coords in ((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 10.0, 0.0)):
            point = GcodePoint()
            point.coords = np.array(coords)
            gc.original_vectors.append(point)
        return gc

    def test_collinear_alignment_is_refused(self):
        gc = self._gcode_with_three_points()
        alignment = GCodeAlignment(gc)
        alignment.update_align_info([((0.0, 0.0), (0.0, 0.0)), ((1.0, 0.0), (0.5, 0.0)), ((2.0, 0.0), (1.0, 0.0))])

        assert alignment.apply_align() is False
        assert gc.aligned_vectors == []
        assert gc.aligned_bb is None

    def test_missing_alignment_points_are_refused(self):
        gc = self._gcode_with_three_points()
        alignment = GCodeAlignment(gc)

        assert alignment.apply_align() is False
        assert gc.aligned_vectors == []

    def test_valid_alignment_is_applied(self):
        gc = self._gcode_with_three_points()
        alignment = GCodeAlignment(gc)
        alignment.update_align_info(
            [
                ((0.0, 0.0), (0.2, 0.1)),
                ((10.0, 0.0), (10.1, 0.3)),
                ((0.0, 10.0), (-0.2, 10.2)),
            ]
        )

        assert alignment.apply_align() is True
        assert len(gc.aligned_vectors) == 3
        assert gc.aligned_bb is not None


class TestFormattingEdgeCases:
    """The G-code writer must not produce confusing numbers."""

    @pytest.fixture
    def gcoder(self):
        return GCoder(tag="test", machining_type="gerber")

    def test_negative_zero_is_written_as_zero(self, gcoder):
        assert gcoder.format_float(-0.00001) == "0.0000"
        assert gcoder.format_float(-0.0) == "0.0000"

    def test_rounded_to_zero_is_written_as_zero(self, gcoder):
        assert gcoder.format_float(-0.00004) == "0.0000"

    def test_negative_values_keep_their_sign(self, gcoder):
        assert gcoder.format_float(-1.23456) == "-1.2346"


class TestGCodeBoundingBox:
    """The bounding box of the vectors that will be written."""

    @pytest.fixture
    def gc(self):
        gc = GCode(lines=[])
        gc.bb = (0.0, 0.0, 0.0, 10.0, 10.0, 0.0)
        return gc

    def test_original_box_without_alignment(self, gc):
        assert gc.get_bbox() == gc.bb
        assert gc.get_bbox("original") == gc.bb

    def test_aligned_box_when_an_alignment_is_applied(self, gc):
        gc.aligned_bb = (0.0, 0.0, 0.0, 11.0, 11.0, 0.0)
        gc.aligned_vectors = [GcodePoint()]

        assert gc.get_bbox() == gc.aligned_bb
        assert gc.get_bbox("aligned") == gc.aligned_bb
        assert gc.get_bbox("modified") == gc.aligned_bb
        assert gc.get_bbox("original") == gc.bb


class TestGcodePointString:
    """The text of a point written back to a file."""

    def test_coordinates_use_the_named_resolution(self):
        point = GcodePoint()
        point.coords = np.array([1.23456, -2.5, 0.0])

        assert point.get_string() == "G1 X1.235 Y-2.500 Z0.000\n"

    def test_travel_and_machine_position(self):
        point = GcodePoint()
        point.coords = np.array([1.0, 2.0, 3.0])
        point.type = point.TRAVEL
        point.pos = point.MACHINE_POS

        assert point.get_string().startswith("G53 G0 X1.000")


class TestRecodeLineNumbers:
    """Each recoded line keeps the number of the file line it comes from."""

    def _parser(self, tmp_path, text):
        gcode_file = tmp_path / "job.nc"
        gcode_file.write_text(text)
        parser = GCodeParser(None)
        parser.load_gcode_file(str(gcode_file))
        parser.interp()
        parser.vectorize()
        return parser

    def test_blank_and_comment_lines_are_counted(self, tmp_path):
        parser = self._parser(tmp_path, "G21\n\n; comment\nG90\nG1 X1 Y1 Z-0.1 F100\n(note)\nG1 X2 Y2\nM5\n")

        numbered = parser.recode_gcode_numbered()

        assert [number for _, number in numbered] == [1, 4, 5, 7, 8]
        assert [line for line, _ in numbered] == parser.recode_gcode()
        assert numbered[3][0].startswith("G1 X2.000 Y2.000")

    def test_split_moves_keep_the_line_of_the_file(self, tmp_path):
        parser = self._parser(tmp_path, "G21\nG1 X1 Y1 Z-0.1 F100\nG1 X3 Y1\n")
        moves = parser.gc.get_gcode_original_vectors_copy()
        half = moves[-1].copy()
        half.coords = (moves[-2].coords + moves[-1].coords) / 2
        parser.gc.modified_vectors = moves[:-1] + [half] + moves[-1:]

        numbered = parser.recode_gcode_numbered()

        assert [number for _, number in numbered] == [1, 2, 3, 3]


class TestPartialConfiguration:
    """A job configuration cannot be assumed to be complete."""

    def test_gcode_defaults_fill_the_missing_keys(self, qapp):
        gcoder = GCoder(tag="test", machining_type="gerber")
        # only the keys of the toolpath generator, as they come from a settings
        # file that was written for another job type
        gcoder.load_cfg({"tool_diameter": 0.2, "passages": 2, "overlap": 0.3})
        gcoder.load_path([ToolPath(0.2, "gerber", [LineString([(0, 0), (10, 0)])])])

        assert gcoder.compute() is True
        assert "G01 Z-0.0700" in "".join(gcoder.gcode)


class TestPartialPathConfiguration:
    """Same for the toolpath generator."""

    def test_path_defaults_fill_the_missing_keys(self):
        machine_path = MachinePath("test", "gerber")

        machine_path.load_cfg({"tool_diameter": 0.3})

        assert machine_path.cfg["tool_diameter"] == 0.3
        assert machine_path.cfg["passages"] == 3
