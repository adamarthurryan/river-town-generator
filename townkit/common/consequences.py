"""What becomes of a town when the ground moves, when something falls, and when people are struck or come.

Whoever causes it knows nothing of a town: a process gives a move of the ground or a harm, and a context a
toll. Here it is carried out, by rules that hold for every kind of thing and ask for no cause:

- **What stands goes on with what is left of it**, if that is enough. A plot or a yard keeps the largest
  piece, and a street, or a wall, each piece that is long enough.
- **What makes sense only whole falls** as soon as it is touched: a house, a bridge.
- What stands on a plot or in a yard that is gone is gone with it.
- An address follows the street: whoever faced it faces the nearest piece that is left. If there is none,
  it is the nearest street.
- Ground that was gained or lost is recorded, and so is the sea, anew each time its shore moves.
- **A blow** (`Struck`), such as a fire, reaches what stands by its own chance. What is built of a material
  with the weakness it names falls; the rest by the chance it gives. The ground where things fell is marked
  for as long as the blow says (`Damage`). A compound goes on: its stone walls and open yard stop a fire.
  A blow may take people too (`Harm.takes`), as a storm surge does: who lived there leaves, and the house
  stands empty.
- **Who loses their plot to the ground** looks for another home, but a share of them, drawn for each loss
  by their people (`Households.gone_for_good`), leave and never come back. The town is that many households
  smaller for good: they count against what draws people here (`measures`), as in the old generator's
  `losses.take`.

**Nothing is mended here.** Streets that are cut in two stay so, and nobody is given a home. People want that,
and see to it: see `docs/redesign/3-direction-b-actors.md`, "Wants that are always there".
"""

from collections.abc import Mapping
from copy import copy
from dataclasses import fields
from typing import Any

import numpy as np
import shapely
from shapely import LineString, Polygon
from shapely.geometry.base import BaseGeometry

from townkit.ground.features import Shore
from townkit.ground.field import Places
from townkit.ground.ground import Ground, GroundChange
from townkit.ground.process import Falls, Harm, Process, Struck
from townkit.ground.shapes import GRID, largest
from townkit.ground.site import Land
from townkit.kernel.ask import Ask
from townkit.kernel.change import NOT_BY_HAND, Transaction
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Record, Source
from townkit.kernel.views import View, view
from townkit.kernel.world import World
from townkit.model.actors import Actor
from townkit.model.fabric import Piece
from townkit.model.outlook import Outlook
from townkit.model.times import Measures, Newcomers, Shock, Toll
from townkit.model.works import SLIVER, Works

from .arrivals import drawn
from .households import (
    Household,
    Households,
    come_to_work,
    fall_with_their_houses,
    home_of,
    households,
    leave,
)
from .kinds import Bridge, Building, Compound, Damage, LostGround, NewGround, Plot, Road, Sea
from .materials import Material

LAND_ITSELF = Sea | NewGround
ONLY_WHOLE = (Building, Bridge)
"""What falls as soon as it loses some of its ground."""

# ---- What others may know of the town


GONE_FOR_GOOD = "home.lost.left"
"""Why a household left that lost its plot to the ground and never came back."""


@view(depends=(Household,))
def gone_for_good(ask: Ask) -> int:
    """How many households lost their plot to the ground and left for good."""
    return sum(1 for one in ask.ever(Household) if one.why is not None and one.why.key == GONE_FOR_GOOD)


@view(depends=(households, drawn, gone_for_good))
def measures(ask: Ask) -> Measures:
    """All that the times may know. A number is added only if a shock cannot do without it. Those who left
    for good after a loss are no longer drawn here."""
    return Measures(households=ask.view(households), drawn=ask.view(drawn) - ask.view(gone_for_good))


@view(depends=(Building, Plot))
def built(ask: Ask) -> tuple[Piece, ...]:
    """All that fire and wear may know: the houses on plots, and small shops. A house on a plot that stands
    empty is kept up by nobody. The other buildings of a compound are left out, as in the old generator:
    whoever holds it keeps them up. What is part of a house falls with it, and is left out too.
    """
    plots = ask.standing(Plot)
    on_plots = {plot.id for plot in plots}
    left = {plot.id: plot.empty[-1].since for plot in plots if not plot.is_lived_on}
    return tuple(
        Piece(house.id, house.geom, house.material, house.built_in, left.get(house.plot))
        for house in ask.standing(Building)
        if (house.plot in on_plots or house.shop is not None) and not house.outbuilding
    )


# ---- The sea


def the_sea_as_found(world: World, land: Land) -> None:
    """The sea is recorded as the first people found it, if the land has one. It is drawn anew each time
    the shore moves (`chart_the_sea`), so the saved file shows the coast of each year."""
    if not land.ground.features_of(Shore):
        return
    title = land.water_name[:1].upper() + land.water_name[1:]
    with world.act(by=Source(Mover.PROCESS, land.water_name), why=Reason("sea.found")) as tx:
        for outline in land.ground.water_outline.geoms:
            tx.add(Sea, title=title, geom=outline)


def chart_the_sea(tx: Transaction, ground: Ground) -> None:
    """The sea as it is on this ground, in place of what it was. Nothing, where no sea was recorded."""
    old = tx.ask.standing(Sea)
    if not old:
        return
    for one in old:
        tx.end(one)
    for outline in ground.water_outline.geoms:
        tx.replace(old, Sea, title=old[0].title, geom=outline)


# ---- What becomes of it


class InATown(Parameters):
    """The rules above, with their numbers. `Run` is handed one, with the materials of the people there."""

    materials: tuple[Material, ...] = ()
    """What houses are built of, so that a blow knows what gives way first. A name that is not here gives way
    as `others` says."""
    margin: float = param(guess(5.0), "m", "how near new water nothing stays", least=0)
    keeps: float = param(
        guess(2 / 3), "share", "of its first ground, what a plot or a yard needs to go on", least=0, most=1
    )
    shortest: float = param(
        guess(8.0), "m", "a piece of a street that is shorter goes with the rest", least=0
    )
    least_gained: float = param(
        guess(120.0), "m2", "a piece of new ground that is smaller is not recorded (old `gained`)", least=0
    )
    least_lost: float = param(
        guess(40.0),
        "m2",
        "a piece of lost ground that is smaller is not recorded (old `losses.take`)",
        least=0,
    )
    scar_round: float = param(
        guess(12.0), "m", "how far round the plots where houses fell a scar reaches (old `damage`)", least=0
    )
    scar_edge: float = param(
        guess(6.0), "m", "how much of that is taken back again, which rounds it off (old `damage`)", least=0
    )

    @property
    def measures(self) -> View[Measures]:
        return measures

    @property
    def built(self) -> View[tuple[Piece, ...]]:
        return built

    @property
    def enclosed(self) -> View[BaseGeometry | None]:
        # Here and not at the top, for a wall clears its ground by these rules.
        from .wall import enclosed

        return enclosed

    # ---- The ground

    def ground_moved(
        self, world: World, tx: Transaction, change: GroundChange, process: Process[Any]
    ) -> None:
        tx.move_ground(change)
        for outline in [one for one in change.gained.geoms if one.area > self.least_gained]:
            tx.add(NewGround, title=process.gained, geom=outline, dry=change.dry)
        for outline in [one for one in change.lost.geoms if one.area > self.least_lost]:
            first, now = world.clock.first, world.year
            tx.add(LostGround, title=process.lost, geom=outline, start=first, end=now, why=tx.why)
        if not (change.lost.is_empty and change.gained.is_empty):
            chart_the_sea(tx, change.after)
        if not change.lost.is_empty:
            homes = {one.id: one.home for one in tx.ask.standing(Household) if one.home is not None}
            self.clear(tx, shapely.buffer(change.lost, self.margin))
            self.leave_for_good(world, tx, homes, process)

    def leave_for_good(
        self, world: World, tx: Transaction, homes: Mapping[int, int], process: Process[Any]
    ) -> None:
        """Of the households whose plot is gone, the share their people say leave and never come back. Each
        draws for itself."""
        lost = [one for one in tx.ask.standing(Household) if one.id in homes and home_of(tx.ask, one) is None]
        cohorts = [actor for actor in tx.ask.standing(Actor) if isinstance(actor.sort, Households)]
        if not lost or len(cohorts) != 1:
            return
        sort = cohorts[0].sort
        assert isinstance(sort, Households)
        share = float(world.rng(str(process), "gone for good").uniform(*sort.gone_for_good))
        for one in lost:
            if world.rng(one, f"{process}: gone for good").random() < share:
                leave(tx, one, Reason(GONE_FOR_GOOD))

    def clear(self, tx: Transaction, gone: BaseGeometry) -> None:
        """Nothing stands on this ground any more."""
        hit = [thing for thing in tx.ask.near(Record, gone, 0) if not isinstance(thing, LAND_ITSELF | Works)]
        left = {thing.id: self.what_is_left(tx, thing, gone) for thing in hit}
        for house in tx.ask.standing(Building):
            if left.get(house.plot) == []:
                tx.end(house)
        fall_with_their_houses(tx)
        for one in [*tx.ask.standing(Plot), *tx.ask.standing(Compound)]:
            pieces = left.get(one.road)
            if pieces is not None and (streets := pieces or tx.ask.standing(Road)):
                nearest = min(streets, key=lambda piece: piece.geom.distance(one.geom))
                if nearest.id != one.road:
                    tx.change(one).road = nearest.id
        for works in tx.ask.standing(Works):
            parts = [
                piece.id for part in works.parts for piece in left.get(part) or [tx.ask.find(Record, part)]
            ]
            if parts != works.parts:
                tx.change(works).parts = parts
            # Last, for what is half built must still be known as that.
            if works.geom.intersects(gone):
                self.what_is_left(tx, works, gone)

    def cut_through(self, tx: Transaction, band: BaseGeometry, why: Reason | None = None) -> None:
        """A way is made through this ground. Plots, and what stands on them, go on or end by the rules above.
        Streets, yards and works are left alone: whoever makes the way goes round them, or gives up."""
        hit = [thing for kind in (Plot, Building) for thing in tx.ask.near(kind, band, 0)]
        left = {thing.id: self.what_is_left(tx, thing, band, why) for thing in hit}
        for house in tx.ask.standing(Building):
            if left.get(house.plot) == []:
                tx.end(house, why)
        fall_with_their_houses(tx, why)

    def what_is_left(
        self, tx: Transaction, thing: Record[Any], gone: BaseGeometry, why: Reason | None = None
    ) -> list[Record[Any]]:
        """The thing itself if it goes on, the pieces that replace it, or nothing. What ends, ends for `why`,
        or for the reason of the act."""
        shape = thing.geom
        rest = shapely.difference(shape, gone, grid_size=GRID)
        if isinstance(shape, Polygon):
            if shape.intersection(gone).area <= SLIVER:
                return [thing]
            first = thing.was[0].geom if thing.was else shape
            piece = largest(rest)
            if not isinstance(thing, ONLY_WHOLE) and piece.area >= self.keeps * first.area:
                return [tx.reshape(thing, piece)]
        elif isinstance(shape, LineString) and not isinstance(thing, ONLY_WHOLE):
            lines = [line for line in shapely.get_parts(rest).tolist() if line.length >= self.shortest]
            if lines:
                tx.end(thing, why)
                return [the_same_along(tx, thing, line) for line in lines]
        tx.end(thing, why)
        return []

    # ---- What is built

    def harmed(self, world: World, tx: Transaction, harm: Harm | Falls, process: Process[Any]) -> None:
        if isinstance(harm, Harm) and harm.takes is not None:
            self.taken(world, tx, harm.takes, process)
        standing = tx.ask.standing(Building)
        if isinstance(harm, Harm):
            cells = tx.ask.ground(Ground).cells_at([house.geom.centroid.coords[0] for house in standing])
            chances: Mapping[int, float] = {
                house.id: chance for house, chance in zip(standing, harm.force[cells].tolist(), strict=True)
            }
        else:
            chances = harm.chances
        struck = harm.struck
        known = {material.name: material for material in self.materials}
        fell: list[Building] = []
        for house in standing:
            chance = chances.get(house.id, 0)
            if struck is not None and chance > 0:
                material = known.get(house.material)
                chance *= 1.0 if material and material.has(struck.always) else struck.others
            if world.rng(house, str(process)).random() < chance:
                if struck is not None:
                    tx.change(house).gave_way = struck.always
                tx.end(house)
                fell.append(house)
        fall_with_their_houses(tx)
        if struck is not None and struck.scar > 0 and fell:
            self.scar(tx, fell, struck, process)

    def scar(self, tx: Transaction, fell: list[Building], struck: Struck, process: Process[Any]) -> None:
        """The ground where houses fell, round their plots, shows it for some years. A compound is left out:
        its stone walls and its open yard stand (the old `damage`)."""
        ask = tx.ask
        plots = [ask.find(Record, house.plot).geom for house in fell]
        area = shapely.union_all(plots).buffer(self.scar_round).buffer(-self.scar_edge)
        compounds = [one.geom for one in ask.near(Compound, area, 0)]
        if compounds:
            area = shapely.difference(area, shapely.union_all(compounds), grid_size=GRID)
        until = ask.year + round(struck.scar)
        for outline in shapely.get_parts(area).tolist():
            if isinstance(outline, Polygon) and outline.area > SLIVER:
                tx.add(Damage, title=process.because, geom=outline, end=until, why=Reason("scar.healed"))

    # ---- Who lives there

    def taken(self, world: World, tx: Transaction, takes: np.ndarray, process: Process[Any]) -> None:
        """Whoever has a home where a blow takes people is lost by its chance there: drowned, or gone and
        never back. The house stands empty, as after the plague (the old `depopulate` of a storm)."""
        there = [(one, plot) for one in tx.ask.standing(Household) if (plot := home_of(tx.ask, one))]
        if not there:
            return
        cells = tx.ask.ground(Ground).cells_at([plot.geom.centroid.coords[0] for _, plot in there])
        for (one, _), chance in zip(there, takes[cells].tolist(), strict=True):
            if chance > 0 and world.rng(one, f"{process}: taken").random() < chance:
                leave(tx, one)

    def struck(self, world: World, tx: Transaction, toll: Toll, shock: Shock, outlook: Outlook) -> None:
        """Whoever has no home is hit as often as the average."""
        there = tx.ask.standing(Household)
        homes = [home_of(tx.ask, one) for one in there]
        housed = [plot for plot in homes if plot]
        places = Places(
            [plot.geom.centroid.coords[0] for plot in housed],
            [plot.frame.at(0.5, 0) for plot in housed],
            [plot.road for plot in housed],
        )
        scores = np.maximum(outlook.score(shock.weights, places).total + shock.evenly, 0)
        even = not len(scores) or scores.mean() == 0
        exposed = iter((np.ones(len(scores)) if even else scores / scores.mean()).tolist())
        for one, plot in zip(there, homes, strict=True):
            chance = toll.share * (next(exposed) if plot else 1)
            if world.rng(one, str(shock)).random() < chance:
                leave(tx, one)

    def came(self, world: World, tx: Transaction, newcomers: Newcomers) -> None:
        cohorts = [actor for actor in tx.ask.standing(Actor) if isinstance(actor.sort, Households)]
        if len(cohorts) != 1:
            raise ValueError(f"{len(cohorts)} peoples live here, and newcomers must know which they join")
        come_to_work(world, tx, cohorts[0], newcomers.count)


IN_A_TOWN = InATown()
"""The rules with the numbers they have if nothing else is said."""


def the_same_along(tx: Transaction, thing: Record[Any], line: LineString) -> Record[Any]:
    """Another in place of one that has ended, with all that it was, along what is left of its line."""
    kept: dict[str, Any] = {
        one.name: copy(getattr(thing, one.name)) for one in fields(thing) if one.name not in NOT_BY_HAND
    }
    return tx.replace([thing], type(thing), geom=line, **kept)
