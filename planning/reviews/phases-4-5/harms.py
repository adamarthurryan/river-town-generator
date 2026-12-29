"""Fires, storms and earthquakes in the new towns, event by event, beside the old ones (task 5.4).

    python planning/reviews/phases-4-5/harms.py rivertown 1-3           # the events, and who built again
    python planning/reviews/phases-4-5/harms.py rivertown 1 --forced 1400 --pictures
                                                                         # a fire forced in 1400, and pictures

For each blow: its year, how many houses fell, of what, and how many of those households built again, of
what, and how long after. `--forced` gives the culture a fire that comes in the first turn of that year, and
not before. `--pictures` draws the town close round the scar the year before, the year of the blow and 30
years after (`looks/`), and the whole town by its materials before and at the end.
"""

import argparse
import sys
import time
from collections import Counter
from dataclasses import replace
from pathlib import Path

import shapely
from PIL import Image

sys.path.insert(0, str(Path(__file__).parents[3]))

from townkit.author.check import load, module_of  # noqa: E402
from townkit.author.picture import draw, save, town_scene  # noqa: E402
from townkit.author.scenario import Scenario, begin_town, culture_of  # noqa: E402
from townkit.common.harms import Fire  # noqa: E402
from townkit.common.kinds import Building, Damage  # noqa: E402
from townkit.common.widen_street import street_widths  # noqa: E402
from townkit.kernel.world import World  # noqa: E402
from townkit.model.turn import Run  # noqa: E402

BLOWS = ("fire", "storm", "earthquake")
LOOKS = Path("looks")


def seeds_of(text: str) -> list[int]:
    first, _, last = text.partition("-")
    return list(range(int(first), int(last or first) + 1))


def forced(scenario: Scenario, year: int) -> Scenario:
    """The same, with the culture's fire sure to come in the first turn of that year, or at once if it may."""
    make = scenario.peoples[0]

    def culture(site: object) -> object:
        made = make(site)  # type: ignore[arg-type]
        harms = tuple(
            replace(one, earliest=year, latest=year + scenario.turn, each_year=1000.0, odds=1.0)
            if isinstance(one, Fire)
            else one
            for one in made.harms
        )
        object.__setattr__(made, "harms", harms)
        return made

    return replace(scenario, peoples=(culture,))  # type: ignore[arg-type]


def blow_of(house: Building) -> str | None:
    if house.why is None:
        return None
    kind = house.why.key.rpartition(".")[2]
    return kind if kind in BLOWS else None


def events(world: World) -> list[str]:
    ask = world.ask
    houses = [one for one in ask.ever(Building) if not one.outbuilding and one.shop is None]
    fell: dict[tuple[str, int], list[Building]] = {}
    for one in houses:
        if (kind := blow_of(one)) and one.end is not None:
            fell.setdefault((kind, one.end), []).append(one)
    again = {one.replaces[0]: one for one in houses if one.replaces and ".rebuild" in one.cause.key}
    lines = []
    for (kind, year), lost in sorted(fell.items(), key=lambda item: item[0][1]):
        built = [again[one.id] for one in lost if one.id in again]
        waits = sorted(one.start - year for one in built)
        before = Counter(one.material for one in lost)
        after = Counter(one.material for one in built)
        wait = f", after {waits[0]} to {waits[-1]} years (half by {waits[len(waits) // 2]})" if waits else ""
        lines.append(
            f"  {year} {kind}: {len(lost)} houses fell ({dict(before)}); {len(built)} built again "
            f"({dict(after)}){wait}"
        )
    return lines or ["  none"]


def scar_of(world: World) -> shapely.Point | None:
    scars = world.ask.ever(Damage)
    return shapely.centroid(shapely.union_all([one.geom for one in scars])) if scars else None


def pictures(run: Run, scenario: Scenario, seed: int, year: int) -> list[str]:
    world = run.world
    widths = street_widths(run.sorts)
    names = [one.name for one in culture_of(scenario).materials]
    around = scar_of(world)
    stem = f"harms-{scenario.name.lower().replace(' ', '-')}-{seed}"
    paths = []
    for when in (year - scenario.turn, year, year + 30):
        if when > world.year:
            continue
        title = f"{scenario.name}, seed {seed}, {when}"
        scene = town_scene(world, title, year=when, widths=widths, materials=names)
        path = LOOKS / f"{stem}-{when}-close.png"
        save(draw(scene, 1000, 360, around=around), path)
        paths.append(str(path))
    for when in (year - scenario.turn, world.year):
        title = f"{scenario.name}, seed {seed}, {when}, by material"
        path = LOOKS / f"{stem}-{when}-materials.png"
        save(draw(town_scene(world, title, year=when, widths=widths, materials=names), 1100), path)
        paths.append(str(path))
    pair = LOOKS / f"{stem}-{year}-before-after.png"
    side_by_side([Path(one) for one in paths[:2]], pair)
    return [*paths, str(pair)]


def side_by_side(paths: list[Path], to: Path) -> None:
    pictures = [Image.open(one) for one in paths]
    whole = Image.new(
        "RGB", (sum(one.width for one in pictures), max(one.height for one in pictures)), "white"
    )
    west = 0
    for one in pictures:
        whole.paste(one, (west, 0))
        west += one.width
    whole.save(to)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("scenario")
    parser.add_argument("seeds", type=seeds_of)
    parser.add_argument("--forced", type=int, metavar="YEAR")
    parser.add_argument("--pictures", action="store_true")
    typed = parser.parse_args()
    scenario = load(module_of(typed.scenario))
    if typed.forced:
        scenario = forced(scenario, typed.forced)
    for seed in typed.seeds:
        began = time.perf_counter()
        run = begin_town(scenario, seed)
        run.to_the_end()
        print(f"{scenario.name}, seed {seed} ({time.perf_counter() - began:.0f} s):")
        lines = events(run.world)
        print("\n".join(lines))
        if typed.pictures and lines != ["  none"]:
            year = int(lines[0].split()[0])
            print("\n".join(pictures(run, scenario, seed, year)))


if __name__ == "__main__":
    main()
