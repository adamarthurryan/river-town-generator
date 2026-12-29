"""What becomes of a town when ground is lost, something falls, or people are struck."""

from dataclasses import replace
from typing import Any

import numpy as np
import pytest
from shapely import LineString, MultiPolygon, Point, box
from shapely.geometry.base import BaseGeometry

from tests.model.small_world import act, add_plot, found_centre, make_street, new_world
from tests.model.stand_ins import arrive, founded
from tests.model.toy_times import PEOPLE, PLAGUE, Earthquake, RestlessBank
from townkit.common.consequences import InATown, built, measures
from townkit.common.fields import fields_of_every_town
from townkit.common.households import Household, home_of, homes_agree, leave, move_in
from townkit.common.kinds import Bridge, Building, Compound, Heart, LostGround, NewGround, Plot, Road, Wall
from townkit.ground.features import Crossing
from townkit.ground.ground import Ground, GroundChange
from townkit.ground.process import Falls, Harm
from townkit.kernel.change import Check
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Record, Source
from townkit.kernel.world import World
from townkit.model.fields import Fields
from townkit.model.outlook import Outlook
from townkit.model.times import Measures, Newcomers, Toll
from townkit.model.works import Works, kept_ground_is_left_alone

STREAM = RestlessBank()
RULES = InATown()


def a_world(*checks: Check) -> World:
    return new_world(step=10, checks=[kept_ground_is_left_alone, *checks])


def by_nature(world: World) -> Any:  # noqa: ANN401
    return world.act(by=Source(Mover.PROCESS, STREAM.title), why=Reason(STREAM.name))


def a_home(world: World, household: Household, x: float, y: float) -> Plot:
    with act(world) as tx:
        plot = add_plot(tx, (x, y))
        move_in(tx, tx.ask.find(Household, household.id), plot)
        return plot
    raise AssertionError("the act gave up")


def lose(world: World, west: float, north: float, east: float, south: float) -> None:
    """The stream takes a box of the land."""
    with by_nature(world) as tx:
        change = world.ask.ground(Ground).sink(box(west, north, east, south), depth=2)
        RULES.ground_moved(world, tx, change, STREAM)


def standing(world: World, kind: type[Record[Any]]) -> list[BaseGeometry]:
    return [thing.geom for thing in world.ask.standing(kind)]


def a_house(world: World, plot: Plot, size: float = 3) -> Building:
    with act(world) as tx:
        outline = plot.geom.centroid.buffer(size, cap_style="square")
        return tx.add(Building, geom=outline, plot=plot.id, material="timber", use="house", floors=1)
    raise AssertionError("the act gave up")


def a_plot(world: World, x: float, y: float, road: int = 0) -> Plot:
    with act(world) as tx:
        return add_plot(tx, (x, y), road=road)
    raise AssertionError("the act gave up")


def test_the_ground_that_is_lost_is_told_of_and_nothing_stands_on_it() -> None:
    world = a_world()
    make_street(world, (10, 100), (410, 100))
    for x in range(20, 400, 20):
        a_house(world, a_plot(world, x, 108))
    world.advance()
    lose(world, 100, 60, 200, 130)
    [lost] = world.ask.ever(LostGround)
    assert (lost.start, lost.end, lost.title, lost.by.name) == (1000, 1010, STREAM.lost, "the stream")
    gone = box(95.5, 60, 204.5, 130)
    left = world.ask.near(Record, gone, 0)
    assert left == []


def test_a_street_goes_on_in_pieces_and_addresses_follow() -> None:
    world = a_world()
    street = make_street(world, (10, 100), (410, 100), through=20)
    west, east = a_plot(world, 30, 108, street.id), a_plot(world, 380, 108, street.id)
    world.advance()
    lose(world, 100, 90, 200, 110)
    first, second = world.ask.standing(Road)
    assert [(piece.geom.bounds[0], piece.geom.bounds[2]) for piece in (first, second)] == [
        (10, 95),
        (205, 410),
    ]
    assert first.replaces == second.replaces == [street.id]
    assert (street.end, first.through, second.through) == (1010, 20, 20)
    assert (west.road, east.road) == (first.id, second.id)


def test_if_all_of_a_street_is_gone_its_plots_face_the_nearest() -> None:
    world = a_world()
    street, other = make_street(world, (150, 100), (180, 100)), make_street(world, (10, 160), (410, 160))
    plot = a_plot(world, 165, 130, street.id)
    lose(world, 140, 90, 190, 110)
    assert (street.end, plot.end, plot.road) == (1000, None, other.id)


@pytest.mark.parametrize(("share", "left"), [(0.0, 1), (0.3, 1), (0.5, 0)])
def test_a_plot_goes_on_with_what_is_left_if_that_is_enough(share: float, left: int) -> None:
    world = a_world()
    plot = a_plot(world, 105, 205)
    lose(world, 60, 190, 95 + 10 * share, 220)
    assert len(world.ask.standing(Plot)) == left
    assert plot.geom.area == pytest.approx(100 * (1 - share if left else 1), abs=1)


def test_it_does_not_go_on_for_ever_with_a_little_less() -> None:
    world = a_world()
    plot = a_plot(world, 105, 205)
    for west in (97, 98, 99):
        world.advance()
        lose(world, west - 20, 190, west - 5, 220)
    assert plot.end is None
    world.advance()
    lose(world, 90, 190, 99, 220)
    assert plot.end == 1040


def test_a_house_falls_as_soon_as_it_is_touched_and_its_plot_may_stay() -> None:
    world = a_world()
    plot = a_plot(world, 105, 205)
    house = a_house(world, plot, size=4)
    lose(world, 60, 190, 97, 220)
    assert (house.end, plot.end) == (1000, None)


def test_a_house_goes_with_its_plot_though_nothing_reached_it() -> None:
    world = a_world()
    plot = a_plot(world, 105, 205)
    house = a_house(world, plot, size=0.5)
    lose(world, 60, 190, 99, 220)
    assert house.geom.bounds[0] == 104.5
    assert (house.end, plot.end) == (1000, 1000)


def test_who_lived_on_a_plot_that_is_gone_has_no_home() -> None:
    world = a_world(homes_agree)
    [household] = arrive(world, founded(world, PEOPLE), 1)
    plot = a_home(world, household, 105, 205)
    lose(world, 60, 190, 160, 220)
    assert (plot.end, household.end) == (1000, None)
    assert home_of(world.ask, household) is None


def test_a_bridge_falls_whole_and_a_wall_keeps_its_stretches() -> None:
    world = a_world()
    with act(world) as tx:
        tx.add(Bridge, geom=LineString([(200, 20), (200, 60)]), title="The bridge")
        tx.add(Wall, geom=LineString([(100, 100), (300, 100)]), title="The wall", material="stone")
        tx.add(Heart, geom=Point(200, 90))
    [wall] = world.ask.standing(Wall)
    lose(world, 190, 55, 220, 110)
    assert standing(world, Bridge) == standing(world, Heart) == []
    pieces = world.ask.standing(Wall)
    assert [(piece.title, piece.material, piece.replaces) for piece in pieces] == [
        ("The wall", "stone", [wall.id])
    ] * 2


def test_new_ground_is_told_of_and_ends_nothing() -> None:
    world = a_world()
    plot = a_plot(world, 105, 60)
    with by_nature(world) as tx:
        change = world.ask.ground(Ground).raise_(box(60, 40, 160, 56), to=0.5, wet=False)
        RULES.ground_moved(world, tx, change, STREAM)
    [new] = world.ask.standing(NewGround)
    assert (new.title, plot.end) == (STREAM.gained, None)
    assert new.geom.area == pytest.approx(change.gained.area)


def a_works(world: World) -> tuple[Works, Building]:
    yard = found_centre(world, (200, 200))
    with act(world) as tx:
        choir = tx.add(
            Building, geom=box(192, 192, 198, 198), plot=yard.id, material="stone", use="choir", floors=1
        )
        works = tx.add(
            Works, geom=box(180, 180, 220, 220), title="The church", parts=[yard.id, choir.id],
            project="build", aim="church", holder=0, worked_on=1000, kept_until=1050,
        )  # fmt: skip
        return works, choir
    raise AssertionError("the act gave up")


@pytest.mark.parametrize(("east", "stands"), [(170, True), (180, True), (205, False)])
def test_a_works_loses_ground_like_a_yard(east: float, stands: bool) -> None:
    world = a_world()
    works, choir = a_works(world)
    lose(world, 100, 150, east, 250)
    assert (works.end is None, works.finished) == (stands, False)
    assert (choir.end is None) == stands
    assert (len(world.ask.standing(Compound)) == 1) == stands


def test_a_street_in_a_works_is_known_by_its_pieces() -> None:
    world = a_world()
    works, _ = a_works(world)
    street = make_street(world, (100, 230), (300, 230))
    with act(world) as tx:
        tx.change(works).parts = [street.id]
    lose(world, 240, 220, 250, 240)
    assert works.parts == [piece.id for piece in world.ask.standing(Road)]
    assert len(works.parts) == 2


# ---- What falls


def test_a_harm_hits_by_its_force_and_each_house_draws_for_itself() -> None:
    def fallen(world: World, extra: int) -> set[int]:
        for x in range(20, 400, 20):
            for y in (100, 140, 180, 220, 260):
                a_house(world, a_plot(world, x, y))
        for x in range(extra):
            a_house(world, a_plot(world, 30 + 20 * x, 285))
        force = np.zeros(world.ask.ground(Ground).water.shape)
        force[:, :21] = 0.5
        with by_nature(world) as tx:
            RULES.harmed(world, tx, Harm(force), Earthquake())
        return {house.id for house in world.ask.ever(Building) if house.end}

    world = a_world()
    fell = fallen(world, 0)
    wests = [world.ask.find(Building, one).geom.centroid.x for one in fell]
    assert max(wests) < 210
    assert len(fell) == pytest.approx(25, abs=8)
    assert fallen(a_world(), 5) >= fell


def test_what_falls_leaves_its_plot_and_who_lives_there() -> None:
    world = a_world()
    plot = a_plot(world, 105, 205)
    house, other = a_house(world, plot), a_house(world, a_plot(world, 135, 205))
    with by_nature(world) as tx:
        RULES.harmed(world, tx, Falls({house.id: 1.0, 9999: 1.0}), Earthquake())
    assert (house.end, plot.end, other.end) == (1000, None, None)


def test_the_fabric_says_since_when_nobody_keeps_a_house_up() -> None:
    world = a_world()
    [household] = arrive(world, founded(world, PEOPLE), 1)
    a_house(world, a_home(world, household, 105, 205))
    assert [piece.left for piece in world.ask.view(built)] == [None]
    world.advance()
    with act(world) as tx:
        leave(tx, tx.ask.find(Household, household.id))
    assert [(piece.since, piece.left) for piece in world.ask.view(built)] == [(1000, 1010)]


# ---- Who is struck, and who comes


def struck(world: World, share: float, exposure: dict[str, float], evenly: float = 0.0) -> list[float]:
    """How far west each of those lived who are gone."""
    where = {
        one.id: plot.geom.centroid.x
        for one in world.ask.standing(Household)
        if (plot := home_of(world.ask, one))
    }
    shock = replace(PLAGUE, exposure=exposure, evenly=evenly)
    outlook = Outlook(world, Fields(fields_of_every_town()).used_by(shock.weights))
    with world.act(by=Source(Mover.TIMES, shock.title), why=Reason(shock.name)) as tx:
        RULES.struck(world, tx, Toll(share), shock, outlook)
    left = {one.id for one in world.ask.standing(Household)}
    return [west for one, west in where.items() if one not in left]


def crowded_in_the_west() -> World:
    world = a_world(homes_agree)
    cohort = founded(world, PEOPLE)
    places = [(x, y) for x in range(20, 130, 11) for y in range(100, 200, 11)]
    places += [(x, y) for x in range(180, 410, 45) for y in range(80, 290, 45)]
    for one, place in zip(arrive(world, cohort, len(places)), places, strict=True):
        a_home(world, one, *place)
    return world


def test_a_toll_hits_the_exposed_the_most_and_in_all_as_many_as_it_says() -> None:
    world = crowded_in_the_west()
    there = world.ask.view(measures).households
    even, crowded = struck(crowded_in_the_west(), 0.4, {}), struck(world, 0.4, {"density": 1.0})
    for wests in (even, crowded):
        assert len(wests) == pytest.approx(0.4 * there, abs=0.12 * there)
    assert sum(west > 150 for west in crowded) < sum(west > 150 for west in even) / 2
    assert world.ask.view(measures) == Measures(there - len(crowded))
    assert sum(not plot.is_lived_on for plot in world.ask.standing(Plot)) == len(crowded)


def test_what_every_home_counts_besides_its_fields_spreads_the_toll() -> None:
    crowded = struck(crowded_in_the_west(), 0.4, {"density": 1.0})
    spread = struck(crowded_in_the_west(), 0.4, {"density": 1.0}, evenly=2.0)
    assert sum(west > 150 for west in crowded) < sum(west > 150 for west in spread)
    assert sum(west < 150 for west in spread) > sum(west > 150 for west in spread)


def test_who_has_no_home_can_be_struck_too() -> None:
    world = a_world()
    arrive(world, founded(world, PEOPLE), 10)
    assert struck(world, 1.0, {"density": 1.0}) == []
    assert world.ask.standing(Household) == []


def test_newcomers_join_the_people_who_live_there() -> None:
    world = a_world()
    founded(world, PEOPLE)
    with world.act(by=Source(Mover.TIMES, "hunger"), why=Reason("hunger")) as tx:
        RULES.came(world, tx, Newcomers(4))
    assert [one.by.name for one in world.ask.standing(Household)] == ["hunger"] * 4
    founded(world, replace(PEOPLE, name="other"))
    with (
        pytest.raises(ValueError, match="2 peoples live here"),
        world.act(by=Source(Mover.TIMES, "hunger"), why=Reason("hunger")) as tx,
    ):
        RULES.came(world, tx, Newcomers(4))


def test_water_that_weakens_moves_no_ground_and_ends_nothing() -> None:
    """A process changes a feature of the ground: here the ford is worse to wade."""
    world = a_world()
    plot = a_plot(world, 230, 60)
    before = world.ask.ground(Ground)
    worse = tuple(replace(one, wait=500) if isinstance(one, Crossing) else one for one in before.features)
    with by_nature(world) as tx:
        change = GroundChange(before, replace(before, features=worse), MultiPolygon())
        RULES.ground_moved(world, tx, change, STREAM)
    assert [one.wait for one in world.ask.ground(Ground).features_of(Crossing)] == [500]
    assert (plot.end, world.ask.ever(LostGround), world.ask.ever(NewGround)) == (None, [], [])
