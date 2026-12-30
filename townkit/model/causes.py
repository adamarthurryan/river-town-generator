"""What makes people want something: a lack in the town, a call of the times, or both.

    above("threat", guess(0.5)) & at_least(households, 90) & none_stands(Wall)

A cause looks at the world as people see it, and says how much is lacking. **0 is nothing, and 1 is one whole
lack**: all that it takes to be a want. 2 is twice that, such as a threat twice as high as what calls for a
wall. A cause may give less than 1, such as a few households without a church, and that is waited for longer.
A cause is asked anew each turn and remembers nothing, so a want lasts as long as its cause.

A pack can bring a cause of its own: a class that builds on `Condition`, or on `Cause` if it is about members.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, NamedTuple

from townkit.kernel.ask import Ask
from townkit.kernel.params import Parameters, param
from townkit.kernel.people import Group
from townkit.kernel.records import Record
from townkit.kernel.views import View

from .fields import Weights
from .outlook import Outlook
from .works import Works, finished, unfinished


class Origin(StrEnum):
    """Where a want comes from."""

    TOWN = "the town"
    TIMES = "the times"
    GIVEN = "given"
    """A pack gives a date for it, since its cause is not known or is history's."""


@dataclass(frozen=True, eq=False)
class Eyes:
    """All that people are handed when they ask themselves what they want.

    They are not handed the world, so they cannot change anything here, nor draw, nor see how a run will end.
    """

    ask: Ask
    """What stands, who is there, and how the times are, as it is now."""
    outlook: Outlook
    """The maps over the town, as they were when people looked round this turn."""
    years: float = 1.0
    """How long people have had since they last looked round: the years of this turn. For what each of many
    does at a rate of his own, such as building in a yard."""


class Lack(NamedTuple):
    """How much is lacking, and which members lack it."""

    size: float
    members: tuple[Group, ...] = ()
    """Empty if it is no matter of single members."""
    times: int = 1
    """Without members: how many things are lacking, each to be done by itself, such as ways to be worn. It is
    for those who do not wait for one another. Who builds has one crew, and so one thing to do at a time."""


class Cause(Parameters, ABC):
    """The base of all causes."""

    @property
    def origin(self) -> Origin:
        return Origin.TOWN

    @property
    def conditions(self) -> tuple[str, ...]:
        """The conditions of the times that it reads."""
        return ()

    @property
    def weighs(self) -> tuple[Weights, ...]:
        """What fields it weighs places by, if it does, as a project does: so they are worked out."""
        return ()

    @abstractmethod
    def look(self, eyes: Eyes, actor: Group) -> Lack:
        """How much this actor lacks now."""

    @abstractmethod
    def __str__(self) -> str:
        """The cause in words, for whoever reads a pack or a run."""


class Condition(Cause):
    """A cause that holds for an actor as a whole. Several are joined with `&`."""

    @abstractmethod
    def size(self, eyes: Eyes, actor: Group) -> float:
        """0 if it does not hold, and 1 or more if it does."""

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        return Lack(self.size(eyes, actor))

    def __and__(self, other: "Condition") -> "Condition":
        return Both(first=self, second=other)


class Both(Condition):
    """Two conditions that must both hold. Together they call as loudly as the weaker one."""

    first: Condition
    second: Condition

    @property
    def origin(self) -> Origin:
        return Origin.TIMES if Origin.TIMES in (self.first.origin, self.second.origin) else Origin.TOWN

    @property
    def conditions(self) -> tuple[str, ...]:
        return self.first.conditions + self.second.conditions

    @property
    def weighs(self) -> tuple[Weights, ...]:
        return self.first.weighs + self.second.weighs

    def size(self, eyes: Eyes, actor: Group) -> float:
        return min(self.first.size(eyes, actor), self.second.size(eyes, actor))

    def __str__(self) -> str:
        return f"{self.first}, and {self.second}"


class Above(Condition):
    """A condition of the times is higher than a limit. Twice the limit is twice the lack."""

    name: str
    limit: float = param(1.0, "as the condition", "what it must be above to call for something", least=1e-6)

    @property
    def origin(self) -> Origin:
        return Origin.TIMES

    @property
    def conditions(self) -> tuple[str, ...]:
        return (self.name,)

    def size(self, eyes: Eyes, actor: Group) -> float:
        value = eyes.ask.condition(self.name)
        return value / self.limit if value > self.limit else 0

    def __str__(self) -> str:
        return f"{self.name} is above {self.limit}"


class Below(Condition):
    """A condition of the times is lower than a limit, such as what a wall is worth once there are cannon."""

    name: str
    limit: float = param(1.0, "as the condition", "what it must be below to call for something")

    @property
    def origin(self) -> Origin:
        return Origin.TIMES

    @property
    def conditions(self) -> tuple[str, ...]:
        return (self.name,)

    def size(self, eyes: Eyes, actor: Group) -> float:
        return 1 if eyes.ask.condition(self.name) < self.limit else 0

    def __str__(self) -> str:
        return f"{self.name} is below {self.limit}"


class AtLeast(Condition):
    """A measure of the town is a limit or more. Twice the limit is twice the lack."""

    measure: View[Any]
    limit: float = param(1.0, "as the measure", "what it must be at least to call for something", least=1e-6)

    def size(self, eyes: Eyes, actor: Group) -> float:
        value = float(eyes.ask.view(self.measure))
        return value / self.limit if value >= self.limit else 0

    def __str__(self) -> str:
        return f"{self.measure.name} is at least {self.limit}"


class NoneStands(Condition):
    """There is nothing of a kind in the town. Without this, who has a wall goes on wanting one.

    What is only half built does not count, so its builders want it still, and go on.
    """

    kind: type[Record[Any]]

    def size(self, eyes: Eyes, actor: Group) -> float:
        return 0 if finished(eyes.ask, self.kind) else 1

    def __str__(self) -> str:
        return f"no {self.kind.kind} stands"


class Stands(Condition):
    """Something of a kind stands in the town, and is finished, such as a wall that may be taken down."""

    kind: type[Record[Any]]

    def size(self, eyes: Eyes, actor: Group) -> float:
        return 1 if finished(eyes.ask, self.kind) else 0

    def __str__(self) -> str:
        return f"a {self.kind.kind} stands"


def whole_since(ask: Ask, things: list[Record[Any]]) -> int | None:
    """The year in which the first of these things was whole: when the works that built it was finished, or
    its start if no works built it. None if there are none."""
    done = {part: works.end for works in ask.ever(Works) if works.finished for part in works.parts}
    years = [done.get(thing.id) or thing.start for thing in things]
    return min(years) if years else None


class StoodFor(Condition):
    """Something of a kind has stood whole for so many years or more, such as a wall that others could
    hold (the old `walled_for`)."""

    kind: type[Record[Any]]
    years: float = param(0.0, "years", "how long it has stood, since it was finished", least=0)

    def size(self, eyes: Eyes, actor: Group) -> float:
        since = whole_since(eyes.ask, finished(eyes.ask, self.kind))
        return 1 if since is not None and eyes.ask.year - since >= self.years else 0

    def __str__(self) -> str:
        return f"a {self.kind.kind} has stood for {self.years:g} years"


def ended_whole(ask: Ask, kind: type[Record[Any]]) -> list[Record[Any]]:
    """What of a kind stood whole once, and is gone. What was only half built does not count."""
    left_out = ask.view(unfinished)
    return [thing for thing in ask.ever(kind) if thing.end is not None and thing.id not in left_out]


class GoneFor(Condition):
    """Something of a kind stood whole once, and none has stood for so many years or more, such as a wall that
    was torn down (the old `unwalled_for`). What is half built again does not count, so it holds while they
    build."""

    kind: type[Record[Any]]
    years: float = param(0.0, "years", "since the last of them ended", least=0)

    def size(self, eyes: Eyes, actor: Group) -> float:
        ask = eyes.ask
        gone = ended_whole(ask, self.kind)
        if not gone or finished(ask, self.kind):
            return 0
        last = max(thing.end for thing in gone if thing.end is not None)
        return 1 if ask.year - last >= self.years else 0

    def __str__(self) -> str:
        return f"no {self.kind.kind} has stood for {self.years:g} years"


class NeverGone(Condition):
    """Nothing of a kind that stood whole has ended: what is done once is not done again by the same want,
    such as a first wall."""

    kind: type[Record[Any]]

    def size(self, eyes: Eyes, actor: Group) -> float:
        return 0 if ended_whole(eyes.ask, self.kind) else 1

    def __str__(self) -> str:
        return f"no {self.kind.kind} has ever been lost"


def above(name: str, limit: float) -> Condition:
    """A cause for an aim: the condition of the times with this name is above the limit. Several are joined
    with `&`."""
    return Above(name=name, limit=limit)


def at_least(measure: View[Any], limit: float) -> Condition:
    """A cause for an aim: a measure of the town, such as `households`, is at the limit or above it."""
    return AtLeast(measure=measure, limit=limit)


def none_stands(kind: type[Record[Any]]) -> Condition:
    return NoneStands(kind=kind)


def below(name: str, limit: float) -> Condition:
    """A cause for an aim: the condition of the times with this name is below the limit."""
    return Below(name=name, limit=limit)


def stands(kind: type[Record[Any]]) -> Condition:
    return Stands(kind=kind)


def stood_for(kind: type[Record[Any]], years: float) -> Condition:
    """A cause for an aim: a finished thing of a kind has stood for so many years or more."""
    return StoodFor(kind=kind, years=years)


def gone_for(kind: type[Record[Any]], years: float) -> Condition:
    """A cause for an aim: a thing of a kind stood once, and none has stood for so many years or more."""
    return GoneFor(kind=kind, years=years)


def never_gone(kind: type[Record[Any]]) -> Condition:
    """A cause for an aim: nothing of a kind that stood whole has ended yet."""
    return NeverGone(kind=kind)
