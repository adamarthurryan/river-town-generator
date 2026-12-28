"""What tests of the first roads share: travellers of no people in particular, and a run that has begun."""

from collections.abc import Sequence

from tests.ground.hand_made_sites import SMALL, valley
from townkit.common.beginning import begin
from townkit.common.comers import Comers
from townkit.common.consequences import InATown
from townkit.common.fields import fields_of_every_town
from townkit.common.find_heart import FindHeart
from townkit.common.kinds import Road
from townkit.common.wear_road import Wayfarers, WearRoad
from townkit.ground.site import Land, WayIn
from townkit.kernel.clock import Clock
from townkit.kernel.world import World
from townkit.model.actors import ActorSort, ActorSorts
from townkit.model.fields import Fields
from townkit.model.times import Context, Dated, Era, Route
from townkit.model.turn import Run

NEARBY = ("Ash", "Birch", "Cedar", "Elder", "Fir", "Hazel")

TRAVELLERS = Wayfarers(
    name="travellers",
    title="travellers",
    nearby=NEARBY,
    way=WearRoad(because="Worn by those who go between {one} and {other}"),
    halt=FindHeart(because="Where the ways meet"),
)

QUIET = Context(name="quiet times")

TRADE = Dated(
    name="trade",
    meaning="how much trade there is",
    before=0.0,
    eras=(Era(title="Trade", start=1050, to=2.0),),
)
"""None until 1050, and twice the usual from then on."""

STEADY = Dated(name="trade", meaning="how much trade there is")


def on_a_route(*routes: Route, trade: Dated = TRADE) -> Context:
    return Context(name="planted times", conditions=(trade,), routes=routes)


NORTH = WayIn((165, 5), "land")
WEST = WayIn((5, 155), "land")
EAST = WayIn((415, 145), "land")
SOUTH = WayIn((205, 295), "land")


def small_land(*ways: WayIn) -> Land:
    """The valley, whose only crossing is a ford at (229, 35). One can come from the ways that are given, or
    from all four sides."""
    made = valley().make(seed=1, size=SMALL)
    return Land(made.ground, made.start, ways or (NORTH, WEST, EAST, SOUTH))


def run_on(land: Land, context: Context = QUIET, also: Sequence[ActorSort] = (), seed: int = 1) -> Run:
    return Run(
        World(land.ground, Clock(first=1000, last=1100, step=10), seed),
        context=context,
        sorts=ActorSorts("the test", [TRAVELLERS, *also]),
        fields=Fields(fields_of_every_town()),
        consequences=InATown(),
    )


def begun(context: Context = QUIET, land: Land | None = None, seed: int = 1) -> Run:
    land = land or small_land()
    run = run_on(land, context, seed=seed)
    begin(run, land)
    return run


def comers_of(run: Run) -> list[Comers]:
    return list(run.world.ask.standing(Comers))


def lines_of(run: Run) -> list[str]:
    return [road.geom.wkt for road in run.world.ask.standing(Road)]
