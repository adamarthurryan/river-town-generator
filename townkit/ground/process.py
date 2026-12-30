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
from typing import Any, ClassVar

import numpy as np

from townkit.kernel.change import Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.params import Parameters
from townkit.kernel.reasons import Fact, Reason, check_facts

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
    takes: Numbers | None = None
    """A map of the ground: the chance that whoever has a home in a cell is lost to the blow, from 0 to 1,
    as the sea drowns some and others never come back. None: nobody is."""

    def __post_init__(self) -> None:
        for name in ("force", "takes"):
            given = getattr(self, name)
            if given is None:
                continue
            chances = np.array(given, float)
            if not ((chances >= 0) & (chances <= 1)).all():
                raise ValueError(f"the `{name}` of a harm is a chance, from 0 to 1")
            object.__setattr__(self, name, locked(chances))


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


# ---- How it is told


@dataclass(frozen=True)
class Telling:
    """How the log tells of what a process or a shock did: the words of the old event.

        Telling(
            title="The sea takes part of the town",
            note="Houses lost, ground and all: {lost}. The shore there lies up to {metres} m further in.",
            title_none="The sea takes a strip of shore",
            note_none="No house stood there. The shore there lies up to {metres} m further in.",
            short="Land lost",
            closing="Part of this town lies under the sea. Can you tell where the shore was cut?",
        )

    The facts a sentence may quote are those of what it describes: see its `facts`.
    """

    title: str
    note: str = ""
    title_none: str = ""
    """In place of `title` when it hit nothing. Without it, the title is the same."""
    note_none: str = ""
    """In place of `note` when it hit nothing. Without it, the note is the same."""
    short: str = ""
    """A word or two for its mark on the time line. Without it, it has none."""
    closing: str = ""
    """What a reader is asked at the end, if this was the last thing told that has a question. One that hit
    nothing asks nothing."""
    every_time: bool = True
    """Whether each time it does something is told, or only the first, as when silt begins to settle."""

    def check(self, whose: str, facts: Iterable[str]) -> None:
        """Refuses an empty title, and a sentence that quotes a fact that is not given."""
        if not self.title.strip():
            raise ValueError(f"{whose}: a telling needs a title")
        for key, sentence in self.sentences(whose).items():
            check_facts(key, sentence, facts)

    def sentences(self, key: str) -> dict[str, str]:
        """Its words, by the keys of their reasons."""
        words = {
            "told": self.title,
            "note": self.note,
            "told_none": self.title_none,
            "note_none": self.note_none,
            "short": self.short,
            "closing": self.closing,
        }
        return {f"{key}.{name}": text for name, text in words.items() if text}

    def tell(self, tx: Transaction, key: str, facts: Mapping[str, Fact], hit: bool) -> None:
        """Puts the act in the log, with the words for when nothing was hit if it hit nothing."""
        spared = not hit
        title = f"{key}.told_none" if spared and self.title_none else f"{key}.told"
        note = f"{key}.note_none" if spared and self.note_none else f"{key}.note" if self.note else None
        tx.tell(
            Reason(title, facts),
            Reason(note, facts) if note else None,
            short=Reason(f"{key}.short") if self.short else None,
            closing=Reason(f"{key}.closing") if self.closing and hit else None,
        )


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
    told: Telling | None = None
    """How the log tells of it. Without it, it is not told. Its sentences may quote `lost`, the number of
    houses and shops it took or brought down, `metres`, how far the shore moved in where it took ground,
    and `gone`, how many who lived there it took (`Harm.takes`)."""
    facts: ClassVar[tuple[str, ...]] = ("lost", "metres", "gone")

    def __post_init__(self) -> None:
        super().__post_init__()
        if not all(text.strip() for text in (self.name, self.title, self.because, self.lost, self.gained)):
            raise ValueError(f"{type(self).__name__}: a process needs a name, a title and a sentence")
        check_facts(self.name, self.because, ())
        if self.told:
            self.told.check(self.name, self.facts)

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
        """Every sentence that may go on a record as a reason, or in the log, by its key."""
        return {self.name: self.because, **(self.told.sentences(self.name) if self.told else {})}


def happens(rng: np.random.Generator, clock: Clock, each_year: float) -> bool:
    """Whether something that comes by chance, so many times a year, came since the turn before.

    It means the same with any length of turn. In one turn it comes once at most. It always takes one draw.
    """
    return bool(rng.random() < -math.expm1(-each_year * clock.passed / clock.dates_per_year))
