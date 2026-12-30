"""Tests of the auto bed levelling: they check the points and the G-code lines that reach the machine."""

import numpy as np
import pytest

from TheAntFarm.shape_core.gcode_manager import GCode, GCodeAlignment, GCodeLeveler, GCodeParser, GCoder


def parse(text):
    parser = GCodeParser(None)
    parser.gc = GCode(text.splitlines(True))
    parser.interp()
    parser.vectorize()
    return parser


def grid(surface, size=50.0, nodes=6):
    x, y = np.meshgrid(np.linspace(0, size, nodes), np.linspace(0, size, nodes))
    return x, y, surface(x, y)


def level(parser, surface, **kwargs):
    leveler = GCodeLeveler(parser.gc, grid(surface, **kwargs))
    leveler.interp_grid_data()
    assert leveler.apply_abl() is True
    return leveler


def slope(x, y):
    return 0.01 * x + 0.002 * y


def dome(x, y):
    return 0.2 * np.sin(x / 50 * np.pi)


def points_of_line(parser, line):
    return np.array([p.coords for p in parser.gc.modified_vectors if p.line == line])


class TestDivision:
    def test_long_move_is_divided_at_every_grid_line(self):
        parser = parse("G0 X5 Y5 Z0\nG1 X45 Y5\n")
        level(parser, slope)

        assert points_of_line(parser, 1)[:, 0] == pytest.approx([10, 20, 30, 40, 45])

    def test_long_move_follows_a_curved_surface(self):
        parser = parse("G0 X5 Y5 Z-0.07\nG1 X45 Y5\n")
        level(parser, dome)

        points = np.array([p.coords for p in parser.gc.modified_vectors[1:]])
        x = np.linspace(5, 45, 200)
        depth = np.interp(x, points[:, 0], points[:, 2]) - dome(x, 5)
        assert depth == pytest.approx(np.full(200, -0.07), abs=0.012)

    @pytest.mark.parametrize(("start", "end"), [((12, 13), (7, 8)), ((7, 8), (12, 13)), ((45, 3), (4, 41))])
    def test_points_go_forward_along_the_move(self, start, end):
        parser = parse(f"G0 X{start[0]} Y{start[1]} Z0\nG1 X{end[0]} Y{end[1]}\n")
        level(parser, slope)

        points = points_of_line(parser, 1)[:, :2]
        direction = np.subtract(end, start)
        progress = (points - start) @ direction / (direction @ direction)
        assert len(points) > 2
        assert np.all(np.diff(progress) > 0)
        assert points == pytest.approx(np.array(start) + np.outer(progress, direction))
        assert points[-1] == pytest.approx(end)

    def test_correction_is_applied_once(self):
        parser = parse("G0 X5 Y5 Z-0.1\nG1 X13 Y6\nG1 X45 Y40\n")
        level(parser, slope)

        for p in parser.gc.modified_vectors[1:]:
            assert p.coords[2] == pytest.approx(-0.1 + slope(p.coords[0], p.coords[1]))

    def test_z_of_a_ramp_is_interpolated(self):
        parser = parse("G0 X0 Y5 Z0\nG1 X40 Y5 Z-4\n")
        level(parser, lambda x, y: 0 * x)

        assert points_of_line(parser, 1)[:, 2] == pytest.approx([-1, -2, -3, -4])

    def test_move_that_ends_on_a_grid_line_has_no_duplicated_point(self):
        parser = parse("G0 X10 Y5 Z0\nG1 X20 Y5\n")
        level(parser, slope)

        assert len(points_of_line(parser, 1)) == 1

    def test_plunge_is_not_divided(self):
        parser = parse("G0 X10 Y10 Z1\nG1 Z-1 F40\n")
        level(parser, slope)

        assert parser.recode_gcode()[1:] == ["G1 X10.000 Y10.000 Z-0.880 F40\n"]

    def test_generated_lines(self):
        parser = parse("G90\nG0 X5 Y0 Z1\nG1 X25 Y0 F100\nM5\n")
        level(parser, lambda x, y: 0.01 * x)

        assert parser.recode_gcode() == [
            "G90\n",
            "G0 X5.000 Y0.000 Z1.050\n",
            "G1 X10.000 Y0.000 Z1.100 F100\n",
            "G1 X20.000 Y0.000 Z1.200\n",
            "G1 X25.000 Y0.000 Z1.250\n",
            "M5\n",
        ]
        assert [number for _, number in parser.recode_gcode_numbered()] == [1, 2, 3, 3, 3, 4]


class TestUnknownStart:
    """A move is not divided when the model does not know where the tool starts from."""

    def test_first_move(self):
        parser = parse("G0 X45 Y45\n")
        level(parser, slope)

        assert len(points_of_line(parser, 0)) == 1

    @pytest.mark.parametrize(
        "line", ["G2 X40 Y40 I5 J5", "G28", "G92 X0 Y0", "G53 G0 Z-1", "G55", "G38.2 Z-5 F50", "G1 X@PRE_POS_X@"]
    )
    def test_after_a_command_that_moves_the_tool_or_the_origin(self, line):
        parser = parse(f"G0 X5 Y5 Z0\n{line}\nG1 X45 Y5 Z0\nG1 X5 Y5\n")
        level(parser, slope)

        assert len(points_of_line(parser, 2)) == 1
        assert len(points_of_line(parser, 3)) > 1

    @pytest.mark.parametrize("line", ["G1 F100", "M3 S1000", "G4 P1", "T1", "M6", "; comment"])
    def test_after_a_command_that_leaves_the_tool_in_place(self, line):
        parser = parse(f"G0 X5 Y5 Z0\n{line}\nG1 X45 Y5\n")
        level(parser, slope)

        assert len(points_of_line(parser, 2)) == 5

    def test_z_is_not_written_until_it_is_known(self):
        parser = parse("G0 X5 Y5\nG1 X45\nG1 Z-1\n")
        level(parser, lambda x, y: 0.01 * x)

        assert parser.recode_gcode() == ["G0 X5.000 Y5.000\n", "G1 X45.000 Y5.000\n", "G1 X45.000 Y5.000 Z-0.550\n"]


class TestSurface:
    @pytest.mark.parametrize(("nx", "ny"), [(2, 2), (3, 3), (2, 5), (4, 4), (6, 4), (10, 10)])
    def test_surface_passes_through_the_probed_points(self, nx, ny):
        x, y = np.meshgrid(np.linspace(0, 60, nx), np.linspace(0, 40, ny))
        z = np.random.default_rng(0).normal(0, 0.05, x.shape)
        leveler = GCodeLeveler(parse("G0 X1 Y1\n").gc, (x, y, z))
        leveler.interp_grid_data()

        assert [leveler.ig(a, b) for a, b in zip(x.flat, y.flat)] == pytest.approx(z.ravel().tolist())

    def test_degenerate_grid_is_refused(self):
        parser = parse("G0 X1 Y1\nG1 X5\n")
        leveler = GCodeLeveler(parser.gc, grid(slope, nodes=1))
        leveler.interp_grid_data()

        assert leveler.apply_abl() is False
        assert parser.gc.modified_vectors == []

    def test_probed_grid_is_the_one_used_as_in_the_application(self):
        """Not square grid in machine coordinates, with the resolution of the machine in the positions."""
        parser = parse("G0 X5 Y5 Z0\nG1 X55 Y5\n")
        wco = (-100.0, -80.0, -10.0)
        noise = np.random.default_rng(0).uniform(-0.002, 0.002, (24, 2))
        nodes = [(x, y) for y in np.linspace(0, 40, 4) for x in np.linspace(0, 60, 6)]
        probes = [(x + dx + wco[0], y + dy + wco[1], slope(x, y) + wco[2]) for (x, y), (dx, dy) in zip(nodes, noise)]
        leveler = GCodeLeveler(parser.gc)
        leveler.get_grid_data(probes, (6, 4), (0, 0, wco[2]), wco)
        leveler.interp_grid_data()

        assert leveler.apply_abl() is True
        points = points_of_line(parser, 1)
        assert points[:, 0] == pytest.approx([12, 24, 36, 48, 55], abs=0.003)
        assert points[:, 2] == pytest.approx(slope(points[:, 0], 5), abs=1e-3)


def test_aligned_vectors_are_levelled():
    parser = parse("G0 X5 Y5 Z0\nG1 X25 Y5\n")
    alignment = GCodeAlignment(parser.gc)
    alignment.update_align_info([((0, 0), (10, 0)), ((1, 0), (11, 0)), ((0, 1), (10, 1))])
    assert alignment.apply_align() is True
    level(parser, slope)

    points = points_of_line(parser, 1)
    assert points[:, 0] == pytest.approx([20, 30, 35])
    assert points[:, 2] == pytest.approx(slope(points[:, 0], 5))


@pytest.mark.parametrize("valid", [True, False])
def test_new_alignment_discards_the_previous_levelling(valid):
    parser = parse("G0 X5 Y5 Z0\nG1 X25 Y5\n")
    level(parser, slope)
    alignment = GCodeAlignment(parser.gc)
    alignment.update_align_info([((0, 0), (10, 0)), ((1, 0), (11, 0)), ((0, 1), (10, 1))] if valid else [])

    assert alignment.apply_align() is valid
    assert parser.recode_gcode() == (
        ["G0 X15.000 Y5.000 Z0.000\n", "G1 X35.000 Y5.000 Z0.000\n"] if valid else ["G0 X5 Y5 Z0\n", "G1 X25 Y5\n"]
    )


def test_probing_commands():
    points = [(0.1 + 0.2, 1e-5), (30.0, 1e-5), (0.1 + 0.2, 20.0), (30.0, 20.0)]

    blocks, probes = GCoder("test", "commander").get_autobed_leveling_code(points, 1.0, -2, 50)

    probe = "G38.2 Z-2.0000 F50.0000\n"
    travel = "G00 Z1.0000\n"
    assert probes == 5
    assert blocks == [
        "G01 F50.0000\n" + travel + "G00 X0.3000 Y0.0000\n" + probe + travel,
        travel + "G00 X30.0000 Y0.0000\n" + probe + travel,
        travel + "G00 X0.3000 Y20.0000\n" + probe + travel,
        travel + "G00 X30.0000 Y20.0000\n" + probe + travel,
        travel + "G00 X15.1500 Y10.0000\n" + probe + "G10 P1 L20 Z0\n" + travel + "G00 X0.3000 Y0.0000\n",
    ]
