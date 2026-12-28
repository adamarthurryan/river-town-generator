"""Small helpers for shapes, shared by the town and its events."""
import numpy as np, shapely
from shapely import affinity
from shapely.geometry import MultiPolygon, Point, box
from shapely.ops import unary_union


def big(g):
    """Largest polygon in whatever a geometry operation returned."""
    if g is None or g.is_empty: return None
    if not g.is_valid: g = g.buffer(0)
    ps = [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and not p.is_empty]
    if not ps: return None
    g = max(ps, key=lambda p: p.area)
    return g if g.is_valid else big(g.buffer(0))             # a part can be invalid though the whole was not


def joined(gs, by=None):
    """The union of shapes that share walls, worked out to the centimetre: without a grid, walls that all but coincide can
    make the geometry library lose whole shapes. With `by`, only the parts near that shape count."""
    if by is not None: b = box(*by.bounds).buffer(4, join_style='mitre'); gs = [g.intersection(b) for g in gs if g.intersects(b)]
    return shapely.union_all([areas(g) for g in gs], grid_size=.01)


def areas(g):
    """The polygons in g, without the points and lines that cutting can leave behind."""
    if not g.is_valid: g = g.buffer(0)
    return g if g.geom_type in ('Polygon', 'MultiPolygon') else MultiPolygon([p for q in getattr(g, 'geoms', []) for p in getattr(q, 'geoms', [q]) if p.geom_type == 'Polygon'])


def minus(a, b): return areas(shapely.difference(areas(a), areas(b), grid_size=.01))
def common(a, b): return areas(shapely.intersection(areas(a), areas(b), grid_size=.01))


def within(lines, area):
    """The part of some lines inside an area."""
    try: return lines.intersection(area)
    except shapely.errors.GEOSException: return lines.intersection(box(*area.bounds))


def less(g, *others):
    """The largest piece of g outside the other shapes, on the same grid."""
    for o in others: g = big(minus(g, o)) if g is not None else None
    return g


def across(pts, way):
    """At each point of a line, the direction at right angles to it, on the side `way` points to in the middle."""
    t = np.gradient(pts, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; return n if n[len(n) // 2] @ way > 0 else -n


def footprints(buildings, angle, at=(0, 0), scale=1):
    """Outlines of a group of buildings turned by `angle` degrees about `at`. Each is a union of its `parts`,
    boxes given as [along, across, length, breadth] with the middle measured from `at`; or an oval `ring`
    of [length, breadth, thickness] with an open middle."""
    def shape(B):
        if 'ring' in B:
            l, b, t = B['ring']; o = Point(0, 0).buffer(1, 12); return affinity.scale(o, l / 2, b / 2).difference(affinity.scale(o, l / 2 - t, b / 2 - t))
        return unary_union([box(x - l / 2, y - b / 2, x + l / 2, y + b / 2) for x, y, l, b in B['parts']])
    return [affinity.translate(affinity.rotate(affinity.scale(shape(B), scale, scale, origin=(0, 0)), angle, origin=(0, 0)), *at) for B in buildings]
