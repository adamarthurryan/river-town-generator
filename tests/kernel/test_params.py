"""A number declares what it is, reads as a plain number, and is refused by name if it is wrong."""

import math
from dataclasses import FrozenInstanceError
from typing import Any, ClassVar

import pytest

from townkit.kernel.params import Parameters, guess, param, parameters_of, source


class Rain(Parameters):
    title: str = "Rain"
    gap: float = param(guess(12), "days", "dry days between two showers", least=1, most=90)
    showers: int = param(3, "count", "showers in a row", least=1)
    fall: tuple[float, float] = param(source((2, 8.5), "a note"), "mm", "from the least to the most", least=0)

    def longest(self) -> float:
        return self.gap * 2


class Storm(Rain):
    gap: float = param(40, "days", "days between two storms")
    speeds: tuple[float, ...] = param((60, 90), "km/h", "how hard it blows, by class")


def made(**given: Any) -> Rain:  # noqa: ANN401
    return Rain(**given)


# ---- Reading and setting


def test_a_parameter_reads_as_a_plain_number() -> None:
    assert Rain().longest() == 24
    assert Rain(gap=20).longest() == 40
    assert type(Rain(gap=guess(20.5)).gap) is float
    assert Rain(title="Drizzle").title == "Drizzle"


def test_a_value_cannot_be_changed_afterwards() -> None:
    with pytest.raises(FrozenInstanceError):
        Rain().gap = 3  # type: ignore[misc]


def test_a_subclass_has_the_parameters_of_its_base_and_may_declare_one_anew() -> None:
    storm = Storm(showers=1, speeds=(50, 70, 100))
    assert (storm.gap, storm.showers, storm.speeds) == (40, 1, (50, 70, 100))
    assert [one.name for one in parameters_of(Storm)] == ["gap", "showers", "fall", "speeds"]
    assert Rain().gap == 12


# ---- Listing


def test_the_parameters_of_a_class_can_be_listed() -> None:
    gap, showers, fall = parameters_of(Rain)
    assert (gap.name, gap.value, gap.unit, gap.meaning) == ("gap", 12, "days", "dry days between two showers")
    assert (gap.hint, gap.range, showers.range) == (float, "from 1 to 90", "1 or more")
    assert (gap.guess, showers.guess, fall.guess) == (True, False, False)
    assert (gap.source, showers.source, fall.source) == ("", "", "a note")


def test_a_value_that_is_set_has_its_own_origin() -> None:
    # The default of `gap` is a guess, and that of `fall` has a source.
    gap, showers, fall = parameters_of(Rain(gap=12, showers=guess(4), fall=source((1, 2), "another note")))
    assert (gap.value, gap.default, gap.guess) == (12, 12, False)
    assert (showers.value, showers.default, showers.guess) == (4, 3, True)
    assert (fall.value, fall.default, fall.source) == ((1, 2), (2, 8.5), "another note")
    assert parameters_of(Rain()) == parameters_of(Rain)


def test_a_marked_number_can_be_reckoned_with_and_keeps_its_mark() -> None:
    serves = source(115.0, "a note")
    patience = guess(5.0) / (0.002 * serves)
    gap, _, _ = parameters_of(Rain(gap=patience))
    assert (round(gap.value, 3), gap.guess, gap.source) == (21.739, True, "a note")
    both, _, _ = parameters_of(Rain(gap=serves - source(100.0, "another")))
    assert (both.value, both.guess, both.source) == (15.0, False, "a note; another")
    assert float(2 * guess(3.0)) == 6.0 and guess(3) < 4 and -guess(2) == guess(-2)


def test_a_marked_tuple_cannot_be_reckoned_with() -> None:
    with pytest.raises(TypeError, match=r"is no single number.*guess\(a \* b\)"):
        _ = guess((2.0, 3.0)) * 2


# ---- What is refused of a value


def test_a_misspelt_name_is_refused_with_the_nearest() -> None:
    with pytest.raises(TypeError, match=r"Rain: the parameter 'gpa' is not known\. Did you mean 'gap'\?"):
        made(gpa=4)


@pytest.mark.parametrize(
    ("given", "refusal"),
    [
        ({"gap": "long"}, r"Rain\.gap must be of type float, not 'long'"),
        ({"gap": True}, r"Rain\.gap must be of type float, not True"),
        ({"gap": None}, r"Rain\.gap must be of type float, not None"),
        ({"showers": 2.5}, r"Rain\.showers must be of type int, not 2\.5"),
        ({"showers": guess(2.5)}, r"Rain\.showers must be of type int, not 2\.5"),
        ({"fall": 3}, r"Rain\.fall must be of type tuple\[float, float\], not 3"),
        ({"fall": (1, 2, 3)}, r"Rain\.fall must be of type tuple"),
        ({"fall": (1, "2")}, r"Rain\.fall must be of type tuple"),
    ],
)
def test_a_value_of_another_type_is_refused(given: dict[str, object], refusal: str) -> None:
    with pytest.raises(TypeError, match=refusal):
        made(**given)


@pytest.mark.parametrize(
    ("given", "refusal"),
    [
        ({"gap": 0}, r"Rain\.gap must be from 1 to 90 \(days\), not 0"),
        ({"gap": math.nan}, r"Rain\.gap must be from 1 to 90 \(days\), not nan"),
        ({"showers": guess(0)}, r"Rain\.showers must be 1 or more \(count\), not 0"),
        ({"fall": (-1, 5)}, r"Rain\.fall must be 0 or more \(mm\), not \(-1, 5\)"),
    ],
)
def test_a_value_out_of_range_is_refused(given: dict[str, object], refusal: str) -> None:
    with pytest.raises(ValueError, match=refusal):
        made(**given)


class Tide(Parameters):
    height: float | None = param(None, "m", "how high it comes. None: as the moon has it", least=0)


def test_a_number_may_be_left_open_if_its_type_says_so() -> None:
    assert Tide().height is None
    assert Tide(height=guess(3)).height == 3
    [height] = parameters_of(Tide(height=guess(3)))
    assert (height.value, height.default, height.guess) == (3, None, True)
    assert Tide(height=None).height is None
    with pytest.raises(ValueError, match=r"Tide\.height must be 0 or more \(m\), not -1"):
        Tide(height=-1)
    given: dict[str, Any] = {"height": "high"}
    with pytest.raises(TypeError, match=r"Tide\.height must be of type float \| None, not 'high'"):
        Tide(**given)


def test_an_empty_source_is_refused() -> None:
    with pytest.raises(ValueError, match="the source of 4 is empty"):
        source(4, " ")


# ---- What is refused when a class is defined


@pytest.mark.parametrize(
    ("hint", "value", "refusal"),
    [
        (
            float,
            param(4, " ", "a depth"),
            r"Pond\.depth needs a unit; if it has none, say 'share' or 'count'",
        ),
        (float, param(4, "m", ""), r"Pond\.depth needs a line that says what it means"),
        (float, param("deep", "m", "a depth"), r"Pond\.depth must be of type float, not 'deep'"),
        (float, param(4, "m", "a depth", most=3), r"Pond\.depth must be 3 or less \(m\), not 4"),
        (str, param("deep", "m", "a depth"), r"Pond\.depth: a parameter is an int, a float, or a tuple"),
        (float, 4.0, r"Pond\.depth is a number, so it must be declared with param"),
        (float | None, None, r"Pond\.depth is a number, so it must be declared with param"),
        (None, param(4, "m", "a depth"), r"Pond\.depth needs a type, as in `depth: float = param"),
    ],
)
def test_a_poor_declaration_is_refused(hint: object, value: object, refusal: str) -> None:
    body = {"__annotations__": {"depth": hint} if hint else {}, "depth": value}
    with pytest.raises((TypeError, ValueError), match=refusal):
        type("Pond", (Parameters,), body)


def test_a_new_default_without_a_declaration_is_refused() -> None:
    with pytest.raises(TypeError, match=r"Drizzle\.gap needs a type"):

        class Drizzle(Rain):  # pyright: ignore[reportUnusedClass]
            gap = 2


def test_a_class_variable_is_no_parameter_and_can_be_set_in_a_subclass() -> None:
    class Weather(Parameters):
        falls_as: ClassVar[tuple[str, ...]] = ()
        gap: float = param(4, "days", "dry days between two showers")

    class Sleet(Weather):
        falls_as = ("rain", "snow")

    assert Sleet().falls_as == ("rain", "snow")
    assert [one.name for one in parameters_of(Sleet)] == ["gap"]
    given: dict[str, Any] = {"falls_as": ()}
    with pytest.raises(TypeError, match="the parameter 'falls_as' is not known"):
        Sleet(**given)
