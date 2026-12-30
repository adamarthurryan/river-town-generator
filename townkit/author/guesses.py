"""`describe --guesses`: every number that a town of one scenario is grown from and that is marked as a guess,
by the line of the pack that made what it is of. What the vocabulary makes by itself is listed last.

A guess is marked with `guess(...)`, where a class declares the number or where a pack sets it.
"""

from collections.abc import Iterator, Mapping
from dataclasses import fields
from pathlib import Path

from townkit.kernel.params import Parameter, Parameters, parameters_of, spot_of
from townkit.kernel.refusals import Spot
from townkit.model.actors import ActorSorts
from townkit.model.fields import Fields, Weights
from townkit.model.projects import Project

from .describe import plain
from .scenario import Parts

OF_THE_VOCABULARY = "Made by the vocabulary, and not by a pack"
PACKS = Path(__file__).parents[2] / "packs"

type Guess = tuple[Spot | None, str]
"""Where what it is of was made, if in a pack, and the line that tells of it."""


def guesses_in(parts: Parts) -> str:
    scenario = spot_of(parts.scenario)
    ours = (PACKS, *([Path(scenario.file)] if scenario else []))
    found: dict[Spot | None, list[str]] = {}
    every = (parts.scenario, parts.culture, parts.sorts, parts.wear, parts.fields)
    for where, line in dict.fromkeys(walk(every, ours, None, set())):
        found.setdefault(where, []).append(line)
    order = sorted(
        found, key=lambda where: (where is None, where.file if where else "", where.line if where else 0)
    )
    count = sum(map(len, found.values()))
    lines = [
        f"{count} numbers that {parts.scenario} is grown from are guesses. Some are as their class has them."
    ]
    for where in order:
        lines += ["", str(where) if where else OF_THE_VOCABULARY, *found[where]]
    return "\n".join(lines)


def walk(thing: object, ours: tuple[Path, ...], where: Spot | None, seen: set[int]) -> Iterator[Guess]:
    """Through all that is given to a class, and what is in its tuples and mappings, once each."""
    if id(thing) in seen or isinstance(thing, str | int | float | bool | None):
        return
    seen.add(id(thing))
    if isinstance(thing, Parameters):
        where = made_in(thing, ours) or where
        yield from ((where, about(type(thing).__name__, one)) for one in parameters_of(thing) if one.guess)
        for one in fields(thing):
            given = getattr(thing, one.name)
            # A default object is the vocabulary's, whoever made the object it is in.
            yield from walk(given, ours, None if given is one.default else where, seen)
        if isinstance(thing, Project):
            # What `needs` and `only_where` hold is marked in them, and kept with the weights.
            yield from walk(thing.weights, ours, where, seen)
            for name, mark in thing.least_values.marks.items():
                if mark.guess:
                    yield where, f"- {thing}: only where '{name}' is {plain(mark.value)} or more"
    elif isinstance(thing, Weights):
        for name, mark in thing.marks.items():
            if mark.guess:
                yield where, f"- {thing.whose}: the weight of '{name}' = {plain(mark.value)}"
    elif isinstance(thing, Mapping):
        mapping: Mapping[object, object] = thing
        for one in mapping.values():
            yield from walk(one, ours, where, seen)
    elif isinstance(thing, tuple | list | ActorSorts | Fields):
        for one in thing:
            yield from walk(one, ours, where, seen)


def made_in(thing: Parameters, ours: tuple[Path, ...]) -> Spot | None:
    """The line of a pack, or of the scenario's own file, on which it was made."""
    spot = spot_of(thing)
    if spot is None or not any(Path(spot.file).is_relative_to(one) for one in ours):
        return None
    return Spot(spot.file, spot.line)


def about(name: str, one: Parameter) -> str:
    default = " (as the default)" if one.value == one.default else ""
    return f"- {name}.{one.name} = {plain(one.value)} {one.unit}{default}: {one.meaning}"
