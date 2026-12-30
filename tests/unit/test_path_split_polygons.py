"""Pocketing and profiles whose offset gives several polygons instead of one."""

import re

import pytest
from shapely.geometry import MultiPoint, MultiPolygon, Point, Polygon, box

from TheAntFarm.shape_core.gcode_manager import GCoder
from TheAntFarm.shape_core.geometry_manager import Geom
from TheAntFarm.shape_core.path_manager import MachinePath, get_contours

# two 5 x 5 squares joined by a 0.5 mm neck, where a 1 mm tool does not fit
DUMBBELL = Polygon(
    [(0, 0), (5, 0), (5, 2), (10, 2), (10, 0), (15, 0), (15, 5), (10, 5), (10, 2.5), (5, 2.5), (5, 5), (0, 5)]
)
OUTLINE = box(-10, -10, 90, 90)
HOLES = (box(5, 5, 10, 10), box(20, 20, 30, 30))
PLATE = box(0, 0, 50, 50).difference(HOLES[0]).difference(HOLES[1])


def make_path(machining_type, geoms, **cfg):
    machine_path = MachinePath("test", machining_type)
    machine_path.load_cfg({"tool_diameter": 1.0, **cfg})
    machine_path.load_geom([Geom.from_shapely(g) for g in geoms])
    return machine_path, machine_path.execute()


def milled_points(tool_paths, machining_type):
    """The end points of the G1 moves in the plane, as they are written in the G-code."""
    gcoder = GCoder("test", machining_type)
    gcoder.load_path(tool_paths)
    assert gcoder.compute() is True
    points = re.findall(r"^G01 X(\S+) Y(\S+)$", "".join(gcoder.gcode), re.MULTILINE)
    assert points
    return MultiPoint([(float(x), float(y)) for x, y in points])


class TestGetContours:
    def test_outline_comes_before_its_holes(self):
        ring = box(0, 0, 9, 9).difference(box(3, 3, 6, 6))

        contours = get_contours([ring, MultiPolygon([box(20, 0, 21, 1), box(30, 0, 31, 1)])])

        assert [c.bounds for c in contours] == [(0, 0, 9, 9), (3, 3, 6, 6), (20, 0, 21, 1), (30, 0, 31, 1)]

    def test_empty_geometries_are_skipped(self):
        assert get_contours([Polygon(), None, MultiPolygon()]) == []


class TestPocketing:
    def test_area_split_by_the_offset(self):
        machine_path, milled = make_path("pocketing", [DUMBBELL])

        (tool_path,) = machine_path.get_path()
        assert milled == [True]
        assert len(tool_path.paths) == 2
        assert all(DUMBBELL.buffer(-0.49).contains(path) for path in tool_path.paths)

        points = milled_points([tool_path], "pocketing")
        assert DUMBBELL.buffer(-0.49).contains(points)
        assert points.bounds == pytest.approx((0.5, 0.5, 14.5, 4.5), abs=0.02)

    def test_split_area_does_not_shift_the_result_of_the_others(self):
        machine_path, milled = make_path("pocketing", [box(30, 0, 30.2, 5), DUMBBELL, box(40, 0, 45, 5)])

        assert milled == [False, True, True]
        assert len(machine_path.get_path()[0].paths) == 3

    def test_split_slot_of_a_drill_job(self):
        machine_path, done = make_path(
            "drill", [DUMBBELL, Point(30, 0).buffer(0.4)], milling_tool=True, bits_diameter=[0.8]
        )

        pocketing, drill = machine_path.get_path()
        assert done == [True, True]
        assert (pocketing.machining_type, len(pocketing.paths)) == ("pocketing", 2)
        assert drill.machining_type == "drill"
        assert drill.paths[0].coords[0] == pytest.approx((30, 0), abs=1e-6)


class TestProfile:
    @pytest.mark.parametrize("geoms", [[OUTLINE, PLATE], [PLATE, OUTLINE]])
    def test_inner_polygon_with_several_holes(self, geoms):
        machine_path, _ = make_path("profile", geoms, margin=0.1, taps_type=0)

        (tool_path,) = machine_path.get_path()
        outside, *inside = tool_path.paths
        assert outside.bounds == pytest.approx((-10.6, -10.6, 90.6, 90.6), abs=0.02)
        assert sorted(path.bounds for path in inside) == [
            pytest.approx((5.6, 5.6, 9.4, 9.4), abs=0.01),
            pytest.approx((20.6, 20.6, 29.4, 29.4), abs=0.01),
        ]

        points = milled_points([tool_path], "profile")
        allowed = HOLES[0].buffer(-0.5).union(HOLES[1].buffer(-0.5)).union(OUTLINE.buffer(20).difference(OUTLINE))
        assert allowed.contains(points)

    def test_only_the_outside_has_the_tabs(self):
        machine_path, _ = make_path("profile", [OUTLINE, PLATE], margin=0.1, taps_type=3)

        paths = machine_path.get_path()[0].paths
        assert len([path for path in paths if not path.is_closed]) == 4
        assert len([path for path in paths if path.is_closed]) == 2

    def test_hole_split_by_the_offset(self):
        plate = box(-5, -5, 20, 10).difference(DUMBBELL)
        machine_path, _ = make_path("profile", [OUTLINE, plate], margin=0.0, taps_type=0)

        assert len(machine_path.get_path()[0].paths) == 3
