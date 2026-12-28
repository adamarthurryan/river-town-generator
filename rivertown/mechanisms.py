"""Mechanisms: the parts of the generator that use words and settings of the scenario. Each says which words and which settings it reads, the neutral value
of each setting, and when it is on. The loader asks for the words of what is on, and for no others. A verb is a mechanism too, and says all this where
it is registered (`events.verb`).

A mechanism is on when the data turns it on: its verb is used, its table is there, one of its settings is moved off neutral, or, for the last two of the
list, its word is given. Where one people follows another, what the first left may still stand. So a mechanism has two lists of words: `words` are read
when something is made, by whoever makes it, and `stands` for as long as it stands, by whoever holds the place then."""
import string
from . import events, roles
from .layers import flat


def mechanism(name, on=None, words=(), stands=(), settings=None):
    """`on` is asked with the scenario of a people and those of the peoples before them. Without it, any setting off neutral turns the mechanism on."""
    return dict(name=name, on=on or (lambda sc, before: any(moved(sc, k, v) for k, v in settings.items())), words=set(words), stands=set(stands), settings=settings or {})


def moved(sc, name, neutral): return any(flat(d).get(name, neutral) != neutral for d in [sc.get('settings', {}), *(l.get('sets', {}) for l in sc.get('layers', []))])


OTHERS = [
    mechanism('every town', lambda sc, before: True, words=('plot_first', 'plot_busy', 'lane', 'lane_cut'),
              settings={'trade.volume': 1., 'building.max_floors': 1}),          # trade as in the first year, and houses of a ground floor only
    mechanism('the founding of a town', lambda sc, before: not before, words=('founded', 'founded_note', 'track')),
    mechanism('splitting plots', lambda sc, before: 'split_over' in sc['plots'], words=('split',)),
    mechanism('joining plots', settings={'plot.merge_rate': 0.}),
    mechanism('rooms over lanes', words=('cover', 'cover_use'), settings={'lane.cover_rate': 0.}),
    mechanism('dead ends', lambda sc, before: 'closed' in sc['lanes'], stands=('plot_closed',)),
    mechanism('a place to trade', lambda sc, before: 'trade' in roles.given(sc), stands=('plot_market',)),
    mechanism('trades that open a lane', lambda sc, before: any('lane' in a for a in sc['agents'].values()), words=('lane_trade',)),
    mechanism('gates opened later', lambda sc, before: 'gate_later' in sc.get('texts', {}), words=('gate_later', 'postern')),
    mechanism('old streets used again', lambda sc, before: 'lane_old' in sc.get('texts', {}), words=('lane_old',))]
SWITCHES = {'gate_later', 'lane_old'}                               # the words that turn something on by being there
QUOTES = {'gate': 'place', 'lane_trade': 'trade'}                   # what the town fills in, in the only texts that quote anything


def everything():
    """All mechanisms: those above, and the verbs."""
    uses = lambda verb: lambda sc, before: any(v['verb'] == verb for e in sc['events'] for v in e['do'])
    return OTHERS + [mechanism(f'the verb "{k}"', uses(k), V['words'], V['stands'], V['settings']) for k, V in events.VERBS.items()]


def pulls(sc): return {f'material.{m}.pull': 0. for m in sc['materials']}          # a material that nothing gives a pull is used for no house


def routes(sc): return {f'route.{r["id"]}.weight': 1. for r in sc['routes']}          # what a trade route counts for, against its own weight


def neutral(sc):
    """Every setting there is for a people, with its neutral value."""
    return {k: v for m in everything() for k, v in m['settings'].items()} | pulls(sc) | routes(sc)


def at_work(sc, before=()):
    """What is on for a people who come after those in `before`, as (name, words it reads, settings it reads)."""
    out = [('building houses', set(), set(pulls(sc))), ('trade routes', set(), set(routes(sc))), ('what events ask', set(), {k for e in sc['events'] for k in flat(e['when'].get('below', {}))})]; before = list(before)
    for m in everything():
        if m['on'](sc, before): out.append((m['name'], m['words'] | m['stands'], set(m['settings'])))
        elif m['stands'] and any(m['on'](p, before[:i]) for i, p in enumerate(before)): out.append((f'{m["name"]} of an earlier people', m['stands'], set()))
    return out


def check(sc, before=()):
    """Stop on a word nobody reads, on one that is missing for something that is on, and where there is nothing to build with. The rest of the
    scenario has been checked by now. Words for what is off may stay, so that a scenario can be tried with things taken out."""
    x = sc.get('texts', {}); known = set().union(*(m['words'] | m['stands'] for m in everything())); listed = lambda s: ', '.join(sorted(s))
    if odd := set(x) - known: raise ValueError(f'[texts] has an unknown key "{sorted(odd)[0]}"; the keys are: {listed(known)}')
    for name, words, _ in at_work(sc, before):
        if lost := words - set(x): raise ValueError(f'[texts] has no {listed(lost)}, needed for {name}')
    for k, v in x.items():
        if not isinstance(v, str): raise ValueError(f'[texts] needs a text for "{k}", not {v!r}')
        f = QUOTES.get(k)
        if set(n for _, n, _, _ in string.Formatter().parse(v) if n is not None) - {f}: raise ValueError(f'[texts] may use ' + (f'only {{{f}}}' if f else 'no {}') + f' in "{k}"')
    base = flat(sc.get('settings', {}))
    if not any(base.get(k, v) > 0 for k, v in pulls(sc).items()): raise ValueError('[settings] gives no material a pull, so there is nothing to build houses with; set "material.<name>.pull" for one at least')
