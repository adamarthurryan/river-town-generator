"""Every word and setting read while a town grows is declared by something that is on (`rivertown/mechanisms.py`). Four small towns use every verb and every
other mechanism between them. The whole towns are asked the same in `test_towns.py`."""
import pytest
import rules, towns
from rivertown import events, mechanisms

pytestmark = pytest.mark.xdist_group('mechanisms')
MUD = {'materials': {'mud': {'life': [900, 1000]}}, 'settings': {'material': {'mud': {'pull': 5.0}}}, 'events': [{'id': 'wall', 'do': [{'verb': 'wall_grid', 'title': 'Mud wall', 'material': 'mud', 'out': 12, 'why': 'x'}]}]}
HANDED_ON = 300


@pytest.fixture(scope='module')
def T():
    """The towns by name. In the last two the later people do not know mud, which the first built with. The Romans of `followed` stay, with their wall, and those of `left` go."""
    return dict(
        harbour=towns.small('harbour', 2, events=dict(hall=1030, market=1045, quay=1060, wall=1080, unwall=dict(below=dict(wall=dict(worth=.5))), plague=1140, fire=1150, silting=1160, drowning=1165), years=190, changes={'settings': {'plot': {'merge_rate': 0.2}}, 'layers': [dict(id='artillery', start=1110, spread=0)]}),
        medina=towns.small('medina', events=dict(suq=850, wall=880), houses=20, years=150, metres=700, changes={'settings': {'lane': {'cover_rate': 0.05}}}),
        followed=towns.small('roman-grid', events=dict(plan=50, bridge=90, wall=120, resettled=HANDED_ON, market=310, hall=320, fire=350), years=500, changes=MUD),
        left=towns.small('roman-grid', events=dict(plan=50, wall=120, empty=180, resettled=350), houses=120, years=500, changes=MUD))


def test_all_that_is_read_is_declared(T): assert {k: towns.undeclared(t) for k, t in T.items()} == dict.fromkeys(T, [])


def test_the_towns_use_everything(T):
    """Or the test above shows less than it says. This also finds a word or a setting that is declared, and that nothing reads any more."""
    peoples = [(p, [q.data for q in t.peoples[:p.n]]) for t in T.values() for p in t.peoples]
    ran = {v['verb'] for t in T.values() for p in t.peoples for e in p.events if any(l['id'] == e['id'] for l in t.log) for v in e['do']}; assert ran == set(events.VERBS)
    read = {(m, k) for p, before in peoples for m, words, settings in mechanisms.at_work(p.data, before) for _, k, _ in p.reads if k in words | settings}
    declared = {k for m in mechanisms.everything() for k in m['words'] | m['stands'] | set(m['settings'])}; assert declared == {k for _, k in read if not k.startswith('material.')}
    assert ('the verb "wall_grid" of an earlier people', 'plot_outside') in read


@pytest.mark.parametrize('town, name, key', [('harbour', 'a place to trade', 'plot_market'), ('harbour', 'every town', 'lane_cut'), ('medina', 'rooms over lanes', 'lane.cover_rate'), ('followed', 'the verb "wall_grid"', 'plot_outside')])
def test_an_undeclared_read_is_caught(T, monkeypatch, town, name, key):
    """The same towns, with one declaration taken away."""
    assert not towns.undeclared(T[town]); full, neutral = mechanisms.at_work, mechanisms.neutral(T[town].people.data)
    monkeypatch.setattr(mechanisms, 'at_work', lambda sc, before: [(n, w - {key}, s - {key}) if n.startswith(name) else (n, w, s) for n, w, s in full(sc, before)])
    monkeypatch.setattr(mechanisms, 'neutral', lambda sc: neutral); assert any(f'"{key}"' in f for f in towns.undeclared(T[town]))


def test_a_fire_among_houses_of_a_material_the_people_do_not_know(T):
    t = T['followed']; assert 'mud' not in t.people.materials
    hit = [b for b in t.f if b['kind'] == 'building' and b['why' if b['end'] else 'kind'] == 'Burned in the great fire']; assert any(b['material'] == 'mud' for b in hit)


def test_an_old_wall_is_of_what_the_wall_was(T):
    old = [e for e in T['left'].f if e['kind'] == 'oldwall']; assert old and {e['material'] for e in old} == {'mud'}


def test_sheds_are_of_what_the_culture_says(T): assert {b['material'] for b in T['harbour'].f if b['kind'] == 'building' and b.get('use') == 'workshop or store'} == {'timber'}


def test_rules(T):
    """All but two, for known faults of the generator (`gate` and `emptied` in known.py)."""
    assert not {k: found for k, t in T.items() if (found := rules.problems(rules.from_town(t), [r for r in rules.RULES if r not in ('ways_out', 'gates_in_walls')]))}
