"""What is said when a name is not known. Every such refusal is worded here, so all of them read alike."""

import sys
from collections.abc import Iterable
from difflib import get_close_matches


def nearest(name: str, known: Iterable[str]) -> str | None:
    """The name that is most like this one, if any is like it at all."""
    near = get_close_matches(name, sorted(known), n=1)
    return near[0] if near else None


def not_known(what: str, name: str, known: Iterable[str]) -> str:
    """What was asked for, the nearest name there is, and all that there are."""
    names = sorted(known)
    near = nearest(name, names)
    question = f" Did you mean '{near}'?" if near else ""
    return f"{what} '{name}' is not known.{question} Known: {', '.join(names) or 'none'}."


def not_declared(error: ImportError) -> str:
    """The refusal for an import of something its module does not have. Any other error keeps its own text.

    Python finds the nearest name only in a module that is not inside a package.
    """
    module = sys.modules.get(error.name or "")
    if module is None or error.name_from is None:
        return str(error)
    known = [name for name in dir(module) if not name.startswith("_")]
    return not_known(f"{error.name}: the name", error.name_from, known)
