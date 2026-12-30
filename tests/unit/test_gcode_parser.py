"""Tests of the G-code parser: the lines sent to the machine must do what the lines of the file say."""

import numpy as np
import pytest
from shapely.geometry import LineString

from TheAntFarm.shape_core.gcode_manager import GCode, GCodeAlignment, GCodeLeveler, GCodeParser, GCoder
from TheAntFarm.shape_core.path_types import ToolPath


def parse(text):
    parser = GCodeParser(None)
    parser.gc = GCode(text.splitlines(True))
    parser.interp()
    parser.vectorize()
    return parser


def shift(parser, dx=100.0, dy=0.0):
    """Align the G-code to a board moved by (dx, dy)."""
    alignment = GCodeAlignment(parser.gc)
    alignment.update_align_info([((x, y), (x + dx, y + dy)) for x, y in ((0, 0), (1, 0), (0, 1))])
    assert alignment.apply_align() is True
    return parser


def coords(parser):
    return [p.coords.tolist() for p in parser.gc.original_vectors[1:]]


class TestLinesWithoutCorrections:
    @pytest.mark.parametrize(
        "line",
        [
            "X10.05 Y2.5",
            "G0 X+5 Y1",
            "G90 G0 X1 Y1",
            "G1 X1 Y1 S500 F100",
            "G21 G90 G17 G94",
            "X10. Y5.",
            "G1 X.5 Y-.25",
            "G2 X5 Y5 I2.5 J0 F100",
            "G38.2 Z-5 F50",
            "G43.1 Z0.125",
            "G53 G0 Z-1",
            "G10 L20 P1 Z0",
            "T1 M6",
            "$H",
            "$#",
            "$J=G91 X1 F100",
            "$Config/Filename=Ant.yaml",
            "G1 X@PRE_POS_X@ F100",
            "53F 5D:",
        ],
    )
    def test_line_is_sent_as_it_is(self, line):
        assert parse(line + "\n").recode_gcode() == [line + "\n"]

    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            ("g01x1y2f100", "G1 X1 Y2 F100"),
            ("N10 G01 X1.10", "G1 X1.10"),
            ("G1 X1 ; a comment (nested)", "G1 X1"),
            ("(first) G1 X1 (second) Y2", "G1 X1 Y2"),
            ("M06 (bit 0.8)", "M6"),
            ("G38.20 Z-1", "G38.2 Z-1"),
            ("g1 x@pre_pos_x@", "G1 X@PRE_POS_X@"),
        ],
    )
    def test_equivalent_short_form(self, line, expected):
        assert parse(line + "\n").recode_gcode() == [expected + "\n"]

    def test_comments_and_blank_lines_are_not_sent(self):
        assert parse("%\n(a)\n\n; b\nN5\nG21\n%\n").recode_gcode_numbered() == [("G21\n", 6)]

    def test_relative_moves_are_kept(self):
        text = "G91\nG1 X5\nG1 Y5\nG90\n"
        assert "".join(parse(text).recode_gcode()) == text

    @pytest.mark.parametrize("machining_type", ["gerber", "profile", "pocketing", "drill"])
    def test_generated_job_keeps_every_value(self, machining_type):
        gcoder = GCoder("top", machining_type)
        paths = [LineString([(3, 3), (9.05, 3.0123)])]
        gcoder.load_path([ToolPath(0.8, machining_type, paths), ToolPath(0.6, machining_type, paths)])
        assert gcoder.compute() is True
        source = "".join(gcoder.gcode)

        written = [ln for ln in source.splitlines() if ln and not ln.startswith("(")]
        expected = [ln.replace("G01", "G1").replace("G00", "G0") + "\n" for ln in written]
        assert parse(source).recode_gcode() == expected

    def test_file_is_read_as_utf8(self, tmp_path):
        path = tmp_path / "job.nc"
        path.write_bytes("G21 ; unità\nG1 X1 ; \n".encode() + b"M5 ; \xe0\n")
        parser = GCodeParser(None)
        parser.load_gcode_file(str(path))
        parser.interp()

        assert parser.recode_gcode() == ["G21\n", "G1 X1\n", "M5\n"]


class TestPoints:
    def test_modal_moves(self):
        parser = parse("G1 X1 Y1 Z0\nX10.05\nY-2.5\nG0\nX0\n")

        assert coords(parser) == [[1, 1, 0], [10.05, 1, 0], [10.05, -2.5, 0], [0, -2.5, 0]]
        assert [p.type for p in parser.gc.original_vectors[1:]] == ["w", "w", "w", "t"]

    def test_relative_moves(self):
        parser = parse("G0 X5 Y5 Z0\nG91\nG1 X5\nG1 Y5\nG90 G1 X1\n")

        assert coords(parser) == [[5, 5, 0], [10, 5, 0], [10, 10, 0], [1, 10, 0]]
        assert parser.get_bbox() == (1, 5, 0, 10, 10, 0)

    def test_relative_move_from_an_unknown_position_is_not_a_point(self):
        assert parse("G91 G0 Z5\n").gc.original_vectors == []

    def test_arc_mode_is_not_the_distance_mode(self):
        assert coords(parse("G90 G91.1\nG1 X1 Y1\nG1 X2\n")) == [[1, 1, 0], [2, 1, 0]]

    @pytest.mark.parametrize("arc", ["G2 X5 Y6 I2 J2", "G91 G2 X5 Y6 I2 J2\nG90"])
    def test_move_after_an_arc_starts_from_its_end(self, arc):
        parser = parse(f"G0 X0 Y0 Z0\n{arc}\nG1 X9\n")

        assert coords(parser)[-1] == [9, 6, 0]

    @pytest.mark.parametrize(
        "line",
        ["G2 X5 Y5 I2 J2\nX9 Y9 I2 J2", "G38.2 Z-5\nZ-6", "G92 X0", "G10 L20 P1 Z0", "G28 Z1"],
    )
    def test_axis_words_of_other_commands_are_not_moves(self, line):
        assert coords(parse(f"G0 X1 Y1\n{line}\n")) == [[1, 1, 0]]


class TestLinesWithAlignment:
    def test_first_retract_does_not_move_x_and_y(self):
        parser = shift(parse("G21\nG0 Z0.7\nM3 S1000\nG0 X3 Y3\nG1 Z-0.07 F40\n"))

        assert parser.recode_gcode() == [
            "G21\n",
            "G0 Z0.700\n",
            "M3 S1000\n",
            "G0 X103.000 Y3.000 Z0.700\n",
            "G1 X103.000 Y3.000 Z-0.070 F40\n",
        ]

    def test_unknown_z_is_not_written(self):
        assert shift(parse("G0 X50 Y30\nG0 Z5\n")).recode_gcode() == [
            "G0 X150.000 Y30.000\n",
            "G0 X150.000 Y30.000 Z5.000\n",
        ]

    def test_z_is_not_written_after_a_move_in_machine_coordinates(self):
        lines = shift(parse("G0 X1 Y1 Z1\nG53 G0 Z-1\nG0 X5 Y5\n")).recode_gcode()

        assert lines[1:] == ["G53 G0 Z-1\n", "G0 X105.000 Y5.000\n"]

    def test_modal_moves_are_aligned(self):
        assert shift(parse("G1 X1 Y1 F100\nX10.05 Y2.5\n")).recode_gcode() == [
            "G1 X101.000 Y1.000 F100\n",
            "G1 X110.050 Y2.500\n",
        ]

    def test_other_words_of_the_line_are_kept(self):
        assert shift(parse("G90 G17 G54 G0 X1 Y1 S500 M3 F100\n")).recode_gcode() == [
            "G90 G17 G54 G0 X101.000 Y1.000 S500 M3 F100\n"
        ]

    def test_relative_moves_become_absolute(self):
        parser = shift(parse("G0 X5 Y5 Z0\nG91\nG1 X5\nY5\nG2 X1 Y1 I1 J0\nG1 X1\nM5\nG90\nG1 X0\n"))

        assert parser.recode_gcode() == [
            "G0 X105.000 Y5.000 Z0.000\n",
            "G91\n",
            "G90 G1 X110.000 Y5.000 Z0.000\n",
            "G1 X110.000 Y10.000 Z0.000\n",
            "G91\n",
            "G2 X1 Y1 I1 J0\n",
            "G90 G1 X112.000 Y11.000 Z0.000\n",
            "G91\n",
            "M5\n",
            "G90\n",
            "G1 X100.000 Y11.000 Z0.000\n",
        ]

    def test_relative_retract_from_an_unknown_position_is_kept(self):
        assert shift(parse("G91 G0 Z5\nG90 G0 X1 Y1\n")).recode_gcode() == ["G91 G0 Z5\n", "G90 G0 X101.000 Y1.000\n"]

    def test_line_numbers(self):
        parser = shift(parse("G0 X5 Y5 Z0\nG91\n\nG1 X5\nM5\n"))

        assert [number for _, number in parser.recode_gcode_numbered()] == [1, 2, 4, 5, 5]


def test_words_of_a_divided_move():
    """The spindle starts before the move and the program stops after it, whatever the number of parts."""
    parser = parse("G0 X5 Y0 Z0\nG1 X25 F100 S500 M3 M0\n")
    x, y = np.meshgrid(np.linspace(0, 50, 6), np.linspace(0, 50, 6))
    leveler = GCodeLeveler(parser.gc, (x, y, 0 * x))
    leveler.interp_grid_data()
    assert leveler.apply_abl() is True

    assert parser.recode_gcode()[1:] == [
        "G1 X10.000 Y0.000 Z0.000 F100 S500 M3\n",
        "G1 X20.000 Y0.000 Z0.000\n",
        "G1 X25.000 Y0.000 Z0.000 M0\n",
    ]
