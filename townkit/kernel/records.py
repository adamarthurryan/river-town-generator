"""What stands or stood, as typed records. Each has a start, an end, a source, a cause and what it replaced.

A kind of record is a class under `@record`. Each of its attributes says whether the saved file holds it:

    @record("spring", detail=0.5)
    class Spring(Record[Polygon]):
        title: Saved[str]
        flow: Working[float] = 0.0

An attribute that says neither is refused when the class is defined.
"""

import inspect
from collections.abc import Callable, Iterator
from dataclasses import MISSING, Field, dataclass, field, fields
from enum import StrEnum
from types import get_original_bases
from typing import Any, ClassVar, NamedTuple, dataclass_transform, get_args, get_origin

import numpy as np
from shapely import LineString, Point, Polygon
from shapely.geometry.base import BaseGeometry

from .reasons import Reason, Words

type Saved[T] = T
"""An attribute that the saved file holds. It is left out of the file while it has its default."""

type Working[T] = T
"""An attribute that is only worked with. It never reaches the file."""

type Link = int
"""An attribute that holds the id of another record, as in `spring: Saved[Link]`. It may be `Link | None`."""

SUPPLIED: Any = MISSING
"""Marks an attribute that has no default, but that an act supplies: see `Transaction.add`.

The type checker lets it be left out, so that `tx.add(Spring, geom=outline)` passes. A record that is made
without it is still refused.
"""

type Plain = str | int | float | bool | None | list[Plain]
"""What a value in the saved file can be."""


class Mover(StrEnum):
    """The three sorts of thing that change the world."""

    ACTOR = "actor"
    PROCESS = "process"
    TIMES = "times"


@dataclass(frozen=True, slots=True)
class Source:
    """Who or what made something. The name is the one a reader sees, and comes from a pack."""

    mover: Mover
    name: str


class Earlier[Shape: BaseGeometry](NamedTuple):
    """A shape that something had until a year."""

    until: int
    geom: Shape


class Column(NamedTuple):
    """A saved attribute: its name, its key in the file, its type, and its default, or MISSING without one."""

    name: str
    key: str
    hint: object
    default: object

    @property
    def is_link(self) -> bool:
        """Whether it holds an id, or several."""
        return self.hint is Link or Link in get_args(self.hint)


# ---- Defining a kind


@dataclass_transform(kw_only_default=True, eq_default=False, field_specifiers=(field,))
def record[Class: type](kind: str, *, detail: float = 0.0) -> Callable[[Class], Class]:
    """Makes a class a kind of record. `detail` is how far a saved line or outline may be off, in metres."""

    def define(cls: Class) -> Class:
        refuse_unmarked(cls)
        made: Any = dataclass(slots=True, kw_only=True, eq=False, repr=False)(cls)
        made.kind = kind
        made.detail = detail
        made.columns = tuple(columns_of(made))
        # The Polygon of `class Spring(Record[Polygon])`. A class that builds on Spring inherits it.
        for base in get_original_bases(cls):
            for argument in get_args(base):
                if isinstance(argument, type):
                    made.shape = argument
        return made

    return define


def hints_of(cls: type) -> dict[str, Any]:
    """The type of each attribute that a class declares itself, such as `Saved[int]`."""
    return inspect.get_annotations(cls, eval_str=True)


def refuse_unmarked(cls: type) -> None:
    for name, hint in hints_of(cls).items():
        if (get_origin(hint) or hint) not in (Saved, Working, ClassVar):
            raise TypeError(f"{cls.__name__}.{name} must be marked as Saved[...] or as Working[...]")


def columns_of(cls: type) -> Iterator[Column]:
    """The saved attributes of a class and of those it builds on, the shapes last."""
    hints = {name: hint for base in reversed(cls.__mro__) for name, hint in hints_of(base).items()}
    taken = {"kind", "by", "decided", "holes"}
    saved = [one for one in fields(cls) if get_origin(hints[one.name]) is Saved]
    for one in sorted(saved, key=lambda one: one.name in ("was", "geom")):
        key = one.metadata.get("key", one.name)
        if key in taken:
            raise TypeError(f"{cls.__name__}.{one.name} would be saved as '{key}', which is taken")
        taken.add(key)
        [hint] = get_args(hints[one.name])
        yield Column(one.name, key, hint, default_of(one))


def default_of(one: Field[Any]) -> object:
    return one.default if one.default_factory is MISSING else one.default_factory()


# ---- The base of every kind


@record("")
class Record[Shape: BaseGeometry]:
    """What every kind has. Two records are the same only if they are one object."""

    kind: ClassVar[str]
    detail: ClassVar[float]
    columns: ClassVar[tuple[Column, ...]]
    shape: ClassVar[type[BaseGeometry]] = BaseGeometry

    id: Saved[int] = field(default=SUPPLIED)
    start: Saved[int] = field(default=SUPPLIED)
    end: Saved[int | None] = None
    by: Saved[Source] = field(default=SUPPLIED, metadata={"key": "maker"})
    cause: Saved[Reason] = field(default=SUPPLIED)
    why: Saved[Reason | None] = None
    """Why it ended."""
    replaces: Saved[list[Link]] = field(default_factory=list[Link])
    was: Saved[list[Earlier[Shape]]] = field(default_factory=list[Earlier[Shape]])
    """The shapes it had before this one, oldest first."""
    geom: Saved[Shape] = field(metadata={"key": "g"})

    def __post_init__(self) -> None:
        self.check_shape(self.geom)

    def __repr__(self) -> str:
        return f"{self.kind} {self.id}"

    def check_shape(self, geom: BaseGeometry) -> None:
        """Refuses several pieces, or nothing, which is what cutting and joining may give, and heights."""
        if not isinstance(geom, self.shape):
            raise TypeError(f"{self!r} needs a {self.shape.__name__}, not a {type(geom).__name__}")
        if geom.is_empty:
            raise ValueError(f"{self!r} has an empty shape")
        if geom.has_z:
            raise ValueError(f"{self!r} has a shape with heights, and the saved file holds flat ones only")


# ---- Saving


def to_saved(thing: Record[Any], words: Words) -> dict[str, Plain]:
    """A record as one row of the saved file. `words` finds the sentence for a reason."""
    if not vars(type(thing)).get("kind"):
        raise TypeError(f"{type(thing).__name__} is not a kind of record: it needs @record with a name")
    row: dict[str, Plain] = {"id": thing.id, "kind": thing.kind}
    for column in thing.columns:
        value = getattr(thing, column.name)
        if value == column.default:
            continue
        try:
            row[column.key] = to_plain(value, thing.detail, words)
        except TypeError as error:
            raise TypeError(f"{thing!r}, {column.name}: {error}") from error
    row["by"] = thing.by.mover.value
    if decided := thing.cause.decided:
        # These may be small, such as a slope. So they keep three digits, and not one decimal.
        row["decided"] = [decided.name, *(float(f"{one:.3g}") for one in (decided.here, decided.average))]
    if isinstance(thing.geom, Polygon) and thing.geom.interiors:
        row["holes"] = [coordinates(Polygon(hole), thing.detail) for hole in thing.geom.interiors]
    return row


def saved_keys(kind: type[Record[Any]]) -> frozenset[str]:
    """Every key that a row of this kind can have."""
    holes = {"holes"} if issubclass(kind.shape, Polygon) else set[str]()
    return frozenset({"kind", "by", "decided", *holes, *(column.key for column in kind.columns)})


def to_plain(value: object, detail: float, words: Words) -> Plain:
    """A value as the file holds it. Numbers with a fraction are rounded to 0.1."""
    if isinstance(value, np.generic):
        value = value.item()
    if value is None or isinstance(value, str | int):
        return value
    if isinstance(value, float):
        return round(value, 1)
    if isinstance(value, Reason):
        return words(value)
    if isinstance(value, Source):
        return value.name
    if isinstance(value, BaseGeometry):
        return coordinates(value, detail)
    if isinstance(value, list | tuple):
        return [to_plain(part, detail, words) for part in value]
    raise TypeError(f"the saved file cannot hold a {type(value).__name__}")


def coordinates(geom: BaseGeometry, detail: float) -> list[Plain]:
    """One flat list, x and y in turn. An outline does not come back to its first point."""
    if isinstance(geom, Point):
        points = geom.coords[:]
    elif isinstance(geom, LineString):
        points = geom.simplify(detail).coords[:]
    elif isinstance(geom, Polygon):
        outline: Any = geom.simplify(detail)
        points = outline.exterior.coords[:-1]
    else:
        raise TypeError(f"the saved file cannot hold a {type(geom).__name__}")
    return [round(float(number), 1) for point in points for number in point]
