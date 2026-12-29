"""A small valley on which tests put square plots, streets and centres, and a few fields of their own."""

from collections.abc import Sequence
from functools import cache
from typing import Any

import numpy as np
from shapely import LineString, Point, box

from tests.ground.hand_made_sites import SMALL, valley
from townkit.common.centres import CentreKind
from townkit.common.frame import Frame
from townkit.common.kinds import Compound, Heart, Plot, Road, Vacancy
from townkit.ground.field import Field, Places, Sight
from townkit.ground.maps import Numbers, Place
from townkit.ground.site import Land
from townkit.kernel.change import Check, Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.kernel.views import View
from townkit.kernel.world import World

HOUSEHOLD = Source(Mover.ACTOR, "household")


@cache
def land() -> Land:
    return valley().make(seed=1, size=SMALL)


def new_world(step: int = 10, checks: Sequence[Check] = ()) -> World:
    return World(land().ground, Clock(first=1000, last=1100, step=step), seed=1, checks=checks)


def crossroads(step: int = 10, checks: Sequence[Check] = ()) -> World:
    """A world with a busy street from west to east, a quiet lane that meets it, and the heart there."""
    world = new_world(step, checks)
    make_street(world, (10, 150), (410, 150), through=20)
    make_street(world, (150, 155), (150, 290))
    put_heart(world, (150, 150))
    return world


def act(world: World) -> Transaction:
    return world.act(by=HOUSEHOLD, why=Reason("plot.wanted"))


def add_plot(
    tx: Transaction,
    middle: Place,
    *,
    trade: str | None = None,
    empty: Sequence[Vacancy] = (),
    road: int = 0,
) -> Plot:
    """A plot of 10 by 10 metres. Without a `road` it has no street, which most tests do not ask about."""
    x, y = middle
    frame = Frame((x - 5, y - 5), (x + 5, y - 5), (x - 5, y + 5), (x + 5, y + 5))
    outline = box(x - 5, y - 5, x + 5, y + 5)
    return tx.add(Plot, geom=outline, frame=frame, road=road, trade=trade, empty=list(empty))


def settle(world: World, *middles: Place, trade: str | None = None) -> None:
    with act(world) as tx:
        for middle in middles:
            add_plot(tx, middle, trade=trade)


def make_street(world: World, *places: Place, through: float = 0) -> Road:
    with act(world) as tx:
        return tx.add(Road, geom=LineString(places), through=through)
    raise AssertionError("the act gave up")


def put_heart(world: World, place: Place) -> None:
    with act(world) as tx:
        tx.add(Heart, geom=Point(place))


def found_centre(world: World, middle: Place, *kinds: CentreKind) -> Compound:
    """A yard of 20 by 20 metres. It has no street, which nobody here asks about."""
    x, y = middle
    with act(world) as tx:
        yard = box(x - 10, y - 10, x + 10, y + 10)
        return tx.add(Compound, geom=yard, title="A yard", road=0, centre_of=kinds)
    raise AssertionError("the act gave up")


class Column(Field):
    """Gives the numbers it was made with, whatever the places are."""

    meaning: str = "planted"
    low: str = "Little"
    high: str = "Much"
    measures: str = "Planted"

    numbers: tuple[Any, ...]

    def at(self, sight: Sight, places: Places) -> Numbers:
        return np.array(self.numbers)


class Asking(Field):
    """Gives the one number that a view answers with. It says what it reads, or not."""

    name: str = "asking"
    meaning: str = "planted"
    low: str = "Little"
    high: str = "Much"
    measures: str = "Planted"

    asks: View[Any]
    says: tuple[View[Any], ...]

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return self.says

    def at(self, sight: Sight, places: Places) -> Numbers:
        return np.full(len(places), float(sight.view(self.asks)))
