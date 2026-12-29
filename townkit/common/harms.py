"""Blows that bring down what is built: a fire, and an earthquake. A storm is the harbour's, in its site.

    culture = Culture(..., harms=(Fire(earliest=1200, latest=1720, weighs={"density": 1.0}),))
    site = changed(river.dry_valley(), river.EARTHQUAKE, earliest=1522, latest=1760)

Each comes by chance, once in a town unless `most` says more, and between the years a scenario may give. Each
says where it reaches, and what gives way first (`Struck`); `townkit.common.consequences` carries it out. Who
lived in a house that fell still has the plot, and builds again in time: see `households.AfterBlow`.

**The fire is the one blow that sees what is built** (row 385 of `DECISIONS.md`), for it spreads through it.
It is handed the houses, where they are, of what, and how likely each is to be where it begins, and nothing of
people. It begins among the likeliest houses, a wind is drawn, and it takes the houses nearest by a distance
stretched downwind and shrunk upwind, until it has taken its share. Water stops it, and so does a town wall
that is closed. This is the old generator's `events.downwind`, with its numbers.

**The earthquake sees the ground only**, as nature does. It reaches a share of what stands anywhere, and more
on steep ground. The old one took that share of the houses, highest on a draw of their own plus twice their
steepness; on level ground that is the share itself, and each 1 of steepness adds 2 to the chance.
"""

import math
from typing import ClassVar

import numpy as np
import shapely

from townkit.ground.ground import Ground
from townkit.ground.process import Falls, Harm, Process, Struck, happens
from townkit.kernel.clock import Clock
from townkit.kernel.params import guess, param
from townkit.model.fabric import Fabric, OnFabric

from .materials import Weakness


class Count:
    """What a blow remembers: whether it comes to this town at all, and how often it has come."""

    def __init__(self, will: bool) -> None:
        self.will = will
        self.count = 0


def in_years(clock: Clock, earliest: float | None, latest: float | None) -> bool:
    year = clock.now / clock.dates_per_year
    return (earliest is None or year >= earliest) and (latest is None or year <= latest)


def per_year(chance: float, years: float) -> float:
    """How often a year, for something that came with this chance in a turn of so many years."""
    return -math.log(1 - chance) / years


class Fire(OnFabric):
    """A great fire, that begins in one house and spreads through the town with the wind. Water stops it, and
    a town wall that is closed. It comes by chance, between the years it may."""

    seldom_set: ClassVar[tuple[str, ...]] = ("odds", "most", "among", "crowd", "downwind", "upwind")

    name: str = "fire"
    title: str = "the great fire"
    because: str = "Burned in the great fire"

    odds: float = param(1.0, "share", "of the towns where it comes at all", least=0, most=1)
    each_year: float = param(
        guess(round(per_year(0.012, 5), 5)),
        "a year",
        "how often a fire breaks out that spreads, while it may (the old 0.012 in a turn of 5 years)",
        least=0,
    )
    earliest: float | None = param(None, "year", "it does not come before this year. None: any year")
    latest: float | None = param(None, "year", "nor after this one. None: any year")
    houses: int = param(0, "count", "it comes only where so many houses stand, or more", least=0)
    most: int = param(guess(1), "count", "how many times in one town", least=0)
    share: tuple[float, float] = param(
        guess((0.15, 0.35)), "share", "of all houses, how many it reaches: least and most", least=0, most=1
    )
    among: int = param(guess(25), "count", "it begins at one of so many houses, the likeliest", least=1)
    crowd: float = param(
        guess(60.0), "m", "without `weighs`, the likeliest have the most houses within this", least=1
    )
    downwind: float = param(
        guess(2.4), "times", "how much further it reaches with the wind than across it", least=0.01
    )
    upwind: float = param(
        guess(1.5), "times", "how much less far it reaches against the wind than across it", least=0.01
    )
    always: Weakness = "burns"
    """What is built of a material with this weakness falls wherever it reaches."""
    others: float = param(guess(0.55), "share", "of what else it reaches, how much falls", least=0, most=1)
    scar: float = param(guess(25.0), "years", "how long the burnt ground shows it", least=0)

    def begin(self, sees: Fabric, rng: np.random.Generator) -> Count:
        return Count(bool(rng.random() < self.odds))

    def step(self, state: Count, sees: Fabric, clock: Clock, rng: np.random.Generator) -> list[Falls]:
        if not happens(rng, clock, self.each_year):
            return []
        if not state.will or state.count >= self.most or not in_years(clock, self.earliest, self.latest):
            return []
        if not sees.pieces or len(sees.pieces) < self.houses:
            return []
        state.count += 1
        reached = self.spread(sees, rng)
        return [Falls(dict.fromkeys(reached, 1.0), Struck(self.always, self.others, self.scar))]

    def spread(self, sees: Fabric, rng: np.random.Generator) -> list[int]:
        """The ids of the houses it reaches, from where it begins, with the wind."""
        pieces = sees.pieces
        middles = shapely.get_coordinates(shapely.centroid([piece.outline for piece in pieces]))
        share = rng.uniform(*self.share)
        angle = rng.uniform(0, 2 * np.pi)
        wind = np.array([np.cos(angle), np.sin(angle)])
        if self.weighs and len(sees.likely) == len(pieces):
            likely = np.asarray(sees.likely, float)
        else:
            likely = crowded(middles, self.crowd)
        origin = int(rng.choice(np.argsort(likely, kind="stable")[-self.among :]))
        ground = sees.ground
        regions = ground.regions[ground.cells_at(middles)]
        inside = np.zeros(len(pieces), bool)
        if sees.enclosed is not None:
            inside = shapely.contains_xy(sees.enclosed, middles[:, 0], middles[:, 1])
        same = (regions == regions[origin]) & (inside == inside[origin])
        offset = middles - middles[origin]
        along = offset @ wind
        across = offset @ np.array([-wind[1], wind[0]])
        stretched = np.where(along > 0, along / self.downwind, -along * self.upwind)
        distance = np.where(same, stretched**2 + across**2, np.inf)
        nearest = np.argsort(distance, kind="stable")[: round(share * len(pieces))]
        return [pieces[number].id for number in nearest.tolist() if np.isfinite(distance[number])]


def crowded(middles: np.ndarray, metres: float) -> np.ndarray:
    """For each place, how many of them are within so many metres, itself too."""
    tree = shapely.STRtree(np.asarray(shapely.points(middles)))
    found, _ = tree.query(shapely.points(middles), predicate="dwithin", distance=metres)
    return np.bincount(found, minlength=len(middles)).astype(float)


class Earthquake(Process[Ground]):
    """The ground shakes, and old walls fall: the weakest first, and more on steep ground."""

    name: str = "earthquake"
    title: str = "the earthquake"
    because: str = "Brought down by the earthquake"

    odds: float = param(guess(0.6), "share", "of the towns where it comes at all", least=0, most=1)
    each_year: float = param(
        guess(round(per_year(0.05, 5), 5)),
        "a year",
        "how often, while it may (the old 0.05 in a turn of 5 years)",
        least=0,
    )
    earliest: float | None = param(None, "year", "it does not come before this year. None: any year")
    latest: float | None = param(None, "year", "nor after this one. None: any year")
    most: int = param(guess(1), "count", "how many times in one town", least=0)
    share: tuple[float, float] = param(
        guess((0.2, 0.45)),
        "share",
        "of what stands on level ground, how much it reaches: least and most",
        least=0,
        most=1,
    )
    steep: float = param(
        guess(2.0), "share", "more of what stands that it reaches, for each 1 of steepness", least=0
    )
    free: float = param(guess(0.06), "share", "a slope that counts as level", least=0)
    always: Weakness = "weak"
    """What is built of a material with this weakness falls wherever it reaches."""
    others: float = param(guess(0.3), "share", "of what else it reaches, how much falls", least=0, most=1)
    scar: float = param(guess(25.0), "years", "how long the ground shows it", least=0)

    def begin(self, sees: Ground, rng: np.random.Generator) -> Count:
        return Count(bool(rng.random() < self.odds))

    def step(self, state: Count, sees: Ground, clock: Clock, rng: np.random.Generator) -> list[Harm]:
        if not happens(rng, clock, self.each_year):
            return []
        if not state.will or state.count >= self.most or not in_years(clock, self.earliest, self.latest):
            return []
        state.count += 1
        share = rng.uniform(*self.share)
        force = np.clip(share + self.steep * np.maximum(0, sees.slope - self.free), 0, 1)
        return [Harm(np.where(sees.water, 0.0, force), Struck(self.always, self.others, self.scar))]
