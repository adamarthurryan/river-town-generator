"""Walks, the nearest street and the traffic, on a small valley with cells of 10 m.

Its stream runs from west to east, 22 to 48 m south of the north edge. The ford is 229 m from the west edge.
"""

import numpy as np
import pytest
from shapely import box

from tests.model.small_world import (
    act,
    add_plot,
    found_centre,
    land,
    make_street,
    new_world,
    put_heart,
    settle,
)
from townkit.common import walking
from townkit.common.centres import FAITH, HEART, POWER, TRADE
from townkit.common.fields import fields_of_every_town
from townkit.common.kinds import Heart, Market, Vacancy
from townkit.common.walking import NO_STREET, ON_FOOT, Errand, Traffic, Walking, centres_of, streets
from townkit.ground.features import Crossing
from townkit.ground.ground import Ground
from townkit.ground.maps import Cells, Numbers, Place
from townkit.ground.raster import Ways
from townkit.kernel.world import World
from townkit.model.fields import Fields
from townkit.model.outlook import Outlook

GROUND = land().ground
WEST: Place = (55, 155)
EAST: Place = (355, 155)
TO_HEART = ON_FOOT.ways_to(HEART)


def walk(world: World, place: Place, walking: Walking = ON_FOOT) -> float:
    """Metres of street from a place to the heart, as things are now."""
    return world.ask.view(walking.ways_to(HEART), now=True).distance[GROUND.cell_at(place)].item()


def traffic(world: World) -> Traffic:
    return world.ask.view(ON_FOOT.traffic, now=True)


# ---- Walks


def test_a_street_shortens_a_walk() -> None:
    world = new_world()
    put_heart(world, EAST)
    over_fields = walk(world, WEST)
    # Level ground costs 4 + 5 for each metre, and more on a slope or where it is rough.
    assert over_fields > 9 * 300 * 0.9
    make_street(world, WEST, EAST)
    assert walk(world, WEST) == pytest.approx(300)
    assert walk(world, WEST, Walking(off_street=50)) == pytest.approx(300)


def test_who_wades_through_a_ford_waits_there() -> None:
    [ford] = GROUND.features_of(Crossing)
    world = new_world()
    put_heart(world, (225, 155))
    make_street(world, (225, 5), (225, 155))
    # Three cells of water lie under the street, and the wait is spread over the 26 m of the ford.
    assert walk(world, (225, 5)) == pytest.approx(150 + 30 * ford.wait / ford.width)
    assert walk(world, (225, 55)) == pytest.approx(100)


def test_a_plot_is_no_hindrance_and_leaves_the_walks_as_they_are() -> None:
    world = new_world()
    put_heart(world, EAST)
    before = world.ask.view(TO_HEART, now=True)
    settle(world, (200, 155), (200, 165))
    assert world.ask.view(TO_HEART, now=True) is before


def test_the_walk_ends_at_the_nearest_of_two_centres_and_at_its_edge() -> None:
    world = new_world()
    make_street(world, (5, 155), (415, 155))
    found_centre(world, (60, 155), FAITH, POWER)
    found_centre(world, (360, 155), FAITH)
    to_faith = world.ask.view(ON_FOOT.ways_to(FAITH), now=True)
    to_power = world.ask.view(ON_FOOT.ways_to(POWER), now=True)
    place = GROUND.cell_at((255, 155))
    # The yards reach from 50 to 70 and from 350 to 370. Cells have their middles at 65 and 355.
    assert to_faith.distance[place] == pytest.approx(100)
    assert to_power.distance[place] == pytest.approx(190)
    assert world.ask.view(centres_of(FAITH)).tolist() == [[60, 155], [360, 155]]


def test_a_market_is_a_centre_only_if_it_is_said_to_be_one() -> None:
    world = new_world()
    with act(world) as tx:
        tx.add(Market, geom=box(100, 100, 120, 120), title="Closed")
        tx.add(Market, geom=box(200, 100, 220, 120), title="Open", centre_of=(TRADE,))
    assert world.ask.view(centres_of(TRADE)).tolist() == [[210, 110]]
    with act(world) as tx:
        tx.end(world.ask.standing(Market)[1])
    assert len(world.ask.view(centres_of(TRADE))) == 0


def test_without_a_centre_there_is_no_way() -> None:
    world = new_world()
    make_street(world, WEST, EAST)
    found_centre(world, (200, 200), FAITH)
    assert np.isinf(world.ask.view(ON_FOOT.ways_to(TRADE), now=True).distance).all()


def test_the_heart_moves_when_another_replaces_it() -> None:
    world = new_world()
    put_heart(world, WEST)
    [old] = world.ask.standing(Heart)
    world.advance()
    with act(world) as tx:
        tx.replace([old], Heart, geom=box(350, 150, 360, 160).centroid)
    assert world.ask.view(centres_of(HEART)).tolist() == [[355, 155]]


# ---- The nearest street


def test_the_nearest_street_and_the_walk_from_there() -> None:
    world = new_world()
    put_heart(world, EAST)
    high = make_street(world, WEST, EAST)
    back = make_street(world, (55, 255), (155, 255))
    found = world.ask.view(streets, now=True)
    beside = GROUND.cell_at((105, 195))
    assert found.ids[GROUND.cell_at((105, 155))] == high.id
    assert found.ids[GROUND.cell_at((105, 255))] == back.id
    assert found.ids[beside] == NO_STREET
    assert found.distance[beside] == 40
    nearest = world.ask.view(TO_HEART, now=True).distance[found.nearest]
    assert nearest[beside] == pytest.approx(250)


def test_where_there_is_no_street_each_cell_is_its_own_nearest() -> None:
    world = new_world()
    put_heart(world, EAST)
    found = world.ask.view(streets, now=True)
    assert np.isinf(found.distance).all()
    assert (found.ids == NO_STREET).all()
    ways = world.ask.view(TO_HEART, now=True)
    assert np.array_equal(ways.distance[found.nearest], ways.distance)


# ---- Traffic


def test_traffic_adds_up_on_the_way_to_the_heart() -> None:
    world = new_world()
    high = make_street(world, WEST, EAST, through=2.5)
    side = make_street(world, (155, 165), (155, 275))
    put_heart(world, EAST)
    # The front of a plot is its north side, 5 m from its middle.
    settle(world, (155, 285), (155, 280), (155, 275), (75, 160))
    with act(world) as tx:
        add_plot(tx, (155, 275), empty=[Vacancy(990, None)])
    found = traffic(world)
    assert found.walkers[GROUND.cell_at(EAST)] == 4
    assert found.walkers[GROUND.cell_at((105, 155))] == 1
    assert found.flow == {high.id: pytest.approx(0.22 * 4 + 2.5), side.id: pytest.approx(0.22 * 3)}


def test_without_a_heart_only_travellers_pass() -> None:
    world = new_world()
    street = make_street(world, WEST, EAST, through=2.5)
    settle(world, (155, 160))
    assert traffic(world).flow == {street.id: 2.5}
    assert not traffic(world).walkers.any()


# ---- Errands to each kind of centre

ERRANDS = Walking(errands=(Errand(to=HEART), Errand(to=TRADE, often=0.5), Errand(to=FAITH, often=0.25)))
"""Every day to the heart, every second day to the market, and every fourth to church."""


def town_of_three_centres() -> tuple[World, int, int]:
    """A high street with the heart at its east end and a church at its west end, and a side street from it
    to the south with a market at its end. Four homes face the high street in its middle."""
    world = new_world()
    high = make_street(world, WEST, EAST)
    side = make_street(world, (205, 155), (205, 275))
    put_heart(world, EAST)
    found_centre(world, (45, 155), FAITH)
    found_centre(world, (205, 285), TRADE)
    settle(world, (155, 160), (165, 160), (245, 160), (255, 160))
    return world, high.id, side.id


def test_households_walk_to_the_nearest_of_each_kind_as_often_as_they_go() -> None:
    world, high, side = town_of_three_centres()
    found = world.ask.view(ERRANDS.traffic, now=True)
    # The fronts are 5 m north of the middles, on the high street.
    assert found.walkers[GROUND.cell_at((300, 155))] == pytest.approx(4)
    assert found.walkers[GROUND.cell_at((205, 220))] == pytest.approx(4 * 0.5)
    assert found.walkers[GROUND.cell_at((100, 155))] == pytest.approx(4 * 0.25)
    # Between the homes: two to the heart, two to the market, and two from the east to church.
    between = 2 * 1 + 2 * 0.5 + 2 * 0.25
    assert found.walkers[GROUND.cell_at((185, 155))] == pytest.approx(between)
    # Most of the high street lies between the homes.
    assert found.flow[high] == pytest.approx(0.22 * between)
    assert found.flow[side] == pytest.approx(0.22 * 4 * 0.5)


def test_the_heart_alone_is_as_before() -> None:
    world, high, side = town_of_three_centres()
    found = traffic(world)
    assert found.walkers[GROUND.cell_at((205, 220))] == 0
    assert found.flow[side] == 0
    assert found.walkers[GROUND.cell_at((185, 155))] == 2
    assert found.flow[high] == pytest.approx(0.22 * 2)


def counting_ways(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """How many maps of ways are worked out, from now on."""
    calls: list[int] = []
    worked_out = walking.ways_from

    def counted(cost: Numbers, starts: Cells, cell: float) -> Ways:
        calls.append(1)
        return worked_out(cost, starts, cell)

    monkeypatch.setattr(walking, "ways_from", counted)
    return calls


def test_an_errand_to_a_kind_that_does_not_stand_costs_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    world = new_world()
    street = make_street(world, WEST, EAST)
    put_heart(world, EAST)
    settle(world, (155, 160))
    calls = counting_ways(monkeypatch)
    found = world.ask.view(ERRANDS.traffic, now=True)
    assert len(calls) == 1
    assert found.flow[street.id] == traffic(world).flow[street.id]


def test_a_home_that_cannot_reach_a_centre_does_not_go() -> None:
    world = new_world()
    put_heart(world, EAST)
    settle(world, (155, 160))
    # Nobody may leave the streets here, and no street leads to the market.
    found_centre(world, (55, 255), TRADE)
    with_wall = Walking(errands=ERRANDS.errands, off_street=np.inf)
    found = world.ask.view(with_wall.traffic, now=True)
    assert found.walkers[GROUND.cell_at((55, 255))] == 0


def test_two_errands_to_one_kind_are_refused() -> None:
    with pytest.raises(ValueError, match="two errands to 'centre.trade'"):
        Walking(errands=(Errand(to=TRADE), Errand(to=TRADE, often=2)))


# ---- Once in a turn


def test_a_street_made_this_turn_shortens_walks_from_the_next_one() -> None:
    world = new_world()
    put_heart(world, EAST)
    fields = Fields(fields_of_every_town())
    outlook = Outlook(world, fields, also=(TO_HEART, ON_FOOT.traffic))
    before = outlook.map_of("walk.heart")
    street = make_street(world, WEST, EAST)
    assert np.array_equal(outlook.map_of("walk.heart"), before)
    assert outlook.view(TO_HEART).distance[GROUND.cell_at(WEST)] > 2000
    assert street.id not in outlook.view(ON_FOOT.traffic).flow
    world.advance()
    after = Outlook(world, fields, also=(TO_HEART, ON_FOOT.traffic))
    assert (after.map_of("walk.heart") <= before).all()
    assert after.view(TO_HEART).distance[GROUND.cell_at(WEST)] == pytest.approx(300)
    assert street.id in after.view(ON_FOOT.traffic).flow


@pytest.mark.parametrize("overlay", [streets, ON_FOOT.cost, TO_HEART, ON_FOOT.traffic])
def test_nobody_asks_for_a_walk_anew_by_mistake(overlay: object) -> None:
    with pytest.raises(ValueError, match="is an overlay, which is worked out once in a turn and held"):
        new_world().ask.view(overlay)  # pyright: ignore[reportArgumentType]


def test_when_the_ground_moves_the_ways_do_too() -> None:
    world = new_world()
    put_heart(world, EAST)
    before = walk(world, WEST)
    with act(world) as tx:
        tx.move_ground(world.ask.ground(Ground).sink(box(200, 60, 220, 299), depth=1))
    assert walk(world, WEST) > before
