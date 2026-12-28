"""Rules every town must obey, whatever its seed, site and people. They look only at the records, so they work on a town that was just grown and on a saved
file. Each rule yields Problems; none means the town keeps the rule.

    python tests/rules.py web/millcaster.json                check saved towns
    python tests/rules.py                                    check every town in web/

Problems that are known, and still there, are listed by name in known.py."""
import json, os, sys
from collections import defaultdict, namedtuple
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box

EVER = 10 ** 6                    # the end of what still stands
DEEP = .5                         # metres two shapes may reach into each other. Saved outlines are rounded and simplified, which gives up to 0.3
GATE = 8                          # metres from a gate within which a street goes through it. The town opens no second gate closer than this
FRONT = 14                        # metres from a house's plot to the street that serves it. The town gives up houses further off when a street is lost
TOUCH = 1                         # metres between two streets that meet
EDGE = 8                          # metres from the edge of the map at which a street leaves it

LINES = {'road', 'wall', 'bridge', 'quay', 'trace', 'oldwall'}
GROUND = {'plot', 'compound', 'hall'}                                          # what buildings that must be reached stand on
WAYS = {'road', 'market'}                                                      # what one can walk along to get out of town

Problem = namedtuple('Problem', 'rule id year text')                           # `id` is the record at fault, `year` when it began


class Records:
    """A town as dated records. Each is a dict with the keys of the saved file, and `geom` (its last shape), `was` ([until, shape] for each older one),
    `empty` ([from, until] for years nobody lived there) and `end` (None if it still stands). `hearts` is where the middle of the town was, each as (from, until, point)."""
    def __init__(self, records, width, height, river=None, hearts=()):
        self.hearts = list(hearts); self.all, self.width, self.height, self.river = records, width, height, river; self.by_id = {e['id']: e for e in records}

    def of(self, *kinds): return [e for e in self.all if e['kind'] in kinds]


def places(start, moved, last):
    """Where the heart was, from [until, place] for each earlier one and the last place."""
    years = [start, *(y for y, _ in moved), EVER]; return [(a, b, Point(p)) for a, b, p in zip(years, years[1:], [*(p for _, p in moved), last])]


def from_town(T):
    """The records of a town that was just grown, with exact shapes."""
    return Records([{**e, 'was': [[until, g] for _, g, until in e.get('was', [])], 'empty': e.get('gaps', [])} for e in T.f],
                   T.land.W, T.land.H, (T.land.water_poly if T.land.gone is None else T.land.before) if 'river' in T.land.offers else None,
                   places(T.time['start'], T.moved, T.heart) if len(T.peoples) == 1 or T.moved else ())


def from_file(path):
    """The records of a saved town. Shapes are rounded to 0.1 m."""
    with open(path) as f: rows = json.load(f)
    xy = lambda g: np.array(g, float).reshape(-1, 2); area = lambda g, holes=(): Polygon(xy(g), [xy(h) for h in holes]).buffer(0); out = []
    for e in rows:
        if 'id' not in e: continue                                             # the land and the country round the town
        p = xy(e['g']); g = Point(p[0]) if len(p) == 1 else LineString(p) if e['kind'] in LINES else area(p, e.get('holes', ()))
        out.append({**e, 'end': e.get('end'), 'geom': g, 'was': [[until, area(s)] for until, s in e.get('was', [])], 'empty': e.get('empty', [])})
    rivers = [area(e['g']) for e in rows if e['kind'] == 'river']
    m = rows[0]; return Records(out, m['w'], m['h'], shapely.union_all(rivers) if rivers else None, places(m['start'], m.get('heart_was', []), m['heart']) if 'peoples' not in m or 'heart_was' in m else ())


# ---- dates and shapes
def end(e): return EVER if e['end'] is None else e['end']


def shapes(e):
    """The shapes a record had, as (from, until, shape). Its last shape alone can overlap something that was gone, or built, at another time."""
    t = e['start']; out = []
    for until, g in [*e['was'], [end(e), e['geom']]]:
        if until > t: out.append((t, until, g))
        t = until
    return out


def reach_into(a, b, deep=DEEP):
    """Whether two shapes overlap by a strip wider than `deep`. The grid matters: without it, edges that all but coincide can make the geometry library
    return a whole shape instead of a sliver."""
    return not shapely.intersection(a, b, grid_size=.01).buffer(-deep / 2).is_empty


def name(e): return f'{e["kind"]} {e["id"]}'


# ---- the rules
def plots_apart(R):
    """Standing plots do not overlap."""
    S = [(a, b, g, e) for e in R.of('plot') for a, b, g in shapes(e)]; seen = set()
    if not S: return
    for i, j in shapely.STRtree([s[2] for s in S]).query([s[2] for s in S], 'intersects').T:
        (a, b, g, e), (c, d, h, o) = S[i], S[j]
        if e['id'] >= o['id'] or max(a, c) >= min(b, d) or (e['id'], o['id']) in seen or not reach_into(g, h): continue
        seen.add((e['id'], o['id'])); yield Problem('plots_apart', o['id'], max(a, c), f'{name(o)} lies over {name(e)}')


def dry_ground(R):
    """No house or plot stands in open water. The sea moves, so its shape at the date counts; where there is no sea, ground that was lost is water from then on."""
    water = ([(-EVER, EVER, R.river)] if R.river is not None else []) + ([s for e in R.of('sea') for s in shapes(e)] or [(e['end'], EVER, e['geom']) for e in R.of('lost')])
    for e in R.of('building', *GROUND):
        wet = [max(a, c) for a, b, g in shapes(e) for c, d, w in water if max(a, c) < min(b, d) and g.intersects(w) and reach_into(g, w)]
        if wet: yield Problem('dry_ground', e['id'], min(wet), f'{name(e)} stands in open water')


def ground_gone(R):
    """Whatever stood on ground that was lost ended with it, or gave that part of itself up. A street laid in that year may lead through a ford there."""
    for l in R.of('lost'):
        t = l['end']; g = l['geom'].buffer(-1)
        for e in R.of('building', 'road', 'wall', 'gate', 'postern', 'quay', 'bridge', 'market', 'ruin', 'oldwall', 'trace', *GROUND):
            if (e['start'] < t if e['kind'] == 'road' else e['start'] <= t) and any(a <= t < b and s.intersects(g) for a, b, s in shapes(e)): yield Problem('ground_gone', e['id'], t, f'{name(e)} stands on ground that is gone')


def heart_stands(R):
    """The middle of the town is on dry ground, and moves when that ground goes."""
    water = [s for e in R.of('sea') for s in shapes(e)] or [(e['end'], EVER, e['geom']) for e in R.of('lost')]
    for a, b, p in R.hearts:
        wet = [max(a, c) for c, d, w in water if max(a, c) < min(b, d) and w.buffer(-.5).contains(p)]
        if wet: yield Problem('heart_stands', None, min(wet), 'the middle of the town lies on ground that is gone')


def gates_in_walls(R):
    """No street crosses a standing wall without a gate."""
    gates = R.of('gate', 'postern')
    for w in R.of('wall'):
        for r in R.of('road'):
            a, b = max(r['start'], w['start']), min(end(r), end(w))
            if a >= b or not r['geom'].intersects(w['geom']): continue
            x = r['geom'].intersection(w['geom']); turns = sorted({a} | {y for g in gates for y in (g['start'], end(g)) if a < y < b})
            bare = [t for q in getattr(x, 'geoms', [x]) for t in turns if not any(g['start'] <= t < end(g) and g['geom'].distance(q) <= GATE for g in gates)]
            if bare: yield Problem('gates_in_walls', r['id'], min(bare), f'{name(r)} crosses {name(w)} without a gate')


def ways_out(R):
    """Every house somebody lives in reaches a road out of town: a street passes within FRONT metres, and leads along other streets, or over the market
    place, to the edge of the map. Buildings on a compound or at a hall count too. The trace of an old street does not count as a street."""
    N = R.of(*WAYS); tree = shapely.STRtree([n['geom'] for n in N]); meets = defaultdict(set); rim = box(0, 0, R.width, R.height).exterior
    for i, j in tree.query([n['geom'] for n in N], 'dwithin', TOUCH).T: meets[i].add(j)
    leaves = {i for i, n in enumerate(N) if n['kind'] == 'road' and n['geom'].distance(rim) < EDGE}
    turns = sorted({y for n in N for y in (n['start'], end(n))}); out = {}                # the streets that lead out of town, from each year they change
    for y in turns:
        up = {i for i, n in enumerate(N) if n['start'] <= y < end(n)}; todo = list(leaves & up); got = set(todo)
        while todo:
            new = (meets[todo.pop()] & up) - got; got |= new; todo += new
        out[y] = got
    def homes(e):                                                              # a house that stays when plots are joined still names the older plot
        return built[e['id']] + [h for k in (e.get('replaces') or [] if e['kind'] == 'plot' else []) if k in R.by_id and R.by_id[k]['kind'] == 'plot' for h in homes(R.by_id[k])]
    built = defaultdict(list)
    for b in R.of('building'): built[b.get('plot')].append((b['start'], end(b)))
    for e in R.of(*GROUND):
        lived = homes(e); bad = []
        for a, b, g in shapes(e):
            near = set(tree.query(g, 'dwithin', FRONT))
            for y in [a] + [y for y in turns if a < y < b]:
                if not any(s <= y < t for s, t in lived) or any(s <= y and (t is None or y < t) for s, t in e['empty']): continue
                now = max((x for x in turns if x <= y), default=None)
                if now is None or not near & out[now]: bad.append(y)
        if bad: yield Problem('ways_out', e['id'], min(bad), f'{name(e)} has no way out of town')


def dates_and_makers(R):
    """Nothing ends before it starts, and every record has a maker and a cause."""
    for e in R.all:
        bad = lambda text: Problem('dates_and_makers', e['id'], e['start'], f'{name(e)} {text}'); years = [e['start'], *(u for u, _ in e['was']), end(e)]
        if end(e) < e['start']: yield bad('ends before it starts')
        elif years != sorted(years): yield bad('changed its shape before it was there, or after it was gone')
        for k in ('maker', 'cause'):
            if not e.get(k): yield bad(f'has no {k}')


def links(R):
    """Whatever a record points back to exists and is older. `road` is not a pointer back but an address, rewritten when a street is replaced. So it has
    to exist, and to have stood at the same time."""
    age = lambda e: (e['start'], e['id'])                                      # of two made in one turn, the lower id came first
    for e in R.all:
        bad = lambda text: Problem('links', e['id'], e['start'], f'{name(e)} {text}')
        for how, i in [('replaces', i) for i in e.get('replaces') or []] + ([('stands on', e['plot'])] if 'plot' in e else []):
            if i not in R.by_id: yield bad(f'{how} record {i}, which is not there')
            elif age(R.by_id[i]) >= age(e): yield bad(f'{how} {name(R.by_id[i])}, which is not older')
        if 'road' in e:
            r = R.by_id.get(e['road'])
            if r is None or r['kind'] != 'road': yield bad(f'faces road {e["road"]}, which is not there')
            elif max(r['start'], e['start']) > min(end(r), end(e)): yield bad(f'faces {name(r)}, which stood at another time')


RULES = {f.__name__: f for f in (plots_apart, ways_out, gates_in_walls, dry_ground, ground_gone, heart_stands, dates_and_makers, links)}


def problems(R, rules=RULES): return [p for k in rules for p in RULES[k](R)]


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); web = os.path.join(root, 'web'); found = 0
    for path in sys.argv[1:] or sorted(os.path.join(web, f) for f in os.listdir(web) if f.endswith('.json')):
        got = problems(from_file(path)); found += len(got); print(f'{path}: {len(got) or "no"} problem' + 's' * (len(got) != 1))
        for p in got: print(f'  {p.rule:16} {p.year}  {p.text}')
    sys.exit(found > 0)
