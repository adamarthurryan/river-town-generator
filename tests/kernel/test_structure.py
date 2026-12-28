"""Three rules about who may know what, read from the syntax tree of every module in townkit/ and packs/.

1. The kernel and the ground know nothing of towns: not by import, and not by word.
2. A pack imports the vocabulary in townkit.author, and other packs. A site imports numpy and shapely too, to
   make its land. Cultures, traditions and contexts do not import sites.
3. A process and the times are never handed the world.

The packages are nearly empty at first, so each rule is also tried on planted code, some of it at fault.
"""

import ast
import re
from collections.abc import Iterator, Sequence
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]


def modules_in(*folders: str) -> list[str]:
    """Every module in these folders, as a path from the root of the project."""
    return sorted(
        path.relative_to(ROOT).as_posix() for folder in folders for path in (ROOT / folder).rglob("*.py")
    )


def source(module: str) -> str:
    return (ROOT / module).read_text(encoding="utf-8")


def is_within(name: str, packages: tuple[str, ...]) -> bool:
    """Whether a dotted name is one of these packages, or something inside one."""
    return any(name == package or name.startswith(package + ".") for package in packages)


def imported_names(code: str, module: str) -> Iterator[tuple[int, str]]:
    """Every name a module imports, in full, and its line. `from townkit import model` is `townkit.model`."""
    package = module.split("/")[:-1]
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            # One dot is the package of the module itself, and each further dot is one package up.
            above = package[: len(package) - node.level + 1] if node.level else []
            origin = [*above, node.module] if node.module else above
            for alias in node.names:
                yield node.lineno, ".".join([*origin, alias.name])


def test_every_package_is_read() -> None:
    folders = {module.rpartition("/")[0] for module in modules_in("townkit", "packs")}
    assert {"townkit/kernel", "townkit/ground", "packs/cultures", "packs/contexts"} <= folders


# ---- 1. The kernel and the ground know nothing of towns

OUR_PACKAGES = ("townkit", "packs", "rivertown")

# What each may import of our own code. A bare `import townkit` is refused too, since it reaches everything.
OWN_IMPORTS = {
    "townkit/kernel": ("townkit.kernel",),
    "townkit/ground": ("townkit.ground", "townkit.kernel"),
}

# Words for what is in a town. Plurals are found too. Left out are words that code, geometry or the land need
# in another sense: block, court, damage, field, home, landing, lot, path, port, quarter, row, square, trace,
# way, well. A reviewer must watch for those. River, sea, shore and ford are left out because they are ground.
TOWN_WORDS = frozenset(
    """
    town city village hamlet suburb
    plot road street lane alley marketplace courtyard compound
    house building hall shop workshop warehouse inn mill barn cottage palace
    market wall gate tower castle moat rampart bridge quay wharf
    church chapel mosque temple monastery cemetery school bath hospital
    household inhabitant resident citizen merchant craftsman ruler
    parish commune guild
    """.split()
)


def words_in(text: str) -> list[str]:
    """The words of a name or a text, in lower case. `cutLane`, `cut_lane` and `cut lane` give the same."""
    return [word.lower() for word in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+", text)]


def is_town_word(word: str) -> bool:
    singulars = {word, word.removesuffix("s"), word.removesuffix("es"), re.sub("ies$", "y", word)}
    return not TOWN_WORDS.isdisjoint(singulars)


def texts_of(node: ast.AST) -> Iterator[str]:
    """Every name and text a node of the syntax tree holds itself. Comments are not in the tree."""
    for _, value in ast.iter_fields(node):
        for part in value if isinstance(value, list) else [value]:
            if isinstance(part, str):
                yield part


def town_words(code: str, module: str) -> list[str]:
    """Every town word in the name of a module, in its names and in its texts, but for docstrings."""
    tree = ast.parse(code)
    # A text that stands alone as a statement is a docstring, or does the work of one.
    docstrings = {id(node.value) for node in ast.walk(tree) if isinstance(node, ast.Expr)}
    found = [f"{module}: {word}" for word in words_in(module) if is_town_word(word)]
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and id(node) in docstrings:
            continue
        for text in texts_of(node):
            line = getattr(node, "lineno", "?")
            found += [f"{module}, line {line}: {word}" for word in words_in(text) if is_town_word(word)]
    return found


def imports_beyond(code: str, module: str) -> list[str]:
    """Every import of our own code that the kernel or the ground may not make."""
    allowed = next(names for folder, names in OWN_IMPORTS.items() if module.startswith(folder + "/"))
    return [
        f"{module}, line {line}: {name}"
        for line, name in imported_names(code, module)
        if is_within(name, OUR_PACKAGES) and not is_within(name, allowed)
    ]


@pytest.mark.parametrize("module", modules_in(*OWN_IMPORTS))
def test_the_kernel_and_the_ground_import_nothing_above_them(module: str) -> None:
    assert not imports_beyond(source(module), module)


@pytest.mark.parametrize("module", modules_in(*OWN_IMPORTS))
def test_the_kernel_and_the_ground_have_no_word_for_a_town(module: str) -> None:
    assert not town_words(source(module), module)


@pytest.mark.parametrize(
    ("module", "code"),
    [
        ("townkit/kernel/world.py", "import townkit.model.actors"),
        ("townkit/kernel/world.py", "import townkit"),
        ("townkit/kernel/world.py", "from townkit import model"),
        ("townkit/kernel/world.py", "from townkit import *"),
        ("townkit/kernel/world.py", "from townkit.common import wear"),
        ("townkit/kernel/world.py", "from ..author import param"),
        ("townkit/kernel/world.py", "from .. import model"),
        ("townkit/kernel/__init__.py", "from ..model import actors"),
        ("townkit/kernel/deep/world.py", "from ...model import actors"),
        ("townkit/kernel/world.py", "from packs.sites import river"),
        ("townkit/kernel/world.py", "from rivertown import land"),
        ("townkit/kernel/world.py", "from townkit.ground import features"),
        ("townkit/kernel/world.py", "def late():\n    from townkit import model"),
        ("townkit/ground/features.py", "from townkit import kernel, model"),
    ],
)
def test_a_planted_import_is_caught(module: str, code: str) -> None:
    assert imports_beyond(code, module)


@pytest.mark.parametrize(
    ("module", "code"),
    [
        ("townkit/kernel/world.py", "import numpy as np\nfrom shapely import Polygon"),
        ("townkit/kernel/world.py", "from . import clock\nfrom .records import Record"),
        ("townkit/kernel/world.py", "from townkit.kernel.clock import Clock"),
        ("townkit/kernel/__init__.py", "from .clock import Clock"),
        ("townkit/ground/features.py", "from townkit.kernel import world\nfrom ..kernel import clock"),
    ],
)
def test_an_import_from_below_passes(module: str, code: str) -> None:
    assert not imports_beyond(code, module)


@pytest.mark.parametrize(
    "code",
    [
        "road = 1",
        "ROAD_WIDTH = 4.0",
        "class StreetView: ...",
        "class HTTPGate: ...",
        "def cut_lane(): ...",
        "def find(plots): ...",
        "find(near_market=True)",
        "thing.walls",
        "from shapely import something as house",
        "KINDS = ['thing', 'building']",
        "title = f'the {name} by the gate'",
        "kinds = {'churches': 1, 'cities': 2}",
        "def find():\n    global market",
    ],
)
def test_a_planted_town_word_is_caught(code: str) -> None:
    assert town_words(code, "townkit/kernel/world.py")


def test_a_town_word_as_the_name_of_a_module_is_caught() -> None:
    assert town_words("", "townkit/ground/roads.py")


@pytest.mark.parametrize(
    "code",
    [
        "class Thing:\n    actor: str\n    process: str\n    condition: float\n    centre: int",
        "from townkit.kernel import world",
        "'''Not a word about a road.'''\n# nor of a street\nclass Thing:\n    '''No house.'''",
        "class Thing:\n    end: int\n    '''The year a house ends.'''",
        "broadcast = aggregate = waller = 'delegate'",
        "from dataclasses import field",
    ],
)
def test_code_without_town_words_passes(code: str) -> None:
    assert not town_words(code, "townkit/kernel/world.py")


# ---- 2. A pack imports the vocabulary, and other packs

# From the standard library only what serves type hints. Whatever else a pack needs belongs in the vocabulary.
PACK_IMPORTS = ("townkit.author", "packs", "__future__", "typing")

# A site is not a description but the making of a land: maps of numbers, and shapes. A `Ground` is given in
# these two libraries. The heavier work over maps comes from the vocabulary, for sites too.
SITE_IMPORTS = ("numpy", "shapely")

# These ask `site.has(...)` and never name a site. It also keeps the two libraries out of their reach.
NOT_ABOUT_SITES = ("packs/cultures/", "packs/traditions/", "packs/contexts/")


def imports_outside_vocabulary(code: str, module: str) -> list[str]:
    allowed = (*PACK_IMPORTS, *SITE_IMPORTS) if module.startswith("packs/sites/") else PACK_IMPORTS
    refused = ("packs.sites",) if module.startswith(NOT_ABOUT_SITES) else ()
    return [
        f"{module}, line {line}: {name}"
        for line, name in imported_names(code, module)
        if not is_within(name, allowed) or is_within(name, refused)
    ]


@pytest.mark.parametrize("module", modules_in("packs"))
def test_a_pack_imports_only_the_vocabulary_and_packs(module: str) -> None:
    assert not imports_outside_vocabulary(source(module), module)


@pytest.mark.parametrize(
    "code",
    [
        "import numpy as np",
        "import os",
        "import random",
        "import townkit",
        "from townkit import *",
        "from townkit import author, model",
        "from townkit.kernel.world import World",
        "from townkit.authority import Culture",
        "from rivertown import people",
        "from ...townkit import kernel",
        "def late():\n    from shapely import Point",
    ],
)
def test_a_planted_import_in_a_pack_is_caught(code: str) -> None:
    assert imports_outside_vocabulary(code, "packs/cultures/roman.py")


@pytest.mark.parametrize(
    "code",
    [
        "from __future__ import annotations\nfrom typing import Final",
        "from townkit import author",
        "from townkit.author import Culture, Households",
        "import townkit.author as author",
        "from packs.traditions import waterside",
        "from . import projects",
        "from ..traditions.waterside import quays",
    ],
)
def test_what_a_pack_may_import_passes(code: str) -> None:
    assert not imports_outside_vocabulary(code, "packs/cultures/roman.py")


LAND_LIBRARIES = "import numpy as np\nfrom shapely import LineString\nfrom shapely.ops import unary_union"


@pytest.mark.parametrize("module", ["packs/sites/river.py", "packs/sites/oasis/channels.py"])
def test_a_site_may_import_numpy_and_shapely(module: str) -> None:
    assert not imports_outside_vocabulary(LAND_LIBRARIES, module)


@pytest.mark.parametrize("folder", ["cultures", "traditions", "contexts", "scenarios"])
def test_no_other_pack_may(folder: str) -> None:
    assert len(imports_outside_vocabulary(LAND_LIBRARIES, f"packs/{folder}/planted.py")) == 3


@pytest.mark.parametrize(
    "code",
    [
        "import os",
        "import random",
        "import scipy",
        "from skimage import graph",
        "from townkit.ground import site",
    ],
)
def test_a_planted_import_in_a_site_is_caught(code: str) -> None:
    assert imports_outside_vocabulary(code, "packs/sites/river.py")


@pytest.mark.parametrize("folder", ["cultures", "traditions", "contexts"])
@pytest.mark.parametrize("code", ["from packs.sites import river", "from ..sites.river import np"])
def test_what_is_not_about_sites_may_not_import_one(folder: str, code: str) -> None:
    assert imports_outside_vocabulary(code, f"packs/{folder}/planted.py")


def test_a_scenario_may_import_a_site() -> None:
    assert not imports_outside_vocabulary("from packs.sites import river", "packs/scenarios/planted.py")


def test_the_hand_made_sites_need_no_more_than_a_site_may_import() -> None:
    assert not imports_outside_vocabulary(source("tests/ground/hand_made_sites.py"), "packs/sites/planted.py")


# ---- 3. A process and the times are never handed the world

BLIND_BASES = {"Process", "Context", "Shock", "Course"}
WAYS_TO_THE_WORLD = {"World", "Ask", "Transaction"}
"""Whoever holds one of these can see all that stands."""


def last_name(node: ast.expr) -> str:
    """The name of a base class. `Process`, `model.Process` and `Process[Rain]` are all Process."""
    if isinstance(node, ast.Subscript):
        return last_name(node.value)
    if isinstance(node, ast.Attribute):
        return node.attr
    return node.id if isinstance(node, ast.Name) else ""


@cache
def classes_of(code: str) -> tuple[ast.ClassDef, ...]:
    return tuple(node for node in ast.walk(ast.parse(code)) if isinstance(node, ast.ClassDef))


def classes_in(*codes: str) -> list[ast.ClassDef]:
    return [one for code in codes for one in classes_of(code)]


def names_any(annotation: ast.expr | None, names: set[str]) -> bool:
    """Whether a type hint has one of these in it anywhere, also as part of another type or as a text."""
    if annotation is None:
        return False
    texts = [text for node in ast.walk(annotation) for text in texts_of(node)]
    return any(word in names for text in texts for word in re.findall(r"\w+", text))


def is_handed_or_holds(owner: ast.ClassDef, names: set[str]) -> bool:
    """Whether a class has an attribute of one of these types, or is made with one."""
    held = [node.annotation for node in owner.body if isinstance(node, ast.AnnAssign)]
    for method in owner.body:
        if isinstance(method, ast.FunctionDef) and method.name == "__init__":
            held += [node.annotation for node in ast.walk(method.args) if isinstance(node, ast.arg)]
    return any(names_any(annotation, names) for annotation in held)


def with_all_that_follow(first: set[str], classes: list[ast.ClassDef], *, holders: bool) -> set[str]:
    """These names, the classes that build on them, and those that build on those. With `holders` also the
    classes that have one of them in an attribute."""
    found = set(first)
    while True:
        more = {
            one.name
            for one in classes
            if not found.isdisjoint(map(last_name, one.bases)) or (holders and is_handed_or_holds(one, found))
        }
        if more <= found:
            return found
        found |= more


def handed_the_world(code: str, module: str, others: Sequence[str] = ()) -> list[str]:
    """Every parameter by which a method of a process or of the times would get the world, or an object that
    holds it. `others` are the modules where its bases and what it is handed may be."""
    found: list[str] = []
    classes = classes_in(code, *others)
    blind = with_all_that_follow(BLIND_BASES, classes, holders=False)
    ways = with_all_that_follow(WAYS_TO_THE_WORLD, classes, holders=True)
    for owner in classes_in(code):
        if owner.name not in blind:
            continue
        for method in owner.body:
            if not isinstance(method, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            for parameter in ast.walk(method.args):
                if not isinstance(parameter, ast.arg):
                    continue
                if parameter.arg == "world" or names_any(parameter.annotation, ways):
                    found.append(f"{module}, line {parameter.lineno}: {owner.name}.{method.name}")
    return found


def all_code() -> tuple[str, ...]:
    return tuple(map(source, [*modules_in("townkit", "packs"), TOYS]))


TOYS = "tests/model/toy_times.py"
"""Written as a pack would be: the first processes and shocks there are."""


@pytest.mark.parametrize("module", [*modules_in("townkit", "packs"), TOYS])
def test_no_process_or_context_is_handed_the_world(module: str) -> None:
    assert not handed_the_world(source(module), module, all_code())


def test_the_rule_finds_the_real_classes() -> None:
    classes = classes_in(*all_code())
    blind = with_all_that_follow(BLIND_BASES, classes, holders=False)
    assert blind & {one.name for one in classes} >= {
        "Process",
        "Context",
        "RestlessBank",
        "Fire",
        "Plague",
        "Dated",
    }
    ways = with_all_that_follow(WAYS_TO_THE_WORLD, classes, holders=True)
    assert ways >= {"Eyes", "Outlook", "Case", "Run", "Times"}
    assert ways.isdisjoint({"Ground", "Fabric", "Piece", "Measures", "Clock", "GroundChange"})


@pytest.mark.parametrize(
    ("code", "other"),
    [
        ("class Flood(River):\n    def step(self, sees: World): ...", "class River(Process): ..."),
        (
            "class Flood(River):\n    def step(self, sees: World): ...",
            "class Water(Process[Ground]): ...\nclass River(Water): ...",
        ),
        ("class Flood(Process):\n    def step(self, sees: Sight): ...", "class Sight:\n    all: World"),
        ("class Flood(Process):\n    def step(self, sees: Ask): ...", ""),
        ("class Plague(Shock):\n    def strike(self, state, town: Eyes): ...", "class Eyes:\n    ask: Ask"),
        (
            "class Plague(Shock):\n    def strike(self, state, town: Handed): ...",
            "class Eyes:\n    ask: Ask\nclass Handed:\n    def __init__(self, eyes: Eyes): ...",
        ),
    ],
)
def test_a_world_by_a_way_round_is_caught(code: str, other: str) -> None:
    assert handed_the_world(code, "packs/contexts/planted.py", [other])


@pytest.mark.parametrize(
    "code",
    [
        "class Flood(Process):\n    def step(self, world): ...",
        "class Flood(Process):\n    def step(self, ground, clock, stream, *, world=None): ...",
        "class Flood(Process):\n    def step(self, land: World): ...",
        "class Flood(model.Process):\n    def step(self, land: kernel.World): ...",
        "class Flood(Process[Rain]):\n    def step(self, land: 'World | None'): ...",
        "class Flood(Process):\n    def __init__(self, *lands: list[World]): ...",
        "class Europe(Named, Context):\n    def shocks(self, measures, year, **world): ...",
        "class Europe(Context):\n    async def shocks(self, world, /): ...",
    ],
)
def test_a_planted_world_is_caught(code: str) -> None:
    assert handed_the_world(code, "packs/contexts/planted.py")


@pytest.mark.parametrize(
    "code",
    [
        "class Flood(Process):\n    def step(self, ground: Ground, clock: Clock, stream: Generator): ...",
        "class Europe(Context):\n    def shocks(self, measures: Measures, year: int): ...",
        "class Europe(Context):\n    def shocks(self, measures: WorldMeasures): ...",
        "class Ruler(Actor):\n    def wants(self, world: World): ...",
        "def turn(world: World, process: Process): ...",
    ],
)
def test_what_does_not_get_the_world_that_way_passes(code: str) -> None:
    assert not handed_the_world(code, "packs/contexts/planted.py")
