"""Numbers and pictures for task 5.5: the plague, who it hits, and what becomes of the plots it empties.

    python planning/reviews/phases-4-5/plague.py rivertown 1 2 3
    python planning/reviews/phases-4-5/plague.py medina 1 2 3
    python planning/reviews/phases-4-5/plague.py tests/packs/harbour_town.py 1 2 3
    python planning/reviews/phases-4-5/plague.py --picture rivertown 2       # to looks/plague-rivertown-2.png

For each seed: the year of the plague, how many households it took of how many, and who: the share hit of the
most and the least crowded third of the homes, and of the homes on ground that floods and on dry ground. Then
what became of the plots it emptied, 60 years on and at the end: lived on again, bought by a neighbour, gone
back to field, or still empty. And the households before, just after, and 60 years after.

The picture is three panels of `look --close`: the turn before the plague, the turn of it, and 60 years on.
The plots it emptied are magenta while they stand empty; later, those bought by a neighbour are blue.
"""

import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import shapely

sys.path.insert(0, str(Path(__file__).parents[3]))

from townkit.author.check import load  # noqa: E402
from townkit.author.growing import grow  # noqa: E402
from townkit.common.kinds import Plot  # noqa: E402
from townkit.ground.ground import Ground  # noqa: E402
from townkit.kernel.change import Act  # noqa: E402
from townkit.model.turn import Run  # noqa: E402

LATER = 60
"""Years after the plague at which the plots it emptied are looked at again."""


def scenario_of(name: str):  # noqa: ANN201
    if name.endswith(".py"):
        return load(name.removesuffix(".py").replace("/", "."))
    return load(f"packs.scenarios.{name}")


def plague_of(run: Run) -> Act | None:
    return next((act for act in run.world.history.log if act.why.key.rpartition(".")[2] == "plague"), None)


def lived_on_before(plot: Plot, year: int) -> bool:
    """Whether somebody lived there just before the plague of that year, which comes before people act."""
    if plot.start >= year:
        return False
    return not any(one.since < year and (one.until is None or one.until >= year) for one in plot.empty)


def who(run: Run, act: Act) -> dict[str, object]:
    ask = run.world.ask
    year = act.year
    plots = [plot for plot in ask.stood_in(Plot, year - 1) if lived_on_before(plot, year)]
    hit = set(act.changed)
    middles = np.array([plot.geom.centroid.coords[0] for plot in plots])
    fronts = np.array([plot.frame.at(0.5, 0) for plot in plots])
    points = shapely.points(middles)
    tree = shapely.STRtree(points)
    found, _ = tree.query(points, predicate="dwithin", distance=100.0)
    density = np.bincount(found, minlength=len(plots)) / 50
    ground = ask.ground(Ground)
    flood = ground.wet[ground.cells_at(fronts)].astype(float) + ground.wet[ground.cells_at(middles)]
    was_hit = np.array([plot.id in hit for plot in plots])
    low, high = np.quantile(density, [1 / 3, 2 / 3])

    def share(mask: np.ndarray) -> str:
        return f"{was_hit[mask].mean():.2f} of {int(mask.sum())}" if mask.any() else "-"

    return {
        "homes": len(plots),
        "hit": int(was_hit.sum()),
        "most crowded third": share(density >= high),
        "least crowded third": share(density <= low),
        "floods": share(flood > 0),
        "dry": share(flood == 0),
    }


def became(run: Run, emptied: set[int], year: int) -> dict[str, int]:
    """What the plots the plague emptied were in that year."""
    ask = run.world.ask
    found = {"lived on": 0, "bought by a neighbour": 0, "back to field": 0, "empty": 0, "other": 0}
    for plot in ask.ever(Plot):
        if plot.id not in emptied:
            continue
        if plot.end is not None and plot.end <= year:
            key = plot.why.key if plot.why else ""
            if key.endswith("fields.plot"):
                found["back to field"] += 1
            elif key.endswith("next_door"):
                found["bought by a neighbour"] += 1
            else:
                found["other"] += 1
        elif any(one.since <= year and (one.until is None or one.until > year) for one in plot.empty):
            found["empty"] += 1
        else:
            found["lived on"] += 1
    return found


def households_in(run: Run, year: int) -> int:
    from townkit.common.households import Household

    return len(run.world.ask.stood_in(Household, year))


def measure(name: str, seed: int) -> None:
    scenario = scenario_of(name)
    began = time.perf_counter()
    run = grow(scenario, seed, 9999)
    seconds = time.perf_counter() - began
    act = plague_of(run)
    last = run.world.year
    if act is None:
        print(f"{name} {seed}: no plague; {households_in(run, last)} households at the end; {seconds:.1f} s")
        return
    year = act.year
    emptied = set(act.changed) & {plot.id for plot in run.world.ask.ever(Plot)}
    note = act.told.note if act.told else ""
    print(f"{name} {seed}: plague in {year}. {note}")
    print("  who:", who(run, act))
    print(
        "  households:",
        {y: households_in(run, y) for y in (year - 5, year, year + LATER, last) if y <= last},
    )
    print(
        f"  the {len(emptied)} plots it emptied, in {min(year + LATER, last)}:",
        became(run, emptied, year + LATER),
    )
    print(f"  and in {last}:", became(run, emptied, last))
    print(f"  {seconds:.1f} s")


EMPTIED = (205, 85, 185)
BOUGHT = (90, 140, 200)


def picture(name: str, seed: int) -> Path:
    from townkit.author.look import NEAR, ROUND_THE_HEART
    from townkit.author.picture import draw, save_sheet, town_scene
    from townkit.common.widen_street import street_widths

    scenario = scenario_of(name)
    run = grow(scenario, seed, 9999)
    act = plague_of(run)
    if act is None:
        raise SystemExit(f"{name} {seed}: no plague")
    ask = run.world.ask
    emptied = set(act.changed)
    panels = []
    for year, what in ((act.year - 5, "before the plague"), (act.year, "the plague"), (act.year + LATER, "")):
        year = min(year, run.world.year)
        what = what or f"{year - act.year} years on"
        plots = ask.stood_in(Plot, year)
        marked = []
        for plot in plots:
            empty = any(one.since <= year and (one.until is None or one.until > year) for one in plot.empty)
            if plot.id in emptied and year >= act.year and empty:
                marked.append((plot.geom, EMPTIED))
            elif plot.cause and plot.cause.key.endswith("next_door") and plot.start > act.year:
                marked.append((plot.geom, BOUGHT))
        title = f"{name}, seed {seed}, {year}: {what}"
        scene = town_scene(run.world, title, year, widths=street_widths(run.sorts))
        keyed = [("emptied by the plague, and still empty", EMPTIED), ("bought by a neighbour since", BOUGHT)]
        scene = replace(scene, yards=[*marked, *scene.yards], keyed=keyed)
        panels.append(draw(scene, NEAR, ROUND_THE_HEART * 2))
    stem = Path(name).stem
    path = Path(__file__).parents[3] / "looks" / f"plague-{stem}-{seed}.png"
    save_sheet(path, [panels])
    return path


if __name__ == "__main__":
    if sys.argv[1:2] == ["--picture"]:
        print(picture(sys.argv[2], int(sys.argv[3])))
    else:
        for seed in [int(one) for one in sys.argv[2:]] or [1, 2, 3]:
            measure(sys.argv[1], seed)
