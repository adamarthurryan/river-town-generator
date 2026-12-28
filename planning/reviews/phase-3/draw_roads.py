"""Draws the first roads and the heart of some lands: those of the old generator on the left, the new right.

    python planning/reviews/phase-3/draw_roads.py                          # roads.png in this folder
    python planning/reviews/phase-3/draw_roads.py out.png green 3          # one land, larger
    python planning/reviews/phase-3/draw_roads.py --numbers 8              # no picture: how both compare, seeds 1 to 8

Both have the same land, the same ways in and as many travellers from each. So only the rules differ.
"""

import argparse
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFont
from shapely import LineString, Point
from shapely.ops import substring

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from packs.sites.river import RiverValley, dry_valley, green_valley  # noqa: E402
from rivertown import land as old_land  # noqa: E402
from rivertown import roads as old_roads  # noqa: E402
from rivertown import scenario  # noqa: E402
from rivertown.town import Town  # noqa: E402
from townkit.author import Bluff, Crossing, MapSize  # noqa: E402
from townkit.common.beginning import begin  # noqa: E402
from townkit.common.comers import Comers, coming, travellers_on  # noqa: E402
from townkit.common.consequences import InATown  # noqa: E402
from townkit.common.fields import fields_of_every_town  # noqa: E402
from townkit.common.find_heart import FindHeart  # noqa: E402
from townkit.common.kinds import Heart, Road  # noqa: E402
from townkit.common.wear_road import Wayfarers, WearRoad  # noqa: E402
from townkit.ground.site import Land  # noqa: E402
from townkit.kernel.clock import Clock  # noqa: E402
from townkit.kernel.world import World  # noqa: E402
from townkit.model.actors import ActorSorts  # noqa: E402
from townkit.model.fields import Fields  # noqa: E402
from townkit.model.times import Context  # noqa: E402
from townkit.model.turn import Run  # noqa: E402

VALLEYS: dict[str, tuple[Callable[[], RiverValley], str]] = {
    "green": (green_valley, "rivertown"),
    "dry": (dry_valley, "medina"),
}
LANDS = [("green", 1), ("dry", 1), ("green", 3), ("dry", 2), ("green", 7), ("dry", 6)]

TRAVELLERS = Wayfarers(
    name="travellers",
    title="travellers",
    nearby=("Ashby", "Thorpe", "Kirkham", "Wade", "Selby", "Holme"),
    way=WearRoad(because="Worn by those who go between {one} and {other}"),
    halt=FindHeart(because="Where the ways meet"),
)

WATER = (62, 116, 168)
INK = (25, 25, 25)
RED = (200, 30, 40)
HEIGHTS = [(178, 200, 160), (222, 222, 184), (236, 220, 188), (208, 184, 160), (244, 240, 236)]


@dataclass(frozen=True)
class Drawn:
    """What is drawn of either generator."""

    title: str
    roads: list[tuple[LineString, float]]
    """Each with how many travellers come by."""
    heart: Point | None

    @property
    def length(self) -> float:
        return sum(line.length for line, _ in self.roads)


def grown(land: Land, seed: int) -> tuple[Run, float]:
    """The new roads, and the seconds that it took to wear them and to find the heart."""
    run = Run(
        World(land.ground, Clock(first=1000, last=1700, step=5), seed),
        context=Context(name="quiet times"),
        sorts=ActorSorts("the review", [TRAVELLERS]),
        fields=Fields(fields_of_every_town()),
        consequences=InATown(),
    )
    began = time.perf_counter()
    begin(run, land)
    return run, time.perf_counter() - began


def new_roads(run: Run) -> Drawn:
    ask = run.world.ask
    [heart] = ask.standing(Heart)
    return Drawn("new", [(road.geom, travellers_on(ask, road)) for road in ask.standing(Road)], heart.geom)


def old_roads_of(valley: str, seed: int, run: Run) -> Drawn:
    """The old rules, for the travellers of the new run. The land is the same to the last bit."""
    land: Any = old_land.make(scenario.load(str(ROOT / f"scenarios/{VALLEYS[valley][1]}.toml")), seed)
    comers = run.world.ask.standing(Comers)
    outside = [
        {
            "at": one.begins,
            "weight": coming(run.world.ask, one),
            "side": land.side(*one.begins),
            "way": "road",
        }
        for one in comers
    ]
    roads: list[dict[str, Any]] = []
    for line, travellers, *_ in old_roads.tracks(land, outside):
        whole = LineString(line)
        count = max(1, round(whole.length / 110))  # as `Town.add_road` does
        for number in range(count):
            part = substring(whole, number / count, (number + 1) / count, normalized=True)
            roads.append({"geom": part, "through": travellers})
    town: Any = SimpleNamespace(
        land=land, roads=roads, against=lambda: None, passing=lambda road, _: (road["through"], {})
    )
    found = Town.find_heart(town, land.start)
    return Drawn("old", [(road["geom"], road["through"]) for road in roads], Point(town.heart) if found else None)


# ---- Pictures


def draw_panel(land: Land, run: Run, drawn: Drawn, words: str, width: int, font: Any) -> Image.Image:
    ground = land.ground
    scale = width / ground.width
    stops = np.linspace(0, 60, len(HEIGHTS))
    relief = np.stack(
        [np.interp(ground.elevation, stops, [stop[band] for stop in HEIGHTS]) for band in range(3)], axis=-1
    )
    level = np.floor(ground.elevation / 4)
    relief[1:][level[1:] != level[:-1]] *= 0.9
    relief[:, 1:][level[:, 1:] != level[:, :-1]] *= 0.9
    relief[ground.wood > 0.6] *= (0.88, 0.95, 0.86)
    relief[ground.wet] = relief[ground.wet] * 0.6 + np.array((150, 190, 215)) * 0.4
    relief[ground.water] = WATER
    picture = Image.fromarray(relief.clip(0, 255).astype(np.uint8))
    picture = picture.resize((width, round(ground.height * scale)), Image.Resampling.NEAREST)
    pen = ImageDraw.Draw(picture)

    def on_paper(line: LineString) -> list[tuple[float, float]]:
        return [(east * scale, south * scale) for east, south in line.coords]

    def dot(place: Point, size: float, fill: tuple[int, int, int]) -> None:
        east, south = place.x * scale, place.y * scale
        pen.ellipse((east - size, south - size, east + size, south + size), fill=fill, outline=INK)

    for bluff in ground.features_of(Bluff):
        east, south = bluff.place[0] * scale, bluff.place[1] * scale
        pen.polygon([(east, south - 7), (east - 6, south + 5), (east + 6, south + 5)], fill="white", outline=INK)
    for line, travellers in drawn.roads:
        pen.line(on_paper(line), fill=(110, 62, 30), width=max(1, round(1 + 0.5 * travellers)), joint="curve")
    for line, _ in drawn.roads:
        for end in (line.coords[0], line.coords[-1]):
            east, south = end[0] * scale, end[1] * scale
            pen.ellipse((east - 1.5, south - 1.5, east + 1.5, south + 1.5), fill="white")
    for crossing in ground.features_of(Crossing):
        pen.line(on_paper(crossing.area.exterior), fill=RED)
    for one in run.world.ask.standing(Comers):
        east, south = one.begins[0] * scale, one.begins[1] * scale
        pen.ellipse((east - 5, south - 5, east + 5, south + 5), fill=(255, 220, 60), outline=INK)
        text = f"{one.place} {one.weight:.1f}"
        left = min(max(east - 20, 2), width - 70)
        pen.text((left, south - 20 if south > 30 else south + 7), text, fill=INK, font=font)
    if drawn.heart:
        dot(drawn.heart, 6, RED)
    framed = Image.new("RGB", (width + 6, picture.height + 24), "white")
    framed.paste(picture, (3, 21))
    ImageDraw.Draw(framed).text((4, 3), words, fill=INK, font=font)
    return framed


def draw(path: Path, lands: list[tuple[str, int]], width: int) -> None:
    font = ImageFont.load_default(12)
    panels: list[Image.Image] = []
    for valley, seed in lands:
        land, run, old, new, _ = both(valley, seed)
        panels += [
            draw_panel(
                land, run, one, f"{valley} {seed}, {one.title}: {one.length / 1000:.1f} km of road", width, font
            )
            for one in (old, new)
        ]
    wide = min(4, len(panels))
    rows = [panels[first : first + wide] for first in range(0, len(panels), wide)]
    heights = [max(panel.height for panel in row) for row in rows]
    sheet = Image.new("RGB", (wide * (width + 6), sum(heights)), "white")
    for number, row in enumerate(rows):
        for column, panel in enumerate(row):
            sheet.paste(panel, (column * (width + 6), sum(heights[:number])))
    sheet.quantize(200, Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(path, optimize=True)
    print(f"{path}: {path.stat().st_size / 1000:.0f} kB")


# ---- Numbers


def both(valley: str, seed: int) -> tuple[Land, Run, Drawn, Drawn, float]:
    make, name = VALLEYS[valley]
    size = scenario.load(str(ROOT / f"scenarios/{name}.toml"))["map"]
    land = make().make(seed, MapSize(**size))
    run, seconds = grown(land, seed)
    return land, run, old_roads_of(valley, seed, run), new_roads(run), seconds


def covered(drawn: Drawn, other: Drawn, metres: float) -> float:
    """How much of the length of one is within so many metres of the other."""
    near = shapely.union_all([line.buffer(metres) for line, _ in other.roads])
    return sum(line.intersection(near).length for line, _ in drawn.roads) / drawn.length


def compare(seeds: int) -> None:
    print("land      km old  km new  old near new  new near old  hearts apart  heart to start old, new  seconds")
    for valley in VALLEYS:
        for seed in range(1, seeds + 1):
            land, _, old, new, seconds = both(valley, seed)
            start = Point(land.start)
            hearts = [one.heart for one in (old, new) if one.heart]
            apart = f"{hearts[0].distance(hearts[-1]):6.0f} m" if len(hearts) == 2 else "one is missing"
            print(
                f"{valley:5} {seed:2}  {old.length / 1000:6.2f}  {new.length / 1000:6.2f}"
                f"  {covered(old, new, 15):12.0%}  {covered(new, old, 15):12.0%}  {apart:>12}"
                f"  {', '.join(f'{heart.distance(start):.0f} m' for heart in hearts):>23}  {seconds:7.2f}"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", nargs="?", type=Path, default=HERE / "roads.png")
    parser.add_argument("valley", nargs="?", choices=VALLEYS)
    parser.add_argument("seed", nargs="?", type=int, default=1)
    parser.add_argument("--width", type=int, default=0, help="of each map, in pixels")
    parser.add_argument("--numbers", type=int, default=0, metavar="SEEDS", help="compare so many seeds")
    given = parser.parse_args()
    if given.numbers:
        compare(given.numbers)
    else:
        chosen = [(given.valley, given.seed)] if given.valley else LANDS
        draw(given.path, chosen, given.width or (900 if given.valley else 460))
