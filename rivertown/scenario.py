"""A scenario is everything about a town that is data, not code: the land, map size, dates, growth, plots, agents, settings and the
layers that change them, materials, names and the event list. It is one TOML file, usually put together from others: a site (what kind of land), a culture (who
builds, and how) and a context (the first and last year, and what comes from outside), with the scenario's own changes on top. It may name other peoples who take the place over later.
A culture is put together too: from traditions it shares with others, its core, and its forms for the land it is on (`read_people`).
Every event and layer says which `part` it came from: culture, site, context or scenario."""
import os, tomllib, warnings
from . import events, fields, land, layers, mechanisms, past, plan, plots, roads, roles, shore      # `past`, `plan` and `shore` add their verbs to those in events

DEFAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scenarios', 'rivertown.toml')


# what an agent's table may hold, by its project, and what it must; `household` has none and is who everybody else is
AGENTS = {'household': ({'needs', 'lean', 'few_rich', 'bidders'}, set()),
          'plot': ({'project', 'share', 'title', 'cause', 'use', 'stays', 'needs'}, {'yard', 'emits', 'lane', 'buys'}),
          'shop': ({'project', 'share', 'title', 'cause', 'use', 'needs'}, set()),
          'compound': ({'project', 'maker', 'title', 'cause', 'when', 'buildings', 'needs'},
                       {'yard', 'ground', 'title_again', 'cause_again', 'short', 'names', 'buys', 'emits', 'facing', 'sway', 'scale', 'roles', 'shops'})}


COUNTRY = {'fields': {'strips', 'trees'}}; TITLES = {'dry_title', 'wet_title'}          # what [country] holds: a choice, and two texts
TIME, NAMES = {'start', 'end', 'step'}, ('town_a', 'town_b', 'place')                    # what [time] holds, and the lists [names] must have
BUYS, SHOPS, EMITS = {'price', 'why', 'moved'}, {'front', 'depth'}, {'strength', 'reach'}          # tables inside an agent's. `buys` is a trade's

MATERIAL = {'rich', 'rock', 'carry', 'imported', 'after_loss', 'life'}


def check(sc):
    """Stop on an agent with an unknown project or key, or without one it must have."""
    size = sc['growth']['max_houses']; num = lambda x: type(x) in (int, float)
    if not (isinstance(size, list) and len(size) == 2 and all(map(num, size)) and size[0] <= size[1]): raise ValueError(f'[growth] needs two numbers, [least, most], for "max_houses", not {size!r}')
    when = sc.get('time')
    if when is None: raise ValueError('there is no [time], the first and last year; name a "context" file in [parts], which has it, or give the scenario one')
    if not isinstance(when, dict) or set(when) != TIME or not all(type(v) is int for v in when.values()) or when['step'] < 1 or when['start'] >= when['end']: raise ValueError(f'[time] needs "start", "end" and "step", whole numbers, and must end after it starts; it is {when!r}')
    if lost := [k for k in NAMES if not sc.get('names', {}).get(k)]: raise ValueError(f'[names] has no {", ".join(lost)}')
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
            if not isinstance(b, dict) or set(b) != BUYS or not num(b['price']) or not all(isinstance(b[k], str) for k in ('why', 'moved')): raise ValueError(f'agent "{name}" needs {{ price, why, moved }} for "buys": a number and two texts')
        if a.get('ground', 'green') not in ('green', 'paved'): raise ValueError(f'agent "{name}" has an unknown "ground", {a["ground"]!r}; it can be: green, paved')
        roles.check(f'agent "{name}"', a.get('roles', []))
        if ('shops' in a) != ('shops' in a.get('roles', [])): raise ValueError(f'agent "{name}" needs both the role "shops" and a table "shops", which says how they are laid out, or neither')
        if 'shops' in a:
            s = a['shops']; ok = lambda v: isinstance(v, list) and len(v) == 2 and all(map(num, v)) and 0 < v[0] <= v[1]
            if not isinstance(s, dict) or set(s) != SHOPS or not all(map(ok, s.values())): raise ValueError(f'agent "{name}" needs {{ front, depth }} for "shops", each [least, most] in metres')
            if 'yard' not in a: raise ValueError(f'agent "{name}" has no "yard", so there is no room for "shops"')
        for k, e in a.get('emits', {}).items():
            if not isinstance(e, dict) or set(e) != EMITS or not all(map(num, e.values())) or e['reach'] <= 0: raise ValueError(f'agent "{name}" needs {{ strength, reach }} for what it emits, "{k}", with a reach above 0')
    for name, m in sc['materials'].items():               # true or false may stand for anything, for `damage` to go by
        for k, v in m.items():
            if k not in MATERIAL and type(v) is not bool: raise ValueError(f'material "{name}" has an unknown key "{k}"; the keys are: {", ".join(sorted(MATERIAL))}, and properties that are true or false')
    for p in ('plot', 'shop'):
        if sum(a.get('share', 0) for a in sc['agents'].values() if a.get('project') == p) > 1.001: raise ValueError(f'the shares of the agents with the project "{p}" add up to more than 1')
    c = sc.get('country', {}); keys = set(COUNTRY) | TITLES
    if set(c) != keys: raise ValueError(f'[country] must have {", ".join(sorted(keys))}, and nothing else; it has: {", ".join(sorted(c)) or "nothing"}')
    for k, ok in COUNTRY.items():
        if c[k] not in ok: raise ValueError(f'[country] has an unknown "{k}", "{c[k]}"; it can be: {", ".join(sorted(ok))}')


PARTS = ('culture', 'site', 'context')                    # in the order they are laid. The scenario goes on top
BY_ID = 'events', 'layers', 'routes'                      # lists whose entries a later part can change one by one
# What each kind of file may hold. A form is a table of a culture, [on.<land>]
PEOPLE = {'closing', 'growth', 'plots', 'streets', 'lanes', 'agents', 'land_value', 'maps', 'settings', 'layers', 'traffic', 'materials', 'country', 'texts', 'names', 'events'}
HOLDS = {'culture': PEOPLE | {'culture', 'uses', 'on'}, 'tradition': PEOPLE | {'tradition'}, 'form': PEOPLE | {'uses'},
         'site': {'site', 'rock', 'traffic', 'layers', 'events'}, 'context': {'context', 'time', 'layers', 'events', 'routes'}}
CULTURE, TITLED, THEN = {'lands'}, {'title'}, {'scenario', 'culture', 'context', 'people', 'changes'}          # what [culture], [context] and [tradition], and a [[then]] may hold
NOT_ON_TOP = {'culture', 'tradition', 'uses', 'on'}       # what a scenario may not hold. It may hold any other table


def read(path):
    try:
        with open(path, 'rb') as f: return tomllib.load(f)
    except FileNotFoundError: raise ValueError(f'there is no file {path}') from None
    except tomllib.TOMLDecodeError as why: raise ValueError(f'{path} cannot be read: {why}') from None


def marked(d, part):
    """The tables of one file, with the part they came from written on every event, layer and route. A route is always the context's, also if the scenario adds it, for it has to go on
    under the people who come after."""
    for k in BY_ID:
        for e in d.get(k, []):
            if 'part' in e: raise ValueError(f'{k[:-1]} "{e.get("id", "?")}" has an unknown key "part"; the loader writes that itself')
            e['part'] = 'context' if k == 'routes' else part
    return d


def holds(name, d, part):
    """Stop on a table that belongs to another part, or that nobody knows."""
    listed = ', '.join(sorted(HOLDS[part]))
    for k in sorted(set(d) - HOLDS[part]):
        owners = [p for p in ('culture', 'tradition', 'site', 'context') if k in HOLDS[p]]
        raise ValueError(f'{name} has ' + (f'"{k}", which belongs to a {" or a ".join(owners)}, not to a {part}' if owners else f'an unknown key "{k}"') + f'; a {part} may hold: {listed}')


def read_part(folder, name, part):
    """The file of a site, a culture, a tradition or a context, if it holds nothing that belongs to another part."""
    d = read(os.path.join(folder, name))
    if 'parts' in d: raise ValueError(f'{name} is put together from parts itself; only a scenario can be')
    if part != 'culture' and part not in d: raise ValueError(f'{name} has no [{part}], so it is not a {part}')
    holds(name, d, part)
    if part in ('context', 'tradition') and set(d[part]) != TITLED: raise ValueError(f'{name} needs a "title" in [{part}], and nothing else')
    if part == 'context': d['context']['file'] = os.path.realpath(os.path.join(folder, name))          # to tell whether two peoples share it
    if part == 'tradition': del d['tradition']            # it is for whoever reads the file
    return marked(d, 'culture' if part == 'tradition' else part)


def read_people(folder, name, site):
    """A culture as it is on this `site`, a table, in pieces to be laid one over another: the traditions it uses, its core, and then each form for something
    this land offers, on top of the traditions that form uses. Gives (name, tables) for each. Warns if these people do not know such a land."""
    d = read_part(folder, name, 'culture'); home = os.path.dirname(os.path.join(folder, name)); here = land.offered(site); listed = lambda s: ', '.join(sorted(s))
    forms = d.pop('on', {}); about = d.pop('culture', {}); used = {}          # `used`: the traditions so far, by file
    if not isinstance(forms, dict) or not all(isinstance(f, dict) for f in forms.values()): raise ValueError(f'{name} needs a table for each land, [on.<land>]')
    for k, f in forms.items():
        if k not in land.LANDS: raise ValueError(f'{name} has a form for an unknown land, [on.{k}]; the lands are: {listed(land.LANDS)}')
        holds(f'{name} [on.{k}]', f, 'form')
    if not isinstance(about, dict) or set(about) - CULTURE: raise ValueError(f'{name} may have "lands" in [culture], and nothing else')
    if 'lands' in about:
        known = about['lands']
        if not isinstance(known, list) or not all(isinstance(k, str) and k in land.LANDS for k in known): raise ValueError(f'{name} needs a list of lands for "lands", not {known!r}; the lands are: {listed(land.LANDS)}')
        if odd := here - set(known): warnings.warn(f'{name} has not been written for land like this ({listed(odd)}); it knows: {listed(known)}. The town grows all the same, but these people may be out of place')

    def with_traditions(at, d):
        """The traditions one file or form uses that are not there yet, and then what it says itself, as (name, file, tables)."""
        uses = d.pop('uses', []); out = []
        if not isinstance(uses, list) or not all(isinstance(u, str) for u in uses): raise ValueError(f'{at} needs a list of files for "uses", not {uses!r}')
        for u in uses:
            file = os.path.realpath(os.path.join(home, u))
            if file in used: continue
            t = read_part(home, u, 'tradition')
            for other, o in used.values(): apart(o, t, (other, u))
            used[file] = u, t; out.append((u, file, t))
        return out + [(at, None, d)], {os.path.realpath(os.path.join(home, u)) for u in uses}

    pieces, _ = with_traditions(name, d); earlier = []          # the pieces of the forms before this one
    for k, f in forms.items():
        if k not in here: continue
        new, shared = with_traditions(f'{name} [on.{k}]', marked(f, 'culture'))
        for one, file, o in earlier:
            for other, _, p in new:
                if file not in shared: apart(o, p, (one, other))
        earlier += new
    return [(n, t) for n, _, t in pieces + earlier]


def place(items, key, value, before, at):
    """Put a new entry into a list of (key, value) pairs, in front of the one named in `before` if there is one."""
    names = [k for k, _ in items]
    if before is not None and before not in names: raise ValueError(f'{at} should go before "{before}", which is not there; there are: {", ".join(names)}')
    items.insert(names.index(before) if before is not None else len(items), (key, value))


def lay(under, over, at=''):
    """One set of tables laid over another. Tables combine key by key, and events, layers and routes entry by entry; anything else is replaced. An event or a layer that is
    only changed stays with the part it came from. A new one that does not say where it is from is the scenario's, but a route is always the context's."""
    out = dict(under)
    for k, v in over.items():
        if at == '' and k in BY_ID:
            items = [(e.get('id'), e) for e in out.get(k, [])]
            for e in v:
                i = next((i for i, (n, _) in enumerate(items) if n == e.get('id')), None); rest = {q: x for q, x in e.items() if q != 'before'}; name = f'{k[:-1]} "{e.get("id", "?")}"'
                if i is None: place(items, e.get('id'), {'part': 'context' if k == 'routes' else 'scenario', **rest}, e.get('before'), name)
                elif 'before' in e: raise ValueError(f'{name} is there already, so it cannot be put before another')
                else: items[i] = (e['id'], lay(items[i][1], {q: x for q, x in rest.items() if q not in ('id', 'part')}, f'{name}, '))
            out[k] = [e for _, e in items]
        elif k in out and isinstance(v, dict) and isinstance(out[k], dict): out[k] = lay(out[k], v, f'{at}{k}.')
        elif at == 'agents.' and isinstance(v, dict) and k not in out:
            items = list(out.items()); place(items, k, {q: x for q, x in v.items() if q != 'before'}, v.get('before'), f'agent "{k}"'); out = dict(items)
        else: out[k] = v
    return out


def apart(one, other, names, at=''):
    """Stop if two parts, called `names`, set the same thing. Neither may replace what the other says."""
    for k in [k for k in other if k in one]:
        if at == '' and k in BY_ID:
            if both := {e.get('id') for e in one[k]} & {e.get('id') for e in other[k]}: raise ValueError(f'{names[0]} and {names[1]} both hold the {k[:-1]} "{sorted(map(str, both))[0]}"')
        elif isinstance(one[k], dict) and isinstance(other[k], dict): apart(one[k], other[k], names, f'{at}{k}.')
        else: raise ValueError(f'{names[0]} and {names[1]} both set "{at}{k}"; neither may replace what the other says, so move it to one of them, or to what is laid over both')


def on_top(d):
    """The tables a scenario lays over its parts, or a [[then]] over a people."""
    if odd := set(d) & NOT_ON_TOP: raise ValueError(f'a scenario may not have "{sorted(odd)[0]}"; it belongs in the file of a culture or a tradition')
    return marked(d, 'scenario')


def combine(path, context=None, site=None):
    """The scenario file with its parts under it. Paths in [parts] start from the folder the scenario is in. With `context`, a path, that context takes the place of its own.
    `site` is the [site] the town stands on, where another scenario has settled that: it then decides which forms of the culture apply."""
    top = on_top(read(path)); parts = top.pop('parts', None); folder = os.path.dirname(os.path.abspath(path))
    if parts is not None and (not isinstance(parts, dict) or not {'site', 'culture'} <= set(parts) <= set(PARTS) or not all(isinstance(p, str) for p in parts.values())):
        raise ValueError('[parts] must name a "site" file and a "culture" file, may name a "context" file, and nothing else')
    if context: parts = {**(parts or {}), 'context': context}
    def pieces(part, how, *more):
        """What one part is made of, as (name, tables): a culture may have several pieces, and any other part is one."""
        if part not in (parts or {}): return []
        try: got = how(folder, parts[part], *more)
        except ValueError as why: raise ValueError(f'[parts] {part}: {why}') from None
        return got if isinstance(got, list) else [(parts[part], got)]
    ground = pieces('site', read_part, 'site'); own = lay(ground[0][1] if ground else {}, {k: v for k, v in top.items() if k == 'site'}).get('site')          # the scenario may change the climate, so that comes first
    if site and own and own.get('kind') != site['kind']: raise ValueError(f'it is made for the site "{own.get("kind")}", and this town stands on the site "{site["kind"]}"')
    out = {}; under = []
    for part in pieces('culture', read_people, site or own), ground, pieces('context', read_part, 'context'):          # as in PARTS. The scenario goes on top
        for name, d in part:
            for other, o in under: apart(o, d, (other, name))
            out = lay(out, d)
        under += part
    if 'context' in top and 'context' not in out: raise ValueError('the scenario has a [context], but names no "context" file in [parts]')
    return lay(out, top)


def carry_on(sc, held, parts):
    """The events, layers and routes that these `parts` have in `sc` give way to those of `held`, which are there already and go on as they are."""
    out = dict(sc)
    for k in BY_ID:
        on = {e['id']: e for e in held[k] if e['part'] in parts}
        for e in sc.get(k, []):
            if e['part'] not in parts and e.get('id') in on: raise ValueError(f'it has a {k[:-1]} "{e["id"]}", and so has the {on[e["id"]]["part"]} that carries on')
        out[k] = [on.pop(e['id']) if e['part'] in parts else e for e in sc.get(k, []) if e['part'] not in parts or e.get('id') in on]; out[k] += on.values()
    return out


def followers(sc, then, path):
    """The peoples who come after, one for each [[then]]. Each is a whole scenario of its own on the same site: another scenario file, or a culture file put on
    this one's site, with `changes` laid on top. Either way, a culture has its forms for this site. The map, the land and the first and last year are those of the scenario that names them. So are the events and layers of
    the site. The context there is carries on as well, unless the entry names another, or the scenario file it names has another."""
    out = []; at = os.path.dirname(os.path.abspath(path)); now = sc          # `now` holds the context of the day
    for i, e in enumerate(then):
        name = f'[[then]] number {i + 1}'
        if not isinstance(e, dict) or set(e) - THEN or ('scenario' in e) == ('culture' in e): raise ValueError(f'{name} must name either a "scenario" or a "culture" file, and may have "context", "people" and "changes", and nothing else')
        try:
            file = os.path.join(at, e['scenario']) if 'scenario' in e else None; own = read(file).get('parts', {}).get('context') if file else None
            here = now.get('context', {}).get('file'); new = os.path.realpath(os.path.join(at, e['context'])) if 'context' in e else os.path.realpath(os.path.join(os.path.dirname(file), own)) if own else here
            same = new == here; on = ('site', 'context') if same else ('site',); changes = on_top(dict(e.get('changes', {})))
            if file: sub = carry_on(combine(file, new, sc['site']), now, on)
            else:
                culture = {}
                for _, d in read_people(at, e['culture'], sc['site']): culture = lay(culture, d)
                sub = carry_on(lay(culture, {k: sc[k] for k in ('site', 'rock')} | {'traffic': {k: x for k, x in sc['traffic'].items() if k != 'through_weight'}}), now, on)
                if not same: d = read_part(at, new, 'context'); apart(sub, d, (e['culture'], e['context'])); sub = lay(sub, d)
            if 'then' in sub: raise ValueError('it has a [[then]] of its own; list all the peoples in one scenario')
            if same and changes.get('routes'): raise ValueError(f'its "changes" touch the route "{changes["routes"][0].get("id", "?")}", but the context carries on from the people before, with its routes; change them in the scenario itself, or name another "context"')
            for k in BY_ID:
                for c in changes.get(k, []):
                    if held := next((h for h in sub[k] if h['part'] in on and h['id'] == c.get('id')), None): raise ValueError(f'its "changes" touch the {k[:-1]} "{c["id"]}" of the {held["part"]}, which carries on from the people before; change it in the scenario itself' + (', or name another "context"' if held['part'] == 'context' else ''))
            sub = lay(sub, changes); sub.update({k: sc[k] for k in ('map', 'site', 'rock', 'time')}, people=e.get('people', sub.get('name', f'People {i + 2}')), new_context=not same)
            if same: sub.pop('context', None); sub |= {'context': now['context']} if here else {}
            out.append(checked(sub, [sc, *out])); now = sub
        except ValueError as why: raise ValueError(f'{name}: {why}') from None
    return out


def checked(sc, before=()):
    """The scenario of one people, if nothing is wrong with it. `before` are those of the peoples who held the place before them."""
    sc.setdefault('events', []); sc.setdefault('layers', []); sc.setdefault('routes', []); land.check(sc); check(sc); plots.check(sc, before); fields.check(sc); roads.check(sc)
    settings = mechanisms.neutral(sc); layers.check(sc, settings); events.check(sc, settings); mechanisms.check(sc, before)
    return sc


def load(path=None):
    path = path or DEFAULT; sc = combine(path); sc['new_context'] = True; then = sc.pop('then', []); checked(sc); then = followers(sc, then, path)
    peoples = [sc, *then]; hand = [sum(v['verb'] == 'succeed' for e in c['events'] for v in e['do']) for c in peoples]
    if hand[-1] or not all(hand[:-1]): raise ValueError('an event with the verb "succeed" ends each people but the last, so there must be a [[then]] for each such event, and one such event for each [[then]]')
    if then: sc['then'] = then
    return sc
