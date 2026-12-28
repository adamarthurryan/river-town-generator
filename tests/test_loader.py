"""What the loader takes, and what it refuses by name."""
import copy
import pytest
import towns
from rivertown import scenario


@pytest.mark.parametrize('name', towns.SCENARIOS)
def test_scenario_loads(name): assert scenario.load(towns.path(name))['events']


@pytest.mark.parametrize('name, changes, says', [
    ('rivertown', {'plots': {'widht': 3}}, r'\[plots\] has an unknown key "widht"'),
    ('rivertown', {'agents': {'tanner': {'needs': {'watr': 1.0}}}}, 'watr'),
    ('rivertown', {'agents': {'tanner': {'project': 'guild'}}}, 'unknown project "guild"'),
    ('rivertown', {'agents': {'tanner': {'needs': {'landing': 1.0}}}}, 'landing'),
    ('harbour', {'agents': {'tanner': {'needs': {'downstream': 1.0}}}}, 'downstream'),
    ('rivertown', {'events': [{'id': 'wall', 'do': [{'verb': 'fly'}]}]}, 'event "wall" has an unknown verb "fly"'),
    ('rivertown', {'events': [{'id': 'wall', 'when': {'after': 'conquest'}}]}, 'waits for an unknown event "conquest"'),
    ('rivertown', {'events': [{'id': 'wall', 'note': '{ships}'}]}, 'unknown fact "{ships}"'),
    ('rivertown', {'layers': [{'id': 'trade', 'sets': {'trade': {'volum': 2.0}}}]}, 'unknown setting "trade.volum"'),
    ('rivertown', {'texts': {'hello': 'x'}}, r'\[texts\] has an unknown key "hello"'),
    ('rivertown', {'texts': {'track': 'To {place}'}}, r'\[texts\] may use no {} in "track"'),
], ids=['key', 'field', 'project', 'field of the sea', 'field of a river', 'verb', 'event', 'fact', 'setting', 'word', 'quote in a word'])
def test_refused_by_name(name, changes, says):
    with pytest.raises(ValueError, match=says): scenario.checked(scenario.lay(copy.deepcopy(scenario.load(towns.path(name))), changes))


def write(tmp_path, site, culture, more=''):
    for k, text in (('site', site), ('culture', culture)): (tmp_path / f'{k}.toml').write_text(text)
    p = tmp_path / 'top.toml'; p.write_text(f'[parts]\nsite = "site.toml"\nculture = "culture.toml"\n{more}'); return p


def test_parts_may_not_overlap(tmp_path):
    with pytest.raises(ValueError, match='both set "rock.tilt"'): scenario.combine(write(tmp_path, '[site]\nkind = "river"\n[rock]\ntilt = 1', '[rock]\ntilt = 2'))


def test_scenario_goes_on_top(tmp_path):
    sc = scenario.combine(write(tmp_path, '[site]\nkind = "river"', '[plots]\nwidth = [1, 2]\nform = "strips"', '[plots]\nwidth = [3, 4]')); assert sc['plots'] == dict(width=[3, 4], form='strips')


def test_culture_is_no_site(tmp_path):
    with pytest.raises(ValueError, match='has no .site., so it is not a site'): scenario.combine(write(tmp_path, '[plots]\nwidth = [1, 2]', '[lanes]\ngap = 1'))


def test_small_town_refuses_an_unknown_event():
    with pytest.raises(ValueError, match='has no event "flood"'): towns.small('rivertown', events=['flood'])
