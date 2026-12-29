"""The small harbour town, with the sea forced to take the land at its landing (task 5.7).

    python planning/reviews/phases-4-5/sea_took_the_landing.py     # `try` on seeds 1 to 3, and pictures

The town begins by its landing, so the sea takes the heart of it. This is a check, not a site: the real sea
takes land where the shore is open and low, and in seeds 1 to 3 it took none. Here a process that sees the
ground only, as every process does, sinks a round piece of it at the landing, once, in a given year. It needs
shapely, which only a site may import, so this is a script and not a scenario file for `townkit try`.
The pictures go to `looks/`: each seed the year before and the year of the loss, close up.
"""

import sys
from collections.abc import Iterable
from pathlib import Path

import numpy as np
import shapely

sys.path.insert(0, str(Path(__file__).parents[3]))

from packs.contexts import medieval_europe  # noqa: E402
from packs.cultures import northwest_europe  # noqa: E402
from packs.sites import harbour  # noqa: E402
from townkit.author import (  # noqa: E402
    Clock,
    Effect,
    Ground,
    Landing,
    MapSize,
    Process,
    Scenario,
    guess,
    param,
)
from townkit.author.look import look  # noqa: E402
from townkit.author.trial import try_out  # noqa: E402


class TakesTheLanding(Process[Ground]):
    """In one year the sea takes all the ground within a reach of the landing."""

    name: str = "takes_the_landing"
    title: str = "the sea"
    because: str = "A storm tide took the shore by the landing in one night"
    lost: str = "Land the sea took"

    year: float = param(guess(1400.0), "year", "when it happens: the first turn at or after it")
    reach: float = param(guess(110.0), "m", "how far from the landing the ground goes", least=1)
    depth: float = param(guess(1.6), "m", "how deep the water is over it afterwards", least=0.01)

    def begin(self, sees: Ground, rng: np.random.Generator) -> list[bool]:
        return [False]

    def step(
        self, state: list[bool], sees: Ground, clock: Clock, rng: np.random.Generator
    ) -> Iterable[Effect]:
        if state[0] or clock.now / clock.dates_per_year < self.year:
            return []
        state[0] = True
        [landing] = sees.features_of(Landing)
        piece = shapely.Point(landing.place).buffer(self.reach).intersection(sees.outline.buffer(-12))
        return [sees.sink(piece, depth=self.depth)]


coast = harbour.Coast(
    name="green coast",
    climate="green",
    water_name="the sea",
    processes=(harbour.Silting(earliest=1240, latest=1560), TakesTheLanding()),
)

scenario = Scenario(
    name="Harbour town that lost its landing",
    site=coast,
    size=MapSize(width=1500, height=1100, cell=5),
    context=medieval_europe.context,
    peoples=(northwest_europe.culture,),
    first=1000,
    last=1600,
    turn=5,
)


if __name__ == "__main__":
    text, _ = try_out(scenario, [1, 2, 3])
    print(text)
    for seed in (1, 2, 3):
        for year in (1395, 1400):
            print(look(scenario, seed, year, close=True))
