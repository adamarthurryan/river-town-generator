"""The road network: the places outside and the trade routes that lead to them, and the tracks between those places. Lanes and streets come later."""
import numpy as np, networkx as nx
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import LineString


def smooth(p, s=2.2):
    p = np.asarray(p, float)
    if len(p) < 4: return p
    # resample to even spacing so smoothing acts the same everywhere
    l = LineString(p); n = max(3, int(l.length / 5))
    q = np.array([l.interpolate(i / n, True).coords[0] for i in range(n + 1)])
    k = 14                                            # reflect about ends to pin them
    pre = 2 * q[0] - q[1:k + 1][::-1]; post = 2 * q[-1] - q[-k - 1:-1][::-1]
    a = np.vstack([pre, q, post]); m = len(pre)
    a = gaussian_filter1d(a, s, axis=0)[m:m + len(q)]
    a[0], a[-1] = p[0], p[-1]
    return a


def destinations(land, rng, names):
    """Outside places sit on the map edge where the going is easiest, and out at sea. Each is reached by one `way` in (`Land.ways`)."""
    out = []; W, H = land.W, land.H
    edge = [(x, y) for x in (8, W - 8) for y in range(60, H - 40, 20)] + [(x, y) for y in (8, H - 8) for x in range(60, W - 40, 20)]
    edge = [e for e in edge if land.away[land.cell(*e)] > 47]
    far = list(rng.permutation(names['place']))
    for want in land.sides:
        c = [e for e in edge if land.side(*e) == want and all(np.hypot(e[0] - o['at'][0], e[1] - o['at'][1]) > 420 for o in out)]
        if not c: continue
        s = [land.height(*e) * .05 + rng.random() * 2 for e in c]
        e = c[int(np.argmin(s))]
        out.append(dict(at=e, name=far.pop(), weight=float(rng.uniform(.5, 1.6)), side=want, way='road'))
    if 'sea' in land.offers:
        ports = list(rng.permutation(names['sea']))
        for p in land.offing(rng): out.append(dict(at=p, name=ports.pop(), weight=float(rng.uniform(*land.weight)), side=1, way='sea'))
    return out


# ---- trade routes: places outside with a weight and a name of their own, which a context gives
SIDES = dict(north=(0, -1), east=(1, 0), south=(0, 1), west=(-1, 0))          # which way each side of the map lies
ROUTE = {'id', 'title', 'weight', 'side', 'names'}


def check(sc):
    """Stop on a route with a key that is missing, unknown or makes no sense."""
    num = lambda x: type(x) in (int, float); ids = set()
    for r in sc['routes']:
        name = f'route "{r.get("id", "?")}"'
        if odd := set(r) - ROUTE - {'part'}: raise ValueError(f'{name} has an unknown key "{sorted(odd)[0]}"; the keys are: {", ".join(sorted(ROUTE))}')
        if lost := ROUTE - set(r): raise ValueError(f'{name} has no {", ".join(sorted(lost))}')
        for k in ('id', 'title'):
            if not isinstance(r[k], str): raise ValueError(f'{name} needs a text for "{k}", not {r[k]!r}')
        if r['id'] in ids: raise ValueError(f'{name} is there twice')
        ids.add(r['id']); w = r['weight']
        if not (num(w) and w > 0 or isinstance(w, list) and len(w) == 2 and all(map(num, w)) and 0 < w[0] <= w[1]): raise ValueError(f'{name} needs a number above 0 for "weight", or a range, [least, most], not {w!r}')
        if r['side'] not in (*SIDES, 'any'): raise ValueError(f'{name} has an unknown "side", {r["side"]!r}; it can be: {", ".join(SIDES)}, any')
        if not isinstance(r['names'], list) or not r['names'] or not all(isinstance(n, str) for n in r['names']): raise ValueError(f'{name} needs a list of names for "names", not {r["names"]!r}')


def route(r, rng):
    """A route as it reaches one town: its weight, its names in the order the town would take them, and which way it leads. One for `any` side draws a way."""
    w = r['weight']; w = rng.uniform(*(w if isinstance(w, list) else (w, w))); a = rng.uniform(0, 2 * np.pi)
    return dict(id=r['id'], title=r['title'], weight=float(w), names=[str(n) for n in rng.permutation(r['names'])], any=r['side'] == 'any', way=SIDES.get(r['side'], (float(np.cos(a)), float(np.sin(a)))))


def lead(land, dests, routes):
    """The places outside, with the `route` that leads to each. Every route takes the free place on the map edge that lies furthest its way, in their order and those for `any` side last.
    Of places as far, it is the one nearest the middle of that side. Routes for which no place is left are not there. A place takes a name of its route that no other has."""
    out = [{k: v for k, v in d.items() if k != 'route'} for d in dests]; taken = []; mid = np.array([land.W, land.H]) / 2
    for r in sorted(routes, key=lambda r: r['any']):
        free = [d for d in out if d['way'] == 'road' and 'route' not in d]
        if not free: break
        def far(d): x, y = np.array(d['at']) - mid; a, b = r['way']; return a * x + b * y, -abs(a * y - b * x)
        d = max(free, key=far); d['route'] = r; taken.append(d)
    names = {d['name'] for d in out if 'route' not in d}
    for d in taken: d['name'] = next((n for n in d['route']['names'] if n not in names), d['route']['names'][0]); names.add(d['name'])
    return out


def tracks(land, dests, over=None):
    """Send traffic between every pair of places; worn ground attracts later travellers.
    Trade by sea comes ashore where the town starts, and goes on by land. Gives each track, its traffic, how much of that came by a way in other than road, {way: traffic},
    and the traffic of each pair of places by itself, {(i, j): traffic}, of which only the proportions count.
    With `over`, a map of how hard each cell is to cross, it gives the cells of each track and not a smooth line."""
    cost = (land.base_cost if over is None else over) + .5 * (land.wood > .6)
    G = nx.Graph(); used = np.zeros((land.NY, land.NX), bool)
    pairs = [(a['weight'] * b['weight'] * (1.6 if a['side'] != b['side'] or b['way'] != 'road' else .5), i, j)
             for i, a in enumerate(dests) for j, b in enumerate(dests) if i < j and a['way'] == 'road']
    def add(to, more):
        for k, w in more.items(): to[k] = to.get(k, 0) + w
    for w, i, j in sorted(pairs, reverse=True):
        by = {} if dests[j]['way'] == 'road' else {dests[j]['way']: w}; path, _ = land.route(dests[i]['at'], land.start if by else dests[j]['at'], np.where(used, cost * .3, cost))
        for a, b in zip(path, path[1:]):
            if G.has_edge(a, b): G[a][b]['w'] += w
            else: G.add_edge(a, b, w=w, by={}, pairs={})
            add(G[a][b]['by'], by); add(G[a][b]['pairs'], {(i, j): w})
        for c in path: used[c] = True
    for a in list(G):                                 # drop the long side of tiny triangles
        for b in list(G[a]) if a in G else []:
            if G.has_edge(a, b) and abs(a[0] - b[0]) + abs(a[1] - b[1]) == 2:
                for m in ((a[0], b[1]), (b[0], a[1])):
                    if G.has_edge(a, m) and G.has_edge(m, b):
                        for e in (G[a][m], G[m][b]):
                            e['w'] += G[a][b]['w']
                            for k in ('by', 'pairs'): add(e[k], G[a][b][k])
                        G.remove_edge(a, b); break
    chains, seen = [], set()
    for n in [n for n in G if G.degree(n) != 2]:
        for m in G[n]:
            if frozenset((n, m)) in seen: continue
            ch, ws, a, b = [n, m], [G[n][m]], n, m
            seen.add(frozenset((a, b)))
            while G.degree(b) == 2:
                c = [k for k in G[b] if k != a][0]
                seen.add(frozenset((b, c))); ws.append(G[b][c]); ch.append(c); a, b = b, c
            pairs = {}; mid = lambda xs: float(np.median(xs))
            for e in ws: add(pairs, e['pairs'])
            by = {k: x for k in dict.fromkeys(k for e in ws for k in e['by']) if (x := mid([e['by'].get(k, 0) for e in ws]))}
            chains.append((ch, mid([e['w'] for e in ws]), by, pairs))
    return [(ch if over is not None else smooth(land.xy(ch), 5), *more) for ch, *more in chains if len(ch) > 1]
