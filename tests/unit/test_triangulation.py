import os
import random
import subprocess
import sys
from unittest.mock import MagicMock, patch

import numpy as np
import pytest
import shapely
from shapely.affinity import rotate
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box

from TheAntFarm.shape_core.triangulation import TILE_VERTICES, triangulate
from TheAntFarm.shape_core.visual_manager import VisualLayer


def assert_same_shape(polygons, expected=None, **kwargs):
    """The triangles must cover the polygons exactly, without gaps and without overlaps."""
    vertices, triangles = triangulate(polygons, **kwargs)
    assert triangles.min() >= 0
    assert triangles.max() < len(vertices)
    pieces = shapely.polygons(vertices[triangles])
    if expected is None:
        expected = shapely.unary_union(polygons)
    covered = shapely.unary_union(pieces)
    assert covered.symmetric_difference(expected).area == pytest.approx(0, abs=1e-9 * expected.area)
    assert shapely.area(pieces).sum() == pytest.approx(expected.area)
    return vertices, triangles


class TestTriangulate:
    def test_a_convex_polygon_is_a_fan(self):
        _, triangles = assert_same_shape([box(0, 0, 2, 1)])
        assert len(triangles) == 2

    @pytest.mark.parametrize("reverse", [False, True])
    def test_a_concave_polygon_in_both_directions(self, reverse):
        points = [(0, 0), (4, 0), (4, 1), (1, 1), (1, 3), (4, 3), (4, 4), (0, 4)]
        assert_same_shape([Polygon(points[::-1] if reverse else points)])

    def test_aligned_vertices(self):
        assert_same_shape([Polygon([(0, 0), (1, 0), (2, 0), (4, 0), (4, 4), (2, 4), (2, 2), (1, 2), (0, 2)])])

    def test_a_hole_is_left_empty(self):
        assert_same_shape([box(0, 0, 10, 10).difference(box(4, 4, 6, 6))])

    def test_a_small_polygon_with_several_holes(self):
        holes = shapely.unary_union([box(x, y, x + 1, y + 1) for x in (1, 4, 7) for y in (1, 5)])
        polygon = box(0, 0, 9, 7).difference(holes)
        assert shapely.get_num_coordinates(polygon) < TILE_VERTICES
        assert_same_shape([polygon])

    def test_a_ground_plane_is_cut_into_tiles(self):
        holes = shapely.unary_union([Point(5 * x + 2.5, 5 * y + 2.5).buffer(1) for x in range(8) for y in range(8)])
        polygon = rotate(box(0, 0, 40, 40).difference(holes), 17)
        assert shapely.get_num_coordinates(polygon) > 10 * TILE_VERTICES
        assert_same_shape([polygon])

    def test_several_polygons_share_the_vertex_array(self):
        assert_same_shape([box(0, 0, 1, 1), Point(5, 5).buffer(1), box(10, 0, 14, 4).difference(box(11, 1, 12, 2))])

    def test_a_multipolygon_is_split(self):
        assert_same_shape([MultiPolygon([box(0, 0, 1, 1), box(3, 0, 4, 1)])])

    def test_a_polygon_that_crosses_itself_is_repaired(self):
        bow_tie = Polygon([(0, 0), (2, 2), (2, 0), (0, 2)])
        expected = MultiPolygon([Polygon([(0, 0), (1, 1), (0, 2)]), Polygon([(2, 0), (2, 2), (1, 1)])])
        assert_same_shape([bow_tie], expected)

    @pytest.mark.parametrize("polygons", [[], [Polygon()], [LineString([(0, 0), (1, 1)])]])
    def test_nothing_to_draw(self, polygons):
        vertices, triangles = triangulate(polygons)
        assert vertices.shape == (0, 2)
        assert triangles.shape == (0, 3)

    @pytest.mark.parametrize("seed", range(20))
    @pytest.mark.parametrize("tile_vertices", [15, TILE_VERTICES, 10_000])
    def test_random_tracks_and_planes(self, seed, tile_vertices):
        rng = random.Random(seed)
        tracks = shapely.unary_union(
            [
                LineString([(rng.uniform(0, 40), rng.uniform(0, 40)) for _ in range(4)]).buffer(rng.uniform(0.1, 1.5))
                for _ in range(5)
            ]
        )
        plane = rotate(box(0, 0, 40, 40), rng.uniform(0, 90)).difference(tracks)
        assert_same_shape(list(shapely.get_parts([tracks])), tile_vertices=tile_vertices)
        assert_same_shape(list(shapely.get_parts([plane])), tile_vertices=tile_vertices)

    def test_the_input_is_not_modified(self):
        polygons = [Polygon([(0, 0), (2, 2), (2, 0), (0, 2)])]
        original = polygons[0]
        triangulate(polygons)
        assert polygons[0] is original


def test_the_viewer_does_not_need_pyopengl():
    """PyOpenGL loads GLU from the system, where it can be missing."""
    code = (
        "import sys; sys.modules['OpenGL'] = None\n"
        "from TheAntFarm.shape_core.visual_manager import VisualLayer\n"
        "from vispy import scene\n"
    )
    environment = {**os.environ, "PYTHONPATH": os.pathsep.join(path for path in sys.path if path)}
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=environment)
    assert result.returncode == 0, result.stderr


def test_add_layer_draws_the_triangles():
    layer = object.__new__(VisualLayer)
    layer.canvas = MagicMock()
    layer.canvas.view.camera.up = "+z"
    layer.dark_background = True
    layer.meshes, layer.meshes_geom, layer.mesh_colors = {}, {}, {}
    layer._rebuild_index = MagicMock()

    with patch("TheAntFarm.shape_core.visual_manager.visuals") as visuals:
        layer.add_layer("top", [MagicMock(geom=box(0, 0, 2, 1)), MagicMock(geom=box(5, 0, 7, 1))], "red")

    set_data = visuals.Mesh.return_value.set_data.call_args
    points, triangles = set_data.args
    assert points.shape == (8, 3)
    assert np.all(points[:, 2] == 0)
    assert triangles.shape == (4, 3)
    np.testing.assert_array_equal(set_data.kwargs["face_colors"], [[1, 0, 0, 1]] * 4)
