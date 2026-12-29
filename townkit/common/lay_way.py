"""What every way that is laid over the ground has: what a metre of it costs, the cheapest line to a street,
and laying it as streets, with the plots in its way cut back.

    class CutLane(LaysWay[Target]): ...             # a lane behind the streets
    class WayOut(LaysWay[Plot]): ...                # a way out for a house that is cut off

    cost = self.cost(ask, window, lived, around)    # what a metre costs in each cell of a part of the map
    ways = ways_from(cost, starts, ground.cell)
    places = self.path(ground, ways, end, window)   # the middles of the cells, from where it began to `end`
    self.put_down(tx, line, line.buffer(self.cut))  # the plots under it cut back, and the streets laid

Each way keeps what is its own: where it may begin and end, what it goes round, what it may not do. The
travellers' road (`wear_road`) is laid between two places outside, over the roads there are and round all
that stands, so it shares only what stands in the way (`in_the_way`) and how a line is laid (`road_net`).
"""

from collections.abc import Sequence
from typing import Any, ClassVar

import numpy as np
import shapely
from shapely import LineString
from shapely.geometry.base import BaseGeometry

from townkit.ground.ground import Ground
from townkit.ground.maps import Cell, Cells, Marks, Numbers, Place
from townkit.ground.raster import Ways
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Record
from townkit.model.projects import Project
from townkit.model.works import works_that_keep

from .consequences import IN_A_TOWN, InATown
from .kinds import Compound, Hall, Road
from .road_net import lay

GONE_ROUND: tuple[type[Compound | Hall], ...] = (Compound, Hall)
"""What a way goes round: yards and halls. A market is open ground, and a way may meet it."""

type Window = tuple[slice, slice]
"""A part of the maps: its rows and its columns."""


def whole(ground: Ground) -> Window:
    return slice(0, ground.rows), slice(0, ground.columns)


class LaysWay[Option](Project[Option]):
    """A project that lays a way to a street, along the cheapest line over the ground, and cuts back the plots
    in its way by the rule of what becomes of a thing that is hit (`InATown.cut_through`).

    The numbers that have a default are those of the old generator's lane."""

    seldom_set: ClassVar[tuple[str, ...]] = (
        "plots",
        "gone_round",
        "most",
        "trim",
        "bend",
        "cut",
        "piece",
        "takes",
    )
    """Numbers that `describe` gives on one line, for no pack sets them."""

    rule: InATown = IN_A_TOWN

    plots: float = param(guess(3.0), "share", "what a metre through a plot that is lived on adds", least=0)
    gone_round: float = param(
        guess(300.0), "share", "what a metre costs through what the way goes round", least=0
    )
    most: float = param(
        guess(300.0), "m", "a way to a street that costs more to reach, as level going, is not laid", least=1
    )
    trim: float = param(guess(6.0), "m", "the end of a way nearer the street than this is left out", least=0)
    bend: float = param(guess(20.0), "m", "how far along a way its bends are spread out", least=0)
    cut: float = param(guess(3.4), "m", "from the middle of the way, what it takes of the plots", least=0)
    piece: float = param(guess(110.0), "m", "how long one street is. A longer way is several", least=20)
    takes: float = param(guess(0.5), "years", "from the first spade to a way that people walk", least=0)

    def years(self, option: Option) -> float:
        return self.takes

    def cost(
        self,
        ask: Ask,
        window: Window,
        lived: Sequence[BaseGeometry],
        around: Sequence[BaseGeometry],
        margin: float = 0.0,
    ) -> Numbers:
        """What a metre of the way costs in each cell of a part of the map, as level going: `plots` more
        through the plots that are `lived` on, and `gone_round` through what it goes `around`, and as far
        round it as `margin`."""
        ground = ask.ground(Ground)
        cost = ground.cost[window].copy()
        if lived:
            cost[cells_under(ground, lived, window)] += self.plots
        if around:
            shape = shapely.union_all(around)
            cost[ground.cells_in(shape.buffer(margin) if margin else shape)[window]] = self.gone_round
        return cost

    def nearest(self, ways: Ways, ends: Cells, street: str = "street") -> int | str:
        """Which of some cells where the way could end costs least to reach; or why none will do, as no
        `street` is within `most`."""
        cost = ways.distance[ends]
        nearest = int(np.argmin(cost))
        if cost[nearest] > self.most:
            return f"the nearest {street} is as far as {cost[nearest]:.0f} m of level going"
        return nearest

    def path(self, ground: Ground, ways: Ways, end: Cell, window: Window) -> list[Place]:
        """The middle of each cell of the cheapest way, from where it began to `end`, a cell of the window."""
        rows, columns = ways.back(end)
        cells = rows[::-1] + window[0].start, columns[::-1] + window[1].start
        return [(float(east), float(south)) for east, south in ground.places_of(cells)]

    def put_down(
        self, tx: Transaction, line: LineString, taken: BaseGeometry, why: Reason | None = None
    ) -> list[Road]:
        """The plots under `taken` cut back, or ended for `why`, and the way laid as streets of about
        `piece`."""
        self.rule.cut_through(tx, taken, why)
        return lay(tx, line, self.piece)


def in_the_way(
    ask: Ask, kinds: Sequence[type[Record[Any]]], area: BaseGeometry | None = None
) -> list[BaseGeometry]:
    """The shapes of what stands of these kinds, and of the ground that is kept for a works: in an area, or
    anywhere."""
    if area is None:
        found = [thing.geom for kind in kinds for thing in ask.standing(kind)]
        area = ask.ground(Ground).outline
    else:
        found = [thing.geom for kind in kinds for thing in ask.near(kind, area, 0)]
    return found + [works.geom for works in works_that_keep(ask, area)]


def cells_under(ground: Ground, shapes: Sequence[BaseGeometry], window: Window) -> Marks:
    """The cells of a part of the map whose middle is inside one of some shapes, as a map of that part. As
    `Ground.cells_in` of them all, without joining them first, which is slow for many."""
    rows, columns = np.mgrid[window]
    places = ground.places_of((rows.ravel(), columns.ravel()))
    inside, _ = shapely.STRtree(shapes).query(shapely.points(places), predicate="within")
    marks = np.zeros(rows.size, bool)
    marks[inside] = True
    return marks.reshape(rows.shape)
