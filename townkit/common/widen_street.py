"""People widen and pave a street that many walk on.

    WIDEN = WidenStreet(because="So many passed that the street was widened and paved")
    Aim(name="paving", project=WIDEN, when=busy_streets(WIDEN), patience=2)

**Who wants what.** Whoever holds the aim wants a street widened when its traffic has passed the next
threshold of `busy`. **Among which options.** The streets that are busier than their grade, the busiest
first. **How.** The street gets the next grade, or more, from this year on. A grade never goes down.

This is the old generator's `traffic`. A grade is drawn as wide as `widths` says, by the viewers too.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, ClassVar

from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.people import Group
from townkit.kernel.store import stands_in
from townkit.kernel.views import View
from townkit.model.actors import ActorSorts
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.projects import Case, Chosen, Column, Options, Project

from .kinds import GradeChange, Road
from .walking import ON_FOOT, Walking

WIDTHS = (2.6, 4.4, 6.2, 8.0)
"""Metres, for each grade from 0, where nothing else is said: those of the old generator."""


@dataclass(frozen=True, eq=False)
class Widening:
    """A street, and the grade it would have."""

    street: int
    grade: int


def grade_of(road: Road, year: int | None = None) -> int:
    """Its grade now, or in a year. 0 if it was never given one."""
    grades = [one.grade for one in road.grade if year is None or one.since <= year]
    return grades[-1] if grades else 0


class WidenStreet(Project[Widening]):
    """A street is widened and paved, by as many grades as its traffic has passed thresholds."""

    seldom_set: ClassVar[tuple[str, ...]] = ("busy", "widths", "takes")

    name: str = "widen_street"
    own: ClassVar[tuple[Column, ...]] = (
        Column("passers", 1.0, "how many pass on the street, as `Walking.traffic` counts them", "Passers-by"),
    )

    busy: tuple[float, ...] = param(
        guess((5.0, 14.0, 30.0)), "passers", "the traffic above which a street has grade 1, 2, and so on"
    )
    widths: tuple[float, ...] = param(
        guess(WIDTHS), "m", "how wide a street of each grade is, from grade 0, a lane", least=0
    )
    walking: Walking = ON_FOOT
    takes: float = param(guess(0.5), "years", "to widen and pave a street", least=0)

    def __post_init__(self) -> None:
        super().__post_init__()
        if len(self.widths) != len(self.busy) + 1:
            raise ValueError(
                f"{self}: {len(self.busy)} thresholds in `busy` give {len(self.busy) + 1} grades, and "
                f"`widths` has {len(self.widths)}"
            )
        if list(self.busy) != sorted(self.busy):
            raise ValueError(f"{self}: the thresholds of `busy` go from the least to the most")

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.walking.traffic,)

    def due(self, ask: Ask, flow: Mapping[int, float]) -> list[tuple[Road, float, int]]:
        """The streets that are busier than their grade, with their traffic and the grade it calls for. One
        that was made this turn has no traffic yet."""
        found: list[tuple[Road, float, int]] = []
        for road in ask.standing(Road):
            if road.id not in flow:
                continue
            grade = sum(flow[road.id] > threshold for threshold in self.busy)
            if grade > grade_of(road):
                found.append((road, flow[road.id], grade))
        return found

    def options(self, case: Case) -> Options[Widening]:
        due = self.due(case.ask, case.outlook.view(self.walking.traffic).flow)
        widenings = [Widening(road.id, grade) for road, _, grade in due]
        return Options(widenings, own={"passers": [flow for _, flow, _ in due]})

    def years(self, option: Widening) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Widening]) -> None:
        road = tx.ask.find(Road, chosen.option.street)
        if not stands_in(road, tx.ask.year):
            tx.give_up("the street is no more")
        if grade_of(road) >= chosen.option.grade:
            tx.give_up("the street is as wide already")
        tx.change(road).grade = [*road.grade, GradeChange(tx.ask.year, chosen.option.grade)]


class BusyStreets(Cause):
    """Streets are busier than their grade. Each is widened by itself, by those who live along it, so they
    do not wait for one another."""

    widen: WidenStreet

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        due = self.widen.due(eyes.ask, eyes.outlook.view(self.widen.walking.traffic).flow)
        return Lack(1 if due else 0, times=max(1, len(due)))

    def __str__(self) -> str:
        return "a street is busier than its grade"


def busy_streets(widen: WidenStreet) -> BusyStreets:
    """A cause for an aim with `WidenStreet`: a street has passed the next threshold of its traffic."""
    return BusyStreets(widen=widen)


def street_widths(sorts: ActorSorts) -> tuple[float, ...]:
    """How wide a street of each grade is, as the first `WidenStreet` of these people says."""
    for _, _, project in sorts.stages():
        if isinstance(project, WidenStreet):
            return tuple(project.widths)
    return WIDTHS
