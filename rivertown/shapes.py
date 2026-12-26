"""Small helpers for shapes, shared by the town and its events."""


def big(g):
    """Largest polygon in whatever a geometry operation returned."""
    if g is None or g.is_empty: return None
    if not g.is_valid: g = g.buffer(0)
    ps = [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and not p.is_empty]
    return max(ps, key=lambda p: p.area) if ps else None
