"""What is said when a name is not known. Every refusal by name is worded here, so all of them read alike."""

from collections.abc import Iterable
from difflib import get_close_matches


def not_known(what: str, name: str, known: Iterable[str]) -> str:
    """What was asked for, the nearest name there is, and all that there are."""
    names = sorted(known)
    near = get_close_matches(name, names, n=1)
    question = f" Did you mean '{near[0]}'?" if near else ""
    return f"{what} '{name}' is not known.{question} Known: {', '.join(names) or 'none'}."
