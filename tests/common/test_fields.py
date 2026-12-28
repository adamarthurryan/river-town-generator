"""The fields of every town, held against what can be seen on a small valley."""

import math

import numpy as np
import pytest

from tests.model.small_world import act, add_plot, new_world, settle
from townkit.common.fields import fields_of_every_town
from townkit.common.kinds import Vacancy
from townkit.ground.field import Places
from townkit.ground.maps import Place
from townkit.kernel.ask import Ask
from townkit.kernel.views import view
from townkit.kernel.world import World
from townkit.model.fields import Fields
from townkit.model.outlook import Outlook


@view(depends=())
def middle_of_map(ask: Ask) -> Place | None:
    return 210.0, 150.0


@view(depends=())
def no_centre(ask: Ask) -> Place | None:
    return None


FIELDS = Fields(fields_of_every_town(middle_of_map))


def read(name: str, places: Places, world: World | None = None) -> list[float]:
    return Outlook(world or new_world(), FIELDS).read(name, places).tolist()


def test_a_gentle_slope_costs_nothing() -> None:
    # The land rises by a tenth, and is level by the stream.
    assert read("steepness", Places([(200, 200), (200, 5)])) == pytest.approx([0.04, 0])


def test_flood_counts_the_front_and_the_middle() -> None:
    wet = (200, 55)
    dry = (200, 200)
    assert read("flood", Places([wet, dry, dry], fronts=[wet, wet, dry])) == [2, 1, 0]


def test_water_is_near_at_the_bank_and_fades() -> None:
    bank, further = read("water", Places([(200, 55), (200, 95)]))
    assert bank == pytest.approx(math.exp(-10 / 40))
    assert further == pytest.approx(math.exp(-50 / 40))


def test_flow_below_runs_from_the_centre_and_is_cut_off() -> None:
    # The stream runs to the east. The centre is taken to be in the middle of its cell, at 215.
    places = Places([(215, 200), (315, 100), (419, 100), (5, 100)])
    assert read("flow.below", places) == pytest.approx([0, 0.5, 1, -1])


def test_without_a_centre_nothing_is_below_it() -> None:
    outlook = Outlook(new_world(), Fields(fields_of_every_town(no_centre)))
    assert outlook.read("flow.below", Places([(15, 100), (400, 100)])).tolist() == [0, 0]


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
    world = new_world()
    settle(world, *((150 + 12 * column, 120 + 12 * row) for column in range(8) for row in range(5)))
    outlook = Outlook(world, FIELDS)
    for field in FIELDS:
        found = outlook.map_of(field.name)
        least, most = field.runs
        assert least <= found.min()
        assert found.max() <= most
        assert np.ptp(found) > 0
