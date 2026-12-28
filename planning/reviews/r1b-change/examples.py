"""Three acts on a corner of a town, and the history they leave. For review R1.b.

PYTHONPATH=. python planning/reviews/r1b-change/examples.py
"""

from dataclasses import dataclass

from shapely import LineString, Point, Polygon
from shapely.geometry.base import BaseGeometry

from townkit.common.frame import Frame, Place
from townkit.common.kinds import Building, Gate, GradeChange, Plot, Road, Wall
from townkit.kernel.ask import Ask
from townkit.kernel.change import Act, Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Record, Source
from townkit.kernel.world import World

TRAVELLERS = Source(Mover.ACTOR, "travellers")
HOUSEHOLD = Source(Mover.ACTOR, "household")
TOGETHER = Source(Mover.ACTOR, "households together")
RULER = Source(Mover.ACTOR, "ruler")

SETBACK = 2.5  # metres from the middle of a street to a plot
WIDTH = 12.0  # metres of street to a plot
DEPTH = 20.0  # metres from the front of a plot to its back
CLEAR = 7.0  # metres kept free on both sides of a wall
LEAST = 150.0  # square metres that are still of use as a plot
SLIVER = 0.3  # square metres that are not worth a change


# ---- Act 1 adds: a lane, and plots along it


def cut_lane(world: World, line: LineString) -> None:
    with world.act(by=TOGETHER, why=Reason("lane.cut")) as tx:
        lane = tx.add(Road, geom=line, grade=[GradeChange(world.year, 0)])
        for side in (-1, 1):
            for start in (30.0, 42.0):
                mark_out(tx, lane, side, start)


def mark_out(tx: Transaction, lane: Road, side: int, start: float) -> Plot:
    front_start = beside(lane, start, side * SETBACK)
    front_end = beside(lane, start + WIDTH, side * SETBACK)
    back_start = beside(lane, start, side * (SETBACK + DEPTH))
    back_end = beside(lane, start + WIDTH, side * (SETBACK + DEPTH))
    street = nearest_street(tx.ask, front_start)  # finds the lane, which this act has only just made
    return tx.add(
        Plot,
        cause=Reason("plot.beside_lane"),
        geom=Polygon([front_start, front_end, back_end, back_start]),
        frame=Frame(front_start, front_end, back_start, back_end),
        road=street.id,
    )


# ---- Act 2 ends and replaces: the lane is carried through to the next street


def carry_through(world: World, lane: Road, line: LineString) -> None:
    with world.act(by=TOGETHER, why=Reason("lane.carried_through")) as tx:
        clear(tx, line.buffer(SETBACK), Reason("plot.in_the_way"))
        longer = tx.replace([lane], Road, geom=line, grade=[*lane.grade])
        for plot in tx.ask.standing(Plot):
            if plot.road == lane.id:
                tx.change(plot).road = longer.id


# ---- Act 3 gives up halfway, and is tried again on another line


def build_wall(world: World, lines: list[LineString]) -> None:
    for line in lines:
        with world.act(by=RULER, why=Reason("wall.raised")) as tx:
            raise_wall(tx, line)
        if tx.done:
            return
        print(f"  given up: {tx.given_up}")


def raise_wall(tx: Transaction, line: LineString) -> None:
    tx.add(Wall, title="Town wall", material="stone", geom=line)
    clear(tx, line.buffer(CLEAR), Reason("plot.in_the_way"))
    gates = [
        tx.add(Gate, title="Gate", cause=Reason("gate.on_street"), geom=crossing)
        for street in tx.ask.standing(Road)
        if isinstance(crossing := street.geom.intersection(line), Point) and not crossing.is_empty
    ]
    if len(gates) < 2:
        tx.give_up(f"a wall with {len(gates)} gate")
    tx.tell(Reason("wall.title"), Reason("wall.note", {"gates": len(gates)}))


# ---- What the acts share


def clear(tx: Transaction, area: Polygon, why: Reason) -> None:
    """Cuts back the plots that reach into an area, or ends them where too little is left."""
    for plot in tx.ask.standing(Plot):
        if plot.geom.intersection(area).area < SLIVER:
            continue
        rest = largest(plot.geom.difference(area))
        houses = [house for house in tx.ask.standing(Building) if house.plot == plot.id]
        if rest is None or rest.area < LEAST:
            tx.end(plot, why)
            for house in houses:
                tx.end(house, why)
            continue
        tx.reshape(plot, rest)
        for house in houses:
            if house.geom.intersection(area).area >= SLIVER:
                tx.end(house, why)


def largest(shape: BaseGeometry) -> Polygon | None:
    pieces = [piece for piece in getattr(shape, "geoms", [shape]) if isinstance(piece, Polygon)]
    return max(pieces, key=lambda piece: piece.area, default=None)


def nearest_street(ask: Ask, place: Place) -> Road:
    return min(ask.standing(Road), key=lambda street: street.geom.distance(Point(place)))


def beside(road: Road, along: float, off: float) -> Place:
    """A place at some metres along a straight road, and some metres to the right of it."""
    (west, south), (east, north) = road.geom.coords[0], road.geom.coords[-1]
    length = road.geom.length
    ahead = ((east - west) / length, (north - south) / length)
    return west + ahead[0] * along + ahead[1] * off, south + ahead[1] * along - ahead[0] * off


# ---- The corner of a town they work on


@dataclass
class Flat:
    width: float = 240.0
    height: float = 160.0


def small_town() -> World:
    """Two streets, and three plots with a house each."""
    world = World(Flat(), Clock(first=1200, last=1300, step=10), seed=1)
    with world.act(by=TRAVELLERS, why=Reason("street.trodden")) as tx:
        tx.add(Road, title="South Street", geom=LineString([(0, 0), (200, 0)]))
        tx.add(Road, title="North Street", geom=LineString([(0, 90), (200, 90)]))
    for front in (
        Frame((92, 87.5), (108, 87.5), (92, 62.5), (108, 62.5)),
        Frame((128, 2.5), (144, 2.5), (128, 27.5), (144, 27.5)),
        Frame((144, 2.5), (160, 2.5), (144, 27.5), (160, 27.5)),
    ):
        with world.act(by=HOUSEHOLD, why=Reason("plot.first")) as tx:
            street = nearest_street(tx.ask, front.at(0.5, 0))
            corners = [front.at(0, 0), front.at(1, 0), front.at(1, 1), front.at(0, 1)]
            plot = tx.add(Plot, geom=Polygon(corners), frame=front, road=street.id)
            corners = [front.at(0.1, 0), front.at(0.6, 0), front.at(0.6, 0.4), front.at(0.1, 0.4)]
            tx.add(Building, geom=Polygon(corners), plot=plot.id, material="timber", use="house", floors=1)
    return world


# ---- Printing. The sentences belong to a pack: task 1.7 makes the lookup

SENTENCES = {
    "street.trodden": "People came this way before there was a town",
    "plot.first": "A place on the way through",
    "lane.cut": "A way in to unbuilt land behind the streets",
    "plot.beside_lane": "Frontage on the new lane",
    "lane.carried_through": "The lane is carried through to the next street",
    "plot.in_the_way": "Bought up and cleared, for it was in the way",
    "wall.raised": "Raids are common, and the town is worth robbing",
    "gate.on_street": "A street goes through here",
    "wall.title": "The town is walled",
    "wall.note": "It has {gates} gates.",
}


def words(reason: Reason) -> str:
    return SENTENCES[reason.key].format(**reason.facts)


def names(world: World, ids: tuple[int, ...]) -> str:
    return ", ".join(repr(world.ask.find(Record, entry_id)) for entry_id in ids)


def print_act(world: World, act: Act) -> None:
    print(f"{act.year}  {act.by.name}: {words(act.why)}")
    for verb in ("added", "ended", "reshaped", "changed"):
        if ids := getattr(act, verb):
            print(f"      {verb:9} {names(world, ids)}")


def print_life(world: World, entry_id: int) -> None:
    thing = world.ask.find(Record, entry_id)
    print(f"{thing!r}: {words(thing.cause)}")
    for act in world.history.of(entry_id):
        verbs = [verb for verb in ("added", "ended", "reshaped", "changed") if entry_id in getattr(act, verb)]
        print(f"  {act.year}  {' and '.join(verbs)} by {act.by.name}: {words(act.why)}")
    if thing.why is not None:
        print(f"  why it ended: {words(thing.why)}")


def go_on_to(world: World, year: int) -> None:
    while world.year < year:
        world.advance()


def main() -> None:
    world = small_town()
    go_on_to(world, 1250)
    cut_lane(world, LineString([(100, 0), (100, 60)]))
    go_on_to(world, 1280)
    lane = world.ask.standing(Road)[-1]
    carry_through(world, lane, LineString([(100, 0), (100, 90)]))
    go_on_to(world, 1300)
    print("The wall")
    build_wall(world, [LineString([(150, -40), (150, 60)]), LineString([(150, -40), (150, 130)])])

    print("\nThe history")
    for act in world.history.acts:
        print_act(world, act)

    print("\nWhy is this here, and what ended it?")
    for entry_id in (2, 4, 8, 9):
        print_life(world, entry_id)

    print("\nThe log")
    for act in world.history.log:
        if act.told is not None:
            note = words(act.told.note) if act.told.note else ""
            print({"year": act.year, "title": words(act.told.title), "note": note})


if __name__ == "__main__":
    main()
