"""Plot forms: how the ground along a street is divided into lots, and what a plot takes of it.

    STRIPS = Strips(width=(7, 12.5), depth=(28, 44))        # a pack makes one, for all who settle by it
    ask.view(STRIPS.free_lots)                              # where a plot could be laid out now

A culture picks a form and sets its numbers. `take_plot` knows none of them by name.

**What a form answers:**

| Question | How |
| --- | --- |
| Where could plots be, along a street? | `lots_along`, and `frames_along` for a street that ends blind |
| Is what is left of a lot enough? | `least`, `share`, and `needs_open`, the part that must be free |
| Which ground does a plot take in the end? | `outline`. If it does not say, all that is left of its lot |
| What house stands on it? | A form of its own, `HouseForm` in `build_house.py`, which is handed the plot |

How a plot is split in two, and how two are joined, is here too (`halves`, `joined`). Both need only the
outline and the frame of a plot, so a people can do it to plots that others have laid out. Who does it, and
when, is in `split_join.py`.

**A lot is no thing in the town.** It is an offer, worked out from the streets, and drawn once for each. So it
is the same in every turn, and one more lane changes no lot on another. **Which are free is asked anew**
whenever something they depend on has changed. One that could not be built on is not among them, and is back
when what was in its way is gone.
"""

from abc import ABC, abstractmethod
from collections import defaultdict
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass, replace
from functools import cached_property
from typing import Any

import numpy as np
import shapely
from numpy.typing import NDArray
from shapely import LineString, Polygon
from shapely.geometry.base import BaseGeometry

from townkit.ground.ground import Ground
from townkit.ground.shapes import GRID, largest, polygons_of
from townkit.kernel.ask import Ask
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.records import Record
from townkit.kernel.views import View
from townkit.model.works import Works

from .frame import Frame
from .kinds import Compound, Landmark, Plot, Road, Wall
from .lay_way import in_the_way

IN_THE_WAY: tuple[type[Record[Any]], ...] = (Compound, Landmark, Wall)
"""What stays for long, besides streets. No plot is laid out over it. For another kind, add it here."""


@dataclass(frozen=True, eq=False)
class Lot:
    """A place beside a street where a plot could be."""

    street: int
    """The id of the street it faces."""
    frame: Frame
    ground: Polygon
    """What of it can be built on. In `every_lot` that is all of it."""
    taste: float
    """From 0 to 1, by chance: whatever else people like about it."""


@dataclass(frozen=True, eq=False)
class Lots:
    """Many lots, as a table with a line for each. There are thousands, and they are asked for every turn."""

    lots: NDArray[np.object_]
    """Each a `Lot`."""
    grounds: NDArray[np.object_]
    needed: NDArray[np.object_]
    """The part of each that must be open."""

    def __len__(self) -> int:
        return len(self.lots)

    def __iter__(self) -> Iterator[Lot]:
        return iter(self.lots.tolist())


class PlotForm(Parameters, ABC):
    """The base of all plot forms. All who settle in one town by the same form must use the same object."""

    setback: float = param(guess(4.2), "m", "from the middle of a street to the front of a plot", least=0)
    keep: float = param(guess(3.6), "m", "from the middle of any street, how far no plot may reach", least=0)
    bank: float = param(guess(5.0), "m", "how far a plot keeps from open water", least=0)
    apart: float = param(guess(0.5), "m", "how far it keeps from a yard, a hall or a wall", least=0)
    least: float = param(guess(90.0), "m2", "the smallest plot that is of use", least=0)
    share: float = param(guess(0.5), "share", "of a lot, that must be left for a plot", least=0, most=1)

    # ---- What each form writes

    @abstractmethod
    def lots_along(self, line: LineString, rng: np.random.Generator, setback: float) -> Iterable[Frame]:
        """The places for plots along a street, on both sides of it, their fronts `setback` metres from its
        middle. Those that lie side by side may touch, and not overlap. Each frame must be a sound shape."""

    def frames_along(
        self, line: LineString, rng: np.random.Generator, setback: float | None = None, blind: bool = False
    ) -> list[Frame]:
        """All places for plots along a street: `setback` metres from its middle, or as far as the form says.
        A street that is `blind` ends where its line begins, behind the streets. A form whose plots close
        such an end writes its own."""
        return list(self.lots_along(line, rng, self.setback if setback is None else setback))

    @abstractmethod
    def needs_open(self, frame: Frame) -> BaseGeometry:
        """The part of a lot that must be free, or it is of no use: the way in, and room for a house."""

    def outline(self, ask: Ask, lot: Lot) -> Polygon:
        """What a plot takes. A form whose plots take in scraps of ground beside them has its own."""
        return lot.ground

    def halves(self, plot: Plot) -> list[tuple[Frame, Polygon]]:
        """The two plots that one is split into, each with its frame: cut across the front, from the street
        to the back, as the old generator cut strips. A form whose houses stand otherwise has its own."""
        frame = plot.frame
        found: list[tuple[Frame, Polygon]] = []
        # A little beyond the outer sides and the back, so that no sliver of the plot is left over.
        for along, wider in (((0.0, 0.5), (-0.02, 0.5)), ((0.5, 1.0), (0.5, 1.02))):
            cut = plot.geom.intersection(frame.part(wider, (-0.05, 1.1)), grid_size=GRID)
            half = largest(cut)
            found.append((frame.piece(along), half))
        return found

    def joined(
        self, first: Plot, second: Plot, others: Sequence[BaseGeometry]
    ) -> tuple[Frame, Polygon] | None:
        """One plot of two that lie side by side, `first` on the left as one faces the street, with its frame.
        None if the two do not make one sound plot without `others` in it, or would lose ground by it."""
        together = shapely.union_all([first.geom.buffer(0.15), second.geom.buffer(0.15)], grid_size=GRID)
        shrunk = polygons_of(together.buffer(-0.15))
        if len(shrunk.geoms) != 1:
            return None
        # No slits are left between the two.
        whole = Polygon(shrunk.geoms[0].exterior)
        if any(whole.intersection(other).area > 0.5 for other in others):
            return None  # it would reach round somebody else's plot
        if whole.area < 0.93 * (first.geom.area + second.geom.area) or not whole.is_valid:
            return None
        one, two = first.frame, second.frame
        return Frame(one.front_start, two.front_end, one.back_start, two.back_end), whole

    # ---- Which are free

    @cached_property
    def every_lot(self) -> View[Lots]:
        """All there are along the streets, whether anything stands there or not."""

        # The lots of each street, as they were last worked out. A street that changes in another way, such
        # as its grade, has the same lots, for they follow from its line and its draws alone. Only the
        # streets of the last answer are kept.
        known: dict[int, tuple[Road, LineString, Polygon, list[Lot]]] = {}

        def every_lot(ask: Ask) -> Lots:
            on_map = ask.ground(Ground).outline
            found: list[Lot] = []
            now: dict[int, tuple[Road, LineString, Polygon, list[Lot]]] = {}
            for road in ask.standing(Road):
                before = known.get(id(road))
                if before and before[0] is road and before[1] is road.geom and before[2] is on_map:
                    lots = before[3]
                else:
                    lots = self.lots_of(road, ask.draws_of(road, "lots"), on_map)
                now[id(road)] = (road, road.geom, on_map, lots)
                found += lots
            known.clear()
            known.update(now)
            return self.table_of(found)

        return View(f"the lots of {type(self).__name__}", every_lot, depends=[Road], ground=True)

    def lots_of(self, road: Road, rng: np.random.Generator, on_map: Polygon) -> list[Lot]:
        """All there are along one street, that lie wholly on the map. None along one without frontage."""
        if not road.frontage:
            return []
        frames = self.frames_along(road.geom, rng, road.setback, road.closed > 0)
        lots: list[Lot] = []
        for frame, taste in zip(frames, rng.random(len(frames)).tolist(), strict=True):
            whole = frame.part()
            if on_map.contains(whole):
                lots.append(Lot(road.id, frame, whole, taste))
        return lots

    @cached_property
    def open_lots(self) -> View[Lots]:
        """Those that water, streets, yards and walls leave room for. These seldom change."""

        # What was left of each lot the last time, and the room round each thing: see `Cuts`.
        cuts = Cuts()
        last = Last()

        def open_lots(ask: Ask) -> Lots:
            every, lasting = ask.view(self.every_lot), self.lasting(ask, cuts=cuts)
            found: Lots | None = last.given((every, *lasting))
            return last.keep(self.what_is_left(every, lasting, cuts)) if found is None else found

        depends = [Road, *IN_THE_WAY, self.every_lot]
        return View(f"the open lots of {type(self).__name__}", open_lots, depends, ground=True)

    @cached_property
    def free_lots(self) -> View[Lots]:
        """Those where a plot can be laid out now, each with what is left of its ground."""

        cuts = Cuts()

        def free_lots(ask: Ask) -> Lots:
            taken = [plot.geom for plot in ask.standing(Plot)]
            kept = [works.geom for works in ask.standing(Works) if works.is_kept(ask.year)]
            return self.what_is_left(ask.view(self.open_lots), [*taken, *kept], cuts)

        depends = [Plot, Works, self.open_lots]
        return View(f"the free lots of {type(self).__name__}", free_lots, depends, year=True)

    def still_free(self, ask: Ask, lot: Lot) -> Lot | None:
        """One lot, asked again at this moment, with what is left of its ground."""
        taken = in_the_way(ask, (Plot,), lot.ground) + self.lasting(ask, lot.ground)
        left = self.what_is_left(self.table_of([lot]), taken)
        return next(iter(left), None)

    # ---- How that is worked out

    def lasting(
        self, ask: Ask, near: Polygon | None = None, cuts: "Cuts | None" = None
    ) -> list[BaseGeometry]:
        """What stays for long and where no plot may be, each with the room that is left round it. All of it,
        or what is near a shape. `cuts` keeps the rooms from one time to the next."""
        cuts = cuts or Cuts()
        rooms = {Road: self.keep} | dict.fromkeys(IN_THE_WAY, self.apart)
        found: list[BaseGeometry] = [cuts.room(ask.ground(Ground).water_outline, self.bank)]
        for kind, metres in rooms.items():
            things = ask.standing(kind) if near is None else ask.near(kind, near, metres)
            found += [cuts.room(thing.geom, self.room_of(thing, metres)) for thing in things]
        cuts.forget_old_rooms()
        return found

    @staticmethod
    def room_of(thing: Record[Any], metres: float) -> float:
        """The room left round a thing: what the form says, or what a street or a wall says of itself."""
        return thing.keep if isinstance(thing, Road | Wall) and thing.keep is not None else metres

    def table_of(self, lots: Sequence[Lot]) -> Lots:
        return Lots(
            np.array(lots, object),
            np.array([lot.ground for lot in lots], object),
            np.array([self.needs_open(lot.frame) for lot in lots], object),
        )

    def what_is_left(self, table: Lots, taken: Sequence[BaseGeometry], cuts: "Cuts | None" = None) -> Lots:
        """The lots that are still of use when this ground is taken from them. `cuts` keeps what was left of
        each from one time to the next."""
        cuts = cuts or Cuts()
        tree = shapely.STRtree(taken)
        of_use = np.ones(len(table), bool)
        of_use[tree.query(table.needed, predicate="intersects")[0]] = False
        hit, by = tree.query(table.grounds, predicate="intersects")
        by_lot: defaultdict[int, list[BaseGeometry]] = defaultdict(list)
        for number, one in zip(hit.tolist(), by.tolist(), strict=True):
            if of_use[number]:
                by_lot[number].append(taken[one])
        lots = table.lots.copy()
        grounds = table.grounds.copy()
        for number, others in by_lot.items():
            lot: Lot = lots[number]
            lots[number] = cuts.left(lot, others)
            grounds[number] = lots[number].ground
            whole = self.share * lot.frame.width * lot.frame.depth
            of_use[number] = lots[number].ground.area >= max(self.least, whole)
        cuts.forget_old_lots()
        return Lots(lots[of_use], grounds[of_use], table.needed[of_use])


class Cuts:
    """What was left of each lot, and the room round each thing that stays, as they were last worked out.

    Free lots are asked for anew whenever a plot, a street or a yard changes, and that is many times a turn.
    Most lots are cut by the same shapes as the time before, and what is left of them is the same: so it is
    kept, and not worked out again. A lot is the same if it is the same object, and so are the shapes that
    cut it, in the same order. What was not asked for the last time is forgotten.
    """

    def __init__(self) -> None:
        self._rooms: dict[tuple[int, float], tuple[BaseGeometry, BaseGeometry]] = {}
        self._rooms_now: dict[tuple[int, float], tuple[BaseGeometry, BaseGeometry]] = {}
        self._lots: dict[int, tuple[Lot, tuple[BaseGeometry, ...], Lot]] = {}
        self._lots_now: dict[int, tuple[Lot, tuple[BaseGeometry, ...], Lot]] = {}

    def room(self, shape: BaseGeometry, metres: float) -> BaseGeometry:
        """The shape with so many metres round it."""
        key = (id(shape), metres)
        before = self._rooms.get(key) or self._rooms_now.get(key)
        if before is None or before[0] is not shape:
            before = (shape, shapely.buffer(shape, metres))
        self._rooms_now[key] = before
        return before[1]

    def left(self, lot: Lot, taken: Sequence[BaseGeometry]) -> Lot:
        """The lot with what is left of its ground when these are taken from it."""
        before = self._lots.get(id(lot)) or self._lots_now.get(id(lot))
        if not (before and before[0] is lot and same_objects(before[1], taken)):
            before = (lot, tuple(taken), replace(lot, ground=largest_left(lot.ground, taken)))
        self._lots_now[id(lot)] = before
        return before[2]

    def forget_old_rooms(self) -> None:
        self._rooms, self._rooms_now = self._rooms_now, {}

    def forget_old_lots(self) -> None:
        self._lots, self._lots_now = self._lots_now, {}


def same_objects(these: Sequence[object], those: Sequence[object]) -> bool:
    return len(these) == len(those) and all(one is other for one, other in zip(these, those, strict=True))


class Last:
    """The last answer of a view, and what it was worked out from. A view is worked out again whenever a
    thing of a kind it reads changes, as a market does each time a stall in it is let. If all it is worked
    out from is the same objects as the last time, the answer is the same, and need not be worked out."""

    def __init__(self) -> None:
        self._from: tuple[object, ...] = ()
        self._values: tuple[object, ...] = ()
        self._answer: Any = None

    def given(self, worked_out_from: tuple[object, ...], values: tuple[object, ...] = ()) -> Any:  # noqa: ANN401
        """The last answer, if it was worked out from the same objects and equal `values`; else None, and
        these are kept."""
        same = same_objects(self._from, worked_out_from) and self._values == values
        if self._answer is not None and same:
            return self._answer
        self._from, self._values = worked_out_from, values
        self._answer = None
        return None

    def keep[Answer](self, answer: Answer) -> Answer:
        """The answer, kept with what it was worked out from."""
        self._answer = answer
        return answer


def largest_left(ground: Polygon, taken: Sequence[BaseGeometry]) -> Polygon:
    """The largest piece of what is left. It may be empty."""
    rest = shapely.difference(ground, shapely.union_all(taken, grid_size=GRID), grid_size=GRID)
    return largest(rest)
