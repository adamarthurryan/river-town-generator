"""The tools say what differs, whatever the ids are. They are tried on saved towns, so nothing is grown."""
import copy, json, os, sys
import pytest
import towns

sys.path.insert(0, os.path.join(towns.ROOT, 'tools'))
import compare, grow, report

pytestmark = pytest.mark.xdist_group('tools')


@pytest.fixture(scope='module')
def saved():
    with open(towns.saved('millford')) as f: return json.load(f)


@pytest.fixture
def new(saved): return copy.deepcopy(saved)


def moved_on(rows, first, by=1):
    """The rows with every id from `first` on moved up, as when a record is put in."""
    up = lambda i: i + by if i >= first else i
    for e in rows:
        for k in ('id', 'road', 'plot'):
            if type(e.get(k)) is int: e[k] = up(e[k])
        if 'replaces' in e: e['replaces'] = [up(i) for i in e['replaces']]


def test_the_list_names_every_viewer_town():
    """And each file says it was made as the list has it."""
    listed = compare.viewer_towns(); assert sorted(t['name'] for t in listed) == towns.VIEWER
    for t in listed:
        with open(towns.saved(t['name'])) as f: f.readline(); m = json.loads(f.readline().rstrip(',\n'))
        assert (m['scenario'], m['seed'], m['options'], m['note']) == (t['scenario'], t['seed'], t.get('options', {}), t.get('note', ''))


def test_how_a_town_was_made_is_no_difference(saved, new): new[0].pop('scenario'); new[0]['options'] = {'river': 5}; assert not compare.differences(saved, new)


def test_one_record_more(saved, new):
    """All later ids shift, and still one record is new."""
    moved_on(new, 1000); new.append(dict(id=1000, kind='building', start=1234, maker='test', cause='A test', g=[0, 0, 5, 0, 5, 5])); same, changed, gone, added = compare.match(saved, new)
    assert not changed and not gone and [e['start'] for e in added] == [1234] and 'first differs in 1234' in compare.differences(saved, new)


def test_only_the_ids_differ(saved, new): moved_on(new, 1000); assert any('only their ids' in l for l in compare.differences(saved, new))


def test_a_record_that_ends_at_another_time(saved, new):
    e = next(e for e in new if e['kind'] == 'building' and e.get('end')); e['end'] += 5; (year, a, b, keys), = compare.match(saved, new)[1]; assert (year, keys) == (e['end'] - 5, ['end'])


def test_events_that_move_come_and_go(saved, new):
    log = new[0]['log']; plague = next(l for l in log if l['id'] == 'plague'); plague['year'] += 10; log[:] = [l for l in log if l['id'] != 'bridge'] + [dict(year=1300, id='fire', title='The great fire', note='', short='Fire')]
    lines = [l.strip() for l in compare.differences(saved, new)]; assert {'gone: A bridge replaces the ford, 1190', 'new: The great fire, 1300', 'moved: Plague, 1475 to 1485'} <= set(lines)


def test_the_file_says_which_part_things_came_from(saved):
    m = saved[0]; assert {l['part'] for l in m['layers']} | {l['part'] for l in m['log'] if l['id'] != 'found' and not l.get('minor')} <= {'site', 'context', 'culture', 'scenario'}


def test_a_thing_from_another_part_is_told_so(saved, new):
    next(l for l in new[0]['log'] if l['id'] == 'plague')['part'] = 'another'; assert any(l.strip().startswith('from another part: Plague, ') and l.endswith(' to another') for l in compare.differences(saved, new))


def test_households(saved): assert grow.houses(saved) == 373


@pytest.mark.parametrize('name, scenario', [('thornmouth', 'harbour'), ('stancester', 'roman-grid')])
def test_a_page_for_a_saved_town(name, scenario):
    sc = grow.scenario.load(grow.path(scenario))
    with open(towns.saved(name)) as f: t = report.Town(json.load(f), 1, sc)
    page = report.page([t], [(2, 'a lane crosses open water')], sc, scenario); assert t.meta['name'] in page and 'Seed 2 gave no town. The generator failed: a lane crosses open water.' in page and len(page) < 2e5


def test_a_page_for_a_town_that_failed(new):
    """One with three houses left, and one with none."""
    sc = grow.scenario.load(grow.path('rivertown')); ps = [e for e in new if e['kind'] == 'plot' and e.get('end') is None]; pages = []
    for left in (3, 0):
        for e in ps[left:]: e['end'] = 1700
        t = report.Town(new, 1, sc); assert t.houses == left; pages.append(report.page([t], [], sc, 'rivertown'))
    assert '3 households in 1750' in pages[0] and '0 households in 1750' in pages[1]


def test_chains_come_from_the_data():
    """`after` and `layer` are links. A condition nobody has heard of yet is shown as a question about the town."""
    sc = copy.deepcopy(grow.scenario.load(grow.path('harbour'))); when = {e['id']: e['when'] for e in sc['events']}; when['fire'] |= dict(below=dict(wall=dict(worth=.5)), layer='artillery'); when['market']['near_enough'] = 7
    with open(towns.saved('thornmouth')) as f: t = report.Town(json.load(f), 1, sc)
    got = {l['id']: l['waited'] for l in t.events}; assert got['fire'] == [('state', 'wall.worth below 0.5', None), ('era', 'Cannon make the wall useless', 1620)] and got['market'] == [('state', 'near enough 7', None)]
    assert got['reclaim'] == [('event', 'A quay is built', 1080)] and got['quay'] == []


# ---- towns of the new generator, as kept in tests/packs/grown/
def kept(name):
    with open(os.path.join(towns.ROOT, compare.NEW, name + '.json')) as f: return json.load(f)


def test_the_kept_new_towns_are_listed(): assert sorted(t['name'] for t in compare.viewer_towns(new=True)) == sorted(f[:-5] for f in os.listdir(os.path.join(towns.ROOT, compare.NEW)) if f.endswith('.json'))


def test_a_page_for_new_towns():
    sc = grow.pack('rivertown'); ts = [report.Town(kept(f'rivertown-{s}'), s, sc) for s in (1, 2)]; page = report.page(ts, [], sc, 'rivertown')
    # Since 5.1 the new towns tell their great works, as events of their pack.
    assert 'packs/scenarios/rivertown.py' in page and 'Trade picks up' in page and ts[0].houses > 0
    assert all(l['id'].startswith('northwest_europe.') for l in ts[0].events)


def test_new_towns_that_differ():
    old = kept('rivertown-1'); new = copy.deepcopy(old); assert compare.differences(old, new) == []
    new[0]['layers'][0]['start'] += 5; new = [e for e in new if e.get('id') != max(e['id'] for e in old if e['kind'] == 'plot')]
    lines = compare.differences(old, new); assert any('moved: Trade picks up' in l for l in lines) and any('households at the end' in l for l in lines)
