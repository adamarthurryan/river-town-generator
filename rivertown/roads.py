"""The road network: tracks between outside places first, then lanes and a ring street."""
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
    """Outside places sit on the map edge where the going is easiest."""
    out = []; W, H = land.W, land.H
    edge = [(x, y) for x in (8, W - 8) for y in range(60, H - 40, 20)] + [(x, y) for y in (8, H - 8) for x in range(60, W - 40, 20)]
    edge = [e for e in edge if land.river_d[land.cell(*e)] > 70]
    side = lambda e: land.bank(*e)
    names = list(rng.permutation(names))
    for want in (1, -1, 1, -1, 1, -1):
        c = [e for e in edge if side(e) == want and all(np.hypot(e[0] - o['at'][0], e[1] - o['at'][1]) > 420 for o in out)]
        if not c: continue
        s = [land.height(*e) * .05 + rng.random() * 2 for e in c]
        e = c[int(np.argmin(s))]
        out.append(dict(at=e, name=names.pop(), weight=float(rng.uniform(.5, 1.6)), bank=want))
    return out


def tracks(land, dests):
    """Send traffic between every pair of places; worn ground attracts later travellers."""
    cost = land.base_cost.copy() + .5 * (land.wood > .6)
    G = nx.Graph(); used = np.zeros((land.NY, land.NX), bool)
    pairs = [(a['weight'] * b['weight'] * (1.6 if a['bank'] != b['bank'] else .5), i, j)
             for i, a in enumerate(dests) for j, b in enumerate(dests) if i < j]
    for w, i, j in sorted(pairs, reverse=True):
        path, _ = land.route(dests[i]['at'], dests[j]['at'], np.where(used, cost * .3, cost))
        for a, b in zip(path, path[1:]):
            if G.has_edge(a, b): G[a][b]['w'] += w
            else: G.add_edge(a, b, w=w)
        for c in path: used[c] = True
    for a in list(G):                                 # drop the long side of tiny triangles
        for b in list(G[a]) if a in G else []:
            if G.has_edge(a, b) and abs(a[0] - b[0]) + abs(a[1] - b[1]) == 2:
                for m in ((a[0], b[1]), (b[0], a[1])):
                    if G.has_edge(a, m) and G.has_edge(m, b):
                        w = G[a][b]['w']; G[a][m]['w'] += w; G[m][b]['w'] += w; G.remove_edge(a, b); break
    chains, seen = [], set()
    for n in [n for n in G if G.degree(n) != 2]:
        for m in G[n]:
            if frozenset((n, m)) in seen: continue
            ch, ws, a, b = [n, m], [G[n][m]['w']], n, m
            seen.add(frozenset((a, b)))
            while G.degree(b) == 2:
                c = [k for k in G[b] if k != a][0]
                seen.add(frozenset((b, c))); ws.append(G[b][c]['w']); ch.append(c); a, b = b, c
            chains.append((ch, float(np.median(ws))))
    return [(smooth(land.xy(ch), 5), w) for ch, w in chains if len(ch) > 1]
