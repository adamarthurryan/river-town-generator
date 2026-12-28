"""What comes from outside: a context keeps its dates and its events when one people follows another, unless the later ones bring another context. And the conditions
by which events ask about the town."""
from types import SimpleNamespace
import pytest
import rules, towns
from rivertown import events, scenario
from rivertown.layers import Layers

pytestmark = pytest.mark.xdist_group('context')
HANDED_ON = 350
EMPTY = '[context]\ntitle = "Nothing"\n'
SICKNESS = '''
[[events]]
id = "sickness"
maker = "accident"
title = "%s"
cause = "It came by the road"
[events.when]
earliest = %d
[[events.do]]
verb = "depopulate"
named = "the sickness"
share = [0.1, 0.2]
where = { taste = 1.0 }
decay = [10, 20]
joined = 0.05
lapse = 60
recover = [50, 60]
'''
LAYER = '''
[[layers]]
id = "%s"
title = "%s"
start = %d
spread = 40
sets = { trade.volume = %s }
'''
FIRST = '[context]\ntitle = "First"\n' + LAYER % ('peace', 'Peace', 140, 1.5) + LAYER % ('war', 'War', 430, 0.5) + SICKNESS % ('A sickness', 150)
SECOND = '[context]\ntitle = "Second"\n' + LAYER % ('peace', 'Another peace', 430, 1.2) + SICKNESS % ('Another sickness', 400)


def followed(folder, **more): return towns.small(towns.variant(folder, 'roman-grid', FIRST, **more), events=dict(plan=50, resettled=HANDED_ON, sickness=None), houses=80, years=500)
def drawn(text, more=()): sc = scenario.tomllib.loads(text); return {k: l['start'] for k, l in Layers({}, sc['layers'], 1, 5, more).all.items()}
def happened(T, id): return [(l['year'], l['title']) for l in T.log if l['id'] == id]


@pytest.fixture(scope='module')
def carried(tmp_path_factory): return followed(tmp_path_factory.mktemp('carried'))


@pytest.fixture(scope='module')
def replaced(tmp_path_factory):
    folder = tmp_path_factory.mktemp('replaced'); (folder / 'second.toml').write_text(SECOND); return followed(folder, then='context = "second.toml"')


def test_an_empty_context_is_none(tmp_path):
    a, b = towns.small('rivertown', events=['hall', 'plague']), towns.small(towns.variant(tmp_path, 'rivertown', EMPTY), events=['hall', 'plague'])
    plain = lambda T: [{k: v.wkb if hasattr(v, 'wkb') else v for k, v in e.items() if k in ('id', 'kind', 'start', 'end', 'cause', 'why', 'geom')} for e in T.f]; assert plain(a) == plain(b) and a.log == b.log


def test_the_years_are_those_of_the_context(tmp_path):
    """And the scenario may change them."""
    culture = open(towns.os.path.join(towns.ROOT, 'scenarios', 'cultures', 'northwest-europe.toml')).read(); a, b = culture.index('\n[time]'), culture.index('\n[growth]'); (tmp_path / 'people.toml').write_text(culture[:a] + culture[b:])
    file = tmp_path / 'town.toml'; towns.variant(tmp_path, 'rivertown', EMPTY + '[time]\nstart = 1100\nend = 1500\nstep = 10\n', more='[time]\nend = 1400')
    file.write_text(file.read_text().replace(f'{towns.ROOT}/scenarios/cultures/northwest-europe.toml', 'people.toml')); assert scenario.load(file)['time'] == dict(start=1100, end=1400, step=10)


def test_a_context_carries_on(carried):
    T = carried; assert len(T.peoples) == 2 and len(T.contexts) == 1 and T.context.end is None
    assert len(happened(T, 'sickness')) == 1 and happened(T, 'sickness')[0][0] < HANDED_ON          # nothing keeps it from striking again but that it has happened
    assert {l['id']: l['start'] for l in T.eras if l['part'] == 'context'} == drawn(FIRST)


def test_its_settings_hold_for_both_peoples(carried):
    war = drawn(FIRST)['war']; assert war > HANDED_ON; ask = lambda t: carried.people.setting('trade.volume', t, carried.site.layers, carried.context.layers)
    assert ask(war - 5) == 1.5 and ask(war) == .5 and carried.now('trade.volume') == .5


def test_another_context_takes_its_place(replaced):
    T = replaced; assert [(c.start, c.end) for c in T.contexts] == [(50, HANDED_ON), (HANDED_ON, None)]
    assert [t for _, t in happened(T, 'sickness')] == ['A sickness', 'Another sickness']
    assert {(l['id'], l['start']) for l in T.eras if l['part'] == 'context'} == {('peace', drawn(FIRST)['peace']), ('peace', drawn(SECOND, [1])['peace'])}          # the war never came
    assert T.now('trade.volume') == 1.2


def test_both_towns_are_whole(carried, replaced):
    """All but two rules, for known faults (`gate` and `emptied` in known.py)."""
    for T in (carried, replaced): assert not towns.undeclared(T) and not rules.problems(rules.from_town(T), [r for r in rules.RULES if r not in ('ways_out', 'gates_in_walls')])


def test_the_same_file_named_again_carries_on(tmp_path):
    first, later = (lambda sc: (sc, sc['then'][0]))(scenario.load(towns.variant(tmp_path, 'roman-grid', FIRST, then='context = "town-context.toml"') + '.toml')); assert not later['new_context']
    assert [e for e in later['events'] if e['id'] == 'sickness'] == [e for e in first['events'] if e['id'] == 'sickness']


def test_a_change_of_the_scenario_carries_on_too(tmp_path):
    change = '[[events]]\nid = "sickness"\ntitle = "The sickness of this town"\n'; file = tmp_path / 'town.toml'; towns.variant(tmp_path, 'roman-grid', FIRST); file.write_text(file.read_text().replace('[[then]]\n', change + '\n[[then]]\n'))
    sc = scenario.load(file); assert [(e['title'], e['part']) for p in (sc, sc['then'][0]) for e in p['events'] if e['id'] == 'sickness'] == [('The sickness of this town', 'context')] * 2


def test_the_site_carries_on_under_a_bare_culture(tmp_path):
    """As the first scenario has it. The later people get no merchants yet (that is for the forms of a culture)."""
    more = f'''
[[events]]
id = "handed_on"
maker = "newcomers"
title = "Others come"
cause = "x"
when = {{ earliest = 1300 }}
do = [{{ verb = "succeed", settled = 20 }}]
[[then]]
culture = "{towns.ROOT}/scenarios/cultures/northwest-europe.toml"
[then.changes]
texts = {{ plot_first = "x" }}
names = {{ town_a = ["A"], town_b = ["b"], sea = ["C", "D"] }}'''
    first, later = (lambda sc: (sc, sc['then'][0]))(scenario.load(towns.variant(tmp_path, 'harbour', FIRST, more=more) + '.toml')); held = lambda p: [e for e in p['events'] if e['part'] in ('site', 'context')]
    assert held(first) == held(later) and [e['id'] for e in held(later)] == ['storm', 'silting', 'decline', 'drowning', 'sickness'] and not later['new_context']


def test_later_people_may_not_change_what_carries_on(tmp_path):
    name = towns.variant(tmp_path, 'roman-grid', FIRST, more='[[then.changes.events]]\nid = "sickness"\ntitle = "Mine"')
    with pytest.raises(ValueError, match='number 1: its "changes" touch the event "sickness" of the context, which carries on'): scenario.load(name + '.toml')


def test_later_people_may_change_what_they_bring(tmp_path):
    (tmp_path / 'second.toml').write_text(SECOND); name = towns.variant(tmp_path, 'roman-grid', FIRST, then='context = "second.toml"', more='[[then.changes.events]]\nid = "sickness"\ntitle = "Mine"')
    assert [(e['title'], e['part']) for e in scenario.load(name + '.toml')['then'][0]['events'] if e['id'] == 'sickness'] == [('Mine', 'context')]


@pytest.mark.parametrize('context, says', [
    (EMPTY + LAYER % ('masonry', 'x', 1200, 1), 'northwest-europe.toml and town-context.toml both hold the layer "masonry"'),
    (EMPTY + '[time]\nend = 1500', 'both set "time.end"; two parts must not overlap'),
    (EMPTY + '[plots]\nwidth = [1, 2]', r'\[parts\] context: town-context.toml has an unknown key "plots"; a context may hold: context, events, layers, time'),
    ('[time]\nend = 1500', r'has no \[context\], so it is not a context'),
    ('[context]\nname = "x"', r'needs a "title" in \[context\]'),
    (EMPTY + SICKNESS.replace('earliest', 'after = "wall"\ngap') % ('x', 5), 'event "sickness" is of the context and waits for the event "wall", which is of the culture'),
], ids=['a layer of the culture', 'a year of the culture', 'a key of a culture', 'no title', 'another title', 'an event of the culture'])
def test_a_context_is_refused(tmp_path, context, says):
    with pytest.raises(ValueError, match=says): scenario.load(towns.variant(tmp_path, 'rivertown', context) + '.toml')


@pytest.mark.parametrize('name', towns.SCENARIOS)
def test_no_event_names_what_is_in_another_part(name):
    sc = scenario.load(towns.path(name))
    for p in (sc, *sc.get('then', [])):
        part = {k: {e['id']: e['part'] for e in p[k]} for k in scenario.BY_ID}
        assert all(part[k][e['when'][w]] == e['part'] for e in p['events'] for w, k in (('after', 'events'), ('layer', 'layers')) if w in e['when'])


# ---- events ask about the town
def test_walls_down_and_up_again():
    wall = next(e for e in scenario.load(towns.path('rivertown'))['events'] if e['id'] == 'wall'); say = dict(maker='x', title='x', cause='x')
    more = [dict(say, id='siege', when=dict(walled_for=20), do=[dict(verb='unenclose', why='x')]), dict(say, id='again', when=dict(unwalled_for=30), do=wall['do'])]
    T = towns.small('rivertown', events={'wall': 1150}, houses=100, changes=dict(events=more)); year = {l['id']: l['year'] for l in T.log}; assert (year['wall'], year['siege'], year['again']) == (1150, 1170, 1200)


def asked(condition, value, **town): return bool(events.CONDITIONS[condition]['run'](SimpleNamespace(**town), value))


def test_a_wall_that_was_cut_is_as_old_as_it_was():
    f = [dict(kind='oldwall', start=100, end=300), dict(kind='wall', start=300, end=400, replaces=[0]), dict(kind='wall', start=400, end=None, replaces=[1])]
    assert [asked('walled_for', n, f=f, wall=f[2], walled=True, t=410) for n in (0, 110, 111)] == [True, True, False]
    assert not asked('walled_for', 0, f=f, wall=None, walled=False, t=410)


def test_a_wall_of_people_long_gone_is_no_loss():
    ask = lambda n, came, **wall: asked('unwalled_for', n, wall=wall or None, walled=bool(wall) and wall['end'] is None, people=SimpleNamespace(start=came), t=500)
    assert ask(100, 300, end=400) and not ask(101, 300, end=400) and not ask(0, 450, end=400) and not ask(0, 300, end=None) and not ask(0, 300)


def test_what_became_of_the_last_quay():
    ask = lambda how, n, *quays: asked(how, n, quays=[dict(end=e, lost=l) if l else dict(end=e) for e, l in quays], t=500)
    assert ask('quay_dry_for', 20, (480, 'dry')) and not ask('quay_dry_for', 25, (480, 'dry')) and not ask('quay_lost_for', 0, (480, 'dry')) and ask('quay_lost_for', 20, (300, 'dry'), (480, 'taken'))
    assert not any(ask(how, 0, *q) for how in ('quay_dry_for', 'quay_lost_for') for q in ([], [(480, 'dry'), (None, None)], [(480, None)]))          # none ever, one that stands, one buried behind a new front
