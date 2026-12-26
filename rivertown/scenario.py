"""A scenario is one TOML file holding everything about a town that is data, not code:
map size, dates, growth, plots, agents, settings and the layers that change them, materials, names and the event list."""
import os, string, tomllib
from . import events, fields, layers, plots

DEFAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scenarios', 'rivertown.toml')


# what an agent's table may hold, by its project, and what it must; `household` has none and is who everybody else is
AGENTS = {'household': ({'needs', 'lean', 'few_rich', 'bidders'}, set()),
          'plot': ({'project', 'share', 'title', 'cause', 'use', 'stays', 'needs'}, {'yard', 'emits', 'lane'}),
          'shop': ({'project', 'share', 'title', 'cause', 'use', 'needs'}, set()),
          'compound': ({'project', 'maker', 'title', 'cause', 'when', 'buildings', 'needs'},
                       {'yard', 'ground', 'title_again', 'cause_again', 'short', 'names', 'buys', 'emits', 'facing', 'sway', 'scale'})}


# words the town uses for things that are not one agent's or one event's; the last two only where rooms are built over lanes
TEXTS = {'founded', 'founded_note', 'track', 'plot_first', 'plot_market', 'plot_busy', 'plot_outside', 'plot_ring', 'plot_closed', 'split',
         'lane', 'lane_trade', 'lane_cut', 'gate', 'gate_cause', 'postern', 'postern_cause', 'cover', 'cover_use'}
COUNTRY = {'ground': {'green', 'dry'}, 'fields': {'strips', 'trees'}}

MATERIAL = {'rich', 'rock', 'carry', 'imported', 'after_loss', 'life'}


def check(sc):
    """Stop on an agent with an unknown project or key, or without one it must have."""
    size = sc['growth']['max_houses']; num = lambda x: type(x) in (int, float)
    if not (isinstance(size, list) and len(size) == 2 and all(map(num, size)) and size[0] <= size[1]): raise ValueError(f'[growth] needs two numbers, [least, most], for "max_houses", not {size!r}')
    if 'household' not in sc['agents']: raise ValueError('there is no agent "household"')
    for name, a in sc['agents'].items():
        project = 'household' if name == 'household' else a.get('project')
        if project not in AGENTS or name != 'household' and project == 'household': raise ValueError(f'agent "{name}" has an unknown project "{project}"; the projects are: compound, plot, shop')
        must, may = AGENTS[project]
        if set(a) - must - may: raise ValueError(f'agent "{name}" has an unknown key "{sorted(set(a) - must - may)[0]}"; the keys are: {", ".join(sorted(must | may))}')
        if must - set(a): raise ValueError(f'agent "{name}" has no {", ".join(sorted(must - set(a)))}')
        for k in ('share', 'stays', 'lane', 'few_rich', 'bidders'):
            if k in a and not (num(a[k]) and a[k] >= 0): raise ValueError(f'agent "{name}" needs a number, 0 or more, for "{k}", not {a[k]!r}')
        if type(a.get('bidders', 1)) is not int: raise ValueError(f'agent "{name}" needs a whole number for "bidders", not {a["bidders"]!r}')
        for k in ('title', 'cause', 'use') + (('yard',) if project == 'plot' else ()):
            if k in a and not isinstance(a[k], str): raise ValueError(f'agent "{name}" needs a text for "{k}", not {a[k]!r}')
        if a.get('ground', 'green') not in ('green', 'paved'): raise ValueError(f'agent "{name}" has an unknown "ground", {a["ground"]!r}; it can be: green, paved')
        for k, e in a.get('emits', {}).items():
            if not isinstance(e, dict) or set(e) != {'strength', 'reach'} or not all(map(num, e.values())) or e['reach'] <= 0: raise ValueError(f'agent "{name}" needs {{ strength, reach }} for what it emits, "{k}", with a reach above 0')
    for name, m in sc['materials'].items():               # true or false may stand for anything, for `damage` to go by
        for k, v in m.items():
            if k not in MATERIAL and type(v) is not bool: raise ValueError(f'material "{name}" has an unknown key "{k}"; the keys are: {", ".join(sorted(MATERIAL))}, and properties that are true or false')
    for p in ('plot', 'shop'):
        if sum(a.get('share', 0) for a in sc['agents'].values() if a.get('project') == p) > 1.001: raise ValueError(f'the shares of the agents with the project "{p}" add up to more than 1')
    x = sc.get('texts', {})
    if odd := set(x) - TEXTS: raise ValueError(f'[texts] has an unknown key "{sorted(odd)[0]}"; the keys are: {", ".join(sorted(TEXTS))}')
    if missing := TEXTS - set(x): raise ValueError(f'[texts] has no {", ".join(sorted(missing))}')
    if bad := [k for k, v in x.items() if not isinstance(v, str)]: raise ValueError(f'[texts] needs a text for "{bad[0]}", not {x[bad[0]]!r}')
    for k, f in (('gate', 'place'), ('lane_trade', 'trade')):
        if set(n for _, n, _, _ in string.Formatter().parse(x[k]) if n is not None) - {f}: raise ValueError(f'[texts] may use only {{{f}}} in "{k}"')
    c = sc.get('country', {}); keys = set(COUNTRY) | {'dry_title', 'wet_title'}
    if set(c) != keys: raise ValueError(f'[country] must have {", ".join(sorted(keys))}, and nothing else; it has: {", ".join(sorted(c)) or "nothing"}')
    for k, ok in COUNTRY.items():
        if c[k] not in ok: raise ValueError(f'[country] has an unknown "{k}", "{c[k]}"; it can be: {", ".join(sorted(ok))}')


def load(path=None):
    with open(path or DEFAULT, 'rb') as f:
        sc = tomllib.load(f)
    sc.setdefault('events', []); check(sc); plots.check(sc); fields.check(sc)
    layers.check(sc)
    events.check(sc)
    return sc
