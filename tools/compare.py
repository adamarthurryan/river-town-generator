"""Grows the viewer towns again and says how they differ from the saved ones. Two to three minutes for all of them on four processors.

    python tools/compare.py                      every town in tools/viewer-towns.toml, against web/
    python tools/compare.py millford medina      only these: names of towns, or of scenarios
    python tools/compare.py --against some/dir   against the files in another folder
    python tools/compare.py --write              also save what was grown over the files it was compared with, once the change has been explained
    python tools/compare.py --new                the small towns of the new generator in tests/packs/grown/towns.toml, against the files there

The exit status is 1 if anything differs, and 0 if nothing does or if it was saved.

Record ids shift when one record is added, so records are matched by what they are: kind, first year, and shape when new. `same` means nothing about a
record differs, `changed` that it began the same and then went another way."""
import argparse, json, os, sys, tomllib
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import grow

MADE = {'scenario', 'options'}                                                 # how a town was made is not part of the town
LAND = 'grid', 'contour', 'river', 'depth'
COUNTRY = 'field', 'trees', 'regrowth'
MOST = 8                                                                       # lines of one sort before the rest are only counted
NEW = os.path.join('tests', 'packs', 'grown')                                  # where the small towns of the new generator are kept
LEFT_OUT = 'grid', 'contour', 'trees'                                          # rows they leave out, as townkit.author.saving.LAND_AND_WOOD

short = lambda text, n=90: text if len(text) <= n else text[:n - 3].rstrip() + '...'


# ---- what a record is, whatever its id
def birth(e): return e['kind'], e['start'], json.dumps((e['was'][0][1] if e.get('was') else e['g'], e.get('holes')))


def plain(rows):
    """Every record without its id, by its birth. Records it points to are named by their birth as well."""
    ids = {e['id']: birth(e) for e in rows if 'id' in e}; name = lambda i: ids.get(i, i); out = defaultdict(list)
    for e in rows:
        if 'id' not in e: continue
        v = {k: v for k, v in e.items() if k != 'id'}
        for k in ('road', 'plot'):
            if k in v: v[k] = name(v[k])
        if 'replaces' in v: v['replaces'] = sorted(map(name, v['replaces']), key=str)
        out[ids[e['id']]].append(v)
    return out


def since(a, b):
    """The first year at which two versions of one record can be seen to differ, or None if what differs has no date."""
    years = []
    if a.get('end') != b.get('end'): years.append(min(e['end'] for e in (a, b) if e.get('end') is not None))
    elif a.get('why') != b.get('why'): years.append(a['end'])
    for k in ('hist', 'grade', 'was', 'empty'):                                # lists of [year, ...]
        p, q = a.get(k) or [], b.get(k) or []; n = next((i for i, (x, y) in enumerate(zip(p, q)) if x != y), min(len(p), len(q)))
        if p[n:] or q[n:]: years += [min(x[n][0] for x in (p, q) if x[n:])]
    return min(years, default=None)


def where(e): g = e['g'] if not e.get('was') else e['was'][0][1]; n = len(g) // 2; return f'at {sum(g[::2]) / n:.0f}, {sum(g[1::2]) / n:.0f}'


def match(old, new):
    """How many records are the same, by kind; those that changed, as (year or None, before, after, keys); those that are gone; and those that are new."""
    A, B = plain(old), plain(new); same, changed, gone, added = Counter(), [], [], []
    for k in {**A, **B}:
        a, b = A.get(k, []), B.get(k, [])
        for e in list(a):
            if e in b: a.remove(e); b.remove(e); same[k[0]] += 1
        for x, y in zip(a, b): changed.append((since(x, y), x, y, sorted(i for i in {**x, **y} if x.get(i) != y.get(i))))
        gone += a[len(b):]; added += b[len(a):]
    return same, changed, gone, added


# ---- the story
def story(meta, eras=False):
    """Events, or eras, by the people they belong to, their id and which of that name they are."""
    n = Counter(); out = {}
    for l in (dict(l, year=l['start']) for l in meta['layers']) if eras else meta['log']:
        k = grow.people(meta, l['year']), l.get('id', l['title']); n[k] += 1; out[(*k, n[k])] = l          # the new generator names an era by its title
    return out


def sentences(l): return [s.rstrip('.') for s in f'{l["title"]}. {l.get("note", "")}'.split('. ')]


def retold(old, new, eras):
    """What differs in the story, as (year, text, whether it is only another church or bathhouse)."""
    A, B = story(old, eras), story(new, eras)
    for k in {**A, **B}:
        a, b = A.get(k), B.get(k); e = a or b; title = f'{e["title"]}' + (f' ({k[2]})' if k[2] > 1 else ''); small = bool(e.get('minor'))
        if a == b: continue
        if a and b and {**a, 'part': 0} == {**b, 'part': 0}: yield a['year'], f'from another part: {title}, {a.get("part", "not said")} to {b.get("part", "not said")}', small; continue
        if a is None or b is None: yield e['year'], f'{"gone" if b is None else "new"}: {title}, {e["year"]}', small
        elif a['year'] != b['year']: yield min(a['year'], b['year']), f'moved: {title}, {a["year"]} to {b["year"]}', small
        else: x, y = sentences(a), sentences(b); yield a['year'], f'told otherwise: {title}, {a["year"]}: "{short(". ".join(s for s in x if s not in y))}" to "{short(". ".join(s for s in y if s not in x))}"', small


# ---- the report on one town
def some(lines, indent):
    return [indent + l for l in lines[:MOST]] + ([f'{indent}and {len(lines) - MOST} more'] if len(lines) > MOST else [])


def differences(old, new):
    """What differs between two saved towns, given as rows, as lines of text. None means that they are the same town with the same ids."""
    if [{k: v for k, v in r.items() if r['kind'] != 'meta' or k not in MADE} for r in old] == [{k: v for k, v in r.items() if r['kind'] != 'meta' or k not in MADE} for r in new]: return []
    m, n = old[0], new[0]; same, changed, gone, added = match(old, new); events, eras = sorted(retold(m, n, False)), sorted(retold(m, n, True)); out = []
    firsts = sorted([(e['start'], 1, f'{w}: {e["kind"]} {where(e)}, {short(e["cause"])}') for w, es in (('gone', gone), ('new', added)) for e in es] +
                    [(y, 2, f'changed: {a["kind"]} of {a["start"]} {where(a)}: {", ".join(keys)}') for y, a, b, keys in changed if y is not None] + [(y, 0, t) for y, t, _ in events + eras])
    if firsts:
        y = firsts[0][0]; out += [f'first differs in {y}'] + some([t for u, _, t in firsts if u == y], '  ')
    elif changed: out += ['differs only in what has no date: ' + ', '.join(sorted({k for c in changed for k in c[3]}))]
    a, b = grow.houses(old), grow.houses(new); out.append(f'households at the end: {a}' + (f' to {b}' if a != b else ', as before'))
    main = [t for _, t, small in events if not small]; small = [t for _, t, small in events if small]
    for title, lines in (('events', main), ('foundings', small), ('eras', [t for _, t, _ in eras])):
        if lines: out += [title] + some(lines, '  ')
    if not main: out.append('events: as before')
    if changed or gone or added:
        c, g, d = Counter(x[1]['kind'] for x in changed), Counter(e['kind'] for e in gone), Counter(e['kind'] for e in added); out.append(f'{"records":12}{"same":>7}{"changed":>9}{"gone":>7}{"new":>7}')
        rows = [(k, same[k], c[k], g[k], d[k]) for k in sorted({*c, *g, *d}, key=lambda k: -c[k] - g[k] - d[k])]
        out += [f'  {k:10}{s:7}{x:9}{p:7}{q:7}' for k, s, x, p, q in rows]
        if rest := sum(same.values()) - sum(r[1] for r in rows): out.append(f'  {"others":10}{rest:7}')
        if changed: out.append('what changed: ' + ', '.join(f'{k} {v}' for k, v in Counter(k for x in changed for k in x[3]).most_common()))
    else: out.append('every record is the same; only their ids or their order differ' if [e for e in old if 'id' in e] != [e for e in new if 'id' in e] else 'every record is the same')
    others = [k for k in {**m, **n} if k not in MADE | {'log', 'layers'} and m.get(k) != n.get(k)]
    if others: out.append('about the town: ' + ', '.join(others))
    land = [k for k in LAND if [e for e in old if e['kind'] == k] != [e for e in new if e['kind'] == k]]
    if land: out.append('the land: ' + ', '.join(land))
    maps = [e['title'].lower() for e in new if e['kind'] == 'map' and e not in old] + [e['title'].lower() + ' (gone)' for e in old if e['kind'] == 'map' and e['field'] not in {x['field'] for x in new if x['kind'] == 'map'}]
    if maps: out.append('maps: ' + ', '.join(maps))
    country = [k for k in COUNTRY if [e for e in old if e['kind'] == k] != [e for e in new if e['kind'] == k]]
    if country: out.append('the country round it: ' + ', '.join(country))
    return out


def look(job):
    """Grow one town and compare it: (name, whether it differs, lines, the text to save if any)."""
    t, folder, young = job; file = os.path.join(folder, t['name'] + '.json')
    new, why = grow.new_town(t['scenario'], t['seed'], t.get('until'), LEFT_OUT) if young else grow.grow(t['scenario'], t['seed'], t.get('options'), t.get('note', ''))
    if new is None: return t['name'], True, [f'there is no town any more, the generator fails: {why}'], None
    if not os.path.exists(file): return t['name'], True, ['there is no saved file'], new
    old = grow.read(file)
    if old == new: return t['name'], False, [], None
    lines = differences(json.loads(old), json.loads(new)); return t['name'], bool(lines), lines, new


def viewer_towns(new=False):
    """The towns of the viewer, or the small towns of the new generator."""
    with open(os.path.join(grow.ROOT, *(NEW, 'towns.toml') if new else ('tools', 'viewer-towns.toml')), 'rb') as f: return tomllib.load(f)['towns']


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('only', nargs='*', help='names of towns or scenarios (default: all)'); p.add_argument('--write', action='store_true', help='save what was grown'); p.add_argument('--against', metavar='DIR', help='the folder to compare with (default: web/, or tests/packs/grown/ with --new)')
    p.add_argument('--new', action='store_true', help='the small towns of the new generator in tests/packs/grown/towns.toml')
    p.add_argument('--jobs', type=int, default=os.cpu_count()); p = p.parse_args(); towns = viewer_towns(p.new); known = {t[k] for t in towns for k in ('name', 'scenario')}
    if odd := set(p.only) - known: sys.exit(f'no {"such" if p.new else "viewer"} town or scenario "{sorted(odd)[0]}"; there are: {", ".join(sorted(known))}')
    p.against = p.against or os.path.join(grow.ROOT, NEW if p.new else 'web')
    if p.write: os.makedirs(p.against, exist_ok=True)
    towns = [t for t in towns if not p.only or {t['name'], t['scenario']} & set(p.only)]; differ = failed = 0
    with ProcessPoolExecutor(p.jobs) as pool:
        for t, (name, other, lines, text) in zip(towns, pool.map(look, [(t, p.against, p.new) for t in towns])):
            saved = p.write and text is not None; differ += other; failed += other and not saved
            print(f'{name} ({t["scenario"]} {t["seed"]}{f" until {t['until']}" if "until" in t else ""}): {"differs" if other else "the same"}' + (', saved' if saved else ''), *lines, sep='\n    ', flush=True)
            if saved:
                with open(os.path.join(p.against, name + '.json'), 'w') as f: f.write(text)
    print(f'{len(towns) - differ} of {len(towns)} are the same'); sys.exit(failed > 0)
