"""People cut a lane into the ground behind the streets, so that more can live there.

    LANE = CutLane(needs={"near.heart": 3.0}, because="A way in to unbuilt land behind the streets")
    Body(name="commune", title="households together", aims=(
        Aim(name="frontage", project=LANE, when=few_free_places(HOME, LANE), patience=3),
    ))

**Who wants what.** Whoever holds the aim `frontage` wants a lane while the free places that would do run
short against those who seek a home (`few_free_places`). A craft may open a lane of its own to ground that
suits it (`Craft.way`), if no free place suits it as well by a margin (`better_behind`). Both measure the
lane that would be cut now, as it would choose and lay it out (`CutLane.goes_to`), by the lots along it
(`CutLane.offers`): the best of them, as many as seek. Not the best ground behind: a lane that is cut
elsewhere, or cannot be cut, does not give what that ground promises. Nor its far end alone: that is its
worst lot, and those near its mouth are nearer the heart and have neighbours.
**Among which options.** Places on deep ground behind the streets: further from any street than `gap`, not
steep, not flooding, away from the water, and not on or near what stands apart. They are weighed by the fields
that `needs` names, read as a lot at the end of a lane to the nearest street would be, with the walk down the
lane, and by how much ground the lane would reach (`opens`).
**How.** The cheapest way over the ground from the place to the nearest street, and on to a street on the
other side if one is near. Plots in its way are cut back or end, by the rule of what becomes of a thing that
is hit (`InATown.cut_through`). Whoever loses a home or a house wants another, by the causes of households.

This is the old generator's `lane`, `way` and `cut` (`rivertown/town.py`), and its numbers.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from typing import Any, ClassVar

import numpy as np
import shapely
from shapely import LineString, Point, Polygon, box
from shapely.geometry.base import BaseGeometry

from townkit.ground.field import Places, Unit
from townkit.ground.ground import Ground
from townkit.ground.maps import Cell, Cells, Counts, Marks, Numbers, Place
from townkit.ground.raster import Ways, ways_from
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.views import view
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.fields import Weights
from townkit.model.outlook import Outlook
from townkit.model.projects import Case, Chosen, Column, Options, Project
from townkit.model.works import works_that_keep

from .consequences import IN_A_TOWN, InATown
from .frame import Frame
from .households import Craft, Household, home_of
from .kinds import Compound, Hall, Landmark, Plot, Road, Wall
from .plot_form import Lot, PlotForm
from .road_net import lay, smooth_line
from .take_plot import MIDDLE, TakePlot
from .walking import NEW_STREET, NO_STREET, Streets, streets

KEEP_APART: tuple[type[Compound | Landmark], ...] = (Compound, Landmark)
"""The kinds of thing that may say how far lanes keep from them (`apart`). For another kind, add it here."""
GONE_ROUND: tuple[type[Compound | Hall], ...] = (Compound, Hall)
"""What a lane goes round, and keeps `clear` of: yards and halls. A market is open ground, and a lane may meet
it."""


@dataclass(frozen=True, eq=False)
class Target:
    """A place behind the streets to which a lane could be cut."""

    cell: Cell
    place: Place
    depth: float
    """Metres to the nearest street, in a straight line."""


@dataclass(frozen=True, eq=False)
class Behind:
    """All places behind the streets where a lane could end, as a table with a line for each."""

    cells: Cells
    places: Places
    """Each is read as a lot at the end of a lane to the nearest street would be: its front is where the lane
    joins that street, and the walk down the lane is counted (`NEW_STREET`)."""
    depth: Numbers

    def __len__(self) -> int:
        return len(self.depth)

    def part(self, rows: Sequence[int] | Counts) -> "Behind":
        chosen = np.asarray(rows, np.intp)
        places = Places(self.places.middles[chosen], self.places.fronts[chosen], self.places.facing[chosen])
        return Behind((self.cells[0][chosen], self.cells[1][chosen]), places, self.depth[chosen])


class CutLane(Project[Target]):
    """A lane from a place behind the streets to the nearest street, and on to another if one is near.

    The numbers that have a default are those of the old generator."""

    name: str = "cut_lane"
    own: ClassVar[tuple[Column, ...]] = (
        Column(
            "opens",
            guess(0.02),
            "metres from the place to the nearest street, up to `deepest`: how much ground the lane reaches",
            "Depth of ground that no street reaches",
            Unit(" m"),
        ),
    )

    seldom_set: ClassVar[tuple[str, ...]] = (
        *("gap", "deepest", "farthest", "steep", "bank", "every", "spacing", "plots", "gone_round", "wall"),
        *("most", "through", "opposite", "trim", "bend", "shortest", "clear", "cut", "piece", "takes"),
    )
    """Numbers that `describe` gives on one line, for no pack sets them."""

    weighs_as: Project[Any] | None = None
    """For a craft's own lane: places are weighed as this project weighs a home, such as the craft's
    `TakePlot`, and not by `needs`. Give one or the other."""
    cuts: str = "A lane was cut through"
    """Why a plot or a house ended, or was cut back, where the lane went through."""
    rule: InATown = IN_A_TOWN

    gap: float = param(guess(44.0), "m", "ground further than this from any street is unreached", least=0)
    deepest: float = param(guess(80.0), "m", "ground further than this counts as no deeper", least=1)
    farthest: float = param(guess(130.0), "m", "no lane is cut to a place further from a street", least=0)
    steep: float = param(guess(0.2), "share", "no lane is cut to a place as steep as this", least=0)
    bank: float = param(guess(32.0), "m", "no lane is cut to a place nearer open water", least=0)
    every: int = param(guess(2), "cells", "places are looked at one cell in so many, each way", least=1)
    spacing: float = param(
        guess(28.0), "m", "of the places that could be tried in a turn, none are nearer each other", least=0
    )
    plots: float = param(guess(3.0), "share", "what a metre through a plot that is lived on adds", least=0)
    gone_round: float = param(
        guess(300.0), "share", "what a metre costs through a yard, a hall, or what stands apart", least=0
    )
    wall: float = param(guess(4000.0), "share", "what a metre through a wall costs", least=0)
    most: float = param(
        guess(300.0), "m", "a lane to a street that costs more to reach, as level going, is not cut", least=1
    )
    through: float = param(
        guess(300.0), "m", "a lane goes on to a street on the other side that costs no more", least=0
    )
    opposite: float = param(
        guess(0.35), "share", "how far round the other side must lie: 0 is a right angle, 1 straight on"
    )
    trim: float = param(guess(6.0), "m", "the end of a way nearer the street than this is left out", least=0)
    bend: float = param(guess(20.0), "m", "how far along a lane its bends are spread out", least=0)
    shortest: float = param(guess(35.0), "m", "a shorter lane is not worth cutting", least=0)
    clear: float = param(guess(4.0), "m", "how far a lane keeps from a yard or a hall", least=0)
    cut: float = param(guess(3.4), "m", "from the middle of the lane, what it takes of the plots", least=0)
    piece: float = param(guess(110.0), "m", "how long one street is. A longer lane is several", least=20)
    takes: float = param(guess(0.5), "years", "from the first spade to a lane that people walk", least=0)

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.weighs_as is not None and self.needs:
            raise ValueError(f"{self}: give `needs` or `weighs_as`, and not both")

    @cached_property
    def weights(self) -> Weights:
        if self.weighs_as is None:
            return Weights(str(self), {one.name: one.weight for one in self.own} | dict(self.needs))
        marks: Mapping[str, Any] = self.weighs_as.field_weights(str(self)).marks
        return Weights(str(self), {"opens": 0.0} | dict(marks))

    # ---- The options

    def options(self, case: Case) -> Options[Target]:
        tried = self.ranked(case.ask, case.outlook)
        return Options(
            [target_of(tried, row) for row in range(len(tried))], tried.places, {"opens": self.opens(tried)}
        )

    def ranked(self, ask: Ask, outlook: Outlook) -> Behind:
        """The places that could be tried in this turn, best first, as the lane weighs them."""
        behind = self.behind(ask)
        if self.weighs_as is not None and len(behind):
            # What they cannot do without, a lane to ground without it would not give them.
            behind = behind.part(np.flatnonzero(self.weighs_as.would_do(outlook, behind.places)))
        if not len(behind):
            return behind
        rough = outlook.score(self.field_weights(str(self)), behind.places).total
        rough += self.weights.numbers["opens"] * self.opens(behind)
        return behind.part(spread(behind.cells, rough, self.spacing / ask.ground(Ground).cell))

    def goes_to(self, eyes: Eyes) -> tuple[Target, LineString] | None:
        """Where a lane would be cut now, and its line: to the best place that it can reach, as it chooses
        when it is carried out. It is laid out as then, and nothing is changed. None if it can reach none."""
        tried = self.ranked(eyes.ask, eyes.outlook)
        for row in range(len(tried)):
            target = target_of(tried, row)
            line = self.plan(eyes.ask, target)
            if isinstance(line, LineString):
                return target, line
        return None

    def opens(self, behind: Behind) -> Numbers:
        return np.minimum(behind.depth, self.deepest)

    def behind(self, ask: Ask) -> Behind:
        """Every place where a lane could end now. It sees the streets as they are, with any cut this turn."""
        ground = ask.ground(Ground)
        found = ask.view(streets, now=True)
        half = self.every // 2
        rows, columns = (
            one.ravel()
            for one in np.mgrid[half : ground.rows : self.every, half : ground.columns : self.every]
        )
        depth = found.distance[rows, columns]
        fit = (depth > self.gap) & (depth <= self.farthest) & ~ground.water[rows, columns]
        fit &= (ground.slope[rows, columns] < self.steep) & ~ground.wet[rows, columns]
        fit &= ground.distance_to_water[rows, columns] > self.bank
        fit &= ~self.kept_off(ask, ground)[rows, columns]
        # Ground that costs too much to go over, even where nobody lives, is out of reach.
        fit &= ask.view(over_ground_to_streets, now=True)[rows, columns] <= self.most
        rows, columns, depth = rows[fit], columns[fit], depth[fit]
        nearest = found.nearest[0][rows, columns], found.nearest[1][rows, columns]
        places = Places(
            ground.places_of((rows, columns)),
            ground.places_of(nearest),
            np.full(len(rows), NEW_STREET),
        )
        return Behind((rows, columns), places, depth)

    def kept_off(self, ask: Ask, ground: Ground) -> Marks:
        """Where no lane may end: on what stands for long, near a yard or a hall, on ground that is kept for a
        works, and near what stands apart."""
        shapes: list[BaseGeometry] = [
            shapely.buffer(thing.geom, self.clear)
            for kind in (Compound, Landmark, Wall)
            for thing in ask.standing(kind)
        ]
        shapes += [works.geom for works in works_that_keep(ask, ground.outline)]
        shapes += apart_from(ask)
        return ground.cells_in(shapely.union_all(shapes)) if shapes else np.zeros(ground.water.shape, bool)

    def offers(self, eyes: Eyes, home: TakePlot, seeking: int) -> float | None:
        """How well the lane that would be cut now suits those who seek a home by `home`: the average score of
        its best lots, as many as seek, or all it has if they are fewer. Each who seeks takes one lot, so this
        is what the lane gives them, and neither its best lot alone nor its worst. None if no lane can be cut,
        or if none of its lots has what they cannot do without (`only_where`)."""
        going = self.goes_to(eyes)
        if going is None:
            return None
        places = self.lots_on(eyes.ask, going[1], home.form)
        if not len(places):
            return None
        will_do = home.would_do(eyes.outlook, places)
        if not will_do.any():
            return None
        weights = home.field_weights(f"{self}, for {home}")
        scores = np.sort(eyes.outlook.score(weights, places).total[will_do])[::-1]
        return float(scores[: max(1, seeking)].mean())

    def lots_on(self, ask: Ask, line: LineString, form: PlotForm) -> Places:
        """The lots a lane along this line would have, by the plot form, that what stands now leaves free.
        They are read as the fields will read them once it is cut: each faces a street not there yet, with its
        front where the lane joins a street, the nearer way along the lane, and the walk from its middle to
        there counted, in a straight line. Nobody passes yet, and nobody lives on the lane yet.

        The lots of a lane are drawn from its pieces once they stand. These are drawn from the place where
        the lane begins, and are only alike: a measure, and no draw of any thing."""
        ground = ask.ground(Ground)
        start, end = line.coords[0], line.coords[-1]
        ends = [start]
        # A lane goes on to a street on the other side, or ends behind the streets.
        if ask.view(streets, now=True).distance[ground.cells_at(np.array([end]))][0] <= ground.cell:
            ends.append(end)
        rng = np.random.default_rng([round(start[0] * 10), round(start[1] * 10)])
        frames = [frame for frame in self.frames_on(form, line, rng) if ground.outline.contains(frame.part())]
        if not frames:
            return Places(np.zeros((0, 2)), np.zeros((0, 2)), [])
        area = line.buffer(form.setback + max(frame.depth for frame in frames))
        taken = [plot.geom for plot in ask.near(Plot, area, 0)]
        taken += [works.geom for works in works_that_keep(ask, area)]
        taken += form.lasting(ask, area)
        lots = form.table_of([Lot(NEW_STREET, frame, frame.part(), 0.0) for frame in frames])
        free = form.what_is_left(lots, taken)
        if not len(free):
            return Places(np.zeros((0, 2)), np.zeros((0, 2)), [])
        middles = np.array([lot.frame.at(0.5, MIDDLE) for lot in free], float).reshape(-1, 2)
        along = np.array([line.project(Point(lot.frame.at(0.5, 0))) for lot in free], float)
        nearer_end = along > line.length / 2 if len(ends) > 1 else np.zeros(len(along), bool)
        fronts = np.where(nearer_end[:, None], np.array(ends[-1]), np.array(ends[0]))
        return Places(middles, fronts, np.full(len(middles), NEW_STREET))

    def frames_on(self, form: PlotForm, line: LineString, rng: np.random.Generator) -> list[Frame]:
        """The places for plots along a lane of this line, as the plot form lays them out. A lane of another
        kind, such as one that ends blind, says so here."""
        return form.frames_along(line, rng)

    @property
    def reach(self) -> float:
        """Metres from a place within which its lane must lie, in a straight line. A lane of another kind
        that is never so long says so here: the less of the maps is looked at, the sooner it is laid out."""
        return max(self.most, self.through)

    def may_join(self, road: Road) -> bool:
        """Whether a lane may begin from this street. Any may, unless a lane of another kind says not."""
        return True

    # ---- Carrying it out

    def years(self, option: Target) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Target]) -> None:
        line = self.plan(tx.ask, chosen.option)
        if isinstance(line, str):
            tx.give_up(line)
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        self.rule.cut_through(tx, line.buffer(self.cut), Reason(f"{key}.through"))
        lay(tx, line, self.piece)

    def plan(self, ask: Ask, target: Target) -> LineString | str:
        """The line of a lane to a place, as it would be cut now; or why none can be."""
        ground = ask.ground(Ground)
        found = ask.view(streets, now=True)
        window = self.window(ground, target.cell)
        rows, columns = window
        start = target.cell[0] - rows.start, target.cell[1] - columns.start
        starts = np.array([start[0]]), np.array([start[1]])
        ways = ways_from(self.cost(ask, ground, window), starts, ground.cell)
        ids = found.ids[window]
        joined = [road.id for road in ask.standing(Road) if self.may_join(road)]
        on_street = np.argwhere((ids != NO_STREET) & np.isin(ids, joined))
        if not len(on_street):
            return "no street is within reach"
        cost = ways.distance[on_street[:, 0], on_street[:, 1]]
        nearest = int(np.argmin(cost))
        if cost[nearest] > self.most:
            return f"the nearest street is as far as {cost[nearest]:.0f} m of level going"
        ends = [nearest]
        heading = (on_street - start) / np.maximum(1, np.hypot(*(on_street - start).T))[:, None]
        other_side = (heading @ heading[nearest] < -self.opposite) & (cost < self.through)
        if other_side.any():
            ends.append(int(np.flatnonzero(other_side)[np.argmin(cost[other_side])]))
        halves = [self.half_way(ask, found, ways, window, on_street[end]) for end in ends]
        places = halves[0][::-1] + (halves[1][1:] if len(halves) > 1 else [])
        if len(places) < 2:
            return "the place is on the street"
        line = smooth_line(places, self.bend)
        return self.fault(ask, ground, line) or line

    def window(self, ground: Ground, cell: Cell) -> tuple[slice, slice]:
        """The part of the maps within reach of a place: no lane goes further."""
        reach = math.ceil(self.reach / ground.cell) + 2
        row, column = cell
        return (
            slice(max(0, row - reach), min(ground.rows, row + reach + 1)),
            slice(max(0, column - reach), min(ground.columns, column + reach + 1)),
        )

    def cost(self, ask: Ask, ground: Ground, window: tuple[slice, slice]) -> Numbers:
        """What a metre of lane costs in each cell of a part of the map, as level going."""
        rows, columns = window
        west, north = columns.start * ground.cell, rows.start * ground.cell
        area = box(west, north, columns.stop * ground.cell, rows.stop * ground.cell)
        cost = ground.cost[window].copy()
        lived = [plot.geom for plot in ask.near(Plot, area, 0) if plot.is_lived_on]
        if lived:
            cost[cells_under(ground, lived, window)] += self.plots
        around = [thing.geom for kind in GONE_ROUND for thing in ask.near(kind, area, 0)]
        around += [works.geom for works in works_that_keep(ask, area)] + apart_from(ask)
        if around:
            cost[ground.cells_in(shapely.union_all(around))[window]] = self.gone_round
        for wall in ask.near(Wall, area, 0):
            marks = np.zeros(ground.water.shape, bool)
            marks[ground.cells_along(wall.geom)] = True
            cost[marks[window]] = self.wall
        return cost

    def half_way(
        self, ask: Ask, found: Streets, ways: Ways, window: tuple[slice, slice], end: Numbers
    ) -> list[Place]:
        """From the place to a street, ending on its line."""
        ground = ask.ground(Ground)
        rows, columns = window
        back_rows, back_columns = ways.back((int(end[0]), int(end[1])))
        cells = back_rows[::-1] + rows.start, back_columns[::-1] + columns.start
        places = [(float(east), float(south)) for east, south in ground.places_of(cells)]
        road = ask.find(Road, int(found.ids[cells[0][-1], cells[1][-1]]))
        joint = road.geom.interpolate(road.geom.project(Point(places[-1])))
        kept = [place for place in places if joint.distance(Point(place)) > self.trim]
        return [*kept, (joint.x, joint.y)]

    def fault(self, ask: Ask, ground: Ground, line: LineString) -> str | None:
        """Why a lane is not cut along this line: it is too short, or goes over water, or near what it keeps
        from."""
        if line.length < self.shortest:
            return f"the lane would be {line.length:.0f} m long, which is not worth it"
        if line.intersects(ground.water_outline):
            return "the lane would go through water"
        if any(ask.near(kind, line, self.clear) for kind in GONE_ROUND):
            return "the lane would pass too close to a yard or a hall"
        if any(shape.intersects(line) for shape in apart_from(ask)):
            return "the lane would pass too close to what stands apart"
        if works_that_keep(ask, line.buffer(self.cut)):
            return "the lane would go over ground that is kept for a works"
        return None

    def sentences(self, key: str) -> dict[str, str]:
        return super().sentences(key) | {f"{key}.through": self.cuts}


@view(depends=(streets,), ground=True, overlay=True)
def over_ground_to_streets(ask: Ask) -> Numbers:
    """What it costs to go from each cell to the nearest street over the ground, in metres of level going. A
    lane costs no less, and more where it is cut through plots or goes round what is in its way."""
    ground = ask.ground(Ground)
    rows, columns = np.nonzero(ask.view(streets, now=True).ids != NO_STREET)
    return ways_from(ground.cost, (rows, columns), ground.cell).distance


def cells_under(ground: Ground, shapes: Sequence[BaseGeometry], window: tuple[slice, slice]) -> Marks:
    """The cells of a part of the map whose middle is inside one of some shapes, as a map of that part. As
    `Ground.cells_in` of them all, without joining them first, which is slow for many."""
    rows, columns = np.mgrid[window]
    places = ground.places_of((rows.ravel(), columns.ravel()))
    inside, _ = shapely.STRtree(shapes).query(shapely.points(places), predicate="within")
    marks = np.zeros(rows.size, bool)
    marks[inside] = True
    return marks.reshape(rows.shape)


def apart_from(ask: Ask) -> list[Polygon]:
    """The ground round each thing that keeps lanes away, as far as it says."""
    return [
        Point(thing.geom.centroid).buffer(thing.apart)
        for kind in KEEP_APART
        for thing in ask.standing(kind)
        if thing.apart > 0
    ]


def target_of(behind: Behind, row: int) -> Target:
    (east, south), depth = behind.places.middles[row], behind.depth[row]
    return Target(
        (int(behind.cells[0][row]), int(behind.cells[1][row])), (float(east), float(south)), float(depth)
    )


def spread(cells: Cells, scores: Numbers, apart: float) -> list[int]:
    """The best, and then each next best that is at least so many cells from all that were taken before."""
    rows, columns = cells
    if not len(rows):
        return []
    reach = max(0, math.ceil(apart) - 1)
    offsets = np.arange(-reach, reach + 1)
    disc = np.hypot(*np.meshgrid(offsets, offsets, indexing="ij")) < apart
    blocked = np.zeros((int(rows.max()) + 2 * reach + 1, int(columns.max()) + 2 * reach + 1), bool)
    taken: list[int] = []
    for number in np.argsort(-scores, kind="stable").tolist():
        row, column = int(rows[number]), int(columns[number])
        if blocked[row + reach, column + reach]:
            continue
        taken.append(number)
        blocked[row : row + 2 * reach + 1, column : column + 2 * reach + 1] |= disc
    return taken


# ---- Who wants a lane


def seekers(ask: Ask, craft: Craft | None) -> list[Household]:
    """Those of a craft, or of none, who seek a home: who have none. One who came this year and has found a
    home already seeks no more, and a lane cut now would not be for him."""
    return [one for one in ask.standing(Household) if one.craft is craft and home_of(ask, one) is None]


@dataclass(frozen=True, eq=False)
class Compared:
    """How well the free places suit those of a project, and the place where a lane would be cut now."""

    free: Numbers
    """For each free place, by the fields alone."""
    behind: float | None
    """What the lane offers them (`CutLane.offers`). None if no lane can be cut, or if it would go where it is
    of no use to them."""


_LAST: dict[tuple[int, int], tuple[tuple[object, ...], Compared]] = {}
"""What was compared last for each home and lane, and what it was compared from. It is asked for by several in
a turn, and the same is the same again as long as nobody has built anything, nor cut a lane: so it is not
worked out again. A people with several lanes, such as dead ends beside lanes cut through, keeps one for
each."""

KEPT = 8
"""At most so many are kept, so that towns grown one after another in a process do not keep each other's."""


def compare(eyes: Eyes, home: TakePlot, lane: CutLane, seeking: int) -> Compared:
    """The free places, and the lane that would be cut, as they suit `seeking` who find a home by `home`."""
    ask = eyes.ask
    # Whatever changes the one or the other changes one of these answers. Each is a new object then.
    given = (eyes.outlook, home, lane, ask.view(home.form.free_lots), ask.view(streets, now=True), ask.year)
    key = (id(home), id(lane))
    last = _LAST.get(key)
    if (
        last
        and len(last[0]) == len(given) + 1
        and all(one is other for one, other in zip(last[0], given, strict=False))
        and last[0][-1] == seeking
    ):
        return last[1]
    _, places, _ = home.free_places(ask)
    weights = home.field_weights(f"{home}, for free places")
    free = eyes.outlook.score(weights, places).total if len(places) else np.zeros(0)
    # A place without what they cannot do without will not do, however good it is in all else.
    free = free[home.would_do(eyes.outlook, places)] if len(places) else free
    found = Compared(free, lane.offers(eyes, home, seeking))
    if len(_LAST) >= KEPT and key not in _LAST:
        _LAST.clear()
    _LAST[key] = ((*given, seeking), found)
    return found


class FewFreePlaces(Cause):
    """Free places that would do run short against those who seek a home. A place will do if it suits them
    nearly as well as a lot where the lane would be cut now: by less than `margin`, which is what it is worth
    to them not to have to cut a lane."""

    home: TakePlot
    """How those without a craft find a home. It says which places are free, and what they weigh."""
    lane: CutLane
    """Where a lane could lead."""
    enough: float = param(
        guess(0.75), "share", "of those who seek a home, for how many places must do", least=0.01, most=1
    )
    margin: float = param(
        guess(0.0),
        "points",
        "how much better a lane must suit them than a free place, beyond its walk and empty street",
        least=0,
    )

    @property
    def weighs(self) -> tuple[Weights, ...]:
        return (self.home.field_weights(f"{self}"),)

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        """0 while places enough will do, and 1 when none will."""
        seeking = len(seekers(eyes.ask, None))
        wanted = self.enough * seeking
        if not wanted:
            return Lack(0)
        compared = compare(eyes, self.home, self.lane, seeking)
        if compared.behind is None:
            return Lack(0)
        will_do = int((compared.free >= compared.behind - self.margin).sum())
        return Lack(max(0.0, 1 - will_do / wanted))

    def __str__(self) -> str:
        return (
            f"fewer free places will do than {self.enough:g} of those who seek a home: ground behind the "
            f"streets would suit them better by {self.margin:g}"
        )


class BetterBehind(Cause):
    """Those of a craft seek a home, and a lot where their lane would be cut now would suit them better than
    any free place, by a margin."""

    craft: Craft | None
    home: Project[Any]
    """How they find a home: a `TakePlot`."""
    lane: CutLane
    margin: float = param(guess(0.8), "points", "how much better the ground behind must suit them")

    @property
    def weighs(self) -> tuple[Weights, ...]:
        return (self.home.field_weights(f"{self}"),)

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        if not isinstance(self.home, TakePlot):
            raise TypeError(f"{self}: a lane of one's own is for those who take a plot, by `TakePlot`")
        seeking = len(seekers(eyes.ask, self.craft))
        if not seeking:
            return Lack(0)
        compared = compare(eyes, self.home, self.lane, seeking)
        free, best = compared.free, compared.behind
        if best is None or (len(free) and best <= free.max() + self.margin):
            return Lack(0)
        return Lack(1)

    def __str__(self) -> str:
        whose = self.craft.name if self.craft else "household"
        return f"ground behind the streets suits a {whose} better than any free place, by {self.margin:g}"


def few_free_places(home: TakePlot, lane: CutLane, **numbers: float) -> FewFreePlaces:
    """A cause for the aim `frontage`: fewer free places will do than three in four of those who seek a home.
    A place will do if the lots of the lane cut now would not suit them better. `home` is how they find one,
    and `lane` how a lane is cut. Other numbers by name: `enough=0.6`, `margin=0.4`."""
    return FewFreePlaces(home=home, lane=lane, **numbers)


def better_behind(home: Project[Any], lane: CutLane, craft: Craft | None, margin: float) -> BetterBehind:
    return BetterBehind(craft=craft, home=home, lane=lane, margin=margin)
