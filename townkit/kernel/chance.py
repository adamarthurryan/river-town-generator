"""Chance: a stream of random draws for each owner and purpose, so that one more draw here moves none there.

    chance.rng(spring, "colour")
    chance.rng("flood", "date")

A stream goes on where it was left, however often it is asked for. So a chance that is taken every turn is a
new one every turn. An act that is given up does not give its draws back: the next try draws anew.

What a view draws must be the same whenever it is worked out, so it has a stream that always begins anew:
`fixed`, which is `ask.draws_of`.
"""

import json
from collections import Counter
from hashlib import sha256

import numpy as np

from .records import Record
from .store import Entry

type Names = tuple[str | int, ...]


class Chance:
    """All the streams of one run. The same seed and names give the same draws, in any run."""

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._streams: dict[Names, np.random.Generator] = {}
        self._names: dict[Entry, Names] = {}
        self._born_alike: Counter[Names] = Counter()

    def rng(self, owner: Entry | str, purpose: str) -> np.random.Generator:
        """The stream of a thing, of a group, or of whatever has a name of its own, such as a process."""
        whose = ("name", owner) if isinstance(owner, str) else self._names_of(owner)
        names = (*whose, purpose)
        if names not in self._streams:
            self._streams[names] = np.random.default_rng(number_from(self.seed, names))
        return self._streams[names]

    def fixed(self, owner: Entry, purpose: str) -> np.random.Generator:
        """A stream that begins anew each time, so it gives the same draws however often it is asked for."""
        return np.random.default_rng(number_from(self.seed, ("fixed", *self._names_of(owner), purpose)))

    def _names_of(self, entry: Entry) -> Names:
        """What names an entry here: how it was born, and a number to tell apart those that were born alike.

        They are numbered as they first ask for a stream.
        """
        if entry not in self._names:
            born = birth_of(entry)
            self._names[entry] = (*born, self._born_alike[born])
            self._born_alike[born] += 1
        return self._names[entry]


def birth_of(entry: Entry) -> Names:
    """What, when and where. Not the id: that counts all that was made before, wherever it was."""
    if isinstance(entry, Record):
        first = entry.was[0].geom if entry.was else entry.geom
        # In tenths of a metre, so that a last digit that differs between machines does not count.
        return ("thing", entry.kind, entry.start, *(round(10 * side) for side in first.bounds))
    return ("group", type(entry).__name__, entry.start, entry.name)


def number_from(seed: int, names: Names) -> int:
    """128 bits. The names are written as JSON, which keeps "a", "bc" from "ab", "c", and 7 from "7"."""
    text = json.dumps([seed, *names])
    return int.from_bytes(sha256(text.encode()).digest()[:16])
