"""The fields that every town has. Those that need streets, or a walk to a centre, come with task 3.2.

All numbers are those of the old generator, `rivertown/fields.py`, which had no source for them.
"""

from typing import Any, ClassVar

import numpy as np
import shapely

from townkit.ground.features import FLOW
from townkit.ground.field import Field, Places, Sight, fading
from townkit.ground.maps import Numbers, Place
from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Capability
from townkit.kernel.params import guess, param
from townkit.kernel.views import View, view

from .kinds import Plot

# ---- Of the ground


class Steepness(Field):
    name: str = "steepness"
    meaning: str = "how much steeper it is than what costs a builder nothing, in metres for each metre"
    low: str = "Level"
    high: str = "Steep"
    runs: ClassVar[tuple[float, float]] = (0, 0.3)

    free: float = param(guess(0.06), "share", "a slope that costs a builder nothing", least=0)

    def at(self, sight: Sight, places: Places) -> Numbers:
        slope = sight.ground.slope[sight.ground.cells_at(places.middles)]
        return np.maximum(0, slope - self.free)


class Flood(Field):
    name: str = "flood"
    meaning: str = "0 on dry land, 1 if the front or the middle of the place floods, 2 if both do"
    low: str = "Dry"
    high: str = "Floods"
    runs: ClassVar[tuple[float, float]] = (0, 2)

    def at(self, sight: Sight, places: Places) -> Numbers:
        ground = sight.ground
        front = ground.wet[ground.cells_at(places.fronts)]
        middle = ground.wet[ground.cells_at(places.middles)]
        return front.astype(float) + middle


class Water(Field):
    name: str = "water"
    meaning: str = "how near open water is: 1 at the bank or the shore, 0 far from it"
    low: str = "Far from water"
    high: str = "At the water"

    reach: float = param(guess(40.0), "m", "how far from the water about a third is left", least=1)

    def at(self, sight: Sight, places: Places) -> Numbers:
        metres = sight.ground.distance_to_water[sight.ground.cells_at(places.middles)]
        return fading(metres, self.reach)


class FlowBelow(Field):
    name: str = "flow.below"
    meaning: str = "how far down running water: 0 beside the centre, 1 well below it, -1 well above it"
    low: str = "Upstream"
    high: str = "Downstream"
    runs: ClassVar[tuple[float, float]] = (-1, 1)

    centre: View[Place | None]
    """From where it is measured. If the view answers None there is no centre now, and it is 0 everywhere."""
    far: float = param(guess(200.0), "m", "from here on it makes no difference how far", least=1)

    @property
    def requires(self) -> tuple[Capability, ...]:
        return (FLOW,)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.centre,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        centre = sight.view(self.centre)
        if centre is None:
            return np.zeros(len(places))
        return np.clip(sight.ground.metres_below(centre, places.middles) / self.far, -1, 1)


# ---- Of who lives there


@view(depends=(Plot,))
def homes(ask: Ask) -> Numbers:
    """The middle of each plot that people live on, with a line for each."""
    middles = [plot.geom.centroid for plot in ask.standing(Plot) if plot.is_lived_on]
    return np.array([(middle.x, middle.y) for middle in middles], float).reshape(-1, 2)


class Neighbours(Field):
    """It is live: whoever took the plot next door a moment ago is a neighbour."""

    name: str = "neighbours"
    meaning: str = "how many homes are next to the place, from 0 to the most that count"
    low: str = "Alone"
    high: str = "Among neighbours"
    runs: ClassVar[tuple[float, float]] = (0, 3)
    live: ClassVar[bool] = True

    within: float = param(guess(26.0), "m", "a home as near as this is next door, middle to middle", least=1)
    most: int = param(guess(3), "count", "more neighbours than this make no difference", least=1)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (homes,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        return np.minimum(count_near(places.middles, sight.view(homes), self.within), self.most)


class Density(Field):
    """It is live, or all who come in one turn would crowd into the same good spot without seeing it fill."""

    name: str = "density"
    meaning: str = "how thickly people live round about: 0 where nobody does, 1 in a full quarter"
    low: str = "Open"
    high: str = "Crowded"
    live: ClassVar[bool] = True

    within: float = param(guess(100.0), "m", "how far round about reaches", least=1)
    full: float = param(guess(50.0), "count", "homes within that distance that make a full quarter", least=1)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (homes,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        return count_near(places.middles, sight.view(homes), self.within) / self.full


def count_near(places: Numbers, others: Numbers, metres: float) -> Numbers:
    """How many of the others are within so many metres of each place."""
    tree = shapely.STRtree(np.asarray(shapely.points(others)))
    found, _ = tree.query(shapely.points(places), predicate="dwithin", distance=metres)
    return np.bincount(found, minlength=len(places)).astype(float)


def fields_of_every_town(centre: View[Place | None]) -> tuple[Field, ...]:
    """With the numbers they have by default. `centre` is what `flow.below` is measured from."""
    return Steepness(), Flood(), Water(), FlowBelow(centre=centre), Neighbours(), Density()
