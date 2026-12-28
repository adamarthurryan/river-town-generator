"""Plot forms: how a street edge is cut into plots, and how a house stands on one. The scenario chooses the form
in [plots]; the shapes are here, and the sizes and tendencies are its data.

strips      long plots that hang from a street: a house on the front, a yard behind it that may be built over
courtyards  compact plots wall to wall, with a house round an open court. A plot takes in the scraps of ground
            left beside it, so plots fill a block to its core"""
import numpy as np, shapely
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from .shapes import big, common, joined, less, minus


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


class Strips:
    keys = set()                              # what [plots] must hold besides KEYS, and `yard_material` where yards are built over
    least, half = 90, 60                      # square metres: the smallest plot, and the smallest half of one
    breaks, gap = .12, (2.5, 5)               # how often a row of plots stops, and the metres left open there
    touch = .15, .85                          # the part of the front that must lie on the street
    detail = .08                              # metres an outline may be off by in the exported file
    ends, yards = False, True                 # whether a plot closes the end of a lane, and whether yards are built over

    def __init__(self, plots): self.p = plots

    union = staticmethod(lambda gs, by=None: unary_union(gs))

    def outline(self, T, q, g, fr): return g
    def grow(self, T, p): return None

    def house(self, T, p, near):
        """On the street front, across most of the plot; away from the centre it may stand back a little."""
        fr, rng = p['fr'], T.rng
        d = min(rng.uniform(8, 13.5) / fr.depth, .5); v = 0 if near > .25 else rng.uniform(0, .1)
        i = min(.09, .5 / fr.width) if near > .3 else .11
        g = big(fr.box(i, 1 - i, v, v + d).intersection(p['geom'].buffer(-.25)))
        if g is None or g.area < 22: return
        p['hv'] = v + d; return g

    def door(self, T, p): return None

    def halves(self, p):
        fr = p['fr']
        for u0, u1 in ((0, .5), (.5, 1)):
            f = fr.sub(u0, u1); yield f, big(p['geom'].intersection(f.box(-.02 if u0 == 0 else 0, 1 if u0 == 0 else 1.02, -.05, 1.1)))


class Courtyards:
    keys = {'court', 'wing', 'fill', 'doors'}
    least, half = 45, 45
    breaks, gap = .3, (0, 0)
    touch = .3, .7
    detail = .15
    ends, yards = True, False
    union = staticmethod(joined)

    def __init__(self, plots): self.p = plots

    def outline(self, T, q, g, fr, own=None, most=.5):
        """The plot, with the scraps beside it that are too narrow for anybody else: up to `fill` metres between it and the
        next plot, street or yard, and together no more than the share `most` of the plot."""
        r = self.p['fill'] / 2; g = big(shapely.set_precision(g, .01)); x, y = g.centroid.x, g.centroid.y
        around = [o['geom'] for o in T.plots.values() if o is not own and abs(o['c'][0] - x) < 60 and abs(o['c'][1] - y) < 60 and o['geom'].distance(g) < 2 * r]
        fixed = joined(T.fixed(g.buffer(2 * r)) + around, g.buffer(4 * r)); near = common(fixed, g.buffer(4 * r))
        shut = joined([near, g]).buffer(r, join_style='mitre').buffer(-r, join_style='mitre')
        scraps = common(minus(minus(shut, near), g), g.buffer(2 * r)); room = most * g.area; got = []
        for s in sorted((s for s in getattr(scraps, 'geoms', [scraps]) if s.geom_type == 'Polygon' and s.area > .3), key=lambda s: s.area):
            if s.area < room and s.buffer(.05).intersection(g).area > .05: got.append(s); room -= s.area
        if not got: return g
        w = less(joined([s.buffer(.06) for s in got] + [g]), fixed)
        w = w and less(big(Polygon(w.exterior).buffer(-.5, join_style='mitre').buffer(.5, join_style='mitre')), fixed)       # no spikes
        if w is None or any(Polygon(h).area > 1 for h in w.interiors): return g        # it would reach round somebody else's plot
        return w if w.area >= g.area * .97 else g

    def grow(self, T, p):
        """When a house is rebuilt it takes in what scraps are left beside it, so in the end a block is full."""
        g = self.outline(T, p['geom'], p['geom'], p['fr'], p, .3)
        return g if g.area > p['geom'].area + 3 and g.area < 1.3 * self.p['width'][1] * self.p['depth'][1] else None

    def house(self, T, p, near):
        """The whole plot is built on, round a court open to the sky. Where the wings would be thinner than `wing` metres, there is no court."""
        g = big(p['geom'].buffer(-.12, join_style='mitre')); rng = T.rng; share = rng.uniform(*self.p['court']); lean = rng.uniform(-.8, .8, 2)
        if g is None or g.area < 22: return
        g = Polygon(g.exterior); fr = p['fr']; inner = big(g.buffer(-self.p['wing'], join_style='mitre'))
        if inner is None or inner.area < 5: return g
        c = inner.centroid if inner.contains(inner.centroid) else inner.representative_point()
        k = np.clip(np.sqrt(fr.width / fr.depth), .75, 1.33); s = np.sqrt(share * g.area); v = fr.b - fr.a
        court = affinity.rotate(box(-s * k / 2, -s / k / 2, s * k / 2, s / k / 2), np.degrees(np.arctan2(v[1], v[0])), origin=(0, 0))
        court = big(affinity.translate(court, c.x + lean[0], c.y + lean[1]).intersection(inner))
        return g if court is None or court.area < 5 else Polygon(g.exterior, [court.exterior])

    def door(self, T, p):
        """The place on the front that is furthest from the doors across the way; `doors` metres to one side is as good as any."""
        fr = p['fr']; edge = p['geom'].exterior; n = fr.b - fr.a; n = n / np.hypot(*n); mid = fr.at(.5, 0); other = []
        for o in T.plots.values():
            if o is p or not o['house'] or 'door' not in o['house']: continue
            v = np.array(o['house']['door']) - mid
            if abs(v @ np.array([-n[1], n[0]])) > 1 and np.hypot(*v) < fr.width / 2 + 8: other.append(v @ n)
        def worth(u):
            x = (u - .5) * fr.width; return min([abs(x - o) for o in other] + [self.p['doors']]) - .05 * abs(x)
        u = max(np.linspace(.12, .88, 14), key=worth); d = edge.interpolate(edge.project(Point(fr.at(u, 0))))
        return [round(d.x, 2), round(d.y, 2)]

    def halves(self, p):
        """Two houses side by side, each with its own door; whatever shape the plot has, it is cut from front to back."""
        fr = p['fr']; m, k = fr.at(.5, 0), fr.at(.5, 1); v = (k - m) / np.hypot(*(k - m)); s = np.array([v[1], -v[0]])
        if (fr.a - m) @ s < 0: s = -s
        for u0, u1, w in ((0, .5, s), (.5, 1, -s)):
            side = Polygon([m - v * 60, m + v * 60, m + v * 60 + w * 60, m - v * 60 + w * 60]); yield fr.sub(u0, u1), big(common(p['geom'], side))


FORMS = {'strips': Strips, 'courtyards': Courtyards}
KEYS = {'form', 'width', 'depth', 'join_up_to'}               # `split_over` may be left out: then no plot is split
STREETS = {'setback', 'keep', 'cut', 'widths'}
LANES = {'gap', 'deepest', 'farthest', 'shortest', 'bend', 'bank'}
CLOSED = {'share', 'setback', 'keep', 'longest', 'room', 'bid', 'branches', 'title', 'maker', 'cause'}


def check(sc, before=()):
    """Stop on an unknown plot form, and on any key of the plots, streets or lanes that is misspelt or missing. `before` are the peoples who came first, whose plots may still be there."""
    num = lambda x: type(x) in (int, float)
    def table(name, d, must, may=(), texts=(), ranges=()):
        if not isinstance(d, dict): raise ValueError(f'there is no [{name}]')
        if odd := set(d) - set(must) - set(may): raise ValueError(f'[{name}] has an unknown key "{sorted(odd)[0]}"; the keys are: {", ".join(sorted(set(must) | set(may)))}')
        if missing := set(must) - set(d): raise ValueError(f'[{name}] has no {", ".join(sorted(missing))}')
        for k, v in d.items():
            if k in ('form', 'widths', 'closed', 'old'): continue
            if k in texts:
                if not isinstance(v, str): raise ValueError(f'[{name}] needs a text for "{k}", not {v!r}')
            elif k in ranges:
                if not (isinstance(v, list) and len(v) == 2 and all(map(num, v)) and 0 <= v[0] <= v[1]): raise ValueError(f'[{name}] needs two numbers, [least, most], for "{k}", not {v!r}')
            elif not num(v) or v < 0: raise ValueError(f'[{name}] needs a number, 0 or more, for "{k}", not {v!r}')
    form = sc.get('plots', {}).get('form')
    if form not in FORMS: raise ValueError(f'[plots] has an unknown form "{form}"; the forms are: {", ".join(sorted(FORMS))}')
    yards = any(FORMS[p['plots']['form']].yards for p in (sc, *before))
    table('plots', sc['plots'], KEYS | FORMS[form].keys | ({'yard_material'} if yards else set()), {'split_over', 'yard_material'}, texts=('yard_material',), ranges=('width', 'depth', 'court'))
    if (m := sc['plots'].get('yard_material')) and m not in sc['materials']: raise ValueError(f'[plots] has an unknown "yard_material", "{m}"; the materials are: {", ".join(sorted(sc["materials"]))}')
    table('streets', sc.get('streets'), STREETS)
    if not (isinstance(w := sc['streets']['widths'], list) and len(w) == 4 and all(map(num, w))): raise ValueError(f'[streets] needs four numbers for "widths", from the quietest lane to the busiest street, not {w!r}')
    table('lanes', sc.get('lanes'), LANES, ('closed', 'old'))
    if not num(sc['lanes'].get('old', 1)): raise ValueError(f'[lanes] needs a number for "old", not {sc["lanes"]["old"]!r}')
    if 'closed' in sc['lanes']: table('lanes.closed', sc['lanes']['closed'], CLOSED, texts=('title', 'maker', 'cause'))
    if sc['lanes'].get('closed', {}).get('share', 0) > 1: raise ValueError(f'[lanes.closed] needs a share between 0 and 1, not {sc["lanes"]["closed"]["share"]!r}')
    for name, a in sc['agents'].items():
        if 'yard' in a and a.get('project') == 'plot' and not FORMS[form].yards: raise ValueError(f'agent "{name}" has a "yard" building, but plots of the form "{form}" have no yards')
