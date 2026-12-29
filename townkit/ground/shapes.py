"""Areas of ground and water: what is refused, and how they are cleaned after they were cut or joined."""

import shapely
from shapely import MultiPolygon, Polygon
from shapely.geometry.base import BaseGeometry

GRID = 0.01
"""Metres. Shapes are cut and joined on this grid. Without it the geometry library loses shapes whose edges
all but coincide."""


def polygons_of(shape: BaseGeometry) -> MultiPolygon:
    """The outlines in what cutting or joining gave, without points, lines and slivers."""
    parts = shapely.get_parts(shape).tolist()
    nested = [piece for part in parts for piece in shapely.get_parts(part).tolist()]
    outlines = [piece for piece in nested if isinstance(piece, Polygon)]
    return MultiPolygon([one for one in outlines if not one.buffer(-GRID).is_empty])


def largest(shape: BaseGeometry) -> Polygon:
    """The largest outline in what cutting or joining gave. It may be empty."""
    return max(polygons_of(shape).geoms, key=lambda piece: piece.area, default=Polygon())


def checked_area(shape: BaseGeometry, what: str) -> MultiPolygon:
    """The same area, always as a MultiPolygon. Refuses what is no area. It may be empty."""
    if not isinstance(shape, Polygon | MultiPolygon):
        raise TypeError(f"{what} must be a Polygon or a MultiPolygon, not a {type(shape).__name__}")
    if shape.has_z:
        raise ValueError(f"{what} has heights: shapes are flat")
    if not shape.is_valid:
        raise ValueError(f"{what} is not a sound shape: {shapely.is_valid_reason(shape)}")
    if isinstance(shape, MultiPolygon):
        return shape
    return MultiPolygon([] if shape.is_empty else [shape])
