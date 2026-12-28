"""Plots that stand empty while the town changes round them. Romans leave, and a lane is cut through a plot whose house still stands with nobody in it. The next
household on that plot builds for itself. Later another people settles there."""
import pytest
import rules, towns

pytestmark = pytest.mark.xdist_group('emptied')


@pytest.fixture(scope='module')
def T(): return towns.small('roman-grid', events={'plan': 50, 'empty': 250, 'resettled': 450}, years=700)


def test_nothing_is_built_on_an_empty_plot(T):
    empty = {p['id']: p['gaps'] for p in T.f if p['kind'] == 'plot' and p.get('gaps')}; assert empty
    assert not [b['id'] for b in T.f if b['kind'] == 'building' for a, z in empty.get(b['plot'], []) if a < b['start'] and (z is None or b['start'] < z)]


def test_a_plot_cut_back_while_empty_waits_for_its_next_household(T):
    cut = [(p, year) for p in T.f if p['kind'] == 'plot' for _, _, year in p.get('was', []) if any(a < year <= (z or year) for a, z in p.get('gaps', []))]; assert cut          # or this town shows nothing
    for p, year in cut:
        homes = [b for b in T.f if b['kind'] == 'building' and b['plot'] == p['id']]; assert any(b['end'] == year for b in homes)
        assert all(b['cause'].startswith('A new household') for b in homes if b['start'] == year)


def test_people_settle_again(T): assert T.households > 40


def test_rules(T):
    """All but `ways_out`: a town that empties gives up streets people still need (`emptied` in known.py)."""
    assert not rules.problems(rules.from_town(T), [r for r in rules.RULES if r != 'ways_out'])
