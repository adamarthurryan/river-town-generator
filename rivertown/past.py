"""What one people leaves to the next: a town that empties, what remains of it, and the change of hands. The remains are records like any
other, of three kinds, each with the year it is lost:
trace     the line of a street nobody lives on. Its paving is easy going, so later ways may take it up again; or a plot ends there
ruin      what is left of a building of stone or brick. Newcomers take their stone from it, or clear it to build
oldwall   a stretch of a town wall nobody keeps up. It stands in the way until it falls, is robbed, or is mended

Nothing here knows which people came first. Whether anybody uses what is left follows from what it costs and what they weigh."""
import numpy as np, shapely
from itertools import groupby
from shapely.geometry import LineString, Point
from shapely.ops import split, substring, unary_union
from skimage.draw import polygon as fillpoly
from . import roads as R
from .events import Impossible, verb


def of(T, *kinds): return [e for e in T.remains if e['kind'] in kinds]


def leave(T, kind, geom, cause, lasts, **kw):
    """Puts a remnant on the map, which lasts so many years."""
    e = T.add(kind, geom, 'time', cause, **kw); e['lasts'] = T.t + lasts; L = T.land
    if kind == 'ruin': x, y = np.array(geom.exterior.xy) / L.C - .5; e['cells'] = np.array(fillpoly(y, x, (L.NY, L.NX))).T
    else: e['cells'] = np.unique([L.cell(*geom.interpolate(s).coords[0]) for s in np.arange(0, geom.length + 1, 2)], axis=0)
    T.remains.append(e); return e


def lose(T, e, why): T.close(e, why); T.remains = [o for o in T.remains if o is not e]


def ruin(T, b, years):
    """What a building leaves when it falls in; one of timber leaves nothing to see."""
    if 'rock' not in T.people.materials.get(b['material'], {}): return
    leave(T, 'ruin', shapely.Polygon(b['geom'].exterior), 'Left to fall, with nobody to mend it', T.means_rng.uniform(*years) * T.luck, title=f'Ruin of a {b["use"]}', material=b['material'], stock=b['geom'].area, replaces=[b['id']])


def forsake(T, r, years, ease):
    """A street with nobody on it: only its line and paving are left."""
    T.close(r, 'Nobody lived here any more'); T.roads.remove(r); T.stale = True
    leave(T, 'trace', r['geom'], 'Nobody keeps it up, but the paving can still be followed', T.means_rng.uniform(*years) * T.luck, title='Old street', ease=T.means_rng.uniform(*ease), replaces=[r['id']])


def close_compound(T, c, years):
    for b in T.lose(c, 'Given up when the town emptied'): ruin(T, b, years)


# ---- the town empties
@verb(optional=('luck',), years='range', keep='range', where='weights', named='text', decay='range', lapse='range', houses='range', public='range', walls='range', streets='range', paving='range', luck='range')
def dwindle(T, e, v, rng):
    """People leave over so many `years`, those highest on the fields in `where` first, until about `keep` households are left. Nobody comes
    in their place. Empty houses stand for `decay` years and their plots go back to open ground `lapse` years later. Then the ruins of `houses`, of
    `public` buildings, the `walls` and the `streets` last for so many years each, all times one draw of `luck` for the town. `paving` is how easy
    going an old street is, against rough ground at 1. When it is over, and fewer than 12 households are left, the public buildings, the wall and the
    bridge are given up, and travellers find their own way through."""
    n = T.households; keep = round(rng.uniform(*v['keep']))
    if n <= keep: raise Impossible('nobody to lose')
    T.waning = True; T.luck = rng.uniform(*v.get('luck', [1, 1])); T.slumps.append((T.t, T.goal - keep + 4, 1, 1.)); years = rng.uniform(*v['years'])
    T.leaving = dict(v, since=T.t, over=years, start=n, end=keep, rng=rng, public_ends={c['id']: T.t + years * rng.uniform(.4, 1) for c in T.compounds})


def turn(T):
    """One turn of emptying, and of time working on what is left."""
    if w := T.leaving:
        x = min(1, (T.t - w['since']) / w['over']); go = T.households - round(w['start'] + (w['end'] - w['start']) * x)
        ps = [p for p in T.plots.values() if not p['empty']]
        if go > 0:
            from . import fields
            T.find_centres(); s = fields.score(T, w['where'], [T.place(p, w['rng']) for p in ps])
            for i in np.argsort(-s)[:go]:
                falls = T.t + w['rng'].uniform(*w['decay']); T.vacate(ps[i], dict(named=w['named'], falls=falls, joined=0, lapses=falls + w['rng'].uniform(*w['lapse']), ruin=w['houses']))
        for c in [c for c in T.compounds if T.t >= w['public_ends'].get(c['id'], np.inf)]: close_compound(T, c, w['public'])
        empty_streets(T, w)
        if x == 1: finish(T, w)
    for e in [e for e in T.remains if e['lasts'] <= T.t]: lose(T, e, 'Lost under the soil' if e['kind'] == 'trace' else 'Fell, and grass grew over it')
    if T.since % 20 == 0 and T.plots:
        for e in of(T, 'trace'):
            if unary_union([p['geom'] for p in T.plots.values() if p['geom'].intersects(e['geom'])]).buffer(-.6).intersection(e['geom']).length > .5 * e['geom'].length: lose(T, e, 'Built over')


def empty_streets(T, w):
    used = {p['road'] for p in T.plots.values() if not p['empty']} | {c['road'] for c in T.compounds}
    for r in [r for r in T.roads if r.get('planned') and not r['through'] and r['id'] not in used]: forsake(T, r, w['streets'], w['paving'])
    if T.stale and T.roads: T.join_roads()


def finish(T, w):
    """The town is empty, or as good as."""
    T.leaving = None; why = 'Fell when nobody was left to mend it'
    if T.households >= 12: return
    for c in list(T.compounds): close_compound(T, c, w['public'])
    if T.walled:
        T.unwall('Nobody was left to man it', why); T.circuit = T.wall['area'], T.wall['geom']
        for p in T.wall['parts']:
            line = p['geom']; n = max(1, round(line.length / 24))
            for i in range(n): leave(T, 'oldwall', substring(line, i / n, (i + 1) / n, normalized=True), 'Nobody keeps it up', T.means_rng.uniform(*w['walls']) * T.luck, title='Old town wall', material=p['material'], stock=70, replaces=[p['id']])
    T.nobuild = None
    if T.bridge: T.close(T.bridge, why); T.bridge = None
    for f in T.with_role('trade'): T.lose(f, 'Nobody came to trade')
    wear(T, 'Travellers go round what is in their way, and keep to what is left of the paving'); empty_streets(T, w); T.join_roads(); T.stale = True


# ---- travellers
def wear(T, cause, shut=None):
    """Travellers find the easiest way between the places outside once more, with what stands on the ground now: along the planned streets, along the
    traces of old ones, through the gates of a wall, or of one about to be built on the cells in `shut`. Tracks nobody needs any more are given up."""
    L = T.land; cost = L.base_cost.copy(); going(T, cost); on = np.full(cost.shape, -1)
    for p in T.plots.values(): cost[p['ras']] += 4 if p['empty'] else 12
    cost[T.yards] += 60
    if T.walled: cost[T.wallmask] = 4000
    if shut is not None: cost[shut] = 4000
    for e in of(T, 'trace') + sorted((r for r in T.roads if r.get('planned')), key=lambda r: r['grade'][-1][1]):
        k = tuple(np.asarray(e['cells']).T); on[k] = e['id']
        if e['kind'] == 'road': cost[k] = np.where(L.water_mask[k], cost[k], .3)
    ways = []; flows = {}; T.weigh()
    for cells, *load in R.tracks(L, T.dests, cost): ways += pieces(T, cells, on, load, flows)
    for r in list(T.roads):
        if r.get('planned'): r.update(through=0., by={}, pairs={})
        elif r['through']: T.close(r, 'Travellers took another way'); T.roads.remove(r)
    for i, (w, by, pairs) in flows.items(): T.f[i].update(through=w, by=by, pairs=pairs)
    for g, (w, by, pairs) in ways: T.add_road(g, 'travellers', cause, w, by=by, pairs=pairs)
    ends = {r['id'] for r in T.roads}; tree = shapely.STRtree([r['geom'] for r in T.roads])
    for o in [*T.plots.values(), *T.compounds]:
        if o['road'] not in ends: o['road'] = T.roads[tree.nearest(Point(o['front'] if 'front' in o else o['c']))]['id']


def pieces(T, cells, on, load, flows):
    """A way as the parts that lie on a street, or on the trace of one, and the parts between them, each with its `load`: traffic, how much of it came by each way in other than road, and the pairs. Writes what goes along a street into `flows`."""
    runs = [[k, [c for _, c in g]] for k, g in groupby(zip([int(on[c]) for c in cells], cells), key=lambda o: o[0])]; out = []
    runs = [[k if len(c) > 2 else None, c] for k, c in runs]; met = []             # a street that is only crossed, or touched at a corner
    for k, c in runs:
        if met and k in (met[-1][0], None): met[-1][1] += c
        else: met.append([-1 if k is None else k, c])
    xy = lambda c: T.land.xy([c])[0]; ends = []
    for k, c in met:
        if k == -1: ends.append(None); continue
        g = T.f[k]['geom']; a, b = (g.project(Point(xy(q))) for q in (c[0], c[-1]))
        if abs(b - a) > .7 * g.length or g.length - abs(b - a) < 14: a, b = (0, g.length) if a < b else (g.length, 0)
        ends.append((a, b))
    at = lambda i, j: np.array(T.f[met[i][0]]['geom'].interpolate(ends[i][j]).coords[0])
    for i, (k, c) in enumerate(met):
        if k == -1:
            pts = ([at(i - 1, 1)] if i else []) + [xy(q) for q in c] + ([at(i + 1, 0)] if i + 1 < len(met) else [])
            if len(pts) > 1: out.append((LineString(R.smooth(pts, 5)), load))
        else:
            if T.f[k]['kind'] == 'road': o = flows.get(k, (0, {}, {})); flows[k] = max(o[0], load[0]), {w: max(o[1].get(w, 0), load[1].get(w, 0)) for w in {**o[1], **load[1]}}, max(o, load, key=lambda x: x[0])[2]
            else:
                g = substring(T.f[k]['geom'], min(ends[i]), max(ends[i]))
                if g.length > 3: out.append((g, load))
            if i + 1 < len(met) and met[i + 1][0] != -1 and np.hypot(*(p := at(i, 1)) - (q := at(i + 1, 0))) > 3: out.append((LineString([p, q]), load))
    return out


def going(T, cost, k=1, b=0):
    """What is left changes how hard the ground is to cross, in a map of `k` x that + `b`: paving helps, rubble and a wall do not."""
    for e in T.remains:
        c = tuple(e['cells'].T)
        if e['kind'] == 'trace': cost[c] = np.minimum(cost[c], (cost[c] - b) * e['ease'] + b / 2)
        else: cost[c] += k * (3 if e['kind'] == 'ruin' else 30)


# ---- what newcomers make of it
def snap(T, pts):
    """A new lane that runs along an old street takes its line."""
    pts = np.array(pts); tr = of(T, 'trace')
    if not tr: return pts
    P = shapely.points(pts); D = np.array([shapely.distance(e['geom'], P) for e in tr]); i = np.where(D.min(0) < 6, D.argmin(0), -1); s = 0
    for k, g in groupby(i):
        n = len(list(g))
        if k >= 0 and n > 3:
            for j in range(max(1, s), min(s + n, len(pts) - 1)): q = tr[k]['geom']; pts[j] = q.interpolate(q.project(P[j])).coords[0]
        s += n
    return pts


def follow(T, made):
    """New streets on the line of old ones: the trace is a street again, and the record of the new one names the old."""
    for e in of(T, 'trace'):
        if not (by := [r for r in made if r['geom'].distance(e['geom']) < 3.2]): continue
        got = unary_union([r['geom'].buffer(3.2, cap_style='flat') for r in T.roads if r['geom'].distance(e['geom']) < 3.2]).intersection(e['geom']).length
        for r in by:
            if r['geom'].intersection(e['geom'].buffer(3.2)).length > .5 * min(r['geom'].length, e['geom'].length): r['old'] = True; r['replaces'] = [*r.get('replaces', []), e['id']]
        if got > .6 * e['geom'].length: lose(T, e, 'It is a street again')
    for r in made:
        for e in of(T, 'oldwall', 'ruin'):
            if e['geom'].intersects(r['geom']): lose(T, e, 'Broken through for a street')


def reopen(T, v):
    """Instead of a new lane, an old street that starts from a live one is cleared, if it reaches ground wanted as much: `v` is how much each cell of the map
    is wanted, and [lanes] `old` is what an old street counts against a new lane."""
    people = T.people; N = people.lanes; L = T.land; best = None
    for e in of(T, 'trace'):
        g = e['geom']; ends = [Point(g.coords[0]), Point(g.coords[-1])]
        if min(T.road_union.distance(q) for q in ends) > 9 or g.length < 14 or any(c['geom'].distance(g) < 4 for c in T.compounds) or any(f['geom'].distance(g) < 2 for f in T.landmarks): continue
        if T.walled and T.wall['geom'].intersects(g) or sum(p['geom'].intersection(g).length > 4 for p in T.plots.values()) > 2: continue
        S = np.linspace(0, g.length, 8); P = shapely.get_coordinates(shapely.line_interpolate_point(g, S)); t = np.array(g.coords[-1]) - np.array(g.coords[0]); n = np.array([-t[1], t[0]]) / max(np.hypot(*t), 1e-6)
        w = max(v[L.cell(*(p + n * o))] for p in P for o in (-20, 0, 20)) * N.get('old', 1)
        if best is None or w > best[0]: best = (w, e)
    if best is None or best[0] < max(v.max(), 9 * N['gap'] / 44): return False
    e = best[1]; g = e['geom']; pts = list(g.coords)
    for k in (0, -1):
        q = Point(pts[k]); d = T.road_union.distance(q)
        if .5 < d < 9: j = T.road_union.interpolate(T.road_union.project(q)) if T.road_union.geom_type == 'LineString' else shapely.ops.nearest_points(T.road_union, q)[0]; pts.insert(0 if k == 0 else len(pts), (j.x, j.y))
    line = LineString(pts)
    if line.intersects(L.water_poly): lose(T, e, 'Washed away'); return False
    T.clear(line.buffer(people.streets['cut']), people.word('lane_cut')); T.add_road(line, 'households together', people.word('lane_old' if people.has_word('lane_old') else 'lane')); return True


def barriers(T, near): return [e['geom'].buffer(2.5) for e in of(T, 'oldwall') if e['geom'].intersects(near)]


def build_over(T, g, fr=None):
    """Ground taken to be built on is cleared of ruins. A plot (with its frame `fr`) ends at an old street, if that leaves it most of its ground."""
    if fr is not None:
        front = LineString([fr.a, fr.b])
        for e in of(T, 'trace'):
            if not e['geom'].intersects(g): continue
            a, b = np.array(e['geom'].coords[0]), np.array(e['geom'].coords[-1]); u = (b - a) / max(np.hypot(*(b - a)), 1e-6) * 12
            parts = [q for q in split(g, LineString([a - u, *e['geom'].coords[1:-1], b + u])).geoms if q.area > 1]
            if len(parts) < 2: continue
            q = min(parts, key=lambda q: q.distance(front.interpolate(.5, True)))
            if q.area >= .5 * g.area and q.buffer(.5).intersection(front).length > .9 * front.intersection(g.buffer(.5)).length: g = q
    for e in of(T, 'ruin', 'oldwall'):
        if e['geom'].intersects(g) and (e['kind'] == 'oldwall' or e['geom'].intersection(g).area > 2): lose(T, e, 'Cleared to build here, and the stone used again')
    return g


def quarries(T, name):
    q = [e for e in of(T, 'ruin', 'oldwall') if e['material'] == name]; return q, np.array([e['geom'].centroid.coords[0] for e in q]).reshape(-1, 2)


def salvage(T, m, x, y):
    """How easily a material is had from ruins at a place: 1 beside one, fading with the haul as it does from a quarry."""
    if not T.remains: return 0.
    name = next(k for k, o in T.people.materials.items() if o is m); _, c = quarries(T, name)
    return float(np.exp(-np.hypot(*(c - [x, y]).T).min() / m['carry'])) if len(c) else 0.


def rob(T, h, g, name):
    """A new building takes its stone from the nearest ruin, if one is within a day's easy carting."""
    m = T.people.materials[name]
    if 'rock' not in m: return
    q, c = quarries(T, name)
    if not len(q): return
    d = np.hypot(*(c - np.array(g.centroid.coords[0])).T); i = int(np.argmin(d))
    if d[i] > 1.5 * m['carry']: return
    h['cause'] += ', with stone from the ruins'; q[i]['stock'] -= g.area
    if q[i]['stock'] <= 0: lose(T, q[i], 'Carried off for building stone')


def old_circuit(T):
    """The ground inside a wall that was given up, its line, and the share of it that stands."""
    up = of(T, 'oldwall')
    if not up or not hasattr(T, 'circuit'): return None
    area, line = T.circuit; return area, line, sum(e['geom'].length for e in up) / line.length


# ---- one people after another
@verb(facts=('name', 'old', 'left'), optional=('centre',), settled='number', centre='weights')
def succeed(T, e, v, rng):
    """The next people of the scenario's [[then]] list take the place over, with a name of their own for it and for the places outside. If fewer than `settled`
    households are left, they choose their own centre, by the same rules as a new town, and may weigh fields of their own there (`centre`). Facts: name, old (the name before), left (households still there)"""
    if not T.coming: raise Impossible('nobody comes after these')
    old, left, gone = T.name, T.households, T.people; gone.dests, gone.heart = T.dests, T.heart; T.leaving = None
    T.adopt(); people = T.people; people.asked = e.get('closing'); r = people.naming
    land, sea = list(r.permutation(people.names['place'])), list(r.permutation(people.names.get('sea', [])))
    called = [str((sea if d['way'] == 'sea' else land).pop()) for d in T.dests]; there = [{**d, 'name': n} for d, n in zip(T.dests, called)]          # the places are where they were
    T.dests = R.lead(T.land, there, T.context.routes) if people.brings else [d if 'route' in d else e for d, e in zip(T.dests, there)]          # the routes of a context that goes on keep their names
    for p in T.plots.values():
        if p['trade'] not in people.trades: p['trade'] = None
    T.lane_tabu[:] = 1
    if left < v['settled']: T.pick_heart(v.get('centre'))
    T.slots = []; T.join_roads(); T.stale = True
    for q in T.roads: T.make_slots(q, sides=q.get('sides', (1, -1)))
    return dict(name=T.name, old=old, left=left)
