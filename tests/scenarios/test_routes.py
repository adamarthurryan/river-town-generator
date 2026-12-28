"""Trade routes: places on the map edge with a weight of their own, which layers change. Roads stay where they are, and what goes along them does not."""
import copy, functools
import numpy as np
import pytest
from shapely.geometry import Point
import rules, towns
from rivertown import roads, scenario

SHUT = 1150
YEARS = '[time]\nstart = 50\nend = 1750\nstep = 5\n'
ROUTE = '[[routes]]\nid = "%s"\ntitle = "The road %s"\nweight = %s\nside = "%s"\nnames = ["%s"]\n'
FIRST = '[context]\ntitle = "First"\n' + YEARS + ROUTE % ('silk', 'to the east', 3, 'east', 'Samarkand') + ROUTE % ('salt', 'to the south', 1, 'south', 'Taghaza')
SECOND = '[context]\ntitle = "Second"\n' + YEARS + ROUTE % ('wool', 'to the west', 2, 'west', 'Bruges') + ROUTE % ('silk', 'to the north', '[1.2, 1.4]', 'north', 'Novgorod')


def route(id, side, weight=1., *names): return dict(id=id, title=f'The {id} road', weight=weight, side=side, names=list(names) or [id.title()])
def shut(id): return dict(id='shut', title='x', start=SHUT, full=SHUT + 20, sets=dict(route={id: dict(weight=0.)}))


FOUR = [route('east', 'east', 3.), route('west', 'west', 2.), route('north', 'north', .8), route('south', 'south', .8)]


@functools.cache
def grown(closed): return towns.small('rivertown', 3, changes=dict(routes=FOUR, **(dict(layers=[shut('east')]) if closed else {})))


def followed(folder, **more): return towns.small(towns.variant(folder, 'roman-grid', FIRST, **more), events=dict(plan=50, wall=200, resettled=350), houses=80, years=500)
def at(T, id): return next((d for d in T.dests if d.get('route', {}).get('id') == id), None)
def flow(r, year): return dict(r['hist']).get(year, 0)
def tracks(T): return [r for r in T.f if r['kind'] == 'road' and r['start'] == T.time['start'] and r['through'] and 'hist' in r]
def busiest(T, year): return max((r for r in T.f if r['kind'] == 'road' and 'hist' in r), key=lambda r: flow(r, year))['id']
def way_to(T, id): return min((r for r in T.roads if r['through']), key=lambda r: r['geom'].distance(Point(at(T, id)['at'])))
def side(T, d): x, y = d['at']; return {k for k, v in dict(west=x, north=y, east=T.land.W - x, south=T.land.H - y).items() if v < 10}


# ---- a route that shuts
@pytest.mark.xdist_group('routes')
def test_a_shut_route_empties_its_road():
    """Within decades, while the same town without the layer gets busier. The busiest street is then another."""
    a, b = grown(False), grown(True); road = way_to(b, 'east'); same = a.f[road['id']]; assert same['geom'].equals(road['geom'])
    assert flow(road, SHUT) == flow(same, SHUT) > 5 and flow(road, SHUT + 50) < .1 * flow(same, SHUT + 50)
    assert busiest(a, SHUT) == busiest(b, SHUT) == busiest(a, SHUT + 50) != busiest(b, SHUT + 50)


@pytest.mark.xdist_group('routes')
def test_roads_and_heart_stay():
    a, b = grown(False), grown(True); known = lambda T: [(r['geom'].wkb, r['start']) for r in T.f if r['kind'] == 'road' and r['start'] < SHUT]
    assert known(a) == known(b) and tuple(a.heart) == tuple(b.heart) and all(r['end'] is None for r in tracks(b))
    grades = [[g for _, g in r['grade']] for r in b.roads]; assert all(g == sorted(g) for g in grades) and way_to(b, 'east')['grade'][-1][1] > 0          # it was widened, and stays wide
    assert not rules.problems(rules.from_town(b), [r for r in rules.RULES if r not in ('ways_out', 'gates_in_walls')])


@pytest.mark.xdist_group('routes')
def test_each_pair_goes_by_both_its_ends():
    """The road at a place carries only what goes to or from there."""
    T = grown(False); none = [1.] * len(T.dests)
    for i, d in enumerate(T.dests):
        r = min(tracks(T), key=lambda r: r['geom'].distance(Point(d['at']))); half = [.5 if j == i else 1. for j in range(len(T.dests))]
        assert T.passing(r, none) == (r['through'], {}) and T.passing(r, half)[0] == pytest.approx(r['through'] / 2)
    assert all(T.passing(r, [2.] * len(T.dests))[0] == pytest.approx(4 * r['through']) for r in tracks(T))


# ---- which place a route takes
@pytest.mark.xdist_group('routes')
def test_a_route_takes_the_place_on_its_side():
    T = grown(False); assert [side(T, at(T, r['id'])) for r in FOUR] == [{r['side']} for r in FOUR]
    assert {at(T, r['id'])['name'] for r in FOUR} == {r['names'][0] for r in FOUR} and {at(T, r['id'])['weight'] for r in FOUR} == {3., 2., .8}


LAND = type('Land', (), dict(W=1000, H=1000))
PLACES = [dict(at=p, name=n, weight=1., side=1, way='road') for n, *p in (('A', 8, 300), ('B', 100, 8), ('C', 600, 8), ('D', 992, 500), ('E', 500, 992))] + [dict(at=(500, 1500), name='S', weight=1., side=1, way='sea')]


def led(*routes, seed=1): return {d['route']['id']: d for d in roads.lead(LAND, PLACES, [roads.route(r, np.random.default_rng([seed, len(r['id'])])) for r in routes]) if 'route' in d}


def test_the_order_in_which_places_are_taken():
    """The middle of a side before its corner; then the next furthest; those for any side last, whatever the list says; the sea never; and no more than there are."""
    names = lambda *rs: {k: PLACES[[p['at'] for p in PLACES].index(d['at'])]['name'] for k, d in led(*rs).items()}
    assert names(route('n1', 'north'), route('n22', 'north'), route('n333', 'north')) == dict(n1='C', n22='B', n333='A')
    assert names(route('x', 'any'), *(route('e' * i, 'east') for i in (2, 3, 4, 5)))['ee'] == 'D' and len(led(*(route('e' * i, 'any') for i in range(1, 9)))) == 5


def test_no_two_places_share_a_name():
    got = led(route('n', 'north', 1, 'D', 'Wide', 'Far'), route('nn', 'north', 1, 'Wide', 'Far')); assert {d['name'] for d in got.values()} == {'Wide', 'Far'}          # D is there already


# ---- what the loader refuses
def given(*routes, **more): return scenario.checked(scenario.lay(copy.deepcopy(scenario.load(towns.path('rivertown'))), dict(routes=list(routes), **more)))


@pytest.mark.parametrize('routes, more, says', [
    ([route('a', 'east') | dict(wieght=1)], {}, 'route "a" has an unknown key "wieght"; the keys are: id, names, side, title, weight'),
    ([dict(id='a', side='east')], {}, 'route "a" has no names, title, weight'),
    ([route('a', 'up')], {}, 'route "a" has an unknown "side", \'up\'; it can be: north, east, south, west, any'),
    ([route('a', 'east', 0)], {}, 'route "a" needs a number above 0 for "weight"'),
    ([route('a', 'east', [2, 1])], {}, r'or a range, \[least, most\], not \[2, 1\]'),
    ([route('a', 'east') | dict(names=[])], {}, 'route "a" needs a list of names'),
    ([route('a', 'east')], dict(layers=[shut('b')]), 'layer "shut" sets an unknown setting "route.b.weight"'),
], ids=['key', 'keys missing', 'side', 'weight', 'range', 'names', 'layer'])
def test_refused_by_name(routes, more, says):
    with pytest.raises(ValueError, match=says): given(*routes, **more)


@pytest.mark.parametrize('part, file', [('culture', 'cultures/northwest-europe.toml'), ('site', 'sites/river.toml')])
def test_only_a_context_has_routes(tmp_path, part, file):
    towns.variant(tmp_path, 'rivertown'); top = tmp_path / 'town.toml'; whole = f'{towns.ROOT}/scenarios/{file}'; (tmp_path / 'part.toml').write_text(open(whole).read().replace('"../traditions', f'"{towns.ROOT}/scenarios/traditions') + ROUTE % ('a', 'x', 1, 'east', 'A'))
    top.write_text(top.read_text().replace(whole, 'part.toml'))
    with pytest.raises(ValueError, match=f'part.toml has "routes", which belongs to a context, not to a {part}'): scenario.load(top)


def test_a_scenario_changes_a_route(tmp_path):
    sc = scenario.load(towns.variant(tmp_path, 'rivertown', FIRST, more='[[routes]]\nid = "silk"\nweight = 5\n' + ROUTE % ('own', 'here', 1, 'any', 'Here')) + '.toml')
    assert [(r['id'], r['weight'], r['side'], r['part']) for r in sc['routes']] == [('silk', 5, 'east', 'context'), ('salt', 1, 'south', 'context'), ('own', 1, 'any', 'context')]


def test_later_people_may_not_change_routes_that_carry_on(tmp_path):
    name = towns.variant(tmp_path, 'roman-grid', FIRST, then='context = "town-context.toml"', more='[[then.changes.routes]]\nid = "new"')
    with pytest.raises(ValueError, match='its "changes" touch the route "new", but the context carries on'): scenario.load(name + '.toml')


# ---- one people after another
@pytest.mark.xdist_group('routes later')
def test_routes_carry_on_with_their_context(tmp_path):
    T = followed(tmp_path, then='context = "town-context.toml"'); old, new = T.peoples[0].dests, T.dests; assert len(T.peoples) == 2
    assert [(a['name'] == b['name'], a['at'] == b['at']) for a, b in zip(old, new)] == [('route' in b, True) for b in new] and {d['name'] for d in new if 'route' in d} == {'Samarkand', 'Taghaza'}
    assert set(T.against()) == {1.} and T.now('route.silk.weight') == 1


@pytest.mark.xdist_group('routes later')
def test_another_context_brings_other_routes(tmp_path):
    """The places stay. A route is weighed against what its place had when the tracks were laid, and a place without one is as it was."""
    (tmp_path / 'second.toml').write_text(SECOND); T = followed(tmp_path, then='context = "second.toml"'); old, new = T.peoples[0].dests, T.dests
    assert {d['route']['id']: d['name'] for d in old if 'route' in d} == dict(silk='Samarkand', salt='Taghaza') and {d['route']['id']: d['name'] for d in new if 'route' in d} == dict(wool='Bruges', silk='Novgorod')
    assert [d['at'] for d in old] == [d['at'] for d in new] and side(T, at(T, 'wool')) == {'west'} and side(T, at(T, 'silk')) == {'north'} and 1.2 <= at(T, 'silk')['route']['weight'] <= 1.4
    k = T.against(); assert all(k[i] == (d['route']['weight'] / old[i]['weight'] if 'route' in d else 1) for i, d in enumerate(new))
    r = way_to(T, 'wool'); of = T.passing(r, k)[0] / r['through'] / k[new.index(at(T, 'wool'))]; assert min(k) <= of <= max(k)          # by both ends of each pair
