"""What houses are built of, and how a household chooses one.

    STONE = Material(
        name="stone",
        lasts=guess((140, 320)),
        pull="material.stone.pull",          # a condition of the times: the eras of the context change it
        rich=guess(4.0),
        rock="stone",
        carry=guess(120),
        imported=guess(0.06),
    )
    BuildHouse(materials=(TIMBER, STONE), ...)

**One draw over all a household may choose from**, as in the old generator: the chance of each is its pull in
this year, times how easily it is had at the plot, times what the household can pay. Every material keeps some
pull and some supply, so no town is ever all of one thing. How long a house of it lasts is for `Wear`.
"""

import math
from collections.abc import Mapping, Sequence

import numpy as np

from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.kernel.params import Parameters, guess, param


class Material(Parameters):
    """What a house is made of: how long it lasts, how much it is wanted, and where it is had."""

    name: str
    lasts: tuple[float, float] = param(
        guess((60.0, 110.0)), "years", "how old a house of it gets that is kept up: least and most", least=0
    )
    left: tuple[float, float] = param(
        guess((10.0, 60.0)), "years", "how long it stands once nobody keeps it up: least and most", least=0
    )
    pull: str = ""
    """The condition of the times: how much it is wanted. Without one, 1."""
    rich: float = param(0.0, "share", "the rich choose it more: by 1 + rich x means", least=0)
    rock: str = ""
    """The site's rock it is dug from, such as "clay"; without it, had anywhere."""
    carry: float = param(guess(120.0), "m", "a haul of level going after which a third is had", least=1)
    imported: float = param(0.0, "share", "what is had anywhere, brought from afar", least=0, most=1)

    def __post_init__(self) -> None:
        super().__post_init__()
        for first, last in (self.lasts, self.left):
            if first >= last:
                raise ValueError(f"the material '{self.name}': {first} to {last} years is no span")

    def still_stand(self, age: float, years_left: float) -> float:
        """The share of its houses that still stand at this age, if they were left so many years ago."""
        return share_beyond(age, self.lasts) * share_beyond(years_left, self.left)

    def supply(self, ground: Ground, place: Place) -> float:
        """How easily it is had here, from 0 to 1: the best rock after the haul, or what is brought."""
        if not self.rock:
            return 1.0
        dug = [
            supply.quality * math.exp(-supply.haul / self.carry)
            for supply in ground.supplies(self.rock, place)
        ]
        return max([self.imported, *dug])


def share_beyond(years: float, bounds: tuple[float, float]) -> float:
    """The share of what ends between two bounds that is not over after so many years."""
    first, last = bounds
    return min(max((last - years) / (last - first), 0), 1)


def chances(
    materials: Sequence[Material], conditions: Mapping[str, float], ground: Ground, place: Place, means: float
) -> list[float]:
    """What each is chosen by, as weights: its pull, how easily it is had, and what the household can pay."""
    return [
        (conditions[one.pull] if one.pull else 1.0) * one.supply(ground, place) * (1 + one.rich * means)
        for one in materials
    ]


def choose(weights: Sequence[float], rng: np.random.Generator) -> int | None:
    """One weighted draw, always, as the old generator did. None if nothing has any weight."""
    total = sum(weights)
    drawn = rng.random() * total
    if total <= 0:
        return None
    return min(int(np.searchsorted(np.cumsum(weights), drawn, "right")), len(weights) - 1)
