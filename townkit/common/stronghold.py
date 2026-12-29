"""A ruler builds a seat of his own: a ring on high ground near the town, its buildings, and a way up to it.

    HALL = Stronghold(
        because="To hold the crossing and take tolls",
        title="The hall",
        buildings=(CompoundBuilding(use="keep", material="stone", parts=((-9, -6, 16, 14),), years=8),),
        away=(85, 220),
        radius=(29, 36),
        way="The way up to the hall",
    )
    Aim(name="seat", project=HALL, when=at_least(households, 10) & none_stands(Hall),
        given=Given(because="...", earliest=1060, spread=50), patience=42)

**Who wants what.** A ruler, from the year the pack gives, while none stands. **Among which options.** Points
round the heart, drawn by chance at `away` metres, on its side of the river (also a dry one), away from
water, and clear of streets and yards. Each is weighed by its height, its slope and how far it is from the
heart, as the old score was, and by any field of `needs`. **How.** The ring is taken, and what is in it
ends. The way up is laid from the gate to the nearest street. Then it is built a building at a time, each
in the years the pack gives it.

Unlike a compound it wants height and distance from the streets, and takes land without paying. This is the
old generator's `stronghold` (`rivertown/events.py`), with its numbers. The old one stood whole at once.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, ClassVar

import numpy as np
import shapely
from shapely import LineString, Point, Polygon, affinity, box

from townkit.ground.features import Flow
from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.ground.raster import NoWayError, route
from townkit.ground.shapes import largest
from townkit.kernel.capabilities import Capability
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.reasons import Fact, Reason, check_facts
from townkit.kernel.records import Record
from townkit.model.projects import Case, Chosen, Column, Options
from townkit.model.works import LongProject, Part, Plan, Step, Works

from .arrivals import Draws
from .barriers import walled
from .centres import CentreKind
from .consequences import IN_A_TOWN
from .found_compound import CompoundBuilding
from .households import dweller_of
from .kinds import Building, Compound, Hall, Heart, Landmark, Plot, Road, Wall
from .road_net import join_at, lay, smooth_line
from .walking import NO_STREET, streets


@dataclass(frozen=True, eq=False)
class Seat:
    """Where a stronghold could stand: the middle of its ring."""

    at: Place
    height: float
    slope: float
    away: float
    """Metres from the heart, in a straight line."""


@dataclass(frozen=True, eq=False)
class Raised(Part):
    """One building of a stronghold."""

    outline: Polygon
    building: CompoundBuilding
    on: int
    """The id of the hall it stands in."""


class RaiseBuilding(Step[Raised]):
    """The next building of the plan, in the order the pack gave them."""

    name: str = "raise_building"
    because: str = "The next building of the plan"

    def build(self, tx: Transaction, works: Works, part: Raised) -> Sequence[Record[Any]]:
        hall = tx.ask.find(Hall, part.on)
        if not hall.geom.buffer(0.5).contains(part.outline):
            tx.give_up("the building would stand outside the ring")
        building = part.building
        made = tx.add(
            Building,
            geom=part.outline,
            plot=part.on,
            material=building.material,
            use=building.use,
            floors=building.floors,
        )
        return (made,)


class Stronghold(LongProject[Seat]):
    """A ring on the highest good ground near the heart, a `Hall`, with its buildings and a way up to it."""

    seldom_set: ClassVar[tuple[str, ...]] = (
        "corners",
        "apart",
        "tries",
        "margin",
        "bank",
        "clear",
        "cost_through_plots",
    )

    name: str = "stronghold"
    own: ClassVar[tuple[Column, ...]] = (
        Column("height", 1.0, "metres above the river", "Height above the river"),
        Column("slope", -25.0, "metres up for each metre along", "Slope of the ground"),
        Column("away", -1 / 14, "metres from the heart, in a straight line", "Distance from the heart"),
    )
    quotes: ClassVar[Mapping[str, str]] = {"buildings": "how many buildings it has"}

    title: str
    """Its name: `The hall`."""
    buildings: tuple[CompoundBuilding, ...]
    """Built one after the other, each in its `years`."""
    step: Step[Any] = field(default_factory=RaiseBuilding)
    away: tuple[float, float] = param(guess((85.0, 220.0)), "m", "from the heart: least and most", least=0)
    radius: tuple[float, float] = param(guess((29.0, 36.0)), "m", "of the ring: least and most", least=1)
    corners: int = param(10, "count", "of the ring. 4 is a square yard", least=3)
    apart: float = param(guess(52.0), "m", "from its middle, where no lane is cut", least=0)
    tries: int = param(500, "count", "points drawn round the heart", least=1)
    margin: float = param(guess(70.0), "m", "from the edge of the map", least=0)
    bank: float = param(guess(37.0), "m", "from open water", least=0)
    clear: float = param(guess(42.0), "m", "from the middle to any street, yard or hall", least=0)
    cost_through_plots: float = param(
        guess(12.0), "share", "what a metre of the way up through a plot adds", least=0
    )
    centre_of: tuple[CentreKind, ...] = ()
    draws: Draws | None = None
    """How many more households come to live in the town once it is finished."""
    way: str = "The way up"
    """The name of the street to it."""
    cleared: str = "Cleared for it"
    """Why what stood in the ring, or on the way up, ended."""
    told: str = "{name} is begun"
    note: str = "It is to have {buildings} buildings."
    short: str = ""
    """On the time line."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.buildings:
            raise ValueError(f"{self} has no buildings")
        for name, sentence in (("told", self.told), ("note", self.note)):
            check_facts(name, sentence, ("name", *self.quotes))

    @property
    def provides(self) -> tuple[Capability, ...]:
        return self.centre_of

    def years(self, option: Seat) -> float:
        return sum(building.years for building in self.buildings)

    def facts(self, option: Seat) -> Mapping[str, Fact]:
        return {"buildings": len(self.buildings)}

    # ---- Where

    def options(self, case: Case) -> Options[Seat]:
        """The old loop: points drawn round the heart, of which the best is taken."""
        ask = case.ask
        hearts = ask.standing(Heart)
        if not hearts:
            return Options([], Places(np.zeros((0, 2))), {"height": [], "slope": [], "away": []})
        ground = ask.ground(Ground)
        heart = hearts[0].geom
        flows = [flow.line for flow in ground.features_of(Flow)]
        kept = [thing.geom for kind in (Road, Compound, Landmark, Wall) for thing in ask.standing(kind)]
        tree = shapely.STRtree(kept)
        found: list[Seat] = []
        rng = case.rng
        for _ in range(self.tries):
            angle, metres = float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(*self.away))
            at = (heart.x + metres * math.cos(angle), heart.y + metres * math.sin(angle))
            if not self.margin < at[0] < ground.width - self.margin:
                continue
            if not self.margin < at[1] < ground.height - self.margin:
                continue
            if not ground.is_same_region(at, (heart.x, heart.y)):
                continue
            # On the heart's side of a river, also where it runs dry.
            if any(LineString([at, (heart.x, heart.y)]).intersects(line) for line in flows):
                continue
            cell = ground.cell_at(at)
            if ground.distance_to_water[cell] < self.bank:
                continue
            if len(tree.query(Point(at), predicate="dwithin", distance=self.clear)):
                continue
            height = float(ground.elevation[cell] - ground.water_level)
            found.append(Seat(at, height, float(ground.slope[cell]), metres))
        return Options(
            found,
            Places([seat.at for seat in found]),
            {
                "height": [seat.height for seat in found],
                "slope": [seat.slope for seat in found],
                "away": [seat.away for seat in found],
            },
        )

    # ---- How

    def begin(self, tx: Transaction, chosen: Chosen[Seat]) -> Plan:
        seat = chosen.option
        rng = chosen.rng
        turned = float(rng.uniform(0, 1.5))
        ring = self.ring(seat.at, turned, rng)
        if any(tx.ask.near(kind, ring, 3.0) for kind in (Compound, Landmark)):
            tx.give_up("somebody has built there since")
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        why = Reason(f"{key}.cleared")
        IN_A_TOWN.cut_through(tx, ring.buffer(3.0), why)
        ways = self.way_up(tx, seat.at, ring, why)
        hall = tx.add(
            Hall,
            title=self.title,
            geom=ring,
            centre_of=self.centre_of,
            apart=self.apart,
            ways=tuple(road.id for road in ways),
            draws=self.draws.draw if self.draws else None,
        )
        parts = tuple(
            Raised(building.use, float(building.years), outline, building, hall.id)
            for building, outline in zip(self.buildings, self.footprints(seat.at, turned), strict=True)
        )
        facts: dict[str, Fact] = {"name": self.title, "buildings": len(self.buildings)}
        short = Reason(f"{key}.short") if self.short else None
        tx.tell(Reason(f"{key}.told", facts), Reason(f"{key}.note", facts), short=short)
        return Plan(ground=ring, parts=parts, stands=(hall,))

    def ring(self, at: Place, turned: float, rng: np.random.Generator) -> Polygon:
        """A ring of `corners`, each at a radius of its own."""
        step = 2 * math.pi / self.corners
        corners = []
        for number in range(self.corners):
            metres = float(rng.uniform(*self.radius))
            angle = turned + number * step
            corners.append((at[0] + metres * math.cos(angle), at[1] + metres * math.sin(angle)))
        return Polygon(corners)

    def footprints(self, at: Place, turned: float) -> list[Polygon]:
        """The buildings about the middle, turned with the ring, as the old `footprints`."""
        found: list[Polygon] = []
        for building in self.buildings:
            boxes = [
                box(x - long / 2, y - wide / 2, x + long / 2, y + wide / 2)
                for x, y, long, wide in building.parts
            ]
            outline = affinity.rotate(shapely.union_all(boxes), math.degrees(turned), origin=(0, 0))
            found.append(largest(affinity.translate(outline, *at)))
        return found

    def way_up(self, tx: Transaction, at: Place, ring: Polygon, why: Reason) -> list[Road]:
        """The cheapest way from the middle to the heart, as far as the first street: through plots it costs
        more, and round yards and halls very much more. Nothing is laid if it is short, or meets water."""
        ask = tx.ask
        ground = ask.ground(Ground)
        cost = ground.cost.copy()
        lived = [plot.geom for plot in ask.standing(Plot) if dweller_of(ask, plot) is not None]
        if lived:
            cost[ground.cells_in(shapely.union_all(lived))] += self.cost_through_plots
        yards = [thing.geom for kind in (Compound, Hall) for thing in ask.standing(kind)]
        if yards:
            cost[ground.cells_in(shapely.union_all(yards))] = 300.0
        on_street = ask.view(streets, now=True).ids != NO_STREET
        cost[on_street] = 0.4
        # Through a wall only at a gate.
        cost[ask.view(walled)] = np.inf
        heart = ask.standing(Heart)[0].geom
        try:
            rows, columns = route(cost, ground.cell_at(at), ground.cell_at((heart.x, heart.y)))
        except NoWayError:
            return []
        reached = np.flatnonzero(on_street[rows, columns])
        last = int(reached[0]) if len(reached) else len(rows) - 1
        places = [
            (float(east), float(south))
            for east, south in ground.places_of((rows[: last + 1], columns[: last + 1]))
        ]
        if len(places) < 3:
            return []
        places[-1] = join_at(tx, places[-1], 0.0)
        line = smooth_line(places, 4.0).difference(ring.buffer(1.0))
        pieces = [one for one in shapely.get_parts(line).tolist() if isinstance(one, LineString)]
        if not pieces:
            return []
        line = max(pieces, key=lambda one: one.length)
        if line.length <= 8 or line.intersects(ground.water_outline):
            return []
        IN_A_TOWN.cut_through(tx, line.buffer(3.4), why)
        laid = lay(tx, line, 110.0)
        for road in laid:
            tx.change(road).title = self.way
        return laid

    def sentences(self, key: str) -> dict[str, str]:
        told = {f"{key}.told": self.told, f"{key}.note": self.note, f"{key}.cleared": self.cleared}
        short = {f"{key}.short": self.short} if self.short else {}
        return super().sentences(key) | told | short
