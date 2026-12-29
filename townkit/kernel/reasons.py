"""Why something is so, as a key and some facts. The words for a key belong to a pack, not to the code."""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from string import Formatter
from typing import NamedTuple

from .names import not_known

type Fact = str | int | float


class Measured(NamedTuple):
    """What decided a choice: the number that set one option apart, as it was weighed."""

    name: str
    here: float
    """What it is for the option that was chosen."""
    average: float
    """What it is on average for all that could have been chosen."""


@dataclass(frozen=True, slots=True)
class Reason:
    """A key such as `shore.silted`, and what the sentence needs to know, such as `{"metres": 3}`."""

    key: str
    facts: Mapping[str, Fact] = field(default_factory=dict)
    decided: Measured | None = None
    """For a choice between places. It is saved as it is, whatever the sentence says."""


type Words = Callable[[Reason], str]
"""Finds the sentence for a reason."""


class Sentences:
    """The words of several packs, put together. Called with a reason, it gives the sentence.

        words = Sentences()
        words.add_defaults({"shore.silted": "The shore moved {metres} m"})
        words.add("the delta", {"spring.dry": "The spring ran dry"})
        words(Reason("shore.silted", {"metres": 3}))

    Defaults come with the code, and are kept apart. A pack's own sentence goes before a default, whichever
    was added first, and needs no word about it.
    """

    def __init__(self) -> None:
        self._defaults: dict[str, str] = {}
        self._own: dict[str, str] = {}
        self._packs: dict[str, str] = {}
        """Which pack each sentence of `_own` is from."""

    def add_defaults(self, sentences: Mapping[str, str]) -> None:
        for key, sentence in sentences.items():
            if key in self._defaults:
                raise ValueError(f"the reason '{key}' has a default already")
            facts_in(key, sentence)
            self._defaults[key] = sentence

    def add(self, pack: str, sentences: Mapping[str, str]) -> None:
        """The sentences a pack brings. One that a pack has given already is refused: see `change`."""
        for key, sentence in sentences.items():
            if key in self._own:
                raise ValueError(
                    f"{pack}: the reason '{key}' has a sentence already, from {self._packs[key]}. "
                    "To put another in its place, change it"
                )
            self._put(pack, key, sentence)

    def change(self, pack: str, sentences: Mapping[str, str]) -> None:
        """Other sentences in place of those that are there. A key that is not there is refused."""
        for key, sentence in sentences.items():
            self._refuse_unknown(key, f"{pack}: the reason")
            self._put(pack, key, sentence)

    def __call__(self, reason: Reason) -> str:
        self._refuse_unknown(reason.key, "the reason")
        sentence = self._own.get(reason.key) or self._defaults[reason.key]
        check_facts(reason.key, sentence, reason.facts)
        return sentence.format(**{name: as_text(fact) for name, fact in reason.facts.items()})

    def _put(self, pack: str, key: str, sentence: str) -> None:
        facts_in(key, sentence)
        self._own[key] = sentence
        self._packs[key] = pack

    def _refuse_unknown(self, key: str, what: str) -> None:
        known = self._own.keys() | self._defaults.keys()
        if key not in known:
            raise LookupError(not_known(what, key, known))


def check_facts(key: str, sentence: str, known: Iterable[str]) -> None:
    """Refuses a sentence that wants a fact which nobody gives it."""
    known = list(known)
    for name in facts_in(key, sentence):
        if name not in known:
            raise LookupError(not_known(f"the sentence for '{key}': the fact", name, known))


def facts_in(key: str, sentence: str) -> list[str]:
    """The names of the facts a sentence wants. Refuses an empty one, and braces with more than a name."""
    if not sentence.strip():
        raise ValueError(f"the sentence for '{key}' is empty")
    try:
        parts = list(Formatter().parse(sentence))
    except ValueError as error:
        raise ValueError(f"the sentence for '{key}' has a brace too many or too few: {error}") from error
    names: list[str] = []
    for _, name, form, conversion in parts:
        if name is None:
            continue
        if not name.isidentifier() or form or conversion:
            raise ValueError(f"the sentence for '{key}' may have only the name of a fact in braces")
        names.append(name)
    return names


def as_text(fact: Fact) -> str:
    """A fact as it is read. A number is rounded to 0.1, as in the saved file, and 3.0 is written as 3."""
    if not isinstance(fact, float):
        return str(fact)
    rounded = round(fact, 1)
    return str(int(rounded)) if rounded.is_integer() else str(rounded)
