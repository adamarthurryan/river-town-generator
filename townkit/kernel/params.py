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

**All that is given to a class is checked**, not only its numbers: that there is such an attribute, that none
is missing, and that each is of its type. An object knows the line on which it was made: `spot_of`.
"""

import inspect
import math
import operator
from collections.abc import Callable, Mapping
from dataclasses import MISSING, Field, dataclass, field, fields, is_dataclass, replace
from functools import wraps
from types import NoneType, UnionType
from typing import Any, Literal, Self, dataclass_transform, get_args, get_origin

from .hints import in_words, is_of, shown, without_alias
from .names import nearest, not_known
from .refusals import Spot, called_from, refuse


@dataclass(frozen=True, slots=True)
class Marked:
    """A number on its way to a parameter, with what is known of its origin. The parameter takes it out.

    It can be reckoned with as a number, and what comes of it keeps the mark: of a guess and anything, a
    guess; of two sources, both. So `guess(5) / (chance * serves)` is a guess, and a parameter set to it says
    so. `float(...)` or `int(...)` gives the plain number, without the mark.
    """

    value: object
    guess: bool = False
    source: str = ""

    def number(self) -> float:
        """The plain number, without its mark."""
        if isinstance(self.value, bool) or not isinstance(self.value, int | float):
            raise TypeError(
                f"{self.value!r}, marked as {'a guess' if self.guess else 'from ' + repr(self.source)}, "
                "is no single number, so it cannot be reckoned with. Reckon with plain numbers, and mark "
                "what comes of it: guess(a * b)"
            )
        return self.value

    def _with(self, other: object, reckon: "Callable[[Any, Any], object]") -> "Marked":
        """What comes of this and another, with the marks of both."""
        if isinstance(other, Marked):
            sources = [one for one in dict.fromkeys((self.source, other.source)) if one]
            return Marked(
                reckon(self.number(), other.number()), self.guess or other.guess, "; ".join(sources)
            )
        if isinstance(other, bool) or not isinstance(other, int | float):
            return NotImplemented
        return Marked(reckon(self.number(), other), self.guess, self.source)

    def __add__(self, other: object) -> "Marked":
        return self._with(other, operator.add)

    def __radd__(self, other: object) -> "Marked":
        return self._with(other, lambda one, two: two + one)

    def __sub__(self, other: object) -> "Marked":
        return self._with(other, operator.sub)

    def __rsub__(self, other: object) -> "Marked":
        return self._with(other, lambda one, two: two - one)

    def __mul__(self, other: object) -> "Marked":
        return self._with(other, operator.mul)

    def __rmul__(self, other: object) -> "Marked":
        return self._with(other, lambda one, two: two * one)

    def __truediv__(self, other: object) -> "Marked":
        return self._with(other, operator.truediv)

    def __rtruediv__(self, other: object) -> "Marked":
        return self._with(other, lambda one, two: two / one)

    def __pow__(self, other: object) -> "Marked":
        return self._with(other, operator.pow)

    def __rpow__(self, other: object) -> "Marked":
        return self._with(other, lambda one, two: two**one)

    def __neg__(self) -> "Marked":
        return Marked(-self.number(), self.guess, self.source)

    def __lt__(self, other: object) -> bool:
        return self.number() < plain(other)

    def __le__(self, other: object) -> bool:
        return self.number() <= plain(other)

    def __gt__(self, other: object) -> bool:
        return self.number() > plain(other)

    def __ge__(self, other: object) -> bool:
        return self.number() >= plain(other)

    def __float__(self) -> float:
        return float(self.number())

    def __int__(self) -> int:
        return int(self.number())

    def __round__(self, digits: int | None = None) -> float:
        return round(self.number(), digits)


def plain(number: object) -> float:
    """A number, marked or not, without its mark."""
    if isinstance(number, Marked):
        return number.number()
    if isinstance(number, bool) or not isinstance(number, int | float):
        raise TypeError(f"{number!r} is no number")
    return number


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
            raise TypeError(must_be(name, self.hint, self.value))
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
        check_what_is_given(cls)

    def __post_init__(self) -> None:
        """Puts plain numbers in place of what was given. A subclass that has its own calls this one first."""
        stated: list[Parameter] = []
        for one in parameters_of(type(self)):
            given = getattr(self, one.name)
            # What was not given is still the declaration.
            if given is not one:
                try:
                    now = one.set_to(given)
                    now.check(type(self).__name__)
                    one = now
                except (TypeError, ValueError) as error:
                    refuse(error, spot_of(self))
            stated.append(one)
            object.__setattr__(self, one.name, one.value)
        object.__setattr__(self, "_stated", stated)


def parameters_of(whose: Parameters | type[Parameters]) -> list[Parameter]:
    """All parameters of a class, with their defaults, or of an object, with what they are set to."""
    if isinstance(whose, Parameters):
        return list(vars(whose)["_stated"])
    return [one.default for one in fields(whose) if isinstance(one.default, Parameter)]


def spot_of(whose: object) -> Spot | None:
    """The line on which an object of `Parameters` was made, if it is known."""
    return getattr(whose, "_spot", None)


def made_anew[Kind: Parameters](old: Kind, given: Mapping[str, object], spot: Spot | None) -> Kind:
    """Another like it, but for what is given. What stays keeps its guesses and sources, which
    `dataclasses.replace` loses. `spot` is the line that it will be known by."""
    kept = {one.name: getattr(old, one.name) for one in fields(old)}
    kept |= {one.name: Marked(one.value, one.guess, one.source) for one in parameters_of(old)}
    new = type(old)(**(kept | dict(given)))
    object.__setattr__(new, "_spot", spot)
    return new


# ---- What is given to a class


def check_what_is_given(cls: type) -> None:
    """Python's own refusal of a wrong keyword knows neither the nearest name nor the type that is wanted."""
    plain: Any = cls.__init__

    @wraps(plain)
    def __init__(self: object, *in_order: object, **given: object) -> None:  # noqa: N807
        spot = called_from()
        object.__setattr__(self, "_spot", spot)
        if in_order:
            what = f"{cls.__name__}: {shown(in_order[0])} needs a name and = in front of it"
            refuse(TypeError(f"{what}. The names are {', '.join(names_of(cls))}"), spot)
        sound = what_can_be_used(cls, given, spot)
        try:
            plain(self, **sound)
        except (TypeError, ValueError, LookupError) as error:
            # All attributes are set by now. So whoever gathers refusals can go on with the object.
            refuse(error, spot)

    cls.__init__ = __init__  # pyright: ignore[reportAttributeAccessIssue]


def what_can_be_used(cls: type, given: Mapping[str, object], spot: Spot | None) -> dict[str, object]:
    """What was given, without what is refused. Where a text is missing, another takes its place. Without
    anything else that is missing there can be no object, so that always raises."""
    known = {one.name: one for one in fields(cls)}
    needed = [one.name for one in known.values() if one.default is one.default_factory is MISSING]
    missing = [name for name in needed if name not in given]
    sound: dict[str, object] = {}
    faults: dict[str, Exception] = {}
    for name, value in given.items():
        if name not in known:
            refuse(TypeError(not_known(f"{cls.__name__}: the parameter", name, names_of(cls))), spot)
            meant = nearest(name, missing)
            if meant is None:
                continue
            name = meant
            missing.remove(name)
        if fault := fault_of(cls, known[name], value):
            faults[name] = fault
            refuse(fault, spot)
        else:
            sound[name] = value
    if missing:
        wanted = ", ".join(f"{name} ({in_words(known[name].type)})" for name in missing)
        fault = TypeError(f"{cls.__name__} needs more than it was given. Missing: {wanted}")
        faults |= dict.fromkeys(missing, fault)
        refuse(fault, spot)
    for name in needed:
        if name not in sound:
            if known[name].type is not str:
                raise faults[name]
            sound[name] = f"<{name}>"
    return sound


def fault_of(cls: type, one: Field[Any], value: object) -> Exception | None:
    """What is wrong with the type of a value. A number is checked later, with its range."""
    hint = without_alias(one.type)
    if isinstance(one.default, Parameter) or is_of(value, hint):
        return None
    if get_origin(hint) is Literal and isinstance(value, str):
        return ValueError(not_known(f"{cls.__name__}: the {one.name}", value, get_args(hint)))
    advice = ". Import what it names, and give that in place of the text" if isinstance(value, str) else ""
    return TypeError(must_be(f"{cls.__name__}.{one.name}", hint, value) + advice)


def must_be(name: str, hint: object, value: object) -> str:
    advice = ""
    if get_origin(hint) is tuple and not isinstance(value, tuple):
        any_number = get_args(hint)[-1:] == (...,)
        advice = ". Write `(one,)`, with a comma" if any_number else ". Write `(one, two)`"
    return f"{name} must be of type {in_words(hint)}, not {shown(value)}{advice}"


def names_of(cls: type) -> list[str]:
    return [one.name for one in fields(cls)]


# ---- Defining a class


def declare(cls: type) -> None:
    """Tells the parameters of a new class their names and types. Refuses a number that is not declared."""
    hints = inspect.get_annotations(cls, eval_str=True)
    cls.__annotations__ = hints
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
