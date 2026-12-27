"""Life on the shore, on sites that have a sea: the record of where the sea was, how well ships reach the town, and the verbs
that build a quay and let a harbour silt up."""
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, substring
from . import roads as R
from .events import Impossible, verb
from .shapes import areas, big

TURN = 20                   # years between one drawn shoreline and the next while the harbour silts up


def begin(T):
    """The sea as the first people find it, and the place where they pull up their boats."""
    T.sea, T.quays, T.tides, T.depths = [], [], [], []; T.landing = T.land.landing; chart(T, 'the sea', 'As the first people here found it'); T.port = reach(T)


def chart(T, maker, cause, ground=None, dry=None):
    """Writes down the sea as it is now in place of what it was. Ground it has lost gets a record of its own, called `ground`,
    with the year it will be `dry` if it is marsh at first."""
    L = T.land; was = shapely.union_all([e['geom'] for e in T.sea]); name = T.sc['site']['water']; name = name[0].upper() + name[1:]
    for e in T.sea: T.close(e, cause)
    T.sea = [T.add('sea', g, maker, cause, title=name) for g in L.water_poly.geoms]
    if ground:
        new = areas(was.difference(L.water_poly).buffer(-.6).buffer(.6))
        for g in getattr(new, 'geoms', [new]):
            if g.area > 120: T.add('ground', g, maker, cause, title=ground, dry=dry)
    for s in T.slots: s.update(wet=L.wet(*s['c']) + L.wet(*s['fr'].at(.5, .1)))
    T.stale = True; T.depths.append([T.t, L.depth()])


def standing(T): return [q for q in T.quays if q['end'] is None]


def reach(T):
    """How well ships reach the town: less without a quay, where goods go through the surf in small boats, and less the further off deep water lies."""
    return (1 if standing(T) else .6) * float(np.exp(-max(0, T.land.to_deep[T.land.cell(*T.landing)] - 25) / 100))


def tide(T):
    """What the sea does in a turn, while a harbour is silting up."""
    L = T.land
    if L.drain(T.t): T.stale = True; [s.update(wet=L.wet(*s['c']) + L.wet(*s['fr'].at(.5, .1))) for s in T.slots]
    for w in list(T.tides):
        if (T.t - w['since']) % TURN or T.t == w['since']: continue
        L.silt(w['metres'] * TURN / w['years'], T.t); chart(T, 'the sea', w['cause'], w['title'], T.t + T.sc['site']['drains'])
        for q in standing(T):
            m = q['geom'].interpolate(.5, True); off = L.to_water[L.cell(m.x, m.y)]
            if off > 12:
                T.close(q, w['stranded'])
                T.log.append(dict(year=T.t, title=w['stranded'], note=w['stranded_note'], id='stranded', short=''))
        if not standing(T): p = nearest_points(L.shoreline(), Point(T.landing))[0]; T.landing = np.array([p.x, p.y])
        T.port = reach(T)
        if T.t >= w['since'] + w['years']: T.tides.remove(w)


@verb(only='sea', metres='range', years='range', title='text', stranded='text', stranded_note='text')
def silt(T, e, v, rng):
    """The harbour silts up: over so many `years` the bed rises by up to so many `metres`, most in sheltered water, and the shore moves out.
    `title` names the new ground, which floods until it has drained. A quay left more than 12 m from the water is `stranded`."""
    T.tides.append(dict(since=T.t, metres=rng.uniform(*v['metres']), years=TURN * round(rng.uniform(*v['years']) / TURN), cause=e['cause'], **{k: v[k] for k in ('title', 'stranded', 'stranded_note')}))


@verb(only='sea', facts=('metres', 'moved'), optional=('ground', 'plots', 'within'), length='range', out='range', title='text', way='text', why='text', ground='text', plots='number', within='number')
def quay(T, e, v, rng):
    """A quay `length` metres long, `out` metres beyond the shore, with the water behind it filled in (`ground` names that) and a street along it.
    It stands in front of the quay there is; without one, at the best landing `within` so many metres of the place in use. With `plots` = 0 nobody
    may build along it. Trade by sea takes the street from here to the heart. Facts: metres (beyond the shore), moved (from the last landing)"""
    L = T.land; old = standing(T); last = np.array(T.landing); ways = L.landings(last, 40 if old else v.get('within', 60))
    if not ways: raise Impossible('no landing near')
    p = last if old else max(ways, key=lambda o: o[0] - np.hypot(*(o[1] - last)) / 100)[1]
    line = L.shoreline(25); m, half = line.project(Point(p)), rng.uniform(*v['length']) / 2; a, b = max(0, m - half), min(line.length, m + half)
    if b - a < 60: raise Impossible('no room for a quay')
    S = R.smooth(substring(line, a, b).coords, 6); out = rng.uniform(*v['out']); n = across(S, -L.inland(*S[len(S) // 2]))
    front = R.smooth(S + n * out, 4); f = across(front, n[len(n) // 2]); edge, street = LineString(front), LineString(front - f * 6.2)
    made = big(Polygon(np.vstack([front, (S - n * 25)[::-1]])).buffer(0))
    if made is None or not street.is_simple or not edge.is_simple: raise Impossible('the shore bends too much')
    if any(c['geom'].distance(street) < 4.2 for c in T.compounds): raise Impossible('a yard is in the way')
    if T.walled and T.wall['geom'].distance(street) < 4 and 'plots' in v and not v['plots']: raise Impossible('the wall is in the way')
    sea = max([r.get('sea', 0) for r in T.roads if r['geom'].distance(Point(last)) < 40] + [0]); before = path(T, last)
    for q in old: T.close(q, v['why'])
    L.make_ground(made, T.t); chart(T, e['maker'], e['cause'], v.get('ground'))
    T.quays.append(T.add('quay', edge, e['maker'], e['cause'], title=v['title'])); T.landing = np.array(edge.interpolate(.5, True).coords[0]); T.port = reach(T)
    dry = street.difference(L.water_poly.buffer(1)); street = max(getattr(dry, 'geoms', [dry]), key=lambda g: g.length)          # where the filled ground tapers off, so does the street
    cut = T.sc['streets']['cut']; T.clear(street.buffer(cut), v['why']); links = [(x, y) for x, y in ((.5, True), (.04, False), (.96, False)) if y or street.length > 90]
    join = [link(T, np.array(street.interpolate(x, True).coords[0]), y) for x, y in links]
    d = np.array(street.coords[1]) - np.array(street.coords[0]); side = 1 if np.array([-d[1], d[0]]) @ -f[0] > 0 else -1
    flow = dict(through=.4 * sea, sea=.4 * sea) if sea else {}
    for r in T.add_road(street, e['maker'], v['way'], sides=(side,) if v.get('plots', 1) else (), **flow): r['kept'] = True
    for j, main in zip(join, (True, False, False)):
        if j is not None:
            for r in T.add_road(j, e['maker'], v['way'], **(dict(through=sea, sea=sea) if main and sea else {})): r['kept'] = True
    T.survey(); after = path(T, T.landing)
    if sea:
        for r in T.roads:
            if r['id'] in after and r['id'] not in before and r.get('sea', 0) < sea: r['through'] += sea - r.get('sea', 0); r['sea'] = sea
            elif r['id'] in before and r['id'] not in after and r.get('sea', 0) >= sea: r['through'] = max(.05, r['through'] - sea); r['sea'] = 0
    return dict(metres=round(out), moved=int(round(float(np.hypot(*(T.landing - last))), -1)))


def across(pts, way):
    """At each point of a line, the direction at right angles to it, on the side `way` points to in the middle."""
    t = np.gradient(pts, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; return n if n[len(n) // 2] @ way > 0 else -n


def path(T, p):
    """The roads people take from a place to the heart."""
    return {int(T.roadid[c]) for c in T.mcp.traceback(T.land.cell(*p)) if T.roadmask[c]}


def link(T, p, must):
    """The easiest way from a new quay to the nearest street, going round houses if it can."""
    L = T.land; q = nearest_points(T.road_union, Point(p))[0]; q = np.array([q.x, q.y])
    if np.hypot(*(q - p)) < 4: return None
    if np.hypot(*(q - p)) > 14:
        cost = L.base_cost.copy()
        for o in T.plots.values(): cost[o['ras']] += 12 if must else 40
        cost[T.yards] = 300
        if T.walled: cost[T.wallmask] = 300
        cells, _ = L.route(p, q, cost); pts = L.xy(cells); pts[0], pts[-1] = p, q; g = LineString(R.smooth(pts, 3))
    else: g = LineString([p, q])
    if g.intersects(L.water_poly) or any(c['geom'].distance(g) < 3 for c in T.compounds) and not must: return None
    T.clear(g.buffer(T.sc['streets']['cut']), T.texts['lane_cut']); return g
