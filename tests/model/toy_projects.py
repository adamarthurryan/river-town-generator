"""Toy projects. The first is the pattern of a small one, whole. The others are works: a chapel in three
parts, and stone that is dug where it is found, which nobody can plan beforehand."""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
from shapely import Point, Polygon, box

from tests.model.small_world import add_plot
from townkit.common.centres import FAITH
from townkit.common.households import Household, move_in
from townkit.common.kinds import Building, Compound, Plot, Road
from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Capability
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.people import Group
from townkit.kernel.records import Record
from townkit.kernel.views import view
from townkit.model.projects import Case, Chosen, Options, Project
from townkit.model.works import LongProject, Part, Plan, Step, Works, works_that_keep

# ---- A small project


@dataclass(frozen=True)
class Lot:
    """A place beside a street where a plot could be."""

    middle: Place
    front: Place
    street: int


class TakePlace(Project[Lot]):
    """A household takes the free lot that suits it best, and lives there. The richest choose first."""

    name: str = "take_place"
    because: str = "A place to live"

    takes: float = param(guess(0.5), "years", "from choosing a lot to living there", least=0)

    def options(self, case: Case) -> Options[Lot]:
        free = [lot for lot in case.ask.view(lots) if is_free(case.ask, lot)]
        places = Places(
            [lot.middle for lot in free], [lot.front for lot in free], [lot.street for lot in free]
        )
        return Options(free, places)

    def in_order(self, members: Sequence[Group]) -> Sequence[Group]:
        return sorted(members, key=lambda one: -one.means if isinstance(one, Household) else 0)

    def years(self, option: Lot) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Lot]) -> None:
        if not is_free(tx.ask, chosen.option):
            tx.give_up("somebody has built there since")
        plot = add_plot(tx, chosen.option.middle, road=chosen.option.street)
        move_in(tx, tx.ask.find(Household, chosen.who.id), plot)


@view(depends=(Road,))
def lots(ask: Ask) -> tuple[Lot, ...]:
    """One every 12 metres on both sides of each street."""
    found: list[Lot] = []
    for street in ask.standing(Road):
        for metres in range(10, int(street.geom.length) - 5, 12):
            here, there = street.geom.interpolate(metres), street.geom.interpolate(metres + 1)
            along = (there.x - here.x, there.y - here.y)
            for side in (-1, 1):
                across = (-along[1] * side, along[0] * side)
                front = (here.x + 3 * across[0], here.y + 3 * across[1])
                middle = (here.x + 9 * across[0], here.y + 9 * across[1])
                found.append(Lot(middle, front, street.id))
    return tuple(found)


def is_free(ask: Ask, lot: Lot) -> bool:
    ground = box(lot.middle[0] - 5, lot.middle[1] - 5, lot.middle[0] + 5, lot.middle[1] + 5)
    built = ask.near(Plot, ground, 0) or ask.near(Road, ground, 0) or ask.near(Compound, ground, 0)
    wet = ask.ground(Ground).water[ask.ground(Ground).cell_at(lot.middle)]
    return not (built or wet or works_that_keep(ask, ground))


# ---- A works with a plan


@dataclass(frozen=True, eq=False)
class Room(Part):
    """A part of a chapel, with where it lies in the yard: metres from its west side, and its length."""

    west: float
    length: float


class BuildRoom(Step[Room]):
    """The parts are built in the order of the plan. The first can be prayed in."""

    because: str = "The {part} is built, for it is wanted still"

    def build(self, tx: Transaction, works: Works, part: Room) -> Sequence[Record[Any]]:
        yard = tx.ask.find(Compound, works.parts[0])
        west, north, _, south = yard.geom.bounds
        middle = (north + south) / 2
        outline = box(west + part.west, middle - 4, west + part.west + part.length, middle + 4)
        tx.change(yard).centre_of = (FAITH,)
        return [tx.add(Building, geom=outline, plot=yard.id, material="stone", use=part.name, floors=1)]


class BuildChapel(LongProject[Place]):
    """A chapel in a yard of 36 by 20 metres, on open ground."""

    name: str = "build_chapel"
    because: str = "A place to pray is wanted"
    title: str = "Chapel"
    step: Step[Any] = BuildRoom()

    choir: float = param(guess(8.0), "years", "how long the choir takes", least=0)
    nave: float = param(guess(14.0), "years", "how long the nave takes", least=0)
    tower: float = param(guess(6.0), "years", "how long the tower takes", least=0)

    @property
    def provides(self) -> tuple[Capability, ...]:
        return (FAITH,)

    def options(self, case: Case) -> Options[Place]:
        ground = case.ask.ground(Ground)
        easts = range(30, int(ground.width) - 30, 12)
        souths = range(30, int(ground.height) - 30, 12)
        everywhere = [(float(east), float(south)) for east in easts for south in souths]
        free = [place for place in everywhere if self.is_open(case.ask, place)]
        return Options(free, Places(free))

    def is_open(self, ask: Ask, place: Place) -> bool:
        yard = yard_at(place)
        built = ask.near(Record, yard, 4)
        wet = ask.ground(Ground).distance_to_water[ask.ground(Ground).cell_at(place)] < 30
        return not (built or wet)

    def years(self, option: Place) -> float:
        return self.choir + self.nave + self.tower

    def begin(self, tx: Transaction, chosen: Chosen[Place]) -> Plan:
        yard = yard_at(chosen.option)
        streets = tx.ask.standing(Road)
        street = streets[int(np.argmin([road.geom.distance(yard) for road in streets]))]
        made = tx.add(Compound, geom=yard, title="Chapel yard", road=street.id)
        rooms = (
            Room(name="choir", years=self.choir, west=24, length=8),
            Room(name="nave", years=self.nave, west=10, length=14),
            Room(name="tower", years=self.tower, west=3, length=7),
        )
        return Plan(ground=yard, parts=rooms, stands=(made,))


def yard_at(place: Place) -> Polygon:
    return box(place[0] - 18, place[1] - 10, place[0] + 18, place[1] + 10)


# ---- A works with an open plan


@dataclass(frozen=True, eq=False)
class Pit(Part):
    """Ground that is dug out next."""

    middle: Place


class DigOn(Step[Pit]):
    """The next pit is beside the last one, wherever the stone is best. It takes only that ground."""

    because: str = "The stone goes on this way"

    each: float = param(guess(4.0), "years", "how long one pit is dug", least=0)
    enough: int = param(guess(5), "count", "pits, after which there is stone enough", least=1)

    def next_parts(self, case: Case, works: Works) -> Options[Pit]:
        last = case.ask.find(Compound, works.parts[-1]).geom.centroid
        turns = [math.radians(45 * turn) for turn in range(8)]
        beside = [(last.x + 24 * math.cos(turn), last.y + 24 * math.sin(turn)) for turn in turns]
        free = [place for place in beside if not case.ask.near(Compound, Point(place).buffer(10), 0)]
        return Options([Pit(name="pit", years=self.each, middle=place) for place in free], Places(free))

    def is_done(self, ask: Ask, works: Works) -> bool:
        return len(works.parts) >= self.enough

    def years_left(self, works: Works) -> float:
        return self.each * (self.enough - len(works.parts))

    def build(self, tx: Transaction, works: Works, part: Pit) -> Sequence[Record[Any]]:
        pit = Point(part.middle).buffer(10)
        reached: Any = works.geom.union(pit.buffer(4)).convex_hull
        tx.reshape(works, reached)
        return [tx.add(Compound, geom=pit, title="Pit", road=0)]


class DigStone(LongProject[Place]):
    """Stone is dug from one place on, and followed. How far it goes is not known at the start."""

    name: str = "dig_stone"
    because: str = "Stone is wanted"
    title: str = "Quarry"
    step: Step[Any] = DigOn()

    begins: tuple[float, float] = param((100.0, 220.0), "m", "where the stone was found: east, south")

    def options(self, case: Case) -> Options[Place]:
        return Options([self.begins])

    def years(self, option: Place) -> float:
        step = self.step
        return step.each * (step.enough - 1) if isinstance(step, DigOn) else 0

    def begin(self, tx: Transaction, chosen: Chosen[Place]) -> Plan:
        pit = tx.add(Compound, geom=Point(chosen.option).buffer(10), title="Pit", road=0)
        return Plan(ground=pit.geom.buffer(4), stands=(pit,))
