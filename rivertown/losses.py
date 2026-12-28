"""What becomes of a town when the ground goes from under part of it. The land reports it (`land.Lost`), and `take` does the rest, without knowing why it went: what stood there is closed, streets are cut
and joined again, a wall is left in pieces, people look for another home, and the middle of the town may move. What is the shore's is in shore.py (`trade`, `landfall`).

Where the lines are, all of them guesses:
STUB    a stretch of wall shorter than this falls with the rest, metres
HOLDS   a wall of which less than this share is left is no longer a wall
GRAZED  a landmark or a compound that has lost more than this share of its first ground is lost. So is one that loses a building; small shops do not count
REACH   as far as a street may be from what it serves, metres"""
import numpy as np, shapely
from shapely.geometry import LineString, Point, box
from shapely.ops import nearest_points, unary_union
from . import past, roads as R, shore
from .shapes import less

STUB, HOLDS, GRAZED, REACH = 24, .5, 1 / 3, 14


def pieces(g): return [q for q in getattr(g, 'geoms', [g]) if not q.is_empty]


def take(T, r, leave=0.):
    """The town after the loss that `r` reports. Of the households that lose their home the share `leave` never comes back; the others look for a place in the town.
    Gives what the note of an event may quote: lost ("12 houses, the quay and St Mary's Church"), and whether that is `none`; and whether a street was cut."""
    cut = r.area.buffer(5); n = T.households; homes = {k for k, p in T.plots.items() if p['house'] or not p['empty']}; road = any(q['geom'].intersects(cut) for q in T.roads)
    was = shore.trade(T); told = len(T.log); old = T.heart; also = []
    shore.chart(T, r.maker, r.cause); T.soak()
    for g in pieces(r.area):
        if g.area > 40: T.add('lost', g, 'accident', 'Dry land when the first people came', title=r.title).update(start=T.time['start'], end=T.t, why=r.why)
    for f in T.compounds + T.landmarks:
        if hit(T, f, cut, r.why): also.append(called(T, f))
    remnants(T, cut, r.why); T.clear(cut, r.why); walled = T.walled; hurt = walled and T.wall['geom'].intersects(cut); breach(T, cut, r); streets(T, cut, r, also)
    if walled and not holds(T): T.unwall('Too little of the wall was left to be of use', r.why); T.lane_tabu[:] = 1; also.append(called(T, T.wall))
    elif walled and hurt: also.append('part of ' + called(T, T.wall))
    T.survey(); also += [called(T, q) for q in shore.landfall(T, was, cut, r)]; T.access = shore.access(T)
    k = sum(i not in T.plots for i in homes); also = [f'{k} house' + 's' * (k != 1)] * (k > 0) + also; facts = dict(lost=listed(also) or 'no houses', none=not also, cut=road)
    if leave and (gone := round((n - T.households) * leave)): T.slumps.append((T.t, gone, 1, 1.))
    if r.note: T.log.insert(told, dict(year=T.t, title=r.title, note=r.note.format(**facts), id='lost', short='', part=r.part))
    if T.heart is not old: T.log.append(dict(year=T.t, title='The middle of the town moves', note=f'It lies {round(np.hypot(*(T.heart - old)), -1):.0f} m from where it was, for that ground is gone.', id='heart', short='', part=r.part))
    return facts


# ---- what stood there
def called(T, f):
    """A thing that is lost, in the middle of a sentence. A compound with a name of its own keeps that. One whose name is the only one of its kind (Arsenal), a landmark, a wall or a quay is called what it is."""
    t = f['title']; p = T.peoples[f.get('people', 0)]; the = lambda t: t if t.lower().startswith('the ') else 'the ' + t
    if f.get('kind') == 'compound': return t if len(p.names.get(p.agents.get(f.get('agent'), {}).get('names'), [])) > 1 else the(t)
    t = the(t); return 'the ' + t[4].lower() + t[5:]


def listed(xs): return ' and '.join([', '.join(xs[:-1]), xs[-1]] if len(xs) > 1 else xs)


def hit(T, f, cut, why):
    """A landmark or a compound on the edge of the lost ground keeps the rest of its own; one that is hit worse is lost. Returns whether it is."""
    g = f['geom']
    if g.intersection(cut).area < .1: return False
    rest = less(g, cut); shops = [s for s in T.shops if s['of'] is f]; small = {s['house']['id'] for s in shops if s['house']}; whole = f['was'][0][1] if f.get('was') else g
    built = [b for b in T.f if b['kind'] == 'building' and b.get('plot') == f['id'] and b['end'] is None and b['id'] not in small]
    if rest is None or rest.area < (1 - GRAZED) * whole.area or any(b['geom'].intersection(cut).area > 4 for b in built): T.lose(f, why); return True
    f.setdefault('was', []).append([f['start'] if not f.get('was') else f['was'][-1][2], g, T.t]); f['geom'] = rest; gone = [s for s in shops if s['geom'].difference(rest).area > .3]
    for s in gone:
        if s['house']: T.close(s['house'], why)
    T.shops = [s for s in T.shops if not any(s is o for o in gone)]; T.fence(); return False


def remnants(T, cut, why):
    """The bridge, if it ends in the air, and what an earlier people left there."""
    if T.bridge and T.bridge['geom'].intersects(cut): T.close(T.bridge, why); T.bridge = None
    for e in [e for e in T.remains if e['geom'].intersects(cut)]: past.lose(T, e, why)
    if hasattr(T, 'circuit'): T.circuit = T.circuit[0], T.circuit[1].difference(cut)


def give_up(T, p, why):
    for b in ('house', 'rear', 'over'):
        if p[b]: T.close(p[b], why)
    T.close(p, why); del T.plots[p['id']]


# ---- the wall
def breach(T, cut, r):
    """Every stretch of the wall that still means something stands on, with the gates in it. Together they are the one wall, with gaps."""
    w = T.wall
    if not T.walled or not w['geom'].intersects(cut): return
    parts = []
    for p in w['parts']:
        if not p['geom'].intersects(cut): parts.append(p); continue
        T.close(p, r.why); left = p['geom'].difference(cut); left = shapely.line_merge(left) if left.geom_type == 'MultiLineString' else left
        parts += [T.add('wall', g, p['maker'], r.left, title=p['title'], material=p['material'], area=p['area'], replaces=[p['id']]) for g in pieces(left) if g.length > STUB]
    T.set_wall(parts)
    for q in T.gates:
        if not parts or q['geom'].distance(w['geom']) > 2: T.close(q, r.why)
    T.gates = [q for q in T.gates if q['end'] is None]


def holds(T):
    """Whether what is left of the wall is still the wall of this town: enough of it stands, round the middle of the town and at least one home."""
    w = T.wall; return w['geom'].length >= HOLDS * w['built'] and T.enclosure.contains(Point(T.heart)) and any(T.enclosure.contains(Point(p['c'])) for p in T.plots.values() if not p['empty'])


# ---- the streets, and the middle of the town
def streets(T, cut, r, also):
    """What is left of each street becomes a street of its own, with everything it was. If the middle of the town went, there is another. Parts that have come loose from the town are joined to it again;
    houses with no street left in reach are given up, and so are streets that lead nowhere any more, with all that is on them."""
    heirs = {}; torn = []; L = T.land; loose = {q['id'] for mine in parts(T)[1:] for q in mine}
    for q in [q for q in T.roads if q['geom'].intersects(cut)]:
        heirs[q['id']] = []; T.close(q, r.why); T.roads.remove(q)
        for g in pieces(q['geom'].difference(cut)):
            if g.length < 8: continue
            n = T.add('road', g, q['maker'], r.left, replaces=[q['id']], laid=q.get('laid', q['start']), **{k: x for k, x in q.items() if k in ('through', 'ring', 'by', 'pairs', 'closed', 'kept', 'title', 'flow', 'walkers', 'sides', 'planned', 'old')})
            n.update(grade=[[T.t, q['grade'][-1][1]]], cells=np.array([L.cell(*g.interpolate(s).coords[0]) for s in np.arange(0, g.length + 1, 3)]))
            if q.get('hist'): n['hist'] = [[T.t, q['hist'][-1][1]]]
            T.roads.append(n); heirs[q['id']].append(n); torn += [n] if n['through'] else []
    if not any(q['through'] for q in T.roads): travel(T, r)
    def heir(i, p): return min(heirs[i] or T.roads, key=lambda q: q['geom'].distance(Point(p)))
    for o in [*T.plots.values(), *T.slots, *T.shops, *T.compounds]:
        if o['road'] in heirs: o['road'] = heir(o['road'], o['front'] if 'front' in o else o['c'])['id']
    if T.heart_road['id'] in heirs: T.heart_road = heir(T.heart_road['id'], T.heart)
    T.slots = [s for s in T.slots if not s['q'].intersects(cut)]
    for p in list(T.plots.values()):
        if T.f[p['road']]['geom'].distance(Point(p['front'])) > REACH: give_up(T, p, r.why)
    T.join_roads()
    if cut.contains(Point(T.heart)): T.move_heart()
    T.survey(); join(T, r); rim = box(0, 0, L.W, L.H).exterior
    for mine in parts(T)[1:] if heirs else ():                                  # what was not joined, and leads nowhere
        ids = {q['id'] for q in mine}
        if ids <= loose or any(q['geom'].distance(rim) < 8 for q in mine): continue          # some were loose before, and are none of this loss
        for p in [p for p in T.plots.values() if p['road'] in ids]: give_up(T, p, r.why)
        for c in [c for c in T.compounds if c['road'] in ids]: T.lose(c, r.why); also.append(called(T, c))
        for q in mine: T.close(q, 'It led nowhere any more')
    T.roads = [q for q in T.roads if q['end'] is None]; T.join_roads(); T.survey(); main = unary_union([q['geom'] for q in parts(T)[0]])
    for f in T.compounds + [f for f in T.landmarks if not f['open']]:            # nobody may walk over these, so a street has to reach them
        if T.road_union.distance(f['geom']) > REACH: lay(T, r, nearest_points(f['geom'], main)[0], main)
    for q in torn:                                                             # and carts take the streets that are left
        p = max((q['geom'].coords[0], q['geom'].coords[-1]), key=lambda c: np.hypot(*(np.array(c) - T.heart))); on = shore.path(T, p)
        for o in T.roads:
            if o['id'] in on: o['through'] = max(o['through'], q['through'])


def parts(T, roads=None):
    """The streets in groups that hang together, the group nearest the heart first."""
    roads = T.roads if roads is None else roads; whole = pieces(unary_union([q['geom'].buffer(.45) for q in roads])); mid = [(q, q['geom'].interpolate(.5, True)) for q in roads]
    return [[q for q, m in mid if g.contains(m)] for g in sorted(whole, key=lambda g: g.distance(Point(T.heart)))]


def needed(T, r, used):
    """Whether streets that people live on would come loose from the town without the street r."""
    def loose(qs): return sum(any(q['id'] in used for q in mine) for mine in parts(T, qs)[1:])
    return loose([q for q in T.roads if q is not r]) > loose(T.roads)


def lay(T, r, p, main, **load):
    """A street from the point p to the nearest of those in `main`. Returns whether there is a way."""
    g = T.link(np.array([p.x, p.y]), True, main)
    if g is None: return False
    for q in T.add_road(g, 'households together', r.way, **load): q['kept'] = True
    T.survey(); return True


def join(T, r):
    """Each part that people live on or that carts used gets a street to the part round the heart, the nearest first."""
    line = lambda qs: unary_union([q['geom'] for q in qs]); used = {o['road'] for o in [*T.plots.values(), *T.compounds]}
    more = True
    while more:
        main, *loose = parts(T); more = False
        for mine in loose:
            most = max(q['through'] for q in mine) if mine else 0
            if not most and not any(q['id'] in used for q in mine): continue
            by = {w: x for w in {w for q in mine for w in q.get('by', {})} if (x := max(q.get('by', {}).get(w, 0) for q in mine))}
            if more := lay(T, r, nearest_points(line(mine), line(main))[0], line(main), through=most, **(dict(by=by) if by else {})): break


def travel(T, r):
    """No road leads out of the town any more, so travellers wear new ones, round what stands in their way."""
    L = T.land; cost = L.base_cost.copy(); T.weigh()
    for p in T.plots.values(): cost[p['ras']] += 12
    cost[T.yards] += 60
    if (far := T.lane_ground()) is not None: cost[~far] += 60
    if T.walled: cost[T.wallmask] = 4000
    for cells, w, by, pairs in R.tracks(L, T.dests, cost):
        line = LineString(R.smooth(L.xy(cells), 5)); T.clear(line.buffer(T.people.streets['cut']), T.people.word('lane_cut')); T.add_road(line, 'travellers', r.way, w, by=by, pairs=pairs)
