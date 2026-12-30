"""Do agents stand where their needs say they want to, better than chance?

    python tests/sense.py harbour 1-8             seeds 1 to 8 of scenarios/harbour.toml
    python tests/sense.py rivertown 1-8 --dull    the same with no events, and trades that do not care where they are
    python tests/sense.py rivertown 1-8 --new     packs/scenarios/rivertown.py, of the new generator (see "towns of the new generator" below)

For each agent and each of its needs, the mean of that field over the agent's places in a grown town is set beside the mean over as many places drawn at random,
DRAWS times. The batch is judged as a whole, never one town. The agents and their needs come from the scenario, so a new agent is covered by itself.

*What chance is.* Each place an agent has was chosen from others, and a draw takes any one of those instead: the places along the streets that were free that day (and
the plots a trade could have bought). It is what an agent that does not care would do. Other plots of the town will not do for this. Nearly all are
households, who want to be near the heart, so an agent that takes any free place stands further out than they do, on cheaper and emptier land, and would seem to look for it.
A shop is let to one trade or another, so there chance is any of the town's shops.

*When.* The fields are read in the town as it is at the end, for the places taken and the places left alike. Places on a street that is gone are left out.

*Its own doing.* What an agent gives off, and that its people live there, is taken out of the fields before they are read. A tannery makes the land around it cheap, and did
not come because it was. An agent that keeps away from its own kind is read otherwise: those drawn give off among themselves what the real ones do.

*Strong needs.* What counts is the pull of a need: its weight times the spread of the field over the plots of the town. A need is strong with at least half the pull of the agent's
strongest. `taste` is left out, and so is a field that is the same all over a town."""
import argparse, copy, os, sys, zlib
from collections import defaultdict, namedtuple
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from shapely.geometry import Point
from shapely.ops import nearest_points

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [ROOT, os.path.join(ROOT, 'tools')]
import grow
from rivertown import fields
from rivertown.town import Town

DRAWS = 10000
STRONG = .5                  # of the pull of the strongest need
CLEAR = .01                  # chance does as well less often than this, after counting how many needs were asked about


# ---- while a town grows
def watch():
    """From now on every town remembers, for each plot or compound that an agent chose, the places it chose from (`chosen`, by id). Nothing else changes."""
    init, claim, resettle, offers, buy_out, found = Town.__init__, Town.claim, Town.resettle, Town.offers, Town.buy_out, Town.found
    def born(self, *a, **k): self.chosen, self.for_sale = {}, []; init(self, *a, **k)
    def offered(self, a, means): out = offers(self, a, means); self.for_sale = out[0]; return out
    def taking(take):
        def f(self, s, trade, *a, **k):
            free = [*self.free(), *self.for_sale] if trade else None; done = take(self, s, trade, *a, **k)
            if done and trade: self.chosen[s['id'] if 'id' in s else next(reversed(self.plots))] = free
            return done
        return f
    def bought(self, p, *a): self.chosen[p['id']] = [*self.free(), *self.for_sale]; return buy_out(self, p, *a)
    def founding(self, *a):
        free = [s for s in self.slots if self.f[s['road']]['end'] is None]; n = len(self.compounds); found(self, *a)
        if len(self.compounds) > n: self.chosen[self.compounds[-1]['id']] = free
    Town.__init__, Town.offers, Town.claim, Town.resettle, Town.buy_out, Town.found = born, offered, taking(claim), taking(resettle), bought, founding


watch()


def dull(sc):
    """Changes a scenario: no events, and trades that do not care where they are."""
    for p in (sc, *sc.get('then', [])):
        p['events'] = []
        for a in p['agents'].values():
            if a.get('project') in ('plot', 'shop'): a['needs'] = {'taste': a['needs'].get('taste', .3)}


# ---- one grown town
# What is known about one agent in one town. `fields` has a row for each need and a column for each place; `mine` are the places it has, `among` those each of them was
# chosen from, and `town` the plots that say how much a field varies. `kin`: the needs for what its own kind gives off, as {need: (strength, reach)}
View = namedtuple('View', 'weights fields xy mine among town kin')


def views(T, agents=None):
    """A `View` for each agent that has a place of its own in the town today. `agents` gives other needs than the town grew by (for a dull one)."""
    out = {}; rng = np.random.default_rng(0); agents = agents or T.people.agents; stands = lambda p: T.f[p['road']]['end'] is None
    plots = [p for p in T.plots.values() if not p['empty']]; shops = [s for s in T.shops if s['house'] is not None]
    for name, a in agents.items():
        kind = a.get('project')
        if kind == 'shop': town, mine = shops, [s for s in shops if s['trade'] == name]; among = [shops] * len(mine)
        elif kind == 'plot' and 'share' in a: town, mine = plots, [p for p in plots if p['trade'] == name]; among = [choice(T, p) for p in mine]
        elif kind == 'compound': town, mine = plots, [c for c in T.compounds if c['agent'] == name]; among = [choice(T, c) for c in mine]
        else: continue                                                            # households are nearly the whole town: there is nobody to set them beside
        if kind != 'shop': among = [[s for s in m if stands(s)] for m in among]
        some = [i for i, m in enumerate(among) if m]; mine, among = [mine[i] for i in some], [among[i] for i in some]
        if not mine: continue
        places = {id(p): p for ps in (town, mine, *among) for p in ps}; at = {i: n for n, i in enumerate(places)}; index = lambda ps: np.array([at[id(p)] for p in ps])
        table = fields.columns([place(T, p, rng) for p in places.values()]); U = without(T, name); needs = {k: w for k, w in a['needs'].items() if k != 'taste'}
        out[name] = View(needs, np.array([alone(U, k, table, at) for k in needs]).reshape(len(needs), -1), table['c'], index(mine), [index(m) for m in among], index(town),
                         {k: (e['strength'], e['reach']) for k, e in a.get('emits', {}).items() if k in needs})
    return out


def choice(T, e):
    """The places a plot or a compound was chosen from. A plot that was joined to another has it from the one the agent was on."""
    todo = [e]
    while todo:
        e = todo.pop(0)
        if e['id'] in T.chosen: return T.chosen[e['id']]
        todo += [T.f[i] for i in e.get('replaces', []) if T.f[i]['kind'] == e['kind']]
    return []


def place(T, p, rng):
    """A free place, a shop, a plot or a compound, with the columns that fields read."""
    if p.get('kind') == 'plot': return T.place(p, rng)
    if p.get('kind') != 'compound': return p
    road = T.f[p['road']]; road = road if road['end'] is None else min(T.roads, key=lambda r: r['geom'].distance(p['geom'])); front = np.array(nearest_points(road['geom'], Point(p['c']))[0].coords[0])
    L = T.land; return dict(front=front, c=p['c'], road=road['id'], slope=L.slope(*p['c']), wet=L.wet(*p['c']) + L.wet(*front), taste=0.)


def without(T, name):
    """The same town as if this agent gave nothing off and nobody lived on its plots, with land valued anew."""
    U = copy.copy(T); theirs = [(e, x) for e, x in T.emitters() if name not in (e.get('agent'), e.get('trade'))]; U.emitters = lambda: theirs; fields.appraise(U)
    U.centres = np.array([p['c'] for p in T.plots.values() if not p['empty'] and p['trade'] != name]).reshape(-1, 2); return U


def alone(U, name, table, at):
    """A field at each place. A place that gives it off itself does not count its own part."""
    if name in fields.FIELDS: return np.asarray(fields.FIELDS[name](U, table), float)
    v = fields.emitted(U, name, table)
    for e, x in U.emitters():
        if name in x and id(e) in at: v[at[id(e)]] -= x[name]['strength']
    return v


# ---- against chance
def among_kin(xy, strength, reach):
    """What places give off to each other, as the mean over them. The last two axes of `xy` are the places and x, y."""
    d = np.sqrt(((xy[..., :, None, :] - xy[..., None, :, :]) ** 2).sum(-1)); return strength * (np.exp(-d / reach).sum((-1, -2)) / xy.shape[-2] - 1)


def draw(rng, among):
    """DRAWS rows with one place for each of the agent's. Where all were chosen from the same places, as shops are, none is drawn twice in a row."""
    if len(among) > 1 and all(m is among[0] or np.array_equal(m, among[0]) for m in among) and len(among[0]) >= len(among):
        return among[0][np.argsort(rng.random((DRAWS, len(among[0])), np.float32), axis=1)[:, :len(among)]]
    return np.stack([m[rng.integers(0, len(m), DRAWS)] for m in among], 1)


Reading = namedtuple('Reading', 'pull score draws places against')          # one need of one agent in one town. Scores are in the direction of the need, 0 for the mean of the draws and 1 for their spread


def read(views, seed):
    """{(agent, need): Reading} for one town. A field with no spread in the town has none."""
    out = {}
    for name, v in views.items():
        rows = draw(np.random.default_rng([seed, zlib.crc32(name.encode())]), v.among); got = {}; offered = np.unique(np.concatenate(v.among))
        for (k, w), f in zip(v.weights.items(), v.fields):
            real, drawn, spread = f[v.mine].mean(), f[rows].mean(1), f[v.town]
            if k in v.kin:
                strength, reach = v.kin[k]; real += among_kin(v.xy[v.mine], strength, reach); drawn = drawn + among_kin(v.xy[rows], strength, reach)
                spread = spread + strength * np.exp(-np.hypot(*(v.xy[v.town][:, None] - v.xy[v.mine][None]).T) / reach).sum(0)
            if w and drawn.std() > 1e-9 and spread.std() > 1e-9: got[k] = abs(w) * spread.std(), np.sign(w) * (real - drawn.mean()) / drawn.std(), (np.sign(w) * (drawn - drawn.mean()) / drawn.std()).astype('f4'), w * f[offered]
        for k, (pull, score, drawn, f) in got.items():
            other = {j: np.corrcoef(f, g)[0, 1] * got[j][0] for j, (*_, g) in got.items() if j != k and f.std() > 1e-9 and g.std() > 1e-9}          # how hard each other need pulls away from where this one leads
            out[name, k] = Reading(pull, score, drawn, len(v.mine), other)
    return out


Row = namedtuple('Row', 'agent need pull share strong score chance clear places towns against')


def judge(readings):
    """A `Row` for each agent and need over a batch of towns. `score` is in spreads of the draws, `chance` how often draws in all towns at once do as well, and `clear` whether that
    is rare, for the number of strong needs asked about. `against` is the need of the same agent that pulls hardest the other way, if any does."""
    found = defaultdict(list); towns = defaultdict(int)
    for r in readings:
        for k, x in r.items(): found[k].append(x)
        for a in {a for a, _ in r}: towns[a] += 1
    pull = {k: sum(x.pull for x in xs) / towns[k[0]] for k, xs in found.items()}; most = {a: max(p for (b, _), p in pull.items() if b == a) for a in towns}
    asked = sum(p >= STRONG * most[a] for (a, _), p in pull.items()); out = []
    for (a, k), xs in found.items():
        score, drawn = sum(x.score for x in xs), sum(x.draws for x in xs); chance = (1 + (drawn >= score - 1e-3).sum()) / (1 + DRAWS)          # a draw as good as the real one counts, whatever the rounding
        away = defaultdict(float)
        for x in xs:
            for j, y in x.against.items(): away[j] += y / len(xs)
        j = min(away, key=away.get, default=None); strong = pull[a, k] >= STRONG * most[a]
        out.append(Row(a, k, pull[a, k], pull[a, k] / most[a], strong, score / len(xs) ** .5, chance, chance * asked < CLEAR, sum(x.places for x in xs), len(xs), j if j and away[j] < -.25 * pull[a, k] else None))
    return sorted(out, key=lambda r: (r.agent, -r.pull))


def verdicts(rows):
    """What the batch says of each agent. `yes`: at least one strong need clearly beats chance. `no`: luck does as well as its best one somewhere among all that was asked. `unclear`: neither."""
    asked = sum(r.strong for r in rows); best = {a: asked * min(r.chance for r in rows if r.agent == a and r.strong) for a in dict.fromkeys(r.agent for r in rows)}
    return {a: 'yes' if b < CLEAR else 'no' if b >= 1 else 'unclear' for a, b in best.items()}


# ---- a batch
def one(name, seed, plain):
    """The reading of one town, or why there is none. A dull town is asked about the needs its trades would have had."""
    T, why = grow.town(name, seed, change=dull if plain else None); return (None, why) if T is None else (read(views(T, grow.scenario.load(grow.path(name))['agents'] if plain else None), seed), None)


def batch(name, seeds, plain=False):
    """Grows the towns side by side. Their readings, and (seed, why) for those where the generator failed."""
    with ProcessPoolExecutor() as pool: got = list(zip(seeds, pool.map(one, [name] * len(seeds), seeds, [plain] * len(seeds))))
    return [r for _, (r, _) in got if r is not None], [(s, why) for s, (r, why) in got if r is None]


def table(rows):
    """The strong needs of every agent as lines of text, and of the weaker ones those that beat chance. A star marks what clearly does. `pulled by` is the need of the same agent
    that leads it away hardest from where this one would."""
    good = verdicts(rows); out = [f'{"agent":14} {"places":>6} {"beats chance":12} {"need":12} {"pull":>5} {"score":>6} {"chance":>7}']
    for a in good:
        for i, r in enumerate(r for r in rows if r.agent == a and r.strong):
            out.append((f'{a:14} {r.places:6} {good[a]:12}' if not i else ' ' * 34) + f' {r.need:12} {r.pull:5.2f} {r.score:+6.1f} {r.chance:7.4f} {"*" if r.clear else ""}{f"  pulled by {r.against}" if r.against and not r.clear else ""}'.rstrip())
        if weak := [r.need for r in rows if r.agent == a and r.clear and not r.strong]: out.append(' ' * 35 + 'weaker, and clear: ' + ', '.join(weak))
    return out


# ---- towns of the new generator
# Its projects keep no list of free places for later, but a `Watcher` is shown every choice as it is made: all that was left to choose from, and the fields at each as they
# were weighed. So chance is what the old tool takes it to be (any place that was left that day), and the same `read` and `judge` follow. Two things differ, for the
# fields are read when the place is chosen, not at the end. What an agent gives off, and its people, are not in them yet, so nothing has to be taken out, and kin are
# what was there before. And what the town did round a place later is not seen. Households are judged too: each chose from the places left that day, as a trade did.
# Where households weigh a field by their means, rich for and poor against, each choice is read in the direction of its own weight, and the weight is the mean of its size.
# A compound is set beside every lot along the streets, built on or not, as the old tool did. Its options are only the sites it laid out, the best by the fields first,
# until none could beat what was found less its price (1 to 37 in a medina); chance among those is chance among the best, and tells nothing (end of phase 4).
def new_agent(attempt):
    """The agent that a choice gave a place of its own, or None: a household or a craft that took a home, or a body that founded a compound of a kind."""
    from townkit.common.found_compound import FoundCompound
    from townkit.common.households import FindHome
    project = attempt.table.project
    if isinstance(project, FoundCompound): return project.name if project.name != 'found_compound' else project.title.lower().replace(' ', '_')
    if isinstance(project, FindHome): return attempt.want.aim.name.partition('.')[2] or attempt.want.actor.sort.name.rpartition('.')[2]
    return None


def new_views(name, seed):
    """A `View` for each agent of a town of the new generator, from every choice that was carried out, or no views and why it gave no town."""
    from townkit.author.growing import NotGrownError, grow, sound_scenario
    from townkit.ground.field import Field
    from townkit.model.pursue import Watcher
    from townkit.common.found_compound import FoundCompound
    made = defaultdict(list)                                                     # agent: [(fields, weights, values of what was left, the one chosen)]
    every = {}                                                                   # id of a compound's options: (the lots, the fields at each, before it was founded)
    options = FoundCompound.options

    def offered(self, case):
        out = options(self, case)
        if out.what:
            lots = list(case.ask.view(self.form.every_lot)); every[id(out)] = out, lots, case.outlook.score(self.field_weights(str(self)), self.places_of(case.ask, lots, out.what[0].drawn))
        return out

    class Choices(Watcher):
        def tried(self, attempt):
            if attempt.best is None or attempt.given_up is not None or (agent := new_agent(attempt)) is None: return
            if (got := every.get(id(attempt.table.options))) and got[0] is attempt.table.options:
                _, lots, s = got; mine = attempt.table.options.what[attempt.best.row].lot; at = lambda lot: (lot.street, lot.frame.at(.5, 0))
                made[agent].append((s.names, abs(s.weights), (s.values * np.sign(s.weights)).T.astype('f4'), next(i for i, lot in enumerate(lots) if at(lot) == at(mine)))); return
            s = attempt.best.scores; on = [i for i, m in enumerate(attempt.table.measures) if isinstance(m, Field) and s.names[i] != 'taste']
            w = s.weights[on]; made[agent].append((tuple(s.names[i] for i in on), abs(w), (s.values[:, on] * np.sign(w)).T.astype('f4'), attempt.best.place))
    FoundCompound.options = offered
    try: sc = sound_scenario(name); grow(sc, seed, sc.last, Choices())
    except NotGrownError as why: return None, str(why)
    finally: FoundCompound.options = options
    out = {}
    for agent, got in made.items():
        names = got[0][0]; got = [g for g in got if g[0] == names]; sizes = [g[2].shape[1] for g in got]; first = np.cumsum([0, *sizes])
        out[agent] = View(dict(zip(names, np.mean([g[1] for g in got], 0))), np.hstack([g[2] for g in got]).astype(float), np.zeros((first[-1], 2)),
                          np.array([a + g[3] for a, g in zip(first, got)]), [np.arange(a, a + n) for a, n in zip(first, sizes)], np.arange(first[-1]), {})
    return out, None


def one_new(name, seed):
    v, why = new_views(name, seed); return (None, why) if v is None else (read(v, seed), None)


def batch_new(name, seeds):
    with ProcessPoolExecutor() as pool: got = list(zip(seeds, pool.map(one_new, [name] * len(seeds), seeds)))
    return [r for _, (r, _) in got if r is not None], [(s, why) for s, (r, why) in got if r is None]


if __name__ == '__main__':
    from report import seeds
    ask = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ask.add_argument('scenario'); ask.add_argument('seeds', nargs='+'); ask.add_argument('--dull', action='store_true', help='no events, and trades that do not care where they are')
    ask.add_argument('--new', action='store_true', help='a scenario of the new generator, in packs/scenarios/')
    a = ask.parse_args()
    if a.new and a.dull: sys.exit('--dull is for the old generator only')
    readings, lost = batch_new(a.scenario, seeds(a.seeds)) if a.new else batch(a.scenario, seeds(a.seeds), a.dull); print('\n'.join([*(f'Seed {s} gave no town: {why}' for s, why in lost), f'{len(readings)} towns', *table(judge(readings))]))
