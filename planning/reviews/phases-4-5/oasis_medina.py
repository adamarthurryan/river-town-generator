"""Where the tanners and dyers of a medina on the oasis stand (5b.5): by the channels, and how far down them.

    python planning/reviews/phases-4-5/oasis_medina.py 1-8
    python planning/reviews/phases-4-5/oasis_medina.py 1-8 --scenario packs/scenarios/medina.py

For each seed, at the end: for the plots of each craft, and for all homes, the mean of the fields `water` and
`flow.below`; how far down `flow.below` they are among the homes where a tanner may live (`water` 0.2 or
more: 0 the highest, 1 the lowest, a half by chance); and how far down its channel each plot is, as a share of
the channel's length (0 at the outlet, 1 at the tail). On a river the last is left out. Also how much of the
gardens has houses on it.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import shapely

from packs.sites import oasis
from townkit.author.check import load, module_of
from townkit.author.scenario import begin_town
from townkit.common.households import Household, home_of
from townkit.common.kinds import Building, Plot
from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.model.outlook import Outlook

WATERSIDE = 0.2
"""The least `water` where a tanner may live: the homes it is ranked among."""


def seeds_of(text: str) -> list[int]:
    first, _, last = text.partition("-")
    return list(range(int(first), int(last or first) + 1))


def down_the_channel(ground: Ground, middles: np.ndarray) -> np.ndarray:
    """0 at the outlet of the nearest channel, 1 at its tail."""
    channels = ground.features_of(oasis.Channel)
    points = shapely.points(middles)
    distances = np.array([shapely.distance(points, channel.line) for channel in channels])
    shares = np.array(
        [shapely.line_locate_point(channel.line, points, normalized=True) for channel in channels]
    )
    nearest = distances.argmin(axis=0)
    return shares[nearest, np.arange(len(middles))]


def measure(scenario: str, seed: int) -> None:
    loaded = load(module_of(scenario))
    run = begin_town(loaded, seed)
    world = run.world
    run.until(world.clock.last)
    ask = world.ask
    ground = ask.ground(Ground)
    outlook = Outlook(world, run.fields)
    homes: dict[str, list[Plot]] = {"all": []}
    for household in ask.standing(Household):
        plot = home_of(ask, household)
        if plot is None:
            continue
        homes["all"].append(plot)
        if household.craft:
            homes.setdefault(household.craft.name, []).append(plot)
    channels = ground.features_of(oasis.Channel)
    names = {field.name for field in run.fields}
    every = Places(np.array([plot.geom.centroid.coords[0] for plot in homes["all"]]))
    every_water = outlook.read("water", every)
    every_below = outlook.read("flow.below", every) if "flow.below" in names else np.zeros(len(every))
    wet = every_below[every_water >= WATERSIDE]
    print(f"seed {seed}, {world.year}: {len(homes['all'])} homes, {len(wet)} of them by the water")
    for name in ("tanner", "dyer", "smith", "all"):
        plots = homes.get(name, [])
        if not plots:
            print(f"  {name:7} none")
            continue
        middles = np.array([plot.geom.centroid.coords[0] for plot in plots])
        places = Places(middles)
        water = outlook.read("water", places)
        below = outlook.read("flow.below", places) if "flow.below" in names else np.zeros(len(plots))
        # How far down, among the homes by the water: 0 the highest, 1 the lowest.
        rank = (
            np.mean([(wet < one).mean() + (wet == one).mean() / 2 for one in below]) if len(wet) else np.nan
        )
        line = (
            f"  {name:7} {len(plots):4}  water {water.mean():.2f}  flow.below {below.mean():+.2f}"
            f"  rank below by the water {rank:.2f}"
        )
        if channels:
            down = down_the_channel(ground, middles)
            line += f"  down the channel {down.mean():.2f} ({down.min():.2f} to {down.max():.2f})"
        print(line)
    if channels:
        gardens = shapely.union_all([channel.garden for channel in channels])
        built = shapely.union_all([one.geom for one in ask.standing(Building)])
        on = gardens.intersection(built).area / 1e4
        print(f"  gardens {gardens.area / 1e4:.1f} ha, of which built on {on:.1f} ha")


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("seeds")
    parser.add_argument("--scenario", default="tests/packs/oasis_town.py")
    arguments = parser.parse_args()
    for seed in seeds_of(arguments.seeds):
        measure(arguments.scenario, seed)


if __name__ == "__main__":
    sys.path.insert(0, str(Path.cwd()))
    main()
