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
from dataclasses import dataclass, field
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely import LineString, Point, Polygon

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from packs.sites.river import RiverValley, dry_valley, green_valley  # noqa: E402
from rivertown import scenario  # noqa: E402
from rivertown.town import Town  # noqa: E402
from tests.common.river_people import STRIPS, river_town  # noqa: E402
from townkit.author import MapSize  # noqa: E402
from townkit.common.households import Household, home_of  # noqa: E402
from townkit.common.kinds import Building, Heart, Plot, Road  # noqa: E402
from townkit.model.turn import Run  # noqa: E402

VALLEYS: dict[str, tuple[Callable[[], RiverValley], MapSize, str]] = {
    "green": (green_valley, MapSize(width=1500, height=1100, cell=5), "river"),
    "dry": (dry_valley, MapSize(width=1100, height=800, cell=4), "dry-valley"),
}
LANDS = [("green", 1), ("green", 2), ("green", 3), ("dry", 1), ("dry", 2), ("dry", 3)]
SIZES = (40, 100, 300)
CLOSE = 100
"""Of the closer pictures: homes, so that the shapes can be told."""

WATER = (62, 116, 168)
INK = (25, 25, 25)
RED = (200, 30, 40)
ROAD = (150, 108, 70)
PLOT = (214, 226, 170)
HOUSE = (150, 62, 40)
CRAFT = (70, 60, 140)
HEIGHTS = [(178, 200, 160), (222, 222, 184), (236, 220, 188), (208, 184, 160), (244, 240, 236)]


@dataclass
class Drawn:
    """What is drawn of either generator."""

    words: str
    valley: str
    seed: int
    heart: Point
    roads: list[LineString] = field(default_factory=list[LineString])
    plots: list[Polygon] = field(default_factory=list[Polygon])
    houses: list[tuple[Polygon, bool]] = field(default_factory=list[tuple[Polygon, bool]])
    """With whether a craft is at work there."""


# ---- The towns


def grown(valley: str, seed: int, most: int) -> tuple[Run, float]:
    """A new town, and the seconds that it took."""
    make, size, _ = VALLEYS[valley]
    land = make().make(seed, size)
    began = time.perf_counter()
    run = river_town(land, seed, most)
    run.to_the_end()
    return run, time.perf_counter() - began


def new_town(valley: str, seed: int, most: int) -> Drawn:
    run, _ = grown(valley, seed, most)
    ask = run.world.ask
    [heart] = ask.standing(Heart)
    plots = ask.standing(Plot)
    return Drawn(
        f"{valley} {seed}, new: {len(plots)} homes",
        valley,
        seed,
        heart.geom,
        [road.geom for road in ask.standing(Road)],
        [plot.geom for plot in plots],
        [(house.geom, house.trade is not None) for house in ask.standing(Building)],
    )


def old_towns(asked: tuple[str, int]) -> list[Drawn]:
    """One old town in the years in which it first had as many homes."""
    valley, seed = asked
    _, size, site = VALLEYS[valley]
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
    found: list[Drawn] = []
    for most in SIZES:
        year = next((year for year, count in counts.items() if count >= most), max(counts, key=counts.__getitem__))
        here = [one for one in records if stands(one, year)]
        heart = next((place for until, place in town.moved if year < until), town.heart)
        found.append(
            Drawn(
                f"{valley} {seed}, old, {year}: {counts[year]} homes",
                valley,
                seed,
                Point(heart),
                [one["geom"] for one in here if one["kind"] == "road"],
                [one["geom"] for one in here if one["kind"] in ("plot", "compound", "hall", "market")],
                [(one["geom"], one.get("trade") is not None) for one in here if one["kind"] == "building"],
            )
        )
    return found


# ---- Pictures


def draw_panel(drawn: Drawn, pixels: int, metres: float | None, font: Any) -> Image.Image:
    """The whole map, or so many metres round the heart."""
    make, size, _ = VALLEYS[drawn.valley]
    ground = make().make(drawn.seed, size).ground
    wide = metres or ground.width
    high = metres or ground.height
    west = min(max(drawn.heart.x - wide / 2, 0), ground.width - wide) if metres else 0
    north = min(max(drawn.heart.y - high / 2, 0), ground.height - high) if metres else 0
    fine = 2  # drawn larger, and made smaller at the end, so that thin lines are seen
    scale = fine * pixels / wide
    relief = np.stack(
        [np.interp(ground.elevation, np.linspace(0, 60, 5), [stop[band] for stop in HEIGHTS]) for band in range(3)],
        axis=-1,
    )
    level = np.floor(ground.elevation / 4)
    relief[1:][level[1:] != level[:-1]] *= 0.9
    relief[:, 1:][level[:, 1:] != level[:, :-1]] *= 0.9
    relief[ground.wet] = relief[ground.wet] * 0.6 + np.array((150, 190, 215)) * 0.4
    relief[ground.water] = WATER
    cell = ground.cell
    picture = Image.fromarray(relief.clip(0, 255).astype(np.uint8)).resize(
        (fine * pixels, round(high * scale)),
        Image.Resampling.NEAREST,
        box=(west / cell, north / cell, (west + wide) / cell, (north + high) / cell),
    )
    pen = ImageDraw.Draw(picture)

    def on_paper(shape: LineString) -> list[tuple[float, float]]:
        return [((east - west) * scale, (south - north) * scale) for east, south in shape.coords]

    for road in drawn.roads:
        pen.line(on_paper(road), fill=ROAD, width=max(2, round(5 * scale)), joint="curve")
    for plot in drawn.plots:
        pen.polygon(on_paper(plot.exterior), fill=PLOT, outline=(120, 130, 90), width=max(1, round(0.4 * scale)))
    for house, is_craft in drawn.houses:
        pen.polygon(on_paper(house.exterior), fill=CRAFT if is_craft else HOUSE)
    [(east, south)] = [((drawn.heart.x - west) * scale, (drawn.heart.y - north) * scale)]
    pen.ellipse((east - 9, south - 9, east + 9, south + 9), fill=RED, outline="white", width=2)
    picture = picture.resize((pixels, picture.height // fine), Image.Resampling.LANCZOS)
    framed = Image.new("RGB", (pixels + 6, picture.height + 22), "white")
    framed.paste(picture, (3, 19))
    ImageDraw.Draw(framed).text((4, 3), drawn.words, fill=INK, font=font)
    return framed


def save_sheet(path: Path, rows: list[list[Image.Image]]) -> None:
    heights = [max(panel.height for panel in row) for row in rows]
    sheet = Image.new("RGB", (max(sum(one.width for one in row) for row in rows), sum(heights)), "white")
    for number, row in enumerate(rows):
        for column, panel in enumerate(row):
            sheet.paste(panel, (sum(one.width for one in row[:column]), sum(heights[:number])))
    sheet.quantize(160, Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(path, optimize=True)
    print(f"{path}: {path.stat().st_size / 1000:.0f} kB")


def draw(with_old: bool, folder: Path) -> None:
    font = ImageFont.load_default(12)
    old: list[list[Drawn]] = [[] for _ in LANDS]
    if with_old:
        with Pool(3) as pool:
            old = pool.map(old_towns, LANDS, chunksize=1)
    new = [[new_town(valley, seed, most) for most in SIZES] for valley, seed in LANDS]
    save_sheet(
        folder / "homes.png",
        [
            [draw_panel(one, 330, None, font) for one in [*here, *there[1:]]]
            for here, there in zip(new, old, strict=True)
        ],
    )
    size = SIZES.index(CLOSE)
    close = [
        [draw_panel(one, 520, 300, font) for one in [here[size], *there[size : size + 1]]]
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
