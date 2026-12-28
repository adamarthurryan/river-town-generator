"""Grows towns for the tests: whole ones as `generate.py` would, and small ones that take seconds. Each is grown once in a run and shared, so a test must not
change the town it is given."""
import copy, functools, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from rivertown import mechanisms, scenario
from rivertown.people import People
from rivertown.town import Town

SCENARIOS = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, 'scenarios', '*.toml')))          # a new scenario joins by itself
VIEWER = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, 'web', '*.json')))



def watch():
    """From now on every people keeps its scenario (`data`), and every question it is asked for a word or a setting (`reads`), as (how, name, answer)."""
    init = People.__init__
    def born(self, sc, *a): self.data, self.reads = sc, set(); init(self, sc, *a)
    def heard(how):
        ask = getattr(People, how)
        def f(self, name, *a, **k): got = ask(self, name, *a, **k); self.reads.add((how, name, got)); return got
        return f
    People.__init__, People.word, People.has_word, People.setting = born, heard('word'), heard('has_word'), heard('setting')


watch()


def undeclared(T):
    """What the peoples of a town were asked that nothing which is on for them declares. The word or setting that turns something on may always be asked, and
    then the answer is that it is off."""
    out = []
    for i, p in enumerate(T.peoples):
        on = mechanisms.at_work(p.data, [q.data for q in T.peoples[:i]]); words = set().union(*(w for _, w, _ in on)); settings = set().union(*(s for _, _, s in on)); neutral = mechanisms.neutral(p.data)
        ok = dict(word=lambda k, got: k in words, has_word=lambda k, got: k in mechanisms.SWITCHES, setting=lambda k, got: k in settings or got == neutral.get(k))
        out += [f'{p.title}: {how} "{k}"' for how, k, got in sorted(p.reads, key=str) if not ok[how](k, got)]
    return sorted(set(out))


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
    sc = scenario.lay(sc, changes or {}); now = sc
    for i, p in enumerate(then): then[i] = now = {**p, **{k: v for k, v in scenario.carry_on(p, now, ('site',) if p['new_context'] else ('site', 'context')).items() if k in scenario.BY_ID}}          # what carries on is changed with the rest
    peoples = [sc, *then]; start = sc['time']['start']; share = years / len(peoples)
    for i, p in enumerate(peoples):
        p.pop('checks', None); p['time'] = {**p['time'], 'start': start, 'end': start + years}; p['map'] = {**sc['map'], 'width': metres, 'height': metres}
        p['growth'] = dict(max_houses=[houses - 5, houses - 5], mid=start + share * (i + .5), width=share / 10)
        for e in p['events']:
            w = when.get(e['id'])
            if w is not None: e['when'] = w if isinstance(w, dict) else dict(earliest=w)
        scenario.checked(p, peoples[:i])
    if then: sc['then'] = then
    return Town(seed, 0, sc).run()


def variant(folder, name, context=None, then='', more='', top='town'):
    """A copy of a scenario in another folder, with the text of a `context` file in place of its own ('' for none), more lines for its first [[then]] (`then`) and more tables at the end. Gives its name, for `small`."""
    text = open(path(name)).read(); at = os.path.join(ROOT, 'scenarios')
    for k in ('sites/', 'cultures/', 'contexts/', 'traditions/'): text = text.replace(f'"{k}', f'"{at}/{k}')
    text = text.replace('scenario = "', f'scenario = "{at}/')
    if context is not None: text = re.sub('(?m)^context = .*\n', '', text, count=1)
    if context: (folder / f'{top}-context.toml').write_text(context); text = text.replace('[parts]\n', f'[parts]\ncontext = "{top}-context.toml"\n')
    (folder / f'{top}.toml').write_text(text.replace('[[then]]\n', f'[[then]]\n{then}\n') + '\n' + more); return str(folder / top)
