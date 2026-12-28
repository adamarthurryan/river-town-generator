"""Fields: the named quantities an agent can read about a place. The shape of each is here;
how much an agent cares is a weight in the scenario's [agents.<name>.needs].

A field takes the town and a table of places, and gives one number for each place. The table
maps a column name to an array: `front` and `c` (points on the street and in the plot), `road`
(record number), `slope`, `wet` and `taste`. A field uses only the columns it needs.

Agents can add fields of their own: whatever a compound or a trade `emits` is a field by that name."""
import numpy as np, shapely
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from . import land

FIELDS = {}
ONLY = {}                                 # fields that only some kinds of site have, and what they need


def field(f=None, *, only=None):
    if f is None: return lambda f: field(f, only=only)
    FIELDS[f.__name__] = f
    if only: ONLY[f.__name__] = only
    return f


def cells(T, xy):
    L = T.land; x, y = np.asarray(xy).T
    return np.clip((y // L.C).astype(int), 0, L.NY - 1), np.clip((x // L.C).astype(int), 0, L.NX - 1)

def walk(T, at):
    """Metres to the heart on foot, with rough ground counted as longer."""
    return T.far[cells(T, at['front'])]


@field
def nearness(T, at):
    """1 at the heart, fading with the walk; the fade is slower in a bigger town."""
    return np.exp(-walk(T, at) / (80 + 6 * np.sqrt(T.households)))

@field
def centrality(T, at):
    """1 at the heart, fading at the same rate in any town."""
    return np.exp(-walk(T, at) / 260)

@field
def distance(T, at):
    """The walk to the heart in hours, at 4.8 km an hour."""
    return walk(T, at) / 4800

@field
def traffic(T, at):
    """Flow on the road in front, on a log scale: the first passers-by matter most."""
    return np.log1p([T.f[i].get('flow', 1) for i in at['road']]) if 'new' not in at else np.zeros(len(at['c']))

@field
def privacy(T, at):
    """1 far down a dead end where only the people who live there pass; 0 on a street. Where nobody lays out dead ends it is 0 everywhere."""
    if not T.people.closed: return np.zeros(len(at['c']))
    if 'new' in at: return 1 - np.exp(-T.road_d[cells(T, at['c'])] / 15)
    return (1 - np.exp(-T.open_d[cells(T, at['front'])] / 15)) * np.exp(-np.array([T.f[i].get('flow', 0) for i in at['road']]) / 8)

@field
def steepness(T, at):
    """Slope beyond the 6% that costs a builder nothing."""
    return np.maximum(0, at['slope'] - .06)

@field
def flood(T, at):
    """0 on dry land, 1 if the street front or the house site floods, 2 if both do."""
    return at['wet']

@field
def water(T, at):
    """1 on the river bank or the shore, down to a third 40 m from it."""
    return np.exp(-T.land.to_water[cells(T, at['c'])] / 40)

@field(only='river')
def downstream(T, at):
    """How far down the river from the heart: 0 beside it, 1 from 200 m below, -1 from 200 m above."""
    s = T.land.river_s; return np.clip((s[cells(T, at['c'])] - s[T.land.cell(*T.heart)]) * T.land.flow / 200, -1, 1)

@field(only='sea')
def landing(T, at):
    """1 where ships come in now, fading to a third 90 m from it."""
    return np.exp(-np.hypot(*(np.asarray(at['c']) - T.landing).T) / 90)

@field(only='sea')
def exposed(T, at):
    """How far a high sea would reach: 1 on the lowest ground by the shore, 0 from 4.5 m up, and a third as much 60 m inland."""
    k = cells(T, at['c']); return np.exp(-T.land.to_water[k] / 60) * np.clip((4.5 - T.land.h[k]) / 3, 0, 1)

@field
def land_value(T, at):
    """What land costs: 0 for the town's average plot, 1 where it is dearer than about five in six, -1 where it is as much cheaper.
    What makes it dear or cheap is in the scenario's [land_value]."""
    return np.clip(sample(T, T.value, at['c']), -2, 2)

@field
def neighbours(T, at):
    """Plots within 26 m, counted up to 3."""
    n = np.zeros(len(at['c']), int)
    for x, y in T.centres: n += np.hypot(at['c'][:, 0] - x, at['c'][:, 1] - y) < 26
    return np.minimum(n, 3)

@field
def density(T, at):
    """Households within 100 m, as a share of the 50 that fill a quarter."""
    if not len(T.centres): return np.zeros(len(at['c']))
    return cKDTree(T.centres).query_ball_point(at['c'], 100, return_length=True) / 50

@field
def ring_street(T, at):
    """1 on the street that took the line of the wall: wide, level, and newly for sale."""
    return np.array([T.f[i]['ring'] for i in at['road']], float)

@field
def inside_wall(T, at):
    """1 inside a standing wall."""
    return shapely.contains_xy(T.enclosure, at['c']).astype(float) if T.walled else np.zeros(len(at['c']))

@field
def outside_wall(T, at):
    """1 outside a standing wall; 0 everywhere when there is none."""
    return 1 - inside_wall(T, at) if T.walled else np.zeros(len(at['c']))

@field
def taste(T, at):
    """0 to 1 at random, fixed for each place: whatever else people like about it."""
    return at['taste']


@field
def ruins(T, at):
    """Building stone to be had for the taking: 1 where much of it stands within some 60 m; 0 where no earlier people left any."""
    out = np.zeros(len(at['c']))
    for e in T.remains:
        if e['kind'] == 'ruin' and e['stock'] > 0: out += min(1, e['stock'] / 250) * np.exp(-np.hypot(*(at['c'] - e['geom'].centroid.coords[0]).T) / 60)
    return np.minimum(1, out)

@field
def old_street(T, at):
    """1 on a street that took the line of an older people's street, so that it is straight and has paving under it."""
    return np.array([bool(T.f[i].get('old')) for i in at['road']], float) if 'new' not in at else np.zeros(len(at['c']))

@field
def old_wall(T, at):
    """Inside a wall that nobody keeps up any more, the share of it that stands; 0 outside."""
    was = T.old_circuit()
    return shapely.contains_xy(was[0], at['c']) * was[2] if was and not T.walled else np.zeros(len(at['c']))


def emitted(T, name, at):
    """A field made by what agents have built: each source gives its strength on the spot, fading with
    straight-line distance (to about a third at its reach), and sources add up."""
    out = np.zeros(len(at['c']))
    for e, emits in T.emitters():
        s = emits.get(name)
        if s: out += s['strength'] * np.exp(-np.hypot(*(at['c'] - e['c']).T) / s['reach'])
    return out


def score(T, needs, places):
    """The weighted sum of the fields an agent needs, for a list of places (dicts with the columns above)."""
    return weigh(T, needs, columns(places)) if places else np.zeros(0)


GRID = 20              # metres between the points land is valued at, or the nearest whole number of map cells

def sample(T, v, xy):
    """A number for each point, read off a map on the land value grid."""
    k = max(1, round(GRID / T.land.C)); j = (np.asarray(xy) / T.land.C - k // 2 - .5) / k
    return map_coordinates(v, [j[:, 1], j[:, 0]], order=1, mode='nearest')

def ground(T):
    """Points all over the map, as places read from the nearest street: the shape of the grid, the part of the map it takes, and the table."""
    L = T.land; k = max(1, round(GRID / L.C)); s = slice(k // 2, None, k); r, q = (i[s, s].ravel() for i in T.nearest); street = (r, q)
    return L.XX[s, s].shape, (s, s), dict(c=np.c_[L.XX[s, s].ravel(), L.YY[s, s].ravel()], front=np.c_[L.XX[street], L.YY[street]], road=T.roadid[street],
                                          slope=L.sl[s, s].ravel(), wet=2. * L.flood[s, s].ravel(), taste=np.zeros(len(r)))


def behind(T, k):
    """Map cells with no street yet, as places on a dead end that would lead there from the nearest one."""
    L = T.land; k = tuple(np.asarray(k).T); street = tuple(i[k] for i in T.nearest)
    return dict(c=np.c_[L.XX[k], L.YY[k]], front=np.c_[L.XX[street], L.YY[street]], road=T.roadid[street], slope=L.sl[k], wet=2. * L.flood[k], taste=np.full(len(k[0]), .5), new=True)


def appraise(T):
    """Land value over the whole map: the weighted fields of [land_value] at each point, read from the nearest street and fading
    away from it, then smoothed, because a street shares its name. Measured against the plots people live on."""
    T.find_centres(); R = T.people.land_value; shape, part, at = ground(T)
    v = weigh(T, R['needs'], at) * np.exp(-np.maximum(0, T.road_d[part].ravel() - 40) / 60)
    v = gaussian_filter(v.reshape(shape), R['smooth'] / (max(1, round(GRID / T.land.C)) * T.land.C))
    here = sample(T, v, [p['c'] for p in T.plots.values() if not p['empty']] or [T.heart]); T.value = (v - here.mean()) / max(here.std(), .1)


def chart(T, name, lo, hi):
    """A field over the whole map as text: one character for each point of the land value grid, row by row from the north,
    from 0 at `lo` to z at `hi`."""
    v = weigh(T, {name: 1}, ground(T)[2])
    return ''.join('0123456789abcdefghijklmnopqrstuvwxyz'[i] for i in np.clip(np.round((v - lo) / (hi - lo) * 35), 0, 35).astype(int))


def columns(places):
    return {k: np.array([p[k] for p in places]) for k in ('front', 'c', 'road', 'slope', 'wet', 'taste')}


def weigh(T, needs, at):
    return sum((w * (FIELDS[k](T, at) if k in FIELDS else emitted(T, k, at)) for k, w in needs.items()), np.zeros(len(at['c'])))


def known(agents):
    """The names that can be read: the built-in fields and what agents emit."""
    return set(FIELDS) | {k for a in agents.values() for k in a.get('emits', {})}


VALUE, MAP = {'needs', 'smooth'}, {'field', 'title', 'range', 'low', 'high'}          # what [land_value] and each of [[maps]] hold


def check(sc):
    """Every need must name a field, built in or emitted by some agent."""
    agents = sc['agents']
    made = {k for a in agents.values() for k in a.get('emits', {})}
    if made & set(FIELDS): raise ValueError(f'an agent emits a built-in field: {", ".join(sorted(made & set(FIELDS)))}')
    def names(who, needs, allowed):
        for k, w in needs.items():
            land.needs(f'{who} needs the field "{k}"', ONLY.get(k), sc)
            if k not in allowed: raise ValueError(f'{who} needs an unknown field "{k}"; the fields are: {", ".join(sorted(allowed))}')
            if type(w) not in (int, float): raise ValueError(f'{who} needs a number as the weight of "{k}", not {w!r}')
    for name, a in agents.items():
        names(f'agent "{name}"', a['needs'], known(agents)); names(f'agent "{name}"', a.get('lean', {}), known(agents))
    v = sc.get('land_value', {})
    if set(v) != VALUE: raise ValueError(f'[land_value] must have "needs" and "smooth", and nothing else; it has: {", ".join(sorted(v)) or "nothing"}')
    for m in sc.get('maps', []):
        if set(m) != MAP: raise ValueError(f'[[maps]] entries hold field, title, range, low and high; one has: {", ".join(sorted(m))}')
        land.needs(f'[[maps]] shows the field "{m["field"]}"', ONLY.get(m['field']), sc)
        if m['field'] not in known(agents) - {'taste'}: raise ValueError(f'[[maps]] cannot show the field "{m["field"]}"')
        r = m['range']
        if not (isinstance(r, list) and len(r) == 2 and all(type(x) in (int, float) for x in r) and r[0] < r[1]): raise ValueError(f'[[maps]] needs two numbers, [least, most], for the range of "{m["field"]}", not {r!r}')
    names('[land_value]', v['needs'], known(agents) - {'land_value', 'taste'})
    if type(v['smooth']) not in (int, float) or v['smooth'] < 0: raise ValueError(f'[land_value] needs a number of metres for "smooth", not {v["smooth"]!r}')
