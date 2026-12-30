import logging

import numpy as np
import numpy.linalg as nl
from scipy.spatial.distance import cdist, pdist, squareform

logger = logging.getLogger(__name__)

# A thin plate spline needs at least three non collinear control points: with
# fewer points the linear system is underdetermined or singular.
MIN_POINTS = 3

# Smallest ratio between the width and the length of the area covered by the points: with points almost on a
# line, the measuring errors are multiplied by about the inverse of this ratio far from the line.
MIN_SPREAD_RATIO = 0.02

# Smallest distance between two points, as a fraction of the largest one: two measures of the same hole would
# bend the whole board to follow their difference.
MIN_DISTANCE_RATIO = 0.001


def are_points_well_spread(points):
    """True when the points ([K x 2]) are distinct and cover an area, instead of being almost on a line."""
    distances = pdist(points)
    if distances.min() <= MIN_DISTANCE_RATIO * distances.max():
        return False
    length, width = nl.svd(points - points.mean(axis=0), compute_uv=False)
    return bool(width > MIN_SPREAD_RATIO * length)


class TpsCoefficients:
    def __init__(self, sampled_points):
        """
        Parameters
        ----------
        sampled_points : list of couples of a pair of coordinates
            The list of sampled points with corresponding control point. i.e.:
            [
              ((control_p0_x, control_p0_y), (sampled_p0_x, sampled_p0_y)),
              ((control_p1_x, control_p1_y), (sampled_p1_x, sampled_p1_y)),
              ((control_p2_x, control_p2_y), (sampled_p2_x, sampled_p2_y)),
              ...
            ]
        """

        self.sampled_points = sampled_points
        self.cx, self.cy = self.compute_tps_coeff()

    def get_control_points_stack(self):
        return self.get_points_stack(0)

    def get_sampled_points_stack(self):
        return self.get_points_stack(1)

    def get_points_stack(self, index):
        xs, ys = zip(*list(zip(*self.sampled_points))[index])  # get the coords of all points (control or sampled [0,1])
        return np.vstack([xs, ys]).T

    def compute_tps_coeff(self):

        cx = cy = None
        if len(self.sampled_points) < MIN_POINTS:
            logger.warning(
                f"At least {MIN_POINTS} sampled points are needed to compute the alignment, "
                f"{len(self.sampled_points)} given: alignment not available"
            )
            return cx, cy

        cps = self.get_control_points_stack()
        sps = self.get_sampled_points_stack()
        if not are_points_well_spread(cps) or not are_points_well_spread(sps):
            logger.warning("Sampled points are almost collinear or duplicated: alignment not available")
            return cx, cy

        # construct T Matrix
        tm = self.compute_t_matrix(cps)

        # solve cx, cy (coefficients for x and y)
        xt_aug = np.concatenate([sps[:, 0], np.zeros(3)])
        yt_aug = np.concatenate([sps[:, 1], np.zeros(3)])
        try:
            cx = nl.solve(tm, xt_aug)  # [K+3]
            cy = nl.solve(tm, yt_aug)
        except nl.LinAlgError:
            # Collinear or duplicated control points: the system is singular.
            logger.warning("Sampled points are collinear or duplicated: alignment not available")
            cx = cy = None
        return cx, cy

    @staticmethod
    def compute_t_matrix(cp):
        # cp: [K x 2] control points
        # tm: [(K+3) x (K+3)]
        k = cp.shape[0]
        tm = np.zeros((k + 3, k + 3))
        tm[:k, 0] = 1
        tm[:k, 1:3] = cp
        tm[k, 3:] = 1
        tm[k + 1:, 3:] = cp.T  # fmt: skip
        r = squareform(pdist(cp, metric="euclidean"))
        r = r * r
        r[r == 0] = 1  # a trick to make R ln(R) 0
        r = r * np.log(r)
        np.fill_diagonal(r, 0)
        tm[:k, 3:] = r
        return tm

    @staticmethod
    def lift_points(p, cp):
        # p: [n x 2], input points
        # cp: [k x 2], control points
        # p_lift: [n x (3+k)], lifted input points
        n, k = p.shape[0], cp.shape[0]
        p_lift = np.zeros((n, k + 3))
        p_lift[:, 0] = 1
        p_lift[:, 1:3] = p
        r = cdist(p, cp, "euclidean")
        r = r * r
        r[r == 0] = 1
        r = r * np.log(r)
        p_lift[:, 3:] = r
        return p_lift

    def compute_points_transform(self, gps):

        if self.cx is None or self.cy is None:
            return None, None

        cps = self.get_control_points_stack()

        # transform
        pg_lift = self.lift_points(gps, cps)  # [N x (K+3)]
        xgt = np.dot(pg_lift, self.cx.T)
        ygt = np.dot(pg_lift, self.cy.T)
        return xgt, ygt


class AlignManager:
    def __init__(self):
        self.sampled_points = []
        self.tps_coeff = None

    def load_sampled_points(self, sampled_points):
        self.sampled_points = sampled_points
        self.update_tps_coefficients()

    def is_sampled_point_loaded(self):
        """True when the loaded sampled points are enough to compute the alignment."""
        return len(self.sampled_points) >= MIN_POINTS

    def update_tps_coefficients(self):
        self.tps_coeff = TpsCoefficients(self.sampled_points)

    def compute_points_transform(self, points):
        if not self.is_sampled_point_loaded() or self.tps_coeff is None:
            return None
        if self.tps_coeff.cx is None or len(points) == 0:
            return None

        zgs = None
        if len(points[0]) == 3:
            xgs, ygs, zgs = list(zip(*points))
        else:
            xgs, ygs = list(zip(*points))

        gps = np.vstack([xgs, ygs]).T
        nxgs, nygs = self.tps_coeff.compute_points_transform(gps)

        if len(points[0]) == 3:
            new_points_coord = list(zip(nxgs, nygs, zgs))
        else:
            new_points_coord = list(zip(nxgs, nygs))
        return new_points_coord
