"""The fields of every town, held against what can be seen on a small valley."""

import math
from dataclasses import replace

import numpy as np
import pytest
import shapely

from tests.model.small_world import act, add_plot, found_centre, make_street, new_world, put_heart, settle
from townkit.common.centres import COMMON_CENTRES, FAITH, HEART, TRADE, CentreKind
from townkit.common.fields import FlowBelow, Near, NearLanding, Water, fields_of_every_town
from townkit.common.find_heart import FindHeart
from townkit.common.kinds import Vacancy
from townkit.common.walking import NEW_STREET
from townkit.ground.features import Flow, Landing
from townkit.ground.field import Places, Sight
from townkit.ground.ground import Ground
from townkit.kernel.capabilities import Contract, check_contracts
from townkit.kernel.clock import Clock
from townkit.kernel.world import World
from townkit.model.fields import Fields, Weights
from townkit.model.outlook import Outlook

FIELDS = Fields(fields_of_every_town())


def read(name: str, places: Places, world: World | None = None) -> list[float]:
    return Outlook(world or new_world(), FIELDS).read(name, places).tolist()


def test_a_measure_names_its_centre() -> None:
    told = {field.name: field.measures for field in FIELDS}
    assert told["walk.heart"] == "Length of walk to the middle of the town"
    assert told["near.trade"] == "Nearness on foot to a place to trade"
    assert FlowBelow(centre=TRADE).measures.startswith("How far downstream of a place to trade")


def test_a_gentle_slope_costs_nothing() -> None:
    # The land rises by a tenth, and is level by the stream.
    assert read("steepness", Places([(200, 200), (200, 5)])) == pytest.approx([0.04, 0])


def test_flood_counts_the_front_and_the_middle() -> None:
    wet = (200, 55)
    dry = (200, 200)
    assert read("flood", Places([wet, dry, dry], fronts=[wet, wet, dry])) == [2, 1, 0]


def test_a_point_that_floods_is_its_own_front_and_middle() -> None:
    assert read("flood", Places([(200, 55), (200, 200)])) == [2, 0]
    # So the heart weighs the field that homes weigh, and its old weight of wet ground is halved.
    assert FindHeart(because="Here").weights.numbers["flood"] == pytest.approx(-2.2 / 2)


def test_water_is_near_at_the_bank_and_fades() -> None:
    bank, further = read("water", Places([(200, 55), (200, 95)]))
    assert bank == pytest.approx(math.exp(-10 / 40))
    assert further == pytest.approx(math.exp(-50 / 40))


def test_a_flow_too_narrow_for_the_map_of_water_is_water_too() -> None:
    # A channel on dry ground: no open water, only a flow that runs off the map to the east.
    ground = new_world().ask.ground(Ground)
    channel = Flow(shapely.LineString([(100, 250), (600, 250)]))
    dry = replace(
        ground,
        water=np.zeros_like(ground.water),
        water_outline=shapely.MultiPolygon(),
        features=(channel,),
    )
    field = Water()
    sight = Sight(field, dry, Outlook(World(dry, Clock(first=1000, last=1100, step=10), seed=1), FIELDS))
    near = field.at(sight, Places([(200, 250), (200, 290), (50, 250), (200, 50)]))
    assert near.tolist() == pytest.approx(
        [1, math.exp(-40 / 40), math.exp(-50 / 40), math.exp(-200 / 40)], rel=1e-6
    )


def test_flow_below_runs_from_the_centre_and_is_cut_off() -> None:
    # The stream runs to the east. The centre is taken to be in the middle of its cell, at 215.
    world = new_world()
    put_heart(world, (210, 150))
    places = Places([(215, 200), (315, 100), (419, 100), (5, 100)])
    assert read("flow.below", places, world) == pytest.approx([0, 0.5, 1, -1])


def test_what_is_below_one_centre_and_above_another_is_not_below() -> None:
    world = new_world()
    found_centre(world, (105, 150), FAITH)
    found_centre(world, (305, 150), FAITH)
    outlook = Outlook(world, Fields([FlowBelow(centre=FAITH)]))
    found = outlook.read("flow.below", Places([(205, 100), (405, 100)]))
    assert found == pytest.approx([-0.5, 0.5])


# ---- The walk, and the street in front


def by_the_street() -> World:
    """A street from west to east with the heart on it, at its middle."""
    world = new_world()
    make_street(world, (5, 155), (415, 155))
    put_heart(world, (205, 155))
    return world


ALONG = Places([(205, 175), (285, 175), (365, 175)], fronts=[(205, 155), (285, 155), (365, 155)])


def test_near_fades_with_the_walk_and_walk_grows_with_it() -> None:
    world = by_the_street()
    assert read("near.heart", ALONG, world) == pytest.approx([1, math.exp(-1), math.exp(-2)])
    assert read("walk.heart", ALONG, world) == pytest.approx([0, 80 / 4800, 160 / 4800])


def test_in_a_bigger_town_the_same_walk_seems_shorter() -> None:
    world = by_the_street()
    settle(world, *((20 + 12 * number, 250) for number in range(16)))
    assert read("near.heart", ALONG, world)[1] == pytest.approx(math.exp(-80 / (80 + 6 * 4)))


def test_without_a_centre_of_a_kind_nobody_is_near_one() -> None:
    world = by_the_street()
    for name in ("near.trade", "walk.trade"):
        assert read(name, ALONG, world) == [0, 0, 0]
    for name in ("near.heart", "walk.heart", "flow.below"):
        assert read(name, ALONG) == [0, 0, 0]


def test_the_name_of_a_field_follows_from_its_centre_unless_it_has_one() -> None:
    names = [field.name for field in FIELDS]
    assert {"near.heart", "walk.heart", "near.trade", "walk.water"} <= set(names)
    pool = CentreKind("centre.pool", "a pool to draw from")
    assert Near(centre=pool).name == "near.pool"
    assert Near(centre=pool, name="pool.far", reach=260, growth=0).name == "pool.far"
    assert "near.pool" in [field.name for field in fields_of_every_town(centres=(*COMMON_CENTRES, pool))]


@pytest.mark.parametrize("name", ["trade", "centre.", "feature.trade"])
def test_a_kind_of_centre_is_named_as_one(name: str) -> None:
    with pytest.raises(ValueError, match="a kind of centre has a name such as 'centre.trade', not"):
        CentreKind(name, "planted")


def test_to_be_near_what_nothing_can_make_is_refused() -> None:
    needs = FIELDS.contracts(Weights("the household", {"near.trade": 4.0, "near.heart": 1.0}))
    crossroads = Contract("the project 'first centre'", provides=[HEART])
    check_contracts([crossroads, Contract("the project 'market place'", provides=[TRADE]), *needs])
    with pytest.raises(LookupError) as refusal:
        check_contracts([crossroads, *needs])
    assert str(refusal.value) == (
        "the field 'near.trade', for the household needs 'centre.trade' (a place to trade), which no part "
        "here provides. The nearest by name is 'centre.heart' (the middle of the town).\n"
        "Provided: 'centre.heart' by the project 'first centre'."
    )


def test_traffic_is_that_of_the_street_in_front() -> None:
    world = by_the_street()
    quiet = make_street(world, (85, 165), (85, 295))
    busy = make_street(world, (325, 165), (325, 295), through=9)
    corner = (325, 165)
    fronts = [(85, 250), (325, 250), corner, corner]
    said = Places(fronts, facing=[quiet.id, busy.id, quiet.id, 999])
    log = np.log1p
    # A street that people do not know of yet is taken to be a quiet one.
    assert read("traffic", said, world) == pytest.approx([0, log(9), 0, log(1)])
    assert read("traffic", Places(fronts), world) == pytest.approx([0, log(9), log(9), log(9)])
    # A street that is not there yet has nobody on it.
    assert read("traffic", Places(fronts, facing=[NEW_STREET] * 4), world) == [0, 0, 0, 0]


def test_without_a_street_nobody_passes() -> None:
    assert read("traffic", ALONG) == [0, 0, 0]


# ---- Of who lives there


def test_neighbours_are_counted_up_to_three() -> None:
    world = new_world()
    places = Places([(200, 150), (200, 200), (400, 280)])
    assert read("neighbours", places, world) == [0, 0, 0]
    settle(world, (200, 125), (200, 175), (190, 150), (210, 150))
    assert read("neighbours", places, world) == [3, 1, 0]


@pytest.mark.parametrize("name", ["neighbours", "density"])
def test_whoever_comes_next_sees_who_came_this_turn(name: str) -> None:
    """Or all who come in one turn would crowd into one spot, and not see it fill."""
    world = new_world()
    outlook = Outlook(world, FIELDS)
    beside = Places([(200, 170)])
    assert outlook.read(name, beside).item() == 0
    settle(world, (200, 150))
    assert outlook.read(name, beside).item() > 0


def test_density_counts_homes_and_not_empty_plots() -> None:
    world = new_world()
    settle(world, (200, 150), (250, 150))
    with act(world) as tx:
        add_plot(tx, (220, 150), empty=[Vacancy(990, None)])
    assert read("density", Places([(200, 150), (340, 150), (400, 280)]), world) == [2 / 50, 1 / 50, 0]


def test_each_field_stays_where_it_says_it_runs() -> None:
    world = by_the_street()
    make_street(world, (85, 165), (85, 295), through=20)
    found_centre(world, (300, 250), *COMMON_CENTRES)
    settle(world, *((150 + 12 * column, 120 + 12 * row) for column in range(8) for row in range(5)))
    outlook = Outlook(world, FIELDS)
    for field in FIELDS:
        if field.name.startswith("walk."):
            continue  # Far from any street a walk is longer than it is as a rule.
        if field.name == "landing":
            continue  # The valley has no landing.
        found = outlook.map_of(field.name)
        least, most = field.runs
        assert least <= found.min()
        assert found.max() <= most
        assert np.ptp(found) > 0


def test_the_landing_is_near_in_a_straight_line_and_fades() -> None:
    ground = new_world().ask.ground(Ground)
    edge = shapely.get_coordinates(ground.water_outline.boundary)[3]
    landing = Landing(place=(float(edge[0]), float(edge[1])), inland=(0.0, 1.0))
    with_landing = replace(ground, features=(*ground.features, landing))
    field = NearLanding()
    # It reads the landing in use, which is that of the world's ground while no quay is built.
    world = World(with_landing, Clock(first=1000, last=1100, step=10), seed=1)
    sight = Sight(field, with_landing, Outlook(world, FIELDS, also=field.reads))
    near = field.at(sight, Places([landing.place, (landing.place[0] + 90, landing.place[1])]))
    assert near.tolist() == pytest.approx([1, math.exp(-1)])
    without = Sight(field, ground, Outlook(new_world(), FIELDS, also=field.reads))
    assert field.at(without, Places([landing.place])).tolist() == [0]
