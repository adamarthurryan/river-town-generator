"""Grows towns for the tests: whole ones as `generate.py` would, and small ones that take seconds. Each is grown once in a run and shared, so a test must not
change the town it is given."""
import copy, functools, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from rivertown import scenario
from rivertown.town import Town

SCENARIOS = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, 'scenarios', '*.toml')))          # a new scenario joins by itself
VIEWER = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, 'web', '*.json')))


def path(name): return os.path.join(ROOT, 'scenarios', f'{name}.toml')
def saved(name): return os.path.join(ROOT, 'web', f'{name}.json')


@functools.cache
def whole(name, seed):
    """A town as `generate.py` grows it. Raises Reject where that would reroll."""
    return Town(seed, 0, scenario.load(path(name))).run()


def small(name, seed=1, events=(), houses=60, years=300, metres=900, changes=None):
    """A town of about so many `houses`, grown over so many `years` on a map so many `metres` across, by the rules of a scenario but without its checks and
    its events. It keeps its layers, its trades and its compounds. A test adds back what it is about:

    events    the ids of the events to keep, as the scenario has them. Or a table of id = the year it happens, or id = a whole new `when`
    changes   tables laid over the scenario, by the same rules as a scenario over its parts

    A scenario where one people follows another keeps the later ones only if the event that hands the town on is kept. They share the years evenly."""
    sc = copy.deepcopy(scenario.load(path(name))); when = events if isinstance(events, dict) else dict.fromkeys(events); then = sc.pop('then', [])
    if odd := set(when) - {e['id'] for p in [sc, *then] for e in p['events']}: raise ValueError(f'{name} has no event "{sorted(odd)[0]}"')
    for p in (sc, *then): p['events'] = [e for e in p['events'] if e['id'] in when]
    if not any(v['verb'] == 'succeed' for e in sc['events'] for v in e['do']): then = []
    sc = scenario.lay(sc, changes or {}); peoples = [sc, *then]; start = sc['time']['start']; share = years / len(peoples)
    for i, p in enumerate(peoples):
        p.pop('checks', None); p['time'] = {**p['time'], 'start': start, 'end': start + years}; p['map'] = {**sc['map'], 'width': metres, 'height': metres}
        p['growth'] = dict(max_houses=[houses - 5, houses - 5], mid=start + share * (i + .5), width=share / 10)
        for e in p['events']:
            w = when.get(e['id'])
            if w is not None: e['when'] = w if isinstance(w, dict) else dict(earliest=w)
        scenario.checked(p)
    if then: sc['then'] = then
    return Town(seed, 0, sc).run()
