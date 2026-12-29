"""`check`: all that is wrong with a scenario, found before a town is grown.

    findings = check("rivertown")
    print(findings)

It is written for a language model that reads nothing but the messages. So each says where it is, what is
wrong, what there is instead, and what to do next. They come from three places:

1. **The files, read and not run**: a syntax that is wrong, an import that a pack may not make.
2. **The constructors, as the packs are run**: a wrong keyword, a number of the wrong kind or out of range.
   They refuse by themselves, wherever they are called. Here that is gathered, and the packs run on.
3. **The parts, held against each other** (`fit.py`): a need that the site cannot answer, a route with no
   way in.

If something is missing that nothing can stand in for, a pack cannot be run any further, and that is said too.

If nothing is wrong there may still be notes. They are no mistakes, and stop nobody.
"""

import ast
import importlib
import sys
import traceback
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from townkit import author
from townkit.kernel.names import nearest, not_declared, not_known
from townkit.kernel.params import spot_of
from townkit.kernel.refusals import Refusal, Spot, gathering, is_elsewhere, refuse

from .fit import check_fit, notes_on
from .imports import (
    SITE_IMPORTS,
    Import,
    file_of,
    files_of,
    imported_names,
    imports_outside_vocabulary,
    is_within,
)
from .scenario import Scenario, put_together, spot_of_function

SCENARIOS = "packs.scenarios"
PROJECT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Findings:
    """What `check` found. Printed, it is what the author reads."""

    refusals: tuple[Refusal, ...]
    stopped: bool
    """Whether there may be more, since the packs could not be read to the end."""
    notes: tuple[str, ...] = ()
    """What is no mistake and yet good to know. They are looked for when nothing is wrong."""

    def __str__(self) -> str:
        if not self.refusals:
            return "\n\n".join(["Nothing is wrong.", *(f"Only a note: {note}." for note in self.notes)])
        count = "1 mistake" if len(self.refusals) == 1 else f"{len(self.refusals)} mistakes"
        more = " There may be more: nothing after the last could be looked at." if self.stopped else ""
        return "\n\n".join([*map(str, self.refusals), f"{count}.{more} Mend and check again."])


class StoppedError(Exception):
    """Nothing further can be looked at. What is wrong has been refused already."""


def check(name: str) -> Findings:
    """`name` is that of a file in `packs/scenarios/`, a path, or a module with dots."""
    there_before = set(sys.modules)
    files: dict[str, Path] = {}
    stopped = False
    notes: list[str] = []
    with gathering() as found:
        try:
            module = module_of(name)
            files = files_of(module)
            read(files)
            notes = look_at(load(module), found)
        except StoppedError:
            stopped = True
    if found:
        # What was made while refusals were gathered may be unsound, so nobody else may get to import it.
        paths = set(map(str, files.values()))
        for loaded in set(sys.modules) - there_before:
            if getattr(sys.modules[loaded], "__file__", None) in paths:
                del sys.modules[loaded]
    return Findings(tuple(found), stopped, tuple(notes))


# ---- 1. The files, read


def module_of(name: str) -> str:
    """The module of a scenario, by whatever it was called."""
    if name.endswith(".py") or "/" in name:
        path = Path(name).resolve()
        if path.is_file() and not path.is_relative_to(PROJECT) and file_of(module_at(path)) is None:
            text = (
                f"the file {path} lies outside the project, and packs are only imported from inside it: "
                f"{PROJECT}. Copy it into packs/scenarios/ there, and give its name"
            )
            refuse(LookupError(text), None)
            raise StoppedError
        module = module_at(path)
    else:
        module = name if "." in name else f"{SCENARIOS}.{name}"
    if file_of(module) is None:
        package = file_of(SCENARIOS)
        known = {path.stem for path in package.parent.glob("*.py")} - {"__init__"} if package else set[str]()
        text = f"{not_known('the scenario', name, known)} Each is a file in packs/scenarios/"
        refuse(LookupError(text), None)
        raise StoppedError
    return module


def module_at(path: Path) -> str:
    """The module of a file, from the nearest folder in which Python looks for modules."""
    folders = [folder for one in sys.path if path.is_relative_to(folder := Path(one).resolve())]
    nearest_first = sorted(folders, key=lambda folder: -len(folder.parts))
    return ".".join(path.with_suffix("").relative_to((nearest_first or [Path("/")])[0]).parts)


def read(files: dict[str, Path]) -> None:
    """The scenario and all packs that it imports, as text."""
    can_be_run = True
    for within, path in files.items():
        code = path.read_text(encoding="utf-8")
        try:
            ast.parse(code)
        except SyntaxError as error:
            text = f"this is not Python: {error.msg}. The line is `{(error.text or '').strip()}`"
            refuse(ValueError(text), Spot(str(path), error.lineno or 1))
            can_be_run = False
            continue
        for one in imports_outside_vocabulary(code, within):
            refuse(ImportError(why_not(one, within)), Spot(str(path), one.line))
        for one in imported_names(code, within):
            package, _, word = one.name.rpartition(".")
            if package == "townkit.author" and word not in (*author.__all__, "*"):
                text = not_known("townkit.author: the name", word, author.__all__)
                refuse(ImportError(text), Spot(str(path), one.line))
                can_be_run = False
    if not can_be_run:
        raise StoppedError


def why_not(one: Import, within: str) -> str:
    """What to do in place of an import that is not allowed."""
    text = f"a pack may not import '{one.name}'."
    last = one.name.rpartition(".")[2]
    if is_within(one.name, ("packs.sites",)):
        return f"{text} Only a scenario names a site. Ask the one that you are handed: `if site.has(FLOW):`"
    if last in author.__all__:
        return f"{text} Write `from townkit.author import {last}`"
    libraries = f", {', '.join(SITE_IMPORTS)}" if within.startswith("packs/sites/") else ""
    near = nearest(last, author.__all__)
    return (
        f"{text} It may import townkit.author, other packs, typing{libraries}, and nothing else."
        + (f" The nearest name in townkit.author is '{near}'." if near else "")
        + " Take it out. For all that there is instead: python -m townkit describe"
    )


# ---- 2. The packs, run


@contextmanager
def refused_with_its_line(otherwise: Spot | None = None) -> Generator[None]:
    """Whatever is raised in here is refused with the last line of a pack that led to it, and stops the check.
    `otherwise` is the line to name if none did."""
    try:
        yield
    except StoppedError:
        raise
    except Exception as error:
        steps = traceback.extract_tb(error.__traceback__)
        theirs = [Spot(step.filename, step.lineno or 1) for step in steps if is_elsewhere(step.filename)]
        refuse(ValueError(in_words(error)), theirs[-1] if theirs else otherwise)
        raise StoppedError from error


def in_words(error: Exception) -> str:
    """A refusal of ours says all by itself. One of Python needs its kind, and may come with a hint."""
    if isinstance(error, ImportError):
        return not_declared(error)
    raised_in = traceback.extract_tb(error.__traceback__)[-1].filename
    if not is_elsewhere(raised_in) and type(error) in (TypeError, ValueError, LookupError):
        return str(error)
    return "".join(traceback.TracebackException.from_exception(error).format_exception_only()).strip()


def load(module: str) -> Scenario:
    with refused_with_its_line():
        loaded = importlib.import_module(module)
    scenario = vars(loaded).get("scenario")
    if not isinstance(scenario, Scenario):
        text = "there is no `scenario` in this file. It ends with `scenario = Scenario(name=..., ...)`"
        refuse(LookupError(text), Spot(str(file_of(module)), 1))
        raise StoppedError
    return scenario


# ---- 3. The parts


def look_at(scenario: Scenario, found: list[Refusal]) -> list[str]:
    """Gives back the notes, if nothing was found to be wrong."""
    if len(scenario.peoples) != 1:  # which has been refused
        raise StoppedError
    with refused_with_its_line(spot_of_function(scenario.peoples[0])):
        parts = put_together(scenario)
    with refused_with_its_line(spot_of(scenario)):
        lands = check_fit(parts)
        if found:
            return []
        # Whatever else is refused: two reasons with one key. A run should have nothing more to say.
        parts.words()
        parts.run(lands[0], seed=1)
    return notes_on(parts)
