"""How a culture is put together for the land it is on: the traditions it uses, its core, and its forms (`scenario.read_people`). And that people grow a town on a land
they do not know, and as newcomers on a coast."""
import warnings
import pytest
import rules, towns
from rivertown import land, scenario

pytestmark = pytest.mark.xdist_group('lands')
RIVER, COAST = '[site]\nkind = "river"\nclimate = "green"\n', '[site]\nkind = "harbour"\nclimate = "dry"\n'
ONE, TWO = '[tradition]\ntitle = "One"\n[lanes]\ngap = 1\nbank = 1\n', '[tradition]\ntitle = "Two"\n[lanes]\nbend = 2\n'
EVENT = '[[%s]]\nid = "%s"\ntitle = "%s"\n'


def combined(folder, culture, site=RIVER, more='', **files):
    """A scenario, laid but not checked, of a culture and a site given as text, with other `files` beside them."""
    for k, text in dict(files, site=site, culture=culture).items(): (folder / f'{k}.toml').write_text(text)
    top = folder / 'top.toml'; top.write_text(f'[parts]\nsite = "site.toml"\nculture = "culture.toml"\n{more}'); return scenario.combine(top)


# ---- what is laid over what
def test_a_culture_goes_over_its_traditions(tmp_path):
    sc = combined(tmp_path, 'uses = ["one.toml", "two.toml"]\n[lanes]\nbank = 5\n', one=ONE + EVENT % ('events', 'a', 'A'), two=TWO)
    assert sc['lanes'] == dict(gap=1, bank=5, bend=2) and [e['part'] for e in sc['events']] == ['culture'] and not {'uses', 'tradition'} & set(sc)


def test_a_form_goes_over_the_core_and_the_scenario_over_all(tmp_path):
    form = '[on.river]\nuses = ["one.toml"]\n[on.river.lanes]\nbank = 7\n' + EVENT % ('on.river.events', 'a', 'By the river'); core = '[lanes]\nbank = 5\nkeep = 5\nbend = 5\n' + EVENT % ('events', 'a', 'A')
    sc = combined(tmp_path, core + form, more='[lanes]\nbend = 9\n', one=ONE); assert sc['lanes'] == dict(bank=7, keep=5, bend=9, gap=1)
    assert [(e['title'], e['part']) for e in sc['events']] == [('By the river', 'culture')] and 'on' not in sc


@pytest.mark.parametrize('site, more, applied', [(RIVER, '', {'river', 'green'}), (COAST, '', {'sea', 'dry'}), (COAST, '[site]\nclimate = "green"\n', {'sea', 'green'})], ids=['river', 'coast', 'a scenario changes the climate'])
def test_forms_apply_where_they_should_and_only_there(tmp_path, site, more, applied):
    assert set(combined(tmp_path, ''.join(f'[on.{k}.texts]\n{k} = "x"\n' for k in sorted(land.LANDS)), site, more)['texts']) == applied


def test_two_forms_may_use_one_tradition(tmp_path):
    sc = combined(tmp_path, ''.join(f'[on.{k}]\nuses = ["one.toml"]\n[on.{k}.lanes]\n{v} = 9\n' for k, v in (('river', 'gap'), ('green', 'bank'))), one=ONE); assert sc['lanes'] == dict(gap=9, bank=9)


def test_every_land_can_be_offered():
    assert land.LANDS == {k for kind in land.KINDS for climate in land.CLIMATES for k in land.offered(dict(kind=kind, climate=climate))}


# ---- what is refused
@pytest.mark.parametrize('culture, site, says', [
    ('uses = ["one.toml", "other.toml"]', RIVER, 'one.toml and other.toml both set "lanes.gap"'),
    ('uses = ["one.toml"]\n[on.river]\nuses = ["other.toml"]', RIVER, 'one.toml and other.toml both set "lanes.gap"'),
    ('[on.river.lanes]\ngap = 1\n[on.green.lanes]\ngap = 2', RIVER, r'culture.toml \[on.river\] and culture.toml \[on.green\] both set "lanes.gap"'),
    ('[on.river.lanes]\ngap = 1\n[on.green]\nuses = ["other.toml"]', RIVER, r'culture.toml \[on.river\] and other.toml both set "lanes.gap"'),
    ('[on.river.traffic]\nford_wait = 1', RIVER + '[traffic]\nford_wait = 2', r'culture.toml \[on.river\] and site.toml both set "traffic.ford_wait"'),
    (EVENT % ('on.river.events', 'flood', 'x'), RIVER + EVENT % ('events', 'flood', 'x'), r'culture.toml \[on.river\] and site.toml both hold the event "flood"'),
    ('[on.desert]', RIVER, r'has a form for an unknown land, \[on.desert\]; the lands are: dry, green, river, sea'),
    ('[on.sea.on.dry]', RIVER, r'culture.toml \[on.sea\] has "on", which belongs to a culture, not to a form'),
    ('[on.sea.time]\nend = 1', RIVER, 'has "time", which belongs to a context, not to a form'),
    ('[culture]\nlands = ["desert"]', RIVER, 'needs a list of lands for "lands"'),
    ('[culture]\nland = ["river"]', RIVER, r'may have "lands" in \[culture\], and nothing else'),
    ('uses = "one.toml"', RIVER, 'needs a list of files for "uses"'),
    ('uses = ["culture.toml"]', RIVER, r'has no \[tradition\], so it is not a tradition'),
    ('uses = ["nested.toml"]', RIVER, 'nested.toml has "uses", which belongs to a culture, not to a tradition'),
    ('uses = ["formed.toml"]', RIVER, 'formed.toml has "on", which belongs to a culture, not to a tradition'),
    ('uses = ["placed.toml"]', RIVER, 'placed.toml has "rock", which belongs to a site, not to a tradition'),
    ('uses = ["dated.toml"]', RIVER, 'dated.toml has "time", which belongs to a context, not to a tradition'),
    ('', RIVER + '[agents.fisher]\nproject = "plot"', 'site.toml has "agents", which belongs to a culture or a tradition, not to a site'),
    ('', RIVER + '[weather]', 'site.toml has an unknown key "weather"; a site may hold: events, layers, rock, site, traffic'),
], ids=['two traditions', 'a tradition of a form', 'two forms', 'a form and a tradition', 'a form and a site', 'an event of a form and a site', 'unknown land', 'a form in a form', 'years in a form', 'unknown lands', 'key of [culture]', 'uses is no list',
        'no tradition', 'a tradition that uses another', 'a tradition with a form', 'a tradition with rock', 'a tradition with years', 'a site with people', 'an unknown key of a site'])
def test_refused_by_name(tmp_path, culture, site, says):
    head = '[tradition]\ntitle = "x"\n'; more = dict(one=ONE, other=head + '[lanes]\ngap = 3\n', nested='uses = ["one.toml"]\n' + head, formed=head + '[on.sea]\n', placed=head + '[rock]\ntilt = 1\n', dated=head + '[time]\nend = 1\n')
    with pytest.raises(ValueError, match=says): combined(tmp_path, culture, site, **more)


def test_a_scenario_has_no_forms(tmp_path):
    with pytest.raises(ValueError, match='a scenario may not have "on"'): combined(tmp_path, '', more='[on.sea]')


def test_climate_is_needed_and_known():
    for change, says in ((dict(climate='wet'), 'unknown "climate", \'wet\'; it can be: dry, green'), (None, 'has no climate')):
        sc = scenario.load(towns.path('rivertown')); sc['site'].update(change) if change else sc['site'].pop('climate')
        with pytest.raises(ValueError, match=says): land.check(sc)


# ---- people on lands they know, and on others
def test_our_scenarios_warn_of_nothing():
    with warnings.catch_warnings(): warnings.simplefilter('error'); [scenario.load(towns.path(k)) for k in towns.SCENARIOS]


def test_who_does_not_say_is_not_warned_about(tmp_path):
    with warnings.catch_warnings(): warnings.simplefilter('error'); combined(tmp_path, '', COAST)
    with pytest.warns(UserWarning, match=r'has not been written for land like this \(dry, sea\); it knows: river'): combined(tmp_path, '[culture]\nlands = ["river"]', COAST)


def whole(T): assert T.households > 20 and not towns.undeclared(T) and not rules.problems(rules.from_town(T))


@pytest.mark.parametrize('culture, site, more, says, events', [('roman', 'harbour', '[names]\nsea = ["Vectis", "Lusca"]\n', r'\(sea\); it knows: green, river', ['plan']),
                                                               ('northwest-europe', 'dry-valley', '', r'\(dry\); it knows: green, river, sea', ['hall', 'bridge'])], ids=['Romans on a coast', 'north-west Europeans in a dry valley'])
def test_people_out_of_place_grow_a_town(tmp_path, culture, site, more, says, events):
    at = f'{towns.ROOT}/scenarios'; (tmp_path / 'town.toml').write_text(f'name = "x"\n[parts]\nsite = "{at}/sites/{site}.toml"\nculture = "{at}/cultures/{culture}.toml"\n[time]\nstart = 50\nend = 800\nstep = 5\n[map]\nwidth = 900\nheight = 900\ncell = 5\n{more}')
    with pytest.warns(UserWarning, match=f'has not been written for land like this {says}'): T = towns.small(str(tmp_path / 'town'), events=dict.fromkeys(events, 50))
    whole(T); assert {l['id'] for l in T.log} >= set(events)


def test_a_bare_culture_comes_to_a_coast(tmp_path):
    """It has its form for the sea, so it has words for merchants and fishers, and builds a quay."""
    more = f"""
[[events]]
id = "handed_on"
maker = "newcomers"
title = "Others come"
cause = "x"
when = {{ earliest = 1300 }}
do = [{{ verb = "succeed", settled = 20 }}]
[[then]]
culture = "{towns.ROOT}/scenarios/cultures/northwest-europe.toml"
people = "Newcomers"
"""
    name = towns.variant(tmp_path, 'harbour', more=more)
    T = towns.small(name, events=dict(handed_on=1150, quay=1200)); whole(T); assert len(T.peoples) == 2 and 'quay' in [l['id'] for l in T.log]
    assert {'merchant', 'fisher'} <= {p['trade'] for p in T.f if p['kind'] == 'plot' and p['people'] == 1}
