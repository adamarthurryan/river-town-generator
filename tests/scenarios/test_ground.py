"""The land moves its own ground, and tells the town: ground gained, and people who come in better or worse by one way. A coast that silts up, and a land made up here,
without a sea, that does both. Who asks for ground may be refused."""
import copy, functools
import numpy as np, shapely
import pytest
from shapely.geometry import Point
import rules, towns
from rivertown import events, land, scenario

SILTS, SHUT, DRAINED, DRY = 1100, 1100, 1120, 1160
OPEN = .3                                    # how well the road is to be used after SHUT
WORSE = dict(id='worse', maker='x', title='x', cause='x', do=[dict(verb='attract', houses=5, per_year=1)])


def ask(ways, **when): return WORSE | dict(when=dict(access_below=ways, **when))
def year(T, id): return next((l['year'] for l in T.log if l['id'] == id), None)
def of(T, kind): return [e for e in T.f if e['kind'] == kind]


# ---- a coast that silts up
@functools.cache
def coast(): return towns.small('harbour', 5, events=dict(quay=1050, silting=SILTS), changes=dict(events=[ask(dict(sea=.4), earliest=SILTS)]))


@pytest.mark.xdist_group('ground coast')
def test_a_coast_that_silts_up_gives_ground():
    """Every 20 years a strip, in the words of the event, which is dry 60 years later. The sea is drawn anew each time."""
    T = coast(); ground = of(T, 'ground'); began = {e['start'] for e in ground}; assert year(T, 'silting') == SILTS and began and began <= set(range(SILTS + 20, 1400, 20))
    assert all((e['dry'], e['title'], e['maker'], e['cause']) == (e['start'] + 60, 'Ground the sea has left', 'the sea', 'Sand and mud settle in the quiet water of the bay') for e in ground)
    assert began <= {e['start'] for e in of(T, 'sea')} and not any(e['geom'].intersection(T.land.water_poly).area > 1 for e in ground)


@pytest.mark.xdist_group('ground coast')
def test_a_coast_that_silts_up_loses_its_ships():
    T = coast(); q, = of(T, 'quay'); assert T.land.ways == ('road', 'sea') and T.access['road'] == 1 and T.access['sea'] < .4
    assert q['end'] == year(T, 'stranded') > SILTS and q['why'] == 'The quay is left dry' and year(T, 'worse') >= q['end']
    assert not rules.problems(rules.from_town(T))


# ---- a land without a sea that moves
class Fen(land.River):
    """A river valley with a pool in it. The pool runs dry in DRAINED and is marsh till DRY, and from SHUT the road is hard to use."""
    road = 1.

    def begin(self):
        super().begin(); y, x = np.mgrid[60:self.H - 60:20, 60:self.W - 60:20]; far = np.hypot(x - self.start[0], y - self.start[1])
        at = [Point(p) for p in zip(x[(far > 90) & (far < 170)], y[(far > 90) & (far < 170)])]; at = [p for p in at if p.distance(self.water_poly) > 60]
        self.pool = min(at, key=lambda p: self.slope(p.x, p.y)).buffer(38); self.under = shapely.contains_xy(self.pool, self.XX, self.YY)
        self.water_poly = shapely.union_all([self.water_poly, self.pool]); self.water_mask = self.water_mask | self.under; self.base_cost[self.under] = 500

    def reach(self, way, at): return self.road

    def turn(self, t):
        out = []; k = self.under
        if t == SHUT: self.road = OPEN; out.append(land.Access('road'))
        if t == DRAINED:
            self.water_poly = self.water_poly.difference(self.pool); self.water_mask = self.water_mask & ~k; self.flood[k] = True; self.base_cost[k] = 2.6; self.sl[k] = 0
            out.append(land.Gained(self.pool, DRY, 'the river', 'The pool runs dry', 'The old pool'))
        if t == DRY: self.flood[k] = False; self.base_cost[k] = 1
        return out


@functools.cache
def fen(kind='fen'):
    land.KINDS['fen'] = Fen
    try: return towns.small('rivertown', 3, houses=150, changes=dict(site=dict(kind=kind), events=[ask(dict(road=.5))]))
    finally: del land.KINDS['fen']


@pytest.mark.xdist_group('ground fen')
def test_ground_is_settled_once_it_is_dry():
    T = fen(); e, = of(T, 'ground'); assert (e['start'], e['dry'], e['title'], e['maker'], e['cause']) == (DRAINED, DRY, 'The old pool', 'the river', 'The pool runs dry')
    there = [p['start'] for p in of(T, 'plot') if e['geom'].contains(Point(p['c']))]; assert there and min(there) >= DRY
    assert not T.marsh and not of(T, 'sea') and not T.quays


@pytest.mark.xdist_group('ground fen')
def test_less_comes_by_a_road_that_is_hard_to_use():
    """Both ends of a journey through the town are by road, so OPEN counts twice. An event can ask about it."""
    T = fen(); none = [1.] * len(T.dests); assert T.access == {'road': OPEN} and year(T, 'worse') == SHUT
    r = max(T.roads, key=lambda r: r['through']); assert T.arrives(r, none) == pytest.approx(OPEN ** 2 * r['through'])
    past = [r for r in of(T, 'road') if r['through'] > 5 and {SHUT - 50, SHUT} <= set(dict(r.get('hist', [])))]; assert past          # its first turn is the one in which the road got worse
    assert all(dict(r['hist'])[SHUT] < .7 * dict(r['hist'])[SHUT - 50] for r in past)


@pytest.mark.xdist_group('ground fen')
def test_a_land_that_stays_as_it_is_reports_nothing():
    T = fen('river'); assert T.land.turn(1500) == [] and T.access == {'road': 1} and not of(T, 'ground') and year(T, 'worse') is None


# ---- people who ask for ground
def refuse(*a, **k): raise land.Refused('the bed is too soft')


@pytest.mark.xdist_group('ground coast')
def test_a_quay_that_the_land_refuses(monkeypatch):
    """The reason of the land becomes that of the event, and nothing has changed. Another event may still come."""
    T = towns.small('harbour', 7, years=100); e = next(e for e in scenario.load(towns.path('harbour'))['events'] if e['id'] == 'quay'); v = e['do'][0]
    monkeypatch.setattr(T.land, 'make_ground', refuse); before = len(T.f), [r['end'] for r in T.f], tuple(T.landing), dict(T.access), T.land.water_poly
    with pytest.raises(events.Impossible, match='the bed is too soft'): events.VERBS['quay']['run'](T, e, v, np.random.default_rng(1))
    assert (len(T.f), [r['end'] for r in T.f], tuple(T.landing), dict(T.access), T.land.water_poly) == before


@pytest.mark.xdist_group('ground coast')
def test_only_water_can_be_filled_in():
    T = towns.small('harbour', 7, years=100); L = copy.deepcopy(T.land); hill = Point(T.heart).buffer(20); was = L.water_poly
    with pytest.raises(land.Refused, match='no water there to fill in'): L.make_ground(hill, 1100, 'x', 'x')
    assert L.water_poly is was; new = L.make_ground(Point(L.landing).buffer(20), 1100, 'x', 'x'); assert new.dry is None and new.area.area > 100 and L.water_poly.area < was.area


@pytest.mark.xdist_group('ground coast')
def test_marsh_that_the_sea_takes_does_not_dry_out():
    """The sea leaves some ground, takes it back before it is dry, and keeps it."""
    L = copy.deepcopy(coast().land); L.silt(2000, 3, 20, maker='x', cause='x', title='x', stranded='x', note='x', part='x'); new = L.turn(2020)[0]
    L.sink(shapely.union_all([new.area]).buffer(1), 2040, maker='x', cause='x', title='x', why='x', left='x', way='x'); under = (L.lost == 2040); assert under.sum() > 20 and L.water_mask[under].all()
    cost, height = L.base_cost[under].copy(), L.h[under].copy(); L.turn(2020 + L.drains); assert (L.base_cost[under] == cost).all() and (L.h[under] == height).all() and cost.min() > 100


# ---- what the loader refuses
@pytest.mark.parametrize('name, ways, says', [
    ('rivertown', dict(sea=.6), 'event "worse" asks about the access by "sea"; the ways in to the site "river" are: road'),
    ('harbour', dict(road=.5, air=.5), 'event "worse" asks about the access by "air"; the ways in to the site "harbour" are: road, sea'),
    ('harbour', .6, 'event "worse" needs ways in with a number each for "access_below"'),
    ('harbour', dict(sea='bad'), 'event "worse" needs ways in with a number each for "access_below"'),
    ('harbour', {}, 'event "worse" needs ways in with a number each for "access_below"'),
], ids=['no sea', 'unknown way', 'no way named', 'a text', 'empty'])
def test_refused_by_name(name, ways, says):
    with pytest.raises(ValueError, match=says): scenario.checked(scenario.lay(copy.deepcopy(scenario.load(towns.path(name))), dict(events=[ask(ways)])))
