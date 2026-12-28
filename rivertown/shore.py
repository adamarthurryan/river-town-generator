"""Life on the shore: the town's side of it. The record of where the sea was, the quays and the landing in use, how well each way in serves the town, and the verbs
that build a quay, let a harbour silt up, and give land to the sea. What the sea itself does is in land.py, and what losing ground means on any site in losses.py. `begin`, `chart`, `access`,
`strand`, `trade`, `landfall` and the two on gates are asked for every town, and have little or nothing to say where there is no sea."""
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, substring, unary_union
from . import land, roads as R
from .events import Impossible, condition, verb
from .shapes import big


def begin(T):
    """The sea as the first people find it, if there is one, and the place where they pull up their boats."""
    T.sea, T.quays, T.depths = [], [], []; T.landing = T.gate_name = None
    if 'sea' in T.land.offers: T.landing = T.land.landing; chart(T, 'the sea', 'As the first people here found it')
    T.access = access(T)


def chart(T, maker, cause):
    """Writes down the sea as it is now in place of what it was."""
    L = T.land
    if 'sea' not in L.offers: return
    for e in T.sea: T.close(e, cause)
    name = L.water; T.sea = [T.add('sea', g, maker, cause, title=name[0].upper() + name[1:]) for g in L.water_poly.geoms]; T.depths.append([T.t, L.depth()])


def standing(T): return [q for q in T.quays if q['end'] is None]


def access(T):
    """How well each way in serves the town, 0 to 1: as well as the land lets people come, and by sea less without a quay, where goods go through the surf in small boats."""
    return {w: T.land.reach(w, T.landing) * (.6 if w == 'sea' and not standing(T) else 1) for w in T.land.ways}


def strand(T, r):
    """What becomes of the quays when the sea has moved: one that is more than 12 m from the water now is of no use, in the words of the report `r`. Without a quay, boats land on the nearest shore."""
    L = T.land
    if r.way != 'sea': return
    for q in standing(T):
        m = q['geom'].interpolate(.5, True)
        if L.to_water[L.cell(m.x, m.y)] > 12:
            T.close(q, r.stranded); q['lost'] = 'dry'
            T.log.append(dict(year=T.t, title=r.stranded, note=r.note, id='stranded', short='', part=r.part))
    if not standing(T): p = nearest_points(L.shoreline(), Point(T.landing))[0]; T.landing = np.array([p.x, p.y])


def trade(T):
    """Before ground is lost: the landing in use, the streets from there to the heart, and how much trade by sea they carry. None where there is no sea."""
    if 'sea' not in T.land.offers: return None
    last = np.array(T.landing); return last, path(T, last), max([by_sea(r) for r in T.roads if r['geom'].distance(Point(last)) < 40] + [0])


def landfall(T, was, cut, r):
    """After it, with `was` from `trade`: quays on the ground inside `cut` are lost with it. If the landing went too, ships use the nearest shore, by a new street, and trade by sea goes that way."""
    if was is None: return
    L = T.land; last, before, sea = was; harbour = any(q['geom'].intersects(cut) for q in standing(T)) or cut.distance(Point(last)) < 8
    for q in standing(T):
        if q['geom'].intersects(cut): T.close(q, r.why); q['lost'] = 'taken'
    if harbour:
        T.landing = ashore(T, last); g = T.link(T.landing + L.inland(*T.landing) * 9, True)
        if g is not None:
            for q in T.add_road(g, r.maker, r.way, **flow(sea, sea)): q['kept'] = True
        T.survey(); reroute(T, sea, before)


def ashore(T, near):
    """The shore nearest to a place, where boats can land; or the place in use, if no shore is left."""
    s = T.land.shoreline(20); p = None if s.is_empty else nearest_points(s, Point(near))[0]; return T.landing if p is None else np.array([p.x, p.y])


def name_gate(T, name):
    """The gate of a new wall that is nearest the landing gets this name. If none is near the water, the next to be opened close to the landing does (`gate_at`)."""
    T.gate_name = name; g = min(T.gates, key=lambda g: g['geom'].distance(Point(T.landing)))
    if g['geom'].distance(T.land.water_poly) < 60: g.update(kind='gate', title=name); T.gate_name = None


def gate_at(T, q):
    """The name of a gate opened at q, if it is close to the landing and the standing wall still lacks the gate there. Else None."""
    if not T.gate_name or q.distance(Point(T.landing)) >= 120: return None
    name, T.gate_name = T.gate_name, None; return name


def by_sea(r):
    """How much of the traffic on a road came by sea."""
    return r.get('by', {}).get('sea', 0)


def flow(through, sea):
    """The traffic of a new road, as `add_road` takes it, if any came by sea."""
    return dict(through=through, by={'sea': sea}) if sea else {}


def lost(T, how, years): q = T.quays[-1] if T.quays else {}; return q.get('lost') == how and T.t - q['end'] >= years


@condition(only='sea')
def quay_dry_for(T, years):
    """The last quay was left dry when the sea drew back, so many years ago or more."""
    return lost(T, 'dry', years)


@condition(only='sea')
def quay_lost_for(T, years):
    """The sea took the ground of the last quay, so many years ago or more."""
    return lost(T, 'taken', years)


@verb(only='sea', metres='range', years='range', title='text', stranded='text', stranded_note='text')
def silt(T, e, v, rng):
    """The harbour begins to silt up: over so many `years` the bed rises by up to so many `metres`, most in sheltered water, and the shore moves out. The land does that in its own
    `turn`. `title` names the new ground, which floods until it has drained. A quay left more than 12 m from the water is `stranded`."""
    L = T.land; metres = rng.uniform(*v['metres']); years = L.STEP * round(rng.uniform(*v['years']) / L.STEP)
    L.silt(T.t, metres, years, maker=e['maker'], cause=e['cause'], title=v['title'], stranded=v['stranded'], note=v['stranded_note'], part=e['part'])


@verb(only='sea', facts=('metres', 'moved'), optional=('ground', 'plots', 'within'), length='range', out='range', title='text', way='text', why='text', ground='text', plots='number', within='number')
def quay(T, e, v, rng):
    """A quay `length` metres long, `out` metres beyond the shore, with the water behind it filled in (`ground` names that) and a street along it.
    It stands in front of the quay there is (and with `ground` there must be one); without one, at the best landing `within` so many metres of the place in use. With `plots` = 0 nobody
    may build along it. Trade by sea takes the street from here to the heart. Facts: metres (beyond the shore), moved (from the last landing)"""
    L = T.land; old = standing(T); last = np.array(T.landing); ways = L.landings(last, 40 if old else v.get('within', 60))
    if 'ground' in v and not old: raise Impossible('there is no quay to move out from')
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
    _, before, sea = trade(T)
    try: new = L.make_ground(made, T.t, e['maker'], e['cause'], v.get('ground'))
    except land.Refused as why: raise Impossible(str(why))
    for q in old: T.close(q, v['why'])
    T.gained(new)
    T.quays.append(T.add('quay', edge, e['maker'], e['cause'], title=v['title'])); T.landing = np.array(edge.interpolate(.5, True).coords[0]); T.access = access(T)
    dry = street.difference(L.water_poly.buffer(1)); street = max(getattr(dry, 'geoms', [dry]), key=lambda g: g.length)          # where the filled ground tapers off, so does the street
    cut = T.people.streets['cut']; T.clear(street.buffer(cut), v['why']); links = [(x, y) for x, y in ((.5, True), (.04, False), (.96, False)) if y or street.length > 90]
    join = [T.link(np.array(street.interpolate(x, True).coords[0]), y) for x, y in links]
    d = np.array(street.coords[1]) - np.array(street.coords[0]); side = 1 if np.array([-d[1], d[0]]) @ -f[0] > 0 else -1
    for r in T.add_road(street, e['maker'], v['way'], sides=(side,) if v.get('plots', 1) else (), **flow(.4 * sea, .4 * sea)): r['kept'] = True
    for j, main in zip(join, (True, False, False)):
        if j is not None:
            for r in T.add_road(j, e['maker'], v['way'], **flow(sea, sea if main else 0)): r['kept'] = True
    T.survey(); reroute(T, sea, before)
    return dict(metres=round(out), moved=int(round(float(np.hypot(*(T.landing - last))), -1)))


def reroute(T, sea, before):
    """Trade by sea leaves the streets it took to the heart, and takes those from the landing there is now."""
    after = path(T, T.landing)
    for r in T.roads if sea else ():
        if r['id'] in after and r['id'] not in before and by_sea(r) < sea: r['through'] += sea - by_sea(r); r['by'] = r.get('by', {}) | {'sea': sea}
        elif r['id'] in before and r['id'] not in after and by_sea(r) >= sea: r['through'] = max(.05, r['through'] - sea); r['by'] = r['by'] | {'sea': 0}


def across(pts, way):
    """At each point of a line, the direction at right angles to it, on the side `way` points to in the middle."""
    t = np.gradient(pts, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; return n if n[len(n) // 2] @ way > 0 else -n


def path(T, p):
    """The roads people take from a place to the heart."""
    return {int(T.roadid[c]) for c in T.mcp.traceback(T.land.cell(*p)) if T.roadmask[c]}


# ---- land that goes under the sea
def bites(T, v, rng):
    """Pieces of shore the sea could take, best first: long lenses along the water that hold at least `least` houses, more of them and on
    more open coast before others. The heart and whatever a wall would take in stay on land, and a standing wall stays in one piece."""
    L = T.land; line = L.shoreline(60); half = rng.uniform(*v['length']) / 2; deep = rng.uniform(*v['width']); wave = rng.uniform(.75, 1.1, 5); out = []
    fast = unary_union([Point(T.heart).buffer(45)] + [f['geom'].buffer(14) for f in T.with_role('enclosed')])
    ps = [p for p in T.plots.values() if p['house'] and not p['empty']]; tree = shapely.STRtree([p['geom'] for p in ps])
    for m in np.arange(half, line.length - half, 20):
        c = line.interpolate(m)
        if c.distance(Point(T.heart)) > 700: continue
        S = R.smooth(substring(line, m - half, m + half).coords, 6); u = np.linspace(0, 1, len(S)); n = across(S, L.inland(*S[len(S) // 2]))
        inner = R.smooth(S + n * (deep * np.sin(np.pi * u) ** .6 * np.interp(u, np.linspace(0, 1, 5), wave))[:, None], 4)
        g = big(Polygon(np.vstack([S - n * 12, inner[::-1]])).buffer(0))
        if g is None or g.intersects(fast) or not Polygon([(12, 12), (L.W - 12, 12), (L.W - 12, L.H - 12), (12, L.H - 12)]).contains(g): continue
        k = tree.query(g, 'intersects'); hit = sum(ps[i]['geom'].intersection(g).area > .4 * ps[i]['geom'].area for i in k)
        if hit < v['least'] or T.walled and what_stands(T.wall['geom'], g.buffer(5)) is None: continue
        w = L.cell(*(S[len(S) // 2] - n[len(S) // 2] * 12)); out.append((hit * (1.2 - L.shelter[w]), g))
    return sorted(out, key=lambda o: -o[0])


def what_stands(wall, g):
    """The line of a wall without its stretch inside g, or None if that would leave it in pieces, or not much of it."""
    left = wall.difference(g); left = shapely.line_merge(left) if left.geom_type == 'MultiLineString' else left
    parts = [q for q in getattr(left, 'geoms', [left]) if q.length > 12]; return parts[0] if len(parts) == 1 and parts[0].length > .6 * wall.length else None


@verb(only='sea', facts=('lost', 'metres', 'also'), length='range', width='range', least='number', leave='range', title='text', why='text', left='text', way='text')
def drown(T, e, v, rng):
    """The sea takes a strip of shore for good, up to `length` metres long and `width` wide, with all that stands there, where that costs at
    least `least` houses. A street that is cut goes on from what is `left` of it, by a new `way` round if need be. Of those who lose their home the share
    `leave` never come back; the others look for a place in the town. If the landing goes too, ships use the nearest shore.
    Facts: lost ("12 houses"), metres (how far the sea came in), also (", and St Mary's Church")"""
    L = T.land; found = bites(T, v, rng); was = L.water_poly
    if not found: raise Impossible('no houses by the shore')
    leave = rng.uniform(*v['leave']); r = L.sink(found[0][1], T.t, maker=e['maker'], cause=e['cause'], title=v['title'], why=v['why'], left=v['left'], way=v['way'], part=e['part'])
    facts = T.lost_ground(r, leave); far = max(was.distance(Point(q)) for g in getattr(r.area, 'geoms', [r.area]) for q in g.exterior.coords)
    return dict(facts, metres=int(round(far)))
