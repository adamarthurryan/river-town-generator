"""The fast maps. Households, a ruler and accident redraw roads, plots and buildings.
Nothing is ever erased: a feature gets an end date, and its successor points back to it."""
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point, MultiPolygon
from shapely.ops import unary_union, substring, nearest_points
from skimage.graph import MCP_Geometric
from scipy.ndimage import distance_transform_edt
from skimage.draw import polygon as fillpoly
from .land import Land
from . import roads as R, scenario


def big(g):
    """Largest polygon in whatever a geometry operation returned."""
    if g is None or g.is_empty: return None
    if not g.is_valid: g = g.buffer(0)
    ps = [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and not p.is_empty]
    return max(ps, key=lambda p: p.area) if ps else None


class Reject(Exception): pass


class Frame:
    """The street edge a plot hangs from: two front corners and two back corners."""
    def __init__(s, a, b, c, d): s.a, s.b, s.c, s.d = map(np.asarray, (a, b, c, d))   # front a-b, back d-c
    width = property(lambda s: float(np.hypot(*(s.b - s.a))))
    depth = property(lambda s: float(np.hypot(*((s.c + s.d) / 2 - (s.a + s.b) / 2))))
    def at(s, u, v):
        f, k = s.a + (s.b - s.a) * u, s.d + (s.c - s.d) * u
        return f + (k - f) * v
    def box(s, u0, u1, v0, v1):
        g = Polygon([s.at(u0, v0), s.at(u1, v0), s.at(u1, v1), s.at(u0, v1)])
        return g if g.is_valid else g.buffer(0)
    def sub(s, u0, u1): return Frame(s.at(u0, 0), s.at(u1, 0), s.at(u1, 1), s.at(u0, 1))


class Town:
    def __init__(self, seed, river_shift=0, sc=None, tilt=None):
        sc = sc or scenario.load(); self.sc = sc
        self.seed, self.names, self.time = seed, sc['names'], sc['time']
        self.rng = np.random.default_rng([seed, 5])
        m = sc['map']; self.land = Land(seed, river_shift, (m['width'], m['height'], m['cell']), sc['rock'], tilt)
        r = np.random.default_rng([seed, 3])
        self.name = str(r.choice(self.names['town_a'])) + str(r.choice(self.names['town_b']))
        self.f, self.log, self.done = [], [], {}
        self.t = self.time['start']
        self.dests = R.destinations(self.land, r, self.names['place'])
        self.plots, self.roads, self.slots = {}, [], []
        self.market = self.hall = self.wall = self.enclosure = self.gates = None
        self.wall_band = None; self.wall_line = None; self.nobuild = None
        for line, w in R.tracks(self.land, self.dests):
            self.add_road(LineString(line), 'travellers', 'The easiest way between places further off', w)
        self.pick_heart()

    # ---- the record
    def add(self, kind, geom, maker, cause, **kw):
        e = dict(id=len(self.f), kind=kind, start=self.t, end=None, maker=maker, cause=cause, geom=geom, **kw)
        self.f.append(e); return e
    def close(self, e, why):
        if e['end'] is None: e['end'], e['why'] = self.t, why

    # ---- roads
    def add_road(self, line, maker, cause, through=0., kind='road'):
        n = max(1, round(line.length / 110)); made = []
        for i in range(n):
            g = substring(line, i / n, (i + 1) / n, normalized=True)
            if g.length < 3: continue
            e = self.add('road', g, maker, cause, through=through, grade=[[self.t, 0]], ring=kind == 'ring')
            e['cells'] = np.array([self.land.cell(*g.interpolate(s).coords[0]) for s in np.arange(0, g.length + 1, 3)])
            self.roads.append(e); made.append(e); self.make_slots(e)
        self.road_union = unary_union([r['geom'] for r in self.roads])
        self.stale = True
        return made

    def make_slots(self, road, g=None, back=4.2, sides=(1, -1)):
        g = g or road['geom']; L = g.length
        P = lambda s: np.array(g.interpolate(np.clip(s, 0, L)).coords[0])
        def nrm(s):
            t = P(s + 5) - P(s - 5); t /= max(np.hypot(*t), 1e-6); return np.array([-t[1], t[0]])
        W, H = self.land.W, self.land.H; lo, hi = self.sc['plots']['width']
        for sd in sides:
            s = self.rng.uniform(0, 3); k = 0; depth = self.rng.uniform(*self.sc['plots']['depth'])
            while True:
                w = self.rng.uniform(lo, hi)
                if s + w > L: break
                a, b = P(s) + sd * nrm(s) * back, P(s + w) + sd * nrm(s + w) * back
                d = depth + self.rng.uniform(-1.5, 1.5)
                fr = Frame(a, b, b + sd * nrm(s + w) * d, a + sd * nrm(s) * d)
                q = fr.box(0, 1, 0, 1)
                if q.geom_type == 'Polygon' and len(q.exterior.coords) == 5 and q.area > 90:
                    c = fr.at(.5, .4)
                    if 6 < c[0] < W - 6 and 6 < c[1] < H - 6:
                        self.slots.append(dict(fr=fr, q=q, road=road['id'], c=c, side=sd, front=fr.at(.5, 0),
                                               j=self.rng.random(), slope=self.land.slope(*c), wet=self.land.wet(*c) + self.land.wet(*fr.at(.5, .1)),
                                               h=self.land.height(*c), used=False, bad=-99))
                s += w; k += 1
                if self.rng.random() < .12: s += self.rng.uniform(2.5, 5); depth = self.rng.uniform(*self.sc['plots']['depth'])

    def pick_heart(self):
        """The busiest dry ground close to the crossing."""
        best = None
        for r in self.roads:
            for s in np.arange(5, r['geom'].length, 10):
                p = np.array(r['geom'].interpolate(s).coords[0]); d = np.hypot(*(p - self.land.ford))
                if d > 260 or self.land.river_d[self.land.cell(*p)] < 45: continue
                v = r['through'] * .35 - 14 * self.land.slope(*p) - 2.2 * self.land.wet(*p) - d / 90
                v += 1.2 * (np.hypot(*(p - self.land.bluff)) < 260)
                if best is None or v > best[0]: best = (v, p, r, s)
        if best is None: raise Reject('no dry ground by the crossing')
        _, self.heart, self.heart_road, s = best
        g = self.heart_road['geom']; a, b = g.interpolate(max(0, s - 6)), g.interpolate(s + 6)
        self.heart_dir = np.array([b.x - a.x, b.y - a.y]); self.heart_dir /= np.hypot(*self.heart_dir)
        self.bank = self.land.bank(*self.heart)

    # ---- flows: how far is everything, on foot, from the heart
    def survey(self):
        c = self.land.base_cost * 5 + 4; L = self.land
        self.roadmask = np.zeros((L.NY, L.NX), bool)
        for p in self.plots.values():
            rr, cc = p['ras']; c[rr, cc] += 25
        if self.wall and self.wall['end'] is None: c[self.wallmask] = 4000
        for r in self.roads:
            k = r['cells']; c[k[:, 0], k[:, 1]] = 1; self.roadmask[k[:, 0], k[:, 1]] = True
        self.travel = c
        self.mcp = MCP_Geometric(c, fully_connected=True)
        self.far, _ = self.mcp.find_costs([self.land.cell(*self.heart)])
        self.far = self.far * L.C
        d, (ri, ci) = distance_transform_edt(~self.roadmask, return_indices=True)
        self.road_d = d * L.C; self.road_far = self.far[ri, ci]
        self.stale = False

    def traffic(self):
        """Every household walks to the heart; busy ways are widened and paved."""
        n = np.zeros((self.land.NY, self.land.NX)); u = 1 + (self.t - 1000) / 350
        for p in self.plots.values():
            for r, c in self.mcp.traceback(self.land.cell(*p['front'])): n[r, c] += 1
        for r in self.roads:
            if r['end'] is not None: continue
            k = r['cells']; v = float(np.median(n[k[:, 0], k[:, 1]])) * .22 + r['through'] * u * self.sc['traffic']['through_weight']
            r['flow'] = v; r['walkers'] = float(np.max(n[k[:, 0], k[:, 1]]))
            if self.t % 50 == 0: r.setdefault('hist', []).append([self.t, round(v, 1)])
            g = int(v > 5) + int(v > 14) + int(v > 30)
            if g > r['grade'][-1][1]: r['grade'].append([self.t, g])

    def abandon(self):
        """Lanes nobody settled go back under the plough."""
        used = {p['road'] for p in self.plots.values()}
        for r in list(self.roads):
            if r['through'] or r['ring'] or r['id'] in used or self.t - r['start'] < 55 or r.get('walkers', 0) > 0 or 'hall' in r['cause']: continue
            self.close(r, 'Nobody built here, and it went back to field'); self.roads.remove(r); self.stale = True
        if self.stale: self.road_union = unary_union([r['geom'] for r in self.roads])

    # ---- households
    def score(self, s):
        c = self.land.cell(*s['front']); r = self.f[s['road']]
        far = self.far[c]; reach = 80 + 6 * np.sqrt(len(self.plots))
        v = 3.2 * np.exp(-far / reach) - far / 480 + .4 * np.log1p(r.get('flow', 1)) - 9 * max(0, s['slope'] - .06) - 1.1 * s['wet'] + .5 * s['j']
        if r['ring']: v += 1.6                       # wide, level, and newly for sale
        if self.plots:
            d = np.hypot(*(self.centres - s['c']).T); near = (d < 26).sum(); v += .22 * min(near, 3)
        if self.enclosure is not None and self.wall['end'] is None: v += .45 if self.enclosure.contains(Point(s['c'])) else -.25
        return v

    def settle(self, want, low=.95):
        self.centres = np.array([p['c'] for p in self.plots.values()]) if self.plots else np.zeros((0, 2))
        free = [s for s in self.slots if not s['used'] and s['bad'] < self.t - 40 and self.f[s['road']]['end'] is None]
        sc = np.array([self.score(s) for s in free]); placed = 0
        for i in np.argsort(-sc):
            if placed >= want or sc[i] < low: break
            if self.claim(free[i]): placed += 1
        return placed

    def blocked(self, q, skip=()):
        near = [p['geom'] for k, p in self.plots.items() if k not in skip and abs(p['c'][0] - q.centroid.x) < 75 and abs(p['c'][1] - q.centroid.y) < 75]
        b = [g for g in near if g.intersects(q)]
        b.append(self.land.river_poly.buffer(5) if self.land.river_d[self.land.cell(q.centroid.x, q.centroid.y)] < 90 else None)
        b.append(self.road_union.intersection(q.buffer(6)).buffer(3.6))
        if self.market: b.append(self.market['geom'].buffer(.5))
        if self.hall: b.append(self.hall['geom'].buffer(3))
        if self.nobuild is not None: b.append(self.nobuild)
        return unary_union([x for x in b if x is not None])

    def claim(self, s, maker='household', cause=None, replaces=()):
        q = s['q']; g = big(q.difference(self.blocked(q)))
        fr = s['fr']
        if g is None or g.area < max(90, .5 * q.area) or not g.buffer(.3).contains(LineString([fr.at(.15, .04), fr.at(.85, .04), fr.at(.5, .28)])):
            s['bad'] = self.t; return False
        s['used'] = True
        r = self.f[s['road']]
        if cause is None:
            out = self.enclosure is not None and self.wall['end'] is None and not self.enclosure.contains(Point(s['c']))
            cause = ('Cheap ground along the road outside the gate' if out else 'Frontage on the ring street, where the wall and ditch had been' if r['ring']
                     else 'Frontage on a busy street' if r.get('flow', 0) > 10 else 'Room on a quieter lane, close to the market' if self.market else 'A dry spot near the crossing')
        p = self.plot(g, fr, s['road'], maker, cause, replaces)
        self.centres = np.vstack([self.centres, p['c']])
        return True

    def plot(self, g, fr, road, maker, cause, replaces=()):
        p = self.add('plot', g, maker, cause, road=road, replaces=list(replaces))
        p.update(fr=fr, c=np.array(g.centroid.coords[0]), front=fr.at(.5, 0), house=None, rear=None)
        x, y = g.exterior.xy; C = self.land.C; p['ras'] = fillpoly(np.array(y) / C - .5, np.array(x) / C - .5, (self.land.NY, self.land.NX))
        self.plots[p['id']] = p; self.build(p); return p

    def supply(self, m, x, y):
        """How easily a material is had at a place, 0 to 1: the best source after the haul, or what is brought in from outside."""
        if 'rock' not in m: return 1.
        return max([m['imported']] + [q * np.exp(-haul / m['carry']) for q, haul in self.land.sources(m['rock'], x, y)])

    def material(self, at, near, burnt=False):
        """Each material pulls with its supply here, how established it is by now, and nearness to the
        centre (which stands in for wealth). The pulls are shares, so no material ever takes everything."""
        M = self.sc['materials']; pull = []
        for m in M.values():
            known = np.clip((self.t - m['from']) / (m['full'] - m['from']), 0, 1) if 'from' in m else 1
            pull.append(m['pull'] * known * self.supply(m, *at) * (1 + m.get('centre', 0) * near) * (m.get('after_fire', 1) if burnt else 1))
        return list(M)[int(np.searchsorted(np.cumsum(pull), self.rng.random() * sum(pull), 'right'))]      # one draw, always

    def build(self, p, cause=None, old=None):
        """A house on the street front, in whatever the household can get and afford."""
        fr, rng = p['fr'], self.rng
        near = np.exp(-self.far[self.land.cell(*p['front'])] / 260)
        mat = self.material(p['front'], near, bool(cause) and 'fire' in cause)
        d = min(rng.uniform(8, 13.5) / fr.depth, .5); v = 0 if near > .25 else rng.uniform(0, .1)
        i = min(.09, .5 / fr.width) if near > .3 else .11
        g = big(fr.box(i, 1 - i, v, v + d).intersection(p['geom'].buffer(-.25)))
        if g is None or g.area < 22: return
        h = self.add('building', g, 'household', cause or 'A house for a new household', plot=p['id'], material=mat,
                     use='house', floors=int(1 + (rng.random() < near + .1) + (rng.random() < near * .7 and self.t > 1250)), replaces=[old] if old else [])
        h['life'] = rng.uniform(*self.sc['materials'][mat]['life']); p['house'] = h; p['hv'] = v + d
        return h

    def age(self):
        """Houses wear out; back yards fill in; plots merge and split."""
        rng = self.rng; press = len(self.plots) / self.sc['growth']['max_houses']
        for k, p in list(self.plots.items()):
            if k not in self.plots: continue
            h = p['house']
            if h is None: self.build(p); continue
            if self.t - h['start'] > h['life']:
                self.close(h, 'Worn out and pulled down')
                near = self.far[self.land.cell(*p['front'])] < 330
                if p['rear']: self.close(p['rear'], 'Cleared with the old house'); p['rear'] = None
                if near and p['fr'].width > 10.4 and rng.random() < .3 * press: self.split(p, h); continue
                if self.t > 1330 and rng.random() < .22 and self.merge(p, h): continue
                self.build(p, 'Rebuilt on the same plot', h['id'])
            elif p['rear'] is None and self.t - p['start'] > 50 and rng.random() < .05 * press * (2 if self.far[self.land.cell(*p['front'])] < 220 else .6):
                fr = p['fr']; u = rng.choice([0, 1]); a, b = (.06, rng.uniform(.4, .6)) if u else (rng.uniform(.4, .6), .94)
                v = p['hv'] + rng.uniform(0, .06); g = big(fr.box(a, b, v, min(.94, v + rng.uniform(.2, .42))).intersection(p['geom'].buffer(-.3)))
                if g and g.area > 14:
                    p['rear'] = self.add('building', g, 'household', 'The yard is built over as the town fills', plot=p['id'], material='timber', use='workshop or store', floors=1, replaces=[])

    def split(self, p, h):
        fr = p['fr']; del self.plots[p['id']]; self.close(p, 'Split in two as rents rose'); n = 0
        for u0, u1 in ((0, .5), (.5, 1)):
            f = fr.sub(u0, u1); g = big(p['geom'].intersection(f.box(-.02 if u0 == 0 else 0, 1 if u0 == 0 else 1.02, -.05, 1.1)))
            if g and g.area > 60: self.plot(g, f, p['road'], 'household', 'Half of an older, wider plot', [p['id']]); n += 1

    def merge(self, p, h, cause='Two plots bought up and joined'):
        fr = p['fr']
        for k, o in self.plots.items():
            if k == p['id'] or o['road'] != p['road'] or o['house'] is None: continue
            of = o['fr']
            for x, y in ((fr, of), (of, fr)):
                if np.hypot(*(x.b - y.a)) < .6 and x.width + y.width < 24:
                    f = Frame(x.a, y.b, y.c, x.d); g = big(unary_union([p['geom'].buffer(.15), o['geom'].buffer(.15)]).buffer(-.15))
                    if g is None or g.area < .93 * (p['geom'].area + o['geom'].area): return False
                    for z in (p, o):
                        for b in (z['house'], z['rear']):
                            if b: self.close(b, 'Pulled down when the plots were joined')
                        self.close(z, 'Joined to its neighbour'); 
                    del self.plots[p['id']]; del self.plots[k]
                    self.plot(g, f, p['road'], 'household', cause, [p['id'], k]); return True
        return False

    def clear(self, area, why, keep=.62):
        """Someone stronger needs the ground: trim plots, or remove them."""
        for k, p in list(self.plots.items()):
            if not p['geom'].intersects(area): continue
            g = big(p['geom'].difference(area)); hit = p['house'] and p['house']['geom'].intersection(area).area > 4
            for b in ('house', 'rear'):
                if p[b] and (g is None or hit or g.area < keep * p['geom'].area or p[b]['geom'].intersects(area)): self.close(p[b], why); p[b] = None if b == 'rear' else p[b]
            if g is None or hit or g.area < keep * p['geom'].area: self.close(p, why); del self.plots[k]
            else: p.setdefault('was', []).append([p['start'] if not p.get('was') else p['was'][-1][2], p['geom'], self.t]); p['geom'] = g

    # ---- lanes: cut into the deepest land that has no way in
    def lane(self):
        reach = 85 + 6.5 * np.sqrt(len(self.plots)); L = self.land
        v = np.minimum(self.road_d, 80) * np.exp(-self.road_far / reach) * (self.road_d > 44) * (L.sl < .2) * ~L.flood * (L.river_d > 55)
        v = v * (self.road_far < 2.1 * reach)
        if self.enclosure is not None and self.wall['end'] is None: v = v * np.where(self.inside, 1.7, .8)
        if self.hall: v = v * self.offhall
        v = v * self.lane_tabu
        if v.max() < 9: return False
        r, c = np.unravel_index(int(np.argmax(v)), v.shape); p = ((c + .5) * L.C, (r + .5) * L.C)
        cost = L.base_cost.copy()
        for q in self.plots.values(): cost[q['ras']] += 3
        if self.hall: cost[~self.offhall.astype(bool)] = 300
        if self.wall and self.wall['end'] is None: cost[self.wallmask] = 4000
        m = MCP_Geometric(cost, fully_connected=True); d, _ = m.find_costs([(r, c)])
        k = np.argwhere(self.roadmask); dd = d[k[:, 0], k[:, 1]]; vec = (k - [r, c]) / np.maximum(1, np.hypot(*(k - [r, c]).T))[:, None]
        i = int(np.argmin(dd)); away = vec @ vec[i] < -.35
        ends = [i]
        if away.any():
            j = int(np.where(away)[0][np.argmin(dd[away])])
            if dd[j] < 60: ends.append(j)
        self.lane_tabu[np.hypot(L.XX - p[0], L.YY - p[1]) < 28] = 0
        if dd[i] > 60: return False
        half = [self.trim(m.traceback(tuple(k[e]))) for e in ends]
        pts = half[0][::-1] + (half[1][1:] if len(half) > 1 else [])
        a = R.smooth(pts, 4); line = LineString(a)
        if line.length < 35: return False
        self.clear(line.buffer(3.4), 'A new lane was cut through')
        self.add_road(line, 'household' if len(self.plots) < 60 else 'ruler' if self.rng.random() < .25 else 'households together',
                      'A way in to unbuilt land behind the streets')
        return True

    def trim(self, cells):
        C = self.land.C; out = [((c + .5) * C, (r + .5) * C) for r, c in cells]
        q = nearest_points(self.road_union, Point(out[-1]))[0]
        return [o for o in out if np.hypot(o[0] - q.x, o[1] - q.y) > 6] + [(q.x, q.y)]

    # ---- events
    def outside(self):
        return sum(not self.enclosure.contains(Point(p['c'])) for p in self.plots.values()) / max(1, len(self.plots))

    def events(self):
        for e in self.lib:
            if e['id'] in self.done or self.t < e['earliest'] or len(self.plots) < e['needs']['houses']: continue
            if e.get('after') and self.t < self.done.get(e['after'], 9999) + 60: continue
            if self.rng.random() > .4: continue
            self.done[e['id']] = self.t; note = getattr(self, 'do_' + e['id'])(e)
            self.log.append(dict(year=self.t, title=e['title'], note=note, id=e['id'])); return

    def do_hall(self, e):
        L = self.land; W, H = L.W, L.H; best = None
        for i in range(500):
            a, r = self.rng.uniform(0, 2 * np.pi), self.rng.uniform(85, 220); p = self.heart + r * np.array([np.cos(a), np.sin(a)])
            if not (70 < p[0] < W - 70 and 70 < p[1] < H - 70) or L.bank(*p) != self.bank or L.river_d[L.cell(*p)] < 60: continue
            if self.road_union.distance(Point(p)) < 42: continue
            v = L.height(*p) - 25 * L.slope(*p) - r / 14
            if best is None or v > best[0]: best = (v, p)
        if best is None: raise Reject('nowhere for a hall')
        p = best[1]; a0 = self.rng.uniform(0, 1.5)
        ring = Polygon([p + self.rng.uniform(29, 36) * np.array([np.cos(a0 + k * np.pi / 5), np.sin(a0 + k * np.pi / 5)]) for k in range(10)])
        self.hall = self.add('hall', ring, 'ruler', e['cause'], title='The hall'); self.clear(ring.buffer(3), 'Cleared for the hall')
        def sq(cx, cy, w, h, m, u):
            c, s = np.cos(a0), np.sin(a0); g = Polygon([(p[0] + (cx + x) * c - (cy + y) * s, p[1] + (cx + x) * s + (cy + y) * c) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))])
            self.add('building', g, 'ruler', e['cause'], plot=self.hall['id'], material=m, use=u, floors=3 if u == 'keep' else 1, replaces=[])
        sq(-9, -6, 8, 7, 'stone', 'keep'); sq(12, 6, 5, 10, 'timber', 'great hall'); sq(-8, 16, 9, 3.5, 'timber', 'stables')
        self.offhall = (np.hypot(L.XX - p[0], L.YY - p[1]) > 52).astype(float)
        cost = L.base_cost.copy()
        for q in self.plots.values(): cost[q['ras']] += 12
        cost[self.roadmask] = .4
        path, _ = L.route(p, self.heart, cost); i = next((i for i, c in enumerate(path) if self.roadmask[c]), len(path) - 1)
        pts = self.trim(path[:i + 1]); line = LineString(R.smooth(pts, 4)).difference(ring.buffer(1))
        line = max(getattr(line, 'geoms', [line]), key=lambda g: g.length)
        if line.length > 8:
            self.clear(line.buffer(3.4), 'Cleared for the way up to the hall'); self.add_road(line, 'ruler', 'The way up to the hall')
        return 'It stands on the high ground above the crossing.'

    def do_market(self, e):
        t = self.heart_dir; n = np.array([-t[1], t[0]]); L, w = self.rng.uniform(27, 36), self.rng.uniform(11, 15); o = self.rng.choice([-1, 1]) * 5
        P = lambda a, b: self.heart + t * a + n * (b + o)
        g = Polygon([P(-L, -3 - o), P(-L * .5, -w), P(L * .6, -w * .9), P(L, -3 - o), P(L, 3 - o), P(L * .5, w), P(-L * .6, w), P(-L, 3 - o)]).difference(self.land.river_poly.buffer(8))
        g = big(g); self.clear(g.buffer(.5), 'Cleared for the market place', .5)
        self.market = self.add('market', g, 'ruler', e['cause'], title='Market place'); self.heart_open = True
        ring = shapely.geometry.polygon.orient(g.buffer(.8)).exterior          # new frontage around it
        self.make_slots(self.heart_road, LineString(ring.coords), .2, (-1,))
        return 'The street is widened, and the houses in the way go.'

    def do_bridge(self, e):
        L = self.land; s = L.ford_line
        self.add('bridge', LineString([L.ford - L.ford_n * (L.ford_w / 2 + 5), L.ford + L.ford_n * (L.ford_w / 2 + 5)]), 'ruler', e['cause'], title='Bridge')
        for r in self.roads:
            if r['geom'].distance(Point(L.ford)) < 60: r['through'] *= 1.35
        return 'More carts come this way, and the main street gets busier.'

    def do_wall(self, e):
        L = self.land; river = L.river_poly; W, H = L.W, L.H
        ps = [p for p in self.plots.values() if L.bank(*p['c']) == self.bank]
        d = np.array([self.far[L.cell(*p['front'])] for p in ps]); cut = np.quantile(d, .84)
        g = unary_union([p['geom'] for p, x in zip(ps, d) if x <= cut] + [self.market['geom'], Point(self.heart).buffer(70)])
        if self.hall['geom'].distance(g) < 130: g = unary_union([g, self.hall['geom'].union(LineString([self.hall['geom'].centroid, Point(self.heart)]).buffer(30))])
        g = big(g.buffer(125).buffer(-103)); g = Polygon(g.exterior)
        ex = g.exterior; n = max(10, round(ex.length / 46)); g = Polygon([ex.interpolate(i / n, True) for i in range(n)]).buffer(0)
        g = big(g.difference(river.buffer(9))); self.enclosure = Polygon(g.exterior)
        line = self.enclosure.exterior.difference(river.buffer(26)).intersection(Polygon([(4, 4), (W - 4, 4), (W - 4, H - 4), (4, H - 4)]))
        line = shapely.line_merge(line) if line.geom_type != 'LineString' else line
        parts = [q for q in getattr(line, 'geoms', [line]) if q.length > 40]
        if not parts: raise Reject('wall has no line')
        line = max(parts, key=lambda q: q.length)
        if line.length < 350: raise Reject('wall too short')
        self.wall_line = line; self.clear(line.buffer(7), 'Cleared for the wall and its ditch', .5)
        self.nobuild = line.buffer(9).union(line.buffer(17).difference(self.enclosure))
        self.wall = self.add('wall', line, 'ruler', e['cause'], title='Town wall')
        gates = []
        for r in sorted(self.roads, key=lambda r: -r.get('flow', 0)):
            x = r['geom'].intersection(line)
            for q in getattr(x, 'geoms', [x]):
                if q.is_empty or q.geom_type != 'Point' or any(q.distance(o[0]) < 45 for o in gates): continue
                gates.append((q, r))
        if len(gates) < 2: raise Reject('fewer than two gates')
        self.gates = []; free = {d['name']: d for d in self.dests}
        for i, (q, r) in enumerate(gates):
            main = r['through'] > 0 and r['grade'][-1][1] > 0 or i < 2; nm = None
            if main and free:
                c = Point(self.heart); v = np.array([q.x, q.y]) - self.heart; v /= np.hypot(*v)
                nm = max(free, key=lambda k: np.dot(v, (np.array(free[k]['at']) - self.heart) / np.hypot(*(np.array(free[k]['at']) - self.heart)))); del free[nm]
            self.gates.append(self.add('gate' if main else 'postern', q, 'ruler', 'Every way in is a place to take a toll' if main else 'A small door so a lane is not cut off', title=nm + ' Gate' if nm else 'Postern'))
        self.wallmask = np.zeros((L.NY, L.NX), bool)
        for s in np.arange(0, line.length, 1.5): self.wallmask[L.cell(*line.interpolate(s).coords[0])] = True
        self.inside = shapely.contains_xy(self.enclosure, L.XX, L.YY); self.stale = True
        m = sum(g['kind'] == 'gate' for g in self.gates)
        return f'It has {m} gates. {round(100 * (1 - self.outside()))}% of the houses are inside.'

    def do_fire(self, e):
        ins = [p for p in self.plots.values() if self.enclosure.contains(Point(p['c'])) and p['house']]
        cs = np.array([p['c'] for p in ins]); a = self.rng.uniform(0, 2 * np.pi); wv = np.array([np.cos(a), np.sin(a)])
        dens = [(np.hypot(*(cs - c).T) < 60).sum() for c in cs]; o = cs[int(self.rng.choice(np.argsort(dens)[-25:]))]
        rel = cs - o; al = rel @ wv; ac = rel @ np.array([-wv[1], wv[0]])
        val = (np.where(al > 0, al / 2.4, al * -1.5)) ** 2 + ac ** 2; rad = np.sort(val)[int(len(ins) * .3)]
        hit = [p for p, v in zip(ins, val) if v <= rad and (self.sc['materials'][p['house']['material']].get('burns') or self.rng.random() < .55)]
        area = big(unary_union([p['geom'] for p in hit]).buffer(12).buffer(-6))
        self.add('fire', area, 'accident', e['cause'], title='Burned in the great fire')['end'] = self.t + 25
        for p in hit:
            for b in ('house', 'rear'):
                if p[b]: self.close(p[b], 'Burned in the great fire')
            p['rear'] = None; p['burnt'] = p['house']['id']; p['house'] = None
        self.ashes = [p['id'] for p in hit]; self.nburn = len(hit)
        return f'{len(hit)} houses burn. Owners rebuild on their old plots, more often in stone or brick.'

    def rebuild(self):
        for k in list(getattr(self, 'ashes', [])):
            p = self.plots.get(k)
            if p is None or p['house']: self.ashes.remove(k); continue
            if self.rng.random() < .35:
                self.ashes.remove(k)
                self.build(p, 'Rebuilt after the great fire', p['burnt'])

    def do_unwall(self, e):
        self.out_before = self.outside()
        self.close(self.wall, e['cause'])
        for g in self.gates: self.close(g, 'Pulled down with the wall')
        self.nobuild = None; self.lane_tabu[:] = 1
        line = self.wall_line; g = LineString(R.smooth(np.array(line.coords), 2.5))
        ends = [Point(g.coords[0]), Point(g.coords[-1])]
        self.clear(g.buffer(3.6), 'Cleared for the ring street')
        self.add_road(g, 'ruler', 'The cleared line of the wall and ditch made a ready street', kind='ring')
        return f'Its line becomes a ring street. {round(100 * self.out_before)}% of houses were already outside.'

    # ---- the loop
    def run(self):
        T_, G_, rng = self.time, self.sc['growth'], self.rng; self.lib = self.sc['events']; self.lane_tabu = np.ones((self.land.NY, self.land.NX)); self.survey(); self.traffic()
        self.log.append(dict(year=self.t, title='A few houses at the ford', note='Travellers already cross here.', id='found'))
        for t in range(T_['start'], T_['end'] + 1, T_['step']):
            self.t = t
            goal = 5 + G_['max_houses'] / (1 + np.exp(-(t - G_['mid']) / G_['width']))
            if 'unwall' in self.done: goal += min(95, 1.1 * (t - self.done['unwall']))
            if t > T_['start']: self.age_step()
            self.events()
            if t % 15 == 0: self.abandon()
            if self.stale: self.survey()
            want = int(round(goal - len(self.plots) + rng.uniform(-1, 1)))
            if want > 0:
                got = self.settle(min(want, 22))
                for _ in range(3):
                    if got >= want * .75 or len(self.plots) < 22: break
                    if self.lane(): self.survey(); self.traffic(); got += self.settle(min(want - got, 14))
                if got < want: self.settle(min(want - got, 14), -.2)      # poorer ground, if there is no better
            if t % 10 == 0 or self.stale: self.survey()
            self.traffic()
        self.check()
        return self

    def age_step(self): self.rebuild(); ashes = set(getattr(self, 'ashes', [])); held = {k: self.plots.pop(k) for k in ashes if k in self.plots}; self.age(); self.plots.update(held)

    def check(self):
        """Some histories don't make a readable town. Say why, and let the caller reroll."""
        miss = [e['id'] for e in self.lib if e['id'] not in self.done]
        if miss: raise Reject('never happened: ' + ', '.join(miss))
        if len(self.plots) < 260: raise Reject(f'only {len(self.plots)} plots')
        if not .12 < self.out_before < .8: raise Reject(f'{self.out_before:.0%} outside the wall')
        for q in self.f:
            if q['kind'] == 'road' and not q['through'] and q['geom'].intersects(self.land.river_poly): raise Reject('a lane crosses open water')
        if self.nburn < 25: raise Reject('fire too small')
