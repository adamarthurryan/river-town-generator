"""What a household builds beside its house years after: a workshop in the yard, a room over the lane."""

from collections.abc import Mapping

from tests.common.river_people import STRIPS, TIMBER
from tests.model.small_world import act, crossroads
from tests.model.stand_ins import arrive, eyes_of, founded, respond
from townkit.common.build_house import BuildHouse, FrontHouse
from townkit.common.consequences import IN_A_TOWN, built
from townkit.common.households import Craft, Households, house_on, outbuildings_on
from townkit.common.kinds import Building, GradeChange, Plot, Road
from townkit.common.outbuildings import FillYard, NowAndThen, SpanLane, WorkYard
from townkit.common.take_plot import TakePlot
from townkit.common.wear import Wear
from townkit.ground.process import Falls
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts
from townkit.model.causes import Eyes

YARD = FillYard(material=TIMBER, because="The yard is built over", often=1000.0, after=0.0, full=1.0)
SPAN = SpanLane(condition="cover", because="Built over the lane", full=1.0)


def people(yard: FillYard | None = None, span: SpanLane | None = None) -> Households:
    house = BuildHouse(
        because="Built again", form=FrontHouse(), materials=(TIMBER,), fill_yard=yard, span_lane=span
    )
    return Households(
        name="household",
        title="household",
        home=TakePlot(because="Room", form=STRIPS, house=house, needs={"walk.heart": -10.0}),
    )


def settled(sort: Households, count: int, craft: str | None = None) -> tuple[World, Actor, ActorSorts]:
    world = crossroads()
    cohort = founded(world, sort)
    arrive(world, cohort, count, craft)
    sorts = ActorSorts("a test", [sort])
    respond(world, sorts, {"cover": 0.0})
    return world, cohort, sorts


def beside(world: World) -> list[Building]:
    return [one for one in world.ask.standing(Building) if one.outbuilding]


def test_a_workshop_in_the_yard_behind_the_house_of_its_own_material() -> None:
    world, _, sorts = settled(people(YARD), 12)
    assert not beside(world)  # they built houses this turn, and no yard yet
    world.advance()
    respond(world, sorts, {"cover": 0.0})
    yards = beside(world)
    assert len(yards) == 12
    for one in yards:
        plot = world.ask.find(Plot, one.plot)
        house = house_on(world.ask, plot)
        assert house and plot.geom.contains(one.geom)
        assert one.geom.intersection(house.geom).area < 0.01
        assert (one.material, one.use, one.floors, one.spans) == ("timber", "workshop or store", 1, False)
        assert one.cause.key == "household.yard"
    world.advance()
    respond(world, sorts, {"cover": 0.0})
    assert len(beside(world)) == 12  # one yard is built over once


def test_not_before_the_plot_is_old_enough() -> None:
    late = FillYard(material=TIMBER, because="Built over", often=1000.0, after=15.0, full=1.0)
    world, _, sorts = settled(people(late), 6)
    world.advance()
    respond(world, sorts, {"cover": 0.0})
    assert not beside(world)
    world.advance()
    respond(world, sorts, {"cover": 0.0})
    assert len(beside(world)) == 6


def lack(world: World, cohort: Actor, sorts: ActorSorts, cause: NowAndThen, years: float) -> int:
    seen = eyes_of(world, sorts, {"cover": 0.0})
    return len(cause.look(Eyes(seen.ask, seen.outlook, years), cohort).members)


def test_the_chance_grows_with_the_years_and_the_same_houses_are_drawn_each_time() -> None:
    rare = FillYard(material=TIMBER, because="Built over", often=1.0, after=0.0, full=3000.0)
    world, cohort, sorts = settled(people(rare), 30)
    world.advance()
    cause = NowAndThen(project=rare)
    short, long = lack(world, cohort, sorts, cause, 0.5), lack(world, cohort, sorts, cause, 1000.0)
    assert short < 15 < long == 30
    assert lack(world, cohort, sorts, cause, 0.5) == short


def test_what_is_part_of_a_house_falls_with_it_and_wear_does_not_see_it() -> None:
    world, _, sorts = settled(people(YARD), 3)
    world.advance()
    respond(world, sorts, {"cover": 0.0})
    yard = beside(world)[0]
    assert yard.id not in {piece.id for piece in world.ask.view(built)}
    house = house_on(world.ask, world.ask.find(Plot, yard.plot))
    assert house
    with act(world) as tx:
        IN_A_TOWN.harmed(world, tx, Falls({house.id: 1.0}), Wear(materials=(TIMBER,)))
    assert not outbuildings_on(world.ask, world.ask.find(Plot, yard.plot))
    assert world.ask.find(Building, yard.id).end == world.year


def spans_with(conditions: Mapping[str, float], grade: int = 0) -> tuple[World, list[Building]]:
    world, _, sorts = settled(people(span=SPAN), 40)
    if grade:
        with act(world) as tx:
            for road in tx.ask.standing(Road):
                tx.change(road).grade = [GradeChange(world.year, grade)]
    world.advance()
    respond(world, sorts, conditions)
    return world, [one for one in beside(world) if one.spans]


def test_a_room_over_the_lane_reaches_the_house_across() -> None:
    world, rooms = spans_with({"cover": 1000.0})
    assert rooms
    for room in rooms:
        plot = world.ask.find(Plot, room.plot)
        assert world.ask.find(Road, plot.road).geom.intersects(room.geom)
        assert room.geom.distance(plot.geom) < 0.1
        assert (room.material, room.use, room.cause.key) == ("timber", "room over the lane", "household.span")
        across = [
            one
            for one in world.ask.standing(Plot)
            if one.id != plot.id and one.geom.distance(room.geom) < 0.3
        ]
        assert any(house_on(world.ask, one) for one in across)
    apart = [one.geom.distance(other.geom) for one in rooms for other in rooms if one is not other]
    assert min(apart, default=SPAN.room.apart) >= SPAN.room.apart


def test_no_room_over_a_wide_street_nor_while_the_times_do_not_have_it() -> None:
    assert not spans_with({"cover": 0.0})[1]
    assert not spans_with({"cover": 1000.0}, grade=2)[1]


# ---- What a craft builds in its yard with its house


FORGE = WorkYard(use="forge", material=TIMBER, because="The smith needs room to work")


def smiths(work_yard: WorkYard | None, yard: FillYard | None = None) -> Households:
    house = BuildHouse(
        because="Built again",
        form=FrontHouse(),
        materials=(TIMBER,),
        use="smithy",
        work_yard=work_yard,
        fill_yard=yard,
    )
    home = TakePlot(because="Room", form=STRIPS, house=house, needs={"walk.heart": -10.0})
    smith = Craft(name="smith", title="Smith", home=home, share=1.0)
    return Households(name="household", title="household", home=people().home, crafts=(smith,))


def test_a_craft_builds_its_work_yard_with_its_house() -> None:
    world, _, _ = settled(smiths(FORGE), 5, "smith")
    forges = beside(world)
    assert len(forges) == 5  # in the same act as the house
    for one in forges:
        plot = world.ask.find(Plot, one.plot)
        house = house_on(world.ask, plot)
        assert house and house.use == "smithy" and house.start == one.start
        assert plot.geom.contains(one.geom) and one.geom.intersection(house.geom).area < 0.01
        assert (one.use, one.material, one.floors, one.spans) == ("forge", "timber", 1, False)
        assert one.cause.key == "household.home.smith.yard"


def test_a_yard_built_with_the_house_is_not_built_over_again_and_falls_with_it() -> None:
    world, _, sorts = settled(smiths(FORGE, YARD), 3, "smith")
    world.advance()
    respond(world, sorts, {"cover": 0.0})
    assert [one.use for one in beside(world)] == ["forge"] * 3
    house = house_on(world.ask, world.ask.find(Plot, beside(world)[0].plot))
    assert house
    with act(world) as tx:
        IN_A_TOWN.harmed(world, tx, Falls({house.id: 1.0}), Wear(materials=(TIMBER,)))
    assert len(beside(world)) == 2


def test_without_a_work_yard_nothing_is_built_with_the_house() -> None:
    world, _, _ = settled(smiths(None), 4, "smith")
    assert not beside(world)
