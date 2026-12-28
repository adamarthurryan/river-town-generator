"""A wall with gates. This file is the pattern for small towns: one file for each thing that is new, one small town that holds just that, and claims about what
stands and when. `towns.small` takes the events out; name the ones the test is about."""
import pytest
from shapely.geometry import Point
import rules, towns

pytestmark = pytest.mark.xdist_group('walled')
YEAR = 1150


@pytest.fixture(scope='module')
def T(): return towns.small('rivertown', events={'wall': YEAR}, houses=100)


def test_wall_stands_from_its_year(T):
    walls = [e for e in T.f if e['kind'] == 'wall']; assert [(w['start'], w['end']) for w in walls] == [(YEAR, None)]


def test_wall_takes_in_most_houses(T):
    there = [p for p in T.f if p['kind'] == 'plot' and p['start'] <= YEAR and (p['end'] is None or p['end'] > YEAR)]
    assert sum(T.enclosure.contains(Point(p['c'])) for p in there) > .7 * len(there)


def test_main_roads_have_gates(T): assert sum(e['kind'] == 'gate' and e['start'] == YEAR for e in T.f) >= 2


def test_a_later_street_gets_its_own_gate(T):
    late = [r for r in T.f if r['kind'] == 'road' and r['start'] > YEAR and r['geom'].intersects(T.wall['geom'])]; assert late          # or this town shows nothing
    assert all(any(g['start'] == r['start'] for g in T.gates if g['geom'].distance(r['geom']) < 1) for r in late)


def test_rules(T): assert not rules.problems(rules.from_town(T))
