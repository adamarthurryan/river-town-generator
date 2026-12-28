"""The world: the year, the ground, the things and the people."""

from typing import Protocol

from .ask import Ask
from .change import History, Transaction
from .reasons import Reason
from .records import Source
from .store import Store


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

    `ask` stays the same object, and always answers for now.
    """

    def __init__(self, ground: Ground, year: int) -> None:
        self.ground = ground
        self._store = Store(year)
        self.ask = Ask(self._store)
        self.history = History()

    @property
    def year(self) -> int:
        return self._store.year

    def act(self, *, by: Source, why: Reason) -> Transaction:
        """An act, for one `with`. `why` is the cause of what it makes, and the reason why it ends things."""
        return Transaction(self._store, self.ask, self.history, by, why)

    def advance(self, year: int) -> None:
        """Goes on to a later year."""
        if self._store.in_act:
            raise RuntimeError(f"the world cannot leave {self.year} while an act is open")
        if year <= self.year:
            raise ValueError(f"the world is in {self.year}, and cannot go on to {year}")
        self._store.advance(year)
