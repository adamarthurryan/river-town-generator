"""Small helpers for shapes, shared by the town and its events."""
from shapely import affinity
from shapely.geometry import box
from shapely.ops import unary_union


def big(g):
    """Largest polygon in whatever a geometry operation returned."""
    if g is None or g.is_empty: return None
    if not g.is_valid: g = g.buffer(0)
    ps = [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and not p.is_empty]
    if not ps: return None
    g = max(ps, key=lambda p: p.area)
    return g if g.is_valid else big(g.buffer(0))             # a part can be invalid though the whole was not


def footprints(buildings, angle, at=(0, 0), scale=1):
    """Outlines of a group of buildings turned by `angle` degrees about `at`. Each is a union of its `parts`,
    boxes given as [along, across, length, breadth] with the middle measured from `at`."""
    return [affinity.translate(affinity.rotate(affinity.scale(unary_union([box(x - l / 2, y - b / 2, x + l / 2, y + b / 2) for x, y, l, b in B['parts']]),
                                                              scale, scale, origin=(0, 0)), angle, origin=(0, 0)), *at) for B in buildings]
