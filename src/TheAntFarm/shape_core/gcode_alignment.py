"""Alignment of a loaded G-code to the real position of the board."""

import logging

import numpy as np

from .align_manager import AlignManager

logger = logging.getLogger(__name__)


class GCodeAlignment:
    def __init__(self, gc):
        self.gc = gc
        self.am = AlignManager()

    def update_align_info(self, align_point_data):
        self.am.load_sampled_points(align_point_data)

    def apply_align(self):
        logger.info("G-code alignment start")
        if self.gc is not None:
            # the bed levelling was computed on the previous position: it must be applied again
            self.gc.modified_vectors = []

        new_coords = None
        if self.gc is not None and self.am.is_sampled_point_loaded():
            logger.debug("Sampled points loaded")
            coords = [p.coords.copy() for p in self.gc.original_vectors]
            new_coords = self.am.compute_points_transform(coords)

        if self.gc is None or new_coords is None:
            # No G-code loaded, not enough sampled points or degenerate samples
            # (collinear/duplicated points): the alignment cannot be applied.
            logger.error("Alignment not applied: sampled points missing or invalid")
            if self.gc is not None:
                self.gc.aligned_vectors = []
                self.gc.aligned_bb = None
            return False

        avl = self.gc.get_gcode_original_vectors_copy()
        bb_max = [-1e6, -1e6, -1e6]
        bb_min = [1e6, 1e6, 1e6]
        for i, p in enumerate(avl):
            nc = np.array(new_coords[i])
            for z, e in enumerate(nc):
                bb_max[z] = max(bb_max[z], nc[z])
                bb_min[z] = min(bb_min[z], nc[z])
            p.coords = nc

        self.gc.aligned_vectors = avl
        self.gc.aligned_bb = tuple(bb_min + bb_max)
        logger.info("G-code alignment done")
        return True
