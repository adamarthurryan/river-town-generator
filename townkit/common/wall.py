"""A town wall: raised a stretch at a time, each with its gates, and a wall only when it is closed. Whoever
holds it may take it down, and its line becomes a ring street.

    WALL = Enclose(because="Raids, and a ruler who wants gates to tax", title="Town wall", material="stone")
    Aim(name="wall", project=WALL, when=at_least(households, 90) & none_stands(Wall),
        given=Given(because="...", earliest=1220, spread=80), patience=62)
    Aim(name="gate", project=OpenGate(because="A new lane needed a way through the wall"),
        when=ungated_streets(), patience=0.5)
    Aim(name="unwall", project=TakeDown(because="Cannon have made it useless"),
        when=below("wall.worth", 0.5) & stands(Wall), patience=62)

**Who wants what.** Whoever the pack says, from the year it gives, while no wall is closed. **Among which
options.** One: a line round the houses on the heart's side of the water that are nearest on foot, `takes_in`
of them, with the heart and what is to be taken in (`encloses`) near them. Where no line will do, fewer
houses, down to `at_least`. **How.** The ground along the line is kept, and the wall goes up a stretch at a
time, each in `each` years. Each stretch clears the plots under it, and every street that crosses it gets a
way through: a gate on a main road, so many metres from the last (`apart`) and named for where the road
leads, and a postern on any other. Only when the last stretch is up is it a wall: `none_stands(Wall)` and the
fields `wall.inside` and `wall.outside` count only a wall that is closed. A stretch stands in the way of
walkers all the same (`barriers.walled`).

**A street that meets a wall wants a gate.** A street laid later that crosses a wall with no gate near
gets a postern (`OpenGate`), from whoever the pack says. The old generator opened no gate within 45 m of
another, so a second street through the wall had none, and people still used it (the fault `gate` of
`tests/known.py`).

**The wall comes down** (`TakeDown`): its stretches and gates end, and a ring street is laid on its line, as
any way is laid (`LaysWay`).

**The walls are torn down** (`TearDown`): its stretches and gates end, and nothing is laid on the line. It is
for whoever wants no walls that others could hold, such as a conqueror while an army is about.

This is the old generator's `enclose`, `raise_wall`, `round_houses`, `wall_round`, `unenclose` and
`wall_street` (`rivertown/events.py`), with their numbers. The old wall stood whole at once.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, ClassVar

import numpy as np
import shapely
from shapely import LineString, Point, Polygon, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import substring

from townkit.ground.features import Flow
from townkit.ground.field import Field, Places, Sight
from townkit.ground.ground import Ground
from townkit.ground.maps import Numbers, Place
from townkit.ground.shapes import largest
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Fact, Reason, check_facts
from townkit.kernel.records import Record
from townkit.kernel.views import View, view
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.projects import Case, Chosen, Options, Project
from townkit.model.works import LongProject, Part, Plan, Step, Works, finished, unfinished

from .arrivals import Draws
from .centres import HEART
from .comers import Comers
from .consequences import IN_A_TOWN
from .households import dweller_of
from .kinds import Compound, Gate, Hall, Heart, Market, Plot, Postern, Road, Wall
from .lay_way import LaysWay
from .quay import landing_in_use
from .road_net import smooth_line
from .walking import ON_FOOT, Walking, streets
from .widen_street import grade_of


class NoLineError(Exception):
    """Why no wall can be drawn round these houses."""


@dataclass(frozen=True, eq=False)
class Circuit:
    """Where a wall would stand: the ground it goes round, and its line, which may stop short of the water."""

    area: Polygon
    line: LineString
    share: float
    """Of the houses on the heart's side, how many it was drawn round."""


@dataclass(frozen=True, eq=False)
class Stretch(Part):
    """One stretch of a wall, with the gates of the streets that cross it."""

    line: LineString
    area: Polygon
    last: bool
    key: str
    """With what the keys of its reasons begin."""
    by: "Enclose"


class RaiseStretch(Step[Stretch]):
    """The next stretch, from one end of the line to the other."""

    name: str = "raise_stretch"
    because: str = "The next stretch of the wall"

    def build(self, tx: Transaction, works: Works, part: Stretch) -> Sequence[Record[Any]]:
        by = part.by
        IN_A_TOWN.cut_through(tx, part.line.buffer(by.clear), Reason(f"{part.key}.cleared"))
        wall = tx.add(
            Wall,
            geom=part.line,
            title=by.title,
            material=by.material,
            keep=by.keep,
            encloses=part.area,
            postern=by.postern,
        )
        gates = by.open_gates(tx, part.line, part.key)
        if part.last:
            ask = tx.ask
            line = shapely.union_all([one.geom for one in ask.standing(Wall) if one.encloses is part.area])
            if by.sea_gate:
                by.name_sea_gate(tx, line, part.key)
            named = [
                gate for gate in ask.standing(Gate) if type(gate) is Gate and gate.geom.distance(line) < 1
            ]
            facts: dict[str, Fact] = {
                "gates": len(named),
                "inside": round(100 * share_inside(ask, part.area)),
            }
            short = Reason(f"{part.key}.short") if by.short else None
            closing = Reason(f"{part.key}.closing") if by.closing else None
            tx.tell(
                Reason(f"{part.key}.closed", facts),
                Reason(f"{part.key}.closed_note", facts),
                short=short,
                closing=closing,
            )
        return (wall, *gates)


class AlongTheShore(Parameters):
    """How a wall is drawn that runs on along the shore and closes, in place of ending short of the water: the
    old `wall_round` with its lists to `keep`, and its numbers. All guesses, as the old."""

    water: float = param(guess(16.0), "m", "from open water, the ground it goes round ends at first", least=0)
    yards: float = param(
        guess(30.0), "m", "a yard nearer the water than this is taken in or left out", least=0
    )
    outside: float = param(
        guess(9.0), "m", "of those, one nearer the water than this is left outside the wall", least=0
    )
    take_in: float = param(guess(5.0), "m", "round a yard it takes in", least=0)
    near: float = param(
        guess(20.0), "m", "a yard it takes in is no further than this from the ground", least=0
    )
    leave: float = param(guess(10.0), "m", "round a yard it leaves outside", least=0)
    smooth: float = param(guess(8.0), "m", "how far its line is drawn out and back to round it", least=0)
    shore: float = param(guess(3.0), "m", "from open water, the wall runs no nearer", least=0)
    thin: float = param(guess(3.0), "m", "a part of the ground narrower than twice this is left out", least=0)
    edge: float = param(guess(5.0), "m", "from the edge of the map, as near as it comes", least=0)
    yard: float = param(guess(4.0), "m", "it passes a yard no nearer, or it goes round it", least=0)
    landing: float = param(
        guess(60.0), "m", "from the water, the gate nearest the landing is no further, to be the sea gate"
    )


class Enclose(LongProject[Circuit]):
    """A wall round the houses nearest the heart, raised a stretch at a time, with a way through for every
    street that crosses it. It counts only when it is closed: for `none_stands(Wall)`, and for the fields
    of `WALL_FIELDS`."""

    seldom_set: ClassVar[tuple[str, ...]] = (
        "fewest",
        "middle",
        "reach",
        "toward",
        "rounded",
        "corner",
        "water",
        "water_line",
        "shortest",
        "piece",
        "edge",
        "clear",
        "keep",
        "shared",
        "yard",
        "apart",
        "along_shore",
    )

    name: str = "enclose"
    quotes: ClassVar[Mapping[str, str]] = {
        "length": "how long it is to be, in metres",
        "stretches": "in how many stretches it goes up",
        "gates": "how many gates it has, when it is closed",
        "inside": "the share of the houses inside, in percent, when it is closed",
    }

    title: str
    """What it is called: `Town wall`."""
    material: str
    step: Step[Any] = field(default_factory=RaiseStretch)
    takes_in: float = param(
        guess(0.84),
        "share",
        "of the houses on the heart's side, the nearest on foot, it goes round",
        least=0.05,
    )
    at_least: float | None = param(
        None, "share", "where no line will do, it takes in fewer, down to this. Left open, none fewer"
    )
    stretch: float = param(guess(150.0), "m", "of wall raised as one part, with its gates", least=10)
    each: float = param(guess(3.0), "years", "to raise one stretch", least=0)
    apart: float = param(
        guess(45.0), "m", "from one gate to the next. A street nearer has a postern", least=0
    )
    fewest: int = param(10, "count", "houses on the heart's side, without which there is no wall", least=1)
    middle: float = param(guess(70.0), "m", "round the heart, that is always inside", least=0)
    reach: float = param(
        guess(130.0), "m", "from the houses, within which what is to be taken in is taken in", least=0
    )
    toward: float = param(guess(30.0), "m", "half the width of the ground taken in towards such a thing")
    rounded: tuple[float, float] = param(
        guess((125.0, 103.0)), "m", "how far out the line is drawn round the houses, and how far back"
    )
    corner: float = param(guess(46.0), "m", "between two corners of the line", least=1)
    water: float = param(guess(9.0), "m", "from open water, the ground it goes round ends", least=0)
    water_line: float = param(guess(26.0), "m", "from open water, the wall ends", least=0)
    shortest: float = param(guess(350.0), "m", "a shorter wall is not built", least=0)
    piece: float = param(guess(40.0), "m", "a shorter piece of the line is left out", least=0)
    edge: float = param(guess(4.0), "m", "from the edge of the map, as near as it comes", least=0)
    clear: float = param(guess(7.0), "m", "from its line, what it clears of the plots", least=0)
    keep: float = param(guess(9.0), "m", "from its line, where nobody builds while it stands", least=0)
    shared: float = param(guess(6.0), "m", "a street that crosses this near a gate goes through it", least=0)
    yard: float = param(guess(9.0), "m", "it passes a yard no nearer, or it goes round it", least=0)
    sea_gate: str = ""
    """With a name, the wall runs on along the shore and closes, and the gate nearest the landing has this
    name, if it is near the water (`along_shore`): the old `sea_gate`."""
    along_shore: AlongTheShore = AlongTheShore()
    walking: Walking = ON_FOOT
    """How far each house is from the heart, on foot."""
    encloses: tuple[type[Record[Any]], ...] = (Hall, Market)
    """What it takes in, with the ground between it and the heart, if it is near the houses."""
    gate: str = "{place} Gate"
    """What a gate is called, after the place its road leads to."""
    postern: str = "Postern"
    """What a small gate is called, and a gate whose road leads nowhere that has not given one its name."""
    gate_cause: str = "Every way in is a place to take a toll"
    postern_cause: str = "A small door so a lane is not cut off"
    cleared: str = "Cleared for the wall"
    told: str = "The town is to be walled"
    note: str = "It is to be {length} m long, and goes up in {stretches} stretches."
    closed: str = "The wall is closed"
    closed_note: str = "It has {gates} gates. {inside}% of the houses are inside."
    short: str = ""
    """On the time line, when it is closed."""
    closing: str = ""
    """What a reader is asked at the end, if it was closed and nothing later has a question."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if "{place}" not in self.gate:
            raise ValueError(f"{self}: the name of a gate is after a place, as '{{place}} Gate'")
        for name, sentence in (
            ("told", self.told),
            ("note", self.note),
            ("closed", self.closed),
            ("closed_note", self.closed_note),
        ):
            check_facts(name, sentence, self.quotes)

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.walking.ways_to(HEART),)

    def stretches(self, option: Circuit) -> int:
        return max(1, round(option.line.length / self.stretch))

    def years(self, option: Circuit) -> float:
        return self.each * self.stretches(option)

    def facts(self, option: Circuit) -> Mapping[str, Fact]:
        return {"length": round(option.line.length), "stretches": self.stretches(option)}

    # ---- Where

    def options(self, case: Case) -> Options[Circuit]:
        """The old one: round the houses nearest the heart on foot, fewer if no line will do."""
        ask = case.ask
        found = self.circuit(ask, case.outlook.view(self.walking.ways_to(HEART)).distance)
        if found is None:
            return Options([])
        return Options([found], Places([found.area.representative_point().coords[0]]))

    def circuit(self, ask: Ask, walks: Numbers) -> Circuit | None:
        hearts = ask.standing(Heart)
        if not hearts:
            return None
        ground = ask.ground(Ground)
        heart = hearts[0].geom
        flows = [flow.line for flow in ground.features_of(Flow)]
        plots = [
            plot
            for plot in ask.standing(Plot)
            if not any(LineString([plot.geom.centroid, heart]).intersects(line) for line in flows)
        ]
        if len(plots) < self.fewest:
            return None
        far = walks[ground.cells_at([plot.frame.at(0.5, 0) for plot in plots])]
        far = np.where(np.isfinite(far), far, 1e9)
        share = self.takes_in
        lowest = self.takes_in if self.at_least is None else self.at_least
        while True:
            within = float(np.quantile(far, share))
            houses = [plot.geom for plot, metres in zip(plots, far, strict=True) if metres <= within]
            try:
                area, line = self.round_houses(ask, heart, houses)
            except NoLineError:
                share -= 0.1
                if share < lowest - 1e-9:
                    return None
                continue
            if len(self.gate_sites(ask, line)) < 2:
                return None
            return Circuit(area, line, share)

    def round_houses(self, ask: Ask, heart: Point, houses: list[Polygon]) -> tuple[Polygon, LineString]:
        """The ground and the line of a wall round some houses, the heart, and what is to be taken in near
        them. What does not touch them comes with the ground between it and the heart. No yard is cut."""
        middle = heart.buffer(self.middle)
        near = shapely.union_all([*houses, middle])
        more = [thing.geom for kind in self.encloses for thing in ask.standing(kind)]
        ground = shapely.union_all([*houses, *[one for one in more if one.intersects(near)], middle])
        toward = [
            one.union(LineString([one.centroid, heart]).buffer(self.toward))
            for one in more
            if 0 < one.distance(near) < self.reach
        ]
        ground = shapely.union_all([ground, *toward])
        yards = [compound.geom for compound in ask.standing(Compound)]
        land = ask.ground(Ground)
        keep = self.by_the_water(land, yards) if self.sea_gate else None
        clear = self.along_shore.yard if self.sea_gate else self.yard
        for number in range(5):
            area, line = self.wall_round(land, ground, keep)
            cut = [yard for yard in yards if yard.distance(line) < clear]
            if not cut:
                return area, line
            ground = shapely.union_all([ground, *[yard.buffer(8 * number) for yard in cut]])
        raise NoLineError("the wall would cut through a yard")

    def by_the_water(self, ground: Ground, yards: list[Polygon]) -> tuple[list[Polygon], list[Polygon]]:
        """Of the yards near the water, those a wall along the shore takes in, and those it leaves outside,
        each with the room round it."""
        water, along = ground.water_outline, self.along_shore
        near = [yard for yard in yards if yard.distance(water) < along.yards]
        taken = [yard.buffer(along.take_in) for yard in near if yard.distance(water) >= along.outside]
        left = [yard.buffer(along.leave) for yard in near if yard.distance(water) < along.outside]
        return taken, left

    def wall_round(
        self, ground: Ground, inside: BaseGeometry, keep: tuple[list[Polygon], list[Polygon]] | None = None
    ) -> tuple[Polygon, LineString]:
        """The ground a wall round this would enclose, and its line, which stops short of the water. With the
        yards to `keep` (those taken in, those left out), it runs on along the shore, and closes."""
        water = ground.water_outline
        width, height = ground.width, ground.height
        out, back = self.rounded
        rounded = Polygon(largest(inside.buffer(out).buffer(-back)).exterior)
        ring = rounded.exterior
        count = max(10, round(ring.length / self.corner))
        corners = [ring.interpolate(number / count, normalized=True) for number in range(count)]
        outline = Polygon(corners).buffer(0)
        if keep is not None:
            return self.along_the_shore(ground, outline, keep)
        area = Polygon(largest(outline.difference(water.buffer(self.water))).exterior)
        edge = self.edge
        on_map = Polygon(
            [(edge, edge), (width - edge, edge), (width - edge, height - edge), (edge, height - edge)]
        )
        line: BaseGeometry = area.exterior.difference(water.buffer(self.water_line)).intersection(on_map)
        if not isinstance(line, LineString):
            line = shapely.line_merge(line)
        pieces = [one for one in shapely.get_parts(line).tolist() if one.length > self.piece]
        if not pieces:
            raise NoLineError("the wall has no line")
        within = box(edge + 1, edge + 1, width - edge - 1, height - edge - 1)
        if len(pieces) > 1 and not within.contains(line):
            raise NoLineError("the wall would run off the map")
        longest = max(pieces, key=lambda one: one.length)
        if longest.length < self.shortest:
            raise NoLineError("the wall is too short")
        return area, longest

    def along_the_shore(
        self, ground: Ground, outline: Polygon, keep: tuple[list[Polygon], list[Polygon]]
    ) -> tuple[Polygon, LineString]:
        """The ground and the closed line of a wall that runs along the shore: off the water, round the yards
        near it that it takes in, and short of those it leaves outside."""
        water, along = ground.water_outline, self.along_shore
        taken, left = keep
        cut = outline.difference(water.buffer(along.water))
        if cut.is_empty:
            raise NoLineError("the wall has no line")
        area = Polygon(largest(cut).exterior)
        joined = shapely.union_all([area, *[yard for yard in taken if yard.distance(area) < along.near]])
        rounded = joined.buffer(along.smooth).buffer(-along.smooth)
        rounded = rounded.difference(shapely.union_all([water.buffer(along.shore), *left]))
        rounded = rounded.buffer(-along.thin).buffer(along.thin)
        if rounded.is_empty:
            raise NoLineError("the wall has no line")
        area = Polygon(largest(rounded).exterior)
        edge = along.edge
        if not box(edge, edge, ground.width - edge, ground.height - edge).contains(area):
            raise NoLineError("the wall would run off the map")
        return area, LineString(area.exterior.coords)

    # ---- How

    def begin(self, tx: Transaction, chosen: Chosen[Circuit]) -> Plan:
        circuit = chosen.option
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        count = self.stretches(circuit)
        parts = tuple(
            Stretch(
                "stretch",
                float(self.each),
                piece_of(circuit.line, number / count, (number + 1) / count),
                circuit.area,
                number == count - 1,
                key,
                self,
            )
            for number in range(count)
        )
        facts = self.facts(circuit)
        tx.tell(Reason(f"{key}.told", facts), Reason(f"{key}.note", facts))
        return Plan(ground=circuit.line.buffer(self.keep), parts=parts)

    def gate_sites(self, ask: Ask, line: LineString) -> list[tuple[Point, Road]]:
        """Where streets cross a line, those that travellers take first, then the widest."""
        found: list[tuple[Point, Road]] = []
        for road in ask.near(Road, line, 0):
            where = road.geom.intersection(line)
            found += [(Point(east, south), road) for east, south in shapely.get_coordinates(where).tolist()]
        return sorted(found, key=lambda one: (-one[1].through, -grade_of(one[1]), one[1].id))

    def open_gates(self, tx: Transaction, line: LineString, key: str) -> list[Gate]:
        """A way through for each street that crosses this line: a gate on a main road, and a postern on
        any other, or nearer a gate than `apart`. One way serves the streets that cross within `shared`."""
        ask = tx.ask
        made: list[Gate] = []
        for place, road in self.gate_sites(ask, line):
            standing = [*ask.standing(Gate)]
            if any(one.geom.distance(place) <= self.shared for one in standing):
                continue
            gates = [one for one in standing if type(one) is Gate]
            main = road.through > 0 and grade_of(road) > 0 or len(gates) < 2
            if main and not any(one.geom.distance(place) < self.apart for one in gates):
                name = self.place_of(ask, place, gates)
                title = self.gate.format(place=name) if name else self.postern
                made.append(tx.add(Gate, geom=place, title=title, cause=Reason(f"{key}.gate")))
            else:
                made.append(tx.add(Postern, geom=place, title=self.postern, cause=Reason(f"{key}.postern")))
        return made

    def name_sea_gate(self, tx: Transaction, line: BaseGeometry, key: str) -> None:
        """The way through this wall that is nearest the landing in use, if it is near the water, becomes a
        gate with the name `sea_gate` (the old `name_gate`). If none is near the water, none has the name."""
        ask = tx.ask
        landing = ask.view(landing_in_use)
        ways = [gate for gate in ask.standing(Gate) if gate.geom.distance(line) < 1]
        if landing is None or not ways:
            return
        nearest = min(ways, key=lambda gate: (gate.geom.distance(Point(landing.place)), gate.id))
        if nearest.geom.distance(ask.ground(Ground).water_outline) >= self.along_shore.landing:
            return
        if type(nearest) is Gate:
            tx.change(nearest).title = self.sea_gate
            return
        tx.replace([nearest], Gate, geom=nearest.geom, title=self.sea_gate, cause=Reason(f"{key}.gate"))

    def place_of(self, ask: Ask, place: Point, gates: Sequence[Gate]) -> str | None:
        """The place outside that lies most nearly the way the gate faces from the heart, of those that no
        gate is named for yet."""
        heart = ask.standing(Heart)[0].geom
        taken = {gate.title for gate in gates}
        free = {one.place: one.begins for one in ask.standing(Comers)}
        free = {name: at for name, at in free.items() if self.gate.format(place=name) not in taken}
        if not free:
            return None
        facing = unit((place.x - heart.x, place.y - heart.y))
        return max(
            free,
            key=lambda name: float(np.dot(facing, unit((free[name][0] - heart.x, free[name][1] - heart.y)))),
        )

    def sentences(self, key: str) -> dict[str, str]:
        own = {
            f"{key}.told": self.told,
            f"{key}.note": self.note,
            f"{key}.cleared": self.cleared,
            f"{key}.closed": self.closed,
            f"{key}.closed_note": self.closed_note,
            f"{key}.gate": self.gate_cause,
            f"{key}.postern": self.postern_cause,
        }
        short = {f"{key}.short": self.short} if self.short else {}
        closing = {f"{key}.closing": self.closing} if self.closing else {}
        return super().sentences(key) | own | short | closing


def piece_of(line: LineString, start: float, end: float) -> LineString:
    """A piece of a line, from a share of its length to another."""
    piece = substring(line, start, end, normalized=True)
    if not isinstance(piece, LineString):
        raise ValueError(f"a piece of a line from {start} to {end} is a point")
    return piece


def unit(vector: tuple[float, float]) -> Numbers:
    length = math.hypot(*vector)
    return np.array(vector) / length if length else np.zeros(2)


def share_inside(ask: Ask, area: Polygon) -> float:
    """Of the houses lived in, how many are inside."""
    lived = [plot for plot in ask.standing(Plot) if dweller_of(ask, plot) is not None]
    if not lived:
        return 0.0
    inside = shapely.contains_xy(area, *np.array([plot.geom.centroid.coords[0] for plot in lived]).T)
    return float(np.mean(inside))


# ---- A street that meets a wall wants a gate


@dataclass(frozen=True, eq=False)
class Crossing:
    """Where a street crosses a wall with no way through."""

    at: Place
    road: int
    wall: int


def ungated(ask: Ask, shared: float) -> list[Crossing]:
    """Where streets cross a wall that stands, with no gate or postern within `shared` metres."""
    gates = ask.standing(Gate)
    found: list[Crossing] = []
    for wall in ask.standing(Wall):
        for road in ask.near(Road, wall.geom, 0):
            for east, south in shapely.get_coordinates(road.geom.intersection(wall.geom)).tolist():
                if not any(gate.geom.distance(Point(east, south)) <= shared for gate in gates):
                    found.append(Crossing((east, south), road.id, wall.id))
    return found


class OpenGate(Project[Crossing]):
    """A postern where a street crosses a wall with no way through, called as the wall's builder calls one.
    Whoever lays a street opens one at once (`barriers.break_through`): this is for what is left."""

    seldom_set: ClassVar[tuple[str, ...]] = ("shared", "takes")

    name: str = "open_gate"
    shared: float = param(guess(6.0), "m", "a street that crosses this near a gate goes through it", least=0)
    takes: float = param(guess(0.2), "years", "to break a postern through a wall", least=0)

    def options(self, case: Case) -> Options[Crossing]:
        found = ungated(case.ask, self.shared)
        return Options(found, Places([one.at for one in found]) if found else None)

    def years(self, option: Crossing) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Crossing]) -> None:
        place = Point(chosen.option.at)
        if any(gate.geom.distance(place) <= self.shared for gate in tx.ask.standing(Gate)):
            tx.give_up("a gate was opened there since")
        tx.add(Postern, geom=place, title=tx.ask.find(Wall, chosen.option.wall).postern)


class UngatedStreets(Cause):
    """Streets cross a wall with no way through. Each lacks a postern of its own."""

    project: OpenGate

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        found = ungated(eyes.ask, self.project.shared)
        return Lack(1 if found else 0, times=max(1, len(found)))

    def __str__(self) -> str:
        return "a street crosses a wall with no gate"


def ungated_streets(project: OpenGate) -> UngatedStreets:
    """A cause for the aim `gate`: a street crosses a wall with no gate or postern near."""
    return UngatedStreets(project=project)


# ---- The wall comes down


@dataclass(frozen=True, eq=False)
class Standing:
    """The wall that stands, all its stretches."""

    walls: tuple[int, ...]


class TakeDown(LaysWay[Standing]):
    """The wall and its gates are pulled down, and a ring street is laid on its line."""

    seldom_set: ClassVar[tuple[str, ...]] = (*LaysWay.seldom_set, "bends", "away", "width")

    name: str = "take_down"
    gone: str = "Pulled down with the wall"
    """Why the stretches and the gates end."""
    cleared: str = "Cleared for the ring street"
    told: str = "The wall comes down"
    note: str = "Its line becomes a ring street. {outside}% of the houses were already outside."
    short: str = ""
    closing: str = ""
    """What a reader is asked at the end, if nothing later has a question."""
    bends: tuple[float, ...] = param(
        guess((12.5, 5.0, 0.5)), "m", "how far along the ring street its bends are spread, tried in turn"
    )
    away: float = param(guess(4.0), "m", "how near the ring street may come to a yard", least=0)
    width: float = param(guess(3.6), "m", "from its middle, what it takes of the plots", least=0)
    draws: Draws | None = None
    """How many more households come to live in the town, once the ground along it is free."""
    quotes: ClassVar[Mapping[str, str]] = {"outside": "the share of the houses outside, in percent"}

    def __post_init__(self) -> None:
        super().__post_init__()
        check_facts("told", self.told, self.quotes)
        check_facts("note", self.note, self.quotes)

    def options(self, case: Case) -> Options[Standing]:
        walls = finished(case.ask, Wall)
        return Options([Standing(tuple(wall.id for wall in walls))] if walls else [])

    def carry_out(self, tx: Transaction, chosen: Chosen[Standing]) -> None:
        ask = tx.ask
        walls = [ask.find(Wall, one) for one in chosen.option.walls]
        if any(wall.end is not None for wall in walls):
            tx.give_up("the wall is gone already")
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        outside, line = pull_down(tx, walls, Reason(f"{key}.gone"))
        pieces = [one for one in shapely.get_parts(line).tolist() if isinstance(one, LineString)]
        laid: list[Road] = []
        for piece in pieces:
            street = self.ring_along(ask, piece)
            if (
                len(pieces) == 1
                or not street.intersects(ask.ground(Ground).water_outline)
                and meets_a_street(ask, street)
            ):
                for road in self.put_down(tx, street, street.buffer(self.width), Reason(f"{key}.cleared")):
                    tx.change(road).ring = True
                    laid.append(road)
        if laid and self.draws:
            tx.change(laid[0]).draws = self.draws.draw
        tell_down(tx, key, outside, short=bool(self.short), closing=bool(self.closing))

    def ring_along(self, ask: Ask, piece: LineString) -> LineString:
        """Smooth, unless that would clip a yard or the river."""
        water = ask.ground(Ground).water_outline
        yards = [compound.geom for compound in ask.standing(Compound)]
        places: list[Place] = [(east, south) for east, south in shapely.get_coordinates(piece).tolist()]
        street = piece
        for bend in self.bends:
            street = smooth_line(places, bend) if len(places) > 3 else piece
            if not street.intersects(water) and all(street.distance(yard) > self.away for yard in yards):
                break
        return street

    def sentences(self, key: str) -> dict[str, str]:
        own = {f"{key}.told": self.told, f"{key}.note": self.note, f"{key}.gone": self.gone}
        own[f"{key}.cleared"] = self.cleared
        short = {f"{key}.short": self.short} if self.short else {}
        closing = {f"{key}.closing": self.closing} if self.closing else {}
        return super().sentences(key) | own | short | closing


def pull_down(tx: Transaction, walls: Sequence[Wall], gone: Reason) -> tuple[float, BaseGeometry]:
    """The stretches of a wall end, and the gates on them. Gives the share of the houses that were outside it,
    and its line."""
    ask = tx.ask
    areas = {id(wall.encloses): wall.encloses for wall in walls if wall.encloses is not None}
    outside = [1 - share_inside(ask, area) for area in areas.values()]
    line = shapely.line_merge(shapely.union_all([wall.geom for wall in walls]))
    for gate in ask.standing(Gate):
        if gate.geom.distance(line) < 1:
            tx.end(gate, gone)
    for wall in walls:
        tx.end(wall, gone)
    return (outside[0] if outside else 0.0), line


def tell_down(tx: Transaction, key: str, outside: float, *, short: bool, closing: bool) -> None:
    facts: dict[str, Fact] = {"outside": round(100 * outside)}
    tx.tell(
        Reason(f"{key}.told", facts),
        Reason(f"{key}.note", facts),
        short=Reason(f"{key}.short") if short else None,
        closing=Reason(f"{key}.closing") if closing else None,
    )


class TearDown(Project[Standing]):
    """The wall and its gates are torn down, and nothing is laid on its line: the old `unenclose` alone. For
    whoever wants no walls that others could hold, such as a conqueror."""

    name: str = "tear_down"
    gone: str = "Pulled down with the wall"
    """Why the stretches and the gates end."""
    told: str = "The walls are torn down"
    note: str = "{outside}% of the houses were already outside. The town lies open."
    short: str = ""
    closing: str = ""
    """What a reader is asked at the end, if nothing later has a question."""
    quotes: ClassVar[Mapping[str, str]] = {"outside": "the share of the houses outside, in percent"}

    def __post_init__(self) -> None:
        super().__post_init__()
        check_facts("told", self.told, self.quotes)
        check_facts("note", self.note, self.quotes)

    def options(self, case: Case) -> Options[Standing]:
        walls = finished(case.ask, Wall)
        return Options([Standing(tuple(wall.id for wall in walls))] if walls else [])

    def years(self, option: Standing) -> float:
        return 0.0

    def carry_out(self, tx: Transaction, chosen: Chosen[Standing]) -> None:
        walls = [tx.ask.find(Wall, one) for one in chosen.option.walls]
        if any(wall.end is not None for wall in walls):
            tx.give_up("the wall is gone already")
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        outside, _ = pull_down(tx, walls, Reason(f"{key}.gone"))
        tell_down(tx, key, outside, short=bool(self.short), closing=bool(self.closing))

    def sentences(self, key: str) -> dict[str, str]:
        own = {f"{key}.told": self.told, f"{key}.note": self.note, f"{key}.gone": self.gone}
        short = {f"{key}.short": self.short} if self.short else {}
        closing = {f"{key}.closing": self.closing} if self.closing else {}
        return super().sentences(key) | own | short | closing


def meets_a_street(ask: Ask, line: LineString) -> bool:
    return any(road.geom.distance(line) < 1 for road in ask.near(Road, line, 1))


# ---- What households weigh of it


@view(depends=(Wall, Works, unfinished))
def enclosed(ask: Ask) -> BaseGeometry | None:
    """The ground inside a wall that is closed, if one stands."""
    areas = {id(wall.encloses): wall.encloses for wall in finished(ask, Wall) if wall.encloses is not None}
    return shapely.union_all(list(areas.values())) if areas else None


def inside_of(sight: Sight, places: Places) -> Numbers:
    area = sight.view(enclosed)
    if area is None:
        return np.zeros(len(places))
    return shapely.contains_xy(area, places.middles[:, 0], places.middles[:, 1]).astype(float)


class Inside(Field):
    name: str = "wall.inside"
    meaning: str = "1 inside a town wall that is closed, 0 outside it or where there is none"
    low: str = "Outside the wall"
    high: str = "Inside the wall"
    measures: str = "Inside the town wall"

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (enclosed,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        return inside_of(sight, places)


class Outside(Field):
    name: str = "wall.outside"
    meaning: str = "1 outside a town wall that is closed, 0 inside it, and 0 everywhere where there is none"
    low: str = "Inside the wall, or no wall"
    high: str = "Outside the wall"
    measures: str = "Outside the town wall"

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (enclosed,)

    def at(self, sight: Sight, places: Places) -> Numbers:
        if sight.view(enclosed) is None:
            return np.zeros(len(places))
        return 1 - inside_of(sight, places)


@view(depends=(Road,))
def ring_streets(ask: Ask) -> frozenset[int]:
    return frozenset(road.id for road in ask.standing(Road) if road.ring)


class OnRing(Field):
    name: str = "ring"
    meaning: str = "1 on the street laid on the line of a wall that is gone: wide, level, and newly for sale"
    low: str = "Elsewhere"
    high: str = "On the ring street"
    measures: str = "Frontage on the ring street"

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return streets, ring_streets

    def at(self, sight: Sight, places: Places) -> Numbers:
        ring = sight.view(ring_streets)
        if not ring:
            return np.zeros(len(places))
        found = sight.view(streets)
        rows, columns = found.nearest
        fronts = sight.ground.cells_at(places.fronts)
        nearest = found.ids[rows[fronts], columns[fronts]]
        facing = np.where(places.facing < 0, nearest, places.facing)
        return np.isin(facing, list(ring)).astype(float)


WALL_FIELDS: tuple[Field, ...] = (Inside(), Outside(), OnRing())
"""For a culture that builds walls: `Culture(fields=WALL_FIELDS)`."""
