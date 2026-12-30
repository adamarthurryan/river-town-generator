"""Land value, the lean of rich and poor, a plot that changes hands when its house is worn out, and the maps
of fields for the viewer."""

from collections.abc import Mapping
from typing import Any

import numpy as np
from shapely import Point, box

from tests.common.river_people import STRIPS, TIMBER
from tests.model.small_world import act, crossroads, make_street, settle
from tests.model.stand_ins import founded
from townkit.common.build_house import BuildHouse, FrontHouse
from townkit.common.change_hands import BOUGHT, SOLD
from townkit.common.charts import SIGNS, Charts, grid
from townkit.common.fields import fields_of_every_town
from townkit.common.frame import Frame
from townkit.common.households import WORN_OUT, Craft, Household, Households, home_of, house_on, move_in
from townkit.common.kinds import Building, Plot, Road
from townkit.common.land_value import MOST, LandValue, land_value_field
from townkit.common.take_plot import TakePlot
from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts
from townkit.model.causes import Eyes
from townkit.model.fields import Fields, Weights
from townkit.model.outlook import Outlook
from townkit.model.pursue import pursue
from townkit.model.wants import gather

ALONG = ((60, 160), (100, 160), (200, 160), (300, 160))
"""Homes along the busy street, south of it."""


def fields_with(value: LandValue) -> Fields:
    every_town = fields_of_every_town()
    return Fields([*every_town, land_value_field(value, every_town)])


def land_value(world: World, value: LandValue, *places: tuple[float, float]) -> np.ndarray:
    fields = fields_with(value).used_by(Weights("a test", {"land_value": 1.0}))
    return Outlook(world, fields).read("land_value", Places(list(places)))


# ---- Land value


def test_it_is_measured_against_the_homes() -> None:
    world = crossroads()
    settle(world, *ALONG)
    found = land_value(world, LandValue(needs={"centrality": 5.0, "traffic": 0.1}), *ALONG)
    assert abs(found.mean()) < 1e-9
    assert np.isclose(found.std(), 1.0)
    # Nearer the heart is dearer: 50, 50, 90 and 150 m from it.
    assert found[[1, 2]].min() > found[0] > found[3]


def test_a_hamlet_of_alike_plots_is_not_torn_apart_by_small_differences() -> None:
    world = crossroads()
    settle(world, *ALONG)
    small = land_value(world, LandValue(needs={"centrality": 0.1}), *ALONG)
    assert abs(small.mean()) < 1e-9
    assert small.std() < 0.5


def test_without_homes_it_is_measured_at_the_heart() -> None:
    world = crossroads()
    [here] = land_value(world, LandValue(needs={"centrality": 1.0}), (150, 150))
    assert abs(here) < 1e-9


def test_the_busy_street_is_dearer_than_the_quiet_lane() -> None:
    world = crossroads()
    settle(world, *ALONG)
    street, lane = land_value(world, LandValue(needs={"traffic": 1.0}), (210, 158), (158, 210))
    assert street > lane


def test_it_fades_away_from_the_streets_and_is_cut_off() -> None:
    world = crossroads()
    settle(world, *ALONG)
    near, far = land_value(world, LandValue(needs={"centrality": 1.0}), (300, 160), (300, 400))
    assert near > far
    assert far == -MOST


# ---- The lean of rich and poor

LEAN = {"near.heart": 1.0}
"""What the rich pay more for, here. Land value would do, but this is simpler to know."""


def home(lean: Mapping[str, float] = LEAN) -> TakePlot:
    return TakePlot(
        because="Room for one more house",
        form=STRIPS,
        house=BuildHouse(because="Built again on the same plot", form=FrontHouse(), materials=(TIMBER,)),
        needs={"traffic": 0.1, "taste": 0.0},
        lean=lean,
    )


def test_the_rich_add_the_lean_the_poor_take_it_off_and_the_middle_weigh_it_not_at_all() -> None:
    taking = home()
    assert taking.weights.numbers["near.heart"] == 0
    world = crossroads()
    cohort = founded(world, people())
    for means, weight in ((1.0, 1.0), (0.0, -1.0), (0.5, 0.0)):
        one = comes(world, cohort, means, f"one of means {means}")
        assert taking.weights_for(one).numbers == {**taking.weights.numbers, "near.heart": weight}
        assert list(taking.weights_for(one).numbers) == list(taking.weights.numbers)


def people(**given: Any) -> Households:  # noqa: ANN401
    return Households(name="household", title="household", home=home(), **given)


def eyes(world: World, sorts: ActorSorts) -> Eyes:
    fields = Fields(fields_of_every_town()).used_by(*sorts.weights())
    return Eyes(world.ask, Outlook(world, fields, also=sorts.reads()))


def respond(world: World, sorts: ActorSorts) -> None:
    seen = eyes(world, sorts)
    for want in gather(seen):
        if now := want.as_it_is(seen):
            pursue(world, seen, now)


def comes(world: World, cohort: Actor, means: float, name: str, craft: Craft | None = None) -> Household:
    with act(world) as tx:
        return tx.add(Household, name=name, belongs_to=[cohort.id], means=means, craft=craft)
    raise AssertionError("the act gave up")


def test_the_rich_live_nearer_what_they_lean_to_and_the_poor_further() -> None:
    world = crossroads()
    sort = people()
    sorts = ActorSorts("a test", [sort])
    cohort = founded(world, sort)
    poor = comes(world, cohort, 0.0, "poor")
    rich = comes(world, cohort, 1.0, "rich")
    respond(world, sorts)
    rich_at, poor_at = (home_of(world.ask, one) for one in (rich, poor))
    assert rich_at and poor_at
    heart = Point(150, 150)
    assert rich_at.geom.distance(heart) < 30 < 200 < poor_at.geom.distance(heart)


# ---- A plot changes hands


def lives_on(
    world: World, cohort: Actor, means: float, at: tuple[float, float], craft: Craft | None = None
) -> Plot:
    """A household that lives on a plot by the busy street, in a house."""
    [busy] = [road for road in world.ask.standing(Road) if road.through]
    with act(world) as tx:
        one = tx.add(Household, name="heirs", belongs_to=[cohort.id], means=means, craft=craft)
        x, y = at
        plot = tx.add(
            Plot,
            geom=box(x - 5, y, x + 5, y + 30),
            frame=Frame((x - 5, y), (x + 5, y), (x - 5, y + 30), (x + 5, y + 30)),
            road=busy.id,
        )
        move_in(tx, one, plot)
        tx.add(
            Building,
            geom=box(x - 4, y + 1, x + 4, y + 9),
            plot=plot.id,
            material="timber",
            use="house",
            floors=1,
        )
        return plot
    raise AssertionError("the act gave up")


def falls(world: World, plot: Plot, why: str = WORN_OUT) -> None:
    with world.act(by=Source(Mover.PROCESS, "time"), why=Reason(why)) as tx:
        house = house_on(tx.ask, plot)
        assert house
        tx.end(house)
    world.advance()


def test_heirs_who_are_outbid_leave_and_a_newcomer_builds() -> None:
    world = crossroads()
    sort = people(bidders=3, bids=0.0)
    cohort = founded(world, sort)
    plot = lives_on(world, cohort, 0.0, (160, 156))
    [heirs] = world.ask.standing(Household)
    falls(world, plot)
    respond(world, ActorSorts("a test", [sort]))
    assert heirs.end == world.year and heirs.why == Reason(SOLD)
    [newcomer] = world.ask.standing(Household)
    assert home_of(world.ask, newcomer) is plot
    assert newcomer.means > 0
    assert newcomer.cause.key == BOUGHT
    house = house_on(world.ask, plot)
    assert house and house.cause.key == BOUGHT


def test_rich_heirs_keep_a_place_that_suits_the_rich() -> None:
    world = crossroads()
    sort = people(bidders=3, bids=0.0)
    cohort = founded(world, sort)
    plot = lives_on(world, cohort, 1.0, (160, 156))
    [heirs] = world.ask.standing(Household)
    falls(world, plot)
    respond(world, ActorSorts("a test", [sort]))
    assert world.ask.standing(Household) == [heirs]
    house = house_on(world.ask, plot)
    assert house and house.cause.key == "household.house"


def test_a_house_that_fell_otherwise_is_built_again_by_who_lived_there() -> None:
    world = crossroads()
    sort = people(bidders=3, bids=0.0)
    cohort = founded(world, sort)
    plot = lives_on(world, cohort, 0.0, (160, 156))
    [heirs] = world.ask.standing(Household)
    falls(world, plot, "a lane went through")
    respond(world, ActorSorts("a test", [sort]))
    assert world.ask.standing(Household) == [heirs]
    assert house_on(world.ask, plot)


def test_without_bidders_the_heirs_build_again() -> None:
    world = crossroads()
    sort = people()
    cohort = founded(world, sort)
    plot = lives_on(world, cohort, 0.0, (160, 156))
    [heirs] = world.ask.standing(Household)
    falls(world, plot)
    respond(world, ActorSorts("a test", [sort]))
    assert world.ask.standing(Household) == [heirs]


def smiths(stays: float) -> tuple[Craft, Households]:
    craft = Craft(name="smith", title="Smith", home=home({}), stays=stays)
    return craft, people(crafts=(craft,), bidders=1, bids=0.0)


def test_a_craft_moves_when_a_free_place_suits_it_better_by_more_than_it_stays() -> None:
    for stays, moves in ((0.0, True), (100.0, False)):
        world = crossroads()
        make_street(world, (10, 450), (410, 450))
        craft, sort = smiths(stays)
        sorts = ActorSorts("a test", [sort])
        cohort = founded(world, sort)
        # Far out on a quiet street, where few pass: the busy one suits a smith better.
        [quiet] = [road for road in world.ask.standing(Road) if road.geom.coords[0][1] == 450]
        plot = lives_on(world, cohort, 0.5, (300, 456), craft)
        with act(world) as tx:
            tx.change(plot).road = quiet.id
        [smith] = world.ask.standing(Household)
        falls(world, plot)
        respond(world, sorts)
        if moves:
            assert home_of(world.ask, smith) is None
            [newcomer] = [one for one in world.ask.standing(Household) if one is not smith]
            assert home_of(world.ask, newcomer) is plot and newcomer.craft is None
            world.advance()
            respond(world, sorts)
            assert home_of(world.ask, smith) not in (None, plot)
        else:
            assert world.ask.standing(Household) == [smith]
            assert home_of(world.ask, smith) is plot


# ---- Maps for the viewer


def test_maps_are_drawn_on_the_first_turn_and_every_fifty_years() -> None:
    world = crossroads(step=10)
    settle(world, *ALONG)
    fields = fields_with(LandValue(needs={"centrality": 1.0}))
    charts = Charts(fields, {"land_value": "Land value"})
    while True:
        charts(world)
        if world.clock.now >= world.clock.last:
            break
        world.advance()
    drawn = charts.drawn["land_value"]
    assert [year for year, _ in drawn] == [1000, 1050, 1100]
    at = [[year, text] for year, text in drawn]
    row = {
        "kind": "map",
        "field": "land_value",
        "title": "Land value",
        "low": "Cheap land",
        "high": "Dear land",
    }
    assert charts.rows() == [{**row, "at": at}]
    ground = world.ask.ground(Ground)
    columns = len(range(2, ground.columns, 4))
    assert grid(ground) == {"cell": 4 * ground.cell, "nx": columns, "first": 2.5 * ground.cell}
    assert len(drawn[0][1]) == columns * len(range(2, ground.rows, 4))
    assert set(drawn[0][1]) <= set(SIGNS)
