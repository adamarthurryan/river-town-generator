"""One people after another, and plots that stand empty in between. Romans leave, and a lane is cut through a plot whose house still stands with nobody in it. The next
household on that plot builds for itself. Later another people settles there."""
import json
import pytest
import rules, towns
from rivertown.export import export

pytestmark = pytest.mark.xdist_group('resettled')
HANDED_ON = 450


@pytest.fixture(scope='module')
def T(): return towns.small('roman-grid', events={'plan': 50, 'empty': 250, 'resettled': HANDED_ON}, years=700)


def test_nothing_is_built_on_an_empty_plot(T):
    empty = {p['id']: p['gaps'] for p in T.f if p['kind'] == 'plot' and p.get('gaps')}; assert empty
    assert not [b['id'] for b in T.f if b['kind'] == 'building' for a, z in empty.get(b['plot'], []) if a < b['start'] and (z is None or b['start'] < z)]


def test_a_plot_cut_back_while_empty_waits_for_its_next_household(T):
    cut = [(p, year) for p in T.f if p['kind'] == 'plot' for _, _, year in p.get('was', []) if any(a < year <= (z or year) for a, z in p.get('gaps', []))]; assert cut          # or this town shows nothing
    for p, year in cut:
        homes = [b for b in T.f if b['kind'] == 'building' and b['plot'] == p['id']]; assert any(b['end'] == year for b in homes)
        assert all(b['cause'].startswith('A new household') for b in homes if b['start'] == year)


def test_people_settle_again(T): assert T.households > 40


def test_who_held_the_place(T): assert [(p.n, p.title, p.start, p.end) for p in T.peoples] == [(0, 'Romans', 50, HANDED_ON), (1, 'Later townspeople', HANDED_ON, None)] and T.people is T.peoples[1] and not T.coming


def test_everything_built_knows_its_people(T):
    built = [e for e in T.f if e['kind'] in ('plot', 'building', 'compound')]; assert {e['people'] for e in built} == {0, 1}
    assert all(e['people'] == (e['start'] > HANDED_ON) for e in built if e['start'] != HANDED_ON)


def test_a_new_house_on_an_old_plot(T):
    """The house is the later people's, and the plot stays Roman."""
    assert any(b['people'] == 1 and T.f[b['plot']]['people'] == 0 and T.f[b['plot']]['kind'] == 'plot' for b in T.f if b['kind'] == 'building')


def test_saved_only_for_later_peoples(T, tmp_path):
    export(T, tmp_path / 'town.json'); rows = json.loads((tmp_path / 'town.json').read_text()); assert {e.get('people') for e in rows} == {None, 1}
    assert {e['id'] for e in rows if 'people' in e} == {e['id'] for e in T.f if e['people'] and e['kind'] in ('plot', 'building', 'compound') and e['end'] != e['start']}


def test_rules(T):
    """All but `ways_out`: a town that empties gives up streets people still need (`emptied` in known.py)."""
    assert not rules.problems(rules.from_town(T), [r for r in rules.RULES if r != 'ways_out'])
