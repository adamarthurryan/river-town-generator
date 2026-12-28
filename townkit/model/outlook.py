"""The outlook: the town as people find it when they begin to choose, and how they score places by it.

    world.advance()
    ...                                               # nature and the times change what is so
    outlook = Outlook(world, fields.used_by(needs))   # then people look round, once for all
    scores = outlook.score(needs, places)
    best = int(np.argmax(scores.total))
    scores.leading(best)                              # [("water", 1.31), ("steepness", 0.2)]

**Once in a turn.** What the fields read is worked out when the outlook is taken, and held. So all who choose
in a turn see the same, whoever asks first and whatever was built meanwhile. It is the same inside an act, and
after one that was undone. Each turn needs a new outlook, and an old one is refused.

**A project that reads a map itself**, and not through a field, names its view when the outlook is taken, and
asks the outlook for it:

    outlook = Outlook(world, fields, also=(ON_FOOT.ways_to(TRADE),))
    ways = outlook.view(ON_FOOT.ways_to(TRADE))

`ask.view` refuses such a view, for it would work out another town than the one that all others see.

A field that is `live` sees what stands at the moment it is asked. Inside an act that is what the act has done
so far. What ground is free is no field: ask the world.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from functools import cached_property
from typing import Any

import numpy as np

from townkit.ground.field import Places, Sight
from townkit.ground.ground import Ground
from townkit.ground.maps import Numbers
from townkit.kernel.people import Group
from townkit.kernel.records import Record
from townkit.kernel.views import View, parts_of
from townkit.kernel.world import World

from .fields import Fields, Weights


@dataclass(frozen=True, eq=False)
class Scores:
    """How good each of many options is, and what each field did for that. Tables are [option, field]."""

    names: tuple[str, ...]
    """The fields, in the order of the columns."""
    weights: Numbers
    values: Numbers
    """What the fields gave."""

    @cached_property
    def shares(self) -> Numbers:
        """What each field adds to the score, or takes from it: the weight times the value."""
        return self.values * self.weights

    @cached_property
    def total(self) -> Numbers:
        """The score of each option: the sum of its shares."""
        return self.shares.sum(axis=1)

    @cached_property
    def leads(self) -> Numbers:
        """How much better each field makes an option than it makes the average option.

        This is what a choice can turn on. A field that is equally bad everywhere, or equally good, leads
        nowhere. One with a weight below 0 leads where there is little of it. The leads of an option add up to
        its score less the average score.
        """
        return self.shares - self.shares.mean(axis=0) if len(self.shares) else self.shares

    def leading(self, option: int) -> list[tuple[str, float]]:
        """The fields that speak for an option, with their lead, the strongest first.

        It says "better than most here", which is not yet "good": for that look at the value. It is empty if
        nothing sets the option apart, as when there is only one.
        """
        leads = self.leads[option]
        order = np.argsort(-leads, kind="stable")
        return [(self.names[one], float(leads[one])) for one in order if leads[one] > SAME]


SAME = 1e-9
"""A lead as small as this is only the rounding of an average."""


class Held:
    """The answers of views, as they were when the outlook was taken."""

    def __init__(self, answers: Mapping[View[Any], Any]) -> None:
        self._answers = answers

    def view[Answer](self, view: View[Answer]) -> Answer:
        return self._answers[view]


class Outlook:
    """Take one after nature and the times have done their part, and before anybody chooses."""

    def __init__(self, world: World, fields: Fields, also: Iterable[View[Any]] = ()) -> None:
        """This works out all that the fields read and that has changed since it was last asked for.

        `also` are the views that somebody will ask this outlook for, with `outlook.view`.
        """
        if world.in_act:
            raise RuntimeError("people cannot look round while an act is open: it may still be undone")
        self.year = world.year
        self.fields = fields
        self._ask = world.ask
        self._ground = world.ask.ground(Ground)
        self._also = tuple(also)
        by_fields = {one: str(field) for field in fields if not field.live for one in field.reads}
        by_name = dict.fromkeys(self._also, "whoever takes this outlook")
        self._held = Held({one: self._found(whose, one) for one, whose in (by_name | by_fields).items()})

    def _found(self, whose: str, view: View[Any]) -> object:
        answer = self._ask.view(view, now=True)
        if holds_records(answer):
            raise TypeError(
                f"{whose} reads {view!r}, which answers with records. They would change during the turn: "
                "let the view answer with numbers, or make the field live"
            )
        return answer

    def view[Answer](self, view: View[Answer]) -> Answer:
        """The answer of a view as it was when people looked round. It must have been named in `also`.

        That a field reads it is not enough, or it would be there for one people and not for the next.
        """
        self._check_year()
        if view not in self._also:
            raise LookupError(f"{view!r} is not held by this outlook: name it in `also` when it is taken")
        return self._held.view(view)

    def _check_year(self) -> None:
        if self._ask.year != self.year:
            raise RuntimeError(
                f"this is the outlook of {self.year}, and it is {self._ask.year}: take a new one"
            )

    def read(self, name: str, places: Places, *, whose: str = "the outlook") -> Numbers:
        """The number that one field gives each place. `whose` is for a refusal."""
        self._check_year()
        field = self.fields.find(name, whose)
        if field.live:
            sight = Sight(field, self._ask.ground(Ground), self._ask)
        else:
            sight = Sight(field, self._ground, self._held)
        values = np.asarray(field.at(sight, places), float)
        if values.shape != (len(places),):
            raise ValueError(f"{field} gave numbers of the shape {values.shape} for {len(places)} places")
        if not np.isfinite(values).all():
            first = int(np.argmin(np.isfinite(values)))
            raise ValueError(f"{field} gave {values[first]} at {tuple(places.middles[first].tolist())}")
        return values

    def score(self, weights: Weights, places: Places) -> Scores:
        """How good each place is for somebody."""
        names = tuple(weights.numbers)
        values = np.empty((len(places), len(names)))
        for column, name in enumerate(names):
            values[:, column] = self.read(name, places, whose=weights.whose)
        return Scores(names, np.array([weights.numbers[name] for name in names], float), values)

    def map_of(self, name: str, *, every: int = 1) -> Numbers:
        """A field over the whole map, at one cell in so many each way: for a picture, and for the viewer."""
        rows = len(range(every // 2, self._ground.rows, every))
        return self.read(name, Places.over(self._ground, every)).reshape(rows, -1)


def holds_records(answer: object) -> bool:
    """Whether a record or a group is in an answer. It looks in tuples and dataclasses, as `protect` does."""
    return isinstance(answer, Record | Group) or any(map(holds_records, parts_of(answer)))
