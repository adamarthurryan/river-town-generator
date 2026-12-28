"""`explain`: why something stands where it does: its life, who made it, and the choice behind it.

The saved file has no scores, and nor does a run. So the town is grown again, which gives the same one, and
`Choices` looks on. Of each choice it keeps three lines of the table: what was taken, the next best, and the
average, which is less than a megabyte. The whole tables of a large town would be over a hundred. And to keep
only the one that is asked for, one would have to know beforehand which it is, and so to grow the town twice.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
from shapely import Point

from townkit.common.households import Household, home_of
from townkit.common.kinds import Building, Compound, Heart, Landmark, Plot, Road
from townkit.ground.maps import Numbers, Place
from townkit.kernel.change import Act
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason, Sentences
from townkit.kernel.records import Record
from townkit.kernel.store import Entry
from townkit.kernel.world import World
from townkit.model.pursue import Attempt, Best, Table, Watcher

from .growing import WrongAskError, aim_of, grow, number, why_nothing, year_in
from .scenario import Scenario, put_together

ALMOST = 0.8
"""A lead that is as large as this share of the strongest nearly decided too, and is told (review R3.a)."""
ON_A_ROAD, AT_THE_HEART, NEARBY = 6, 10, 60
"""Metres from the place that is asked for: to a road, to the heart, and to what is named otherwise."""


# ---- What is noted while the town grows


@dataclass(frozen=True, eq=False)
class Choice:
    """One choice that was carried out, with what it was weighed against."""

    reason: Reason
    """The very object that its act has as `why`, so the act is found by it."""
    who: Group
    aim: str
    cause: str
    """Why it was wanted, in words."""
    among: int
    names: tuple[str, ...]
    """The fields and the project's own numbers, and all below in the same order."""
    weights: Numbers
    leads: Numbers
    taken: Numbers
    average: Numbers
    next_best: Numbers | None
    where_next: Place | None
    sentence: str
    """Why it was given this sentence and no other."""
    gave_up: tuple[str, ...]
    """Why better ones could not be done, the best first."""


class Choices(Watcher):
    """Keeps every choice in short."""

    def __init__(self) -> None:
        self.done: dict[int, Choice] = {}
        """By the `id()` of the reason, which each choice has for itself."""
        self.failed: dict[int, str] = {}
        """What happened when somebody last found nothing, by his id in the world."""
        self._gave_up: list[str] = []

    def tried(self, attempt: Attempt) -> None:
        if attempt.given_up is not None:
            self._gave_up.append(attempt.given_up)
            return
        gave_up = tuple(self._gave_up)
        self._gave_up = []
        if attempt.best is None or attempt.reason is None:
            year = attempt.table.case.ask.year
            text = f"In {year} nothing was found for `{aim_of(attempt.want)}`: {why_nothing(attempt)}"
            self.failed[attempt.who.id] = text
            return
        self.done[id(attempt.reason)] = in_short(attempt, attempt.best, attempt.reason, gave_up)


def in_short(attempt: Attempt, best: Best, reason: Reason, gave_up: tuple[str, ...]) -> Choice:
    scores = best.scores
    others = scores.total.copy()
    others[best.place] = -np.inf
    second = int(np.argmax(others)) if len(others) > 1 else None
    places = attempt.table.options.places
    where: Place | None = None
    if second is not None and places is not None:
        east, south = places.middles[best.rows[second]].tolist()
        where = east, south
    return Choice(
        reason=reason,
        who=attempt.who,
        aim=aim_of(attempt.want),
        cause=str(attempt.want.aim.when),
        among=len(scores.total),
        names=scores.names,
        weights=scores.weights,
        leads=scores.leads[best.place].copy(),
        taken=scores.values[best.place].copy(),
        average=scores.values.mean(axis=0),
        next_best=None if second is None else scores.values[second].copy(),
        where_next=where,
        sentence=why_this_sentence(attempt.table, best),
        gave_up=gave_up,
    )


def why_this_sentence(table: Table[Any], best: Best) -> str:
    leading = best.scores.leading(best.place)
    general = "So it has the general sentence, `because`."
    if not leading:
        return f"Nothing set it apart from the others. {general}"
    name, lead = leading[0]
    column = table.names.index(name)
    value = number(best.scores.values[best.place, column])
    low, high = table.runs[column]
    first = f"`{name}` set it apart most, with a lead of {number(lead)}"
    run = f"the better part of its run, which is from {low:g} to {high:g}"
    if name not in table.project.because_of:
        text = f"{first}. `because_of` has no sentence for that. {general}"
    elif table.what_decided(best) is None:
        text = f"{first}. But {value} is not in {run}, so its sentence would not be true. {general}"
    else:
        text = f"{first}, and {value} is in {run}. So it has the sentence of `{name}`."
    if close := [f"`{other}` ({number(much)})" for other, much in leading[1:] if much >= ALMOST * lead]:
        text += f" Nearly as strong: {', '.join(close)}."
    return text


# ---- The command


def explain(
    scenario: Scenario,
    seed: int,
    *,
    at: Place | None = None,
    entry_id: int | None = None,
    year: int | None = None,
) -> str:
    """What stands at a place, or has an id, in that year."""
    choices = Choices()
    run = grow(scenario, seed, year_in(scenario, year), choices)
    world = run.world
    one = found_at(world, at) if at else found_by_id(world, entry_id)
    parts = put_together(scenario)
    telling = Telling(world, parts.words(), choices, parts.culture.name)
    return "\n".join([f"{scenario.name}, seed {seed}, as it is in {world.year}.", *telling.about(one)])


def found_by_id(world: World, entry_id: int | None) -> Entry:
    everything = {one.id: one for kind in (Record, Group) for one in world.ask.ever(kind)}
    if entry_id not in everything:
        raise WrongAskError(
            f"nothing has the id {entry_id} by {world.year}: they run from 0 to {max(everything)}. "
            "`look --close` shows those of the plots"
        )
    return everything[entry_id]


def found_at(world: World, at: Place) -> Entry:
    """What has the place inside its outline, or else the heart or a road close by."""
    place = Point(at)
    for kind, metres in ((Plot, 0), (Compound, 0), (Landmark, 0), (Heart, AT_THE_HEART), (Road, ON_A_ROAD)):
        there = world.ask.near(kind, place, metres)
        if there:
            return nearest_first(there, place)[0]
    near = nearest_first(world.ask.near(Record, place, NEARBY), place)
    names = ", ".join(f"{one!r} at {one.geom.distance(place):.0f} m" for one in near[:5])
    raise WrongAskError(
        f"nothing stands at {at[0]:g},{at[1]:g} in {world.year}. "
        + (f"Near it: {names}" if near else f"Nor is there anything within {NEARBY} m")
        + ". Places are metres to the east and to the south, as along the edges of a picture of `look`"
    )


def nearest_first(things: Sequence[Record[Any]], place: Point) -> list[Record[Any]]:
    metres = {one.id: one.geom.distance(place) for one in things}
    return sorted(things, key=lambda one: metres[one.id])


@dataclass(frozen=True)
class Telling:
    """Puts it into words."""

    world: World
    words: Sentences
    choices: Choices
    culture: str

    def about(self, one: Entry) -> list[str]:
        ask = self.world.ask
        if isinstance(one, Building):
            one = ask.find(Record, one.plot)
        if isinstance(one, Group):
            return self.about_people(one)
        middle = one.geom.representative_point()
        lines = [f"\n{self.what(one)}. It is at {middle.x:.0f},{middle.y:.0f}{self.size_of(one)}."]
        if isinstance(one, Plot):
            houses = [house for house in ask.ever(Building) if house.plot == one.id]
            lines += [f"- {self.what(house)}. Of {house.material}." for house in houses]
            lines += [
                f"- {self.who(household)}"
                for household in ask.standing(Household)
                if home_of(ask, household) is one
            ]
        # A plot that was left is chosen again. Of a road, others only say that they go by it.
        acts = [act for act in self.world.history.of(one.id) if one.id in act.added or isinstance(one, Plot)]
        found = [(act, choice) for act in acts if (choice := self.choices.done.get(id(act.why)))]
        for act, choice in found:
            lines += self.about_choice(act, choice)
        if not found:
            lines.append(f"\nNobody weighed options for this: {one.by.name} made it.")
        return lines

    def about_people(self, one: Group) -> list[str]:
        lines = [f"\n{self.who(one)}"]
        if isinstance(one, Household):
            home = home_of(self.world.ask, one)
            if home:
                return [*lines, *self.about(home)]
            lines.append(f"It has no home. {self.choices.failed.get(one.id, 'Nobody has looked yet')}.")
        return lines

    # ---- One thing, or one household

    def what(self, one: Record[Any]) -> str:
        """Its life in a line."""
        text = f"{one.kind.capitalize()} {one.id}, {self.years(one)}, made by {one.by.name}: "
        text += f'"{self.words(one.cause)}"'
        if one.why:
            text += f'. It ended: "{self.words(one.why)}"'
        if one.replaces:
            text += f". It took the place of {', '.join(map(str, one.replaces))}"
        return text

    def who(self, one: Group) -> str:
        text = f'{self.name(one)} (id {one.id}), {self.years(one)}. Came because: "{self.words(one.cause)}"'
        if isinstance(one, Household):
            text += f". {one.craft.title if one.craft else 'No craft'}, means {number(one.means)}"
            text += " (0 is the poorest, 1 the richest)"
        return f"{text}."

    def name(self, one: Group) -> str:
        return one.name.removeprefix(f"{self.culture}.")

    def years(self, one: Entry) -> str:
        return f"since {one.start}" if one.end is None else f"{one.start} to {one.end}"

    def size_of(self, one: Record[Any]) -> str:
        if isinstance(one, Plot):
            return f", {one.frame.width:.0f} m wide, {one.geom.area:.0f} m2, on road {one.road}"
        return f", {one.geom.length:.0f} m long" if isinstance(one, Road) else ""

    # ---- One choice

    def about_choice(self, act: Act, choice: Choice) -> list[str]:
        options = "the only option" if choice.among == 1 else f"the best of {choice.among} options"
        lines = [
            f"\nThe choice of {act.year}: {self.name(choice.who)} wanted `{choice.aim}`, since "
            f"{choice.cause}, and took {options}.",
            *self.table(choice),
            choice.sentence,
        ]
        if choice.where_next:
            lines.append(f"The next best was at {choice.where_next[0]:.0f},{choice.where_next[1]:.0f}.")
        if choice.gave_up:
            lines.append(f"What scored more could not be done: {'; '.join(choice.gave_up)}.")
        return lines

    def table(self, choice: Choice) -> list[str]:
        """A line for each field, the strongest lead first, and one for the score."""
        columns = [choice.weights, choice.taken, choice.next_best, choice.average, choice.leads]
        rows = [["", "weight", "here", "next best", "average", "lead"]]
        for place in np.argsort(-choice.leads, kind="stable").tolist():
            numbers = ["-" if column is None else number(float(column[place])) for column in columns]
            rows.append([choice.names[place], *numbers])
        here, following, average = (
            "-" if values is None else number(float(values @ choice.weights))
            for values in (choice.taken, choice.next_best, choice.average)
        )
        rows.append(["score", "", here, following, average, number(float(choice.leads.sum()))])
        lines = [f"  {row[0]:<14}" + "".join(f"{text:>11}" for text in row[1:]) for row in rows]
        meaning = "  The score is the sum of weight x value. A lead is weight x (here - average)."
        return [*lines, meaning] if choice.names else []
