"""Why something is so, as a key and some facts. The words for a key belong to a pack, not to the code."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Reason:
    """A key such as `shore.silted`, and what the sentence needs to know, such as `{"metres": 3}`."""

    key: str
    facts: Mapping[str, str | int | float] = field(default_factory=dict)


type Words = Callable[[Reason], str]
"""Finds the sentence for a reason."""
