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

import shapely
from PIL import Image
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
from townkit.author import MapSize  # noqa: E402
from townkit.author.picture import Scene, save_sheet  # noqa: E402
from townkit.author.picture import draw as panel  # noqa: E402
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


def scene_of(land: Land, run: Run, drawn: Drawn, title: str) -> Scene:
    comers = run.world.ask.standing(Comers)
    return Scene(
        title,
        land.ground,
        drawn.heart,
        roads=[(line, 4 + 1.5 * travellers) for line, travellers in drawn.roads],
        names=[(f"{one.place} {one.weight:.1f}", one.begins) for one in comers],
    )


def draw(path: Path, lands: list[tuple[str, int]], width: int) -> None:
    panels: list[Image.Image] = []
    for valley, seed in lands:
        land, run, old, new, _ = both(valley, seed)
        panels += [
            panel(
                scene_of(land, run, one, f"{valley} {seed}, {one.title}: {one.length / 1000:.1f} km of road"),
                width,
                with_key=False,
            )
            for one in (old, new)
        ]
    wide = min(4, len(panels))
    rows = [panels[first : first + wide] for first in range(0, len(panels), wide)]
    save_sheet(path, rows)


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
