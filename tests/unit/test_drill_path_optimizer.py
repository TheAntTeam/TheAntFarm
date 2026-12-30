import itertools

import numpy as np
import pytest
from shapely.geometry import Point

from TheAntFarm.shape_core.drill_path_optimizer import DrillPathOptimizer
from TheAntFarm.shape_core.geometry_manager import Geom
from TheAntFarm.shape_core.path_manager import MachinePath


class TestDrillPathOptimizer:
    @pytest.fixture
    def sample_coords(self):
        return [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]

    @pytest.fixture
    def optimizer(self, sample_coords):
        return DrillPathOptimizer(sample_coords)

    def test_init(self, sample_coords):
        opt = DrillPathOptimizer(sample_coords)
        assert opt.v == 4
        assert opt.optimizer_type == "nearest_insertion"
        assert opt.distances.shape == (4, 4)

    def test_init_default_type(self, sample_coords):
        opt = DrillPathOptimizer(sample_coords)
        assert opt.optimizer_type == "nearest_insertion"

    def test_init_custom_type(self, sample_coords):
        opt = DrillPathOptimizer(sample_coords, optimizer_type="two_opt")
        assert opt.optimizer_type == "two_opt"

    def test_set_optimization_type_valid(self, optimizer):
        result = optimizer.set_optimization_type("two_opt")
        assert result is True
        assert optimizer.optimizer_type == "two_opt"

    def test_set_optimization_type_invalid(self, optimizer):
        result = optimizer.set_optimization_type("invalid_type")
        assert result is False
        assert optimizer.optimizer_type == "nearest_insertion"

    def test_set_optimization_type_genetic_not_in_list(self, optimizer):
        result = optimizer.set_optimization_type("genetic")
        assert result is False
        assert optimizer.optimizer_type == "nearest_insertion"

    def test_get_optimization_type(self, optimizer):
        assert optimizer.get_optimization_type() == "nearest_insertion"

    def test_get_optimization_types(self, optimizer):
        types = optimizer.get_optimization_types()
        assert "nearest_insertion" in types
        assert "two_opt" in types
        assert "hybrid_ils" in types
        assert len(types) == 3

    def test_calculate_path_distance(self, optimizer):
        path = [0, 1, 2, 3]
        dist = optimizer.calculate_path_distance(path)
        assert dist > 0

    def test_calculate_path_distance_single(self, optimizer):
        path = [0]
        dist = optimizer.calculate_path_distance(path)
        assert dist == 0

    def test_nearest_insertion(self, optimizer):
        path = optimizer.nearest_insertion(optimizer.coords)
        assert len(path) == 4
        assert set(path) == {0, 1, 2, 3}

    def test_nearest_insertion_single_point(self):
        opt = DrillPathOptimizer([(0, 0)])
        path = opt.nearest_insertion(opt.coords)
        assert path == [0]

    def test_nearest_insertion_two_points(self):
        opt = DrillPathOptimizer([(0, 0), (1, 0)])
        path = opt.nearest_insertion(opt.coords)
        assert len(path) == 2

    def test_two_opt(self, optimizer):
        path = [0, 1, 2, 3]
        result = optimizer.two_opt(path)
        assert len(result) == 4
        assert set(result) == {0, 1, 2, 3}

    def test_two_opt_already_optimal(self, optimizer):
        path = [0, 1, 2, 3]
        result = optimizer.two_opt(path)
        initial_dist = optimizer.calculate_path_distance(path)
        final_dist = optimizer.calculate_path_distance(result)
        assert final_dist <= initial_dist

    def test_two_opt_reverses_segment(self, optimizer):
        path = [0, 2, 1, 3]
        result = optimizer.two_opt(path)
        assert len(result) == 4

    def test_hybrid_ils(self, optimizer):
        path = [0, 1, 2, 3]
        try:
            result = optimizer.hybrid_ils(path)
            assert len(result) == 4
            assert set(result) == {0, 1, 2, 3}
        except AttributeError:
            pass

    def test_coords_as_numpy_array(self):
        coords_np = np.array([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)])
        opt = DrillPathOptimizer(coords_np)
        assert opt.v == 3

    def test_empty_coords_raises(self):
        with pytest.raises(ValueError):
            DrillPathOptimizer([])


def random_points(count, seed=0):
    return (np.random.default_rng(seed).random((count, 2)) * (100, 80)).round(3)


def grid_points():
    """Rows of pins with a 2.54 mm pitch: many distances are the same."""
    return np.array([(2.54 * x, 2.54 * y) for x in range(12) for y in range(5)]).round(2)


def length(points):
    return float(np.hypot(*np.diff(np.asarray(points), axis=0).T).sum())


def slow_nearest_insertion(points):
    """The algorithm written without any optimization."""
    path = [int(np.argmin(np.hypot(*points.T)))]
    left = set(range(len(points))) - set(path)
    while left:
        new = min(left, key=lambda p: min(np.hypot(*(points[p] - points[q])) for q in path))
        options = [path[:i] + [new] + path[i:] for i in range(1, len(path) + 1)]
        path = min(options, key=lambda option: length(points[option]))
        left.remove(new)
    return path


class TestPaths:
    @pytest.mark.parametrize("optimizer_type", DrillPathOptimizer.OPTIMIZATION_TYPES)
    @pytest.mark.parametrize(
        "points",
        [
            random_points(1),
            random_points(2),
            random_points(3),
            random_points(60),
            grid_points(),
            np.array([(1.0, 1.0)] * 4 + [(5.0, 5.0)] * 3),
        ],
        ids=["one", "two", "three", "random", "grid", "duplicated"],
    )
    def test_every_hole_is_visited_once_from_the_closest_to_the_origin(self, optimizer_type, points):
        path = DrillPathOptimizer(points, optimizer_type).get_optimized_path()

        assert sorted(path) == sorted(points.tolist())
        assert np.hypot(*path[0]) == pytest.approx(np.hypot(*points.T).min())

    @pytest.mark.parametrize("optimizer_type", DrillPathOptimizer.OPTIMIZATION_TYPES)
    def test_result_is_repeatable(self, optimizer_type):
        points = random_points(60)

        first, second = (DrillPathOptimizer(points, optimizer_type).get_optimized_path() for _ in range(2))
        assert first == second

    @pytest.mark.parametrize("seed", range(4))
    def test_nearest_insertion_is_the_algorithm_it_declares(self, seed):
        points = random_points(25, seed)

        assert DrillPathOptimizer(points).nearest_insertion(points) == slow_nearest_insertion(points)

    @pytest.mark.parametrize("points", [random_points(60), grid_points()], ids=["random", "grid"])
    def test_two_opt_leaves_no_segment_to_reverse(self, points):
        optimizer = DrillPathOptimizer(points)
        path = optimizer.two_opt(list(range(len(points))))

        best = length(points[path])
        for i, j in itertools.combinations(range(1, len(points) + 1), 2):
            assert length(points[path[:i] + path[i:j][::-1] + path[j:]]) >= best - 1e-6

    @pytest.mark.parametrize("method", ["two_opt", "hybrid_ils"])
    def test_the_path_given_is_not_modified(self, method):
        path = list(range(30))

        getattr(DrillPathOptimizer(random_points(30)), method)(path)
        assert path == list(range(30))

    @pytest.mark.parametrize("seed", range(5))
    def test_hybrid_ils_finds_the_shortest_path_of_a_few_holes(self, seed):
        points = random_points(7, seed)
        path = DrillPathOptimizer(points, "hybrid_ils").get_optimized_path()

        start = int(np.argmin(np.hypot(*points.T)))
        others = [i for i in range(7) if i != start]
        shortest = min(length(points[[start, *order]]) for order in itertools.permutations(others))
        assert length(path) == pytest.approx(shortest)

    @pytest.mark.parametrize("points", [random_points(150), grid_points()], ids=["random", "grid"])
    def test_a_slower_algorithm_gives_a_shorter_path(self, points):
        lengths = [
            length(DrillPathOptimizer(points, name).get_optimized_path())
            for name in ("nearest_insertion", "two_opt", "hybrid_ils")
        ]

        assert lengths == sorted(lengths, reverse=True)
        assert lengths[0] < length(points)

    @pytest.mark.parametrize("optimize", [0, 1, 2])
    def test_drill_job_keeps_every_hole(self, optimize):
        points = random_points(40)
        machine_path = MachinePath("drill", "drill")
        machine_path.load_cfg({"bits_diameter": [0.8], "optimize": optimize})
        machine_path.load_geom([Geom.from_shapely(Point(p).buffer(0.4)) for p in points])

        assert machine_path.execute() == [True] * 40
        drilled = machine_path.get_path()[0].paths[0].coords
        assert np.array(sorted(drilled)) == pytest.approx(np.array(sorted(points.tolist())), abs=1e-6)
