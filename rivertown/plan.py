"""Towns laid out in one act: verbs that draw a grid of streets on empty ground, and a wall round it."""
import numpy as np, networkx as nx, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from . import past, roads as R
from .events import GATES, WORTH, Impossible, mask_wall, raise_wall, verb
from .shapes import big, footprints


@verb(facts=('blocks', 'name'), optional=('clear', 'steepest', 'least', 'turn', 'centre', 'centre_title', 'centre_ground'), along='text', blocks='range', long='range', short='range', back='range', turn='number', clear='number',
      steepest='number', least='number', main='text', title='text', way='text', centre='buildings', centre_title='text', centre_ground='text')
def lay_grid(T, e, v, rng):
    """Streets at right angles, laid out all at once: `blocks` each way, `long` by `short` metres between the streets, starting `back` metres from the water. The
    `main` street runs from the crossing or the landing straight through, and a second crosses it in the middle; that crossing is the heart of the town.
    It is turned to run `along` the way in from the water ("water"), the busiest road ("road") or the slope ("slope"), give or take `turn` degrees, wherever most blocks have good
    ground: dry, and less steep than `steepest`. Blocks without it are left out, with the streets only they would need, and there is no plan if less than the share `least` is good.
    `clear` metres round it are kept free for a wall. The block beside the middle holds the public buildings of the `centre`. Facts: blocks (how many), name (of the town)"""
    L = T.land; good = (L.sl < v.get('steepest', .16)) & ~L.flood & ~L.water_mask & (L.away > 12); lo, hi = map(round, v['blocks']); best = None
    good[:9] = good[-9:] = False; good[:, :9] = good[:, -9:] = False
    a, b = rng.uniform(*v['long']), rng.uniform(*v['short']); a, b = (a, b) if rng.random() < .5 else (b, a); w = 2 * T.people.streets['setback']; pu, pv = a + w, b + w
    many = [(i, j) for i in range(lo, hi + 1) for j in range(lo, hi + 1)]; first = many[rng.integers(len(many))]
    for n1, n2 in sorted(many, key=lambda n: abs(n[0] * n[1] - first[0] * first[1])):
        for at, way in L.ways_in():
            base = np.arctan2(*way[::-1])
            if v['along'] != 'water':
                d = T.heart_dir if v['along'] == 'road' else np.array([k[L.cell(*(at + way * 150))] for k in np.gradient(L.h)[::-1]]); q = np.arctan2(d[1], d[0])
                base = min((q + k * np.pi / 2 for k in range(-4, 5)), key=lambda x: abs(x - base))
            for turn in np.radians(np.linspace(-1, 1, 9) * v.get('turn', 20)):
                e1 = np.array([np.cos(base + turn), np.sin(base + turn)]); e2 = np.array([-e1[1], e1[0]])
                for s0 in np.linspace(*v['back'], 4):
                    for m in {n2 // 2, (n2 + 1) // 2}:
                        s = (np.arange(6) + .5) / 6; U = s0 + pu * (np.arange(n1)[:, None] + s); V = pv * (np.arange(n2)[:, None] - m + s)
                        X = at + U[:, None, :, None, None] * e1 + V[None, :, None, :, None] * e2; i, j = (X[..., 1] // L.C).astype(int), (X[..., 0] // L.C).astype(int)
                        off = (i < 0) | (j < 0) | (i >= L.NY) | (j >= L.NX); share = (good[np.clip(i, 0, L.NY - 1), np.clip(j, 0, L.NX - 1)] & ~off).mean((2, 3))
                        worth = share.mean() - .004 * abs(np.degrees(turn)) - .0008 * s0
                        if best is None or worth > best[0]: best = (worth, share, at, e1, e2, s0, m, n1, n2)
        if best[1].mean() >= max(.8, v.get('least', .6)): break                  # the size drawn, or the nearest to it that the ground allows
    _, share, at, e1, e2, s0, m, n1, n2 = best; c = (n1 + 1) // 2; keep = share >= .6; node = lambda i, j: at + e1 * (s0 + pu * i) + e2 * pv * (j - m)
    if share.mean() < v.get('least', .6): raise Impossible('no ground for a plan')
    kept = lambda i, j: 0 <= i < n1 and 0 <= j < n2 and keep[i, j]
    G = nx.Graph()                                                                 # a stretch of street is laid if a block beside it is
    for i in range(n1 + 1):
        for j in range(n2 + 1):
            if i < n1 and (kept(i, j) or kept(i, j - 1)): G.add_edge((i, j), (i + 1, j))
            if j < n2 and (kept(i, j) or kept(i - 1, j)): G.add_edge((i, j), (i, j + 1))
    wet = L.water_poly.buffer(6); G.remove_edges_from([k for k in G.edges if LineString([node(*k[0]), node(*k[1])]).intersects(wet)])
    if (c, m) not in G: raise Impossible('no ground for the middle of a plan')
    G = G.subgraph(nx.node_connected_component(G, (c, m)))
    # ---- on the ground: streets first, then the ways that lead to them, then the middle
    T.heart, T.heart_dir, T.side = node(c, m), e1, L.side(*node(c, m)); T.lane_tabu[:] = 1
    def street(p, q, main):
        for r in T.add_road(LineString([p, q]), e['maker'], v['way'], planned=True, title=v['main'] if main else v['title']): r['grade'] = [[T.t, 3 if main else 1]]
    for p, q in sorted(tuple(sorted(k)) for k in G.edges): street(node(*p), node(*q), p[1] == q[1] == m or p[0] == q[0] == c)
    if (0, m) in G and s0 > 8: street(at, node(0, m), True)
    for p, d in ((max((k for k in G if k[1] == m), default=None), e1), (min((k for k in G if k[0] == c), default=None), -e2), (max((k for k in G if k[0] == c), default=None), e2)):
        q = p and node(*p) + d * 34                                               # the main streets run on a little way, for gates
        if p and not LineString([node(*p), q]).intersects(wet) and L.sl[L.cell(*q)] < .3 and 20 < q[0] < L.W - 20 and 20 < q[1] < L.H - 20: street(node(*p), q, True)
    box = lambda i, j, by: Polygon([node(i, j) + e1 * by + e2 * by, node(i + 1, j) - e1 * by + e2 * by, node(i + 1, j + 1) - e1 * by - e2 * by, node(i, j + 1) + e1 * by - e2 * by])
    T.plan = dict(area=unary_union([box(i, j, 0) for i in range(n1) for j in range(n2) if keep[i, j]]), angle=float(np.arctan2(e1[1], e1[0])))
    past.wear(T, 'The way to the new town'); T.heart_road = min(T.roads, key=lambda r: r['geom'].distance(Point(T.heart)))
    if 'centre' in v:
        i, j = max(((i, j) for i in (c - 1, c) for j in (m - 1, m) if kept(i, j)), key=lambda k: share[k] + .01 * (k[0] == c), default=(None, None))
        if i is not None:
            g = box(i, j, T.people.streets['setback']); at = np.array(g.centroid.coords[0]); title = v.get('centre_title', 'Public buildings'); road = min(T.roads, key=lambda r: r['geom'].distance(Point(at)))['id']
            f = T.add('compound', g, e['maker'], e['cause'], title=title, agent=title.lower(), road=road, replaces=[], c=at, emits={}, roles=(), margin=1, ground=v.get('centre_ground', 'paved'))
            for B, q in zip(v['centre'], footprints(v['centre'], np.degrees(np.arctan2(e1[1], e1[0])), at)):
                T.add('building', q.intersection(g.buffer(-.5)), e['maker'], e['cause'], plot=f['id'], material=B['material'], use=B['use'], floors=B.get('floors', 1), replaces=[])
            T.compounds.append(f); T.yards |= shapely.contains_xy(g.buffer(1), L.XX, L.YY)
    if v.get('clear'): edge = T.plan['area'].buffer(T.people.streets['setback'], join_style='mitre'); T.nobuild = edge.buffer(v['clear'], join_style='mitre').difference(edge)
    T.survey(); return dict(blocks=int(keep.sum()), name=T.name)


@verb(facts=('gates', 'inside'), words=GATES, stands=('plot_outside',), settings=WORTH, out='number', title='text', material='material', why='text')
def wall_grid(T, e, v, rng):
    """A wall `out` metres outside the edge of a planned town, of a `material`, with gates only where the main streets go out. Facts: gates, inside (%)"""
    L = T.land
    if T.walled: raise Impossible('a wall stands already')
    if not getattr(T, 'plan', None): raise Impossible('there is no plan')
    out = v['out'] + T.people.streets['setback']; g = T.plan['area'].buffer(60, join_style='mitre').buffer(out - 60, join_style='mitre')
    g = big(Polygon(big(g).exterior).difference(L.water_poly.buffer(12)))
    if g is None: raise Impossible('no ground for a wall')
    area = Polygon(g.exterior).simplify(3); line = LineString(area.exterior.coords)
    if not shapely.box(8, 8, L.W - 8, L.H - 8).contains(area): raise Impossible('the wall would run off the map')
    if any(c['geom'].distance(line) < 5 for c in T.compounds): raise Impossible('the wall would cut through a yard')
    if sum(r['geom'].crosses(line) for r in T.roads if r.get('planned')) < 2: raise Impossible('fewer than two gates')
    mask_wall(T, line); past.wear(T, 'The way to the nearest gate', shut=T.wallmask); T.join_roads(); T.survey(); T.traffic(); raise_wall(T, e, v, area, line)
    return dict(gates=sum(g['kind'] == 'gate' for g in T.gates), inside=round(100 * (1 - T.outside())))
