"""Numbers for task 4.9a: the north-west European pack in full, and trade on the roads.

    python planning/reviews/phases-4-5/packs_49.py 1 2 3                  # seeds of rivertown, to 1750
    python planning/reviews/phases-4-5/packs_49.py 1 2 --no-trade         # as if the context had no `trade`
    python planning/reviews/phases-4-5/packs_49.py 1 2 --margin 0.8       # the crafts' own lanes at 0.8
    python planning/reviews/phases-4-5/packs_49.py 1 2 --tanners-only     # the crafts as before 4.9a

For each seed: households; how far half and nine in ten of the homes live from the heart, when there are 175
of them and at the end; lanes cut for frontage and by each craft for itself; streets widened; how many of each
craft, and how far from the water the median one lives, and from the heart; and the seconds.
"""

import argparse
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[3]))

from packs.contexts import medieval_europe  # noqa: E402
from packs.cultures import northwest_europe  # noqa: E402
from packs.scenarios.rivertown import scenario  # noqa: E402
from townkit.author.growing import grow  # noqa: E402
from townkit.common.kinds import Building, Heart, Plot, Road  # noqa: E402
from townkit.ground.ground import Ground  # noqa: E402
from townkit.kernel.params import made_anew  # noqa: E402

LAST = 1750
AT = 175
"""Homes, as R4.a measured them."""


def variant(no_trade: bool, margin: float | None, tanners_only: bool) -> Any:  # noqa: ANN401
    """The scenario, made anew for this run only."""
    if margin is not None:
        northwest_europe.OWN_LANE_MARGIN = margin  # type: ignore[misc]
    if margin is not None or tanners_only:
        original = northwest_europe.culture

        def culture(site: Any) -> Any:  # noqa: ANN401
            made = original(site)
            if tanners_only:
                [households] = [one for one in made.sorts if getattr(one, "crafts", None)]
                tanner = northwest_europe.tanner(site)
                made.change(households, crafts=(tanner,))
            return made

        changed = made_anew(scenario, {"peoples": (culture,)}, None)
    else:
        changed = scenario
    if no_trade:
        changed = made_anew(
            changed, {"context": made_anew(medieval_europe.context, {"trade": ""}, None)}, None
        )
    return changed


def spread(distances: list[float]) -> str:
    if not distances:
        return "-"
    return f"{np.median(distances):.0f} / {np.percentile(distances, 90):.0f}"


def measure(chosen: Any, seed: int) -> dict[str, object]:  # noqa: ANN401
    began = time.perf_counter()
    run = grow(chosen, seed, LAST)
    seconds = time.perf_counter() - began
    ask = run.world.ask
    ground = ask.ground(Ground)
    heart = ask.ever(Heart)[-1].geom
    plots = {plot.id: plot for plot in ask.ever(Plot)}
    houses = [one for one in ask.ever(Building) if not one.outbuilding and one.plot in plots]

    def homes_in(year: int) -> list[Building]:
        return [one for one in houses if one.start <= year and (one.end is None or one.end > year)]

    year = next((year for year in range(1000, LAST + 1, 5) if len(homes_in(year)) >= AT), LAST)
    roads = ask.ever(Road)
    # The keys begin with the pack: northwest_europe.commune.frontage...
    cut = Counter(".".join(road.cause.key.split(".")[1:3]) for road in roads if road.cause)
    widened = sum(len(road.grade) - 1 for road in roads)
    standing = homes_in(LAST)
    found: dict[str, object] = {
        "seed": seed,
        "homes": len(standing),
        f"half / nine in ten at {AT} ({year})": spread(
            [one.geom.centroid.distance(heart) for one in homes_in(year)]
        ),
        "half / nine in ten at the end": spread([one.geom.centroid.distance(heart) for one in standing]),
        "lanes of the commune and ruler": cut["commune.frontage"] + cut["ruler.frontage"],
        "lanes of crafts": sum(n for key, n in cut.items() if key.startswith("household.way")),
        "streets widened": widened,
    }
    for craft in ("tanner", "dyer", "smith"):
        theirs = [one for one in standing if one.trade == craft]
        water = [
            float(ground.distance_to_water[ground.cell_at(plots[one.plot].frame.at(0.5, 0))])
            for one in theirs
        ]
        found[craft] = f"{len(theirs)}, water {np.median(water) if water else 0:.0f} m, heart " + spread(
            [one.geom.centroid.distance(heart) for one in theirs]
        )
    found["seconds"] = round(seconds, 1)
    return found


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("seeds", type=int, nargs="+")
    parser.add_argument("--no-trade", action="store_true")
    parser.add_argument("--margin", type=float)
    parser.add_argument("--tanners-only", action="store_true")
    given = parser.parse_args()
    chosen = variant(given.no_trade, given.margin, given.tanners_only)
    for seed in given.seeds:
        for key, value in measure(chosen, seed).items():
            print(f"{key}: {value}")
        print(flush=True)


if __name__ == "__main__":
    main()
