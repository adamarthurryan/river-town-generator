"""A scenario is everything about a town that is data, not code: the land, map size, dates, growth, plots, agents, settings and the
layers that change them, materials, names and the event list. It is one TOML file, usually put together from two others:
a site (what kind of land) and a culture (who builds, and how), with the scenario's own changes on top. It may name other peoples who take the place over later."""
import os, string, tomllib
from . import events, fields, land, layers, past, plan, plots, shore      # the last but `plots` add their verbs to those in events

DEFAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scenarios', 'rivertown.toml')


# what an agent's table may hold, by its project, and what it must; `household` has none and is who everybody else is
AGENTS = {'household': ({'needs', 'lean', 'few_rich', 'bidders'}, set()),
          'plot': ({'project', 'share', 'title', 'cause', 'use', 'stays', 'needs'}, {'yard', 'emits', 'lane', 'buys'}),
          'shop': ({'project', 'share', 'title', 'cause', 'use', 'needs'}, set()),
          'compound': ({'project', 'maker', 'title', 'cause', 'when', 'buildings', 'needs'},
                       {'yard', 'ground', 'title_again', 'cause_again', 'short', 'names', 'buys', 'emits', 'facing', 'sway', 'scale'})}


# words the town uses for things that are not one agent's or one event's; the last two only where rooms are built over lanes
TEXTS = {'founded', 'founded_note', 'track', 'plot_first', 'plot_market', 'plot_busy', 'plot_outside', 'plot_ring', 'plot_closed', 'split',
         'lane', 'lane_trade', 'lane_cut', 'gate', 'gate_cause', 'postern', 'postern_cause', 'cover', 'cover_use', 'gate_later', 'lane_old'}                     # without `gate_later` no gate is opened in a wall that stands; `lane_old` is for a scenario where one people follows another
QUOTES = {'gate': 'place', 'lane_trade': 'trade'}                   # what the town fills in, in the only texts that quote anything
COUNTRY = {'ground': {'green', 'dry'}, 'fields': {'strips', 'trees'}}

MATERIAL = {'rich', 'rock', 'carry', 'imported', 'after_loss', 'life'}


def check(sc):
    """Stop on an agent with an unknown project or key, or without one it must have."""
    size = sc['growth']['max_houses']; num = lambda x: type(x) in (int, float)
    if not (isinstance(size, list) and len(size) == 2 and all(map(num, size)) and size[0] <= size[1]): raise ValueError(f'[growth] needs two numbers, [least, most], for "max_houses", not {size!r}')
    if lost := [k for k in ('town_a', 'town_b', 'place') if not sc.get('names', {}).get(k)]: raise ValueError(f'[names] has no {", ".join(lost)}')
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
        if project == 'plot' and 'buys' in a:
            b = a['buys']
            if not isinstance(b, dict) or set(b) != {'price', 'why', 'moved'} or not num(b['price']) or not all(isinstance(b[k], str) for k in ('why', 'moved')): raise ValueError(f'agent "{name}" needs {{ price, why, moved }} for "buys": a number and two texts')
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
    if missing := TEXTS - {'gate_later', 'lane_old'} - set(x): raise ValueError(f'[texts] has no {", ".join(sorted(missing))}')
    if bad := [k for k, v in x.items() if not isinstance(v, str)]: raise ValueError(f'[texts] needs a text for "{bad[0]}", not {x[bad[0]]!r}')
    for k, v in x.items():
        f = QUOTES.get(k)
        if set(n for _, n, _, _ in string.Formatter().parse(v) if n is not None) - {f}: raise ValueError(f'[texts] may use ' + (f'only {{{f}}}' if f else 'no {}') + f' in "{k}"')
    c = sc.get('country', {}); keys = set(COUNTRY) | {'dry_title', 'wet_title'}
    if set(c) != keys: raise ValueError(f'[country] must have {", ".join(sorted(keys))}, and nothing else; it has: {", ".join(sorted(c)) or "nothing"}')
    for k, ok in COUNTRY.items():
        if c[k] not in ok: raise ValueError(f'[country] has an unknown "{k}", "{c[k]}"; it can be: {", ".join(sorted(ok))}')


PARTS = ('site', 'culture')
BY_ID = {'events', 'layers'}                              # lists whose entries a later part can change one by one


def read(path):
    try:
        with open(path, 'rb') as f: return tomllib.load(f)
    except FileNotFoundError: raise ValueError(f'there is no file {path}') from None
    except tomllib.TOMLDecodeError as why: raise ValueError(f'{path} cannot be read: {why}') from None


def place(items, key, value, before, at):
    """Put a new entry into a list of (key, value) pairs, in front of the one named in `before` if there is one."""
    names = [k for k, _ in items]
    if before is not None and before not in names: raise ValueError(f'{at} should go before "{before}", which is not there; there are: {", ".join(names)}')
    items.insert(names.index(before) if before is not None else len(items), (key, value))


def lay(under, over, at='', own=None):
    """One set of tables laid over another. Tables combine key by key, and events and layers entry by entry; anything else is
    replaced. With `own` (what the two are called) neither may replace what the other has set."""
    out = dict(under)
    for k, v in over.items():
        here = f'{at}{k}'
        if at == '' and k in BY_ID:
            items = [(e.get('id'), e) for e in out.get(k, [])]
            for e in v:
                i = next((i for i, (n, _) in enumerate(items) if n == e.get('id')), None); rest = {q: x for q, x in e.items() if q != 'before'}; name = f'{k[:-1]} "{e.get("id", "?")}"'
                if i is None: place(items, e.get('id'), rest, e.get('before'), name)
                elif own: raise ValueError(f'{own[0]} and {own[1]} both hold the {name}')
                elif 'before' in e: raise ValueError(f'{name} is there already, so it cannot be put before another')
                else: items[i] = (e['id'], lay(items[i][1], {q: x for q, x in rest.items() if q != 'id'}, f'{name}, '))
            out[k] = [e for _, e in items]
        elif k in out and isinstance(v, dict) and isinstance(out[k], dict): out[k] = lay(out[k], v, f'{here}.', own)
        elif k in out and own: raise ValueError(f'{own[0]} and {own[1]} both set "{here}"; a site and a culture must not overlap, so move it to one of them or to the scenario')
        elif at == 'agents.' and isinstance(v, dict) and k not in out:
            items = list(out.items()); place(items, k, {q: x for q, x in v.items() if q != 'before'}, v.get('before'), f'agent "{k}"'); out = dict(items)
        else: out[k] = v
    return out


def combine(path):
    """The scenario file with its parts under it. Paths in [parts] start from the folder the scenario is in."""
    top = read(path); parts = top.pop('parts', None)
    if parts is None: return top
    if not isinstance(parts, dict) or set(parts) != set(PARTS) or not all(isinstance(p, str) for p in parts.values()): raise ValueError('[parts] must name a "site" file and a "culture" file, and nothing else')
    got = {}
    for k in PARTS:
        try: got[k] = read(os.path.join(os.path.dirname(os.path.abspath(path)), parts[k]))
        except ValueError as why: raise ValueError(f'[parts] {k}: {why}') from None
        if 'parts' in got[k]: raise ValueError(f'[parts] {k}: {parts[k]} is put together from parts itself; only a scenario can be')
    if 'site' not in got['site']: raise ValueError(f'{parts["site"]} has no [site], so it is not a site')
    if 'site' in got['culture']: raise ValueError(f'{parts["culture"]} has a [site], so it is not a culture')
    # the site goes on the culture, so what the water does comes last in the lists: a town that lost its harbour is asked about that
    return lay(lay(got['culture'], got['site'], own=(parts['culture'], parts['site'])), top)


def followers(sc, then, path):
    """The peoples who come after, one for each [[then]]. Each is a whole scenario of its own on the same site: another scenario file, or a culture file put on
    this one's site, with `changes` laid on top. The map, the land and the first and last year are those of the scenario that names them."""
    out = []; at = os.path.dirname(os.path.abspath(path))
    for i, e in enumerate(then):
        name = f'[[then]] number {i + 1}'
        if not isinstance(e, dict) or set(e) - {'scenario', 'culture', 'people', 'changes'} or ('scenario' in e) == ('culture' in e): raise ValueError(f'{name} must name either a "scenario" or a "culture" file, and may have "people" and "changes", and nothing else')
        try:
            if 'scenario' in e: sub = combine(os.path.join(at, e['scenario']))
            else:
                sub = read(os.path.join(at, e['culture']))
                if 'site' in sub: raise ValueError(f'{e["culture"]} has a [site], so it is not a culture')
                if 'parts' in sub: raise ValueError(f'{e["culture"]} is put together from parts; name it as a scenario')
                sub = lay(sub, {k: sc[k] for k in ('site', 'rock')} | {'traffic': {k: x for k, x in sc['traffic'].items() if k != 'through_weight'}})
            if 'then' in sub: raise ValueError('it has a [[then]] of its own; list all the peoples in one scenario')
            if 'site' in sub and sub['site']['kind'] != sc['site']['kind']: raise ValueError(f'it is made for the site "{sub["site"]["kind"]}", and this town stands on the site "{sc["site"]["kind"]}"')
            sub = lay(sub, e.get('changes', {})); sub.update({k: sc[k] for k in ('map', 'site', 'rock', 'time')}, people=e.get('people', sub.get('name', f'People {i + 2}'))); out.append(checked(sub))
        except ValueError as why: raise ValueError(f'{name}: {why}') from None
    return out


def checked(sc):
    sc.setdefault('events', []); land.check(sc); check(sc); plots.check(sc); fields.check(sc)
    layers.check(sc)
    events.check(sc)
    return sc


def load(path=None):
    path = path or DEFAULT; sc = combine(path); then = sc.pop('then', []); checked(sc); then = followers(sc, then, path)
    peoples = [sc, *then]; hand = [sum(v['verb'] == 'succeed' for e in c['events'] for v in e['do']) for c in peoples]
    if hand[-1] or not all(hand[:-1]): raise ValueError('an event with the verb "succeed" ends each people but the last, so there must be a [[then]] for each such event, and one such event for each [[then]]')
    if then: sc['then'] = then
    return sc
