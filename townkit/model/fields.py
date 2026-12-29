"""Which fields there are, how much somebody cares for each, and fields that are given off by things.

    fields = Fields([*fields_of_every_town(), *site.own_fields()])
    needs = Weights("the craft 'tanner'", {"water": 2.4, "flow.below": 1.2, "steepness": -9.0})
    check_contracts([site.contract, *fields.contracts(needs)])

What a field is, is in `townkit.ground.field`. How places are scored is in `outlook.py`.
"""

from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass
from functools import cached_property
from types import MappingProxyType
from typing import Any

import numpy as np

from townkit.ground.field import Field, Places, Sight, fading
from townkit.ground.maps import Numbers
from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Contract
from townkit.kernel.names import not_known
from townkit.kernel.params import Marked, Parameters, fits, guess, param
from townkit.kernel.records import Record
from townkit.kernel.refusals import called_from, refuse
from townkit.kernel.views import View


class Weights:
    """How much somebody cares for each field. Below 0, they keep away from it."""

    def __init__(self, whose: str, weights: Mapping[str, float]) -> None:
        self.whose = whose
        """Whose they are, as a refusal names it: "the craft 'tanner'"."""
        given: dict[str, object] = dict(weights)
        marks = {name: one if isinstance(one, Marked) else Marked(one) for name, one in given.items()}
        numbers: dict[str, float] = {}
        for name, mark in marks.items():
            value: Any = mark.value
            if not fits(value, float) or not np.isfinite(value):
                error = TypeError(
                    f"{whose}: the weight of the field '{name}' must be a number, not {value!r}"
                )
                refuse(error, called_from())
                value = 0
            numbers[name] = float(value)
        self.marks: Mapping[str, Marked] = MappingProxyType(marks)
        """Each number with its origin: a guess, or a source."""
        self.numbers: Mapping[str, float] = MappingProxyType(numbers)


class Fields:
    """All fields that can be weighed, by name. Two of one name are refused."""

    def __init__(self, fields: Iterable[Field]) -> None:
        self._by_name: dict[str, Field] = {}
        for field in fields:
            if field.name in self._by_name:
                raise ValueError(
                    f"there are two fields with the name '{field.name}'. To set another, change it"
                )
            self._by_name[field.name] = field

    def __iter__(self) -> Iterator[Field]:
        return iter(self._by_name.values())

    def find(self, name: str, whose: str) -> Field:
        """The field of this name. `whose` weights name it is said in the refusal."""
        if name not in self._by_name:
            raise LookupError(not_known(f"{whose}: the field", name, self._by_name))
        return self._by_name[name]

    def changed(self, field: Field) -> "Fields":
        """The same, with this one in place of the one that has its name: `Steepness(free=0.1)`."""
        self.find(field.name, "a change")
        return Fields(field if one.name == field.name else one for one in self)

    def used_by(self, *weights: Weights) -> "Fields":
        """Only the fields that these weights name. Whatever is not used need not be worked out each turn."""
        used = {name: self.find(name, one.whose) for one in weights for name in one.numbers}
        return Fields(used.values())

    def contracts(self, weights: Weights) -> list[Contract]:
        """What the fields that somebody weighs require, for `check_contracts`."""
        fields = [self.find(name, weights.whose) for name in weights.numbers]
        return [Contract(f"{field}, for {weights.whose}", requires=field.requires) for field in fields]


# ---- Fields that things give off


class Emits(Parameters):
    """How much of something a thing gives off."""

    strength: float = param(guess(1.0), "share", "how much there is on the spot", least=0)
    reach: float = param(guess(60.0), "m", "how far off about a third of it is left", least=1)


@dataclass(frozen=True, eq=False)
class Emitter[Kind: Record[Any]]:
    """The things that give something off: all that stand of a kind, or those for which `which` says yes."""

    kind: type[Kind]
    emits: Emits
    which: Callable[[Kind], bool] | None = None

    def sources(self, ask: Ask) -> list[tuple[float, float, float, float]]:
        """East, south, strength and reach of each. It is taken to be at the middle of its shape."""
        things = [thing for thing in ask.standing(self.kind) if self.which is None or self.which(thing)]
        middles = [thing.geom.centroid for thing in things]
        return [(middle.x, middle.y, self.emits.strength, self.emits.reach) for middle in middles]


class Emitted(Field):
    """What things give off, such as smoke. It fades with the distance in a straight line, and all add up."""

    emitters: tuple[Emitter[Any], ...]

    @cached_property
    def sources(self) -> View[Numbers]:
        """A line for each source."""

        def work_out(ask: Ask) -> Numbers:
            found = [source for emitter in self.emitters for source in emitter.sources(ask)]
            return np.array(found, float).reshape(-1, 4)

        kinds = [emitter.kind for emitter in self.emitters]
        return View(f"the sources of '{self.name}'", work_out, depends=kinds)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.sources,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        total = np.zeros(len(places))
        # One source at a time, so that a whole map needs no table of all places by all sources.
        for east, south, strength, reach in sight.view(self.sources):
            metres = np.hypot(places.middles[:, 0] - east, places.middles[:, 1] - south)
            total += strength * fading(metres, reach)
        return total
