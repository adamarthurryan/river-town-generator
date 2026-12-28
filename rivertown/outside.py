"""What comes to the town from outside its people: the events and layers of the site, and those of a context (trade, rule, war, plague) with its trade routes. They belong to the place. Their dates
are drawn once, and what has happened stays so, whoever holds the town. The events and layers of a people are on `People`, which has the same attributes."""
import zlib
import numpy as np
from . import roads
from .events import Fate
from .layers import Layers

PARTS = 'site', 'context'                                       # those whose events and layers outlive a change of people


class Outside:
    """The events and layers of one part, `site` or `context`, as they reach this town. `more` is the number of the people it came with, if those were not the first:
    then its draws are its own, and the same names may be used again."""
    def __init__(self, part, sc, seed, start, step, more=()):
        self.start, self.end = start, None                            # `end` is None until another takes its place
        self.layers = Layers({}, [l for l in sc['layers'] if l['part'] == part], seed, step, more)
        self.fates = {e['id']: Fate(e, seed, step, more) for e in sc['events'] if e['part'] == part}; self.done, self.spared = {}, set()          # and the year of each event that has happened, and those that hit nothing in the town
        self.routes = [roads.route(r, np.random.default_rng([seed, 15, zlib.crc32(r['id'].encode()), *more])) for r in sc['routes'] if r['part'] == part]
