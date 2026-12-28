"""Types, as they stand behind a colon: whether a value is of one, and what one is called in a refusal."""

import reprlib
from collections.abc import Mapping
from dataclasses import is_dataclass
from types import FunctionType, NoneType, UnionType
from typing import Any, Literal, TypeAliasType, Union, get_args, get_origin


def is_of(value: object, hint: object) -> bool:
    """Whether a value is of a type, as far as can be told. What is in a table is not looked at."""
    hint = without_alias(hint)
    kind = get_origin(hint) or hint
    if kind is Union or kind is UnionType:
        return any(is_of(value, part) for part in get_args(hint))
    if kind is Literal:
        return value in get_args(hint)
    if kind is tuple and isinstance(value, tuple):
        values: tuple[object, ...] = value
        parts = get_args(hint)
        if parts[-1:] == (...,):
            parts = parts[:1] * len(values)
        return not parts or (len(parts) == len(values) and all(map(is_of, values, parts)))
    if kind is None:
        return value is None
    # Of a protocol, a type variable and the like nothing can be said.
    if not isinstance(kind, type) or kind is Any or getattr(kind, "_is_protocol", False):
        return True
    # A whole number will do for a float, as it does for the type checker.
    return isinstance(value, int | float if kind is float else kind)


def without_alias(hint: object) -> object:
    return hint.__value__ if isinstance(hint, TypeAliasType) else hint


def in_words(hint: object) -> str:
    """A type as a pack would write it. A text is called one, for `str` says little."""
    hint = without_alias(hint)
    if hint is None or hint is NoneType:
        return "None"
    if hint is str:
        return "text"
    if hint is ...:
        return "..."
    origin, parts = get_origin(hint), get_args(hint)
    if origin is Literal:
        return " or ".join(map(repr, parts))
    if origin is Union or origin is UnionType:
        return " | ".join(map(in_words, parts))
    if origin is type:
        return f"a class of {in_words(parts[0])}"
    if isinstance(origin, type) and issubclass(origin, tuple | Mapping):
        return f"{origin.__name__}[{', '.join(map(in_words, parts))}]"
    # What else a class is made with, such as the options of a project, is of no use to whoever gives one.
    return getattr(origin or hint, "__name__", str(hint))


def shown(value: object) -> str:
    """A value in a refusal. An object with many attributes would be very long, so only its class is named."""
    if is_dataclass(value) and not isinstance(value, type):
        return f"a {type(value).__name__}"
    if isinstance(value, FunctionType):
        return f"the function '{value.__name__}'"
    return reprlib.repr(value)
