"""Auto bed levelling of a loaded G-code."""

import logging
import time

import numpy as np
import scipy.interpolate as spi

logger = logging.getLogger(__name__)


class GCodeLeveler:
    """Fit a G-code to the surface of the board, measured by probing the points of a grid."""

    # Shortest segment, in mm, created when a move is divided
    MIN_SEGMENT = 0.1

    def __init__(self, gc, grid_data=None):
        """``grid_data`` holds the X, Y and Z arrays of the grid as ``np.meshgrid`` returns them: a row per Y."""
        self.gc = gc
        if grid_data is not None:
            self.grid_data = grid_data
        else:
            self.grid_data = self.get_dummy_grid_data()
        self.ig = None

    def get_grid_axes(self):
        """The X of the columns and the Y of the rows of the grid."""
        # The mean absorbs the resolution of the machine in the positions it reports
        return np.mean(self.grid_data[0], axis=0), np.mean(self.grid_data[1], axis=1)

    def get_dummy_grid_data(self):
        grid_steps = 10
        if self.gc is not None:
            bb = self.gc.get_bbox()
            if bb is not None:
                x_min = bb[0]
                y_min = bb[1]
                delta_x = bb[3] - bb[0]
                delta_y = bb[4] - bb[1]
                delta_i = np.sqrt(delta_x * delta_x + delta_y * delta_y)
                delta_z = 0.2
                delta_z0 = -0.1
                xi = np.linspace(0.0, delta_x, grid_steps)
                yi = np.linspace(0.0, delta_y, grid_steps)
                X, Y = np.meshgrid(xi, yi)
                Z = np.sqrt(np.square(X) + np.square(Y)) / delta_i * delta_z + delta_z0
                X += x_min
                Y += y_min
                return X, Y, Z

    def get_grid_data(self, probe_results, steps, last_probe, wco_offset=(0, 0, 0)):
        """Load the probed points, listed row by row; ``steps`` are the points along X and along Y."""
        x, y, z = zip(*probe_results)
        shape = (steps[1], steps[0])
        X = np.array(x).reshape(shape) - wco_offset[0]
        Y = np.array(y).reshape(shape) - wco_offset[1]
        Z = np.array(z).reshape(shape) - last_probe[2]
        self.grid_data = [X, Y, Z]
        return X, Y, Z

    def interp_grid_data(self):
        """Compute the surface that passes through all the points of the grid."""
        self.ig = None
        if self.grid_data is None:
            return
        x, y = self.get_grid_axes()
        if min(len(x), len(y)) < 2 or np.any(np.diff(x) <= 0) or np.any(np.diff(y) <= 0):
            logger.error("Bed levelling not available: the grid needs at least 2 distinct points along X and Y")
            return
        # A cubic surface needs 4 points along each axis: a smaller grid lowers the degree
        surface = spi.RectBivariateSpline(
            x, y, np.asarray(self.grid_data[2]).T, kx=min(3, len(x) - 1), ky=min(3, len(y) - 1)
        )
        self.ig = lambda xnew, ynew: float(surface.ev(xnew, ynew))

    def apply_abl(self):
        """Add the height of the surface to every point of the G-code.

        A move is divided where it crosses the lines of the grid, so that its Z follows the surface along the
        whole move and not only at its ends.
        """
        if self.gc is None or self.ig is None:
            return False

        ta = time.perf_counter()
        logger.info("Advanced auto bed levelling start")
        # the aligned vectors, when there is an alignment, are the ones to level
        data = self.gc.aligned_vectors or self.gc.original_vectors

        mvl = []
        previous = None
        for p in data:
            sub_line = 0
            # A move that starts from an unknown point is not divided: the points could be outside the toolpath
            if p.linked:
                for t in self._get_grid_crossings(previous.coords, p.coords):
                    nip = p.copy()
                    nip.coords = previous.coords + t * (p.coords - previous.coords)
                    nip.coords[2] += self.ig(nip.coords[0], nip.coords[1])
                    nip.sub_line = sub_line
                    mvl.append(nip)
                    sub_line += 1
            nwp = p.copy()
            nwp.coords[2] += self.ig(nwp.coords[0], nwp.coords[1])
            nwp.sub_line = sub_line
            mvl.append(nwp)
            previous = p

        self.gc.modified_vectors = mvl
        logger.info(f"Advanced auto bed levelling completed in {time.perf_counter() - ta:.3f} s")
        return True

    def _get_grid_crossings(self, start, end):
        """Where the segment crosses the lines of the grid, as sorted fractions of its length."""
        delta = end[:2] - start[:2]
        length = np.linalg.norm(delta)
        if length <= self.MIN_SEGMENT:
            return []

        fractions = []
        for axis, lines in enumerate(self.get_grid_axes()):
            if delta[axis] != 0:
                fractions += ((lines - start[axis]) / delta[axis]).tolist()

        min_step = self.MIN_SEGMENT / length
        crossings = []
        last = 0.0
        for t in sorted(fractions):
            if t - last >= min_step and 1.0 - t >= min_step:
                crossings.append(t)
                last = t
        return crossings
