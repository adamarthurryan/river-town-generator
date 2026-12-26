"""The slow maps: height, river, rock. Agents never read these arrays directly;
they ask questions through the methods at the bottom of Land."""
import numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from scipy.ndimage import gaussian_filter
from skimage.graph import route_through_array, MCP_Geometric
from . import scenario

class Land:
    def __init__(self, seed, river_shift=0, size=(1500, 1100, 5), rock=None, tilt=None):
        # map size in metres and cell size in metres, from the scenario's [map]
        self.W, self.H, self.C = W, H, C = size
        self.NX, self.NY = NX, NY = W // C, H // C
        self.XX, self.YY = XX, YY = np.meshgrid((np.arange(NX) + .5) * C, (np.arange(NY) + .5) * C)
        noise = self.noise
        rng = np.random.default_rng([seed, 1])
        self.rng = rng
        self._river(np.random.default_rng([seed, 2]), river_shift)
        self.flow = 1 if np.random.default_rng([seed, 11]).random() < .5 else -1       # which way the river runs along its line
        d = self.river_d
        away = 1 - np.exp(-(d / 300) ** 1.7)
        hills = noise(rng, [(190, 1), (85, .45), (35, .1)])
        # one bluff close to the river: a place a ruler would notice
        t = rng.uniform(.36, .64); s = rng.choice([-1, 1])
        p = self.river.interpolate(t, True); q = self.river.interpolate(t + .01, True)
        n = np.array([-(q.y - p.y), q.x - p.x]); n = n / np.hypot(*n) * s
        self.bluff = np.array([p.x, p.y]) + n * rng.uniform(150, 210)
        bl = np.exp(-(((XX - self.bluff[0]) ** 2 + (YY - self.bluff[1]) ** 2) / 85 ** 2))
        h = 2.2 + 25 * away + np.clip(hills, -1.2, 3) * 13 * away + 15 * bl
        h = np.maximum(h, 1.6 + d / 120)
        self.h = np.where(d < self.river_w / 2, 0, h)
        smooth = gaussian_filter(np.where(d < self.river_w / 2, 2, h), 1.2)
        gy, gx = np.gradient(smooth, C)
        self.sl = np.hypot(gx, gy)
        # rock is stored as the surfaces between layers, tilted across the map; the direction is
        # always drawn, so setting it by hand leaves the rest of the land as it was
        rock = rock or scenario.load()['rock']; self.layers = rock['layers']
        a = rng.uniform(0, 2 * np.pi)
        if tilt is not None: a = np.radians(tilt - 90)                 # compass bearing the layers rise towards
        tilt = ((XX - W / 2) * np.cos(a) + (YY - H / 2) * np.sin(a)) * rock['tilt']
        self.rock_top = [l['top'] + tilt for l in self.layers[:-1]]
        self.rock = sum(((self.h > top).astype(int) for top in self.rock_top), np.zeros((NY, NX), int))
        self.flood = (self.h < 4.6) & (d < 200)
        self.wood = noise(rng, [(75, 1), (25, .5)]) + self.sl * 5 + (d > 260) * .3
        self.base_cost = 1 + np.minimum((self.sl * 13) ** 2, 60) + 1.6 * self.flood
        self.base_cost[self.water_mask] = 500
        self.base_cost *= np.exp(noise(rng, [(45, .22), (15, .12)]))   # going is never uniform
        self.base_cost[:6] += 5; self.base_cost[-6:] += 5; self.base_cost[:, :6] += 5; self.base_cost[:, -6:] += 5
        self._crossing()
        self._haul()

    def noise(self, rng, scales):
        out = np.zeros((self.NY, self.NX))
        for s, a in scales:
            g = gaussian_filter(rng.standard_normal((self.NY + 200, self.NX + 200)), s / self.C)[100:-100, 100:-100]
            out += a * g / g.std()
        return out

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
        self.river_poly = unary_union([LineString(self.pts[i:i + 2]).buffer(wv[i] / 2) for i in range(len(t) - 1)]).simplify(.4)
        P = shapely.points(self.XX, self.YY)
        self.river_d = shapely.distance(P, self.river)
        k = np.clip(shapely.line_locate_point(self.river, P, normalized=True) * (len(t) - 1), 0, len(t) - 1).astype(int)
        self.river_w = wv[k]
        self.river_s = shapely.line_locate_point(self.river, P)          # metres along the river
        self.water_mask = self.river_d < self.river_w / 2 + 1

    def _crossing(self):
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
        self.ford, self.ford_n, self.ford_w = p, n, w
        self.ford_line = LineString([p - n * (w / 2 + 9), p + n * (w / 2 + 9)])
        for u in np.linspace(-1, 1, 60):
            self.base_cost[self.cell(*(p + n * u * (w / 2 + 9)))] = 4

    def _haul(self):
        """Cost of carting from the nearest outcrop of each rock layer, in metres of level going.
        Loads go over the ground, so hills count against them and the river is crossed at the ford.
        River silt buries the rock on flood land, so nothing is dug there."""
        bare = ~self.flood & ~self.water_mask; self.haul = []
        for i in range(len(self.layers)):
            at = np.argwhere((self.rock == i) & bare)
            self.haul.append(MCP_Geometric(self.base_cost, fully_connected=True).find_costs(at)[0] * self.C if len(at) else np.full_like(self.h, np.inf))

    # ---- questions agents may ask
    def cell(self, x, y): return int(np.clip(y // self.C, 0, self.NY - 1)), int(np.clip(x // self.C, 0, self.NX - 1))
    def height(self, x, y): return self.h[self.cell(x, y)]
    def current(self, every=190):
        """Points along the river and the way it runs there, as an angle in radians."""
        out = []
        for s in np.arange(every / 2, self.river.length, every):
            a, b = (self.river.interpolate(s + k * self.flow) for k in (-6, 6)); out.append(((a.x + b.x) / 2, (a.y + b.y) / 2, float(np.arctan2(b.y - a.y, b.x - a.x))))
        return out
    def slope(self, x, y): return self.sl[self.cell(x, y)]
    def wet(self, x, y): return bool(self.flood[self.cell(x, y)])
    def sources(self, prop, x, y):
        """Rock layers that yield something (`stone`, `clay`): how good it is, and how far to cart it here."""
        c = self.cell(x, y); return [(l[prop], float(h[c])) for l, h in zip(self.layers, self.haul) if l.get(prop)]
    def bank(self, x, y): return 1 if np.dot(np.array([x, y]) - self.near_river(x, y), self.ford_n) > 0 else -1
    def near_river(self, x, y):
        q = self.river.interpolate(self.river.project(Point(x, y))); return np.array([q.x, q.y])
    def route(self, a, b, cost):
        return route_through_array(cost, self.cell(*a), self.cell(*b), fully_connected=True, geometric=True)
    def xy(self, cells): return np.array([[(c + .5) * self.C, (r + .5) * self.C] for r, c in cells])
