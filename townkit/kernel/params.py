"""Parameters: numbers that say what they are. Whatever reads a number declares it, as part of a class.

    class Rain(Parameters):
        gap: float = param(guess(12), "days", "dry days between two showers", least=1)

        def longest(self) -> float:
            return self.gap * 2             # a plain number

    Rain()                                  # the default
    Rain(gap=20)                            # set by a pack
    Rain(gap=source(20, "ideas/rain.md"))   # and it says where the number is from

A number that may be left open has the type `float | None`, and None as its default. Its meaning says what
happens then, such as that it is drawn from the seed.

There is no form for a constant of a module, since a pack could not set it for one people and not for another.
Numbers that no class reads yet get a class of their own.
"""

import inspect
import math
from dataclasses import dataclass, field, fields, is_dataclass, replace
from types import NoneType, UnionType
from typing import Any, Self, dataclass_transform, get_args, get_origin

from .names import not_known


@dataclass(frozen=True, slots=True)
class Marked:
    """A number on its way to a parameter, with what is known of its origin. The parameter takes it out."""

    value: object
    guess: bool = False
    source: str = ""


def guess[Number](value: Number) -> Number:
    """Marks a number that has no source."""
    marked: Any = Marked(value, guess=True)
    return marked


def source[Number](value: Number, where: str) -> Number:
    """Marks a number with where it is from, such as a note and the part of it."""
    if not where.strip():
        raise ValueError(f"the source of {value} is empty")
    marked: Any = Marked(value, source=where)
    return marked


@dataclass(frozen=True, slots=True, kw_only=True)
class Parameter:
    """One number, or a few in a tuple: what it is, and what it is set to."""

    name: str = ""
    hint: Any = None
    """Its type: int, float, or a tuple of these. Any of them may be `| None`."""
    value: Any
    default: Any
    unit: str
    meaning: str
    guess: bool
    """Of the value, not of the default. The same holds for the source."""
    source: str
    least: float
    most: float

    def set_to(self, given: object) -> Self:
        mark = given if isinstance(given, Marked) else Marked(given)
        return replace(self, value=mark.value, guess=mark.guess, source=mark.source)

    def check(self, owner: str) -> None:
        """Refuses a value of the wrong type, or out of range."""
        name = f"{owner}.{self.name}"
        if not fits(self.value, self.hint):
            wanted = self.hint.__name__ if isinstance(self.hint, type) else self.hint
            raise TypeError(f"{name} must be of type {wanted}, not {self.value!r}")
        if self.value is None:
            return
        numbers = self.value if isinstance(self.value, tuple) else (self.value,)
        # Written this way round, it refuses "not a number" too.
        if not all(self.least <= number <= self.most for number in numbers):
            raise ValueError(f"{name} must be {self.range} ({self.unit}), not {self.value}")

    @property
    def range(self) -> str:
        """What it may be, in words."""
        if self.least == -math.inf and self.most == math.inf:
            return "any number"
        if self.most == math.inf:
            return f"{self.least} or more"
        if self.least == -math.inf:
            return f"{self.most} or less"
        return f"from {self.least} to {self.most}"


def param[Number](
    default: Number, unit: str, meaning: str, *, least: float = -math.inf, most: float = math.inf
) -> Number:
    """Declares a number of a class of `Parameters`. What has no unit says what it is: "share" or "count".

    In a tuple, `least` and `most` hold for each number.
    """
    mark = default if isinstance(default, Marked) else Marked(default)
    declared: Any = Parameter(
        value=mark.value,
        default=mark.value,
        unit=unit,
        meaning=meaning,
        guess=mark.guess,
        source=mark.source,
        least=least,
        most=most,
    )
    return declared


@dataclass_transform(kw_only_default=True, frozen_default=True, eq_default=False, field_specifiers=(field,))
@dataclass(frozen=True, kw_only=True, eq=False)
class Parameters:
    """The base of whatever has parameters. A subclass is a frozen dataclass, without a decorator.

    It may have other attributes too, such as a title. But a number must be a `param`.
    """

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        declare(cls)
        dataclass(frozen=True, kw_only=True, eq=False)(cls)

    def __new__(cls, **given: object) -> Self:
        names = [one.name for one in fields(cls)]
        for name in given:
            if name not in names:
                raise TypeError(not_known(f"{cls.__name__}: the parameter", name, names))
        return super().__new__(cls)

    def __post_init__(self) -> None:
        """Puts plain numbers in place of what was given. A subclass that has its own calls this one first."""
        stated: list[Parameter] = []
        for one in parameters_of(type(self)):
            given = getattr(self, one.name)
            # What was not given is still the declaration.
            if given is not one:
                one = one.set_to(given)
                one.check(type(self).__name__)
            stated.append(one)
            object.__setattr__(self, one.name, one.value)
        object.__setattr__(self, "_stated", stated)


def parameters_of(whose: Parameters | type[Parameters]) -> list[Parameter]:
    """All parameters of a class, with their defaults, or of an object, with what they are set to."""
    if isinstance(whose, Parameters):
        return list(vars(whose)["_stated"])
    return [one.default for one in fields(whose) if isinstance(one.default, Parameter)]


# ---- Defining a class


def declare(cls: type) -> None:
    """Tells the parameters of a new class their names and types. Refuses a number that is not declared."""
    hints = inspect.get_annotations(cls, eval_str=True)
    # Without what is marked `ClassVar`, which belongs to the class and is set there as it is.
    inherited = {one.name for one in fields(cls)} if is_dataclass(cls) else set[str]()
    for name, value in list(vars(cls).items()):
        if name not in hints and (isinstance(value, Parameter) or name in inherited):
            raise TypeError(f"{cls.__name__}.{name} needs a type, as in `{name}: float = param(...)`")
    for name, hint in hints.items():
        value = vars(cls).get(name)
        if isinstance(value, Parameter):
            setattr(cls, name, named(value, cls.__name__, name, hint))
        elif is_numeric(hint):
            raise TypeError(f"{cls.__name__}.{name} is a number, so it must be declared with param(...)")


def named(declared: Parameter, owner: str, name: str, hint: object) -> Parameter:
    if not is_numeric(hint):
        raise TypeError(f"{owner}.{name}: a parameter is an int, a float, or a tuple of these")
    if not declared.unit.strip():
        raise ValueError(f"{owner}.{name} needs a unit; if it has none, say 'share' or 'count'")
    if not declared.meaning.strip():
        raise ValueError(f"{owner}.{name} needs a line that says what it means")
    parameter = replace(declared, name=name, hint=hint)
    parameter.check(owner)
    return parameter


def without_none(hint: object) -> object:
    """The type of the number itself, where it may also be left open."""
    parts = [part for part in get_args(hint) if part is not NoneType]
    return parts[0] if get_origin(hint) is UnionType and len(parts) == 1 else hint


def is_numeric(hint: object) -> bool:
    hint = without_none(hint)
    if get_origin(hint) is tuple:
        return all(part is int or part is float or part is ... for part in get_args(hint))
    return hint is int or hint is float


def fits(value: object, hint: object) -> bool:
    """Whether a value is of a type. A whole number will do for a float, as it does for the type checker."""
    if value is None:
        return without_none(hint) is not hint
    hint = without_none(hint)
    if get_origin(hint) is not tuple:
        wanted = int if hint is int else int | float
        return isinstance(value, wanted) and not isinstance(value, bool)
    if not isinstance(value, tuple):
        return False
    parts: tuple[object, ...] = value
    kinds = get_args(hint)
    if kinds[-1] is ...:
        kinds = kinds[:1] * len(parts)
    return len(parts) == len(kinds) and all(map(fits, parts, kinds))
