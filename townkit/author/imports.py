"""What a pack may import, and how its files are found. They are read here, and not run.

A pack describes, and has only the vocabulary to do it with. A site makes a land out of maps and shapes, so it
has two libraries more.
"""

import ast
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

# From the standard library only what serves type hints. Whatever else a pack needs belongs in the vocabulary.
PACK_IMPORTS = ("townkit.author", "packs", "__future__", "typing")

# A site is not a description but the making of a land: maps of numbers, and shapes. A `Ground` is given in
# these two libraries. The heavier work over maps comes from the vocabulary, for sites too. A feature of its
# own, such as a channel, is a frozen dataclass, as all features are (5b.2), so a site has `dataclasses` too.
SITE_IMPORTS = ("numpy", "shapely", "dataclasses")

# These ask `site.has(...)` and never name a site. It also keeps the two libraries out of their reach.
NOT_ABOUT_SITES = ("packs/cultures/", "packs/traditions/", "packs/contexts/")


class Import(NamedTuple):
    line: int
    name: str
    """In full: `from townkit import model` is `townkit.model`."""


def is_within(name: str, packages: tuple[str, ...]) -> bool:
    """Whether a dotted name is one of these packages, or something inside one."""
    return any(name == package or name.startswith(package + ".") for package in packages)


def imported_names(code: str, module: str) -> Iterator[Import]:
    """Every name a module imports. `module` is its path from the root of the project."""
    package = module.split("/")[:-1]
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield Import(node.lineno, alias.name)
        elif isinstance(node, ast.ImportFrom):
            # One dot is the package of the module itself, and each further dot is one package up.
            above = package[: len(package) - node.level + 1] if node.level else []
            origin = [*above, node.module] if node.module else above
            for alias in node.names:
                yield Import(alias.lineno, ".".join([*origin, alias.name]))


def imports_outside_vocabulary(code: str, module: str) -> list[Import]:
    """Every import that a pack may not make."""
    allowed = (*PACK_IMPORTS, *SITE_IMPORTS) if module.startswith("packs/sites/") else PACK_IMPORTS
    refused = ("packs.sites",) if module.startswith(NOT_ABOUT_SITES) else ()
    return [
        one
        for one in imported_names(code, module)
        if not is_within(one.name, allowed) or is_within(one.name, refused)
    ]


# ---- The files of a scenario


def file_of(module: str) -> Path | None:
    """The file of a module, without importing it."""
    below = Path(*module.split("."))
    for folder in map(Path, sys.path):
        for path in (folder / below.with_suffix(".py"), folder / below / "__init__.py"):
            if path.is_file():
                return path
    return None


def files_of(module: str) -> dict[str, Path]:
    """The file of a module, and of all that it imports from packs, by their path from the root."""
    found: dict[str, Path] = {}
    left = [module]
    while left:
        name = left.pop()
        path = file_of(name)
        if path is None or path in found.values():
            continue
        ending = "/__init__.py" if path.name == "__init__.py" else ".py"
        within = name.replace(".", "/") + ending
        found[within] = path
        try:
            imported = [one.name for one in imported_names(path.read_text(encoding="utf-8"), within)]
        except SyntaxError:
            continue
        # The last part may be a module, or a name inside one.
        from_packs = [one for one in imported if is_within(one, ("packs",))]
        left += [*from_packs, *(one.rpartition(".")[0] for one in from_packs)]
    return found
