"""Grows a batch of towns and writes one page about them: the maps side by side, what happened when, what followed from what, and how often. It is there to be
looked at after a change, beside the page from before it. It gives no marks and holds no thresholds (planning/what-makes-a-good-town.md).

    python tools/report.py harbour 1-8                  seeds 1 to 8 of scenarios/harbour.toml, to planning/reports/now/harbour.html
    python tools/report.py harbour 3 7 20-25 --to DIR   other seeds, to another folder
    python tools/report.py rivertown 1-8 --new          the new generator: packs/scenarios/rivertown.py, to planning/reports/now/rivertown-new.html
    python tools/report.py rivertown 1-8 --quiet        the old generator with no events, to rivertown-quiet.html, to lay beside the new

The page needs no server and no other file. It is made from the saved rows of each town and from the scenario, so it also shows conditions, events and eras
that did not exist when this was written. Of a pack it knows only the eras of its context, for the new generator has no events yet."""
import argparse, json, os, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from html import escape
import grow

# conditions of an event that say when and how likely, or how large the town must be. Every other key is what it waits for
PLAIN = {'earliest', 'latest', 'spread', 'houses', 'odds', 'chance', 'gap'}
LINKS = {'after': 'event', 'layer': 'era'}; OUTSIDE = 'site', 'context'                                     # those that name an event or an era. The rest ask about the state of the town
MAP, WIDE, LEFT, RIGHT, CHAR = 385, 1160, 150, 1070, 6.1                       # pixels: the width of a map and of a timeline, where its line begins and ends, and a letter
MOST = .96                                                                     # share of the households of every town that the maps have room for
WIDTHS = 2.6, 4.4, 6.2, 8                                                      # metres across a street of each grade, where the file does not say, as in the viewer
FOUNDING = {'found', 'begin.title'}                                            # the first line of the log, in the old generator and in the new

words = lambda id: id.replace('_', ' ').replace('-', ' ').capitalize()
count = lambda n, one, many=None: f'{n} {one if n == 1 else many or one + "s"}'


# ---- one town
class Town:
    """What the page needs to know about one grown town. `sc` is the scenario as it is loaded."""
    def __init__(self, rows, seed, sc):
        self.rows, self.meta, self.seed = rows, rows[0], seed; m = self.meta; self.peoples = [sc, *sc.get('then', [])]
        self.records = [e for e in rows if 'id' in e]; self.houses = grow.houses(rows)
        self.causes = len({e[k] for e in self.records for k in ('cause', 'why') if e.get(k)})
        log = [dict(l, people=grow.people(m, l['year'])) for l in m['log'] if l['id'] not in FOUNDING]; self.log = log
        self.eras = [dict(l, id=l.get('id', l['title']), year=l['start'], people=grow.people(m, l['start'])) for l in m['layers']]          # the new generator names an era by its title
        self.events, self.founded = [l for l in log if not l.get('minor')], [l for l in log if l.get('minor')]
        for l in self.events: l['waited'] = self.waited(l)

    def when(self, l): return next((e.get('when', {}) for e in self.peoples[l['people']]['events'] if e['id'] == l['id']), {})

    def waited(self, l):
        """What an event that happened had waited for: (sort, text, year or None)."""
        out = []
        for k, v in waits(self.when(l)):
            if k not in LINKS: out.append(('state', asked(k, v), None)); continue
            source = self.events if LINKS[k] == 'event' else self.eras; hit = [x for x in source if x['id'] == v and (x['people'] == l['people'] or x.get('part') in OUTSIDE) and x['year'] <= l['year']]
            out.append((LINKS[k], hit[-1]['title'] if hit else words(v), hit[-1]['year'] if hit else None))
        return out

    def quiet(self, eras):
        """The longest stretch in which nothing happened to the town: (years, from, to)."""
        m = self.meta; at = sorted({m['start'], m['end'], *(l['year'] for l in self.events + (self.eras if eras else []) if m['start'] < l['year'] < m['end'])}); return max((b - a, a, b) for a, b in zip(at, at[1:]))


def asked(k, v):
    """A condition on the state of the town in words. Settings are given as tables, such as { wall = { worth = 0.5 } }."""
    if not isinstance(v, dict): return f'{words(k).lower()} {v}'
    flat = lambda d, at='': [x for n, y in d.items() for x in (flat(y, f'{at}{n}.') if isinstance(y, dict) else [f'{at}{n} {words(k).lower()} {y}'])]; return ', '.join(flat(v))


def waits(when): return [(k, v) for k, v in when.items() if k not in PLAIN]


# ---- maps
def line(g, shut):
    """A flat list of coordinates as an SVG path in whole metres, each point from the last one."""
    p = [(round(x), round(y)) for x, y in zip(g[::2], g[1::2])]; p = [q for i, q in enumerate(p) if i == 0 or q != p[i - 1]]
    if len(p) < 2: return ''
    return f'M{p[0][0]} {p[0][1]}l' + ' '.join(f'{x - a} {y - b}' for (a, b), (x, y) in zip(p, p[1:])) + 'z' * shut


def path(records, cls, shut=True, tip=''):
    d = ''.join(line(g, shut) for e in records for g in [e['g'], *e.get('holes', [])]); return f'<path class="{cls}" d="{d}"{tips(tip)}/>' if d else ''


def tips(text): return f' data-t="{escape(text, quote=True)}"' if text else ''


def window(towns):
    """How many metres across the maps show: the same for all, so that they can be compared by eye. A few houses far out may be left off."""
    def need(t):
        far = sorted(max(abs(x - t.meta['heart'][0]), abs(y - t.meta['heart'][1]) / .75) for e in t.records if e['kind'] == 'plot' and e.get('end') is None for x, y in [middle(e['g'])]); return far[int(MOST * (len(far) - 1))] + 30 if far else 0
    return round(min(max(400, *(2 * need(t) for t in towns)), max(t.meta['w'] for t in towns)))


def middle(g): return (min(g[::2]) + max(g[::2])) / 2, (min(g[1::2]) + max(g[1::2])) / 2


def drawn(t, size):
    """The town at the end. What is gone shows only as the line of a wall."""
    now = [e for e in t.records if e.get('end') is None]; of = lambda *k: [e for e in now if e['kind'] in k]; m = t.meta; tall = size * .75; grade = lambda e: e.get('grade', [[0, 0]])[-1][1]
    x, y = (max(0, min(a - s, c - s / 2)) if a > s else (a - s) / 2 for a, c, s in zip((m['w'], m['h']), m['heart'], (size, tall))); water = [e for e in t.rows if e['kind'] == 'river'] + (of('sea') or [e for e in t.records if e['kind'] == 'lost'])
    big = {e['id'] for e in of('compound', 'hall')}; B = of('building'); trades = {d['id']: d['title'] for d in m['trades']}; plain = [b for b in B if b.get('plot') not in big and not b.get('trade')]; label = lambda e: f'{e["title"]}, {e["start"]}'
    out = [f'<rect class="land" width="{m["w"]}" height="{m["h"]}"/>', path(water, 'water')]
    out += [path([e for e in of('road') if grade(e) == g], 'road', False).replace('/>', f' stroke-width="{w}"/>') for g, w in enumerate(m.get('widths', WIDTHS))] + [path(of('trace'), 'trace', False), path(plain, 'house')]
    out += [path([e], 'market', tip=label(e)) for e in of('market')] + [path([b for b in B if b.get('trade') == k], 'trade', tip=name) for k, name in trades.items()]
    out += [path([e], 'yard', tip=label(e)) for e in of('compound', 'hall')] + [path([b for b in B if b.get('plot') in big], 'grand')]
    out += [path([e], 'gone', False, f'{e["title"]}, {e["start"]} to {e["end"]}') for e in t.records if e['kind'] == 'wall' and e.get('end') is not None] + [path([e], 'wall', False, label(e)) for e in of('wall')] + [path([e], 'quay', False, label(e)) for e in of('quay')]
    k = size / MAP; bar = f'<g transform="translate({x + 14 * k:.0f} {y + tall - 12 * k:.0f}) scale({k:.3f})"><path class="bar" d="M0 -4v4h{100 / k:.1f}v-4"/><text class="note halo" y="-8">100 m</text></g>'
    return f'<svg class="map" viewBox="{x:.0f} {y:.0f} {size} {tall:.0f}" role="img" aria-label="Map of {escape(m["name"])} in {m["end"]}">' + ''.join(out) + bar + '</svg>'


# ---- timelines
def stacked(items, x):
    """Puts labels in rows, so that none lies over another or over the line that leads to another: (item, name, row, x). It works from the right, and an
    earlier one goes further out."""
    free = []; out = []                                                         # where the last label, or a line through it, begins in each row
    for i, name in sorted(items, key=lambda v: -v[0]['year']):
        a = x(i['year']); r = next((r for r, e in enumerate(free) if a + len(name) * CHAR + 12 <= e), len(free)); free[:r + 1] = [a] * (r + 1); out.append((i, name, r, a))
    return out, len(free)


def across(m): return lambda y: round(LEFT + (max(y, m['start']) - m['start']) / (m['end'] - m['start']) * (RIGHT - LEFT), 1)


def timeline(t):
    m = t.meta; x = across(m); q = t.quiet(False)
    top, n = stacked([(l, l.get('short') or (l['title'] if '.' in l['id'] else words(l['id']))) for l in t.events], x); low, k = stacked([(l, words(l['id'])) for l in t.eras], x); Y = 16 + 15 * max(n, 1) + 8; E = Y + 34; H = E + 16 * max(k, 1) + 14
    out = [f'<text class="town" x="0" y="{Y - 6}">{escape(m["name"])}</text><text class="note" x="0" y="{Y + 9}">seed {t.seed}</text>', f'<rect class="quiet" x="{x(q[1])}" y="{Y - 6}" width="{x(q[2]) - x(q[1]):.1f}" height="12" rx="3"{tips(f"Quiet for {q[0]} years, {q[1]} to {q[2]}")}/>', f'<path class="axis" d="M{LEFT} {Y}H{RIGHT}"/>']
    out += [f'<path class="axis" d="M{x(p["start"])} 4V{H - 4}"/>' for p in m.get('peoples', [])[1:]]
    for l in t.events:                                                          # links lie between the line of events and the eras
        for sort, name, year in l['waited']:
            a, b = x(year or 0), x(l['year']); tip = tips(f'{l["title"]}, {l["year"]}, waited for: {name}' + (f', {year}' if year else ''))
            if year is not None and sort == 'event': out.append(f'<path class="link" d="M{a} {Y + 5}C{a} {Y + 24} {b} {Y + 24} {b} {Y + 7}"{tip}/>')
            if year is not None and sort == 'era': out.append(f'<path class="link" d="M{a} {E - 5}L{b} {Y + 7}"{tip}/>')
    out += [f'<path class="lead" d="M{a} {Y - 5}V{Y - 14 - 15 * r + 3}"/><text class="name" x="{a + 3}" y="{Y - 14 - 15 * r + 8}">{escape(name)}</text>' for _, name, r, a in top]
    out += [f'<path class="lead" d="M{a} {E}V{E + 18 + 16 * r}"/><rect class="era" x="{a - 4}" y="{E - 4}" width="8" height="8" transform="rotate(45 {a} {E})"/><rect class="hit" x="{a - 12}" y="{E - 10}" width="24" height="22"{tips(l["title"] + ", " + str(l["year"]))}/>'
            f'<text class="note" x="{a + 4}" y="{E + 18 + 16 * r}">{escape(name)}</text>' for l, name, r, a in low]
    out += [f'<circle class="found" cx="{x(l["year"])}" cy="{Y}" r="3.5"{tips(l["title"] + ", " + str(l["year"]))}/>' for l in t.founded]
    out += [f'<circle class="event" cx="{x(l["year"])}" cy="{Y}" r="5"/><circle class="hit" cx="{x(l["year"])}" cy="{Y}" r="12" tabindex="0"{tips(f"{l["title"]}, {l["year"]}. {l.get("note", "")}")}/>' for l in t.events]
    return f'<svg class="time" width="{WIDE}" height="{H}" viewBox="0 0 {WIDE} {H}" role="img" aria-label="What happened in {escape(m["name"])}, by year">{"".join(out)}</svg>'


def years(m):
    """The years along the top, in steps of 50, 100 or more."""
    step = next(s for s in (50, 100, 200, 500) if (m['end'] - m['start']) / s <= 18); x = across(m)
    return f'<svg class="time years" width="{WIDE}" height="20" viewBox="0 0 {WIDE} 20">' + ''.join(f'<text class="note" x="{x(y):.0f}" y="12" text-anchor="middle">{y}</text><path class="axis" d="M{x(y):.0f} 15v5"/>' for y in range(-(-m['start'] // step) * step, m['end'] + 1, step)) + '</svg>'


# ---- tables
def table(head, rows, cls=''):
    row = lambda cells, tag: '<tr>' + ''.join(f'<{tag if i else "th"}{"" if i else " scope=row"}>{c}</{tag if i else "th"}>' for i, c in enumerate(cells)) + '</tr>'
    return f'<div class="wide"><table class="{cls}"><thead>{row(head, "th")}</thead><tbody>' + ''.join(row(r, 'td') if isinstance(r, list) else f'<tr class="part"><th colspan="{len(head)}">{r}</th></tr>' for r in rows) + '</tbody></table></div>'


def numbers(towns):
    span = lambda q: f'{q[0]} <small>{q[1]} to {q[2]}</small>'; rows = []
    for t in towns:
        n = Counter(k for l in t.events for k in {w[0] for w in l['waited']}); rows.append([f'{escape(t.meta["name"])} <small>seed {t.seed}</small>', t.houses, len(t.events), n['event'], n['era'], n['state'], span(t.quiet(False)), span(t.quiet(True)), t.causes])
    return table(['Town', 'Households at the end', 'Events', 'that followed an event', 'that followed an era', 'that asked about the town', 'Longest quiet stretch, events only', 'with eras', 'Different causes in the records'], rows, 'figures')


def followed(towns):
    out = []
    for t in towns:
        say = [f'<li>{escape(l["title"])}, {l["year"]}: ' + '; '.join(('after ' if s == 'event' else 'in the era ' if s == 'era' else 'asked: ') + f'{escape(name)}' + (f', {y} <small>({count(l["year"] - y, "year")} later)</small>' if y is not None else '') for s, name, y in l['waited']) + '</li>' for l in t.events if l['waited']]
        out.append(f'<div><h3>{escape(t.meta["name"])} <small>seed {t.seed}</small></h3>' + (f'<ul>{"".join(say)}</ul>' if say else '<p>Nothing followed from anything else.</p>') + '</div>')
    return '<div class="lists">' + ''.join(out) + '</div>'


def often(towns, sc):
    """Every event the scenario has, whether it happened or not, then what was founded, and the eras."""
    peoples = [sc, *sc.get('then', [])]; rows = []; heads = [f'{escape(t.meta["name"])} <small>{t.seed}</small>' for t in towns]
    def add(id, title, i, of, wait=''):
        cells = [[l['year'] for l in of(t) if l['id'] == id and l['people'] == i] for t in towns]; n = sum(map(bool, cells)); return [title, f'{n} of {len(towns)}', wait] + [', '.join(map(str, c)) or '<span class="none">no</span>' for c in cells]
    seen = lambda i, of: {l['id']: l['title'] for t in towns for l in of(t) if l['people'] == i}
    for i, p in enumerate(peoples):
        who = f'{escape(p.get("people", ""))}: ' if len(peoples) > 1 else ''; part = lambda name: who + name if who else name.capitalize(); ids = {e['id'] for e in p['events']}
        events = [add(e['id'], escape(e['title']), i, lambda t: t.events, escape(', '.join(f'{words(k).lower()} {words(v).lower()}' if k in LINKS else asked(k, v) for k, v in waits(e.get('when', {}))))) for e in p['events']]
        events += [add(k, escape(v), i, lambda t: t.events, 'what the site did') for k, v in seen(i, lambda t: t.events).items() if k not in ids]
        if events: rows += [part('events')] + events                       # a pack has none yet
        first = {k: a['title'] for k, a in p['agents'].items() if a.get('project') == 'compound'}
        if first: rows += [part('foundings')] + [add(k, escape(v), i, lambda t: t.founded) for k, v in first.items()]
        if p.get('layers'): rows += [part('eras, by the year they reached the town')] + [add(l['id'], escape(l['title']), i, lambda t: t.eras) for l in p['layers']]
    return table(['', 'Towns', 'Waits for', *heads], rows, 'often')


# ---- the page
CSS = """
:root{color-scheme:light;--page:#f7f7f5;--card:#fff;--ink:#191919;--soft:#5f5f5f;--line:#dcdcd8;--land:#ebe7dc;--water:#bdd5e4;--house:#8f897d;--road:#fff;--grand:#257de0;--trade:#f47230;--market:#00b894;--quiet:#e9e4d3}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--page:#111;--card:#191919;--ink:#efefef;--soft:#a6a6a6;--line:#3a3a3a;--land:#23231f;--water:#2b3f4d;--house:#77736a;--road:#3d3c37;--grand:#338ced;--trade:#e76624;--market:#00a888;--quiet:#3a3626}}
*{box-sizing:border-box}body{margin:0 auto;padding:28px 24px 60px;max-width:1240px;background:var(--page);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:44px 0 4px}h3{font-size:15px;margin:0 0 4px}p{margin:4px 0 12px;max-width:75ch}small,.key,.note{color:var(--soft)}small{font-weight:400;font-size:12px}
.maps{display:grid;grid-template-columns:repeat(auto-fill,minmax(350px,1fr));gap:16px}figure{margin:0;background:var(--card);border-radius:8px;overflow:hidden}figcaption{padding:8px 12px 10px;line-height:1.35}
.map{display:block;width:100%;height:auto;background:var(--page)}.land{fill:var(--land)}.water{fill:var(--water)}.road{fill:none;stroke:var(--road);stroke-linejoin:round}.trace{fill:none;stroke:var(--soft);stroke-width:1}
.house{fill:var(--house);fill-rule:evenodd}.trade{fill:var(--trade);fill-rule:evenodd}.market{fill:var(--market)}.yard{fill:var(--grand);fill-opacity:.25}.grand{fill:var(--grand);fill-rule:evenodd}
.wall,.gone,.quay,.bar{fill:none;stroke:var(--ink);stroke-width:4}.gone{stroke-width:2.5;stroke-dasharray:7 6}.quay{stroke-width:6}.bar{stroke-width:1.5}
.key{display:flex;flex-wrap:wrap;gap:4px 18px;margin:8px 0 12px;font-size:13px}.key span{display:inline-flex;align-items:center;gap:6px}
.scroll,.wide{overflow-x:auto;background:var(--card);border-radius:8px;padding:10px 14px}.time{display:block;box-sizing:content-box}.time+.time{border-top:1px solid var(--line)}.time.years+.time{border:0}
text{font:11.5px system-ui,sans-serif;fill:var(--ink)}text.note{fill:var(--soft)}text.town{font-weight:600;font-size:14px}text.halo{fill:var(--ink)}
.axis,.lead{fill:none;stroke:var(--line);stroke-width:1}.quiet{fill:var(--quiet)}.link{fill:none;stroke:var(--soft);stroke-width:1.5}.event{fill:var(--ink);stroke:var(--card);stroke-width:2}.found{fill:var(--grand);stroke:var(--card);stroke-width:1}.era{fill:var(--card);stroke:var(--soft);stroke-width:1.5}.hit{fill:transparent}
.lists{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:14px 28px}ul{margin:0;padding-left:18px}
table{border-collapse:collapse;font-size:13px}th,td{padding:5px 10px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}thead th{font-weight:600;vertical-align:bottom}tbody th{font-weight:400;min-width:180px}.often th,.often td{padding:5px 8px}.figures td,.often td:nth-child(n+4){font-variant-numeric:tabular-nums}.figures td,.often td:nth-child(2){white-space:nowrap}.often td:nth-child(3){min-width:125px}.part th{font-weight:600;padding-top:16px}.none{color:var(--soft)}thead small{display:block}
#tip{position:fixed;max-width:320px;padding:6px 10px;border-radius:6px;background:var(--ink);color:var(--page);font-size:13px;line-height:1.35;pointer-events:none}
"""
JS = """
const tip=document.getElementById('tip'),show=(e,x,y)=>{const t=e.target.closest?.('[data-t]');tip.hidden=!t;if(!t)return;tip.textContent=t.dataset.t;tip.style.left=Math.min(x+14,innerWidth-tip.offsetWidth-8)+'px';tip.style.top=Math.min(y+14,innerHeight-tip.offsetHeight-8)+'px'};
addEventListener('pointermove',e=>show(e,e.clientX,e.clientY));addEventListener('focusin',e=>{const b=e.target.getBoundingClientRect();show(e,b.right,b.bottom)});addEventListener('scroll',()=>tip.hidden=true,true);
"""
swatch = lambda inner, text: f'<span><svg width="22" height="14" viewBox="0 0 22 14">{inner}</svg>{text}</span>'
box = lambda cls: f'<rect class="{cls}" x="3" y="1" width="16" height="12" rx="2"/>'
stroke = lambda cls: f'<path class="{cls}" d="M1 7H21"/>'


def page(towns, lost, sc, name):
    size = window(towns); m = towns[0].meta; orders = len({tuple(l['id'] for l in t.events) for t in towns}); title = escape(sc.get('name', name)); kinds = {(e['kind'], e.get('end') is None) for t in towns for e in t.records}
    maps = ''.join(f'<figure>{drawn(t, size)}<figcaption><b>{escape(t.meta["name"])}</b> <small>seed {t.seed}</small><br><small>{count(t.houses, "household")} in {t.meta["end"]}</small></figcaption></figure>' for t in towns)
    key = [swatch(box('house'), 'house'), swatch(box('trade'), 'house of a trade'), swatch(box('grand'), 'ruler’s seat, or a founding'), swatch(box('market'), 'market'), swatch(stroke('wall'), 'wall')]
    if ('wall', False) in kinds: key.append(swatch(stroke('gone'), 'line of a wall that is gone'))
    if ('quay', True) in kinds: key.append(swatch(stroke('quay'), 'quay'))
    if ('trace', True) in kinds: key.append(swatch(stroke('trace'), 'trace of an old street'))
    dates = [swatch('<circle class="event" cx="11" cy="7" r="5"/>', 'event'), swatch('<circle class="found" cx="11" cy="7" r="3.5"/>', 'founding'), swatch('<rect class="era" x="7" y="3" width="8" height="8" transform="rotate(45 11 7)"/>', 'era that began (at the left edge: before the town)'),
             swatch('<path class="link" d="M2 3C2 13 20 13 20 3"/>', 'followed from'), swatch(box('quiet'), 'longest stretch without an event')]
    if m.get('peoples'): dates.append(swatch('<path class="axis" d="M11 0V14"/>', 'another people takes over'))
    thrown = ''.join(f'<p>Seed {s} gave no town. The generator failed: {escape(why)}.</p>' for s, why in lost)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}: {count(len(towns), "town")}</title><style>{CSS}</style></head><body>
<h1>{title}</h1><p>{count(len(towns), "town")} from <code>{escape(sc.get('file', f'scenarios/{name}.toml'))}</code>, {m["start"]} to {m["end"]}, seeds {", ".join(str(t.seed) for t in towns)}. Made by <code>tools/report.py</code>.</p>{thrown}
<h2>The towns at the end</h2><p>Every map is {size} m across, round the heart of the town. A few houses far out may be cut off.</p><div class="key">{"".join(key)}</div><div class="maps">{maps}</div>
<h2>What happened, and when</h2><div class="key">{"".join(dates)}</div><div class="scroll">{years(m)}{"".join(map(timeline, towns))}</div>
<h2>What followed from what</h2><p>Events whose conditions in the scenario name an earlier event or an era, or ask about the state of the town. Dates, chances and the size of the town are left out.</p>{followed(towns)}
<h2>In numbers</h2><p>{count(orders, "different order")} of events in {count(len(towns), "town")}. A quiet stretch may run from the founding or to the end. Foundings do not break it.</p>{numbers(towns)}
<h2>How often each thing happened</h2><p>The year in each town, or “no”.</p>{often(towns, sc)}
<div id="tip" role="status" hidden></div><script>{JS}</script></body></html>
"""


def grown(job): new, quiet, name, seed = job; return seed, *(grow.new_town(name, seed) if new else grow.grow(name, seed, change=grow.quiet if quiet else None))


def seeds(words): return sorted({s for w in words for a, _, b in [w.partition('-')] for s in range(int(a), int(b or a) + 1)})


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('scenario', help='the name of a file in scenarios/, or in packs/scenarios/ with --new'); p.add_argument('seeds', nargs='+', help='such as 1-8, or 3 7 20-25')
    p.add_argument('--new', action='store_true', help='grow them with the new generator, to a page of their own: NAME-new.html')
    p.add_argument('--quiet', action='store_true', help='the old generator with no events, as the new has none yet, to a page of its own: NAME-quiet.html')
    p.add_argument('--to', default=os.path.join(grow.ROOT, 'planning', 'reports', 'now'), metavar='DIR'); p.add_argument('--jobs', type=int, default=os.cpu_count()); p = p.parse_args()
    if not os.path.exists((grow.pack_path if p.new else grow.path)(p.scenario)): sys.exit(f'there is no scenario "{p.scenario}"' + (' in packs/scenarios/' if p.new else ''))
    try: todo = seeds(p.seeds)
    except ValueError: sys.exit(f"cannot read the seeds {p.seeds}; write them as 1-8, or 3 7 20-25")
    sc = grow.pack(p.scenario) if p.new else grow.scenario.load(grow.path(p.scenario)); towns, lost = [], []
    with ProcessPoolExecutor(p.jobs) as pool:
        for seed, text, why in pool.map(grown, [(p.new, p.quiet, p.scenario, s) for s in todo]):
            if text is None: lost.append((seed, why)); print(f'seed {seed} gave no town, the generator failed: {why}', flush=True)
            else: towns.append(Town(json.loads(text), seed, sc)); print(f'{towns[-1].meta["name"]} (seed {seed}): {count(towns[-1].houses, "household")}', flush=True)
    if not towns: sys.exit('no town to report on')
    os.makedirs(p.to, exist_ok=True); out = os.path.join(p.to, p.scenario + '-new' * p.new + '-quiet' * (p.quiet and not p.new) + '.html')
    with open(out, 'w') as f: f.write(page(towns, lost, sc, p.scenario))
    print(f'{out}: {os.path.getsize(out) / 1000:.0f} kB')
