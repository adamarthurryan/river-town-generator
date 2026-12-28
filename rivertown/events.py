"""Events: things that happen to the whole town, each once; only what people come to trade at may be founded again (`again`). The scenario says when an event may happen
and which verbs it uses; the verbs are here, and none of them knows which event called it.

A verb takes the town, the event, the verb's own parameters and a random stream, and returns the facts the event's note may
quote. It raises Impossible, before it changes anything, when the town has no place for it."""
import string, zlib
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import substring, unary_union
from . import fields, land, roads as R, roles
from .layers import flat
from .shapes import big, footprints

KEYS = {'id', 'maker', 'title', 'title_none', 'short', 'cause', 'note', 'note_none', 'closing', 'when', 'do'}
WHEN = {'earliest', 'latest', 'spread', 'houses', 'layer', 'after', 'gap', 'odds', 'chance'}          # and those that ask about the town, in CONDITIONS
VERBS = {}
CONDITIONS = {}
WORTH = {'wall.worth': 1.}                                             # a setting, declared by the verbs that build walls: what a wall is worth to those who have one
GATES = 'gate', 'gate_cause', 'postern', 'postern_cause'             # the words a wall is built with (`raise_wall`)


class Impossible(Exception): pass


def verb(facts=(), optional=(), only=None, only_with=None, words=(), stands=(), settings=None, makes=None, can=(), must=(), **params):
    """Registers a verb: its parameters with the kind of value each takes, those that may be left out, and its facts. `only` is what a site must
    have for the verb to mean anything, and `only_with` the same for some of its parameters. `words` and `settings` are those of the scenario that it reads, and `stands` the words that are
    read while what it made stands (see mechanisms.py). A verb that puts up a landmark says what kind of record it `makes`, which roles that `can` have, and
    which it `must` (see roles.py). It then takes `roles`, and `most`: how many of that kind may stand at a time, 1 if left out."""
    if makes: params |= dict(roles='roles', most='count'); optional = (*optional, 'roles', 'most')
    def reg(f): VERBS[f.__name__] = dict(run=f, only=only, only_with=only_with or {}, params=params, optional=set(optional), facts=set(facts), words=words, stands=stands, settings=settings or {}, makes=makes, can=can, must=must); return f
    return reg


# ---- what an event may ask about the state of the town, whichever part it is from
def condition(only=None):
    """Registers a condition: a question to the town, with the value the scenario gives. `only` is what a site must have for it to mean anything."""
    def add(run): CONDITIONS[run.__name__] = dict(run=run, only=only); return run
    return add


@condition()
def walled_for(T, years):
    """A wall has been standing for so many years or more. What is left of one that was cut is as old as the whole."""
    return T.walled and T.t - T.wall['start'] >= years


@condition()
def unwalled_for(T, years):
    """These people had a wall, and have been without one for so many years or more."""
    return T.wall is not None and not T.walled and T.wall['end'] > T.people.start and T.t - T.wall['end'] >= years


@condition()
def below(T, settings):
    """Every setting named is below its value now."""
    return all(T.now(k) < v for k, v in flat(settings).items())


@condition()
def access_below(T, ways):
    """By every way in that is named, people reach the town worse than this now."""
    return all(T.access[way] < x for way, x in ways.items())


# ---- when an event happens, and what it leaves in the log
class Fate:
    """What is settled for one town about one event before it starts: whether it can happen here at all, and how early
    or late. Drawn from the seed and the event's id only, as is all the event does later, so events leave each other alone."""
    def __init__(self, e, seed, step, more=()):
        self.rng = np.random.default_rng([seed, 8, zlib.crc32(e['id'].encode()), *more]); w = e['when']
        self.may = self.rng.random() < w.get('odds', 1)
        self.by = step * round(self.rng.uniform(-1, 1) * w.get('spread', 0) / step)

    def ready(self, T, e, owner):
        """Whether the event happens now, if the town has a place for it. `owner` is who the event belongs to: the people, the site or the context."""
        w = e['when']; t = T.t - self.by
        return (self.may and w.get('earliest', t) <= t <= w.get('latest', t) and T.households >= w.get('houses', 0)
                and ('layer' not in w or owner.layers.holds(w['layer'], T.t))
                and all(c['run'](T, w[k]) for k, c in CONDITIONS.items() if k in w)
                and ('after' not in w or T.t >= owner.done.get(w['after'], np.inf) + w.get('gap', 0)) and self.rng.random() < w.get('chance', 1))


AGAIN = 10          # years a place is without its market before people think of another, at least (a guess)


def again(T, e, owner):
    """Those verbs of an event that has happened which may be carried out once more: they put up what people came to trade at, and that has been lost. A ruler's seat was one ruler's choice, and stays lost.
    Whoever came for the first one is still here, so nothing else the event did is done again."""
    lost = lambda f: f is not None and f['end'] is not None and 'trade' in f['roles'] and T.t - f['end'] >= AGAIN
    return [] if T.waning else [v for v in e['do'] if lost(T.founded.get((owner, e['id'], v.get('title'))))]


def happen(T, e, rng, do=None):
    """Carry out the event's verbs in order, or only those in `do`. If the first cannot be done the event does not happen; a later one is left out. Gives the title and the note for the log,
    and whether it spared the town: a verb gave the fact `none`. Then the event may have other words, `title_none` and `note_none`."""
    facts = {}
    for i, v in enumerate(do or e['do']):
        try: facts.update(VERBS[v['verb']]['run'](T, e, v, rng) or {})
        except Impossible:
            if i == 0: raise
    spared = bool(facts.get('none')); say = lambda k: e.get(k + '_none', e.get(k, '')) if spared else e.get(k, '')
    return say('title'), say('note').format(**{f: '' for v in e['do'] for f in VERBS[v['verb']]['facts']} | facts), spared


# ---- landmarks: what events put up on ground of its own
def rivals(T, v):
    """The landmarks that stand already, of the kind this verb makes. Impossible if there are as many as may be."""
    there = [f for f in T.landmarks if f['kind'] == VERBS[v['verb']]['makes']]
    if len(there) >= v.get('most', 1): raise Impossible('there are enough already')
    return there


def put_up(T, e, v, g, at, margin, open=True):
    """Records a landmark on the ground g, laid out round the point `at`. Nobody else builds within `margin` metres of it, and lanes may cross it if it is `open`."""
    k = T.owner(e), e['id'], v['title']; old = T.founded.get(k)
    f = T.founded[k] = T.add(VERBS[v['verb']]['makes'], g, e['maker'], e['cause'], title=v['title'], roles=tuple(v.get('roles', ())), c=np.array(at), margin=margin, open=open, replaces=[old['id']] if old else []); T.landmarks.append(f); return f


# ---- the verbs
@verb(makes='hall', can=('apart', 'enclosed', 'trade'), optional=('corners',), away='range', radius='range', corners='number', title='text', buildings='buildings', way='text', why='text')
def stronghold(T, e, v, rng):
    """A ruler's seat: a walled ring, or a yard with `corners`, on the highest good ground near the heart, its buildings, and a way up to it.
    Unlike an agent's compound it wants height and distance from the streets, and takes land without paying."""
    L = T.land; W, H = L.W, L.H; best = None; keep = T.compounds + rivals(T, v)
    for i in range(500):
        a, r = rng.uniform(0, 2 * np.pi), rng.uniform(*v['away']); p = T.heart + r * np.array([np.cos(a), np.sin(a)])
        if not (70 < p[0] < W - 70 and 70 < p[1] < H - 70) or L.side(*p) != T.side or L.away[L.cell(*p)] < 37: continue
        if T.walled and T.wall['geom'].distance(Point(p)) < v['radius'][1] + 9: continue
        if T.road_union.distance(Point(p)) < 42 or any(c['geom'].distance(Point(p)) < 42 for c in keep): continue
        s = L.height(*p) - 25 * L.slope(*p) - r / 14
        if best is None or s > best[0]: best = (s, p)
    if best is None: raise Impossible('no high ground near the centre')
    p = best[1]; a0 = rng.uniform(0, 1.5); n = int(v.get('corners', 10))
    ring = Polygon([p + rng.uniform(*v['radius']) * np.array([np.cos(a0 + k * np.pi / (n / 2)), np.sin(a0 + k * np.pi / (n / 2))]) for k in range(n)])
    off = T.lane_ground(); f = put_up(T, e, v, ring, p, 3, open=False); T.clear(ring.buffer(3), v['why'])
    for b, g in zip(v['buildings'], footprints(v['buildings'], np.degrees(a0), p)):
        T.add('building', g, e['maker'], e['cause'], plot=f['id'], material=b['material'], use=b['use'], floors=b.get('floors', 1), replaces=[])
    cost = L.base_cost.copy()
    if off is not None: cost[~off] = 300                                 # the way up keeps off from what stood apart before
    for q in T.plots.values(): cost[q['ras']] += 12
    cost[T.yards] = 300; cost[T.roadmask] = .4
    path, _ = L.route(p, T.heart, cost); i = next((i for i, c in enumerate(path) if T.roadmask[c]), len(path) - 1)
    pts = T.trim(path[:i + 1]); line = LineString(R.smooth(pts, 4)).difference(ring.buffer(1))
    line = max(getattr(line, 'geoms', [line]), key=lambda g: g.length)
    if line.length > 8 and not line.intersects(L.water_poly):
        T.clear(line.buffer(T.people.streets['cut']), f'Cleared for {v["way"][0].lower() + v["way"][1:]}')
        for r in T.add_road(line, e['maker'], v['way']): r['kept'] = True


def spot(T, there):
    """Where a square goes: at the heart; or, if there is a market near it, where a busy street runs among many houses, away from every landmark.
    The point, the way the street runs there, and the street."""
    if all(f['geom'].distance(Point(T.heart)) > 90 for f in there): return T.heart, T.heart_dir, T.heart_road
    L = T.land; best = None; T.find_centres()
    for r in T.roads:
        if r.get('closed'): continue
        for s in np.arange(8, r['geom'].length - 7, 8):
            p, a, b = (np.array(r['geom'].interpolate(x).coords[0]) for x in (s, s - 6, s + 6)); q = Point(p)
            if L.side(*p) != T.side or not (50 < p[0] < L.W - 50 and 50 < p[1] < L.H - 50) or T.walled and T.wall['geom'].distance(q) < 50 or any(f['geom'].distance(q) < 90 for f in T.landmarks): continue
            v = r.get('flow', 0) * (np.hypot(*(T.centres - p).T) < 60).sum()
            if v > 0 and (best is None or v > best[0]): best = (v, p, (b - a) / np.hypot(*(b - a)), r)
    if best is None: raise Impossible('no busy street away from the market there is')
    return best[1:]


@verb(makes='market', can=('enclosed', 'trade'), length='range', width='range', title='text', why='text')
def open_square(T, e, v, rng):
    """The street at the heart is widened into an open place, with new frontage around it. A second one goes to another busy street."""
    at, t, road = spot(T, rivals(T, v)); n = np.array([-t[1], t[0]]); L, w = rng.uniform(*v['length']) / 2, rng.uniform(*v['width']) / 2; o = rng.choice([-1, 1]) * 5
    off = unary_union([T.land.water_poly.buffer(8)] + [c['geom'].buffer(.5) for c in T.compounds])
    def place(o):
        P = lambda a, b: at + t * a + n * (b + o)
        return big(Polygon([P(-L, -3 - o), P(-L * .5, -w), P(L * .6, -w * .9), P(L, -3 - o), P(L, 3 - o), P(L * .5, w), P(-L * .6, w), P(-L, 3 - o)]).difference(off))
    g = place(o)
    if any(c['geom'].distance(g) < 1 for c in T.compounds): g = max(g, place(-o), key=lambda g: g.area)       # it opens beside a yard, on the roomier side
    if g is None: raise Impossible('no open ground')
    T.clear(g.buffer(.5), v['why'], .5); put_up(T, e, v, g, at, .5)
    ring = shapely.geometry.polygon.orient(g.buffer(.8)).exterior
    T.make_slots(road, LineString(ring.coords), .2, (-1,))


@verb(makes='market', can=('enclosed', 'shops', 'trade'), must=('shops',), facts=('shops',), reach='number', front='range', depth='range', title='text', why='text')
def market_street(T, e, v, rng):
    """The busier streets within `reach` metres' walk of the heart are lined with small shops on both sides. They take the front
    rooms of the houses there, but leave the doors free. Agents with the project "shop" then bid for them. A second one takes streets the first left free."""
    there = [f['geom'] for f in rivals(T, v)]
    back = T.people.streets['setback']; L = T.land; lines = []; cells = []
    for r in T.roads:
        if r.get('closed') or not (r['through'] or r.get('flow', 0) > 4): continue
        g = r['geom']; S = np.arange(0, g.length + 1, 2); near = [T.far[L.cell(*(p := g.interpolate(x)).coords[0])] <= v['reach'] and all(m.distance(p) > 8 for m in there) for x in S]; k = 0
        while k < len(S):
            j = k
            while j < len(S) and near[j]: j += 1
            if j - k > 4: lines.append((substring(g, S[k], S[j - 1]), r))
            k = j + 1
    if sum(g.length for g, _ in lines) < 60: raise Impossible('no busy street')
    solid = [L.water_poly.buffer(4), T.open_union.buffer(back - .15)] + [c['geom'].buffer(.1) for c in T.compounds] + [f['geom'].buffer(2) for f in T.landmarks]
    if not T.closed_union.is_empty: solid.append(T.closed_union.buffer(T.dead_ends['keep']))
    solid = unary_union(solid); doors = [Point(p['house']['door']) for p in T.plots.values() if p['house'] and 'door' in p['house']]; taken = []
    for g, r in lines:
        P = lambda s: np.array(g.interpolate(np.clip(s, 0, g.length)).coords[0])
        for sd in (1, -1):
            s = rng.uniform(.5, 2)
            while (w := rng.uniform(*v['front'])) + s < g.length:
                t = P(s + w) - P(s); t /= max(np.hypot(*t), 1e-6); n = sd * np.array([-t[1], t[0]]); a, b, d = P(s) + n * back, P(s + w - .15) + n * back, rng.uniform(*v['depth'])
                q = Polygon([a, b, b + n * d, a + n * d]); s += w
                if not q.is_valid or q.intersection(solid).area > .3 or any(q.distance(o) < .9 for o in doors) or any(q.intersection(o).area > .2 for o in taken[-90:]): continue
                q = big(q.difference(solid))
                if q is None: continue
                taken.append(q); cells.append(T.cell(q, (a + b) / 2, r['id'], rng))
    way = unary_union([g.buffer(back, cap_style='flat') for g, _ in lines] + [q.buffer(.4) for q in taken]).buffer(.6).buffer(-.6)
    way = big(way.difference(unary_union([c['geom'] for c in T.compounds] + there or [Point(0, 0)])))
    cells = [x for x in cells if x['geom'].difference(way).area < .3]                    # only shops on the one market street, not on a piece cut off from it
    if len(cells) < 6: raise Impossible('no room for shops')
    T.clear(T.people.form.union([x['geom'].buffer(.1) for x in cells]), v['why'], .5)
    T.hold(put_up(T, e, v, way, way.centroid.coords[0], .5), cells)
    return dict(shops=len(cells))


@verb(only='river', title='text', traffic='number')
def bridge(T, e, v, rng):
    """A bridge takes the place of the ford, and multiplies the outside traffic on the roads that meet there."""
    if T.bridge: raise Impossible('there is one already')
    L = T.land; T.stale = True
    T.bridge = T.add('bridge', LineString([L.ford - L.ford_n * (L.ford_w / 2 + 5), L.ford + L.ford_n * (L.ford_w / 2 + 5)]), e['maker'], e['cause'], title=v['title'])
    for r in T.roads:
        if r['geom'].distance(Point(L.ford)) < 60: r['through'] *= v['traffic']


@verb(facts=('gates', 'inside', 'mended'), optional=('sea_gate', 'at_least', 'repair', 'mended'), only_with={'sea_gate': 'sea'}, words=GATES, stands=('plot_outside',), settings=WORTH,
      takes_in='number', at_least='number', title='text', material='material', why='text', sea_gate='text', repair='number', mended='text')
def enclose(T, e, v, rng):
    """A wall round the nearest houses on the heart's side of the water, with a gate wherever a road goes through. It stops short of the water;
    but with a `sea_gate` it runs on along the shore, and the gate nearest the landing has that name. Where there is no line for a wall
    that size, it takes in fewer houses, down to the share `at_least`. With `repair`, an older wall that nobody kept up is mended instead if that is less work
    for each house inside, where a metre that still stands counts as so much of a new one; the note may then quote `mended`."""
    L = T.land
    if T.walled: raise Impossible('a wall stands already')
    ps = [p for p in T.plots.values() if L.side(*p['c']) == T.side]
    if len(ps) < 10: raise Impossible('too few houses to wall')
    d = np.array([T.far[L.cell(*p['front'])] for p in ps]); share = v['takes_in']
    while True:
        try: area, line = round_houses(T, [p['geom'] for p, x in zip(ps, d) if x <= np.quantile(d, share)], 'sea_gate' in v); break
        except Impossible:
            share -= .1
            if share < v.get('at_least', v['takes_in']): raise
    was = T.old_circuit() if 'repair' in v else None; mended = False
    if was and shapely.contains_xy(was[0], *T.heart):
        work = lambda area, metres: metres / max(1, sum(area.contains(Point(p['c'])) for p in T.plots.values() if not p['empty']))
        mended = work(was[0], was[1].length * (1 - (1 - v['repair']) * was[2])) < work(area, line.length)
        if mended: area, line = was[:2]
    raise_wall(T, e, v, area, line)
    if mended:
        old = T.mend()
        for p in T.wall['parts']: p['replaces'] = old
    if 'sea_gate' in v: T.name_gate(v['sea_gate'])
    return dict(gates=sum(g['kind'] == 'gate' for g in T.gates), inside=round(100 * (1 - T.outside())), mended=v.get('mended', '') if mended else '')


def raise_wall(T, e, v, area, line):
    """Builds a wall on a line round some ground, with a gate wherever a road goes through. The line may have gaps, where one that is mended was cut."""
    L = T.land; ways = []
    for r in sorted(T.roads, key=lambda r: -r.get('flow', 0)):
        x = r['geom'].intersection(line)
        for q in getattr(x, 'geoms', [x]):
            if q.is_empty or q.geom_type != 'Point' or any(q.distance(o[0]) < 45 for o in ways): continue
            ways.append((q, r))
    if len(ways) < 2: raise Impossible('fewer than two gates')
    T.enclosure = area; T.clear(line.buffer(7), v['why'], .5)
    T.nobuild = line.buffer(9).union(line.buffer(17).difference(area))
    T.set_wall([T.add('wall', g, e['maker'], e['cause'], title=v['title'], material=v['material'], area=area) for g in getattr(line, 'geoms', [line])])
    T.gates = []; free = {d['name']: d for d in T.dests}; word = T.people.word
    for i, (q, r) in enumerate(ways):
        main = r['through'] > 0 and r['grade'][-1][1] > 0 or i < 2; nm = None
        if main and free:
            u = np.array([q.x, q.y]) - T.heart; u /= np.hypot(*u)
            nm = max(free, key=lambda k: np.dot(u, (np.array(free[k]['at']) - T.heart) / np.hypot(*(np.array(free[k]['at']) - T.heart)))); del free[nm]
        T.gates.append(T.add('gate' if main else 'postern', q, e['maker'], word('gate_cause' if main else 'postern_cause'), title=word('gate', place=nm) if nm else word('postern')))
    T.inside = shapely.contains_xy(area, L.XX, L.YY); T.stale = True


def mask_wall(T, line):
    L = T.land; T.wallmask = np.zeros((L.NY, L.NX), bool)
    for g in getattr(line, 'geoms', [line]):
        for s in np.arange(0, g.length, 1.5): T.wallmask[L.cell(*g.interpolate(s).coords[0])] = True


def round_houses(T, houses, shut):
    """The ground and the line of a wall round some houses, the heart, and whatever is to be `enclosed` within 130 m of those. What does not touch them comes with the
    ground between it and the heart. The wall cuts through no yard."""
    L = T.land; heart = Point(T.heart); middle = heart.buffer(70); near = shapely.union_all([*houses, middle]); more = [f['geom'] for f in T.with_role('enclosed')]
    g = unary_union(houses + [m for m in more if m.intersects(near)] + [middle])
    g = unary_union([g] + [m.union(LineString([m.centroid, heart]).buffer(30)) for m in more if 0 < m.distance(near) < 130])
    by = [c['geom'] for c in T.compounds if c['geom'].distance(L.water_poly) < 30]; clear = 4 if shut else 9
    keep = shut and ([c.buffer(5) for c in by if c.distance(L.water_poly) >= 9], [c.buffer(10) for c in by if c.distance(L.water_poly) < 9])
    for k in range(5):
        area, line = wall_round(L, g, keep); cut = [c['geom'] for c in T.compounds if c['geom'].distance(line) < clear]
        if not cut: return area, line
        g = unary_union([g] + [c.buffer(8 * k) for c in cut])               # the wall goes round a yard, and takes it in
    raise Impossible('the wall would cut through a yard')


def wall_round(L, g, keep=None):
    """The ground a wall round g would enclose, and its line, which stops short of the water or runs along it if there are two lists
    to `keep`: ground close to the water that it takes in, and ground that it leaves outside."""
    shut = keep not in (None, False)
    water = L.water_poly; W, H = L.W, L.H
    g = big(g.buffer(125).buffer(-103)); g = Polygon(g.exterior)
    ex = g.exterior; n = max(10, round(ex.length / 46)); g = Polygon([ex.interpolate(i / n, True) for i in range(n)]).buffer(0)
    area = Polygon(big(g.difference(water.buffer(16 if shut else 9))).exterior)
    if shut:
        area = Polygon(big(unary_union([area] + [c for c in keep[0] if c.distance(area) < 20]).buffer(8).buffer(-8).difference(unary_union([water.buffer(3)] + keep[1])).buffer(-3).buffer(3)).exterior)
        if not box(5, 5, W - 5, H - 5).contains(area): raise Impossible('the wall would run off the map')
        return area, LineString(area.exterior.coords)
    line = area.exterior.difference(water.buffer(26)).intersection(Polygon([(4, 4), (W - 4, 4), (W - 4, H - 4), (4, H - 4)]))
    line = shapely.line_merge(line) if line.geom_type != 'LineString' else line
    parts = [q for q in getattr(line, 'geoms', [line]) if q.length > 40]
    if not parts: raise Impossible('the wall has no line')
    if len(parts) > 1 and not box(5, 5, W - 5, H - 5).contains(line): raise Impossible('the wall would run off the map')      # and leave a side open
    line = max(parts, key=lambda q: q.length)
    if line.length < 350: raise Impossible('the wall is too short')
    return area, line


@verb(facts=('outside',), why='text')
def unenclose(T, e, v, rng):
    """The wall and its gates are pulled down, and the ground along them can be built on."""
    if not T.walled: raise Impossible('no wall stands')
    out = T.outside(); T.unwall(e['cause'], v['why']); T.lane_tabu[:] = 1
    return dict(outside=round(100 * out))


@verb(stands=('plot_ring',), cause='text', why='text')
def wall_street(T, e, v, rng):
    """A street is laid on the line of a wall that is gone. One that stood in pieces gives a street on each piece that meets another street and stays clear of the water."""
    if not T.wall or T.walled: raise Impossible('no wall has been pulled down')
    lines = []; parts = T.wall['parts']; water = T.land.water_poly
    for p in parts:
        for s in (2.5, 1, .1):                                         # a smoother street, unless it would clip a yard or the river
            g = LineString(R.smooth(np.array(p['geom'].coords), s))
            if not g.intersects(water) and all(g.distance(c['geom']) > 4 for c in T.compounds): break
        if len(parts) == 1 or not g.intersects(water) and g.distance(T.road_union) < 1: lines.append(g)
    if not lines: raise Impossible('no street meets what was left of the wall')
    for g in lines: T.clear(g.buffer(3.6), v['why']); T.add_road(g, e['maker'], v['cause'], kind='ring')


@verb(houses='number', per_year='number')
def attract(T, e, v, rng):
    """More households want to live here: `houses` more in the end, arriving at `per_year`."""
    T.booms.append((T.t, v['houses'], v['per_year'])); T.size += v['houses']


def struck(T, where, share, least, rng):
    """The households that score highest on the fields in `where`: at most `share` of them, and none that scores under `least`."""
    ps = [p for p in T.plots.values() if not p['empty']]; T.find_centres()
    s = fields.score(T, where, [T.place(p, rng) for p in ps]); n = round(share * len(ps))
    return [ps[i] for i in np.argsort(-s)[:n] if s[i] >= least]


def downwind(T, share, starts, rng):
    """`share` of the houses round a crowded spot, or one that scores high on the fields in `starts`, reaching furthest downwind. The river and a standing wall stop it."""
    ps = [p for p in T.plots.values() if p['house']]
    if not ps: return []
    cs = np.array([p['c'] for p in ps]); a = rng.uniform(0, 2 * np.pi); wv = np.array([np.cos(a), np.sin(a)])
    if starts: T.find_centres(); likely = fields.score(T, starts, [T.place(p, rng) for p in ps])
    else: likely = [(np.hypot(*(cs - c).T) < 60).sum() for c in cs]
    o = int(rng.choice(np.argsort(likely)[-25:]))
    side = [(T.land.side(*c), T.walled and bool(shapely.contains_xy(T.enclosure, *c))) for c in cs]
    rel = cs - cs[o]; al = rel @ wv; ac = rel @ np.array([-wv[1], wv[0]])
    val = np.where([x == side[o] for x in side], (np.where(al > 0, al / 2.4, al * -1.5)) ** 2 + ac ** 2, np.inf)
    near = np.argsort(val)[:round(share * len(ps))]; near = set(near[np.isfinite(val[near])].tolist())
    return [p for i, p in enumerate(ps) if i in near]


@verb(facts=('lost', 'none'), optional=('where', 'starts', 'least', 'always'), share='range', where='weights', starts='weights', least='number', always='property', others='number',
      title='text', named='text', scar='number', rebuild='number')
def damage(T, e, v, rng):
    """Houses are destroyed. It reaches `share` of them: those highest on the fields in `where`, or without that, outwards
    from a crowded spot, or one of the 25 houses highest on `starts`, and furthest downwind. Of the houses reached, those of a material with the property `always` all go,
    and `others` of the rest. Owners rebuild on their plots."""
    share = rng.uniform(*v['share'])
    hit = struck(T, v['where'], share, v.get('least', -np.inf), rng) if 'where' in v else downwind(T, share, v.get('starts'), rng)
    hit = [p for p in hit if p['house'] and (T.made_of(p['house']).get(v.get('always')) or rng.random() < v['others'])]
    if not hit: return dict(lost='no houses', none=True)
    area = unary_union([p['geom'] for p in hit]).buffer(12).buffer(-6)
    for g in getattr(area, 'geoms', [area]):
        for c in T.compounds:                                                    # stone walls and an open yard: it goes round
            if not g.intersects(c['geom']): continue
            m = c['geom'].centroid; edge = min(g.exterior.interpolate(np.linspace(0, 1, 60), True), key=m.distance)
            g = big(g.difference(unary_union([c['geom'], LineString([m, edge]).buffer(.3)])))      # a slit, so the outline alone shows the hole
        if g: T.add('damage', g, e['maker'], e['cause'], title=v['title'])['end'] = T.t + v['scar']
    for p in hit:
        p['last'] = p['house']['id']
        for b in ('house', 'rear', 'over'):
            if p[b]: T.close(p[b], v['title']); p[b] = None
        if not p['empty']: T.ruins[p['id']] = dict(chance=v['rebuild'], cause=f'Rebuilt after {v["named"]}', shun=v.get('always'))
    return dict(lost=f'{len(hit)} house' + 's' * (len(hit) != 1))


@verb(facts=('emptied', 'percent', 'gone'), optional=('least', 'lapse', 'lasting', 'gone'), share='range', where='weights', least='number', named='text', decay='range', joined='number', lapse='number', recover='range', lasting='range', gone='text')
def depopulate(T, e, v, rng):
    """Households are lost: `share` of them, those highest on the fields in `where`. Their houses stand empty until they are
    pulled down, after `decay` years. New households may move in, a neighbour may buy the plot (`joined`, the chance each turn),
    and after `lapse` years it goes back to open ground. The town wants that many fewer households, and makes up the
    difference over `recover` years, all but the share `lasting`, which it never does. The note may quote the text `gone`, which is empty if nobody left."""
    n = T.households; hit = struck(T, v['where'], rng.uniform(*v['share']), v.get('least', -np.inf), rng)
    if not hit: raise Impossible('nobody to lose')
    for p in hit: T.vacate(p, dict(named=v['named'], falls=T.t + rng.uniform(*v['decay']), joined=v['joined'], lapses=T.t + v.get('lapse', np.inf)))
    T.slumps.append((T.t, len(hit) + max(0, T.goal - n), rng.uniform(*v['recover']), rng.uniform(*v.get('lasting', [0, 0]))))          # those still waiting for a place no longer come either
    return dict(emptied=f'{len(hit)} of {n} houses', percent=round(100 * len(hit) / n), gone=v.get('gone', ''))


# ---- reading the scenario
def kind(v, k, materials, known):
    """Whether v is a value of kind k."""
    num = lambda x: type(x) in (int, float)
    if k == 'number': return num(v)
    if k == 'count': return type(v) is int and v > 0
    if k == 'roles': return isinstance(v, list)
    if k == 'range': return isinstance(v, list) and len(v) == 2 and all(map(num, v)) and v[0] <= v[1]
    if k == 'material': return isinstance(v, str) and v in materials
    if k == 'property': return isinstance(v, str) and any(v in m for m in materials.values())
    if k == 'weights': return isinstance(v, dict) and v and all(f in known and num(w) for f, w in v.items())
    if k == 'buildings': return isinstance(v, list) and all(isinstance(b, dict) and {'use', 'material', 'parts'} <= set(b) and b['material'] in materials for b in v)
    return isinstance(v, str) and v != ''


SAY = dict(number='a number', count='a whole number, 1 or more', roles='a list of roles', range='two numbers, [least, most]', material='one of the materials', property='a property of some material', text='a text',
           weights='a table of field = weight',
           buildings='a list of { use, material, parts } with known materials')


def check(sc, settings):
    """Stop on any unknown key, verb, parameter or name, before the town is grown. `settings` are those there are (`mechanisms.neutral`)."""
    ids = set(); there = dict(after=('event', {e.get('id'): e['part'] for e in sc['events']}), layer=('layer', {l['id']: l['part'] for l in sc['layers']})); listed = lambda s: ', '.join(sorted(s))
    places = fields.known(sc['agents'])
    for e in sc['events']:
        name = f'event "{e.get("id", "?")}"'
        def known(what, got, keys):
            if got - set(keys): raise ValueError(f'{name} has an unknown {what} "{sorted(got - set(keys))[0]}"; the {what}s are: {listed(keys)}')
        known('key', set(e) - {'part'}, KEYS)
        if missing := {'id', 'maker', 'title', 'cause', 'when', 'do'} - set(e): raise ValueError(f'{name} has no {listed(missing)}')
        if e['id'] in ids: raise ValueError(f'{name} is there twice')
        ids.add(e['id']); w = e['when']; known('condition', set(w), WHEN | set(CONDITIONS))
        for k, x in w.items():
            if k in CONDITIONS: land.needs(f'{name} has the condition "{k}"', CONDITIONS[k]['only'], sc)
            if k in there:                                # an event may only name what is in its own part, so that parts can be put together in any way
                what, parts = there[k]; near = {i for i, p in parts.items() if p == e['part'] and (what, i) != ('event', e['id'])}
                if x not in parts or (what, x) == ('event', e['id']): raise ValueError(f'{name} waits for an unknown {what} "{x}"; those of its own part, the {e["part"]}, are: {listed(near) or "none"}')
                if x not in near: raise ValueError(f'{name} is of the {e["part"]} and waits for the {what} "{x}", which is of the {parts[x]}. An event may name only what is in its own part; let it ask about the town: {listed(CONDITIONS)}')
            elif k == 'below':
                if not isinstance(x, dict) or not x or not all(type(v) in (int, float) for v in flat(x).values()): raise ValueError(f'{name} needs settings with a number each for "below", such as {{ wall.worth = 0.5 }}, not {x!r}')
                if odd := set(flat(x)) - set(settings): raise ValueError(f'{name} asks about an unknown setting "{sorted(odd)[0]}"; the settings are: {listed(settings)}')
            elif k == 'access_below':
                if not isinstance(x, dict) or not x or not all(type(v) in (int, float) for v in x.values()): raise ValueError(f'{name} needs ways in with a number each for "access_below", such as {{ road = 0.5 }}, not {x!r}')
                site = sc['site']['kind']; ways = land.KINDS[site].ways
                if odd := set(x) - set(ways): raise ValueError(f'{name} asks about the access by "{sorted(odd)[0]}"; the ways in to the site "{site}" are: {listed(ways)}')
            elif type(x) not in (int, float): raise ValueError(f'{name} needs a number for "{k}", not {x!r}')
        if not 0 < w.get('odds', 1) <= 1 or not 0 < w.get('chance', 1) <= 1: raise ValueError(f'{name} needs "odds" and "chance" above 0 and up to 1')
        if w.get('earliest', -np.inf) > w.get('latest', np.inf): raise ValueError(f'{name} is over before it may happen')
        if 'gap' in w and 'after' not in w: raise ValueError(f'{name} has a "gap" but no "after"')
        if not e['do']: raise ValueError(f'{name} does nothing')
        facts = set()
        for v in e['do']:
            known('verb', {v.get('verb', '(none)')}, VERBS); V = VERBS[v['verb']]; facts |= V['facts']; at = f'{name}, verb "{v["verb"]}"'
            land.needs(f'{name} uses the verb "{v["verb"]}"', V['only'], sc)
            for k, x in V['only_with'].items(): land.needs(f'{at} has "{k}"', x if k in v else None, sc)
            if V['makes']: roles.check(at, v.get('roles', []), V['can'], V['must'])
            for w in v.values():
                for k in w if isinstance(w, dict) else (): land.needs(f'{at} reads the field "{k}"', fields.ONLY.get(k), sc)
            if odd := set(v) - {'verb'} - set(V['params']): raise ValueError(f'{at} has an unknown parameter "{sorted(odd)[0]}"; the parameters are: {listed(V["params"])}')
            if missing := set(V['params']) - V['optional'] - set(v): raise ValueError(f'{at} has no {listed(missing)}')
            for k, x in v.items():
                if k == 'verb': continue
                if V['params'][k] == 'weights' and isinstance(x, dict) and set(x) - places: raise ValueError(f'{at} reads an unknown field "{sorted(set(x) - places)[0]}"; the fields are: {listed(places)}')
                if V['params'][k] == 'property' and e['part'] in ('site', 'context') and isinstance(x, str) and x: continue          # these cannot know what the people build with
                if not kind(x, V['params'][k], sc['materials'], places): raise ValueError(f'{at} needs {SAY[V["params"][k]]} for "{k}", not {x!r}')
        for k in ('note', 'note_none'):
            for _, f, _, _ in string.Formatter().parse(e.get(k, '')):
                if f is not None and f not in facts: raise ValueError(f'{name} quotes an unknown fact "{{{f}}}" in its {k}; its verbs give: {listed(facts) or "none"}')
