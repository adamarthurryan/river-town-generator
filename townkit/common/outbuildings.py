"""What a household builds beside its house, years after: a workshop in the back yard, a room over the lane.

    BuildHouse(..., fill_yard=FillYard(material=TIMBER, because="The yard is built over as the town fills"))
    BuildHouse(..., span_lane=SpanLane(condition="lane.cover_rate", because="Built over the lane"))

**Who wants what.** The household that lives in the house, now and then: each house that could has a chance in
each year, and the fuller the town, the higher it is. These are the old generator's rules, which drew for each
plot in each turn. **How.** A building of the household's own, on its plot or over the lane beside it. It is
part of the house, and falls with it: `households.fall_with_their_houses`.

**Why the chance is drawn by the cause.** A want of many draws once how long it takes until somebody gets
round to it. Here each house has a rate of its own. So the cause names as lacking only those houses whose draw
for this year came up, from a stream of the house, and the want is met in the turn, as any want of homes.
"""

import math
from abc import ABC, abstractmethod
from typing import Any, ClassVar

import numpy as np
import shapely
from shapely import LineString, Polygon

from townkit.ground.ground import Ground
from townkit.ground.shapes import GRID, polygons_of
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.views import View
from townkit.model.actors import members_of
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.projects import Case, Chosen, Options, Project

from .centres import HEART
from .households import Craft, Household, home_of, house_on, households, outbuildings_on
from .kinds import Building, Compound, Landmark, Plot, Road
from .materials import Material
from .walking import ON_FOOT, Walking
from .widen_street import grade_of

NEAR_PLOTS = 12.0
"""Metres from a room over the lane within which plots are looked at, to cut it to the lane."""


class Outbuilding(Project[Plot], ABC):
    """Built by a household beside its house, now and then. It falls with the house."""

    use: str
    full: float = param(guess(215.0), "households", "of a full town; the chance grows with fullness", least=1)
    takes: float = param(guess(0.5), "years", "to build it", least=0)

    @abstractmethod
    def ready(self, ask: Ask, plot: Plot, house: Building) -> bool:
        """Whether this house could have it now."""

    @abstractmethod
    def rate(self, eyes: Eyes, plot: Plot, house: Building) -> float:
        """The chance in a year, in a full town."""

    @abstractmethod
    def outline(self, ask: Ask, plot: Plot, house: Building, rng: np.random.Generator) -> Polygon | str:
        """Its walls, or why there is no room for it."""

    def material_of(self, house: Building) -> str:
        return house.material

    def options(self, case: Case) -> Options[Plot]:
        own = [
            (plot, one)
            for one in case.want.members
            if isinstance(one, Household) and (plot := home_of(case.ask, one))
        ]
        return Options([plot for plot, _ in own], only_for=[one for _, one in own])

    def years(self, option: Plot) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Plot]) -> None:
        plot = chosen.option
        house = house_on(tx.ask, plot)
        if house is None or not self.ready(tx.ask, plot, house):
            tx.give_up("the house is no more as it was")
        outline = self.outline(tx.ask, plot, house, chosen.rng)
        if isinstance(outline, str):
            tx.give_up(outline)
        tx.add(
            Building,
            cause=chosen.reason,
            geom=outline,
            plot=plot.id,
            material=self.material_of(house),
            use=self.use,
            floors=1,
            spans=isinstance(self, SpanLane),
            outbuilding=True,
        )


class NowAndThen(Cause):
    """Households whose house could have it, and whose chance came up this year."""

    project: Outbuilding
    craft: Craft | None = None

    @property
    def conditions(self) -> tuple[str, ...]:
        return (self.project.condition,) if isinstance(self.project, SpanLane) else ()

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        ask = eyes.ask
        fullness = ask.view(households) / self.project.full
        lacking: list[Household] = []
        for one in members_of(ask, actor, Household):
            if one.craft is not self.craft or (plot := home_of(ask, one)) is None:
                continue
            house = house_on(ask, plot)
            if house is None or not self.project.ready(ask, plot, house):
                continue
            chance = 1 - math.exp(-self.project.rate(eyes, plot, house) * fullness * eyes.years)
            if ask.draws_of(house, f"{self.project.name} in {ask.year}").random() < chance:
                lacking.append(one)
        return Lack(1 if lacking else 0, tuple(lacking))

    def __str__(self) -> str:
        whose = self.craft.name if self.craft else "household"
        return f"a {whose} gets round to it: {self.project.use}"


# ---- A workshop in the back yard


class Shed(Parameters):
    """How a building in the yard is laid out. The old generator's numbers."""

    edge: float = param(
        guess(0.06), "share", "of the plot, left open at its side and back", least=0, most=0.4
    )
    wide: tuple[float, float] = param(
        guess((0.4, 0.6)), "share", "of the width, where it ends", least=0, most=1
    )
    deep: tuple[float, float] = param(
        guess((0.2, 0.42)), "share", "of the depth, how deep it is", least=0, most=1
    )
    smallest: float = param(guess(14.0), "m2", "the least that is built", least=0)


class FillYard(Outbuilding):
    """A workshop or store in the back yard of an old plot; sooner near the heart."""

    seldom_set: ClassVar[tuple[str, ...]] = ("often", "after", "near", "sooner")

    name: str = "fill_yard"
    use: str = "workshop or store"
    material: Material
    often: float = param(guess(0.01), "share", "of yards that could be, built over in a year", least=0)
    after: float = param(guess(50.0), "years", "how old the plot must be", least=0)
    near: float = param(guess(220.0), "m", "a walk to the heart within which it is sooner", least=0)
    sooner: tuple[float, float] = param(
        guess((2.0, 0.6)), "times", "the chance there, and further out", least=0
    )
    shed: Shed = Shed()
    walking: Walking = ON_FOOT

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.walking.ways_to(HEART),)

    def ready(self, ask: Ask, plot: Plot, house: Building) -> bool:
        built = outbuildings_on(ask, plot)
        return ask.year - plot.start > self.after and not any(not one.spans for one in built)

    def rate(self, eyes: Eyes, plot: Plot, house: Building) -> float:
        doorstep = eyes.ask.ground(Ground).cell_at(plot.frame.at(0.5, 0))
        walk = float(eyes.outlook.view(self.walking.ways_to(HEART)).distance[doorstep])
        nearer, further = self.sooner
        return self.often * (nearer if walk < self.near else further)

    def material_of(self, house: Building) -> str:
        return self.material.name

    def outline(self, ask: Ask, plot: Plot, house: Building, rng: np.random.Generator) -> Polygon | str:
        return in_the_yard(self.shed, plot, house, rng)


def in_the_yard(shed: Shed, plot: Plot, house: Building, rng: np.random.Generator) -> Polygon | str:
    """On one side of the yard, from just behind the house. The draws are those of the old generator."""
    frame = plot.frame
    right = int(rng.choice([0, 1]))
    along = (shed.edge, rng.uniform(*shed.wide)) if right else (rng.uniform(*shed.wide), 1 - shed.edge)
    start = back_of(house, plot) + rng.uniform(0, shed.edge)
    end = min(1 - shed.edge, start + rng.uniform(*shed.deep))
    if end <= start:
        return "there is no room in the yard"
    walls = frame.part(along, (start, end)).intersection(plot.geom.buffer(-0.3), grid_size=GRID)
    piece = max(polygons_of(walls).geoms, key=lambda one: one.area, default=Polygon())
    return piece if piece.area > shed.smallest else "there is no room in the yard"


class WorkYard(Parameters):
    """What a craft builds in its yard with its house: a tan yard, a forge. It falls with the house.

    BuildHouse(..., use="smithy", work_yard=WorkYard(use="forge", material=TIMBER, because="..."))
    """

    use: str
    material: Material
    because: str
    """Why it stands, as a plain fact."""
    shed: Shed = Shed()

    def build(
        self, tx: Transaction, plot: Plot, house: Building, rng: np.random.Generator, why: Reason
    ) -> None:
        """If the yard has no building yet, and there is room. Otherwise nothing is built, as in the old."""
        if any(not one.spans for one in outbuildings_on(tx.ask, plot)):
            return
        outline = in_the_yard(self.shed, plot, house, rng)
        if isinstance(outline, str):
            return
        tx.add(
            Building,
            cause=why,
            geom=outline,
            plot=plot.id,
            material=self.material.name,
            use=self.use,
            floors=1,
            outbuilding=True,
        )


def back_of(house: Building, plot: Plot) -> float:
    """How far back on its plot the house reaches, as a share of the depth."""
    frame = plot.frame
    front = LineString([frame.front_start, frame.front_end])
    corners = shapely.points(np.asarray(house.geom.exterior.coords))
    return float(shapely.distance(front, corners).max()) / frame.depth


# ---- A room over the lane


class Room(Parameters):
    """How a room over the lane is laid out. The old generator's numbers."""

    width: tuple[float, float] = param(guess((3.0, 5.0)), "m", "along the street", least=1)
    across: float = param(guess(9.6), "m", "from its own front over the street, to the house across", least=1)
    apart: float = param(guess(7.0), "m", "from another room over a street", least=0)


class SpanLane(Outbuilding):
    """A room over a narrow street, from the house to the one across.

    Not over a wider one: loaded animals need the height."""

    name: str = "span_lane"
    use: str = "room over the lane"
    condition: str
    """The condition of the times: the share of houses that could, given one in a year."""
    highest: int = param(1, "grade", "of the widest street built over", least=0)
    room: Room = Room()

    def ready(self, ask: Ask, plot: Plot, house: Building) -> bool:
        road = ask.find(Road, plot.road)
        built = outbuildings_on(ask, plot)
        return grade_of(road) <= self.highest and not any(one.spans for one in built)

    def rate(self, eyes: Eyes, plot: Plot, house: Building) -> float:
        return eyes.ask.condition(self.condition)

    def outline(self, ask: Ask, plot: Plot, house: Building, rng: np.random.Generator) -> Polygon | str:
        frame = plot.frame
        start, end = np.array(frame.front_start), np.array(frame.front_end)
        wide = float(np.hypot(*(end - start)))
        along = (end - start) / wide
        out = np.array(frame.at(0.5, 0)) - np.array(frame.at(0.5, 1))
        out = out / np.hypot(*out)
        width = rng.uniform(*self.room.width)
        corner = start + along * rng.uniform(0.2, max(0.3, wide - width - 0.2))
        far = corner + out * self.room.across
        room = Polygon([corner - out, corner + along * width - out, far + along * width, far])
        plots = ask.near(Plot, room, NEAR_PLOTS)
        rest = shapely.difference(room, shapely.union_all([one.geom for one in plots]), grid_size=GRID)
        walls = max(polygons_of(rest).geoms, key=lambda one: one.area, default=Polygon())
        if walls.is_empty or walls.distance(plot.geom) > 0.1:
            return "there is no room over the street"
        meets = shapely.Point(far + along * width / 2)
        if not any(
            one.id != plot.id and house_on(ask, one) and one.geom.distance(meets) < 0.3 for one in plots
        ):
            return "no house stands across the street"
        if any(
            one.spans and one.geom.distance(walls) < self.room.apart
            for one in ask.near(Building, walls, self.room.apart)
        ):
            return "another room is built over the street nearby"
        if ask.near(Compound, walls, 0) or ask.near(Landmark, walls, 0):
            return "it would reach over a yard"
        return walls
