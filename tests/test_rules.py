"""Each rule fails on a town that is broken on purpose, both as it was grown and as it is saved. A rule that has never been seen to fail proves nothing."""

import pytest
from shapely import affinity
from shapely.geometry import Point
import rules, towns
from rivertown.export import export

pytestmark = pytest.mark.xdist_group('walled')          # the same town as in scenarios/test_wall.py


@pytest.fixture(scope='module', params=['grown', 'saved'])
def whole(request, tmp_path_factory):
    T = towns.small('rivertown', events={'wall': 1150}, houses=100)
    if request.param == 'grown': return rules.from_town(T)
    path = tmp_path_factory.mktemp('saved') / 'town.json'; export(T, path); return rules.from_file(path)


@pytest.fixture
def R(whole): return rules.Records([{**e, 'was': list(e['was'])} for e in whole.all], whole.width, whole.height, whole.river, whole.hearts)


def found(R, rule): return {p.id for p in rules.RULES[rule](R)}
def standing(R, kind): return [e for e in R.of(kind) if e['end'] is None]


def pair(R):
    """Two plots side by side that both stand at the end, with the first the older."""
    return next((a, b) for a in standing(R, 'plot') for b in standing(R, 'plot') if a['id'] < b['id'] and a['geom'].distance(b['geom']) < .5 and a['start'] < b['start'])


def test_the_town_is_whole(R): assert not rules.problems(R)


# ---- plots_apart
def test_plot_over_its_neighbour(R):
    a, b = pair(R); b['geom'] = affinity.translate(b['geom'], *(2 * (p - q) / a['geom'].centroid.distance(b['geom'].centroid) for p, q in zip(a['geom'].centroid.coords[0], b['geom'].centroid.coords[0])))
    assert b['id'] in found(R, 'plots_apart')


def test_overlap_in_an_older_shape(R):
    """Its last shape is fine, but for some years it lay over its neighbour."""
    a, b = pair(R); b['was'] = [[b['start'] + 5, a['geom']]]; assert b['id'] in found(R, 'plots_apart')


def test_shapes_of_different_years_do_not_overlap(R):
    """The first trap: the plot takes ground its neighbour had, after the neighbour has gone."""
    a, b = pair(R); before, year = found(R, 'plots_apart'), b['start'] + 5; b['was'] = [[year, b['geom']]]; b['geom'] = b['geom'].union(a['geom'].buffer(.1)); a.update(end=year, was=[])
    clash = {p for p in rules.plots_apart(R) if f'plot {a["id"]}' in p.text or p.id == a['id']}; assert not before and not clash


def test_rounding_is_not_an_overlap(R):
    """The second trap: a long sliver has a large area, and is no overlap."""
    a, b = pair(R); b['geom'] = b['geom'].buffer(.15); assert not found(R, 'plots_apart')


# ---- ways_out
def test_house_without_a_street(R):
    p = next(p for p in standing(R, 'plot') if p['start'] < 1200); x = p['geom'].centroid
    for r in R.of('road'):
        if r['geom'].distance(x) < 60: r['end'] = 1200 if r['start'] < 1200 else r['start']
    assert p['id'] in found(R, 'ways_out')


def test_streets_cut_off_from_the_roads_out(R):
    """Every street still passes its houses, but none reaches the edge of the map."""
    for r in R.of('road'):
        if r['geom'].distance(rules.box(0, 0, R.width, R.height).exterior) < rules.EDGE: r['end'] = max(r['start'], 1200)
    assert len(found(R, 'ways_out')) > 50


# ---- gates_in_walls
def test_wall_without_its_gates(R):
    wall, = R.of('wall'); through = {r['id'] for r in standing(R, 'road') if r['geom'].intersects(wall['geom'])}
    R.all = [e for e in R.all if e['kind'] not in ('gate', 'postern')]; assert through and through <= found(R, 'gates_in_walls')


def test_gate_that_goes_before_the_wall(R):
    for g in R.of('gate'): g['end'] = 1200
    assert {p.year for p in rules.gates_in_walls(R)} == {1200}


# ---- dry_ground
@pytest.mark.parametrize('kind', ['plot', 'building'])
def test_in_the_river(R, kind):
    e = standing(R, kind)[0]; w = R.river.representative_point(); c = e['geom'].centroid; e['geom'] = affinity.translate(e['geom'], w.x - c.x, w.y - c.y); assert found(R, 'dry_ground') == {e['id']}


def test_the_sea_comes_and_goes(R):
    """Ground may be built on after the sea has left it, not before."""
    p = next(p for p in standing(R, 'plot') if p['start'] > 1100); sea = dict(id=10 ** 6, kind='sea', start=1000, maker='the sea', cause='test', geom=p['geom'].buffer(1), was=[], empty=[])
    R.all.append({**sea, 'end': p['start']}); assert p['id'] not in found(R, 'dry_ground')
    R.all[-1]['end'] = p['start'] + 5; assert p['id'] in found(R, 'dry_ground')


# ---- ground_gone and heart_stands
def lost(R, at, year): R.all.append(dict(id=10 ** 6, kind='lost', start=1000, end=year, maker='accident', cause='test', geom=at.buffer(3), was=[], empty=[]))


@pytest.mark.parametrize('kind', ['plot', 'building', 'road', 'wall'])
def test_stands_where_the_ground_went(R, kind): e = standing(R, kind)[0]; lost(R, e['geom'].representative_point(), 1290); assert e['id'] in found(R, 'ground_gone')


def test_the_middle_must_move(R):
    (a, b, p), = R.hearts; assert not found(R, 'heart_stands'); lost(R, p, 1290); assert found(R, 'heart_stands') == {None}
    R.hearts = [(a, 1290, p), (1290, b, Point(p.x + 90, p.y))]; assert not found(R, 'heart_stands')


# ---- dates_and_makers
@pytest.mark.parametrize('change', [dict(end=900), dict(maker=''), dict(cause=None), dict(was=[[900, Point(0, 0).buffer(1)]])], ids=['ends early', 'no maker', 'no cause', 'changed early'])
def test_bad_record(R, change): e = R.all[40]; e.update(change); assert found(R, 'dates_and_makers') == {e['id']}


# ---- links
@pytest.mark.parametrize('key', ['replaces', 'plot', 'road'])
def test_link_to_nothing(R, key):
    e = standing(R, 'building' if key == 'plot' else 'plot')[0]; e[key] = [10 ** 6] if key == 'replaces' else 10 ** 6; assert found(R, 'links') == {e['id']}


def test_link_to_something_younger(R):
    old, new = R.of('building')[0], R.of('building')[-1]; old['replaces'] = [new['id']]; assert found(R, 'links') == {old['id']}


def test_street_of_another_time(R):
    p = standing(R, 'plot')[0]; r = R.by_id[p['road']]; r['end'] = r['start']; p['start'] = r['start'] + 5; assert p['id'] in found(R, 'links')
