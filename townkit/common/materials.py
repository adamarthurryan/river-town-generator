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

**What gives way in a blow.** A material may burn, or be weak when the ground shakes. A fire or an earthquake
names the weakness in a word (`Struck.always`), and what has it falls wherever the blow reaches. Who builds
again where it fell chooses such a material less, by `after_loss`.

**Salvage.** A material dug from rock is had from a ruin of it too, as from a quarry beside it: the old
`past.salvage`. Nothing makes a ruin before phase 6, which brings one people after another.
"""

import math
from collections.abc import Mapping, Sequence
from typing import Literal

import numpy as np
import shapely

from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.kernel.ask import Ask
from townkit.kernel.params import Parameters, guess, param

from .kinds import OldWall, Ruin

type Weakness = Literal["burns", "weak"]
WEAKNESSES: tuple[Weakness, ...] = ("burns", "weak")
"""The words by which a blow names what gives way first."""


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
    burns: bool = False
    """A fire takes all of it that it reaches."""
    weak: bool = False
    """It falls first when the ground shakes."""
    after_loss: float = param(
        1.0, "share", "its pull, for whoever builds again where a blow brought it down", least=0, most=1
    )

    def has(self, weakness: str) -> bool:
        """Whether it gives way first in a blow that names this weakness. No material has the empty one."""
        if weakness and weakness not in WEAKNESSES:
            raise ValueError(f"'{weakness}' is no weakness of a material: one of {', '.join(WEAKNESSES)}")
        return bool(weakness) and bool(getattr(self, weakness))

    def __post_init__(self) -> None:
        super().__post_init__()
        for first, last in (self.lasts, self.left):
            if first >= last:
                raise ValueError(f"the material '{self.name}': {first} to {last} years is no span")

    def still_stand(self, age: float, years_left: float) -> float:
        """The share of its houses that still stand at this age, if they were left so many years ago."""
        return share_beyond(age, self.lasts) * share_beyond(years_left, self.left)

    def supply(self, ground: Ground, place: Place, salvaged: float = 0.0) -> float:
        """How easily it is had here, from 0 to 1: the best rock after the haul, what is brought, or what is
        `salvaged` from ruins (`salvage`)."""
        if not self.rock:
            return 1.0
        dug = [
            supply.quality * math.exp(-supply.haul / self.carry)
            for supply in ground.supplies(self.rock, place)
        ]
        return max([self.imported, salvaged, *dug])


def salvage(ask: Ask, material: Material, place: Place) -> float:
    """How easily a material is had from the ruins here: 1 beside one of it, fading with the haul as from a
    quarry. 0 where there is none, and for a material that is not dug (the old `past.salvage`)."""
    if not material.rock:
        return 0.0
    east, south = place
    metres = [
        ruin.geom.centroid.distance(shapely.Point(east, south))
        for kind in (Ruin, OldWall)
        for ruin in ask.standing(kind)
        if ruin.material == material.name
    ]
    return math.exp(-min(metres) / material.carry) if metres else 0.0


def share_beyond(years: float, bounds: tuple[float, float]) -> float:
    """The share of what ends between two bounds that is not over after so many years."""
    first, last = bounds
    return min(max((last - years) / (last - first), 0), 1)


def chances(
    materials: Sequence[Material],
    conditions: Mapping[str, float],
    ground: Ground,
    place: Place,
    means: float,
    *,
    salvaged: Sequence[float] = (),
    shunned: str = "",
) -> list[float]:
    """What each is chosen by, as weights: its pull, how easily it is had, and what the household can pay.
    `salvaged` is what each is had from ruins here. A material that gave way first in the blow that brought
    the last house down here (`shunned`) is chosen less, by its `after_loss`."""
    from_ruins = list(salvaged) or [0.0] * len(materials)
    return [
        (conditions[one.pull] if one.pull else 1.0)
        * one.supply(ground, place, ruins)
        * (1 + one.rich * means)
        * (one.after_loss if one.has(shunned) else 1.0)
        for one, ruins in zip(materials, from_ruins, strict=True)
    ]


def choose(weights: Sequence[float], rng: np.random.Generator) -> int | None:
    """One weighted draw, always, as the old generator did. None if nothing has any weight."""
    total = sum(weights)
    drawn = rng.random() * total
    if total <= 0:
        return None
    return min(int(np.searchsorted(np.cumsum(weights), drawn, "right")), len(weights) - 1)
