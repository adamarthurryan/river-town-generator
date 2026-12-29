"""Draws towns of roads and homes, and nothing else, beside those of the old generator on the same land.

    python planning/reviews/phase-3/draw_homes.py                        # homes.png and homes-close.png, 3 minutes
    python planning/reviews/phase-3/draw_homes.py --new                  # without the old towns, in seconds
    python planning/reviews/phase-3/draw_homes.py --numbers              # no picture: speed, reasons and shapes

The people are the stand-in of the tests (`tests/common/river_people.py`), which is no culture pack. An old
town is drawn as it was when it first had so many homes. It has lanes, a hall, a market and a church too.
On the dry valley the old people are those of north-west Europe, so that both have the same plot form.
"""

import argparse
import collections
import sys
import tempfile
import time
import warnings
from collections.abc import Callable
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
from shapely import Point

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from packs.sites.river import RiverValley, dry_valley, green_valley  # noqa: E402
from rivertown import scenario  # noqa: E402
from rivertown.town import Town  # noqa: E402
from tests.common.river_people import STRIPS, river_town  # noqa: E402
from townkit.author import MapSize  # noqa: E402
from townkit.author.picture import CRAFT, HOUSE, LANE, Scene, save_sheet, town_scene  # noqa: E402
from townkit.author.picture import draw as panel  # noqa: E402
from townkit.common.households import Household, home_of  # noqa: E402
from townkit.common.kinds import Plot  # noqa: E402
from townkit.model.turn import Run  # noqa: E402

VALLEYS: dict[str, tuple[Callable[[], RiverValley], MapSize, str]] = {
    "green": (green_valley, MapSize(width=1500, height=1100, cell=5), "river"),
    "dry": (dry_valley, MapSize(width=1100, height=800, cell=4), "dry-valley"),
}
LANDS = [("green", 1), ("green", 2), ("green", 3), ("dry", 1), ("dry", 2), ("dry", 3)]
SIZES = (40, 100, 300)
CLOSE = 100
"""Of the closer pictures: homes, so that the shapes can be told."""

# ---- The towns


def grown(valley: str, seed: int, most: int) -> tuple[Run, float]:
    """A new town, and the seconds that it took."""
    make, size, _ = VALLEYS[valley]
    land = make().make(seed, size)
    began = time.perf_counter()
    run = river_town(land, seed, most)
    run.to_the_end()
    return run, time.perf_counter() - began


def new_town(valley: str, seed: int, most: int) -> Scene:
    run, _ = grown(valley, seed, most)
    return town_scene(run.world, f"{valley} {seed}, new: {len(run.world.ask.standing(Plot))} homes")


def old_towns(asked: tuple[str, int]) -> list[Scene]:
    """One old town in the years in which it first had as many homes."""
    valley, seed = asked
    make, size, site = VALLEYS[valley]
    ground = make().make(seed, size).ground
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "scenario.toml"
        parts = ROOT / "scenarios"
        path.write_text(
            f'name = "Old"\n[parts]\nsite = "{parts}/sites/{site}.toml"\n'
            f'culture = "{parts}/cultures/northwest-europe.toml"\ncontext = "{parts}/contexts/medieval-europe.toml"\n'
            f"[map]\nwidth = {size.width}\nheight = {size.height}\ncell = {size.cell}\n"
            + ("" if valley == "green" else '[[events]]\nid = "earthquake"\n[events.when]\nearliest = 9000\n')
        )
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            town: Any = Town(seed, 0, scenario.load(str(path))).run()
    records: list[dict[str, Any]] = town.f

    def stands(one: dict[str, Any], year: int) -> bool:
        return one["start"] <= year and (one["end"] is None or year < one["end"])

    def homes(year: int) -> int:
        return sum(
            stands(one, year)
            and not any(since <= year and (until is None or year < until) for since, until in one.get("gaps", []))
            for one in records
            if one["kind"] == "plot"
        )

    counts = {year: homes(year) for year in range(town.time["start"], town.time["end"] + 1, 5)}
    found: list[Scene] = []
    for most in SIZES:
        year = next((year for year, count in counts.items() if count >= most), max(counts, key=counts.__getitem__))
        here = [one for one in records if stands(one, year)]
        heart = next((place for until, place in town.moved if year < until), town.heart)
        found.append(
            Scene(
                f"{valley} {seed}, old, {year}: {counts[year]} homes",
                ground,
                Point(heart),
                [(one["geom"], LANE) for one in here if one["kind"] == "road"],
                [one["geom"] for one in here if one["kind"] in ("plot", "compound", "hall", "market")],
                [(one["geom"], CRAFT if one.get("trade") else HOUSE) for one in here if one["kind"] == "building"],
            )
        )
    return found


# ---- Pictures


def draw(with_old: bool, folder: Path) -> None:
    old: list[list[Scene]] = [[] for _ in LANDS]
    if with_old:
        with Pool(3) as pool:
            old = pool.map(old_towns, LANDS, chunksize=1)
    new = [[new_town(valley, seed, most) for most in SIZES] for valley, seed in LANDS]
    save_sheet(
        folder / "homes.png",
        [
            [panel(one, 330, with_key=False) for one in [*here, *there[1:]]]
            for here, there in zip(new, old, strict=True)
        ],
    )
    size = SIZES.index(CLOSE)
    close = [
        [panel(one, 520, 300, with_key=False) for one in [here[size], *there[size : size + 1]]]
        for here, there in zip(new, old, strict=True)
    ]
    save_sheet(folder / "homes-close.png", [close[0] + close[1], close[3] + close[4]])


# ---- Numbers


def numbers() -> None:
    for valley, seed in LANDS:
        for most in SIZES:
            run, seconds = grown(valley, seed, most)
            ask = run.world.ask
            there = ask.standing(Household)
            homed = sum(home_of(ask, one) is not None for one in there)
            plots = ask.standing(Plot)
            causes = collections.Counter(plot.cause.key.removeprefix("household.home") for plot in plots)
            areas = np.array([plot.geom.area for plot in plots])
            print(
                f"{valley:5} {seed}  {homed:4} of {len(there):4} have a home, {seconds:5.2f} s, "
                f"{len(ask.view(STRIPS.free_lots)):4} of {len(ask.view(STRIPS.every_lot)):4} lots free, "
                f"plots {np.percentile(areas, 5):.0f} to {np.percentile(areas, 95):.0f} m2, "
                + ", ".join(f"{key or 'general'} {count}" for key, count in causes.most_common())
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--new", action="store_true", help="without the old towns")
    parser.add_argument("--numbers", action="store_true", help="numbers in place of pictures")
    parser.add_argument("--folder", type=Path, default=HERE)
    given = parser.parse_args()
    if given.numbers:
        numbers()
    else:
        draw(not given.new, given.folder)
