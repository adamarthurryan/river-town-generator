"""Processes: what changes a land or what stands on it, and neither wants nor chooses anything.

    class RestlessBank(Process[Ground]):
        each_year: float = param(guess(0.02), "a year", "how often the stream takes a piece of its bank")

        def step(self, state: None, sees: Ground, clock: Clock, rng: Generator) -> Iterable[Effect]:
            if happens(rng, clock, self.each_year):
                yield sees.sink(self.a_piece_of(sees, rng), depth=1.5)

**What it is handed is all it can know.** There are two sorts:

- nature is a `Process[Ground]`, and belongs to a site. It is handed the ground, and never learns that anybody
  lives there. So it cannot spare or seek anything.
- fire and wear are a `Process[Fabric]` (`townkit.model.fabric`). They work on what is built, so they are
  handed that: where each piece is, what it is made of, and how old it is. Not who lives there.

**It carries nothing out.** It gives back effects, and an act does the rest: see `townkit.model.turn`.

**It is a description**, the same for every run, as all that a pack writes. What it has to remember, such as
how much silt lies in the bay, is a state, an object of its own that `begin` makes for each run.
"""

import math
from abc import ABC, abstractmethod
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

import numpy as np

from townkit.kernel.clock import Clock
from townkit.kernel.params import Parameters
from townkit.kernel.reasons import check_facts

from .ground import GroundChange
from .maps import Numbers, locked

# ---- What a process can give back


@dataclass(frozen=True)
class Struck:
    """What a blow says besides where it reached: what gives way first, and how long the place shows it.

    It names a weakness of a material in a word, and does not know which materials there are: whoever carries
    it out does. So a site's earthquake and a people's houses of earth meet only in the word `weak`.
    """

    always: str = ""
    """What is built of a material with this weakness falls wherever the blow reaches: `burns`, `weak`. Empty
    if no material gives way first."""
    others: float = 1.0
    """The chance that the rest falls where the blow reaches, from 0 to 1."""
    scar: float = 0.0
    """For how many years the ground where things fell shows it. 0 for no scar."""

    def __post_init__(self) -> None:
        if not 0 <= self.others <= 1:
            raise ValueError(f"`others` of a blow is a chance, from 0 to 1, and not {self.others}")
        if self.scar < 0:
            raise ValueError(f"a scar lasts 0 years or more, not {self.scar}")


@dataclass(frozen=True, eq=False)
class Harm:
    """A force that passes over the land and leaves the ground as it is, such as the shaking of an earthquake.

    It says how strong it is everywhere, and not what it hits.
    """

    force: Numbers
    """A map of the ground: the chance that the blow reaches what stands in a cell, from 0 to 1."""
    struck: Struck = Struck()

    def __post_init__(self) -> None:
        force = np.array(self.force, float)
        if not ((force >= 0) & (force <= 1)).all():
            raise ValueError("the force of a harm is a chance, from 0 to 1")
        object.__setattr__(self, "force", locked(force))


@dataclass(frozen=True, eq=False)
class Falls:
    """Pieces of what is built that fall, for a process that was handed them."""

    chances: Mapping[int, float]
    """By the id of the piece: the chance that it falls, from 0 to 1. Each draws for itself later. So wear can
    say how likely it is at some age, and needs to draw nothing."""
    struck: Struck | None = None
    """For a blow, such as a fire: the chances are those that it reaches each piece, and this says what gives
    way. None for what falls of age, which is no blow."""


type Effect = GroundChange | Harm | Falls


# ---- The contract


class Process[Sees](Parameters, ABC):
    """The base of all processes. `Sees` is what it is handed: `Ground`, or `Fabric`."""

    name: str
    """What code calls it. Its chances go by this, so two in one run cannot share it."""
    title: str
    """Who did it, as a reader sees it on a record: `the sea`."""
    because: str
    """The sentence for why something began or ended by it: `The stream took its bank`."""
    lost: str = "Lost ground"
    """What a reader sees where it took ground away."""
    gained: str = "New ground"
    """The same where there is ground that was not there before."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not all(text.strip() for text in (self.name, self.title, self.because, self.lost, self.gained)):
            raise ValueError(f"{type(self).__name__}: a process needs a name, a title and a sentence")
        check_facts(self.name, self.because, ())

    def __str__(self) -> str:
        return f"the process '{self.name}'"

    def begin(self, sees: Sees, rng: np.random.Generator) -> Any:  # noqa: ANN401
        """What it has to remember, as it is before the first turn. None, if it remembers nothing."""
        return None

    @abstractmethod
    def step(self, state: Any, sees: Sees, clock: Clock, rng: np.random.Generator) -> Iterable[Effect]:  # noqa: ANN401
        """What it does in the years since the turn before: `clock.passed`. It may change its own state.

        Of two moves of the ground, the second starts from `first.after`.
        """

    def sentences(self) -> dict[str, str]:
        """Every sentence that may go on a record as a reason, by its key."""
        return {self.name: self.because}


def happens(rng: np.random.Generator, clock: Clock, each_year: float) -> bool:
    """Whether something that comes by chance, so many times a year, came since the turn before.

    It means the same with any length of turn. In one turn it comes once at most. It always takes one draw.
    """
    return bool(rng.random() < -math.expm1(-each_year * clock.passed / clock.dates_per_year))
