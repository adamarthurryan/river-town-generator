"""Numbers for task 4.6: plots split and joined, empty plots, streets and plots given back to field.

    python planning/reviews/phases-4-5/split_join.py 1 2 3          # seeds of rivertown, to 1750
    python planning/reviews/phases-4-5/split_join.py --picture 1 1750   # a picture, to looks/

The picture is that of `look --close`, with the halves of split plots in gold and joined plots in blue.

For each seed: how many plots were split, joined at a worn house, and bought empty by a neighbour; how many
plots stood empty at the end, and for how long; streets and plots that went back to field; and the pieces of
street that travellers did not wear, with those that nobody lives on at the end, as R4.a counted them. Also how
many households live on plots that are a half of a split one, by the walk to the heart.
"""

import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[3]))

from packs.scenarios.rivertown import scenario  # noqa: E402
from townkit.author.growing import grow  # noqa: E402
from townkit.common.kinds import Plot, Road  # noqa: E402

LAST = 1750


def measure(seed: int) -> dict[str, object]:
    began = time.perf_counter()
    run = grow(scenario, seed, LAST)
    seconds = time.perf_counter() - began
    ask = run.world.ask
    plots = ask.ever(Plot)
    roads = ask.ever(Road)
    born = Counter(plot.cause.key.rpartition(".")[2] for plot in plots if plot.cause)
    ended = Counter(one.why.key.rpartition(".")[2] for one in [*plots, *roads] if one.why and one.end)
    standing = ask.standing(Plot)
    lived = {plot.road for plot in standing if plot.is_lived_on}
    not_worn = [road for road in ask.standing(Road) if not road.through and not road.passing]
    empty = [plot for plot in standing if not plot.is_lived_on]
    first_split = min((plot.start for plot in plots if plot.cause.key.endswith(".split")), default=None)
    first_join = min((plot.start for plot in plots if plot.cause.key.endswith(".joined")), default=None)
    halves = [plot for plot in standing if plot.cause.key.endswith(".split")]
    return {
        "seed": seed,
        "households": len([plot for plot in standing if plot.is_lived_on]),
        "split": born["split"] // 2,
        "first split": first_split,
        "halves standing": len(halves),
        "joined at a worn house": born["joined"],
        "first join": first_join,
        "bought empty": born["next_door"],
        "empty at the end": len(empty),
        "streets to field": sum(1 for road in roads if road.why and road.why.key.endswith(".fields")),
        "plots to field": ended["plot"],
        "pieces not worn": len(not_worn),
        "of these nobody lives on": sum(1 for road in not_worn if road.id not in lived),
        "seconds": round(seconds, 1),
    }


HALF = (226, 180, 60)
JOINED = (90, 140, 200)


def picture(seed: int, year: int) -> Path:
    from dataclasses import replace

    from townkit.author.look import NEAR, ROUND_THE_HEART
    from townkit.author.picture import draw, save, town_scene
    from townkit.common.widen_street import street_widths

    run = grow(scenario, seed, year)
    ask = run.world.ask
    plots = ask.standing(Plot)
    marked = [
        (plot.geom, HALF if plot.cause.key.endswith(".split") else JOINED)
        for plot in plots
        if plot.cause.key.endswith((".split", ".joined", ".next_door"))
    ]
    title = f"River town, seed {seed}, {year}: halves of split plots in gold, joined plots in blue"
    scene = town_scene(run.world, title, widths=street_widths(run.sorts))
    keyed = [("half of a split plot", HALF), ("two plots joined", JOINED)]
    scene = replace(scene, yards=[*marked, *scene.yards], keyed=keyed)
    path = Path(__file__).parents[3] / "looks" / f"split-join-{seed}-{year}.png"
    save(draw(scene, NEAR, ROUND_THE_HEART * 2), path)
    return path


if __name__ == "__main__":
    if sys.argv[1:2] == ["--picture"]:
        print(picture(int(sys.argv[2]), int(sys.argv[3])))
    else:
        for seed in [int(one) for one in sys.argv[1:]] or [1, 2, 3]:
            print(measure(seed), flush=True)
