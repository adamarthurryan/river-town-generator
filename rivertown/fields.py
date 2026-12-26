"""Fields: the named quantities an agent can read about a place. The shape of each is here;
how much an agent cares is a weight in the scenario's [agents.<name>.needs].

A field takes the town and a table of places, and gives one number for each place. The table
maps a column name to an array: `front` and `c` (points on the street and in the plot), `road`
(record number), `slope`, `wet` and `taste`. A field uses only the columns it needs.

Agents can add fields of their own: whatever a compound `emits` is a field by that name."""
import numpy as np, shapely

FIELDS = {}


def field(f): FIELDS[f.__name__] = f; return f


def walk(T, at):
    """Metres to the heart on foot, with rough ground counted as longer."""
    L = T.land; x, y = np.asarray(at['front']).T
    return T.far[np.clip((y // L.C).astype(int), 0, L.NY - 1), np.clip((x // L.C).astype(int), 0, L.NX - 1)]


@field
def nearness(T, at):
    """1 at the heart, fading with the walk; the fade is slower in a bigger town."""
    return np.exp(-walk(T, at) / (80 + 6 * np.sqrt(T.households)))

@field
def wealth(T, at):
    """1 at the heart, fading at the same rate in any town: stands in for where the money is."""
    return np.exp(-walk(T, at) / 260)

@field
def distance(T, at):
    """The walk to the heart in hours, at 4.8 km an hour."""
    return walk(T, at) / 4800

@field
def traffic(T, at):
    """Flow on the road in front, on a log scale: the first passers-by matter most."""
    return np.log1p([T.f[i].get('flow', 1) for i in at['road']])

@field
def steepness(T, at):
    """Slope beyond the 6% that costs a builder nothing."""
    return np.maximum(0, at['slope'] - .06)

@field
def flood(T, at):
    """0 on dry land, 1 if the street front or the house site floods, 2 if both do."""
    return at['wet']

@field
def neighbours(T, at):
    """Plots within 26 m, counted up to 3."""
    n = np.zeros(len(at['c']), int)
    for x, y in T.centres: n += np.hypot(at['c'][:, 0] - x, at['c'][:, 1] - y) < 26
    return np.minimum(n, 3)

@field
def density(T, at):
    """Households within 100 m, as a share of the 50 that fill a quarter."""
    n = np.zeros(len(at['c']))
    for x, y in T.centres: n += np.hypot(at['c'][:, 0] - x, at['c'][:, 1] - y) < 100
    return n / 50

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


def emitted(T, name, at):
    """A field made by what agents have built: each source gives its strength on the spot, fading with
    straight-line distance (to about a third at its reach), and sources add up."""
    out = np.zeros(len(at['c']))
    for e in T.emitters:
        s = e['emits'].get(name)
        if s and e['end'] is None: out += s['strength'] * np.exp(-np.hypot(*(at['c'] - e['c']).T) / s['reach'])
    return out


def score(T, needs, places):
    """The weighted sum of the fields an agent needs, for a list of places (dicts with the columns above)."""
    if not places: return np.zeros(0)
    at = {k: np.array([p[k] for p in places]) for k in ('front', 'c', 'road', 'slope', 'wet', 'taste')}
    return sum(w * (FIELDS[k](T, at) if k in FIELDS else emitted(T, k, at)) for k, w in needs.items())


def known(agents):
    """The names that can be read: the built-in fields and what agents emit."""
    return set(FIELDS) | {k for a in agents.values() for k in a.get('emits', {})}


def check(agents):
    """Every need must name a field, built in or emitted by some agent."""
    made = {k for a in agents.values() for k in a.get('emits', {})}
    if made & set(FIELDS): raise ValueError(f'an agent emits a built-in field: {", ".join(sorted(made & set(FIELDS)))}')
    for name, a in agents.items():
        for k in a['needs']:
            if k not in known(agents): raise ValueError(f'agent "{name}" needs an unknown field "{k}"; the fields are: {", ".join(sorted(known(agents)))}')
