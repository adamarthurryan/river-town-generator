"""The world: the time, the ground, the things and the people."""

from typing import Protocol

import numpy as np

from .ask import Ask
from .chance import Chance
from .change import History, Transaction
from .clock import Clock
from .reasons import Reason
from .records import Source
from .store import Entry, Store


class Ground(Protocol):
    """What the kernel needs of the ground. The ground itself is made elsewhere, and has much more."""

    @property
    def width(self) -> float:
        """Metres from west to east."""
        ...

    @property
    def height(self) -> float:
        """Metres from south to north."""
        ...


class World:
    """Things and people are read through `ask`, and changed through `act`. `history` holds what was done.

    `ask` stays the same object, and always answers for now. `clock` is another one in each turn.
    """

    def __init__(self, ground: Ground, clock: Clock, seed: int) -> None:
        self.ground = ground
        self.clock = clock
        self._chance = Chance(seed)
        self._store = Store(clock.now)
        self.ask = Ask(self._store)
        self.history = History()

    @property
    def year(self) -> int:
        """The present date, which is a year if the clock counts years."""
        return self.clock.now

    def rng(self, owner: Entry | str, purpose: str) -> np.random.Generator:
        """The random draws of one owner for one purpose. They go on where they were left: see `chance.py`."""
        return self._chance.rng(owner, purpose)

    def act(self, *, by: Source, why: Reason) -> Transaction:
        """An act, for one `with`. `why` is the cause of what it makes, and the reason why it ends things."""
        return Transaction(self._store, self.ask, self.history, by, why)

    def advance(self) -> None:
        """Goes on to the next turn. This is the only thing that moves the time."""
        if self._store.in_act:
            raise RuntimeError(f"the world cannot leave {self.year} while an act is open")
        self.clock = self.clock.next()
        self._store.advance(self.clock.now)
