"""Roles of what stands (`rivertown/roles.py`): shops in the yard of a compound, two markets at a time, and two halls that lanes keep away from."""
import functools
import pytest
from shapely.geometry import LineString, Point
import rules, towns
from rivertown.town import APART

KHAN = dict(project='compound', maker='a merchant', title='A trading hall opens', cause='Traders want one place to sell from', when=dict(chance=1, serves=1000), yard=dict(width=[40, 46], depth=[38, 42]), buys=dict(most=12, price=.05, why='Bought for the trading hall'),
            roles=['shops', 'trade'], shops=dict(front=[2.6, 3.4], depth=[3, 3.6]), needs=dict(nearness=3.), buildings=[dict(use='store', material='stone', parts=[[0, 0, 12, 8]])])
SECOND = dict(medina=dict(verb='market_street', title='New suq', roles=['shops', 'trade'], most=2, reach=260, front=[2.4, 3.6], depth=[2.6, 3.4], why='x'),
              rivertown=dict(verb='open_square', title='New market', roles=['trade'], most=2, length=[40, 50], width=[18, 22], why='x'))


def second(verb, year): return [dict(id='second', maker='x', title='x', cause='x', when=dict(earliest=year), do=[verb])]
def standing(T, kind): return [e for e in T.f if e['kind'] == kind and e['end'] is None]
def shops(T, f): return [b for b in standing(T, 'building') if 'shop' in b and b['plot'] == f['id']]


def halls(roles):
    """A town with two halls that have these roles."""
    hall = next(v for e in towns.scenario.load(towns.path('rivertown'))['events'] if e['id'] == 'hall' for v in e['do'] if v['verb'] == 'stronghold') | dict(roles=roles, most=2)
    return towns.small('rivertown', 1, events=dict(hall=1020), houses=200, years=250, changes=dict(events=[dict(id='hall', when=dict(houses=0), do=[hall])] + second(hall, 1030)))


def suqs(years): return towns.small('medina', events=dict(suq=880), houses=90, years=years, changes=dict(events=second(SECOND['medina'], 900)))


TOWNS = dict(khan=lambda: towns.small('medina', houses=40, years=150, metres=700, changes=dict(agents=dict(khan=KHAN))),
             suqs=lambda: suqs(200),
             squares=lambda: towns.small('rivertown', events=dict(market=1100), houses=90, changes=dict(events=second(SECOND['rivertown'], 1150))),
             halls=lambda: halls(['apart', 'enclosed']), open=lambda: halls([]))


@functools.cache
def grown(name): return TOWNS[name]()


def of(*names):
    """The test is asked of each of these towns. Those of one town run in one process, so that it is grown once."""
    return pytest.mark.parametrize('T', [pytest.param(n, marks=pytest.mark.xdist_group(f'roles {n}')) for n in names], indirect=True)


@pytest.fixture
def T(request): return grown(request.param)


# ---- shops in a yard
@of('khan')
def test_a_yard_is_let_to_several_trades(T):
    khan, = [c for c in T.compounds if c['agent'] == 'khan']; there = shops(T, khan); assert len(there) > 8 and len({b['shop'] for b in there}) > 2
    assert {b['maker'] for b in there} == {'a merchant'} and len(there) == len([b for b in standing(T, 'building') if 'shop' in b])


@of('khan')
def test_shops_leave_the_rest_of_the_yard_free(T):
    khan, = [c for c in T.compounds if c['agent'] == 'khan']; there = shops(T, khan); store, = [b for b in standing(T, 'building') if b['use'] == 'store']
    assert all(khan['geom'].buffer(.1).contains(b['geom']) and b['geom'].distance(store['geom']) >= 1.5 for b in there)
    assert not any(a['geom'].intersection(b['geom']).area > .05 for a in there for b in there if a is not b)
    street = T.f[khan['road']]['geom']; way = LineString([street.interpolate(street.project(Point(khan['c']))), khan['c']]); assert not any(b['geom'].distance(way) < 1 for b in there)


# ---- two of a kind
@of('suqs', 'squares')
def test_two_markets_stand_apart(T):
    a, b = standing(T, 'market'); assert a['geom'].intersection(b['geom']).area < .1


@of('suqs')
def test_both_suqs_have_tenants(T): assert all(len(shops(T, m)) > 5 for m in standing(T, 'market'))


def test_a_lost_market_takes_its_own_shops_along():
    t = suqs(110); a, b = standing(t, 'market'); kept = len(shops(t, b)); t.lose(a, 'Gone')          # a town of its own, since this changes it
    assert a['end'] == t.t and not shops(t, a) and len(shops(t, b)) == kept and {s['of']['id'] for s in t.shops} == {b['id']} and t.with_role('trade') == [b]


def near(T):
    """How close each lane laid out after both halls comes to the middle of the nearer one."""
    hs = standing(T, 'hall'); assert len(hs) == 2; return [min(r['geom'].distance(Point(h['c'])) for h in hs) for r in T.f if r['kind'] == 'road' and r['start'] > 1030 and not r.get('kept')]


@of('halls')
def test_lanes_keep_away_from_both_halls(T): assert min(near(T)) > APART - 4                          # a lane is smoothed after it is cut


@of('open')
def test_lanes_come_closer_without_the_role(T):
    """Or the test above shows nothing. They still go round the hall itself."""
    assert min(near(T)) < APART - 4 and not [r for r in T.f if r['kind'] == 'road' and r['start'] > 1030 for h in standing(T, 'hall') if r['geom'].distance(h['geom']) < 3]


@of(*TOWNS)
def test_rules(T): assert not rules.problems(rules.from_town(T))
