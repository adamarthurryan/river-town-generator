"""A people: everything the scenario says about who builds, and how, with what is drawn for them in this town, and when they held the place. The town asks
them; it does not look things up in the scenario itself. What belongs to the place (land, map, first and last year, what stands,
the events and layers of the site and the context) is not here."""
import numpy as np
from .events import Fate
from .layers import Layers, flat
from .mechanisms import neutral
from .outside import PARTS, Outside
from .plots import FORMS


class People:
    """The `n`-th people to hold the place, 0 for the first, from the tables of their scenario. Draws that go by name are made anew for each people, so that two
    of them can use the same names."""
    def __init__(self, sc, n, seed, start, step):
        self.n, self.title = n, sc.get('people', sc.get('name', '')); more = [n] if n else []
        # ---- when they held the place, and what it was then
        self.start, self.end = start, None                            # `end` is None while they build
        self.dests = self.heart = None                                # the places outside and the middle of the town, as they were when these people were followed by others
        self.asked = None                                             # what the reader is asked because these people came, if anything
        # ---- their tables
        self.plots, self.streets, self.lanes, self.agents, self.materials = (sc[k] for k in ('plots', 'streets', 'lanes', 'agents', 'materials'))
        self.land_value, self.country, self.names, self.growth = (sc[k] for k in ('land_value', 'country', 'names', 'growth'))
        self.events = sc['events']                                    # all that may happen while they hold the place, in order. Those of the site and the context are drawn elsewhere (outside.py)
        self.maps, self.closing, self._texts = sc.get('maps', []), sc.get('closing', ''), sc.get('texts', {})          # `closing` is asked at the end, if no event has a question
        self.through_weight = sc['traffic']['through_weight']         # what outside traffic counts for beside their own
        # ---- what follows from them
        self.form = FORMS[self.plots['form']](self.plots)
        self.closed = self.lanes.get('closed')                        # how dead ends are laid out, where people do that on purpose
        self.trades = {k: a for k, a in self.agents.items() if a.get('project') == 'plot' and 'share' in a}          # households with a craft
        # ---- what is drawn for them
        self.naming = np.random.default_rng([seed, 3, *more])         # names their town here, and the places outside after that
        self.town = str(self.naming.choice(self.names['town_a'])) + str(self.naming.choice(self.names['town_b']))
        self.layers = Layers(neutral(sc) | flat(sc.get('settings', {})), [l for l in sc['layers'] if l['part'] not in PARTS], seed, step, more)
        self.fates = {e['id']: Fate(e, seed, step, more) for e in self.events if e['part'] not in PARTS}; self.done = {}                      # and the year of each event that has happened
        self.base = np.random.default_rng([seed, 10, *more]).uniform(*self.growth['max_houses'])                    # households the town heads for by its own luck
        self.brings = Outside('context', sc, seed, start, step, more) if sc['new_context'] else None                   # the context that begins with them, or None if the one there is carries on

    def word(self, key, **quotes):
        """A text of theirs, with what it quotes filled in."""
        return self._texts[key].format(**quotes)

    def has_word(self, key):
        """Whether they give a word that turns something on by being there (`mechanisms.SWITCHES`)."""
        return key in self._texts

    def setting(self, name, t, *others):
        """A setting at a date, as their layers change it, and those in `others`. For the present, ask the town: `T.now(name)`."""
        return self.layers.value(name, t, *others)
