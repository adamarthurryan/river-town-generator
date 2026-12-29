"""The world: the time, the ground, the things and the people."""

import math
from collections.abc import Mapping, Sequence
from types import MappingProxyType

import numpy as np

from .ask import Ask
from .chance import Chance
from .change import Check, History, Transaction
from .clock import Clock
from .ground import AnyGround
from .reasons import Reason
from .records import Source
from .store import Entry, Store


class World:
    """Things and people are read through `ask`, and changed through `act`. `history` holds what was done.

    `ask` stays the same object, and always answers for now. `clock` is another one in each turn.
    """

    def __init__(self, ground: AnyGround, clock: Clock, seed: int, checks: Sequence[Check] = ()) -> None:
        """`checks` are for a debug run: each looks at the world after every act, and may refuse the act."""
        self.clock = clock
        self.seed = seed
        self._checks = checks
        self._chance = Chance(seed)
        self._store = Store(clock.now, ground)
        self.ask = Ask(self._store, self._chance)
        self.history = History()

    @property
    def ground(self) -> AnyGround:
        """The present ground, as the kernel knows it. `ask.ground(Kind)` gives it with all it has."""
        return self._store.ground

    @property
    def year(self) -> int:
        """The present date, which is a year if the clock counts years."""
        return self.clock.now

    @property
    def in_act(self) -> bool:
        """Whether an act is open, so that what stands now may still be undone."""
        return self._store.in_act

    def set_conditions(self, conditions: Mapping[str, float]) -> None:
        """How the times are from now on. `ask.condition(name)` gives one of them.

        This is no act, as the year is none: nobody in the world does it. Whoever tells of them later must
        keep them, for the history does not.
        """
        if self.in_act:
            raise RuntimeError("the times cannot change while an act is open")
        for name, value in conditions.items():
            if not math.isfinite(value):
                raise ValueError(f"the condition '{name}' cannot be {value}")
        self._store.conditions = MappingProxyType(dict(conditions))

    def rng(self, owner: Entry | str, purpose: str) -> np.random.Generator:
        """The random draws of one owner for one purpose. They go on where they were left: see `chance.py`."""
        return self._chance.rng(owner, purpose)

    def act(self, *, by: Source, why: Reason) -> Transaction:
        """An act, for one `with`. `why` is the cause of what it makes, and the reason why it ends things."""
        return Transaction(self._store, self.ask, self.history, by, why, self._checks)

    def advance(self) -> None:
        """Goes on to the next turn. This is the only thing that moves the time."""
        if self.in_act:
            raise RuntimeError(f"the world cannot leave {self.year} while an act is open")
        self.clock = self.clock.next()
        self._store.advance(self.clock.now)
