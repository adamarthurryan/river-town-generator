"""Types behind a colon: what is of one, and what it is called in a refusal."""

from collections.abc import Callable, Mapping
from typing import Any, Literal

import pytest

from townkit.kernel.hints import in_words, is_of

type Side = Literal["north", "south"]


@pytest.mark.parametrize(
    ("value", "hint"),
    [
        (1, float),
        (None, int | None),
        ("north", Side),
        ((1, 2), tuple[float, float]),
        ((), tuple[int, ...]),
        ((1, 2, 3), tuple[int, ...]),
        ({"a": 1}, Mapping[str, float]),
        (len, Callable[[str], int]),
        (object(), Any),
    ],
)
def test_what_is_of_a_type(value: object, hint: object) -> None:
    assert is_of(value, hint)


@pytest.mark.parametrize(
    ("value", "hint"),
    [
        ("1", float),
        (1.5, int),
        (None, int),
        ("west", Side),
        ((1,), tuple[float, float]),
        ([1, 2], tuple[float, float]),
        ((1, "2"), tuple[int, ...]),
        (3, Callable[[str], int]),
    ],
)
def test_what_is_not(value: object, hint: object) -> None:
    assert not is_of(value, hint)


def test_a_type_in_words() -> None:
    assert in_words(str) == "text"
    assert in_words(Side) == "'north' or 'south'"
    assert in_words(Mapping[str, float] | None) == "Mapping[text, float] | None"
