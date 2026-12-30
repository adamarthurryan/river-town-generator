"""`describe`: the vocabulary as text, for whoever writes a culture, a context or a scenario.

    python -m townkit describe

It is made from the classes, so it says what is so. What a class is comes from the first paragraph of its
docstring, what a number is from its `param`, and what an attribute is from the text below it. Only the order
of the parts, and the few lines at the top, are written here.
"""

import ast
import inspect
import textwrap
from collections.abc import Collection
from dataclasses import MISSING, Field, fields
from functools import cache
from pathlib import Path
from typing import Any, get_args

from townkit import author
from townkit.common.beginning import SENTENCES
from townkit.common.centres import CentreKind
from townkit.common.fields import fields_of_every_town
from townkit.common.outbuildings import Outbuilding
from townkit.kernel.capabilities import Capability
from townkit.kernel.hints import in_words
from townkit.kernel.params import Parameter, Parameters, parameters_of
from townkit.model.actors import ActorSort
from townkit.model.projects import Project
from townkit.model.works import LongProject

from .imports import file_of

INTRODUCTION = """\
A pack is Python that describes. It imports `townkit.author` and other packs, and nothing else but `typing`.
- A culture is a function in `packs/cultures/`: it is handed the site, and gives a `Culture`. What fits only
  some lands stands under an `if site.has(FLOW):`.
- A tradition is a function in `packs/traditions/` that several cultures call: `add_to(c, site)`. What is
  of the region, such as names or how many one serves, the culture hands it by keyword.
- A context is a `Context`, in `packs/contexts/`. It is for any land and any people.
- A scenario is a file in `packs/scenarios/`, with one `scenario = Scenario(...)`.
- To change what another pack says: `c.change(THING, number=...)` on a culture, and
  `changed(context, THING, number=...)` on anything else. THING is the object itself, imported from its pack.
All is given by keyword. What has no default must be given. `guess(3)` marks a number without a source, and
`source(3, "ideas/note.md, part")` says where one is from. Round a pair it is `guess((7, 12))`. A marked
number can be reckoned with, and what comes of it keeps the mark: `guess(5) / (0.004 * serves)` is a guess.
`float(...)` gives the plain number.
Lines have 110 characters at most: `ruff format` and `ruff check` see to that.
A sentence is a plain fact. In braces it may name what is listed under `sentences may name`, and nothing else.
Why a place was chosen is recorded and worded without you, so most packs leave `because_of` out.
Then run `python -m townkit check <scenario>`, and when it is clean `try` (what came of a few towns, as text),
`look` (a picture to open) and `explain` (why a thing stands where it does): each has `--help`. `--as tanner`
shows where a craft would live. `grow` writes a town to a file for the viewers, with all its years.
A pattern to copy: `tests/author/hamlet.py`.
"""

PARTS: dict[str, tuple[object, ...]] = {
    "A scenario": (author.Scenario, author.MapSize),
    "A culture": (
        author.Culture,
        author.changed,
        author.Material,
        author.Walking,
        author.Errand,
        author.LandValue,
        author.TownName,
        author.Farmland,
        author.Fire,
    ),
    "Who is there": (
        ActorSort,
        author.Wayfarers,
        author.Households,
        author.Craft,
        author.Emission,
        author.Body,
    ),
    "What they do": (
        Project,
        LongProject,
        author.WearRoad,
        author.FindHeart,
        author.TakePlot,
        author.Buys,
        author.Strips,
        author.Courtyards,
        author.BuildHouse,
        author.FrontHouse,
        author.CourtyardHouse,
        Outbuilding,
        author.FillYard,
        author.WorkYard,
        author.SpanLane,
        author.Split,
        author.JoinPlots,
        author.CutLane,
        author.WidenStreet,
        author.BackToField,
        author.FoundCompound,
        author.Yard,
        author.CompoundBuilding,
        author.Booths,
        author.ShopStreet,
        author.LetShops,
        author.ShopTrade,
        author.Stronghold,
        author.OpenSquare,
        author.BuildBridge,
        author.Draws,
        author.Enclose,
        author.OpenGate,
        author.TakeDown,
        author.TearDown,
        author.BuildQuay,
    ),
    "What else they want": (
        author.Aim,
        author.Given,
        author.above,
        author.at_least,
        author.households,
        author.few_free_places,
        author.busy_streets,
        author.nobody_uses,
        author.unserved,
        author.empty_shops,
        author.none_stands,
        author.stands,
        author.below,
        author.stood_for,
        author.gone_for,
        author.never_gone,
        author.ungated_streets,
        author.no_quay_serves,
    ),
    "The times": (
        author.Context,
        author.Dated,
        author.Era,
        author.Growth,
        author.Route,
        author.Arrivals,
        author.Depopulation,
    ),
}
"""What is described, and in which order. Of a base, what is said there is not said again below it."""


def describe() -> str:
    described = [one for some in PARTS.values() for one in some]
    parts = [INTRODUCTION]
    for title, some in PARTS.items():
        parts.append(f"## {title}\n")
        parts += [
            about_class(one, described) if isinstance(one, type) else about_function(one) for one in some
        ]
    return "\n".join([*parts, about_fields(), about_capabilities(), about_sentences(), about_packs()])


# ---- A class


def about_class(cls: type, described: Collection[object]) -> str:
    bases = [base for base in cls.__mro__[1:] if base in described]
    said = {one.name: one for base in bases for one in fields(base)}
    lines = [f"### {cls.__name__}{f' ({bases[0].__name__})' if bases else ''}", first_paragraph(cls)]
    seldom: list[str] = []
    for one in fields(cls):
        # Of what a base has too, only a default of its own is news.
        if one.name in said and said[one.name].default is one.default:
            continue
        if not is_for_a_pack(one, described):
            continue
        if one.name in getattr(cls, "seldom_set", ()) and isinstance(one.default, Parameter):
            seldom.append(f"{one.name} {plain(one.default.default)} {one.default.unit}")
            continue
        lines.append(about_attribute(one, "" if one.name in said else texts_below(cls).get(one.name, "")))
        lines[-1] += ways_to_give(one, described)
    if seldom:
        lines.append(f"- seldom set, each with its meaning in the code: {', '.join(seldom)}")
    if issubclass(cls, Project):
        lines += [
            f"- weighs also `{one.name}`, {plain(one.weight)} if `needs` does not say: {one.meaning}. "
            f'Its name for readers: "{one.measures}"'
            for one in cls.own
        ]
        lines += [
            f"- weighs also the field `{name}`, {plain(weight)} if `needs` does not say"
            for name, weight in cls.by_default.items()
        ]
        lines += [f"- sentences may name {{{name}}}: {meaning}" for name, meaning in cls.quotes.items()]
    if not issubclass(cls, ActorSort | Project):
        lines += [
            about_function(one, a_method=True)
            for name, one in vars(cls).items()
            if name in ("add", "change", "find")
        ]
    return "\n".join([*lines, ""])


def is_for_a_pack(one: Field[Any], described: Collection[object]) -> bool:
    """Not if it has a default of a class that is not in the vocabulary, such as how people walk."""
    return not isinstance(one.default, Parameters) or type(one.default) in described


def ways_to_give(one: Field[Any], described: Collection[object]) -> str:
    """What the vocabulary has of a class that is not described itself, such as a plot form."""
    classes = [part for part in (one.type, *get_args(one.type)) if isinstance(part, type)]
    fit = [
        other.__name__
        for part in classes
        if part not in described and issubclass(part, Parameters)
        for other in described
        if isinstance(other, type) and issubclass(other, part)
    ]
    return f". There is {' and '.join(fit)}" if fit else ""


def about_attribute(one: Field[Any], text: str) -> str:
    if isinstance(one.default, Parameter):
        return about_number(one.default)
    default = ""
    if one.default is not MISSING:
        default = f" = {one.default!r}" if isinstance(one.default, str | tuple | None) else " (has a default)"
    elif one.default_factory is not MISSING:
        default = " = {}"
    return f"- {one.name}: {in_words(one.type)}{default}{f'. {text}' if text else ''}"


def about_number(one: Parameter) -> str:
    limits = "" if one.range == "any number" else f" ({one.range})"
    unit = f"{one.unit} (guess)" if one.guess else one.unit
    return f"- {one.name}: {in_words(one.hint)} = {plain(one.default)} {unit}: {one.meaning}{limits}"


def plain(value: object) -> str:
    """A number, or a few, without a long tail."""
    mark: Any = getattr(value, "value", value)
    if isinstance(mark, tuple):
        numbers: tuple[object, ...] = mark
        return f"({', '.join(map(plain, numbers))})"
    return f"{mark:.4g}" if isinstance(mark, float) else str(mark)


@cache
def texts_below(cls: type) -> dict[str, str]:
    """The text that stands below each attribute, in the class or in one of its bases."""
    found: dict[str, str] = {}
    for one in reversed(cls.__mro__):
        if one is Parameters or not issubclass(one, Parameters):
            continue
        [body] = ast.parse(textwrap.dedent(inspect.getsource(one))).body
        lines = body.body if isinstance(body, ast.ClassDef) else []
        for line, below in zip(lines, lines[1:], strict=False):
            if isinstance(line, ast.AnnAssign) and isinstance(line.target, ast.Name):
                if isinstance(below, ast.Expr) and isinstance(below.value, ast.Constant):
                    found[line.target.id] = on_one_line(str(below.value.value))
    return found


def first_paragraph(one: object) -> str:
    return on_one_line((inspect.getdoc(one) or "").split("\n\n")[0])


def on_one_line(text: str) -> str:
    return " ".join(text.split())


# ---- The rest


def about_function(one: Any, *, a_method: bool = False) -> str:  # noqa: ANN401
    if not callable(one):  # a view, such as `households`
        return f"### {one.name}\nA measure of the town, for `at_least`.\n"
    given = [str(each).split(":")[0] for each in inspect.signature(one).parameters.values()]
    head = f"{one.__name__}({', '.join(name for name in given if name != 'self')})"
    return f"- .{head}: {first_paragraph(one)}" if a_method else f"### {head}\n{first_paragraph(one)}\n"


def about_fields() -> str:
    """Those of one class together, for they differ only in the centre."""
    lines = [
        "## Fields\n",
        "What `needs` can weigh, with where each runs from and to. A weight below 0 keeps away from it. "
        "One that needs a centre is refused by `check` if nobody here makes a centre of that kind. The "
        "numbers under a field say how far it reaches, and a pack cannot set them. What fades has a third "
        "left at its `reach`, and a twentieth at three times that.",
    ]
    names: dict[type, list[str]] = {}
    for field in fields_of_every_town():
        names.setdefault(type(field), []).append(field.name)
    for field in fields_of_every_town():
        if field.name == names[type(field)][0]:
            low, high = field.runs
            of_land = [
                word
                for word in author.__all__
                if getattr(author, word) in field.requires
                and not isinstance(getattr(author, word), CentreKind)
            ]
            needs = (
                f". Needs {', '.join(of_land)}" if of_land else ". Needs a centre" if field.requires else ""
            )
            whose = ", ".join(names[type(field)])
            lines.append(f"- {whose}: {field.meaning}. From {low:g} to {high:g}{needs}")
            most, _ = field.unit.written(high, low)
            lines.append(f'  - a reader sees "{field.measures}: {most}"')
            lines += [
                f"  - {one.name}: {plain(one.default)} {one.unit}, {one.meaning}"
                for one in parameters_of(field)
            ]
    return "\n".join([*lines, ""])


def about_capabilities() -> str:
    lines = ["## What a site can have\n", "For `site.has(...)`."]
    centres = [
        "## Kinds of centre\n",
        "For `Errand(to=...)`, `centre_of` of a compound or a market, and `unserved`. The fields "
        "`near.trade` and `walk.trade` are of one. A pack may make a kind of its own, such as "
        '`CentreKind("centre.baths", "a bathhouse")`. It has no field, but people walk to it and can be '
        "unserved by it. A compound of two kinds serves those who seek either, and `unserved` counts every "
        "centre of the first kind of its compound, whatever else it is.",
    ]
    for name in author.__all__:
        one = getattr(author, name)
        if isinstance(one, Capability):
            (centres if isinstance(one, CentreKind) else lines).append(
                f"- {name}: '{one.name}', {one.meaning}"
            )
    lines.append(f"`site.climate` is {in_words(author.Climate)}.")
    return "\n".join([*lines, "", *centres, ""])


def about_sentences() -> str:
    lines = [f"- {key}: {sentence}" for key, sentence in SENTENCES.items()]
    return "\n".join(["## Sentences that `words` of a culture can replace\n", *lines, ""])


PACKS = "## The packs there are"
"""The title of the last part. It grows with each pack, so it is not counted against the length."""


def about_packs() -> str:
    """The first paragraph of each file, and what can be called there with nothing, or with the site. A pack
    that is a folder, such as a culture with files of its own beside it, is its `__init__.py`."""
    lines = [f"{PACKS}\n"]
    package = file_of("packs")
    root = package.parent.parent if package else Path()
    for path in sorted(package.parent.rglob("*.py")) if package else []:
        # packs/cultures/__init__.py is a folder of packs, and packs/cultures/maghreb/__init__.py a pack.
        if path.name != "__init__.py" or len(path.relative_to(root).parts) > 3:
            lines += about_pack(path, root)
    return "\n".join([*lines, ""])


def about_pack(path: Path, root: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    title = on_one_line((ast.get_docstring(tree) or "").split("\n\n")[0])
    parts = path.relative_to(root).with_suffix("").parts
    lines = [f"- {'.'.join(parts[:-1] if path.name == '__init__.py' else parts)}: {title}"]
    for one in tree.body:
        if isinstance(one, ast.FunctionDef):
            needed = [each.arg for each in one.args.args]
            choices = [each.arg for each in one.args.kwonlyargs]
            if needed in ([], ["site"]) and None not in one.args.kw_defaults:
                given = ", ".join([*needed, *(f"{name}=..." for name in choices)])
                about = on_one_line((ast.get_docstring(one) or "").split("\n\n")[0])
                lines.append(f"  - {one.name}({given})" + (f": {about}" if about else ""))
    return lines
