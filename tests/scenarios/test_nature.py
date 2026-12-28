"""Nature does not know the town. The sea takes the shore where the shore is weak, storms and earthquakes strike when they strike, and the log says what came of it: nothing, if nobody was there."""
import copy, functools
from types import SimpleNamespace
import numpy as np, shapely
import pytest
import rules, towns
from rivertown import land, losses, scenario


@functools.cache
def shore():
    """The land of the small towns below, before anybody came."""
    sc = scenario.load(towns.path('harbour')); return land.make(sc | dict(map=dict(width=900, height=900, cell=sc['map']['cell'])), 5)


def far_away(self, length, width, rng):
    """The piece furthest from where the town began, of forty that the land would give."""
    return max((land.Harbour.first(self, length, width, np.random.default_rng(k)) for k in range(40)), key=lambda g: g.distance(shapely.Point(self.landing)))


@functools.cache
def grown(name):
    if name == 'early': return towns.small('harbour', 5, events=dict(storm=1000, drowning=1010), years=100)
    if name == 'shaken': return towns.small('medina', 1, events=dict(earthquake=800), years=100)
    pick = dict(empty=far_away, landing=lambda self, *_: shapely.Point(self.landing).buffer(45))[name]; land.Harbour.first = first = land.Harbour.weak_shore; land.Harbour.weak_shore = pick
    try: return towns.small('harbour', 5, events=dict(quay=1050, drowning=1200), houses=30 if name == 'empty' else 60)
    finally: land.Harbour.weak_shore = first; del land.Harbour.first


def told(T, id): return next(l for l in T.log if l['id'] == id)
def on(*names): return pytest.mark.parametrize('T', [pytest.param(n, marks=pytest.mark.xdist_group(f'nature {n}')) for n in names], indirect=True)


@pytest.fixture
def T(request): return grown(request.param)


# ---- where the sea takes the shore
@pytest.mark.xdist_group('nature shore')
@pytest.mark.parametrize('what', ['as it is', 'shut in', 'high'])
def test_the_open_and_low_shore_goes_first(what):
    """Any place may go. Where the water on one side of the map is shut in, that side is safe; where the ground there is high, it seldom goes."""
    L = copy.copy(shore()); north = L.YY < L.H / 2
    if what == 'shut in': L.shelter = np.where(north, 1, 0)
    if what == 'high': L.h = np.where(north, 40, 2)
    y = np.array([L.weak_shore(200, 50, np.random.default_rng(k)).centroid.y for k in range(150)]); share = (y < L.H / 2 - 50).mean(); assert dict([('as it is', .2 < share < .8 and np.ptp(y) > L.H / 2), ('shut in', share == 0), ('high', 0 < share < .15)])[what]


@pytest.mark.xdist_group('nature shore')
def test_the_land_knows_no_town():
    """With a town on it or without, the same draw takes the same place."""
    a, b = towns.small('harbour', 5, years=60).land, shore(); assert a.weak_shore(200, 50, np.random.default_rng(1)).equals(b.weak_shore(200, 50, np.random.default_rng(1)))


@on('empty')
def test_shelter_follows_the_shore(T): L = T.land; assert (L.shelter == L._shelter()).all() and (L.shelter != shore().shelter).any()


# ---- what the log says
@on('empty', 'landing', 'early', 'shaken')
def test_rules(T): assert not rules.problems(rules.from_town(T))


@on('empty')
def test_shore_where_nobody_lives(T):
    """The land goes all the same. It has another title, and the reader is not asked about it."""
    l = told(T, 'drowning'); assert (l['year'], l['title']) == (1200, 'The sea takes a strip of shore') and l['note'].startswith('No house stood there.') and T.land.gone.area > 1000 and [e for e in T.f if e['kind'] == 'lost']
    assert 'under the sea' not in T.closing and not T.slumps and not [e for e in T.f if e['kind'] in ('plot', 'building', 'quay') and e['end'] == 1200 and e.get('why') == 'Taken by the sea']


@on('landing')
def test_shore_with_a_town_on_it(T):
    l = told(T, 'drowning'); assert l['title'] == 'The sea takes part of the town' and ' the quay, ground and all.' in l['note'] and 'A road is cut.' in l['note'] and 'under the sea' in T.closing


@on('early')
def test_a_storm_where_nobody_lives_yet(T): l = told(T, 'storm'); assert l['year'] == 1000 and l['note'] == 'The sea runs over the low ground by the shore, but wrecks no house.' and not [e for e in T.f if e['kind'] == 'damage']


@on('shaken')
def test_an_earthquake_where_nobody_lives_yet(T): l = told(T, 'earthquake'); assert l['year'] == 800 and l['note'] == 'The ground shakes, but no house comes down.' and T.households > 40


@pytest.mark.parametrize('name', towns.SCENARIOS)
def test_nature_waits_for_nobody(name):
    """An event of the site, or one that a scenario adds to it, asks how large the town is only where people decide: trade that goes to other ports."""
    assert {e['id'] for e in scenario.load(towns.path(name))['events'] if e['part'] in ('site', 'scenario') and 'houses' in e['when']} <= {'decline'}


def test_a_list_in_a_sentence():
    assert [losses.listed(x) for x in ([], ['a'], ['a', 'b'], ['a', 'b', 'c'])] == ['', 'a', 'a and b', 'a, b and c']


def test_what_is_lost_is_called():
    """In the middle of a sentence. The only customs house there is has an article, and a church with a name of its own has not."""
    T = SimpleNamespace(peoples=[SimpleNamespace(names=dict(church=["St Mary's Church", 'Trinity Church'], customs=['Customs House']), agents=dict(church=dict(names='church'), customs=dict(names='customs'), baths={}))])
    of = lambda agent, title: losses.called(T, dict(kind='compound', people=0, agent=agent, title=title)); assert [of('church', 'Trinity Church'), of('customs', 'Customs House'), of('baths', 'Baths')] == ['Trinity Church', 'the Customs House', 'the Baths']
    assert [losses.called(T, dict(title=t)) for t in ('The hall', 'Market place', 'Town wall')] == ['the hall', 'the market place', 'the town wall']
