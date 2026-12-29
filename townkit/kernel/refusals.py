"""Refusals: where a thing was written, and how to go on past one mistake to find the next.

    spot = called_from()                    # the file and line that called into this package
    refuse(ValueError("..."), spot)         # raises it
    with gathering() as found:              # or, in here, writes it down, and the code goes on
        ...

Whoever is told of one mistake at a time has to run a check once for each. So `gathering` lets everything be
made, as well as it can be, and gives all that was wrong with it. Nothing that was made in it may be used for
more than to look for further mistakes.
"""

import os
import sys
import sysconfig
from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path

# Whatever is called from here was called by somebody else. Libraries lie within that of Python itself.
OURS = str(Path(__file__).parents[1]) + os.sep
OF_PYTHON = (sysconfig.get_path("stdlib") + os.sep, sysconfig.get_path("purelib") + os.sep, "<")


@dataclass(frozen=True, slots=True)
class Spot:
    """A line of a file."""

    file: str
    line: int
    by: "Spot | None" = field(default=None, compare=False)
    """The line that called this one from another file, if it did. What is wrong may be what it gave."""

    def __str__(self) -> str:
        """As a path from where one is, if the file lies below that."""
        path = Path(self.file)
        short = path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path
        return f"{short}:{self.line}" + (f" (called from {self.by})" if self.by else "")


@dataclass(frozen=True, slots=True)
class Refusal:
    """What is wrong, and where."""

    spot: Spot | None
    text: str

    def __str__(self) -> str:
        return f"{self.spot}: {self.text}" if self.spot else self.text


def is_elsewhere(file: str) -> bool:
    """Whether a file is neither of this package nor of Python and its libraries."""
    return not file.startswith((OURS, *OF_PYTHON))


def called_from() -> Spot | None:
    """The nearest caller outside this package. It is the line on which the call begins."""
    frame = sys._getframe(1)  # pyright: ignore[reportPrivateUsage]
    while frame is not None and not is_elsewhere(frame.f_code.co_filename):
        frame = frame.f_back
    if frame is None:
        return None
    file, line = frame.f_code.co_filename, frame.f_lineno
    # A module is only called by whoever imports it, which says nothing about what is in it.
    while frame.f_code.co_name != "<module>" and frame.f_back is not None:
        frame = frame.f_back
        other = frame.f_code.co_filename
        if not is_elsewhere(other):
            break
        if other != file:
            return Spot(file, line, by=Spot(other, frame.f_lineno))
    return Spot(file, line)


_found: ContextVar[list[Refusal] | None] = ContextVar("found", default=None)


def refuse(error: Exception, spot: Spot | None) -> None:
    """Raises it. While refusals are gathered it is written down instead, once."""
    found = _found.get()
    if found is None:
        raise error
    refusal = Refusal(spot, str(error))
    if refusal not in found:
        found.append(refusal)


@contextmanager
def gathering() -> Generator[list[Refusal]]:
    """All that is refused in here is in the list, in the order in which it was found."""
    found: list[Refusal] = []
    token = _found.set(found)
    try:
        yield found
    finally:
        _found.reset(token)
