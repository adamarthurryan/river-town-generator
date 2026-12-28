"""The slow maps: height, water, rock. Agents never read these arrays directly; they ask questions through the methods at the
bottom of Land, and those are the same on every kind of site.

A kind of site is a class: a recipe for the shape of the land, and the place the town starts by. The scenario's [site] names it.
river     a valley with one river. The town starts at the best place to cross it
harbour   a coast with bays and headlands. The town starts at the best place to land. The shore can move: the sea may silt up,
          and people may fill it in

The land moves its own ground, once a turn (`turn`) or because people ask, and never touches the town or its records. It gives a list of reports, each with the words it was given for the
record, and the town deals with the result without knowing why. Most kinds do nothing.

`offers` says what a kind has that others lack; a field or a verb that needs it is refused on any other site. With the climate, which [site] gives, it also
decides which forms of a culture apply (`offered`)."""
from collections import namedtuple
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union
from scipy.ndimage import distance_transform_edt, gaussian_filter, label, map_coordinates
from skimage.graph import route_through_array, MCP_Geometric
from skimage.measure import find_contours
from .roads import smooth
from .shapes import across, areas, big

# ---- what the land may report. `Town.nature` hands each to the one method that deals with its kind
Gained = namedtuple('Gained', 'area dry maker cause title')          # ground there was not before. It is marsh till the year `dry` (None: dry already). `title` names it in the record (None: it gets no record of its own)
Access = namedtuple('Access', 'way stranded note part', defaults=(None,) * 3)          # people come by a `way` in better or worse than before. If that strands what was built for it: the words for that, a note for the log, and whose doing it is

Lost = namedtuple('Lost', 'area maker cause title why left way note part', defaults=(None, None))          # ground that is no more, whose doing it is and by what `cause`. `title` names it in the record, `why` is written on all that went with it, `left` on what remains of a street or a wall, `way` on streets laid round it. With a `note` it is told in the log; an event that asked for it has one of its own


class Refused(Exception):
    """The land will not have what people want to do to it. The text says why."""


class Land:
    offers = set()
    ways = 'road',                   # the ways in: how people come here from outside
    keys = {'kind', 'water', 'climate'}
    sides = 1,                       # which side of the water each place on the map edge is wanted on, in turn
    wait = 0                         # extra cost of each cell of a road through water

    def __init__(self, seed, sc, shift=0, tilt=None):
        # map size in metres and cell size in metres, from the scenario's [map]
        m = sc['map']; self.W, self.H, self.C = W, H, C = m['width'], m['height'], m['cell']; self.water, self.climate = sc['site']['water'], sc['site']['climate']          # the name of the water, and green or dry
        self.NX, self.NY = NX, NY = W // C, H // C
        self.XX, self.YY = XX, YY = np.meshgrid((np.arange(NX) + .5) * C, (np.arange(NY) + .5) * C)
        rng = self.rng = np.random.default_rng([seed, 1])
        self.shape(rng, seed, shift, sc)                     # sets h, bare (the same without the water), flood, d (metres from the water, for the woods), and the water itself
        gy, gx = np.gradient(gaussian_filter(self.bare, 1.2), C)
        self.sl = np.hypot(gx, gy)
        # rock is stored as the surfaces between layers, tilted across the map; the direction is
        # always drawn, so setting it by hand leaves the rest of the land as it was
        rock = sc['rock']; self.layers = rock['layers']
        a = rng.uniform(0, 2 * np.pi)
        if tilt is not None: a = np.radians(tilt - 90)                 # compass bearing the layers rise towards
        tilt = ((XX - W / 2) * np.cos(a) + (YY - H / 2) * np.sin(a)) * rock['tilt']
        self.rock_top = [l['top'] + tilt for l in self.layers[:-1]]
        self.rock = sum(((self.h > top).astype(int) for top in self.rock_top), np.zeros((NY, NX), int))
        self.wood = self.noise(rng, [(75, 1), (25, .5)]) + self.sl * 5 + (self.d > 260) * .3
        self.base_cost = 1 + np.minimum((self.sl * 13) ** 2, 60) + 1.6 * self.flood
        self.base_cost[self.water_mask] = 500
        self.rough = np.exp(self.noise(rng, [(45, .22), (15, .12)]))   # going is never uniform
        self.base_cost *= self.rough
        self.base_cost[:6] += 5; self.base_cost[-6:] += 5; self.base_cost[:, :6] += 5; self.base_cost[:, -6:] += 5
        self.begin()                                         # finds `start`, the place the town begins by
        self._haul()

    def noise(self, rng, scales):
        out = np.zeros((self.NY, self.NX))
        for s, a in scales:
            g = gaussian_filter(rng.standard_normal((self.NY + 200, self.NX + 200)), s / self.C)[100:-100, 100:-100]
            out += a * g / g.std()
        return out

    def _haul(self):
        """Cost of carting from the nearest outcrop of each rock layer, in metres of level going.
        Loads go over the ground, so hills count against them and a river is crossed at the ford.
        Silt buries the rock on flood land, so nothing is dug there."""
        bare = ~self.flood & ~self.water_mask; self.haul = []
        for i in range(len(self.layers)):
            at = np.argwhere((self.rock == i) & bare)
            self.haul.append(MCP_Geometric(self.base_cost, fully_connected=True).find_costs(at)[0] * self.C if len(at) else np.full_like(self.h, np.inf))

    gone = None                      # ground that has gone under water since the town began, in `lost` the year for each cell of it, and in `before` the water as it was till then
    lost = before = None
    crossing = Polygon()             # water that a street may run through

    # ---- questions agents may ask. Maps they may read: h, sl, flood, water_mask, and two of the distance to the water in metres:
    # to_water, and `away`, a rougher one for keeping clear of it. water_poly is the outline of the open water
    def cell(self, x, y): return int(np.clip(y // self.C, 0, self.NY - 1)), int(np.clip(x // self.C, 0, self.NX - 1))
    def height(self, x, y): return self.h[self.cell(x, y)]
    def slope(self, x, y): return self.sl[self.cell(x, y)]
    def wet(self, x, y): return bool(self.flood[self.cell(x, y)])
    def sources(self, prop, x, y):
        """Rock layers that yield something (`stone`, `clay`): how good it is, and how far to cart it here."""
        c = self.cell(x, y); return [(l[prop], float(h[c])) for l, h in zip(self.layers, self.haul) if l.get(prop)]
    def ways_in(self):
        """Where a main street could start by the water, with the direction inland from there."""
        return []
    def side(self, x, y):
        """Which side of the water a place is on, 1 or -1. Water that nobody lives beyond has one side."""
        return 1
    def promise(self, x, y):
        """What the land adds to a place as the heart of a town, besides being dry, level and busy."""
        return 0
    def current(self):
        """Points along the water and the way it runs there, as an angle in radians; none where it does not run."""
        return []
    def reach(self, way, at):
        """How well people can come here by one of the `ways` in, 0 to 1, as far as the land goes. `at` is where ships land, on a coast."""
        return 1.
    def turn(self, t):
        """What nature does in the turn that ends in the year t, as a list of reports."""
        return []
    def sink(self, g, t, metres=1.6, **words):
        """The ground inside g goes under water for good, from the year t, and so many metres deep where that means anything. It comes as a report, with these `words`: maker, cause, title, why, left,
        way, and perhaps note and part. The maps are right again afterwards on any kind of site. Only the height stays that of the ground that went: the saved file has one map of it for all years."""
        was, old = self.water_poly, self.water_mask; self._flood(g, metres); new = self.water_mask & ~old
        if self.lost is None: self.lost, self.before = np.zeros(old.shape, int), was
        self.lost[new & (self.lost == 0)] = t
        self.flood[new] = False; self.base_cost[new] = 500 * self.rough[new]; gone = self.water_poly.difference(was).buffer(-.6).buffer(.6)
        self.gone = gone if self.gone is None else unary_union([self.gone, gone]); return Lost(gone, **words)
    def _flood(self, g, metres):
        """The maps of the water, once it covers g as well."""
        k = shapely.contains_xy(g, self.XX, self.YY); self.water_poly = unary_union([self.water_poly, g]); self.water_mask = self.water_mask | k
        if k.any(): d = distance_transform_edt(~k) * self.C; self.to_water, self.away = np.minimum(self.to_water, d), np.minimum(self.away, d)
    def route(self, a, b, cost):
        return route_through_array(cost, self.cell(*a), self.cell(*b), fully_connected=True, geometric=True)
    def xy(self, cells): return np.array([[(c + .5) * self.C, (r + .5) * self.C] for r, c in cells])


class River(Land):
    offers = {'river'}
    sides = 1, -1, 1, -1, 1, -1
    clear = 22                       # the heart lies at least this far `away` from the water

    def shape(self, rng, seed, shift, sc):
        XX, YY = self.XX, self.YY
        self._river(np.random.default_rng([seed, 2]), shift)
        self.flow = 1 if np.random.default_rng([seed, 11]).random() < .5 else -1       # which way the river runs along its line
        self.d = d = self.river_d
        away = 1 - np.exp(-(d / 300) ** 1.7)
        hills = self.noise(rng, [(190, 1), (85, .45), (35, .1)])
        # one bluff close to the river: a place a ruler would notice
        t = rng.uniform(.36, .64); s = rng.choice([-1, 1])
        p = self.river.interpolate(t, True); q = self.river.interpolate(t + .01, True)
        n = np.array([-(q.y - p.y), q.x - p.x]); n = n / np.hypot(*n) * s
        self.bluff = np.array([p.x, p.y]) + n * rng.uniform(150, 210)
        bl = np.exp(-(((XX - self.bluff[0]) ** 2 + (YY - self.bluff[1]) ** 2) / 85 ** 2))
        h = 2.2 + 25 * away + np.clip(hills, -1.2, 3) * 13 * away + 15 * bl
        h = np.maximum(h, 1.6 + d / 120); water = d < self.river_w / 2
        self.h = np.where(water, 0, h); self.bare = np.where(water, 2, h)
        self.flood = (self.h < 4.6) & (d < 200)
        self.to_water = np.maximum(0, d - self.river_w / 2); self.away = d - 23
        self.ford_wait = sc['traffic']['ford_wait']

    def _river(self, rng, shift):
        W, H = self.W, self.H
        flip = rng.random() < .4
        t = np.linspace(-.06, 1.06, 260)
        L, B = (W, H) if flip else (H, W)
        mid = B * (.5 + rng.uniform(-.08, .08)) + shift
        off = sum(a * np.sin(2 * np.pi * (f * t + rng.random())) for f, a in
                  [(.55, rng.uniform(40, 110)), (1.3, rng.uniform(30, 75)), (2.6, rng.uniform(8, 26))])
        a, b = t * L, mid + off
        self.pts = np.c_[a, b] if flip else np.c_[b, a]
        self.river = LineString(self.pts)
        wv = 24 + 8 * np.sin(2 * np.pi * (2.1 * t + rng.random())) + 4 * np.sin(2 * np.pi * (5 * t + rng.random()))
        self.widths = wv
        self.water_poly = unary_union([LineString(self.pts[i:i + 2]).buffer(wv[i] / 2) for i in range(len(t) - 1)]).simplify(.4)
        P = shapely.points(self.XX, self.YY)
        self.river_d = shapely.distance(P, self.river)
        k = np.clip(shapely.line_locate_point(self.river, P, normalized=True) * (len(t) - 1), 0, len(t) - 1).astype(int)
        self.river_w = wv[k]
        self.river_s = shapely.line_locate_point(self.river, P)          # metres along the river
        self.water_mask = self.river_d < self.river_w / 2 + 1

    def begin(self):
        """The best crossing: narrow, with gentle dry banks, not far from the middle of the map or the bluff."""
        best = None
        for i in range(60, 200, 2):
            p = self.pts[i]; t = self.pts[i + 1] - self.pts[i - 1]; t /= np.hypot(*t); n = np.array([-t[1], t[0]])
            w = self.widths[i]; s = w * 1.0
            for sgn in (-1, 1):
                for r in (40, 80, 130):
                    q = p + sgn * n * r
                    s += 90 * self.slope(*q) + 5 * self.wet(*q)
            s += .09 * np.hypot(p[0] - self.W / 2, p[1] - self.H / 2) + .04 * abs(np.hypot(*(p - self.bluff)) - 190)
            if best is None or s < best[0]: best = (s, p, n, w)
        _, p, n, w = best
        self.start = self.ford = p; self.ford_n, self.ford_w = n, w; self.wait = self.ford_wait / w
        self._ford()

    def _ford(self):
        """The way through the water is easy going."""
        e = self.ford_n * (self.ford_w / 2 + 9); self.crossing = LineString([self.ford - e, self.ford + e]).buffer(10)
        for u in np.linspace(-1, 1, 60): self.base_cost[self.cell(*(self.ford + e * u))] = 4

    def sink(self, g, t, metres=1.6, **words):
        """Where the river takes its bank beside the ford, the ford grows as wide as the water."""
        beside = g.intersects(self.crossing); r = super().sink(g, t, metres, **words)
        if beside:
            a, b = (next((k for k in np.arange(self.ford_w / 2, self.W + self.H, 2) if not self.water_poly.intersects(Point(self.ford + s * self.ford_n * k))), self.ford_w / 2) for s in (-1, 1))
            self.ford, self.ford_w = self.ford + self.ford_n * (b - a) / 2, a + b; self.wait = self.ford_wait / self.ford_w; self._ford()
        return r

    def ways_in(self): return [(self.ford + s * self.ford_n * (self.ford_w / 2 + 9), s * self.ford_n) for s in (1, -1)]
    def promise(self, x, y): return 1.2 * (np.hypot(x - self.bluff[0], y - self.bluff[1]) < 260)
    def side(self, x, y):
        q = self.river.interpolate(self.river.project(Point(x, y))); return 1 if np.dot(np.array([x - q.x, y - q.y]), self.ford_n) > 0 else -1
    def current(self, every=190):
        out = []
        for s in np.arange(every / 2, self.river.length, every):
            a, b = (self.river.interpolate(s + k * self.flow) for k in (-6, 6)); out.append(((a.x + b.x) / 2, (a.y + b.y) / 2, float(np.arctan2(b.y - a.y, b.x - a.x))))
        return out


class Harbour(Land):
    offers = {'sea'}
    ways = 'road', 'sea'
    keys = Land.keys | {'places', 'weight', 'drains'}
    sides = 1, 1, 1, 1
    clear = 42
    DEEP = 2.5                       # metres of water a laden ship needs
    STEP = 20                        # years between one shoreline and the next while the harbour silts up

    def shape(self, rng, seed, shift, sc):
        """A shoreline across the map with a bay, a headland that shelters it, and a smaller one on the other side. The headlands are
        high, as rock that stands out against the sea is. Nobody has decided yet where the town goes."""
        s = sc['site']; self.places, self.weight, self.drains = s['places'], s['weight'], s['drains']          # how many places lie overseas, how much they trade, and the years new ground takes to dry
        W, H, C = self.W, self.H, self.C; r = np.random.default_rng([seed, 2]); way = int(r.integers(4)); x, y = self.XX, self.YY
        self.seaward = [(0, 1), (0, -1), (1, 0), (-1, 0)][way]                     # where the open sea is: south, north, east or west
        u, v, L, B = [(x, H - y, W, H), (x, y, W, H), (y, W - x, H, W), (y, x, H, W)][way]
        k = np.sqrt(W * H / 1.65e6)                                                # a smaller map has a smaller bay
        s = B * r.uniform(.3, .37) + sum(a * np.sin(2 * np.pi * (f * u / L + r.random())) for f, a in ((.6, r.uniform(15, 45)), (1.7, r.uniform(8, 24))))
        bay = L * r.uniform(.36, .64); wide = L * r.uniform(.11, .19); s = s + k * r.uniform(70, 150) * np.exp(-((u - bay) / wide) ** 2)
        capes = 0
        for sd, reach, width in ((sign := r.choice([-1, 1]), k * r.uniform(120, 230), k * r.uniform(55, 95)), (-sign, k * r.uniform(0, 130), k * r.uniform(45, 90))):
            root = bay + sd * (wide * 1.1 + width * r.uniform(.6, 1.2)); lean = -sd * r.uniform(.1, .9)              # it bends towards the bay
            cape = np.exp(-((u - root - lean * np.maximum(0, s - v)) / width) ** 2)
            capes = capes + cape * min(1, reach / 110) * np.exp(-(np.maximum(0, v - s) / 130) ** 2); s = s - reach * cape
        land = v - s + self.noise(rng, [(60, 9), (25, 4)]) > 0
        lab, n = label(~land); edge = np.argmax(np.bincount(lab[~land])); land = lab != edge       # one sea, and no lakes
        lab, n = label(land); land = lab == np.argmax(np.bincount(lab[land]))                      # and no islands
        d = (distance_transform_edt(land) - distance_transform_edt(~land)) * C; self.d = np.maximum(0, d)
        d = gaussian_filter(d, 1)
        shelf = .034 * np.exp(.45 * self.noise(rng, [(120, 1)]) + .5 * np.clip(capes, 0, 1))
        self.level = gaussian_filter(np.where(d < 0, d * shelf, np.minimum(d * .05, 3)), 1)        # the ground above and below the water near the shore: the shore is where it is 0
        away = 1 - np.exp(-(self.d / 270) ** 1.6); hills = self.noise(rng, [(190, 1), (85, .45), (35, .1)]); firm = np.clip(1 + .35 * self.noise(rng, [(110, 1)]), .35, 1.8)
        h = 1 + 2.4 * firm * (1 - np.exp(-self.d / 20)) + 24 * away + np.clip(hills, -1.2, 3) * 13 * away + 15 * capes * (1 - np.exp(-self.d / 40))
        self.h = np.where(land, h, 0); self.bare = np.where(land, h, 1); self.flood = land & (h < 2.9) & (self.d < 200)
        self.made = Polygon(); self.fill = np.zeros_like(h); self.born = np.full(h.shape, -np.inf); self.tides = []; self._waters()          # `tides`: the silting under way

    def _waters(self):
        """The outline of the sea, where the bed lies below it now and nobody has filled it in, and the maps that follow from it."""
        v = np.pad(np.pad(self.level + self.fill, 2, 'edge'), 1, constant_values=1); loops = [Polygon((c[:, ::-1] - 2.5) * self.C) for c in find_contours(v, 0) if len(c) > 3]
        sea = unary_union([g.buffer(0) for g in loops if g.area > 2000]).intersection(box(0, 0, self.W, self.H)).simplify(.5).difference(self.made)
        self.water_poly = shapely.MultiPolygon([Polygon(g.exterior) for g in getattr(sea, 'geoms', [sea]) if g.geom_type == 'Polygon' and g.area > 2000])
        self.water_mask = shapely.contains_xy(self.water_poly, self.XX, self.YY)
        self.to_water = distance_transform_edt(~self.water_mask) * self.C; self.away = self.to_water
        self.deep = self.water_mask & (self.level + self.fill < -self.DEEP); self.to_deep = distance_transform_edt(~self.deep) * self.C if self.deep.any() else np.full_like(self.h, 1e4)
        self.shelter = self._shelter(); self.rises = np.gradient(gaussian_filter(np.where(self.water_mask, -1., 1.), 4))          # the second is for `inland`

    def _shelter(self):
        """How sheltered each part of the sea is: 0 beside a straight coast or out at sea, 1 where land shuts it in on all sides."""
        k = max(1, round(20 / self.C)); s = slice(k // 2, None, k); x, y = self.XX[s, s], self.YY[s, s]; n = 32; far = 800; open_ = 0
        for a in np.arange(n) * 2 * np.pi / n:
            free = np.ones(x.shape, bool); run = np.zeros(x.shape)
            for q in np.arange(10, far, 20):
                px, py = x + q * np.cos(a), y + q * np.sin(a); off = (px < 0) | (py < 0) | (px >= self.W) | (py >= self.H)
                i, j = np.clip(py // self.C, 0, self.NY - 1).astype(int), np.clip(px // self.C, 0, self.NX - 1).astype(int)
                run[free & off] = far; free &= ~off & self.water_mask[i, j]; run[free] = q
            open_ = open_ + np.minimum(run, far) / far / n
        j = np.mgrid[0:self.NY, 0:self.NX] / k - (k // 2) / k; return map_coordinates(np.clip(1 - 2 * open_, 0, 1), j, order=1, mode='nearest')

    def shoreline(self, margin=0):
        """The line between land and sea, without the edge of the map."""
        g = self.water_poly.boundary.intersection(box(margin + 1, margin + 1, self.W - margin - 1, self.H - margin - 1))
        g = shapely.line_merge(g) if g.geom_type != 'LineString' else g; return max(getattr(g, 'geoms', [g]), key=lambda q: q.length)

    def inland(self, x, y, by=8):
        """The direction away from the water at a place on the shore."""
        gy, gx = self.rises; c = self.cell(x, y); v = np.array([gx[c], gy[c]]); return v / max(np.hypot(*v), 1e-9)

    def landings(self, near=None, within=None):
        """Places on the shore where a ship could come in, best first, as (score, place, inland): sheltered water, depth close to the
        shore, dry ground behind with room for a town, and an easy way inland."""
        s = self.shoreline(170); out = []; room = gaussian_filter((~self.water_mask).astype(float) * (self.sl < .2), 170 / self.C)
        if self.behind is None:
            far = np.argwhere((self.d > 300) & ~self.water_mask); far = far if len(far) else np.argwhere(self.d >= self.d.max())
            self.behind = MCP_Geometric(self.base_cost, fully_connected=True).find_costs(far)[0] * self.C
        for q in np.arange(5, s.length, 10):
            p = np.array(s.interpolate(q).coords[0])
            if near is not None and np.hypot(*(p - near)) > within: continue
            n = self.inland(*p); w = self.cell(*(p - n * 12)); up = [p + n * r for r in (45, 80, 130)]; a = self.cell(*(p + n * 15))
            v = 3 * self.shelter[w] - self.to_deep[self.cell(*p)] / 60 + 3 * room[self.cell(*(p + n * 120))] - 5 * np.mean([self.slope(*u) for u in up]) - .5 * np.mean([self.wet(*u) for u in up])
            v -= .4 * max(0, self.behind[a] / max(60, 300 - self.d[a]) - 1); out.append((v - .002 * np.hypot(*(p - [self.W / 2, self.H / 2])), p, n))
        return sorted(out, key=lambda o: -o[0])

    def begin(self):
        self.behind = None; self.landing_score, p, self.landing_in = self.landings()[0]
        self.landing = p; self.start = p + self.landing_in * 9

    def ways_in(self): return [(self.start, self.landing_in)]

    def reach(self, way, at):
        """Ships come worse the further off deep water lies."""
        return float(np.exp(-max(0, self.to_deep[self.cell(*at)] - 25) / 100)) if way == 'sea' else 1.

    # ---- the shore moves
    def silt(self, t, metres, years, **words):
        """From the year t the harbour silts up: over so many years the bed rises by up to so many metres. `words` are for the reports: maker, cause, title, stranded, note, part."""
        self.tides.append(dict(since=t, metres=metres, years=years, **words))

    def turn(self, t):
        """Marsh dries out. While the harbour silts up, the bed rises every STEP years, most in sheltered water, and the shore moves out."""
        self.drain(t); out = []
        for w in list(self.tides):
            if (t - w['since']) % self.STEP or t == w['since']: continue
            was = self.water_poly; self.fill += w['metres'] * self.STEP / w['years'] * (.2 + .8 * self.shelter); new = self._rise(t, 1.3)
            out += [Gained(self._left(was), t + self.drains if new else None, w['maker'], w['cause'], w['title']), Access('sea', w['stranded'], w['note'], w['part'])]
            if t >= w['since'] + w['years']: self.tides.remove(w)
        return out

    def make_ground(self, g, t, maker, cause, title=None):
        """People ask to fill in the water inside g. The ground there is firm and dry, and comes as a report. Refused, before anything changes, where there is no water to fill in."""
        was = self.water_poly
        if not g.intersection(was).area > 1: raise Refused('there is no water there to fill in')
        self.made = unary_union([self.made, g]); self._rise(t, 3.1, g); return Gained(self._left(was), None, maker, cause, title)

    def weak_shore(self, length, width, rng):
        """The piece of coast that the sea takes next, a lens up to so many metres long and wide, or None if the map has no coast that long. Any place along the shore may be it. The chance goes by how fast the
        sea wears it away: faster where the water is open (1 - shelter), and slower where the ground is high, for there is more of it to carry off. What stands there is nothing to the sea."""
        line = self.shoreline(60); half = length / 2; wave = rng.uniform(.75, 1.1, 5); draw = rng.random(); rim = box(12, 12, self.W - 12, self.H - 12); out = []
        for m in np.arange(half, line.length - half, 20):
            S = smooth(substring(line, m - half, m + half).coords, 6); u = np.linspace(0, 1, len(S)); mid = len(S) // 2; n = across(S, self.inland(*S[mid]))
            inner = smooth(S + n * (width * np.sin(np.pi * u) ** .6 * np.interp(u, np.linspace(0, 1, 5), wave))[:, None], 4)
            g = big(Polygon(np.vstack([S - n * 12, inner[::-1]])).buffer(0))
            if g is None or not rim.contains(g): continue
            k = shapely.contains_xy(g, self.XX, self.YY) & ~self.water_mask
            if k.any(): out.append(((1 - self.shelter[self.cell(*(S[mid] - n[mid] * 12))]) / self.h[k].mean(), g))
        if not out: return None
        wear = np.cumsum([w for w, _ in out]); return out[min(int(np.searchsorted(wear, draw * wear[-1], 'right')), len(out) - 1)][1]

    def _left(self, was):
        """The ground where water `was` and is no more."""
        return areas(shapely.union_all(list(was.geoms)).difference(self.water_poly).buffer(-.6).buffer(.6))

    def _flood(self, g, metres):
        """The bed lies lower inside g, and what was filled in there is washed out. Marsh that goes under does not dry out later."""
        k = shapely.contains_xy(g, self.XX, self.YY) & ~self.water_mask
        self.fill[k] = np.minimum(self.fill[k], -self.level[k] - metres); self.made = self.made.difference(g.buffer(1)); self._waters(); self.born[self.water_mask] = -np.inf

    def _rise(self, t, height, made=None):
        """The maps, after the bed rose or people filled some of it in. Returns whether any cell of the map is ground now that was water."""
        was = self.water_mask; self._waters(); new = was & ~self.water_mask; firm = shapely.contains_xy(made, self.XX, self.YY) if made is not None else None
        k = new if firm is None else new | firm & ~self.water_mask; self.h[k] = np.maximum(self.h[k], height); self.sl[k] = 0
        self.born[k] = t if firm is None else -np.inf; self.flood[k] = firm is None; self.base_cost[k] = (1 if made is not None else 2.6) * self.rough[k]; return bool(new.any())

    def drain(self, t):
        """Ground the sea left goes dry in time, and can be built on like any other."""
        k = np.isfinite(self.born) & (self.born + self.drains <= t)
        if not k.any(): return
        self.flood[k] = False; self.base_cost[k] = self.rough[k]; self.h[k] = np.maximum(self.h[k], 2); self.born[k] = -np.inf

    def depth(self):
        """How deep the sea is on a coarse grid, as text: one character for each point, row by row from the north, from 0 on the shore to z at 9 m and more."""
        k = max(1, round(20 / self.C)); s = slice(k // 2, None, k); v = np.clip(-(self.level + self.fill)[s, s] / 9 * 35, 0, 35).round().astype(int)
        return ''.join('0123456789abcdefghijklmnopqrstuvwxyz'[i] for i in v.ravel())

    def offing(self, rng):
        """Points on the edge of the map out at sea, for the places ships come from."""
        dx, dy = self.seaward; L, B = (self.W, self.H) if dy else (self.H, self.W); n = self.places
        for i in range(n):
            a = L * (i + rng.uniform(.35, .65)) / n; b = B - 8 if dx + dy > 0 else 8; yield (a, b) if dy else (b, a)


KINDS = {'river': River, 'harbour': Harbour}
CLIMATES = 'dry', 'green'
TRAFFIC = {None: {'through_weight'}, 'river': {'ford_wait'}}          # what [traffic] holds anywhere, and where the land offers something
LANDS = set(CLIMATES).union(*(K.offers for K in KINDS.values()))          # all that a culture may have a form for


def offered(site):
    """What the land of a [site] offers, with its climate. What is wrong with the table is for `check` to say."""
    return KINDS[site['kind']].offers | {c for c in CLIMATES if c == site.get('climate')} if isinstance(site, dict) and site.get('kind') in KINDS else set()


def make(sc, seed, shift=0, tilt=None):
    """The land of a scenario, for one seed."""
    return KINDS[sc['site']['kind']](seed, sc, shift, tilt)


def check(sc):
    """Stop on an unknown kind of site, and on any key it lacks or does not know."""
    s = sc.get('site'); num = lambda x: type(x) in (int, float)
    if not isinstance(s, dict): raise ValueError('there is no [site]')
    if s.get('kind') not in KINDS: raise ValueError(f'[site] has an unknown kind "{s.get("kind")}"; the kinds are: {", ".join(sorted(KINDS))}')
    K = KINDS[s['kind']]
    if odd := set(s) - K.keys: raise ValueError(f'[site] has an unknown key "{sorted(odd)[0]}"; a site of the kind "{s["kind"]}" has: {", ".join(sorted(K.keys))}')
    if missing := K.keys - set(s): raise ValueError(f'[site] has no {", ".join(sorted(missing))}')
    if not isinstance(s['water'], str): raise ValueError(f'[site] needs a text for "water", not {s["water"]!r}')
    if s['climate'] not in CLIMATES: raise ValueError(f'[site] has an unknown "climate", {s["climate"]!r}; it can be: {", ".join(CLIMATES)}')
    if 'sea' in K.offers:
        if type(s['places']) is not int or not 1 <= s['places'] <= len(sc['names'].get('sea', [])): raise ValueError('[site] needs a whole number for "places", from 1 to as many as [names] has under "sea"')
        w = s['weight']
        if not (isinstance(w, list) and len(w) == 2 and all(map(num, w)) and 0 <= w[0] <= w[1]): raise ValueError(f'[site] needs two numbers, [least, most], for "weight", not {w!r}')
        if not num(s['drains']) or s['drains'] < 0: raise ValueError(f'[site] needs a number of years for "drains", not {s["drains"]!r}')
    want = set().union(*(keys for k, keys in TRAFFIC.items() if k is None or k in K.offers)); t = sc.get('traffic', {})
    if odd := set(t) - want: raise ValueError(f'[traffic] has an unknown key "{sorted(odd)[0]}"; on a site of the kind "{s["kind"]}" it has: {", ".join(sorted(want))}')
    if missing := want - set(t): raise ValueError(f'[traffic] has no {", ".join(sorted(missing))}')


def needs(what, only, sc):
    """Stop where something is used that this kind of site has not got."""
    if only and only not in KINDS[sc['site']['kind']].offers:
        raise ValueError(f'{what}, which needs a {only}; the site "{sc["site"]["kind"]}" has none')
