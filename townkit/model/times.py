"""The times: what comes to a town from outside its own land and people. They have no idea of any place in it.

    medieval_europe = Context(
        name="medieval Europe",
        conditions=(
            Dated(name="trade", meaning="how much passes, next to the year 1000", eras=(
                Era(title="Trade picks up", start=1000, full=2050, to=4.0, spread=40),
            )),
            ...
        ),
        routes=(Route(name="the coast road", side="west", weight=2.0, condition="trade"),),
        shocks=(Plague(...),),
    )

**A condition** is a number with a name, such as how much trade passes. It has a course over the years, which
is settled before the first turn. Whoever acts reads it with `ask.condition("trade")`, a cause with
`above("threat", 0.5)`, and a view names it in its `conditions`. It is a fact of the times and not a setting
of something in the town: "cannon are about", and not "walls are worth nothing".

**A shock** comes at its own rate. It changes who is there, or the conditions, and never a thing. An army that
wants the walls down is a condition, and it is the ruler who takes them down.

What they may know of a town is in `Measures`, and nothing else.
"""

from abc import ABC, abstractmethod
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, ClassVar, Literal, Protocol

import numpy as np

from townkit.ground.process import Telling
from townkit.kernel.clock import Clock
from townkit.kernel.names import not_known
from townkit.kernel.params import Parameters, guess, param, spot_of
from townkit.kernel.reasons import check_facts
from townkit.kernel.refusals import refuse
from townkit.kernel.world import World

from .fields import Weights

# ---- Conditions


class Course(Parameters, ABC):
    """How one condition runs over the years. A pack may bring a class of its own, such as a curve."""

    name: str
    meaning: str
    """What the number says, and what 1 stands for."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.name.strip() or not self.meaning.strip():
            raise ValueError(f"{type(self).__name__}: a condition needs a name and a meaning")

    def begin(self, clock: Clock, rng: np.random.Generator) -> Any:  # noqa: ANN401
        """All that is drawn for one run, such as how much later than elsewhere it came here."""
        return None

    @abstractmethod
    def at(self, drawn: Any, year: int) -> float:  # noqa: ANN401
        """The number in any year. It draws nothing, so it can be asked again later."""

    def told(self, drawn: Any) -> Sequence[tuple[int, str]]:  # noqa: ANN401
        """What a reader is told of it as time passes: the year, and a title. Nothing, for most."""
        return ()


class Era(Parameters):
    """From some year on, a condition is another. It may take years to get there, and it may end."""

    title: str
    """What a reader calls it: `Cannon`."""
    to: float = param(1.0, "as the condition", "what the condition is from then on")
    start: int = param(0, "year", "when it begins, before the spread")
    full: int | None = param(None, "year", "when it is all there. If it is left open, it is so at once")
    end: int | None = param(None, "year", "when it is over. If it is left open, it stays")
    spread: int = param(0, "years", "how much earlier or later it may be from one town to the next", least=0)

    def __post_init__(self) -> None:
        super().__post_init__()
        dates = [self.start, self.full, self.end]
        given = [date for date in dates if date is not None]
        if any(later <= earlier for earlier, later in zip(given, given[1:], strict=False)):
            raise ValueError(f"the era '{self.title}' must begin, then be full, and then end: {given}")


class Dated(Course):
    """A condition that history changes: a number at first, and then what each era makes of it. By itself it
    does nothing, whatever its name: it counts where a route, an aim, a project or a shock names it."""

    before: float = param(1.0, "as the condition", "what it is while no era holds")
    eras: tuple[Era, ...] = ()

    def begin(self, clock: Clock, rng: np.random.Generator) -> tuple[int, ...]:
        """How many years late each era is here."""
        return tuple(round(rng.uniform(-1, 1) * era.spread) for era in self.eras)

    def at(self, drawn: tuple[int, ...], year: int) -> float:
        """An era that begins later goes over an earlier one."""
        value = self.before
        late = zip(self.eras, drawn, strict=True)
        for era, years in sorted(late, key=lambda one: one[0].start + one[1]):
            since = year - years - era.start
            if since < 0 or (era.end is not None and year - years >= era.end):
                continue
            share = 1.0 if era.full is None else min(1.0, since / (era.full - era.start))
            value += (era.to - value) * share
        return value

    def told(self, drawn: tuple[int, ...]) -> Sequence[tuple[int, str]]:
        """Each era, from the year in which it began here."""
        return [(era.start + years, era.title) for era, years in zip(self.eras, drawn, strict=True)]


class Route(Parameters):
    """A way that people from far off come by. The way in to the map that it takes follows from its side.

    See `townkit.common.comers`."""

    name: str
    places: tuple[str, ...] = ()
    """What the place it comes from may be called. The town knows one of them. Without any it is `name`."""
    side: Literal["north", "east", "south", "west", "any"]
    weight: float = param(
        1.0, "share", "how much comes this way, next to a road from a place nearby", least=0
    )
    condition: str = ""
    """The condition that its weight is multiplied by, each turn anew. If there is none, it stays as it is."""


# ---- Shocks


@dataclass(frozen=True)
class Measures:
    """All that the times may know of a town. Each number is here because a shock needs it."""

    households: int
    """How many live there. Sickness spreads sooner in a large town."""
    drawn: float = 0.0
    """How many more households would live here because of what stands in the town, such as a market, by
    now. Newcomers come for it (the old `attract`). It is a number, and no place."""


@dataclass(frozen=True)
class Toll:
    """People die, or go for good."""

    share: float
    """Of all households, how many are hit on average. Who it is goes by the `exposure` of the shock."""

    def __post_init__(self) -> None:
        if not 0 <= self.share <= 1:
            raise ValueError(f"a toll is a share, from 0 to 1, and not {self.share}")


@dataclass(frozen=True)
class Newcomers:
    """Households come from outside, without a home yet."""

    count: int


@dataclass(frozen=True)
class Shift:
    """A condition is higher or lower than its course for some time."""

    condition: str
    by: float
    """What is added to it. Below 0 it is taken away."""
    years: float | None = None
    """It gets less evenly, and is over after so many. None if it stays."""
    lasting: float = 0.0
    """The share of it that is never made up: what is left after `years`."""
    smooth: bool = False
    """It gets less slowly at first, then faster, and slowly again at the end (the old slump). Else evenly."""

    def __post_init__(self) -> None:
        if not 0 <= self.lasting <= 1:
            raise ValueError(f"what lasts of a shift is a share, from 0 to 1, and not {self.lasting}")

    def left(self, years_since: float) -> float:
        """How much of it is there so many years after it began: 1 at first."""
        if self.years is None:
            return 1.0
        done = min(1.0, max(0.0, years_since / self.years))
        if self.smooth:
            done = done * done * (3 - 2 * done)
        return 1 - (1 - self.lasting) * done


type Blow = Toll | Newcomers | Shift


class Shock(Parameters, ABC):
    """The base of all that comes from outside at one moment, by chance or by its date."""

    name: str
    """What code calls it. Its chances go by this, so two in one context cannot share it."""
    title: str
    """What brought it, as a reader sees it on a record: `the plague`."""
    because: str
    """The sentence for why somebody came or went by it."""
    exposure: Mapping[str, float] = field(default_factory=dict[str, float])
    """For a toll: which fields of a home make it likelier that it is hit, each with its weight. A home with
    twice the score has twice the chance. Without any, all are alike."""
    evenly: float = param(
        0.0,
        "as the exposure",
        "what every home counts besides its fields, so that the least exposed are hit too (the old `taste`)",
        least=0,
    )
    told: Telling | None = None
    """How the log tells of it. Without it, it is not told. Its sentences may quote `households`: how many
    went, or came; `before`: how many lived there before; and `percent`: the first of the second."""
    facts: ClassVar[tuple[str, ...]] = ("households", "before", "percent")

    def __post_init__(self) -> None:
        super().__post_init__()
        if not all(text.strip() for text in (self.name, self.title, self.because)):
            raise ValueError(f"{type(self).__name__}: a shock needs a name, a title and a sentence")
        check_facts(self.name, self.because, ())
        if self.told:
            self.told.check(self.name, self.facts)

    def __str__(self) -> str:
        return f"the shock '{self.name}'"

    @property
    def conditions(self) -> tuple[str, ...]:
        """The conditions that it reads or shifts. It is handed these, and no others."""
        return ()

    def begin(self, clock: Clock, rng: np.random.Generator) -> Any:  # noqa: ANN401
        """What it has to remember, as it is before the first turn, such as the year in which it will come."""
        return None

    @abstractmethod
    def strike(
        self,
        state: Any,  # noqa: ANN401
        measures: Measures,
        conditions: Mapping[str, float],
        clock: Clock,
        rng: np.random.Generator,
    ) -> Iterable[Blow]:
        """What it does in the years since the turn before. Nothing, in most turns."""

    @property
    def weights(self) -> Weights:
        return Weights(f"the exposure to {self}", self.exposure)

    def sentences(self) -> dict[str, str]:
        """Every sentence that may go on a record as a reason, or in the log, by its key."""
        return {self.name: self.because, **(self.told.sentences(self.name) if self.told else {})}


# ---- The context, and how it runs


class Named(Protocol):
    @property
    def name(self) -> str: ...


def refuse_twice(what: str, things: Iterable[Named]) -> None:
    """Refuses a thing that has the name of one before it, and says where that is."""
    first: dict[str, Named] = {}
    for one in things:
        if one.name not in first:
            first[one.name] = one
            continue
        where = spot_of(first[one.name])
        at = f", the first at {where}" if where else ""
        error = ValueError(f"there are two {what} with the name '{one.name}'{at}. Give one of them another")
        refuse(error, spot_of(one))


class Context(Parameters):
    """The times and the world outside, for any land and any people. It is the same for every seed."""

    name: str
    conditions: tuple[Course, ...] = ()
    routes: tuple[Route, ...] = ()
    shocks: tuple[Shock, ...] = ()
    nearby: tuple[float, float] = param(
        guess((0.5, 1.6)),
        "share",
        "what each way in weighs that no route takes, as the weight of a route: the least and the most",
        least=0,
    )
    overseas: tuple[float, float] = param(
        guess((1.2, 2.4)),
        "share",
        "what each place overseas weighs, as `nearby` (the old site's `weight`)",
        least=0,
    )
    trade: str = ""
    """The condition that multiplies all who pass on the roads, as trade grows or fails. It swells the
    traffic, not the roads."""

    def __post_init__(self) -> None:
        super().__post_init__()
        refuse_twice(f"conditions in {self}", self.conditions)
        refuse_twice(f"routes in {self}", self.routes)
        refuse_twice(f"shocks in {self}", self.shocks)
        known = [one.name for one in self.conditions]
        read = [(f"the route '{one.name}'", one, [one.condition]) for one in self.routes if one.condition]
        read += [(str(one), one, list(one.conditions)) for one in self.shocks]
        read += [(str(self), self, [self.trade])] if self.trade else []
        for whose, one, names in read:
            for name in names:
                if name not in known:
                    refuse(LookupError(not_known(f"{whose}: the condition", name, known)), spot_of(one))

    def __str__(self) -> str:
        return f"the context '{self.name}'"


class Times:
    """The context in one run: what was drawn for it, and what has shifted since."""

    def __init__(self, world: World, context: Context) -> None:
        self.context = context
        self._drawn = [
            course.begin(world.clock, world.rng(f"the condition '{course.name}'", "course"))
            for course in context.conditions
        ]
        self._states = [shock.begin(world.clock, world.rng(str(shock), "begin")) for shock in context.shocks]
        self._shifts: list[tuple[int, Shift]] = []

    def conditions(self, year: int) -> dict[str, float]:
        """How the times are in a year, or were."""
        found = {
            course.name: float(course.at(drawn, year))
            for course, drawn in zip(self.context.conditions, self._drawn, strict=True)
        }
        for since, shift in self._shifts:
            if year >= since:
                found[shift.condition] += shift.by * shift.left(year - since)
        return found

    def told(self) -> list[tuple[int, str]]:
        """What a reader is told of the conditions in this run, the earliest first."""
        courses = zip(self.context.conditions, self._drawn, strict=True)
        return sorted(one for course, drawn in courses for one in course.told(drawn))

    def strikes(self, world: World, shock: Shock, measures: Measures) -> list[Blow]:
        """What a shock does this turn."""
        state = self._states[self.context.shocks.index(shock)]
        handed = {name: world.ask.condition(name) for name in shock.conditions}
        return list(shock.strike(state, measures, handed, world.clock, world.rng(str(shock), "strike")))

    def shift(self, whose: Shock, shift: Shift, year: int) -> None:
        """A condition is another from this year on."""
        if shift.condition not in whose.conditions:
            raise LookupError(not_known(f"{whose} shifts the condition", shift.condition, whose.conditions))
        self._shifts.append((year, shift))
