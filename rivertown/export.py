"""Writes a finished world as plain data: a JSON array with one feature per line.
Any front end can read it; nothing in the file depends on Python."""
import json
import numpy as np, shapely
from shapely.geometry import Point, Polygon, MultiPoint, LineString, box
from shapely.ops import nearest_points
from shapely.strtree import STRtree
from skimage.measure import find_contours
from . import fields as F

r1 = lambda a: [round(float(v), 1) for v in np.asarray(a).ravel()]


def coords(g, detail=.08):
    if g.geom_type == 'Point': return r1(g.coords)
    if g.geom_type == 'LineString': return r1(g.simplify(.25).coords)
    return r1(g.simplify(detail).exterior.coords[:-1])


def countryside(T):
    """Woods are cleared and fields laid out as the town needs more bread."""
    rng = np.random.default_rng([T.seed, 9]); L = T.land; W, H = L.W, L.H
    P = [e for e in T.f if e['kind'] == 'plot']; years = np.arange(T.time['start'], T.time['end'] + 1, 10)
    n = np.array([sum(p['start'] <= y and (p['end'] is None or p['end'] > y) for p in P) for y in years])
    reach = 150 + 21 * np.sqrt(np.maximum.accumulate(n))
    def when(d):
        i = np.searchsorted(reach, d); return int(years[i]) if i < len(years) else None
    solid = [e for e in T.f if e['kind'] in ('plot', 'road', 'hall', 'market', 'wall', 'compound')]; tree = STRtree([e['geom'] for e in solid])
    trees = []; lost = np.zeros(L.h.shape, int) if L.lost is None else L.lost
    for x in np.arange(6, W, 13):
        for y in np.arange(6, H, 13):
            a, b = x + rng.uniform(-6, 6), y + rng.uniform(-6, 6); c = L.cell(a, b)
            if not lost[c] and (L.to_water[c] < 6 or L.water_mask[c]) or L.wood[c] + rng.uniform(-.3, .3) < .15: continue
            d = np.hypot(a - T.heart[0], b - T.heart[1]) * rng.uniform(.93, 1.07) * (1.7 if L.sl[c] > .19 else 1)
            t = when(d) or T.time['end'] + 1                                # still standing at the end
            for i in tree.query(Point(a, b).buffer(9), 'intersects'): t = min(t, solid[i]['start'])
            t = min(t, lost[c] or t)
            if t > T.time['start']: trees.append((round(a), round(b), int(t)))
    pts = [(x + rng.uniform(-38, 38), y + rng.uniform(-38, 38)) for x in range(-60, W + 130, 118) for y in range(-60, H + 130, 118)]
    water = (L.water_poly if L.gone is None else L.water_poly.difference(L.gone.buffer(1))).buffer(16); roads = shapely.unary_union([e['geom'] for e in T.f if e['kind'] == 'road' and e['through']]).buffer(6)
    lanes = [(e, e['geom'].buffer(3.8)) for e in T.f if e['kind'] == 'road' and not e['through'] and e['end'] != e['start']]
    if L.gone is not None: lanes += [(dict(start=e['end'], end=None), e['geom']) for e in T.f if e['kind'] == 'lost']          # fields give way to the sea too
    fields = []; walls = [e for e in T.f if e['kind'] == 'wall']
    for g in shapely.voronoi_polygons(MultiPoint(pts)).geoms:
        g = g.intersection(box(0, 0, W, H)).buffer(-5).difference(water).difference(roads)
        for q in getattr(g, 'geoms', [g]):
            if q.is_empty or q.geom_type != 'Polygon' or q.area < 1500: continue
            c = q.representative_point(); k = L.cell(c.x, c.y)
            if L.sl[k] > .17: continue
            t = when(np.hypot(c.x - T.heart[0], c.y - T.heart[1]) * .95)
            if t is None: continue
            end, cov = None, 0
            hits = sorted((solid[i] for i in tree.query(q, 'intersects') if solid[i]['kind'] != 'road'), key=lambda e: e['start'])
            for e in hits:
                cov += e['geom'].buffer(0).intersection(q).area
                if cov > .22 * q.area: end = e['start']; break
            for e in walls:
                if e['area'].contains(c): end = min(end or e['start'], e['start'])
            if end is not None and end <= t: continue
            gx, gy = np.gradient(L.h); an = np.arctan2(gx[k], gy[k])   # strips run down the slope
            for t0, t1, part in give_way(q, t, end, lanes): fields.append(dict(kind='field', start=t0, end=t1, wet=bool(L.flood[k]), a=round(float(an), 2), g=coords(part)))
    return trees, fields


def give_way(q, start, end, lanes):
    """A field as the lanes leave it: (start, end, piece) for each piece, from one change to the next. A field is laid out round the
    lanes that are there, gives way to a new one, and takes the ground back when a lane is given up."""
    near = [(e, g) for e, g in lanes if g.intersects(q) and (e['end'] is None or e['end'] > start) and (end is None or e['start'] < end)]
    turns = sorted({start} | {y for e, _ in near for y in (e['start'], e['end']) if y is not None and y > start and (end is None or y < end)})
    held = {}; out = []                                                        # pieces under the plough now, by outline, and since when
    for t in turns + [end]:
        now = {}
        if t != end:
            here = [g for e, g in near if e['start'] <= t and (e['end'] is None or e['end'] > t)]; left = q.difference(shapely.unary_union(here)) if here else q
            slits = [LineString(nearest_points(Polygon(h), g.exterior)).buffer(.3) for g in getattr(left, 'geoms', [left]) for h in getattr(g, 'interiors', [])]
            if slits: left = left.difference(shapely.unary_union(slits))               # only outlines are written, so a lane inside a field needs a way to its edge
            now = {g.wkb: g for g in getattr(left, 'geoms', [left]) if g.geom_type == 'Polygon' and g.area >= 600}
        out += [(t0, t, g) for k, (t0, g) in held.items() if k not in now]
        held = {k: held.get(k, (t, g)) for k, g in now.items()}
    return out


def export(T, path, title=None):
    L = T.land; out = []; W, H, C, NX, NY = L.W, L.H, L.C, L.NX, L.NY
    out.append(dict(kind='meta', name=T.name, note=title or '', seed=T.seed, w=W, h=H, start=T.time['start'], end=T.time['end'], step=T.time['step'],
                    heart=r1(T.heart), closing=T.closing, widths=T.sc['streets']['widths'], country=T.sc['country'], water=T.sc['site']['water'], trades=[dict(id=k, title=a['title']) for k, a in T.trades.items()], flow=[[round(x), round(y), round(a, 2)] for x, y, a in L.current()], log=T.log, layers=[{k: l[k] for k in ('id', 'kind', 'title', 'marks', 'start', 'full', 'end') if k in l} for l in T.layers.order], rock=[l['id'] for l in L.layers], places=[dict(name=d['name'], at=r1(d['at']), **({'sea': True} if 'sea' in d else {})) for d in T.dests]))
    k = max(1, round(F.GRID / C)); out[0]['mapgrid'] = dict(cell=k * C, nx=len(range(k // 2, NX, k)), first=(k // 2 + .5) * C)
    s = slice(1, None, 2)
    out.append(dict(kind='grid', cell=2 * C, nx=NX // 2, ny=NY // 2, height=np.round(L.h[s, s] * 10).astype(int).ravel().tolist(),
                    rock=''.join(map(str, L.rock[s, s].ravel())), flood=''.join('01'[int(v)] for v in L.flood[s, s].ravel())))
    for m in T.sc.get('maps', []): out.append(dict(kind='map', field=m['field'], title=m['title'], low=m['low'], high=m['high'], at=T.charts[m['field']]))
    for z in range(4, int(L.h.max()), 4):
        for c in find_contours(np.where(L.water_mask if L.lost is None else L.water_mask & (L.lost == 0), 2, L.h), z):
            if len(c) > 12: out.append(dict(kind='contour', z=z, g=r1(LineString((c[:, ::-1] + .5) * C).simplify(.9).coords)))
    if 'river' in L.offers:
        for g in getattr(L.water_poly, 'geoms', [L.water_poly]): out.append(dict(kind='river', g=coords(g)))
    if 'sea' in L.offers: out.append(dict(kind='depth', at=T.depths))          # on the grid of the maps
    trees, fields = countryside(T)
    out.append(dict(kind='trees', g=[v for t in trees for v in t])); out += fields
    keep = ('id', 'kind', 'start', 'end', 'maker', 'cause', 'why', 'title', 'road', 'plot', 'material', 'use', 'trade', 'floors', 'replaces', 'ring', 'grade', 'hist', 'closed', 'door', 'spans', 'shop', 'ground', 'dry')
    gone = {e['id'] for e in T.f if e['end'] is not None and e['end'] <= e['start']}      # made and unmade in one step
    def before(e):
        return [k for i in e.get('replaces') or [] for k in (before(T.f[i]) if i in gone else [i])]
    for e in T.f:
        if e['id'] in gone: continue
        if e.get('replaces'): e = {**e, 'replaces': before(e)}
        o = {k: e[k] for k in keep if e.get(k) is not None and e[k] is not False and e[k] != []}     # not `in`: 0 == False, and 0 is a good id
        if e['kind'] == 'road' and e['through']: o['through'] = round(e['through'], 1)
        if e.get('gaps'): o['empty'] = e['gaps']
        if e.get('was'): o['was'] = [[u, coords(g, T.form.detail)] for _, g, u in e['was']]
        if 'door' in o: o['door'] = r1(o['door'])
        o['g'] = coords(e['geom'], .5 if e['kind'] in ('sea', 'ground', 'lost') else T.form.detail)
        if e['kind'] == 'building' and e['geom'].interiors: o['holes'] = [r1(Polygon(h).simplify(T.form.detail).exterior.coords[:-1]) for h in e['geom'].interiors]      # courts, open to the sky
        out.append(o)
    with open(path, 'w') as f:
        f.write('[\n' + ',\n'.join(json.dumps(o, separators=(',', ':'), default=lambda v: v.item()) for o in out) + '\n]\n')
    return len(out)
