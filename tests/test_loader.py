"""What the loader takes, and what it refuses by name."""
import copy
import pytest
import towns
from rivertown import scenario


@pytest.mark.parametrize('name', towns.SCENARIOS)
def test_scenario_loads(name): assert scenario.load(towns.path(name))['events']


def verb(event, i, **more):
    """An event of whichever culture has it, with one of its verbs changed."""
    e = next(e for k in ('rivertown', 'medina') for e in scenario.load(towns.path(k))['events'] if e['id'] == event); return dict(id=event, do=[{**v, **more} if j == i else v for j, v in enumerate(e['do'])])


@pytest.mark.parametrize('name, changes, says', [
    ('rivertown', {'plots': {'widht': 3}}, r'\[plots\] has an unknown key "widht"'),
    ('rivertown', {'agents': {'tanner': {'needs': {'watr': 1.0}}}}, 'watr'),
    ('rivertown', {'agents': {'tanner': {'project': 'guild'}}}, 'unknown project "guild"'),
    ('rivertown', {'agents': {'tanner': {'needs': {'landing': 1.0}}}}, 'landing'),
    ('harbour', {'agents': {'tanner': {'needs': {'downstream': 1.0}}}}, 'downstream'),
    ('rivertown', {'events': [{'id': 'wall', 'do': [{'verb': 'fly'}]}]}, 'event "wall" has an unknown verb "fly"'),
    ('rivertown', {'events': [{'id': 'wall', 'when': {'after': 'conquest'}}]}, 'waits for an unknown event "conquest"'),
    ('rivertown', {'events': [{'id': 'wall', 'when': {'below': {'wall': {'wort': 1}}}}]}, 'asks about an unknown setting "wall.wort"'),
    ('rivertown', {'events': [{'id': 'wall', 'when': {'below': 0.5}}]}, 'needs settings with a number each for "below"'),
    ('rivertown', {'events': [{'id': 'wall', 'when': {'quay_dry_for': 10}}]}, 'has the condition "quay_dry_for", '),
    ('harbour', {'events': [{'id': 'quay', 'when': {'after': 'storm'}}]}, 'event "quay" is of the culture and waits for the event "storm", which is of the site'),
    ('rivertown', {'events': [{'id': 'bridge', 'when': {'layer': 'trade'}}]}, 'waits for the layer "trade", which is of the context'),
    ('rivertown', {'time': {'end': 900}}, r'\[time\] needs "start", "end" and "step"'),
    ('rivertown', {'events': [{'id': 'wall', 'note': '{ships}'}]}, 'unknown fact "{ships}"'),
    ('rivertown', {'layers': [{'id': 'trade', 'sets': {'trade': {'volum': 2.0}}}]}, 'unknown setting "trade.volum"'),
    ('rivertown', {'texts': {'hello': 'x'}}, r'\[texts\] has an unknown key "hello"'),
    ('rivertown', {'texts': {'track': 'To {place}'}}, r'\[texts\] may use no {} in "track"'),
    ('rivertown', {'settings': {'lane': {'cover_rate': 0.01}}}, r'\[texts\] has no cover, cover_use, needed for rooms over lanes'),
    ('rivertown', {'layers': [{'id': 'trade', 'sets': {'lane': {'cover_rate': 0.01}}}]}, 'needed for rooms over lanes'),
    ('rivertown', {'settings': {'material': {'timber': {'pull': 0}}}}, 'gives no material a pull'),
    ('rivertown', {'plots': {'yard_material': 'straw'}}, 'unknown "yard_material", "straw"'),
    ('medina', {'events': [{'id': 'wall', 'do': [{'verb': 'enclose', 'title': 'x', 'takes_in': 0.9, 'why': 'x', 'material': 'straw'}]}]}, 'needs one of the materials for "material"'),
    ('rivertown', {'events': [verb('hall', 0, roles=['aprat'])]}, 'verb "stronghold" has an unknown role "aprat"; the roles are: apart, enclosed, shops, trade'),
    ('rivertown', {'events': [verb('market', 0, roles=['shops'])]}, 'verb "open_square" cannot have the role "shops"; it can have: enclosed, trade'),
    ('medina', {'events': [verb('suq', 0, roles=['trade'])]}, 'verb "market_street" must have the role "shops"'),
    ('rivertown', {'events': [verb('market', 0, most=0)]}, 'needs a whole number, 1 or more for "most"'),
    ('rivertown', {'agents': {'church': {'roles': ['holy']}}}, 'agent "church" has an unknown role "holy"'),
    ('rivertown', {'agents': {'church': {'roles': ['shops']}}}, 'agent "church" needs both the role "shops" and a table "shops"'),
    ('medina', {'agents': {'mosque': {'roles': ['shops'], 'shops': {'front': [2, 3], 'depth': [2, 3]}}}}, 'agent "mosque" has no "yard"'),
], ids=['key', 'field', 'project', 'field of the sea', 'field of a river', 'verb', 'event', 'setting asked about', 'below a number', 'quay without a sea', 'event of another part', 'layer of another part', 'an end before the start', 'fact', 'setting', 'word', 'quote in a word', 'word for a setting', 'word for a layer', 'nothing to build with', 'material of yards', 'material of a wall',
        'role', 'role of a square', 'a suq without shops', 'most', 'role of a compound', 'shops not laid out', 'shops without a yard'])
def test_refused_by_name(name, changes, says):
    with pytest.raises(ValueError, match=says): scenario.checked(scenario.lay(copy.deepcopy(scenario.load(towns.path(name))), changes))


def without(name, *words, **more):
    """A scenario with some of its words taken out, and other tables laid over it."""
    sc = scenario.lay(copy.deepcopy(scenario.load(towns.path(name))), more)
    for w in words: del sc['texts'][w]
    return sc


@pytest.mark.parametrize('word, needs', [('gate', 'the verb "enclose"'), ('plot_ring', 'the verb "wall_street"'), ('plot_market', 'a place to trade'), ('split', 'splitting plots'), ('lane_trade', 'trades that open a lane'),
                                         ('postern', 'gates opened later'), ('track', 'the founding of a town'), ('lane_cut', 'every town')])
def test_a_missing_word_names_what_needs_it(word, needs):
    with pytest.raises(ValueError, match=f'has no .*{word}.*, needed for {needs}'): scenario.checked(without('rivertown', word))


def test_words_of_what_is_off_are_not_asked_for():
    """Rooms over lanes and dead ends are off, and this town has no wall and no market. It may keep a word all the same."""
    sc = without('rivertown', 'gate', 'gate_cause', 'postern', 'postern_cause', 'gate_later', 'plot_outside', 'plot_ring', events=[]); sc['texts']['cover_use'] = 'room'
    sc['events'] = [e for e in sc['events'] if e['id'] not in ('wall', 'unwall')]; assert scenario.checked(sc)


def test_newcomers_need_words_for_what_may_still_stand():
    """The Romans built a wall, so whoever follows needs a word for a plot outside it, but no words for gates."""
    sc = without('rivertown', 'gate', 'gate_cause', 'postern', 'postern_cause', 'gate_later', 'plot_outside', 'plot_ring', 'founded', 'founded_note', 'track'); sc['events'] = [e for e in sc['events'] if e['id'] not in ('wall', 'unwall')]
    with pytest.raises(ValueError, match='has no plot_outside, needed for the verb "wall_grid" of an earlier people'): scenario.checked(sc, [scenario.load(towns.path('roman-grid'))])
    sc['texts']['plot_outside'] = 'Outside the old wall'; assert scenario.checked(sc, [scenario.load(towns.path('roman-grid'))])


def write(tmp_path, site, culture, more=''):
    for k, text in (('site', site), ('culture', culture)): (tmp_path / f'{k}.toml').write_text(text)
    p = tmp_path / 'top.toml'; p.write_text(f'[parts]\nsite = "site.toml"\nculture = "culture.toml"\n{more}'); return p


def test_parts_may_not_overlap(tmp_path):
    with pytest.raises(ValueError, match='both set "traffic.ford_wait"'): scenario.combine(write(tmp_path, '[site]\nkind = "river"\n[traffic]\nford_wait = 1', '[traffic]\nford_wait = 2'))


def test_scenario_goes_on_top(tmp_path):
    sc = scenario.combine(write(tmp_path, '[site]\nkind = "river"', '[plots]\nwidth = [1, 2]\nform = "strips"', '[plots]\nwidth = [3, 4]')); assert sc['plots'] == dict(width=[3, 4], form='strips')


def test_culture_is_no_site(tmp_path):
    with pytest.raises(ValueError, match='has no .site., so it is not a site'): scenario.combine(write(tmp_path, '[plots]\nwidth = [1, 2]', '[lanes]\ngap = 1'))


@pytest.mark.filterwarnings('ignore:.*has not been written for land like this')
def test_nature_need_not_know_the_materials(tmp_path):
    """The earthquake takes `weak` houses first, and the people of the river town know no such thing. An event of their own may not say it."""
    file = tmp_path / 'town.toml'; towns.variant(tmp_path, 'rivertown'); file.write_text(file.read_text().replace('sites/river.toml', 'sites/dry-valley.toml')); sc = scenario.load(file); assert any(e['id'] == 'earthquake' for e in sc['events'])
    with pytest.raises(ValueError, match='needs a property of some material for "always"'): scenario.checked(scenario.lay(sc, dict(events=[verb('fire', 0, always='weak')])))


def test_small_town_refuses_an_unknown_event():
    with pytest.raises(ValueError, match='has no event "flood"'): towns.small('rivertown', events=['flood'])
