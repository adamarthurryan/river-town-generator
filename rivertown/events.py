"""Events: things that happen to the whole town, each at most once. The scenario says when an event may happen
and which verbs it uses; the verbs are here, and none of them knows which event called it.

A verb takes the town, the event and the verb's own parameters, and returns the facts the event's note may
quote. It raises Impossible, before it changes anything, when the town has no place for it."""
import string
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
from . import roads as R
from .shapes import big

KEYS = {'id', 'maker', 'title', 'cause', 'note', 'note_none', 'when', 'do'}
WHEN = {'earliest', 'houses', 'layer', 'after', 'gap', 'chance'}
VERBS = {}


class Impossible(Exception): pass


def verb(facts=(), optional=(), **params):
    """Registers a verb: its parameters with the kind of value each takes, those that may be left out, and its facts."""
    def reg(f): VERBS[f.__name__] = dict(run=f, params=params, optional=set(optional), facts=set(facts)); return f
    return reg


# ---- when an event happens, and what it leaves in the log
def ready(T, e):
    """Whether the event's conditions hold now, apart from chance."""
    w = e['when']
    return (T.t >= w.get('earliest', T.t) and len(T.plots) >= w.get('houses', 0) and ('layer' not in w or T.layers.holds(w['layer'], T.t))
            and ('after' not in w or T.t >= T.done.get(w['after'], np.inf) + w.get('gap', 0)))


def happen(T, e):
    """Carry out the event's verbs in order. If the first cannot be done the event does not happen; a later one is left out."""
    facts = {}
    for i, v in enumerate(e['do']):
        try: facts.update(VERBS[v['verb']]['run'](T, e, v) or {})
        except Impossible:
            if i == 0: raise
    note = e['note_none'] if facts.get('none') and 'note_none' in e else e.get('note', '')
    return note.format(**{f: '' for v in e['do'] for f in VERBS[v['verb']]['facts']} | facts)


# ---- the verbs
@verb(away='range', radius='range', title='text', buildings='buildings', way='text', why='text')
def stronghold(T, e, v):
    """A ruler's seat: a walled ring on the highest good ground near the heart, its buildings, and a way up to it.
    Unlike an agent's compound it wants height and distance from the streets, and takes land without paying."""
    L = T.land; W, H = L.W, L.H; best = None; rng = T.rng
    for i in range(500):
        a, r = rng.uniform(0, 2 * np.pi), rng.uniform(*v['away']); p = T.heart + r * np.array([np.cos(a), np.sin(a)])
        if not (70 < p[0] < W - 70 and 70 < p[1] < H - 70) or L.bank(*p) != T.bank or L.river_d[L.cell(*p)] < 60: continue
        if T.road_union.distance(Point(p)) < 42 or any(c['geom'].distance(Point(p)) < 42 for c in T.compounds): continue
        s = L.height(*p) - 25 * L.slope(*p) - r / 14
        if best is None or s > best[0]: best = (s, p)
    if best is None: raise Impossible('no high ground near the centre')
    p = best[1]; a0 = rng.uniform(0, 1.5)
    ring = Polygon([p + rng.uniform(*v['radius']) * np.array([np.cos(a0 + k * np.pi / 5), np.sin(a0 + k * np.pi / 5)]) for k in range(10)])
    T.hall = T.add('hall', ring, e['maker'], e['cause'], title=v['title']); T.clear(ring.buffer(3), v['why'])
    c, s = np.cos(a0), np.sin(a0)
    for b in v['buildings']:
        cx, cy, w, h = b['at'][0], b['at'][1], b['size'][0] / 2, b['size'][1] / 2
        g = Polygon([(p[0] + (cx + x) * c - (cy + y) * s, p[1] + (cx + x) * s + (cy + y) * c) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))])
        T.add('building', g, e['maker'], e['cause'], plot=T.hall['id'], material=b['material'], use=b['use'], floors=b.get('floors', 1), replaces=[])
    T.offhall = (np.hypot(L.XX - p[0], L.YY - p[1]) > 52).astype(float)
    cost = L.base_cost.copy()
    for q in T.plots.values(): cost[q['ras']] += 12
    cost[T.yards] = 300; cost[T.roadmask] = .4
    path, _ = L.route(p, T.heart, cost); i = next((i for i, c in enumerate(path) if T.roadmask[c]), len(path) - 1)
    pts = T.trim(path[:i + 1]); line = LineString(R.smooth(pts, 4)).difference(ring.buffer(1))
    line = max(getattr(line, 'geoms', [line]), key=lambda g: g.length)
    if line.length > 8:
        T.clear(line.buffer(3.4), f'Cleared for {v["way"][0].lower() + v["way"][1:]}')
        for r in T.add_road(line, e['maker'], v['way']): r['kept'] = True


@verb(length='range', width='range', title='text', why='text')
def open_square(T, e, v):
    """The street at the heart is widened into an open place, with new frontage around it."""
    t = T.heart_dir; n = np.array([-t[1], t[0]]); L, w = T.rng.uniform(*v['length']) / 2, T.rng.uniform(*v['width']) / 2; o = T.rng.choice([-1, 1]) * 5
    off = unary_union([T.land.river_poly.buffer(8)] + [c['geom'].buffer(.5) for c in T.compounds])
    def place(o):
        P = lambda a, b: T.heart + t * a + n * (b + o)
        return big(Polygon([P(-L, -3 - o), P(-L * .5, -w), P(L * .6, -w * .9), P(L, -3 - o), P(L, 3 - o), P(L * .5, w), P(-L * .6, w), P(-L, 3 - o)]).difference(off))
    g = place(o)
    if any(c['geom'].distance(g) < 1 for c in T.compounds): g = max(g, place(-o), key=lambda g: g.area)       # it opens beside a yard, on the roomier side
    T.clear(g.buffer(.5), v['why'], .5)
    T.market = T.add('market', g, e['maker'], e['cause'], title=v['title'])
    ring = shapely.geometry.polygon.orient(g.buffer(.8)).exterior
    T.make_slots(T.heart_road, LineString(ring.coords), .2, (-1,))


@verb(title='text', traffic='number')
def bridge(T, e, v):
    """A bridge takes the place of the ford, and multiplies the outside traffic on the roads that meet there."""
    L = T.land; T.add('bridge', LineString([L.ford - L.ford_n * (L.ford_w / 2 + 5), L.ford + L.ford_n * (L.ford_w / 2 + 5)]), e['maker'], e['cause'], title=v['title'])
    for r in T.roads:
        if r['geom'].distance(Point(L.ford)) < 60: r['through'] *= v['traffic']


@verb(facts=('gates', 'inside'), takes_in='number', title='text', why='text')
def enclose(T, e, v):
    """A wall round the nearest houses on the heart's bank, with a gate wherever a road goes through."""
    L = T.land
    if T.walled: raise Impossible('a wall stands already')
    ps = [p for p in T.plots.values() if L.bank(*p['c']) == T.bank]
    d = np.array([T.far[L.cell(*p['front'])] for p in ps]); cut = np.quantile(d, v['takes_in'])
    g = unary_union([p['geom'] for p, x in zip(ps, d) if x <= cut] + ([T.market['geom']] if T.market else []) + [Point(T.heart).buffer(70)])
    if T.hall and T.hall['geom'].distance(g) < 130: g = unary_union([g, T.hall['geom'].union(LineString([T.hall['geom'].centroid, Point(T.heart)]).buffer(30))])
    for k in range(5):
        area, line = wall_round(L, g); cut = [c['geom'] for c in T.compounds if c['geom'].distance(line) < 9]
        if not cut: break
        g = unary_union([g] + [c.buffer(8 * k) for c in cut])               # the wall goes round a yard, and takes it in
    else: raise Impossible('the wall would cut through a yard')
    ways = []
    for r in sorted(T.roads, key=lambda r: -r.get('flow', 0)):
        x = r['geom'].intersection(line)
        for q in getattr(x, 'geoms', [x]):
            if q.is_empty or q.geom_type != 'Point' or any(q.distance(o[0]) < 45 for o in ways): continue
            ways.append((q, r))
    if len(ways) < 2: raise Impossible('fewer than two gates')
    T.enclosure = area; T.clear(line.buffer(7), v['why'], .5)
    T.nobuild = line.buffer(9).union(line.buffer(17).difference(area))
    T.wall = T.add('wall', line, e['maker'], e['cause'], title=v['title'])
    T.gates = []; free = {d['name']: d for d in T.dests}
    for i, (q, r) in enumerate(ways):
        main = r['through'] > 0 and r['grade'][-1][1] > 0 or i < 2; nm = None
        if main and free:
            u = np.array([q.x, q.y]) - T.heart; u /= np.hypot(*u)
            nm = max(free, key=lambda k: np.dot(u, (np.array(free[k]['at']) - T.heart) / np.hypot(*(np.array(free[k]['at']) - T.heart)))); del free[nm]
        T.gates.append(T.add('gate' if main else 'postern', q, e['maker'], 'Every way in is a place to take a toll' if main else 'A small door so a lane is not cut off', title=nm + ' Gate' if nm else 'Postern'))
    T.wallmask = np.zeros((L.NY, L.NX), bool)
    for s in np.arange(0, line.length, 1.5): T.wallmask[L.cell(*line.interpolate(s).coords[0])] = True
    T.inside = shapely.contains_xy(area, L.XX, L.YY); T.stale = True
    return dict(gates=sum(g['kind'] == 'gate' for g in T.gates), inside=round(100 * (1 - T.outside())))


def wall_round(L, g):
    """The ground a wall round g would enclose, and its line, which stops short of the river."""
    river = L.river_poly; W, H = L.W, L.H
    g = big(g.buffer(125).buffer(-103)); g = Polygon(g.exterior)
    ex = g.exterior; n = max(10, round(ex.length / 46)); g = Polygon([ex.interpolate(i / n, True) for i in range(n)]).buffer(0)
    area = Polygon(big(g.difference(river.buffer(9))).exterior)
    line = area.exterior.difference(river.buffer(26)).intersection(Polygon([(4, 4), (W - 4, 4), (W - 4, H - 4), (4, H - 4)]))
    line = shapely.line_merge(line) if line.geom_type != 'LineString' else line
    parts = [q for q in getattr(line, 'geoms', [line]) if q.length > 40]
    if not parts: raise Impossible('the wall has no line')
    line = max(parts, key=lambda q: q.length)
    if line.length < 350: raise Impossible('the wall is too short')
    return area, line


@verb(facts=('outside',), why='text')
def unenclose(T, e, v):
    """The wall and its gates are pulled down, and the ground along them can be built on."""
    if not T.walled: raise Impossible('no wall stands')
    out = T.outside_before = T.outside(); T.close(T.wall, e['cause'])
    for g in T.gates: T.close(g, v['why'])
    T.nobuild = None; T.lane_tabu[:] = 1; T.stale = True
    return dict(outside=round(100 * out))


@verb(cause='text', why='text')
def wall_street(T, e, v):
    """A street is laid on the line of a wall that is gone."""
    if not T.wall or T.walled: raise Impossible('no wall has been pulled down')
    for s in (2.5, 1, .1):                                             # a smoother street, unless it would clip a yard
        g = LineString(R.smooth(np.array(T.wall['geom'].coords), s))
        if all(g.distance(c['geom']) > 4 for c in T.compounds): break
    T.clear(g.buffer(3.6), v['why']); T.add_road(g, e['maker'], v['cause'], kind='ring')


@verb(houses='number', per_year='number')
def attract(T, e, v):
    """More households want to live here: `houses` more in the end, arriving at `per_year`."""
    T.booms.append((T.t, v['houses'], v['per_year']))


@verb(facts=('lost', 'none'), share='number', always='property', others='number', title='text', scar='number', rebuild='number', rebuilt='text')
def damage(T, e, v):
    """Houses are destroyed from a crowded spot outwards, furthest downwind. `share` of the houses are in its reach;
    those of a material with the property `always` all go, and `others` of the rest. Owners rebuild on their plots."""
    nothing = dict(lost='no houses', none=True); rng = T.rng
    ins = [p for p in T.plots.values() if (T.enclosure is None or T.enclosure.contains(Point(p['c']))) and p['house']]
    if not ins: return nothing
    cs = np.array([p['c'] for p in ins]); a = rng.uniform(0, 2 * np.pi); wv = np.array([np.cos(a), np.sin(a)])
    dens = [(np.hypot(*(cs - c).T) < 60).sum() for c in cs]; o = cs[int(rng.choice(np.argsort(dens)[-25:]))]
    rel = cs - o; al = rel @ wv; ac = rel @ np.array([-wv[1], wv[0]])
    val = (np.where(al > 0, al / 2.4, al * -1.5)) ** 2 + ac ** 2; rad = np.sort(val)[int(len(ins) * v['share'])]
    hit = [p for p, x in zip(ins, val) if x <= rad and (T.sc['materials'][p['house']['material']].get(v['always']) or rng.random() < v['others'])]
    if not hit: return nothing
    area = big(unary_union([p['geom'] for p in hit]).buffer(12).buffer(-6))
    for c in T.compounds:                                                    # stone walls and an open yard: it goes round
        if not area.intersects(c['geom']): continue
        m = c['geom'].centroid; edge = min(area.exterior.interpolate(np.linspace(0, 1, 60), True), key=m.distance)
        area = big(area.difference(unary_union([c['geom'], LineString([m, edge]).buffer(.3)])))      # a slit, so the outline alone shows the hole
    T.add('fire', area, e['maker'], e['cause'], title=v['title'])['end'] = T.t + v['scar']
    for p in hit:
        for b in ('house', 'rear'):
            if p[b]: T.close(p[b], v['title'])
        T.ruins[p['id']] = dict(old=p['house']['id'], chance=v['rebuild'], cause=v['rebuilt'], shun=v['always'])
        p['house'] = p['rear'] = None
    return dict(lost=f'{len(hit)} house' + 's' * (len(hit) != 1))


# ---- reading the scenario
def kind(v, k, materials):
    """Whether v is a value of kind k."""
    num = lambda x: type(x) in (int, float)
    if k == 'number': return num(v)
    if k == 'range': return isinstance(v, list) and len(v) == 2 and all(map(num, v)) and v[0] <= v[1]
    if k == 'property': return isinstance(v, str) and any(v in m for m in materials.values())
    if k == 'buildings': return isinstance(v, list) and all(isinstance(b, dict) and {'use', 'material', 'at', 'size'} <= set(b) and b['material'] in materials for b in v)
    return isinstance(v, str) and v != ''


SAY = dict(number='a number', range='two numbers, [least, most]', property='a property of some material', text='a text',
           buildings='a list of { use, material, at, size } with known materials')


def check(sc):
    """Stop on any unknown key, verb, parameter or name, before the town is grown."""
    ids = set(); all_ids = {e.get('id') for e in sc['events']}; layers = {l['id'] for l in sc.get('layers', [])}; listed = lambda s: ', '.join(sorted(s))
    for e in sc['events']:
        name = f'event "{e.get("id", "?")}"'
        def known(what, got, keys):
            if got - set(keys): raise ValueError(f'{name} has an unknown {what} "{sorted(got - set(keys))[0]}"; the {what}s are: {listed(keys)}')
        known('key', set(e), KEYS)
        if missing := {'id', 'maker', 'title', 'cause', 'when', 'do'} - set(e): raise ValueError(f'{name} has no {listed(missing)}')
        if e['id'] in ids: raise ValueError(f'{name} is there twice')
        ids.add(e['id']); w = e['when']; known('condition', set(w), WHEN)
        for k, x in w.items():
            if k == 'layer' and x not in layers: raise ValueError(f'{name} waits for an unknown layer "{x}"; the layers are: {listed(layers)}')
            if k == 'after' and x not in all_ids - {e['id']}: raise ValueError(f'{name} waits for an unknown event "{x}"; the others are: {listed(all_ids - {e["id"]})}')
            if k not in ('layer', 'after') and type(x) not in (int, float): raise ValueError(f'{name} needs a number for "{k}", not {x!r}')
        if 'gap' in w and 'after' not in w: raise ValueError(f'{name} has a "gap" but no "after"')
        if not e['do']: raise ValueError(f'{name} does nothing')
        facts = set()
        for v in e['do']:
            known('verb', {v.get('verb', '(none)')}, VERBS); V = VERBS[v['verb']]; facts |= V['facts']; at = f'{name}, verb "{v["verb"]}"'
            if odd := set(v) - {'verb'} - set(V['params']): raise ValueError(f'{at} has an unknown parameter "{sorted(odd)[0]}"; the parameters are: {listed(V["params"])}')
            if missing := set(V['params']) - V['optional'] - set(v): raise ValueError(f'{at} has no {listed(missing)}')
            for k, x in v.items():
                if k != 'verb' and not kind(x, V['params'][k], sc['materials']): raise ValueError(f'{at} needs {SAY[V["params"][k]]} for "{k}", not {x!r}')
        for k in ('note', 'note_none'):
            for _, f, _, _ in string.Formatter().parse(e.get(k, '')):
                if f is not None and f not in facts: raise ValueError(f'{name} quotes an unknown fact "{{{f}}}" in its {k}; its verbs give: {listed(facts) or "none"}')
