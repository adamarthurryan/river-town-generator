"""The numbers and pictures of review R3.d. Run them in this order, for `towns` grows what the others read.

python planning/reviews/r3d-trial/trials.py towns        # three towns by each generator, to looks/r3d/: 2 min
python planning/reviews/r3d-trial/trials.py villages     # how many live where, and villages.png
python planning/reviews/r3d-trial/trials.py explain      # five houses
python planning/reviews/r3d-trial/trials.py code         # a project beside what it came from, and all code
python planning/reviews/r3d-trial/trials.py speed        # where the time goes, and larger towns
node planning/reviews/r3d-trial/viewer.cjs               # viewer.png: the same towns in today's viewer
"""

import ast
import cProfile
import json
import pstats
import subprocess
import sys
import time
import warnings
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
from shapely import LineString, Point, Polygon

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from packs.contexts import medieval_europe  # noqa: E402
from packs.scenarios.rivertown import scenario  # noqa: E402
from rivertown import scenario as old_scenario  # noqa: E402
from rivertown.export import export  # noqa: E402
from rivertown.town import Town  # noqa: E402
from townkit.author import Growth, guess  # noqa: E402
from townkit.author.explain import explain  # noqa: E402
from townkit.author.growing import grow  # noqa: E402
from townkit.author.picture import CRAFT, HOUSE, LANE, Scene, draw, save_sheet, town_scene  # noqa: E402
from townkit.author.saving import save_town  # noqa: E402
from townkit.author.scenario import Scenario, put_together  # noqa: E402
from townkit.common.households import Household  # noqa: E402
from townkit.common.kinds import Plot  # noqa: E402
from townkit.kernel.params import made_anew  # noqa: E402

SEEDS = (1, 2, 3)
FOLDER = ROOT / "looks" / "r3d"
"""Git leaves it out."""
YEARS = (1000, 1050, 1100, 1150, 1200, 1250, 1300, 1400, 1500, 1600, 1750)
DATES = (1150, 1300)
"""For the pictures: a hamlet, and a village."""
type Row = dict[str, Any]


# ---- The towns


def new_town(seed: int) -> str:
    began = time.perf_counter()
    run = grow(scenario, seed, scenario.last)
    grown = time.perf_counter()
    save_town(run, put_together(scenario), FOLDER / f"new-{seed}.json")
    return f"new {seed}: grown in {grown - began:.1f} s, saved in {time.perf_counter() - grown:.1f} s"


def old_town(seed: int) -> str:
    began = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        town: Any = Town(seed, 0, old_scenario.load(str(ROOT / "scenarios" / "rivertown.toml"))).run()
    grown = time.perf_counter()
    export(town, str(FOLDER / f"old-{seed}.json"), "", {})
    return f"old {seed}: grown in {grown - began:.1f} s, saved in {time.perf_counter() - grown:.1f} s"


def towns() -> None:
    """One after the other, so that the times can be compared."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    for seed in SEEDS:
        print(new_town(seed), old_town(seed), sep="\n", flush=True)
    files = [str(FOLDER / f"new-{seed}.json") for seed in SEEDS]
    subprocess.run([sys.executable, str(ROOT / "tests" / "rules.py"), *files], check=True)


# ---- The villages, read from the files


def rows_of(which: str, seed: int) -> list[Row]:
    return json.loads((FOLDER / f"{which}-{seed}.json").read_text(encoding="utf-8"))


def stands(row: Row, year: int) -> bool:
    return row["start"] <= year and (row.get("end") is None or year < row["end"])


def lived_on(row: Row, year: int) -> bool:
    empty = row.get("empty") or []
    return stands(row, year) and not any(
        since <= year and (until is None or year < until) for since, until in empty
    )


def homes(rows: Iterable[Row], year: int) -> list[Row]:
    return [row for row in rows if row["kind"] == "plot" and lived_on(row, year)]


def places_of(row: Row) -> list[tuple[float, float]]:
    flat: list[float] = row["g"]
    return list(zip(flat[::2], flat[1::2], strict=True))


def year_of_size(rows: Sequence[Row], count: int) -> int:
    """The first turn in which so many live there."""
    return next((year for year in range(1000, 1751, 5) if len(homes(rows, year)) >= count), 1750)


def shape_of(rows: Sequence[Row], year: int) -> str:
    """How far the homes lie from the middle, and how much street there is that somebody lives on."""
    heart = np.array(rows[0]["heart"])
    there = homes(rows, year)
    middles = np.array([Polygon(places_of(row)).centroid.coords[0] for row in there])
    metres = np.hypot(*(middles - heart).T)
    streets = {row["road"] for row in there}
    length = sum(
        LineString(places_of(row)).length
        for row in rows
        if row.get("id") in streets and row["kind"] == "road"
    )
    area = np.median([Polygon(places_of(row)).area for row in there])
    return (
        f"{len(there):4} homes in {year}: from the middle {np.median(metres):4.0f} m, nine in ten within "
        f"{np.quantile(metres, 0.9):4.0f} m, {length / len(there):4.1f} m of street each, "
        f"plots of {area:.0f} m2"
    )


def old_scene(rows: Sequence[Row], year: int, title: str, like: Scene) -> Scene:
    here = [row for row in rows if "id" in row and stands(row, year)]
    ground = ("plot", "compound", "hall", "market")
    return replace(
        like,
        title=title,
        heart=Point(rows[0]["heart"]),
        roads=[(LineString(places_of(row)), LANE) for row in here if row["kind"] == "road"],
        plots=[Polygon(places_of(row)) for row in here if row["kind"] in ground],
        houses=[
            (Polygon(places_of(row)), CRAFT if row.get("trade") else HOUSE)
            for row in here
            if row["kind"] == "building"
        ],
        names=(),
        numbers=(),
    )


def villages() -> None:
    sheet: list[list[Any]] = []
    print("Homes in " + "".join(f"{year:>6}" for year in YEARS))
    for seed in SEEDS:
        for which in ("new", "old"):
            rows = rows_of(which, seed)
            print(f"{which} {seed}   " + "".join(f"{len(homes(rows, year)):>6}" for year in YEARS))
    for seed in SEEDS:
        world = grow(scenario, seed, scenario.last).world
        new, old = rows_of("new", seed), rows_of("old", seed)
        line: list[Any] = []
        for year in DATES:
            count = len(homes(new, year))
            then = year_of_size(old, count)
            scene = town_scene(world, f"New, seed {seed}, {year}: {count} homes", year)
            title = f"Old, seed {seed}, {then}: {len(homes(old, then))} homes"
            line += [
                draw(replace(one, numbers=()), 470, with_key=False)
                for one in (scene, old_scene(old, then, title, scene))
            ]
            print(f"seed {seed}, new: {shape_of(new, year)}\n        old: {shape_of(old, then)}")
        sheet.append(line)
    save_sheet(HERE / "villages.png", sheet)


# ---- Five houses

HOUSES = ((1, 64), (1, 170), (2, 876), (1, 1661), (1, 940))
"""Seed, and the id of the plot."""


def explain_one(house: tuple[int, int]) -> str:
    seed, plot = house
    return explain(scenario, seed, entry_id=plot)


def explain_five() -> None:
    with Pool(3) as pool:
        for text in pool.map(explain_one, HOUSES, chunksize=1):
            print(text, "\n" + "-" * 60)


# ---- Code


TAKE_A_PLOT = ["free", "settle", "blocked", "wide", "fixed", "claim", "plot", "cover", "make_slots"]
"""Methods of the old `Town` that do what `take_plot`, `plot_form` and `strips` do."""
PORTED = [
    *TAKE_A_PLOT,
    *(
        "__init__",
        "adopt",
        "now",
        "owner",
        "add",
        "close",
        "add_road",
        "join_roads",
        "pick_heart",
        "find_heart",
    ),
    *("survey", "pull", "weigh", "against", "passing", "arrives", "traffic", "arrive", "find_centres"),
    *("build", "age", "place", "resettle", "refit", "vacate", "run", "eras", "check"),
]
"""All methods whose work is done in `townkit/` by now, most of them for the simplest case."""
PORTED_ELSEWHERE = {
    "land": ("Land", "River", "offered", "make", "check", "needs"),
    "roads": None,
    "shapes": None,
    "plots": ("Frame", "Strips"),
    "fields": (
        *("field", "cells", "walk", "nearness", "distance", "traffic", "steepness", "flood", "water"),
        *("downstream", "neighbours", "density", "taste", "score", "sample", "ground", "appraise", "weigh"),
        *("known", "check"),
    ),
    "layers": None,
    "outside": None,
    "people": None,
    "export": None,
}
"""The same for the other files: the names in each, or None for the whole file."""
STAGES = {"after phase 1": "d7896b4", "after phase 2": "a3c9ce5", "after phase 3": "4359d81"}
"""The last commit of each, for how much the kernel grew."""


def own_nodes(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"))


def doing(node: ast.AST) -> Iterator[ast.AST]:
    """All nodes but type hints and docstrings, which the old code hardly has."""
    yield node
    hints = [getattr(node, "annotation", None), getattr(node, "returns", None)]
    for below in ast.iter_child_nodes(node):
        is_text = isinstance(below, ast.Expr) and isinstance(below.value, ast.Constant)
        if below not in hints and not is_text:
            yield from doing(below)


def measure(nodes: Iterable[ast.AST]) -> tuple[int, int]:
    """Statements, and how many names, numbers, texts, calls and sums there are in them. Lines will not do:
    the old code has several statements in a line of up to 250 signs."""
    every = [node for top in nodes for node in doing(top)]
    kinds = ast.Name | ast.Attribute | ast.Constant | ast.BinOp | ast.Call | ast.arg
    return sum(isinstance(one, ast.stmt) for one in every), sum(isinstance(one, kinds) for one in every)


def lines_of(path: Path) -> tuple[int, int]:
    """All lines, and those that are neither empty, nor a comment, nor in a docstring."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    left_out = {
        number for number, line in enumerate(lines, 1) if not line.strip() or line.strip().startswith("#")
    }
    for node in ast.walk(ast.parse(text)):
        if (
            isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
        ):
            left_out |= set(range(node.lineno, (node.end_lineno or node.lineno) + 1))
    return len(lines), len(lines) - len(left_out)


def count(title: str, paths: Iterable[Path]) -> None:
    some = list(paths)
    every, code = (sum(numbers) for numbers in zip(*map(lines_of, some), strict=True))
    signs = sum(len(path.read_text(encoding="utf-8")) for path in some)
    statements, parts = measure(map(own_nodes, some))
    print(f"{title:<44}{len(some):>4}{every:>8}{code:>8}{signs // 1000:>7}k{statements:>8}{parts:>8}")


def self_names(nodes: Iterable[ast.AST]) -> set[str]:
    """What of `self` is read or set."""
    return {
        node.attr
        for top in nodes
        for node in ast.walk(top)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self"
    }


def code() -> None:
    [town] = [
        node
        for node in own_nodes(ROOT / "rivertown/town.py").body
        if isinstance(node, ast.ClassDef) and node.name == "Town"
    ]
    methods = {node.name: node for node in town.body if isinstance(node, ast.FunctionDef)}
    source = (ROOT / "rivertown/town.py").read_text(encoding="utf-8").splitlines()
    for title, names in (
        ("take a plot", TAKE_A_PLOT),
        ("claim alone", ["claim"]),
        ("all that is ported", PORTED),
        ("Town, whole", list(methods)),
    ):
        some = [methods[name] for name in names]
        lines = [line for one in some for line in source[one.lineno - 1 : one.end_lineno]]
        statements, parts = measure(some)
        print(
            f"Town, {title}: {len(some)} methods, {len(lines)} lines, {sum(map(len, lines)) / 1000:.1f}k "
            f"signs, {statements} statements, {parts} parts; {len(self_names(some))} names of self"
        )
    elsewhere = 0
    for file, names in PORTED_ELSEWHERE.items():
        body = own_nodes(ROOT / f"rivertown/{file}.py").body
        some = [one for one in body if names is None or getattr(one, "name", "") in names]
        elsewhere += measure(some)[1]
    of_town = measure([methods[name] for name in PORTED])[1]
    print(f"All that is ported: {of_town} parts of Town, {elsewhere} parts of other files")
    print("claim uses of self:", ", ".join(sorted(self_names([methods["claim"]]))))
    common = ROOT / "townkit/common"
    print(f"\n{'':<44}{'files':>4}{'lines':>8}{'code':>7}{'signs':>8}{'statem.':>8}{'parts':>8}")
    count("take_plot.py", [common / "take_plot.py"])
    count("plot_form.py, strips.py", [common / "plot_form.py", common / "strips.py"])
    for folder in ("kernel", "ground", "model", "common", "author"):
        count(f"townkit/{folder}", sorted((ROOT / "townkit" / folder).glob("*.py")))
    count("townkit, all", sorted((ROOT / "townkit").rglob("*.py")))
    count("packs/sites/river.py", [ROOT / "packs/sites/river.py"])
    count(
        "packs, the rest",
        [path for path in sorted((ROOT / "packs").rglob("*.py")) if path.name != "river.py"],
    )
    count(
        "tests of the new generator",
        sorted(path for path in (ROOT / "tests").glob("*/**/*.py") if "scenarios" not in path.parts),
    )
    count("rivertown, all", sorted((ROOT / "rivertown").glob("*.py")))
    for name in ("town", "land", "roads", "plots", "shapes", "fields", "export", "scenario"):
        count(f"rivertown/{name}.py", [ROOT / f"rivertown/{name}.py"])
    print(
        "\nLines of the kernel:", ", ".join(f"{kernel_at(commit)} {when}" for when, commit in STAGES.items())
    )


def kernel_at(commit: str) -> int:
    """Lines of the kernel."""
    listed = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", commit, "townkit/kernel"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    shown = [
        subprocess.run(
            ["git", "show", f"{commit}:{file}"], cwd=ROOT, capture_output=True, text=True, check=True
        )
        for file in listed.stdout.split()
    ]
    return sum(len(one.stdout.splitlines()) for one in shown)


# ---- Speed


def with_households(most: int) -> Scenario:
    growth = Growth(most=guess((most, most)), middle=guess(1300), width=guess(78))
    conditions = (medieval_europe.TRADE, medieval_europe.WALL_WORTH, growth)
    context = made_anew(medieval_europe.context, {"conditions": conditions}, None)
    return made_anew(scenario, {"context": context}, None)


def seconds(work: Callable[[], Any]) -> tuple[float, Any]:
    began = time.perf_counter()
    done = work()
    return time.perf_counter() - began, done


def speed() -> None:
    for most in (150, 300, 600, 1000):
        town = with_households(most)
        took, run = seconds(lambda town=town: grow(town, 2, town.last))
        ask = run.world.ask
        print(
            f"{len(ask.standing(Household))} households, {len(ask.standing(Plot))} with a plot, "
            f"{len(run.world.history.acts)} acts: {took:.1f} s"
        )
    profile = cProfile.Profile()
    profile.enable()
    grow(scenario, 2, scenario.last)
    profile.disable()
    stats: Any = pstats.Stats(profile)
    whole = stats.total_tt
    wanted = (
        "make",
        "turn",
        "__init__",
        "options",
        "carry_out",
        "look_again",
        "gather",
        "free_lots",
        "build_on",
        "step",
        "place_of",
        "count_traffic",
    )
    found = [
        (cumulative / whole, f"{Path(file).name}:{line} {name}")
        for (file, line, name), (_, _, _, cumulative, _) in stats.stats.items()
        if "townkit" in file and name in wanted and cumulative / whole > 0.02
    ]
    print("Share of the time, what is called in it included:")
    print("\n".join(f"  {share:4.0%}  {name}" for share, name in sorted(found, reverse=True)))


if __name__ == "__main__":
    {"towns": towns, "villages": villages, "explain": explain_five, "code": code, "speed": speed}[
        sys.argv[1]
    ]()
