"""The fields that every town has: of the ground, of the walk to each kind of centre, and of who lives there.

All numbers are those of the old generator, `rivertown/fields.py`, which had no source for them.
"""

import math
from collections.abc import Iterable
from typing import Any, ClassVar

import numpy as np
import shapely

from townkit.ground.features import FLOW, LANDING, Flow
from townkit.ground.field import NOT_SAID, PER_HUNDRED, PERCENT, Field, Places, Sight, Unit, fading
from townkit.ground.maps import Numbers
from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Capability
from townkit.kernel.params import guess, param
from townkit.kernel.views import View, view

from .centres import COMMON_CENTRES, HEART, CentreKind
from .kinds import Plot
from .quay import landing_in_use
from .walking import NEW_STREET, NO_STREET, ON_FOOT, Walking, centres_of, streets, walk_from

# ---- Of the ground


class Steepness(Field):
    name: str = "steepness"
    meaning: str = "how much steeper it is than what costs a builder nothing, in metres for each metre"
    low: str = "Level"
    high: str = "Steep"
    measures: str = "Slope above what costs a builder nothing"
    unit: ClassVar[Unit] = PERCENT
    runs: ClassVar[tuple[float, float]] = (0, 0.05)

    free: float = param(guess(0.06), "share", "a slope that costs a builder nothing", least=0)

    def at(self, sight: Sight, places: Places) -> Numbers:
        slope = sight.ground.slope[sight.ground.cells_at(places.middles)]
        return np.maximum(0, slope - self.free)


class Flood(Field):
    name: str = "flood"
    meaning: str = (
        "0 on dry land, 1 if the front or the middle of the place floods, 2 if both do. A point, such as a "
        "spot on a road, is its own front and middle: 2 if it floods"
    )
    low: str = "Dry"
    high: str = "Floods"
    measures: str = "Parts of the place that flood, its front and its middle"
    unit: ClassVar[Unit] = Unit(" of 2")
    runs: ClassVar[tuple[float, float]] = (0, 2)

    def at(self, sight: Sight, places: Places) -> Numbers:
        ground = sight.ground
        # A lot at the end of a street that is not there yet has its front there, beside its middle.
        fronts = np.where((places.facing == NEW_STREET)[:, None], places.middles, places.fronts)
        front = ground.wet[ground.cells_at(fronts)]
        middle = ground.wet[ground.cells_at(places.middles)]
        return front.astype(float) + middle


class Water(Field):
    """Open water, and every flow, which may be too narrow for the map of water, as a channel is. A flow is
    water one can draw and rinse in, wherever it runs. On a river its line lies in the open water, so it
    changes nothing there (seeds 1 to 8 of both valleys were measured)."""

    name: str = "water"
    meaning: str = "how near open or running water is: 1 at its edge, 0 far from it"
    low: str = "Far from water"
    high: str = "At the water"
    measures: str = "Nearness to water"
    unit: ClassVar[Unit] = PER_HUNDRED

    reach: float = param(guess(40.0), "m", "how far from the water about a third is left", least=1)

    def at(self, sight: Sight, places: Places) -> Numbers:
        ground = sight.ground
        metres = ground.distance_to_water[ground.cells_at(places.middles)]
        flows = [flow.line for flow in ground.features_of(Flow)]
        if flows and len(places):
            # Only on the map: a river runs on beyond its edge, where the map has no water.
            running = shapely.MultiLineString(flows).intersection(ground.outline)
            metres = np.minimum(metres, shapely.distance(shapely.points(places.middles), running))
        return fading(metres, self.reach)


class FlowBelow(Field):
    name: str = "flow.below"
    meaning: str = (
        "how far down running water: 0 beside a centre, 1 well below it, -1 well above it. A place far from "
        "the water has it too"
    )
    low: str = "Upstream"
    high: str = "Downstream"
    measures: str = "How far downstream of {centre}, with upstream below 0"
    unit: ClassVar[Unit] = PER_HUNDRED
    runs: ClassVar[tuple[float, float]] = (-1, 1)

    centre: CentreKind = HEART
    """From where it is measured. If there are several, only what is below all of them is below. If there is
    none, it is 0 everywhere."""
    far: float = param(guess(200.0), "m", "from here on it makes no difference how far", least=1)

    def __post_init__(self) -> None:
        name_the_centre(self)
        super().__post_init__()

    @property
    def requires(self) -> tuple[Capability, ...]:
        return FLOW, self.centre

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (centres_of(self.centre),)

    def at(self, sight: Sight, places: Places) -> Numbers:
        centres = sight.view(centres_of(self.centre))
        if not len(centres):
            return np.zeros(len(places))
        below = [sight.ground.metres_below((east, south), places.middles) for east, south in centres.tolist()]
        return np.clip(np.min(below, axis=0) / self.far, -1, 1)


class NearLanding(Field):
    """In a straight line, as the old field: ships are seen from afar, and goods are carried the short way."""

    name: str = "landing"
    meaning: str = "how near the place is where boats come in: 1 there, 0 far from it"
    low: str = "Far from the landing"
    high: str = "At the landing"
    measures: str = "Nearness to where boats come in"
    unit: ClassVar[Unit] = PER_HUNDRED

    reach: float = param(guess(90.0), "m", "how far from the landing about a third is left", least=1)

    @property
    def requires(self) -> tuple[Capability, ...]:
        return (LANDING,)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (landing_in_use,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        """From the landing in use: the quay that serves, or where boats come ashore."""
        landing = sight.view(landing_in_use)
        if landing is None:
            return np.zeros(len(places))
        metres = np.hypot(*(places.middles - landing.place).T)
        return fading(np.asarray(metres, float), self.reach)


# ---- Of the walk to a centre, and of the street in front


class Near(Field):
    """It fades with the walk, so it counts most close by. In a bigger town the same walk seems shorter."""

    name: str = ""
    """If it is not given, it follows from the centre: `near.trade`."""
    meaning: str = "how near a centre is on foot: 1 there, 0 far from it, and 0 everywhere if there is none"
    low: str = "Far"
    high: str = "Near"
    measures: str = "Nearness on foot to {centre}"
    unit: ClassVar[Unit] = PER_HUNDRED

    centre: CentreKind
    walking: Walking = ON_FOOT
    reach: float = param(guess(80.0), "m", "a walk after which about a third is left, in a hamlet", least=1)
    growth: float = param(
        guess(6.0), "m", "how much further that is for each step of the square root of the homes", least=0
    )

    def __post_init__(self) -> None:
        name_after_centre(self, "near")
        name_the_centre(self)
        super().__post_init__()

    @property
    def requires(self) -> tuple[Capability, ...]:
        return (self.centre,)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return self.walking.ways_to(self.centre), homes

    def at(self, sight: Sight, places: Places) -> Numbers:
        ways = sight.view(self.walking.ways_to(self.centre))
        walk = walk_from(ways, places, sight.ground.cells_at(places.fronts))
        return fading(walk, self.reach + self.growth * np.sqrt(len(sight.view(homes))))


class Walk(Field):
    """It grows with every metre, so it counts far out too, where `Near` hardly tells places apart."""

    name: str = ""
    """If it is not given, it follows from the centre: `walk.trade`."""
    meaning: str = "hours on foot to a centre, by street or not. 0 everywhere if there is none"
    low: str = "Close by"
    high: str = "A long walk"
    measures: str = "Length of walk to {centre}"
    unit: ClassVar[Unit] = Unit(" min", lambda hours: 60 * hours)
    runs: ClassVar[tuple[float, float]] = (0, 0.15)

    centre: CentreKind
    walking: Walking = ON_FOOT
    pace: float = param(guess(4800.0), "m", "how far one gets in an hour", least=1)

    def __post_init__(self) -> None:
        name_after_centre(self, "walk")
        name_the_centre(self)
        super().__post_init__()

    @property
    def requires(self) -> tuple[Capability, ...]:
        return (self.centre,)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return self.walking.ways_to(self.centre), centres_of(self.centre)

    def at(self, sight: Sight, places: Places) -> Numbers:
        if not len(sight.view(centres_of(self.centre))):
            return np.zeros(len(places))
        ways = sight.view(self.walking.ways_to(self.centre))
        return walk_from(ways, places, sight.ground.cells_at(places.fronts)) / self.pace


class Centrality(Near):
    """Nearness to the heart that fades alike in a town of any size, as the old `centrality`. Land value
    weighs it."""

    name: str = "centrality"
    meaning: str = "how near the heart is on foot, alike in a town of any size: 1 there, 0 far from it"
    measures: str = "Nearness on foot to {centre}, alike in any town"
    centre: CentreKind = HEART
    reach: float = param(guess(260.0), "m", "a walk after which about a third is left", least=1)
    growth: float = param(0.0, "m", "how much further that is for each step of the square root of the homes")


def name_after_centre(field: Near | Walk, sort: str) -> None:
    if not field.name:
        object.__setattr__(field, "name", f"{sort}.{field.centre.short}")


def name_the_centre(field: Near | Walk | FlowBelow) -> None:
    """Puts what the centre is where `measures` has `{centre}`."""
    object.__setattr__(field, "measures", field.measures.replace("{centre}", field.centre.meaning))


class Passers(Field):
    name: str = "traffic"
    meaning: str = "how many pass in front, on a scale of logarithms: the first passers-by matter most"
    low: str = "Quiet"
    high: str = "Busy"
    measures: str = "Passers-by on the street in front"
    # The average is taken before this, on the scale that is weighed. So a few busy streets hardly raise it.
    unit: ClassVar[Unit] = Unit(seen_as=math.expm1)
    runs: ClassVar[tuple[float, float]] = (0, 5)

    walking: Walking = ON_FOOT
    unknown: float = param(
        guess(1.0), "count", "the traffic people expect on a street that was made this turn", least=0
    )

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return streets, self.walking.traffic

    def at(self, sight: Sight, places: Places) -> Numbers:
        found = sight.view(streets)
        rows, columns = found.nearest
        fronts = sight.ground.cells_at(places.fronts)
        nearest = found.ids[rows[fronts], columns[fronts]]
        in_front = np.where(places.facing == NOT_SAID, nearest, places.facing)
        flow = sight.view(self.walking.traffic).flow
        # A street that is not there yet has nobody on it: a lane cut there gets few but its own.
        passing = [
            0 if one in (NO_STREET, NEW_STREET) else flow.get(one, self.unknown) for one in in_front.tolist()
        ]
        return np.log1p(np.array(passing, float))


# ---- Of who lives there


@view(depends=(Plot,))
def homes(ask: Ask) -> Numbers:
    """The middle of each plot that people live on, with a line for each."""
    outlines = np.array([plot.geom for plot in ask.standing(Plot) if plot.is_lived_on], object)
    # All at once, for this is worked out again after each plot that is taken.
    return shapely.get_coordinates(shapely.centroid(outlines)).reshape(-1, 2)


class Neighbours(Field):
    """It is live: whoever took the plot next door a moment ago is a neighbour."""

    name: str = "neighbours"
    meaning: str = "how many homes are next to the place, from 0 to the most that count"
    low: str = "Alone"
    high: str = "Among neighbours"
    measures: str = "Homes next door, up to the most that count"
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
    measures: str = "Homes round about, beside those of a full quarter"
    unit: ClassVar[Unit] = PERCENT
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


def fields_of_every_town(
    walking: Walking = ON_FOOT, centres: Iterable[CentreKind] = COMMON_CENTRES
) -> tuple[Field, ...]:
    """With the numbers they have by default. For a kind of centre of its own a pack adds it to `centres`."""
    to_centres = [kind(centre=centre, walking=walking) for centre in centres for kind in (Near, Walk)]
    return (
        Steepness(),
        Flood(),
        Water(),
        FlowBelow(),
        NearLanding(),
        *to_centres,
        Centrality(walking=walking),
        Passers(walking=walking),
        Neighbours(),
        Density(),
    )
