"""Random draws belong to a named thing: adding, removing or moving one event or layer leaves what is drawn for all the others alone. This looks at what is drawn before
a town begins, so no town is grown. When an event then happens still depends on the town, and on which events are tried before it."""
import numpy as np
import pytest
import towns
from rivertown import scenario
from rivertown.outside import Outside
from rivertown.people import People

LISTS = scenario.BY_ID
ROUTES = [dict(id=i, title='x', weight=[1, 2], side=s, names=list('ABCDEF')) for i, s in (('silk', 'east'), ('salt', 'any'), ('wool', 'any'))]          # no scenario has any yet
NEW = dict(events=dict(id='comet', maker='x', title='x', cause='x', when=dict(earliest=1200, spread=50, odds=.5), do=[]), layers=dict(id='comet', title='x', start=1200, spread=50), routes=dict(id='comet', title='x', weight=[1, 2], side='any', names=['A', 'B']))


def peoples(sc): return [sc, *sc.get('then', [])]


def drawn(sc, seed):
    """All that is drawn by name, by people, list and id: whether an event can happen and how early or late, with the state of its stream for later draws; how early or late a layer is; and all there is to a route."""
    out = {}; start, step = sc['time']['start'], sc['time']['step']; site = Outside('site', sc, seed, start, step)
    for n, p in enumerate(peoples(sc)):
        who = People(p, n, seed, start, step); own = {l['id']: l for l in p['layers']}
        for part in [who, site, *([who.brings] if who.brings else [])]:
            out |= {(n, 'events', i): (f.may, f.by, f.rng.bit_generator.state['state']['state']) for i, f in part.fates.items()}
            out |= {(n, 'layers', i): l['start'] - own[i]['start'] for i, l in part.layers.all.items()} | {(n, 'routes', r['id']): r for r in getattr(part, 'routes', [])}
        out[n, 'the people', ''] = who.town, who.base
    return out


def changes(entries):
    """Every way to take one entry out of a list, to change one, mostly in time, to move one in the list, or to add one, as (id, new list)."""
    for k, e in enumerate(entries):
        rest = entries[:k] + entries[k + 1:]; later = {**e, 'weight': [3, 4]} if 'weight' in e else {**e, 'start': e['start'] + 100} if 'start' in e else {**e, 'when': {**e['when'], 'earliest': e['when'].get('earliest', 0) + 100}}
        yield from ((e['id'], rest), (e['id'], entries[:k] + [later] + entries[k + 1:]), (e['id'], [e] + rest), (e['id'], rest + [e]))


def load(name):
    sc = scenario.load(towns.path(name)); sc['routes'] = [{**r, 'part': 'context'} for r in ROUTES]; return sc


def disturbed(name, seed, draw=drawn):
    """What is drawn otherwise after a change to something else, as text."""
    sc = load(name); before = draw(sc, seed); out = set()
    for n, p in enumerate(peoples(sc)):
        for k in LISTS:
            was = p[k]
            for id, now in [*changes(was), *(('comet', [{**NEW[k], 'part': part}] + was) for part in ('culture', 'context') if k != 'routes' or part == 'context')]:
                p[k] = now; after = draw(sc, seed); out |= {f'{key} after a change to the {k[:-1]} {id}' for key in before if key != (n, k, id) and after.get(key) != before[key]}
            p[k] = was
    return out


@pytest.mark.parametrize('name', towns.SCENARIOS)
def test_a_change_to_one_leaves_the_others_alone(name): assert not disturbed(name, 3)


@pytest.mark.parametrize('name', towns.SCENARIOS)
def test_moving_to_another_part_keeps_the_dates(name):
    """From the people to the context they brought, or back."""
    sc = scenario.load(towns.path(name)); before = drawn(sc, 3)
    for p in peoples(sc):
        for k in ('events', 'layers'):
            if p['new_context']: p[k] = [{**e, 'part': dict(culture='context', context='culture').get(e['part'], e['part'])} for e in p[k]]
    assert drawn(sc, 3) == before


def test_a_shared_stream_is_caught():
    def draw(sc, seed): rng = np.random.default_rng(seed); return {(0, 'events', e['id']): rng.random() for e in sc['events']}
    assert disturbed('rivertown', 3, draw)
