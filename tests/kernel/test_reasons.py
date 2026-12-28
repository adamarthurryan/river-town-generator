"""The sentence for a reason comes from the packs, and what does not fit is refused by name."""

import pytest

from townkit.kernel.reasons import Fact, Reason, Sentences

DRY = Reason("spring.dry")


def words_of(sentence: str) -> Sentences:
    words = Sentences()
    words.add("the delta", {"shore.silted": sentence})
    return words


# ---- Whose sentence it is


def test_a_sentence_of_a_pack_goes_before_a_default_whichever_came_first() -> None:
    words = Sentences()
    words.add("the delta", {"spring.dry": "The spring ran dry"})
    words.add_defaults({"spring.dry": "Dry", "spring.rose": "Risen"})
    assert words(DRY) == "The spring ran dry"
    assert words(Reason("spring.rose")) == "Risen"


def test_a_second_sentence_is_refused_unless_it_is_a_change() -> None:
    words = Sentences()
    words.add("the delta", {"spring.dry": "The spring ran dry"})
    with pytest.raises(
        ValueError, match="the hills: the reason 'spring.dry' has a sentence already, from the"
    ):
        words.add("the hills", {"spring.dry": "No more water"})
    assert words(DRY) == "The spring ran dry"
    words.change("the hills", {"spring.dry": "No more water"})
    assert words(DRY) == "No more water"


def test_two_defaults_for_one_reason_are_refused() -> None:
    words = Sentences()
    words.add_defaults({"spring.dry": "Dry"})
    with pytest.raises(ValueError, match="'spring.dry' has a default already"):
        words.add_defaults({"spring.dry": "Dried up"})


def test_what_is_not_there_cannot_be_changed() -> None:
    words = Sentences()
    words.add_defaults({"spring.dry": "Dry"})
    words.change("the hills", {"spring.dry": "No more water"})
    assert words(DRY) == "No more water"
    with pytest.raises(
        LookupError, match="the hills: the reason 'spring.dri' is not known. Did you mean 'spring.dry'"
    ):
        words.change("the hills", {"spring.dri": "No more water"})


def test_a_reason_without_a_sentence_is_refused_with_the_nearest() -> None:
    with pytest.raises(
        LookupError, match="the reason 'shore.silt' is not known. Did you mean 'shore.silted'?"
    ):
        words_of("Silt")(Reason("shore.silt"))


# ---- Facts


def test_a_fact_that_is_wanted_and_not_given_is_refused() -> None:
    words = words_of("The shore moved {metres} m")
    with pytest.raises(
        LookupError, match="for 'shore.silted': the fact 'metres' is not known. Did you mean 'metre'"
    ):
        words(Reason("shore.silted", {"metre": 3}))


def test_a_fact_that_no_sentence_uses_is_allowed() -> None:
    assert words_of("Silt")(Reason("shore.silted", {"metres": 3})) == "Silt"


@pytest.mark.parametrize(
    ("fact", "text"),
    [
        (3, "3"),
        (3.0, "3"),
        (2.96, "3"),
        (2.54, "2.5"),
        (-0.01, "0"),
        (1234567.0, "1234567"),
        ("{some}", "{some}"),
    ],
)
def test_a_fact_is_written_plainly(fact: Fact, text: str) -> None:
    words = words_of("The shore moved {metres} m, in {{braces}}")
    assert words(Reason("shore.silted", {"metres": fact})) == f"The shore moved {text} m, in {{braces}}"


@pytest.mark.parametrize("sentence", ["{} m", "{0} m", "{metres:.1f} m", "{metres!r} m", "{shore.metres} m"])
def test_braces_hold_the_name_of_a_fact_and_no_more(sentence: str) -> None:
    with pytest.raises(ValueError, match="'shore.silted' may have only the name of a fact in braces"):
        words_of(sentence)


@pytest.mark.parametrize("sentence", ["{metres m", "metres} m"])
def test_a_broken_sentence_is_refused_when_it_is_added(sentence: str) -> None:
    with pytest.raises(ValueError, match="'shore.silted' has a brace too many or too few"):
        words_of(sentence)


def test_an_empty_sentence_is_refused() -> None:
    with pytest.raises(ValueError, match="the sentence for 'shore.silted' is empty"):
        words_of(" ")
