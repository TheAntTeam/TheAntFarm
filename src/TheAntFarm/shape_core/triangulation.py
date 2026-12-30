"""Split polygons, also with holes, into triangles that the viewer can draw.

It only needs Shapely and NumPy. The large polygons are cut into tiles, because
the time taken by the ear clipping grows with the square of the vertices. A piece
that still has a hole is cut through the hole, so that every piece is a simple
ring. The convex pieces are split into a fan, the others by clipping their ears.
"""

import logging
import math
from typing import Any, List, Sequence, Set, Tuple

import numpy as np
import shapely

logger = logging.getLogger(__name__)

#: Polygons with more vertices than this are cut into tiles of about this size.
TILE_VERTICES = 70
#: Cross products up to this value are considered zero (aligned points).
EPS = 1e-12


def triangulate(polygons: Sequence[Any], tile_vertices: int = TILE_VERTICES) -> Tuple[np.ndarray, np.ndarray]:
    """Triangulate a list of polygons.

    Parameters
    ----------
    polygons : sequence of shapely.geometry.Polygon | shapely.geometry.MultiPolygon
        Polygons that cross themselves are repaired with the even-odd rule. The
        empty ones, and the geometries without an area, are ignored.
    tile_vertices : int
        Polygons with more vertices than this are cut into tiles.

    Returns
    -------
    tuple of (numpy.ndarray, numpy.ndarray)
        The vertices, with shape (n, 2), and the triangles, with shape (m, 3), as
        positions in the array of the vertices.
    """
    geoms = np.array(polygons, dtype=object)
    invalid = ~shapely.is_valid(geoms)
    geoms[invalid] = shapely.make_valid(geoms[invalid])

    pieces = _open_holes(_cut_into_tiles(_polygon_parts(geoms), tile_vertices))
    if len(pieces) == 0:
        return np.empty((0, 2)), np.empty((0, 3), dtype=np.int64)

    vertices, piece_ids = _open_rings(pieces)
    counts = np.bincount(piece_ids, minlength=len(pieces))
    ends = np.cumsum(counts)
    starts = ends - counts

    positions = np.arange(len(vertices))
    previous = positions - 1
    previous[starts] = ends - 1
    following = positions + 1
    following[ends - 1] = starts
    side_in = vertices - vertices[previous]
    side_out = vertices[following] - vertices
    reflex = side_in[:, 0] * side_out[:, 1] - side_in[:, 1] * side_out[:, 0] <= EPS
    is_convex = np.bincount(piece_ids, weights=reflex, minlength=len(pieces)) == 0

    # The fan of a convex piece: its first vertex with every side that does not touch it
    first = starts[piece_ids]
    in_fan = is_convex[piece_ids] & (positions > first) & (positions < ends[piece_ids] - 1)
    fans = np.stack([first[in_fan], positions[in_fan], positions[in_fan] + 1], axis=1)

    xs = vertices[:, 0].tolist()
    ys = vertices[:, 1].tolist()
    ears: List[int] = []
    for piece in np.flatnonzero(~is_convex):
        start, end = int(starts[piece]), int(ends[piece])
        reflex_ids = set(np.flatnonzero(reflex[start:end]).tolist())
        ears += [start + i for i in _clip_ears(xs[start:end], ys[start:end], reflex_ids)]

    return vertices, np.concatenate([fans, np.array(ears, dtype=np.int64).reshape(-1, 3)])


def _polygon_parts(geoms: Any) -> np.ndarray:
    """The non-empty polygons contained in the geometries, also inside collections."""
    parts = shapely.get_parts(shapely.get_parts(geoms))
    return parts[(shapely.get_type_id(parts) == shapely.GeometryType.POLYGON) & ~shapely.is_empty(parts)]


def _cut_into_tiles(polygons: np.ndarray, tile_vertices: int) -> np.ndarray:
    """Cut the polygons with more than ``tile_vertices`` vertices with a grid."""
    sizes = shapely.get_num_coordinates(polygons)
    large = sizes > tile_vertices
    pieces = [polygons[~large]]
    for polygon, size in zip(polygons[large], sizes[large]):
        x_min, y_min, x_max, y_max = polygon.bounds
        tiles = size / tile_vertices
        columns = max(1, math.ceil(math.sqrt(tiles * (x_max - x_min) / (y_max - y_min))))
        rows = max(1, math.ceil(tiles / columns))
        xs = np.linspace(x_min, x_max, columns + 1)
        ys = np.linspace(y_min, y_max, rows + 1)
        # Cutting the columns first leaves less vertices to every cut of the rows
        strips = shapely.intersection(polygon, shapely.box(xs[:-1], y_min, xs[1:], y_max))
        boxes = shapely.box(
            np.repeat(xs[:-1], rows), np.tile(ys[:-1], columns), np.repeat(xs[1:], rows), np.tile(ys[1:], columns)
        )
        pieces.append(_polygon_parts(shapely.intersection(np.repeat(strips, rows), boxes)))
    return np.concatenate(pieces)


def _open_holes(polygons: np.ndarray) -> np.ndarray:
    """Cut the polygons through their holes, until no piece has a hole."""
    pieces = []
    holes = shapely.get_num_interior_rings(polygons)
    # Every cut opens at least one hole of each polygon
    for _ in range(int(holes.max(initial=0))):
        pieces.append(polygons[holes == 0])
        polygons, holes = polygons[holes > 0], holes[holes > 0]
        hole_bounds = shapely.bounds(shapely.get_interior_ring(polygons, holes // 2))
        x_cut = (hole_bounds[:, 0] + hole_bounds[:, 2]) / 2
        x_min, y_min, x_max, y_max = shapely.bounds(polygons).T
        sides = np.concatenate([shapely.box(x_min, y_min, x_cut, y_max), shapely.box(x_cut, y_min, x_max, y_max)])
        polygons = _polygon_parts(shapely.intersection(np.concatenate([polygons, polygons]), sides))
        holes = shapely.get_num_interior_rings(polygons)
        if not holes.any():
            break
    pieces.append(polygons)
    return np.concatenate(pieces)


def _open_rings(polygons: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """The counterclockwise outlines without the closing vertex, and the polygon of each vertex."""
    rings = shapely.get_exterior_ring(polygons)
    rings = np.where(shapely.is_ccw(rings), rings, shapely.reverse(rings))
    vertices, ring_ids = shapely.get_coordinates(rings, return_index=True)
    is_closing = np.append(ring_ids[1:] != ring_ids[:-1], True)
    return vertices[~is_closing], ring_ids[~is_closing]


def _cross(xs: List[float], ys: List[float], a: int, b: int, c: int) -> float:
    """Twice the signed area of the triangle: positive when a, b, c turn left."""
    return (xs[b] - xs[a]) * (ys[c] - ys[a]) - (ys[b] - ys[a]) * (xs[c] - xs[a])


def _is_ear(xs: List[float], ys: List[float], reflex: Set[int], a: int, b: int, c: int) -> bool:
    """True when no reflex vertex of the ring is inside the triangle."""
    ax, ay, bx, by, cx, cy = xs[a], ys[a], xs[b], ys[b], xs[c], ys[c]
    abx, aby, bcx, bcy, cax, cay = bx - ax, by - ay, cx - bx, cy - by, ax - cx, ay - cy
    corners = ((ax, ay), (bx, by), (cx, cy))
    for i in reflex:
        x, y = xs[i], ys[i]
        if (
            abx * (y - ay) - aby * (x - ax) >= -EPS
            and bcx * (y - by) - bcy * (x - bx) >= -EPS
            and cax * (y - cy) - cay * (x - cx) >= -EPS
            and (x, y) not in corners
        ):
            return False
    return True


def _clip_ears(xs: List[float], ys: List[float], reflex: Set[int]) -> List[int]:
    """Triangulate a counterclockwise ring without holes by clipping its ears.

    The loop works on plain floats: NumPy is slower on so few values at a time.
    ``reflex`` holds the vertices that do not turn left, and it is modified.
    """
    size = len(xs)
    previous = [size - 1, *range(size - 1)]
    following = [*range(1, size), 0]
    triangles: List[int] = []
    remaining = size
    skipped = 0
    current = 0
    while remaining > 3 and skipped <= remaining:
        before, after = previous[current], following[current]
        if current not in reflex:
            clipped = _is_ear(xs, ys, reflex, before, current, after)
            if clipped:
                triangles += (before, current, after)
        else:
            # An aligned vertex adds no area: it is removed without a triangle
            clipped = abs(_cross(xs, ys, before, current, after)) <= EPS
            if clipped:
                reflex.discard(current)
        if clipped:
            following[before], previous[after] = after, before
            remaining -= 1
            skipped = 0
            for i in (before, after):
                if _cross(xs, ys, previous[i], i, following[i]) <= EPS:
                    reflex.add(i)
                else:
                    reflex.discard(i)
        else:
            skipped += 1
        current = after

    before, after = previous[current], following[current]
    if remaining > 3:
        logger.warning("A polygon is not drawn completely: %d vertices left near (%s, %s)", remaining, xs[0], ys[0])
    elif _cross(xs, ys, before, current, after) > EPS:
        triangles += (before, current, after)
    return triangles
