import numpy as np
import pytest

from TheAntFarm.shape_core.align_manager import AlignManager, TpsCoefficients


class TestTpsCoefficients:
    @pytest.fixture
    def sample_sampled_points(self):
        """Sample points for TPS calculation."""
        return [
            ((0.0, 0.0), (0.0, 0.0)),
            ((1.0, 0.0), (1.1, 0.1)),
            ((0.0, 1.0), (-0.1, 1.1)),
            ((1.0, 1.0), (1.0, 1.0)),
        ]

    def test_init_with_valid_sampled_points(self, sample_sampled_points):
        """Test TpsCoefficients initialization with valid sampled points."""
        tps = TpsCoefficients(sample_sampled_points)
        assert tps.cx is not None
        assert tps.cy is not None

    def test_init_with_empty_sampled_points(self):
        """An empty list gives no coefficients instead of raising."""
        tps = TpsCoefficients([])
        assert tps.cx is None
        assert tps.cy is None

    def test_load_empty_sampled_points(self):
        """Loading an empty alignment must not raise and must disable alignment."""
        align_mgr = AlignManager()
        align_mgr.load_sampled_points([])

        assert align_mgr.is_sampled_point_loaded() is False
        assert align_mgr.compute_points_transform([(0.0, 0.0)]) is None

    def test_init_with_two_sampled_points(self):
        """Two points are not enough to solve the thin plate spline."""
        tps = TpsCoefficients([((0.0, 0.0), (0.0, 0.0)), ((1.0, 0.0), (1.0, 0.0))])
        assert tps.cx is None
        assert tps.cy is None

    def test_init_with_collinear_sampled_points(self):
        """Collinear points make the system singular: no coefficients, no crash."""
        collinear = [((0.0, 0.0), (0.0, 0.0)), ((1.0, 0.0), (1.0, 0.0)), ((2.0, 0.0), (2.0, 0.0))]
        tps = TpsCoefficients(collinear)
        assert tps.cx is None
        assert tps.cy is None

    def test_is_sampled_point_loaded_true(self):
        """Test is_sampled_point_loaded returns True with enough points."""
        align_mgr = AlignManager()
        align_mgr.sampled_points = [((0.0, 0.0), (0.0, 0.0)), ((1.0, 0.0), (1.0, 0.0)), ((0.0, 1.0), (0.0, 1.0))]
        assert align_mgr.is_sampled_point_loaded() is True

    def test_is_sampled_point_loaded_with_one_point(self):
        """One point is loaded but not enough for the alignment."""
        align_mgr = AlignManager()
        align_mgr.sampled_points = [((0.0, 0.0), (0.0, 0.0))]
        assert align_mgr.is_sampled_point_loaded() is False

    def test_is_sampled_point_loaded_false(self):
        """Test is_sampled_point_loaded returns False when no points."""
        align_mgr = AlignManager()
        assert align_mgr.is_sampled_point_loaded() is False

    def test_update_tps_coefficients(self):
        """Test update_tps_coefficients creates new TPS coefficients."""
        align_mgr = AlignManager()
        sampled_points = [
            ((0.0, 0.0), (0.0, 0.0)),
            ((1.0, 0.0), (1.1, 0.1)),
            ((0.0, 1.0), (-0.1, 1.1)),
        ]
        align_mgr.sampled_points = sampled_points
        align_mgr.update_tps_coefficients()
        assert align_mgr.tps_coeff is not None

    def test_compute_points_transform_with_z(self):
        """Test compute_points_transform with 3D points (x, y, z)."""
        align_mgr = AlignManager()
        sampled_points = [
            ((0.0, 0.0), (0.0, 0.0)),
            ((1.0, 0.0), (1.1, 0.1)),
            ((0.0, 1.0), (-0.1, 1.1)),
        ]
        align_mgr.load_sampled_points(sampled_points)

        points = [(0.5, 0.5, 1.0), (0.0, 1.0, 2.0)]
        result = align_mgr.compute_points_transform(points)
        assert result is not None
        assert len(result) == 2
        assert len(result[0]) == 3

    def test_compute_points_transform_without_z(self):
        """Test compute_points_transform with 2D points (x, y)."""
        align_mgr = AlignManager()
        sampled_points = [
            ((0.0, 0.0), (0.0, 0.0)),
            ((1.0, 0.0), (1.1, 0.1)),
            ((0.0, 1.0), (-0.1, 1.1)),
        ]
        align_mgr.load_sampled_points(sampled_points)

        points = [(0.5, 0.5), (0.0, 1.0)]
        result = align_mgr.compute_points_transform(points)
        assert result is not None
        assert len(result) == 2
        assert len(result[0]) == 2

    def test_compute_points_transform_no_tps_coeff(self):
        """Test compute_points_transform returns None when no TPS coefficients."""
        align_mgr = AlignManager()
        points = [(0.5, 0.5), (0.0, 1.0)]
        result = align_mgr.compute_points_transform(points)
        assert result is None

    def test_compute_points_transform_empty_points(self):
        """Test compute_points_transform returns None with empty points."""
        align_mgr = AlignManager()
        sampled_points = [
            ((0.0, 0.0), (0.0, 0.0)),
            ((1.0, 0.0), (1.1, 0.1)),
            ((0.0, 1.0), (-0.1, 1.1)),
        ]
        align_mgr.load_sampled_points(sampled_points)
        result = align_mgr.compute_points_transform([])
        assert result is None

    def test_compute_points_transform_single_point(self):
        """Test compute_points_transform with single point."""
        align_mgr = AlignManager()
        sampled_points = [
            ((0.0, 0.0), (0.0, 0.0)),
            ((1.0, 0.0), (1.1, 0.1)),
            ((0.0, 1.0), (-0.1, 1.1)),
        ]
        align_mgr.load_sampled_points(sampled_points)

        points = [(0.5, 0.5)]
        result = align_mgr.compute_points_transform(points)
        assert result is not None
        assert len(result) == 1


class TestSpreadOfThePoints:
    """Points almost on a line, or measured twice, solve the system but give a wrong alignment."""

    @staticmethod
    def _load(control, sampled=None):
        align_mgr = AlignManager()
        align_mgr.load_sampled_points(list(zip(control, control if sampled is None else sampled)))
        return align_mgr

    @pytest.mark.parametrize(
        "points",
        [
            [(0.1, 0.3), (0.2, 0.6), (0.3, 0.9), (0.7, 2.1)],
            [(5, 40), (95, 40), (50, 41)],
            [(5, 5), (50, 50.5), (95, 95)],
            [(0, 0), (100, 0), (0, 80), (0, 80)],
            [(0, 0), (100, 0), (0, 80), (0.02, 80)],
            [(3, 3), (3, 3), (3, 3)],
        ],
    )
    def test_unreliable_points_are_refused(self, points):
        square = [(0, 0), (100, 0), (0, 80), (100, 80)][: len(points)]

        assert self._load(points).compute_points_transform([(1, 1)]) is None
        assert self._load(square, points).compute_points_transform([(1, 1)]) is None

    @pytest.mark.parametrize(
        "points",
        [[(5, 5), (95, 5), (5, 75)], [(5, 40), (95, 40), (50, 45)], [(0, 0), (100, 0), (0, 8), (100, 8)]],
    )
    def test_narrow_boards_are_accepted(self, points):
        control = np.array(points, dtype=float)
        angle = np.radians(3)
        rotation = np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]])

        align_mgr = self._load(points, (control @ rotation + (10, 20)).tolist())

        result = align_mgr.compute_points_transform([(30.0, 6.0)])
        assert result[0] == pytest.approx(np.array([30.0, 6.0]) @ rotation + (10, 20))
