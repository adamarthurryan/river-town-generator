"""The fast maps. Households, compounds and events redraw roads, plots and buildings.
Nothing is ever erased: a feature gets an end date, and its successor points back to it."""
import numpy as np, shapely
from shapely import affinity
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union, substring, nearest_points
from skimage.graph import MCP_Geometric
from scipy.ndimage import distance_transform_edt
from skimage.draw import polygon as fillpoly
from .outside import Outside
from .people import People
from .plots import Frame
from .shapes import big, common, footprints, less, within
from . import roads as R, events, fields, land, layers, losses, past, plan, scenario, shore      # plan adds its verbs to those in events, as shore and past do

PARTS = 'house', 'rear', 'over'          # what may stand on a plot, or reach out from it over the lane
APART = 52                               # how far lanes keep from the middle of what stands apart, metres


class Reject(Exception): pass


class Town:
    def __init__(self, seed, river_shift=0, sc=None, tilt=None):
        sc = sc or scenario.load()
        self.seed, self.time, self.least = seed, sc['time'], sc.get('checks', {}).get('houses', 0)          # `least` is the fewest households that make a town worth keeping
        self.coming = [sc, *sc.get('then', [])]; self.peoples = []; self.people = None          # who is still to come, as the scenario gives them; who has held the place; and who holds it now
        self.rng = np.random.default_rng([seed, 5])
        self.agent_rng = np.random.default_rng([seed, 6])           # compounds draw apart from households, so adding an agent shifts less
        self.land = land.make(sc, seed, river_shift, tilt)
        self.f, self.log = [], []
        self.t = self.time['start']
        self.plots, self.roads, self.slots = {}, [], []
        self.bridge = self.wall = self.enclosure = self.gates = None
        self.means_rng = np.random.default_rng([seed, 12]); self.lane_rng = np.random.default_rng([seed, 13]); self.shops = []
        self.dead_ends = None; self.leaving = None; self.remains = []; self.luck = 1.          # the rules of the dead ends that stand; a town that is emptying; and what is left of older ones
        self.charts = {}                         # the maps drawn of each field, for the viewer
        self.founded = {}                        # the last landmark that each event put up, with whose event it is
        self.moved = []                          # where the heart was before, each as [until, place]
        self.landmarks = []; self.kept = (), None                   # what events have put up that stands, such as a market or a hall; and the last answer of `lane_ground`
        self.compounds = []; self.yards = np.zeros((self.land.NY, self.land.NX), bool)
        self.nobuild = None; self.widened = {}
        self.ruins, self.goal = {}, 0            # plots to rebuild after damage
        self.site = Outside('site', sc, seed, self.t, self.time['step']); self.contexts = []          # what comes from outside: from the land, and from each context there has been
        self.adopt(); self.dests = R.lead(self.land, R.destinations(self.land, self.people.naming, self.people.names), self.context.routes)
        self.marsh = []; shore.begin(self)       # the years in which new ground will be dry; and the water, and how well each way in serves the town (`access`)
        self.weigh()
        for line, w, by, pairs in R.tracks(self.land, self.dests):
            self.add_road(LineString(line), 'travellers', self.people.word('track'), w, by=by, pairs=pairs)
        self.pick_heart()

    def adopt(self):
        """The next people to come take the town over: from now on they build, by their own rules, words, layers and events. Whatever stands stays,
        and so do the events and layers of the site, and of the context unless they bring another."""
        if self.people: self.people.end = self.t
        p = self.people = People(self.coming.pop(0), len(self.peoples), self.seed, self.t, self.time['step']); self.peoples.append(p); self.name = p.town
        if p.brings:
            if self.contexts: self.context.end = self.t
            self.contexts.append(p.brings)
        for m in p.maps: self.charts.setdefault(m['field'], [])
        self.dead_ends = p.closed or self.dead_ends; self.size = p.base          # households the town heads for, with what events add
        self.booms, self.slumps = [], []         # what events add to the town's growth, and take from it
        self.waning = False                      # whether people have begun to leave for good

    since = property(lambda self: self.t - self.time['start'])          # years since the town began
    context = property(lambda self: self.contexts[-1])
    def now(self, setting): return self.people.setting(setting, self.t, self.site.layers, self.context.layers)
    def owner(self, e): return self.site if e['part'] == 'site' else self.context if e['part'] == 'context' else self.people          # who an event of today belongs to

    households = property(lambda self: sum(not p['empty'] for p in self.plots.values()))          # plots somebody lives on

    # ---- the record
    def add(self, kind, geom, maker, cause, **kw):
        e = dict(id=len(self.f), kind=kind, start=self.t, end=None, maker=maker, cause=cause, geom=geom, people=self.people.n, **kw)          # `people` is who held the place then: for what people build, who built it
        self.f.append(e); return e
    def close(self, e, why):
        if e['end'] is None: e['end'], e['why'] = self.t, why

    # ---- what stands: landmarks and compounds
    def with_role(self, role):
        """The landmarks and compounds that stand and have a role, oldest first."""
        return sorted((f for f in self.landmarks + self.compounds if role in f['roles']), key=lambda f: f['id'])

    def lose(self, f, why):
        """A landmark or a compound is no more, with the buildings and shops on it. Returns the buildings that stood till now."""
        stood = [b for b in self.f if b['kind'] == 'building' and b.get('plot') == f['id'] and b['end'] is None]
        for e in (*stood, f): self.close(e, why)
        self.landmarks, self.compounds = ([o for o in fs if o is not f] for fs in (self.landmarks, self.compounds)); self.shops = [s for s in self.shops if s['of'] is not f]
        self.fence(); return stood

    def fence(self):
        """The maps of the ground that landmarks and compounds hold, after one was lost or cut."""
        self.yards = shapely.contains_xy(unary_union([c['geom'].buffer(c['margin']) for c in self.compounds]), self.land.XX, self.land.YY); self.kept = (), None; self.stale = True

    def lane_ground(self):
        """The cells of the map where lanes may run: off every landmark that is not open, and far enough from everything that stands `apart`. None if that is all of them."""
        shut = [f for f in self.landmarks if not f['open']]; fs = self.with_role('apart'); ids = tuple(f['id'] for f in shut + fs); L = self.land
        if ids != self.kept[0]:
            off = [shapely.contains_xy(f['geom'].buffer(f['margin']), L.XX, L.YY) for f in shut] + [np.hypot(L.XX - f['c'][0], L.YY - f['c'][1]) <= APART for f in fs]; self.kept = ids, ~np.any(off, axis=0) if off else None
        return self.kept[1]

    # ---- roads
    def add_road(self, line, maker, cause, through=0., kind='road', sides=(1, -1), **kw):
        n = max(1, round(line.length / 110)); made = []; kw['sides'] = sides
        for i in range(n):
            g = substring(line, i / n, (i + 1) / n, normalized=True)
            if g.length < 3: continue
            e = self.add('road', g, maker, cause, through=through, grade=[[self.t, 0]], ring=kind == 'ring', **kw)
            e['cells'] = np.array([self.land.cell(*g.interpolate(s).coords[0]) for s in np.arange(0, g.length + 1, 3)])
            self.roads.append(e); made.append(e); self.make_slots(e, sides=sides)
        if self.remains: past.follow(self, made)
        self.join_roads(); self.stale = True
        if self.walled and self.people.has_word('gate_later'): self.open_gates(line)
        return made

    def open_gates(self, line):
        """A new street that crosses the standing wall gets a small gate there, or the one the wall still lacked, with its name."""
        x = line.intersection(self.wall['geom']); word = self.people.word
        for q in getattr(x, 'geoms', [x]):
            if q.is_empty or any(g['geom'].distance(q) < 8 for g in self.gates): continue
            q = q.centroid; name = shore.gate_at(self, q)
            self.gates.append(self.add('gate' if name else 'postern', q, self.wall['maker'], word('gate_later'), title=name or word('postern')))

    def join_roads(self):
        self.road_union = unary_union([r['geom'] for r in self.roads]); shut = [r for r in self.roads if r.get('closed')]
        self.closed_union = unary_union([r['geom'] for r in shut])
        self.open_union = unary_union([r['geom'] for r in self.roads if not r.get('closed')]) if shut else self.road_union
        if closed := self.people.closed: self.branch_union = unary_union([r['geom'] for r in self.roads if r.get('closed', 0) < closed['branches']])      # what a new dead end may start from

    def make_slots(self, road, g=None, back=None, sides=(1, -1)):
        """Marks out places for plots along both sides of a road, or along another line."""
        g = g or road['geom']; L = g.length; people = self.people; F = people.form
        if back is None: back = (self.dead_ends if road.get('closed') else people.streets)['setback']
        P = lambda s: np.array(g.interpolate(np.clip(s, 0, L)).coords[0])
        def nrm(s):
            t = P(s + 5) - P(s - 5); t /= max(np.hypot(*t), 1e-6); return np.array([-t[1], t[0]])
        W, H = self.land.W, self.land.H; lo, hi = people.plots['width']
        def slot(fr, sd):
            q = fr.box(0, 1, 0, 1)
            if q.geom_type == 'Polygon' and len(q.exterior.coords) == 5 and q.area > F.least:
                c = fr.at(.5, .4)
                if 6 < c[0] < W - 6 and 6 < c[1] < H - 6:
                    self.slots.append(dict(fr=fr, q=q, road=road['id'], c=c, side=sd, front=fr.at(.5, 0),
                                           taste=self.rng.random(), slope=self.land.slope(*c), wet=self.land.wet(*c) + self.land.wet(*fr.at(.5, .1)),
                                           h=self.land.height(*c), used=False, bad=-99))
        if F.ends and road.get('closed'):                                          # a house closes the end, which is where the line starts
            t = P(0) - P(4); t /= np.hypot(*t); n = np.array([-t[1], t[0]]); w, d = self.rng.uniform(lo, hi), self.rng.uniform(*people.plots['depth']); a = P(0) + t * .4
            slot(Frame(a - n * w / 2, a + n * w / 2, a + n * w / 2 + t * d, a - n * w / 2 + t * d), 1)
        for sd in sides:
            s = self.rng.uniform(0, 3); k = 0; depth = self.rng.uniform(*people.plots['depth'])
            while True:
                w = self.rng.uniform(lo, hi)
                if s + w > L: break
                a, b = P(s) + sd * nrm(s) * back, P(s + w) + sd * nrm(s + w) * back
                d = depth + self.rng.uniform(-1.5, 1.5)
                fr = Frame(a, b, b + sd * nrm(s + w) * d, a + sd * nrm(s) * d)
                slot(fr, sd)
                s += w; k += 1
                if self.rng.random() < F.breaks: s += self.rng.uniform(*F.gap); depth = self.rng.uniform(*people.plots['depth'])

    def pick_heart(self, draw=None):
        """The busiest dry ground close to where the town starts; `draw` is weights on fields that count as well."""
        if not self.find_heart(self.land.start, draw): raise Reject('no dry ground where the town would start')

    def move_heart(self):
        """The heart lost its ground, and moves to the best place left. It is measured as the first one was, but from where people trade, if that still stands, or else from the old heart; and homes nearby count,
        a full quarter as much as 180 m less to go. If there is nothing dry within 260 m the next best will do."""
        old = self.heart; near = next((f['c'] for f in self.with_role('trade')), old); self.find_centres()
        for far, clear in ((260, self.land.clear), (np.inf, self.land.clear), (np.inf, -np.inf)):
            if self.find_heart(near, dict(density=2.), far, clear): break
        if self.heart is not old: self.moved.append([self.t, old]); self.lane_tabu[:] = 1

    def find_heart(self, near, draw=None, far=260, clear=None):
        """Puts the heart at the best point of the streets within `far` metres of `near` and `clear` of the water. Returns whether there is one."""
        best = None; L = self.land; k = self.against(); clear = L.clear if clear is None else clear
        for r in self.roads:
            through, _ = self.passing(r, k)
            for s in np.arange(5, r['geom'].length, 10):
                p = np.array(r['geom'].interpolate(s).coords[0]); d = np.hypot(*(p - near))
                if d > far or L.away[L.cell(*p)] < clear: continue
                v = through * .35 - 14 * L.slope(*p) - 2.2 * L.wet(*p) - d / 90
                v += L.promise(*p)
                if draw: v += fields.score(self, draw, [dict(front=p, c=p, road=r['id'], slope=0, wet=0, taste=0)])[0]
                if best is None or v > best[0]: best = (v, p, r, s)
        if best is None: return False
        _, self.heart, self.heart_road, s = best
        g = self.heart_road['geom']; a, b = g.interpolate(max(0, s - 6)), g.interpolate(s + 6)
        self.heart_dir = np.array([b.x - a.x, b.y - a.y]); self.heart_dir /= np.hypot(*self.heart_dir)
        self.side = L.side(*self.heart); return True

    # ---- the wall: the one these people built last, whole or in pieces. `wall` is not a record itself but holds those of its `parts`, with their line together (`geom`; what stood last, once it is gone), the ground
    # it was built round (`area`), how long it was when new (`built`), and its years. A wall with gaps still stands, and is as old as when it was whole; `losses.holds` says when too little is left
    walled = property(lambda self: self.wall is not None and self.wall['end'] is None)

    def set_wall(self, parts):
        """These records are the wall now."""
        gs = [p['geom'] for p in parts]; line = gs[0] if len(gs) == 1 else shapely.MultiLineString(gs)
        if parts and not self.walled: self.wall = dict(start=self.t, end=None, built=line.length, **{k: parts[0][k] for k in ('maker', 'title', 'material', 'area')})
        self.wall.update(parts=parts, geom=line); events.mask_wall(self, line)

    def unwall(self, why, gates):
        """The wall stands no more, nor do its gates (`gates` is why), and the ground along it can be built on."""
        for p in self.wall['parts']: self.close(p, why)
        for g in self.gates: self.close(g, gates)
        self.wall['end'] = self.t; self.nobuild = None; self.stale = True

    # ---- flows: how far is everything, on foot, from the heart
    def survey(self):
        c = self.land.base_cost * 5 + 4; L = self.land
        self.roadmask = np.zeros((L.NY, L.NX), bool); self.roadid = np.zeros((L.NY, L.NX), int)
        for p in self.plots.values():
            rr, cc = p['ras']; c[rr, cc] += 25
        c[self.yards] += 25
        if self.walled: c[self.wallmask] = 4000
        if self.remains: past.going(self, c, 5, 4)
        for r in self.roads:
            k = r['cells']; c[k[:, 0], k[:, 1]] = 1 if self.bridge else np.where(L.water_mask[k[:, 0], k[:, 1]], 1 + L.wait, 1); self.roadmask[k[:, 0], k[:, 1]] = True; self.roadid[k[:, 0], k[:, 1]] = r['id']
        self.travel = c
        self.mcp = MCP_Geometric(c, fully_connected=True)
        self.far, _ = self.mcp.find_costs([self.land.cell(*self.heart)])
        self.far = self.far * L.C
        d, (ri, ci) = distance_transform_edt(~self.roadmask, return_indices=True)
        self.road_d = d * L.C; self.road_far = self.far[ri, ci]; self.nearest = ri, ci
        if closed := self.people.closed:
            shut = np.zeros_like(self.roadmask); self.branch = self.roadmask.copy()
            for r in sorted(self.roads, key=lambda r: -r.get('closed', 0)):                 # streets last, so a junction counts as street
                k = tuple(r['cells'].T); shut[k] = bool(r.get('closed')); self.branch[k] = r.get('closed', 0) < closed['branches']
            self.open_d = distance_transform_edt(~(self.roadmask & ~shut)) * L.C
        self.stale = False

    def pull(self, d):
        """What a place outside weighs in trade today. One that no route leads to weighs what it always did."""
        return d['route']['weight'] * self.now(f'route.{d["route"]["id"]}.weight') if 'route' in d else d['weight']

    def weigh(self):
        """Before tracks are laid: they follow the trade of today. A closed route weighs a little even so, for its place is still there."""
        for d in self.dests:
            if 'route' in d: d['weight'] = max(.05, self.pull(d))

    def against(self):
        """What each place outside weighs today, against what it did when the tracks were laid."""
        return [self.pull(d) / d['weight'] for d in self.dests]

    def passing(self, r, k):
        """Outside traffic on a road today, and how much of it came by each way in other than road, with `k` from `against`. A road keeps the traffic of each pair of places apart (`pairs`),
        and each goes by both its ends. What has no pairs is as it was."""
        w, by = r['through'], r.get('by', {})
        if all(x == 1 for x in k): return w, by
        def now(way):
            ps = [(x, k[i] * k[j]) for (i, j), x in r.get('pairs', {}).items() if self.dests[j]['way'] == way]; return sum(x * f for x, f in ps) / sum(x for x, _ in ps) if ps else 1.
        land = max(0, w - sum(by.values())) * now('road'); by = {way: x * now(way) for way, x in by.items()}; return land + sum(by.values()), by

    def arrives(self, r, k):
        """Outside traffic on a road today, as far as people can get here. It goes from one place outside to another, and counts by the access of the way in at both ends: one end is always by road."""
        through, by = self.passing(r, k); a = self.access; ways = {'road': through - sum(by.values()), **by}
        return (through - sum(x * (1 - a[way]) for way, x in ways.items())) * a['road']

    def traffic(self):
        """Every household walks to the heart; busy ways are widened and paved."""
        n = np.zeros((self.land.NY, self.land.NX)); u = self.now('trade.volume'); against = self.against()
        for p in self.plots.values():
            if p['empty']: continue
            for r, c in self.mcp.traceback(self.land.cell(*p['front'])): n[r, c] += 1
        for r in self.roads:
            if r['end'] is not None: continue
            k = r['cells']; v = float(np.median(n[k[:, 0], k[:, 1]])) * .22 + self.arrives(r, against) * u * self.people.through_weight
            r['flow'] = v; r['walkers'] = float(np.max(n[k[:, 0], k[:, 1]]))
            if self.since % 50 == 0: r.setdefault('hist', []).append([self.t, round(v, 1)])
            g = int(v > 5) + int(v > 14) + int(v > 30)
            if g > r['grade'][-1][1]: r['grade'].append([self.t, g])

    def abandon(self):
        """Lanes nobody settled go back under the plough."""
        used = {p['road'] for p in [*self.plots.values(), *self.compounds]}
        for r in list(self.roads):
            if r['through'] or r['ring'] or r['id'] in used or self.t - r.get('laid', r['start']) < 55 or r.get('walkers', 0) > 0 or r.get('kept'): continue
            if self.land.before is not None and losses.needed(self, r, used): continue          # where streets were cut, others may hang on it
            self.close(r, 'Nobody built here, and it went back to field'); self.roads.remove(r); self.stale = True
        if self.stale: self.join_roads()

    # ---- households
    def emitters(self):
        """Everything that gives off a field: compounds, and plots where a trade is at work."""
        trades = self.people.trades
        return [(c, c['emits']) for c in self.compounds] + [(p, trades[p['trade']].get('emits', {})) for p in self.plots.values() if p['trade'] in trades and not p['empty']]

    def arrive(self, n):
        """The means of n households, 0 to 1: few are rich."""
        return self.means_rng.random(n) ** self.people.agents['household']['few_rich']

    def leaning(self, places):
        """How much better a place suits a household with all the means there are than one of middling means; the poor feel the opposite."""
        return fields.score(self, self.people.agents['household']['lean'], places)

    def short(self, name, more=0):
        """How many more households of a trade the town can keep in work."""
        return round(self.people.trades[name]['share'] * (self.households + more)) - sum(p['trade'] == name and not p['empty'] for p in self.plots.values())

    def free(self):
        return [s for s in self.slots if not s['used'] and s['bad'] < self.t - 40 and self.f[s['road']]['end'] is None] + [p for p in self.plots.values() if p['empty']]

    def handover(self, p):
        """The house is worn out and the plot changes hands. The heirs bid against newcomers, and each offers more the better the
        place suits their means. A trade stays, unless another place would now suit it better by more than moving costs.
        Returns the cause to write on the next house."""
        trades = self.people.trades; a = self.people.agents['household']; name = p['trade']; here = [self.place(p, self.means_rng)]
        if name:
            t = trades[name]; other = np.append(fields.score(self, t['needs'], self.free()), self.offers(t, p['means'])[1])
            if not len(other) or fields.score(self, t['needs'], here)[0] + t['stays'] >= other.max(): return 'Rebuilt on the same plot'
            p['trade'] = None
        m = np.append(self.arrive(a['bidders']), [] if name else p['means'])
        p['means'] = float(m[np.argmax((2 * m - 1) * self.leaning(here)[0] + self.means_rng.normal(0, .5, len(m)))])
        return f'The {trades[name]["title"].lower()} moved to a place that suits the trade better, and a household took the plot' if name else 'Rebuilt on the same plot'

    def offers(self, a, means):
        """The plots a trade with `buys` may buy: those of households poorer than the buyer, who have no trade tied to the place. With each
        the score of the place, less the price."""
        if 'buys' not in a: return [], np.zeros(0)
        ps = [p for k, p in self.plots.items() if p['house'] and not p['trade'] and not p['empty'] and k not in self.ruins and p['means'] < means]
        return ps, fields.score(self, a['needs'], [self.place(p, self.means_rng) for p in ps]) - a['buys']['price']

    def buy_out(self, p, trade, means):
        """The household sells its plot to a trade, which pulls the house down and builds its own. Returns the means of those who must move."""
        old, was = p['house'], p['means']
        for b in PARTS:
            if p[b]: self.close(p[b], self.people.trades[trade]['buys']['why']); p[b] = None
        p.update(trade=trade, means=means); self.build(p, old=old['id']); return was

    def find_centres(self):
        self.centres = np.array([p['c'] for p in self.plots.values() if not p['empty']]).reshape(-1, 2)

    def settle(self, want, low=.95):
        """Up to `want` new households take a place each. First the trades the town is short of, wherever suits them best. Then the
        others: only places that score `low` or more will do for anybody, and the richest choose first."""
        self.find_centres(); free = self.free(); placed = 0; open_ = np.ones(len(free), bool); people = self.people; needs = people.agents['household']['needs']
        def choose(score, trade, means, cause=None):
            while (score := np.where(open_, score, -np.inf)).size and np.isfinite(score.max()):
                i = int(np.argmax(score)); open_[i] = False
                if self.resettle(free[i], trade, means) if 'empty' in free[i] else self.claim(free[i], trade, means, cause): return True
        for name, a in people.trades.items():
            for m in self.arrive(max(0, min(self.short(name, want), want - placed))):
                score = fields.score(self, a['needs'], free); ps, bid = self.offers(a, m)
                if len(ps) and bid.max() > np.where(open_, score, -np.inf).max(initial=-np.inf):          # the seller takes the best place left that will do, or leaves
                    m = self.buy_out(ps[int(np.argmax(bid))], name, m); base = fields.score(self, needs, free)
                    placed += bool(choose(np.where(base >= low, base + (2 * m - 1) * self.leaning(free), -np.inf), None, m, a['buys']['moved'])) if free else 0
                else: placed += bool(choose(score, name, m))
        base = fields.score(self, needs, free); lean = self.leaning(free)
        for m in np.sort(self.arrive(want - placed))[::-1]:
            if not choose(np.where(base >= low, base + (2 * m - 1) * lean, -np.inf), None, m): break
            placed += 1
        return placed

    def blocked(self, q, skip=()):
        near = [p['geom'] for k, p in self.plots.items() if k not in skip and abs(p['c'][0] - q.centroid.x) < 75 and abs(p['c'][1] - q.centroid.y) < 75]
        return self.people.form.union([g for g in near if g.intersects(q)] + self.fixed(q), q)

    def wide(self, g, r):
        """A shape and `r` metres round it, worked out once for shapes that stay as they are."""
        k = id(g), r
        if k not in self.widened: self.widened[k] = g, g.buffer(r)           # keeping g keeps its id from being used again
        return self.widened[k][1]

    def fixed(self, q):
        """Everything but plots that keeps q from being built on."""
        b = [self.wide(c['geom'], .5) for c in self.compounds]
        b.append(self.wide(self.land.water_poly, 5) if self.land.away[self.land.cell(q.centroid.x, q.centroid.y)] < 67 else None)
        near = q.buffer(6); b.append(within(self.open_union, near).buffer(self.people.streets['keep']))
        if not self.closed_union.is_empty: b.append(within(self.closed_union, near).buffer(self.dead_ends['keep']))
        b += [self.wide(f['geom'], f['margin']) for f in self.landmarks]
        if self.nobuild is not None: b.append(self.nobuild)
        if self.remains: b += past.barriers(self, near)
        return [x for x in b if x is not None]

    def claim(self, s, trade, means, cause=None):
        q = s['q']; g = big(q.difference(self.blocked(q))); people = self.people; form, word = people.form, people.word
        fr = s['fr']; u, v = form.touch
        if g is None or g.area < max(form.least, .5 * q.area) or not g.buffer(.3).contains(LineString([fr.at(u, .04), fr.at(v, .04), fr.at(.5, .28)])):
            s['bad'] = self.t; return False
        if self.remains: g = big(past.build_over(self, g, fr))
        s['used'] = True
        r = self.f[s['road']]
        out = self.walled and not self.enclosure.contains(Point(s['c']))
        cause = cause or (people.trades[trade]['cause'] if trade else word('plot_outside' if out else 'plot_ring' if r['ring'] else 'plot_busy' if r.get('flow', 0) > 10
                                                                           else 'plot_closed' if r.get('closed') else 'plot_market' if self.with_role('trade') else 'plot_first'))
        p = self.plot(form.outline(self, q, g, fr), fr, s['road'], 'household', cause, trade=trade, means=means); p['slot'] = s
        self.centres = np.vstack([self.centres, p['c']])
        return True

    def plot(self, g, fr, road, maker, cause, replaces=(), house=None, trade=None, means=0., form=None):
        p = self.add('plot', g, maker, cause, road=road, replaces=list(replaces))
        p.update(fr=fr, front=fr.at(.5, 0), house=None, rear=None, over=None, empty=None, trade=trade, means=means, form=form or self.people.form)
        self.cover(p, g); self.plots[p['id']] = p
        if house: p.update(house)                                     # one that stands there already
        else: self.build(p)
        return p

    def cover(self, p, g):
        """The ground a plot takes, and the map cells under it."""
        x, y = g.exterior.xy; C = self.land.C
        p.update(geom=g, c=np.array(g.centroid.coords[0]), ras=fillpoly(np.array(y) / C - .5, np.array(x) / C - .5, (self.land.NY, self.land.NX)))

    def supply(self, m, x, y):
        """How easily a material is had at a place, 0 to 1: the best source after the haul, or what is brought in from outside."""
        if 'rock' not in m: return 1.
        return max([m['imported'], past.salvage(self, m, x, y)] + [q * np.exp(-haul / m['carry']) for q, haul in self.land.sources(m['rock'], x, y)])

    def material(self, at, means, shun=None):
        """Each material has a pull, which layers change over time, its supply here, and what the household
        can pay. The pulls are shares, so no material ever takes everything.
        `shun` is a property people avoid after damage, such as `burns`."""
        M = self.people.materials; pull = []
        for name, m in M.items():
            pull.append(self.now(f'material.{name}.pull') * self.supply(m, *at) * (1 + m.get('rich', 0) * means) * (m['after_loss'] if m.get(shun) else 1))
        return list(M)[int(np.searchsorted(np.cumsum(pull), self.rng.random() * sum(pull), 'right'))]      # one draw, always

    def made_of(self, b):
        """The properties of the material of a building that stands, as those who built it know it. Newcomers may not know it, also where they put old walls to another use."""
        return next(p.materials[b['material']] for p in reversed(self.peoples[:b['people'] + 1]) if b['material'] in p.materials)

    def build(self, p, cause=None, old=None, shun=None):
        """A house, in the shape its kind of plot asks for and in whatever the household can get and afford."""
        rng, means, a = self.rng, p['means'], self.people.trades.get(p['trade'], {})
        near = fields.centrality(self, dict(front=[p['front']]))[0]; top = self.now('building.max_floors')
        mat = self.material(p['front'], means, shun)
        g = p['form'].house(self, p, near)
        if g is None: return
        h = self.add('building', g, 'household', cause or (f'Built for a {a["title"].lower()}' if a else 'A house for a new household'), plot=p['id'], material=mat, trade=p['trade'],
                     use=a.get('use', 'house'), floors=int(1 + (rng.random() < means + .1 and top > 1) + (rng.random() < means * .7 and top > 2)), replaces=[old] if old else [])
        h['life'] = rng.uniform(*self.people.materials[mat]['life']); p['house'] = h
        if door := p['form'].door(self, p): h['door'] = door
        if self.remains: past.rob(self, h, h['geom'], mat)
        if 'yard' in a and p['form'].yards and p['rear'] is None: self.yard(p, a['yard'], f'The {a["title"].lower()} needs room to work')
        return h

    def age(self):
        """Houses and shops wear out; back yards fill in; plots merge and split."""
        for s in self.shops:
            if s['house'] and self.t - s['house']['start'] > s['house']['life']: self.close(s['house'], 'Worn out and pulled down'); s.update(last=s['house']['id'], house=None)
        self.let()
        rng = self.rng; press = self.households / self.size; merging = self.now('plot.merge_rate'); cover = self.now('lane.cover_rate')
        for k, p in list(self.plots.items()):
            if k not in self.plots or p['empty'] or k in self.ruins: continue
            h = p['house']
            if h is None: self.build(p); continue
            if self.t - h['start'] > h['life']:
                self.close(h, 'Worn out and pulled down')
                near = self.far[self.land.cell(*p['front'])] < 330
                for b in PARTS[1:]:
                    if p[b]: self.close(p[b], 'Cleared with the old house'); p[b] = None
                if near and p['fr'].width > self.people.plots.get('split_over', np.inf) and not p['trade'] and rng.random() < .3 * press: self.split(p, h); continue
                if merging > 0 and not p['trade'] and rng.random() < merging and self.merge(p, h): continue
                cause = self.handover(p); g = p['form'].grow(self, p)
                if g is not None: self.redraw(p, g); cause += ', with the open ground beside it'
                self.build(p, cause, h['id'])
            elif cover > 0 and p['over'] is None and rng.random() < cover * press: self.span(p)
            elif p['form'].yards and p['rear'] is None and self.t - p['start'] > 50 and rng.random() < .05 * press * (2 if self.far[self.land.cell(*p['front'])] < 220 else .6):
                self.yard(p, 'workshop or store', 'The yard is built over as the town fills')

    def yard(self, p, use, cause):
        rng = self.rng; fr = p['fr']; u = rng.choice([0, 1]); a, b = (.06, rng.uniform(.4, .6)) if u else (rng.uniform(.4, .6), .94)
        v = p['hv'] + rng.uniform(0, .06); g = big(fr.box(a, b, v, min(.94, v + rng.uniform(.2, .42))).intersection(p['geom'].buffer(-.3)))
        if g and g.area > 14: p['rear'] = self.add('building', g, 'household', cause, plot=p['id'], material=self.people.plots['yard_material'], use=use, floors=1, replaces=[])

    def span(self, p):
        """The household builds a room over the lane, from its own front to the house across it, if there is one there."""
        people = self.people; r = self.f[p['road']]; fr = p['fr']; v = fr.b - fr.a; w = float(np.hypot(*v)); v = v / w; out = fr.at(.5, 0) - fr.at(.5, 1); out /= np.hypot(*out)
        if r['grade'][-1][1] > 1: return                                                # loaded animals need the height
        n = self.rng.uniform(3, 5); a = fr.a + v * self.rng.uniform(.2, max(.3, w - n - .2)); far = 2 * (self.dead_ends if r.get('closed') else people.streets)['setback'] + 1.2
        q = Polygon([a - out, a + v * n - out, a + v * n + out * far, a + out * far]); near = [o for o in self.plots.values() if o['geom'].distance(q) < 12]
        g = big(q.difference(people.form.union([o['geom'] for o in near]))); end = Point(a + v * n / 2 + out * far)
        if g is None or g.distance(p['geom']) > .1 or not any(o is not p and o['house'] and o['geom'].distance(end) < .3 for o in near): return
        if any(o['over'] and o['over']['geom'].distance(g) < 7 for o in near) or any(c['geom'].intersects(g) for c in self.compounds + self.landmarks): return
        p['over'] = self.add('building', g, 'household', people.word('cover'), plot=p['id'], material=p['house']['material'], use=people.word('cover_use'), floors=1, replaces=[], spans=True)

    def split(self, p, h):
        del self.plots[p['id']]; self.close(p, self.people.word('split')); n = 0
        for f, g in p['form'].halves(p):
            if g and g.area > p['form'].half: self.plot(g, f, p['road'], 'household', 'Half of an older, wider plot', [p['id']], means=self.arrive(1)[0], form=p['form']); n += 1

    def beside(self, p, ok):
        """The first neighbour in the row for which `ok` holds, with the frame and outline of the two plots as one."""
        fr = p['fr']
        for o in self.plots.values():
            if o is p or o['road'] != p['road'] or o['form'] is not p['form'] or not ok(o): continue
            of = o['fr']
            for x, y in ((fr, of), (of, fr)):
                if np.hypot(*(x.b - y.a)) < .6 and x.width + y.width < self.people.plots['join_up_to']:
                    g = big(unary_union([p['geom'].buffer(.15), o['geom'].buffer(.15)]).buffer(-.15))
                    g = g and big(Polygon(g.exterior))                        # no slits left between the two
                    if g and not p['form'].yards: g = less(g, self.people.form.union(self.fixed(g) + [q['geom'] for q in self.plots.values() if q is not p and q is not o and q['geom'].intersects(g)], g))
                    if g and g.interiors: return                              # they reach round somebody else's plot
                    return (o, Frame(x.a, y.b, y.c, x.d), g) if g is not None and g.area >= .93 * (p['geom'].area + o['geom'].area) else None

    def join(self, p, o, f, g, cause, keep=None):
        """Two plots become one. The house of `keep` stays; without it all is pulled down and a new house built."""
        for z in (p, o):
            for b in PARTS:
                if z[b] and z is not keep: self.close(z[b], 'Pulled down when the plots were joined')
            self.close(z, 'Joined to its neighbour'); del self.plots[z['id']]
        self.plot(g, f, p['road'], 'household', cause, [p['id'], o['id']], keep and {k: keep.get(k) for k in PARTS + ('hv',)}, (keep or p)['trade'], (keep or p)['means'], p['form'])

    def merge(self, p, h):
        two = self.beside(p, lambda o: (o['house'] or o['empty']) and not o['trade'])
        if two: self.join(p, *two, 'Two plots bought up and joined')
        return bool(two)

    # ---- plots that lose their household
    def place(self, p, rng):
        """A plot as a place that fields can be read at."""
        L = self.land; c = p['fr'].at(.5, .4); return dict(front=p['front'], c=p['c'], road=p['road'], slope=L.slope(*c), wet=L.wet(*c) + L.wet(*p['fr'].at(.5, .1)), taste=rng.random())

    def vacate(self, p, how):
        """Nobody lives here any more. `how` says when the house falls, and what may become of the plot."""
        p.update(self.place(p, self.rng), empty=how); self.ruins.pop(p['id'], None)
        for z in (p, p['house']):
            if z: z.setdefault('gaps', []).append([self.t, None])

    def resettle(self, p, trade, means):
        """A new household moves into an empty house, or builds on the empty plot."""
        how = p['empty']; changed = p['trade'] != trade; p.update(empty=None, trade=trade, means=means)
        for z in (p, p['house']):
            if z: z['gaps'][-1][1] = self.t
        if not p['house']: self.build(p, f'A new household on a plot left empty by {how["named"]}', p.get('last'))
        elif changed: self.refit(p, how['named'])
        self.centres = np.vstack([self.centres, p['c']]); return True

    def refit(self, p, named):
        """The same walls, put to another use."""
        h = p['house']; a = self.people.trades.get(p['trade'], {}); self.close(h, 'Put to another use')
        n = self.add('building', h['geom'], 'household', f'A new household put a building left empty by {named} to another use', plot=p['id'], material=h['material'], trade=p['trade'],
                     use=a.get('use', 'house'), floors=h['floors'], replaces=[h['id']], **({'door': h['door']} if 'door' in h else {})); n['life'] = h['life'] - (self.t - h['start']); p['house'] = n

    def vacant(self):
        """Empty houses fall down; neighbours buy empty plots; the rest go back to open ground in the end."""
        for k, p in [q for q in self.plots.items() if q[1]['empty']]:
            how = p['empty']; h = p['house']
            if h and self.t >= how['falls']:
                p['last'] = h['id']
                if 'ruin' in how: past.ruin(self, h, how['ruin'])
                for b in PARTS:
                    if p[b]: self.close(p[b], f'Stood empty after {how["named"]}, and was pulled down'); p[b] = None
            two = self.rng.random() < how['joined'] and self.beside(p, lambda o: o['house'] and not o['empty'])
            if two: self.join(p, *two, f'A neighbour bought a plot left empty by {how["named"]}', two[0])
            elif self.t >= how['lapses']:
                for b in PARTS:
                    if p[b]: self.close(p[b], f'Stood empty after {how["named"]}, and was pulled down')
                self.close(p, f'Left empty by {how["named"]}, and went back to open ground'); del self.plots[k]
                if 'slot' in p: p['slot']['used'] = False

    def clear(self, area, why, keep=.62):
        """Someone stronger needs the ground: trim plots, or remove them."""
        self.cut_back(area, why, keep)
        for k, p in list(self.plots.items()):
            if not p['form'].yards or not p['geom'].intersects(area): continue
            g = big(p['geom'].difference(area)); hit = p['house'] and p['house']['geom'].intersection(area).area > 4
            for b in PARTS:
                if p[b] and (g is None or hit or g.area < keep * p['geom'].area or p[b]['geom'].intersects(area)): self.close(p[b], why); p[b] = p[b] if b == 'house' else None
            if g is None or hit or g.area < keep * p['geom'].area: self.close(p, why); del self.plots[k]
            else: p.setdefault('was', []).append([p['start'] if not p.get('was') else p['was'][-1][2], p['geom'], self.t]); p['geom'] = g

    def redraw(self, p, g):
        """The plot changes shape but stays the same plot; what it was is kept."""
        p.setdefault('was', []).append([p['start'] if not p.get('was') else p['was'][-1][2], p['geom'], self.t]); self.cover(p, g)

    def cut_back(self, area, why, keep):
        """The same where a house fills its plot: it is rebuilt on what is left, if that is enough and somebody lives there, or goes."""
        for k, p in list(self.plots.items()):
            if p['form'].yards or p['geom'].intersection(area).area < .3: continue
            g = less(p['geom'], area); g = g and big(common(g, g.buffer(-.4).buffer(.6, join_style='mitre')))      # no thin strip left in front of a shop
            go = g is None or g.area < max(p['form'].half * .8, keep * p['geom'].area); old = p['house']
            for b in PARTS:
                if p[b]: self.close(p[b], why); p[b] = None
            if go: self.close(p, why); del self.plots[k]; continue
            self.redraw(p, g)
            if old and p['empty']: p['last'] = old['id']                                 # nobody lives there to build again
            elif old: self.build(p, 'Rebuilt on the ground that was left', old['id'])

    # ---- compounds: an agent takes one large plot, puts its buildings on it and keeps the rest open
    def act(self):
        """Each agent founds another compound when enough households are without one; one at most in a turn, and none in a turn with an event. Nobody founds anything in a town that people are leaving, or have left."""
        if self.waning: return
        for name, a in self.people.agents.items():
            if a.get('project') != 'compound' or self.log[-1]['year'] == self.t: continue
            n = sum(c['agent'] == name for c in self.compounds); unserved = self.households - n * a['when']['serves']
            if self.agent_rng.random() < a['when']['chance'] * unserved: self.found(name, a, n)

    def found(self, name, a, n):
        """Take the best site: its score, less the price of the plots that must be bought to make room."""
        rng = self.agent_rng; w, d = (rng.uniform(*a['yard'][x]) for x in ('width', 'depth')) if 'yard' in a else (0, 0); k = rng.uniform(*a.get('scale', [1, 1]))
        turn = rng.uniform(-1, 1) * a.get('sway', 0); L = self.land; places = []
        for s in self.slots:
            if self.f[s['road']]['end'] is not None: continue
            v = s['fr'].b - s['fr'].a; v = v / np.hypot(*v); into = s['side'] * np.array([-v[1], v[0]]); c = s['front'] + into * d / 2
            if not (30 < c[0] < L.W - 30 and 30 < c[1] < L.H - 30): continue
            places.append(dict(front=s['front'], c=c, road=s['road'], slope=L.slope(*c), wet=L.wet(*c) + L.wet(*(s['front'] + into * 3)), taste=s['taste'], along=v, into=into))
        self.find_centres(); score = fields.score(self, a['needs'], places); best = None; look = self.ground if 'yard' in a else self.fit
        cost = lambda site: a.get('buys', {}).get('price', 0) * sum(not self.plots[i]['empty'] for i in site[2])      # empty plots go for nothing
        for i in np.argsort(-score)[:None if 'yard' in a else 400]:
            if best and score[i] <= best[0]: break
            site = look(a, places[i], w, d, k, turn)
            if site and (best is None or score[i] - cost(site) > best[0]): best = (score[i] - cost(site), places[i], *site)
        if best is None: return
        _, p, yard, blds, taken = best; cause = a['cause_again'] if n and 'cause_again' in a else a['cause']
        for i in taken:
            q = self.plots.pop(i)
            if 'yard' not in a and 'slot' in q: q['slot'].update(used=False, bad=-99)          # what is left over can be built on again
            for b in PARTS:
                if q[b]: self.close(q[b], a['buys']['why'])
            self.close(q, a['buys']['why'])
        free = [x for x in self.people.names.get(a.get('names'), []) if all(x != c['title'] for c in self.compounds)]
        title = str(rng.choice(free)) if free else name.replace('_', ' ').capitalize()
        e = self.add('compound', yard, a['maker'], cause, title=title, agent=name, road=p['road'], replaces=taken, c=np.array(yard.centroid.coords[0]), emits=a.get('emits', {}), roles=tuple(a.get('roles', ())), margin=6 if 'yard' in a else 1, **({'ground': a['ground']} if 'ground' in a else {}))
        for b, g in zip(a['buildings'], blds):
            h = self.add('building', g, a['maker'], cause, plot=e['id'], material=b['material'], use=b['use'], floors=b.get('floors', 1), replaces=[])
            if self.remains: past.rob(self, h, g, b['material'])
        if self.remains: past.build_over(self, yard)
        self.compounds.append(e)
        self.yards |= shapely.contains_xy(yard.buffer(e['margin']), L.XX, L.YY); self.stale = True
        if 'shops' in a: self.hold(e, self.booths(e, a['shops'], blds, p, rng))
        room = f'{len(taken)} plots are bought and cleared to make room' if len(taken) > 1 else 'One plot is bought and cleared to make room' if taken else 'It takes open ground'
        self.log.append(dict(year=self.t, title=a['title_again'] if n and 'title_again' in a else a['title'], id=name, minor=True, short='' if n else a.get('short', ''),
                             note=f'{title}. {room}, {round(np.hypot(*(e["c"] - self.heart)), -1):.0f} m from the centre.'))

    def ground(self, a, p, w, d, k, turn):
        """The yard, buildings and bought plots at one place, or None if they do not fit. A plot mostly
        inside the yard is bought whole, and the yard bends round the others."""
        P = lambda u, v: p['front'] + p['along'] * u * w + p['into'] * v * d
        q = Polygon([P(-.5, 0), P(.5, 0), P(.5, 1), P(-.5, 1)]); solid = unary_union(self.fixed(q)); yard = big(q.difference(solid))
        if yard is None or yard.area < .85 * q.area: return
        near = {i: o['geom'] for i, o in self.plots.items() if o['geom'].intersects(yard)}
        taken = [i for i, g in near.items() if g.intersection(yard).area > .35 * g.area]
        if len(taken) > a.get('buys', {}).get('most', 0): return
        yard = unary_union([yard] + [near[i].buffer(.4) for i in taken]).buffer(1).buffer(-1)
        yard = big(yard.difference(unary_union([solid] + [o['geom'].buffer(.3) for i, o in self.plots.items() if i not in taken and o['geom'].intersects(yard)])))
        if yard is None or yard.area < .8 * q.area: return
        yard = big(Polygon(yard.exterior).buffer(-2, join_style='mitre').buffer(2, join_style='mitre').intersection(yard))             # no slivers between neighbours
        if yard is None or yard.distance(LineString([P(-.12, 0), P(.12, 0)])) > .5: return                      # it must open on the street
        angle = a['facing'] - 90 + turn if 'facing' in a else np.degrees(np.arctan2(*p['into'][::-1])) + turn       # a compass bearing, or away from the street
        blds = footprints(a['buildings'], angle, scale=k)
        c = yard.centroid; room = yard.buffer(-2)
        for x, y in sorted(((x, y) for x in range(-12, 13, 3) for y in range(-12, 13, 3)), key=lambda o: o[0] ** 2 + o[1] ** 2):
            put = [affinity.translate(g, c.x + x, c.y + y) for g in blds]
            if all(room.contains(g) for g in put): return yard, put, taken

    def fit(self, a, p, w, d, k, turn):
        """The same for an agent without a yard: its ground is cut round its buildings, which may stand askew to the street,
        with a corner on it. All plots they touch are bought, and what is left of those can be built on again."""
        v, into = p['along'], p['into']; angle = a['facing'] - 90 + turn if 'facing' in a else np.degrees(np.arctan2(*into[::-1])) + turn
        blds = footprints(a['buildings'], angle, scale=k); hull = unary_union(blds).convex_hull; e = np.array(hull.exterior.coords); s = -(e @ into)
        at = p['front'] + into * (s.max() + .3) - v * (e[s > s.max() - .5] @ v).mean() * (1 if 'facing' in a else 0); blds, hull = [affinity.translate(g, *at) for g in blds], affinity.translate(hull, *at)
        ground = unary_union([hull.buffer(.5, join_style='mitre'), unary_union([LineString([p['front'] - v * 1.5, p['front'] + v * 1.5]), hull.centroid]).convex_hull])
        form = self.people.form; solid = form.union(self.fixed(ground), ground); near = {i: o['geom'] for i, o in self.plots.items() if o['geom'].intersects(ground)}
        taken = [i for i, g in near.items() if g.intersection(hull).area > 1]
        if len(taken) > a.get('buys', {}).get('most', 0): return
        ground = big(ground.difference(form.union([solid] + [g for i, g in near.items() if i not in taken])))
        if ground is None or ground.distance(Point(p['front'])) > .8 or any(g.difference(ground).area > 1 for g in blds): return
        return ground, [Polygon(g.exterior, g.interiors).intersection(ground) if not ground.contains(g) else g for g in blds], taken

    # ---- shops: small cells along a market street or round a yard, let to one trade or another
    def cell(self, g, front, road, rng):
        """A place for a shop on the ground g."""
        L = self.land; c = np.array(g.centroid.coords[0]); return dict(geom=g, c=c, front=front, road=road, slope=L.slope(*c), wet=2 * L.wet(*c), taste=rng.random(), house=None, trade=None)

    def hold(self, f, cells):
        """A landmark or a compound takes these shops, and they are let."""
        for s in cells: s['of'] = f
        self.shops = self.shops + cells; self.let()

    def booths(self, f, v, blds, p, rng):
        """Places for shops in rows round the inside of a yard, which open on the middle of it. They leave its buildings and the way in from the street free."""
        room = big(f['geom'].buffer(-.2)); ring = shapely.geometry.polygon.orient(room).exterior; room = room.buffer(.1); cells = []; taken = []; s = 0
        solid = unary_union([b.buffer(1.5) for b in blds] + [LineString([p['front'] - p['into'], f['c']]).buffer(2)]); P = lambda s: np.array(ring.interpolate(s).coords[0])
        while (w := rng.uniform(*v['front'])) + s < ring.length:
            a, b, d = P(s), P(s + w - .15), rng.uniform(*v['depth']); t = (b - a) / max(np.hypot(*(b - a)), 1e-6); n = np.array([-t[1], t[0]])
            q, free = (Polygon([a, b, b + n * o, a + n * o]) for o in (d, d + 1.5))          # `free` has room to stand in front of it as well
            if not q.is_valid or not room.contains(q) or q.intersects(solid) or any(q.intersection(y).area + free.intersection(x).area > .05 for x, y in taken): s += .5; continue
            s += w; taken.append((q, free)); cells.append(self.cell(q, (a + b) / 2 + n * d, f['road'], rng))
        return cells

    def let(self):
        """Each empty shop goes to the trade that bids most for it, while that trade wants another. A bid is the score of the place on the trade's own needs."""
        T = {k: a for k, a in self.people.agents.items() if a.get('project') == 'shop'}; empty = [s for s in self.shops if s['house'] is None]
        if not T or not empty: return
        self.find_centres(); names = list(T); want = {k: round(T[k]['share'] * len(self.shops)) - sum(s['trade'] == k and s['house'] is not None for s in self.shops) for k in names}
        bid = np.array([fields.score(self, T[k]['needs'], empty) for k in names]) + self.means_rng.normal(0, .25, (len(names), len(empty))); done = set()
        for strict in (True, False):
            for i in np.argsort(-bid, axis=None):
                k, j = np.unravel_index(i, bid.shape); a = T[names[k]]; s = empty[j]
                if j in done or strict and want[names[k]] <= 0: continue
                done.add(j); want[names[k]] -= 1; mat = self.material(s['front'], .6); old = s.get('last')
                h = self.add('building', s['geom'], s['of']['maker'], a['cause'], plot=s['of']['id'], material=mat, use=a['use'], floors=1, replaces=[old] if old is not None else [], shop=names[k])
                h['life'] = self.means_rng.uniform(*self.people.materials[mat]['life']); s.update(house=h, trade=names[k])

    # ---- lanes: cut into the deepest land that has no way in
    def lane(self):
        reach = 85 + 6.5 * np.sqrt(self.households); L = self.land; people = self.people; N = people.lanes
        v = np.minimum(self.road_d, N['deepest']) * np.exp(-self.road_far / reach) * (self.road_d > N['gap']) * (L.sl < .2) * ~L.flood * (L.away > N['bank'])
        v = v * (self.road_far < 2.1 * reach)
        if self.walled: v = v * np.where(self.inside, 1.7, .8)
        if (far := self.lane_ground()) is not None: v = v * far
        v = v * self.lane_tabu * ~self.yards
        if self.remains and past.reopen(self, v): return True
        if v.max() < 9 * N['gap'] / 44: return False
        return self.cut(*np.unravel_index(int(np.argmax(v)), v.shape), people.word('lane'), bool(people.closed) and self.lane_rng.random() < people.closed['share'])

    def way(self, name, a):
        """A trade that is short of people opens a lane to ground nobody can reach yet, if that would suit it better than any free place by `lane`."""
        L = self.land; shape, part, at = fields.ground(self); gap = self.road_d[part]
        v = fields.weigh(self, a['needs'], at).reshape(shape)
        N = self.people.lanes; ok = (gap > N['gap']) & (gap < N['farthest']) & (L.sl[part] < .2) & (L.to_water[part] > N['bank']) & (self.lane_tabu[part] > 0) & ~self.yards[part]
        if (far := self.lane_ground()) is not None: ok &= far[part]
        if self.nobuild is not None: ok &= ~shapely.contains_xy(self.nobuild, at['c']).reshape(shape)
        v = np.where(ok, v, -np.inf); free = fields.score(self, a['needs'], self.free())
        if v.max() < (free.max() if len(free) else -np.inf) + a['lane'] or not ok.any(): return False
        r, c = np.unravel_index(int(np.argmax(v)), shape); k = part[0]
        return self.cut(k.start + r * k.step, k.start + c * k.step, self.people.word('lane_trade', trade=a['title'].lower()))

    def nook(self, want):
        """Newcomers may lay out a dead end together, on ground behind the streets, if a home there would suit them better by `bid`
        than the last of the free places they would otherwise take. Now and then (1 - `share`) they open a through street instead."""
        L, people = self.land, self.people; N, D, C = people.lanes, people.closed, L.C; built = self.roadmask | self.yards | L.water_mask
        for p in self.plots.values(): built[p['ras']] = True
        room = distance_transform_edt(~built) * C
        ok = (self.road_d > N['gap']) & (self.road_d < N['deepest']) & (room > D['room']) & (L.sl < .2) & (L.to_water > N['bank']) & (self.lane_tabu > 0)
        if (far := self.lane_ground()) is not None: ok &= far
        if self.nobuild is not None: ok &= ~shapely.contains_xy(self.nobuild, L.XX, L.YY)
        k = np.argwhere(ok)
        if not len(k): return False
        k = k[np.argsort(self.road_far[tuple(k.T)])[:1200]]; needs = people.agents['household']['needs']; self.find_centres()
        v = fields.weigh(self, needs, fields.behind(self, k)); free = np.sort(fields.score(self, needs, self.free()))[::-1]; i = int(np.argmax(v))
        if len(free) and v[i] < free[min(want, len(free)) - 1] + D['bid']: return False
        return self.cut(*k[i], None, self.lane_rng.random() < D['share'])

    def cut(self, r, c, cause, closed=False):
        """A lane from the nearest street to a point on the map, and on to a street on the far side if there is one, unless the
        people who lay it out want it closed. A closed lane goes round houses, and belongs to those who live on it."""
        L = self.land; people = self.people; N, D = people.lanes, people.closed; p = ((c + .5) * L.C, (r + .5) * L.C); most = D['longest'] if closed else 60
        cost = L.base_cost.copy(); house = 60 if closed else 3 if people.form.yards else 12
        for q in self.plots.values(): cost[q['ras']] += 0 if q['empty'] and not closed else house
        if self.remains: past.going(self, cost)
        if (far := self.lane_ground()) is not None: cost[~far] = 300
        cost[self.yards] = 300
        if self.walled: cost[self.wallmask] = 4000
        m = MCP_Geometric(cost, fully_connected=True); d, _ = m.find_costs([(r, c)])
        k = np.argwhere(self.branch if closed else self.roadmask); dd = d[k[:, 0], k[:, 1]]; vec = (k - [r, c]) / np.maximum(1, np.hypot(*(k - [r, c]).T))[:, None]
        i = int(np.argmin(dd)); away = vec @ vec[i] < -.35
        ends = [i]
        if away.any() and not closed:
            j = int(np.where(away)[0][np.argmin(dd[away])])
            if dd[j] < 60: ends.append(j)
        self.lane_tabu[np.hypot(L.XX - p[0], L.YY - p[1]) < 28 * N['gap'] / 44] = 0
        if dd[i] > most: return False
        half = [self.trim(m.traceback(tuple(k[e])), closed) for e in ends]
        pts = half[0][::-1] + (half[1][1:] if len(half) > 1 else [])
        if len(pts) < 2: return False
        a = R.smooth(pts, N['bend'])
        if self.remains and not closed: a = past.snap(self, a)
        line = LineString(a)
        if line.length < N['shortest'] or line.intersects(L.water_poly) or any(line.distance(c['geom']) < (D if closed else people.streets)['setback'] - .2 for c in self.compounds + [f for f in self.landmarks if not f['open']]): return False
        if closed:
            q = line.buffer(D['keep'])
            if line.length > most or any(o['geom'].intersection(q).area > 5 for o in self.plots.values()): return False
            if self.nobuild is not None and self.nobuild.intersects(line) or any(f['geom'].intersection(line).length > 4 for f in self.landmarks): return False
            off = min((r for r in self.roads if r.get('closed', 0) < D['branches']), key=lambda r: r['geom'].distance(Point(a[0])))
            self.clear(q, people.word('lane_cut'))
            self.add_road(LineString(a[::-1]), D['maker'], D['cause'], closed=1 + off.get('closed', 0), title=D['title']); return True
        self.clear(line.buffer(people.streets['cut']), people.word('lane_cut'))
        self.add_road(line, 'household' if len(self.plots) < 60 else 'ruler' if self.rng.random() < .25 else 'households together', cause or people.word('lane'))
        return True

    def link(self, p, must, to=None):
        """The easiest way from a place to the nearest street (or the nearest of those in `to`), going round houses if it can. What is in the way is cleared. None if there is none on dry ground. One there `must`
        be may go through a wall or a yard, and if the easiest way clips the water it is sought again a little further off, and at last not made smooth."""
        L = self.land; q = nearest_points(to or self.road_union, Point(p))[0]; q = np.array([q.x, q.y]); water = L.water_poly.difference(L.crossing); g = LineString([p, q])
        if np.hypot(*(q - p)) < 4: return None
        if np.hypot(*(q - p)) > 14:
            cost = L.base_cost.copy()
            for o in self.plots.values(): cost[o['ras']] += 12 if must else 40
            cost[self.yards] = 300
            if self.walled: cost[self.wallmask] = 300
            def way(cost, s): pts = L.xy(L.route(p, q, cost)[0]); pts[0], pts[-1] = p, q; return LineString(R.smooth(pts, s) if s else pts)
            g = way(cost, 3)
            if must and g.intersects(water): off = np.where((L.to_water < 9) & (cost < 200), cost + 200, cost); g = next((g for s in (3, 1, 0) if not (g := way(off, s)).intersects(water)), g)
        if g.intersects(water) or any(c['geom'].distance(g) < 3 for c in self.compounds) and not must: return None
        self.clear(g.buffer(self.people.streets['cut']), self.people.word('lane_cut')); return g

    def trim(self, cells, closed=False):
        C = self.land.C; out = [((c + .5) * C, (r + .5) * C) for r, c in cells]
        q = nearest_points(self.branch_union if closed else self.road_union, Point(out[-1]))[0]
        return [o for o in out if np.hypot(o[0] - q.x, o[1] - q.y) > (3 if closed else 6)] + [(q.x, q.y)]

    # ---- events: what happens and when is in the scenario, and the verbs that carry it out in events.py
    def outside(self):
        return sum(not self.enclosure.contains(Point(p['c'])) for p in self.plots.values() if not p['empty']) / max(1, self.households)

    def events(self):
        """The first event whose conditions hold and whose chance comes up; one at most in a turn. Each happens once, but for what may be founded again (`events.again`)."""
        for e in self.people.events:
            owner = self.owner(e); fate = owner.fates[e['id']]          # asked before it happens, since it may bring another people or context
            do = events.again(self, e, owner) if e['id'] in owner.done else e['do']; told = len(self.log)
            if not do or not fate.ready(self, e, owner): continue
            try: title, note, spared = events.happen(self, e, fate.rng, do)
            except events.Impossible: continue
            if spared: owner.spared.add(e['id'])
            owner.done.setdefault(e['id'], self.t); self.log.insert(told, dict(year=self.t, title=title, note=note, id=e['id'], short=e.get('short', ''), part=e['part'])); return

    name_gate = lambda self, name: shore.name_gate(self, name)
    old_circuit = lambda self: past.old_circuit(self) if self.remains else None
    def mend(self):
        """What stood of the old wall is part of the new one."""
        ids = []
        for e in past.of(self, 'oldwall'): ids.append(e['id']); past.lose(self, e, 'Mended, and part of the new wall')
        return ids

    def rebuild(self):
        """Owners of ruined houses build again, a few each turn."""
        for k, r in list(self.ruins.items()):
            p = self.plots.get(k)
            if p is None or p['house']: del self.ruins[k]; continue
            if self.rng.random() < r['chance']: del self.ruins[k]; self.build(p, r['cause'], p.get('last'), r['shun'])

    # ---- what the land does by itself, and ground that comes and goes
    def nature(self):
        """The land has its turn. Each kind of report from it goes to one method, which does not know what kind of land it is."""
        reports = self.land.turn(self.t)
        if any(y <= self.t for y in self.marsh): self.marsh = [y for y in self.marsh if y > self.t]; self.soak()
        for r in reports: {land.Gained: self.gained, land.Lost: self.lost_ground, land.Access: self.reached}[type(r)](r)

    def gained(self, r):
        """There is new ground, from nature or because people asked for it. It is recorded, and can be built on once it is dry."""
        shore.chart(self, r.maker, r.cause)
        for g in getattr(r.area, 'geoms', [r.area]) if r.title else ():
            if g.area > 120: self.add('ground', g, r.maker, r.cause, title=r.title, dry=r.dry)
        if r.dry is not None: self.marsh.append(r.dry)
        self.soak()

    def lost_ground(self, r, leave=0.):
        """Ground is gone, with whatever stood on it. An event that asked for it says which share of those who lose their home will `leave` for good; when the land did it by itself, nobody does."""
        return losses.take(self, r, leave)

    def reached(self, r):
        """People come in better or worse than before by one way."""
        shore.strand(self, r); self.access = shore.access(self)

    def soak(self):
        """The ground has changed: which places for plots flood now, and the ways people walk."""
        L = self.land; self.stale = True
        for s in self.slots: s.update(wet=L.wet(*s['c']) + L.wet(*s['fr'].at(.5, .1)))

    # ---- the loop
    def run(self):
        T_, rng, word = self.time, self.rng, self.people.word; self.lane_tabu = np.ones((self.land.NY, self.land.NX)); self.survey(); self.traffic()
        self.log.append(dict(year=self.t, title=word('founded'), note=word('founded_note'), id='found'))
        for t in range(T_['start'], T_['end'] + 1, T_['step']):
            self.t = t
            self.nature()
            if self.leaving or self.remains: past.turn(self)
            quiet = self.waning and not self.plots and not self.stale
            if quiet:                                      # all have left for good, so only an event can change anything
                self.events()
                if not self.stale: continue
                self.survey(); self.traffic()
            fields.appraise(self)
            if t > T_['start']: self.rebuild(); self.vacant(); self.age()

            if not quiet: self.events()
            self.act()
            people = self.people; grows = people.growth                    # asked after the events, since one may have brought another people
            goal = 5 + people.base / (1 + np.exp(-(t - grows['mid']) / grows['width']))
            goal += sum(min(n, rate * (t - t0)) for t0, n, rate in self.booms)
            for t0, n, years, kept in self.slumps: x = min(1, (t - t0) / years); goal -= n * (1 - (1 - kept) * x * x * (3 - 2 * x))      # slow at first, then faster
            self.goal = goal
            if self.since % 15 == 5: self.abandon()
            if self.stale: self.survey()
            want = int(round(goal - self.households + rng.uniform(-1, 1)))
            if want > 0:
                if any(self.short(n, want) > 0 and self.way(n, a) for n, a in people.trades.items() if 'lane' in a): self.survey(); self.traffic()
                for _ in range(3):                                                 # dead ends, where people want them
                    if not people.closed or not self.nook(want): break
                    self.survey(); self.traffic()
                got = self.settle(min(want, 22))
                for _ in range(3):
                    if got >= want * .75 or len(self.plots) < 22: break
                    if self.lane(): self.survey(); self.traffic(); got += self.settle(min(want - got, 14))
                if got < want: self.settle(min(want - got, 14), -.2)      # poorer ground, if there is no better
            if self.since % 10 == 0 or self.stale: self.survey()
            self.traffic()
            if self.since % 50 == 0 or t == T_['end']:
                for m in people.maps: self.charts[m['field']].append([t, fields.chart(self, m['field'], *m['range'])])
        self.check()
        return self

    @property
    def eras(self):
        """The layers that reached this town, oldest first. Where peoples or contexts follow one another, only those that began in their time."""
        first, many = self.time['start'], len(self.peoples) > 1
        return sorted([l for h in (self.site, *self.contexts, *self.peoples) for l in h.layers.order
                       if not many or (h.start == first or l['start'] > h.start) and l['start'] < (h.end or self.time['end'] + 1)], key=layers.age)

    @property
    def closing(self):
        """What the reader is asked at the end: from the last event to happen that has something to ask, or the people's own. One that hit nothing has nothing to ask."""
        for p in self.peoples:                     # one people after another is the first thing to ask about
            if p.asked: return p.asked
        told = {(l['id'], l['year']): i for i, l in enumerate(self.log)}          # the order in which things happened
        asks = {told[e['id'], y]: e['closing'] for e in p.events if 'closing' in e and e['id'] not in (o := self.owner(e)).spared and (y := o.done.get(e['id'])) is not None}
        return asks[max(asks)] if asks else p.closing

    def check(self):
        """Any history will do, as long as it leaves a town that can be read. Say why if not, and let the caller reroll."""
        if self.households < self.least: raise Reject(f'only {self.households} houses')
        L = self.land; water = L.water_poly if L.gone is None else L.water_poly.difference(L.gone.buffer(1))          # old lanes may lie under water that came later
        for q in self.f:
            if q['kind'] == 'road' and not q['through'] and q['geom'].intersects((water if q['end'] else L.water_poly).difference(L.crossing)): raise Reject('a lane crosses open water')
