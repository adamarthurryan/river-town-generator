"""What houses are built of, and how high: one draw over what a household may choose from."""

import math

import numpy as np
import pytest

from tests.common.river_people import STRIPS, TIMBER
from tests.model.small_world import crossroads, land
from tests.model.stand_ins import arrive, founded, respond
from townkit.common.build_house import BuildHouse, FrontHouse
from townkit.common.households import Households
from townkit.common.kinds import Building
from townkit.common.materials import Material, chances, choose
from townkit.common.take_plot import TakePlot
from townkit.common.wear import Wear
from townkit.model.actors import ActorSorts

STONE = Material(name="stone", lasts=(140, 320), pull="stone", rich=4.0)
# The small valley is all of clay, and dry: there is none to cart on wet ground.
BRICK = Material(name="brick", rock="clay", carry=300, imported=0.06)
QUARRIED = Material(name="ashlar", rock="stone", imported=0.06)


def test_what_is_dug_is_had_by_the_haul_and_else_as_it_is_brought() -> None:
    ground = land().ground
    dry = (5.0, 65.0)
    assert TIMBER.supply(ground, dry) == 1
    assert BRICK.supply(ground, dry) == pytest.approx(1)
    assert QUARRIED.supply(ground, dry) == 0.06  # no rock of the site gives stone
    [supply] = ground.supplies("clay", dry)
    assert supply.haul == 0


def test_the_pull_and_the_means_weigh() -> None:
    ground = land().ground
    place = (200.0, 100.0)
    assert chances((TIMBER, STONE), {"stone": 0.5}, ground, place, 0.0) == [1.0, 0.5]
    assert chances((TIMBER, STONE), {"stone": 0.5}, ground, place, 1.0) == [1.0, 2.5]


def test_one_draw_always_and_none_if_nothing_weighs() -> None:
    rng = np.random.default_rng(1)
    assert {choose([0.0, 1.0, 0.0], rng) for _ in range(50)} == {1}
    assert choose([0.0, 0.0], rng) is None
    drawn = [choose([1.0, 3.0], rng) for _ in range(4000)]
    assert drawn.count(1) / len(drawn) == pytest.approx(0.75, abs=0.03)


def built(conditions: dict[str, float], count: int = 30) -> list[Building]:
    house = BuildHouse(
        because="Built again", form=FrontHouse(), materials=(TIMBER, STONE), max_floors="floors"
    )
    people = Households(
        name="household", title="household", home=TakePlot(because="Room", form=STRIPS, house=house)
    )
    world = crossroads()
    arrive(world, founded(world, people), count)
    respond(world, ActorSorts("a test", [people]), conditions)
    return world.ask.standing(Building)


def test_nobody_builds_of_what_has_no_pull_and_nobody_higher_than_the_times_allow() -> None:
    houses = built({"stone": 0.0, "floors": 1.0})
    assert len(houses) == 30
    assert {(one.material, one.floors) for one in houses} == {("timber", 1)}


def test_the_rich_build_in_stone_and_higher() -> None:
    houses = built({"stone": 0.3, "floors": 3.0})
    assert {one.material for one in houses} == {"timber", "stone"}
    assert {one.floors for one in houses} == {1, 2, 3}
    # The draws belong to the plot and the year: the same town builds the same.
    again = built({"stone": 0.3, "floors": 3.0})
    assert [(one.material, one.floors) for one in again] == [(one.material, one.floors) for one in houses]


def test_a_house_of_a_material_wear_does_not_know_is_refused() -> None:
    house = BuildHouse(because="Built again", form=FrontHouse(), materials=(TIMBER, STONE))
    people = Households(
        name="household", title="household", home=TakePlot(because="Room", form=STRIPS, house=house)
    )
    sorts = ActorSorts("a test", [people])
    with pytest.raises(LookupError, match="the material 'stone' is not known"):
        Wear(materials=(TIMBER,)).check_materials(sorts)
    with pytest.raises(ValueError, match="another `Material` than the culture's"):
        Wear(materials=(TIMBER, Material(name="stone"))).check_materials(sorts)
    Wear(materials=(TIMBER, STONE)).check_materials(sorts)


def test_a_material_is_a_span_of_years() -> None:
    with pytest.raises(ValueError, match="is no span"):
        Material(name="mud", lasts=(60, 20))
    assert math.isclose(STONE.still_stand(230, 0), 0.5)


def test_a_house_on_a_plot_whose_frame_crosses_itself_is_still_drawn() -> None:
    """Harbour seed 3, 1315: a plot cut back to a spike, on a sharp bend, whose frame's sides cross."""
    from types import SimpleNamespace
    from typing import cast

    from shapely import wkt

    from townkit.common.frame import Frame
    from townkit.common.kinds import Plot

    plot = SimpleNamespace(
        geom=wkt.loads(
            "POLYGON ((820.16 138.88, 820.09 137.69, 819.8 133.31, 819.8 133.28, 819.53 128.68, "
            "819.53 128.65, 819.3 123.9, 819.3 123.87, 819.28 123.41, 818.35 123.72, 809.08 141.91, "
            "820.27 149.64, 815.7 146.38, 820.16 138.88))"
        ),
        frame=Frame(
            front_start=(820.2676113419834, 149.64334230184716),
            front_end=(815.6986135971886, 146.38405792738487),
            back_start=(794.2907275302861, 131.68670100584805),
            back_end=(831.8433739893778, 119.2439368687308),
        ),
    )
    for seed in range(20):
        house = FrontHouse().outline(cast(Plot, plot), walk=100.0, rng=np.random.default_rng(seed))
        assert house is None or house.is_valid
