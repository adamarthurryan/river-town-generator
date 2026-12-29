"""Crafts: how many take one up, what their work gives off, and a craft that buys out a household."""

from collections.abc import Sequence

import numpy as np
import pytest

from tests.common.river_people import STRIPS, TANNER, TIMBER, household
from tests.model.small_world import act, crossroads
from tests.model.stand_ins import founded, respond
from townkit.common.build_house import BuildHouse, FrontHouse
from townkit.common.fields import fields_of_every_town
from townkit.common.households import (
    Craft,
    Emission,
    Household,
    Households,
    come_to_work,
    emitted_fields,
    home_of,
    homes_agree,
    house_on,
    leave,
)
from townkit.common.kinds import Building, Plot
from townkit.common.take_plot import Buys, TakePlot
from townkit.ground.field import Places
from townkit.kernel.change import Check
from townkit.kernel.reasons import Sentences
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts
from townkit.model.fields import Fields
from townkit.model.outlook import Outlook
from townkit.model.works import kept_ground_is_left_alone

CHECKS: Sequence[Check] = (homes_agree, kept_ground_is_left_alone)
SMITH = Craft(name="smith", title="Smith", home=TANNER.home, share=0.1)


def people(*crafts: Craft) -> Households:
    return Households(name="household", title="household", home=household(None), crafts=crafts)


def came(world: World, cohort: Actor, count: int) -> list[Household]:
    with act(world) as tx:
        return come_to_work(world, tx, cohort, count)
    raise AssertionError("the act gave up")


def crafts_of(some: Sequence[Household]) -> list[str | None]:
    return [one.craft.name if one.craft else None for one in some]


# ---- Who takes up a craft


def test_as_many_take_up_a_craft_as_the_town_is_short_of() -> None:
    world = crossroads()
    cohort = founded(world, people(SMITH))
    first = came(world, cohort, 20)
    assert crafts_of(first).count("smith") == 2
    assert [one.name for one in first[:2]] == ["household smith 1000.1", "household smith 1000.2"]
    world.advance()
    assert crafts_of(came(world, cohort, 10)).count("smith") == 1
    # One that left is missed, and a newcomer takes his place.
    smith = next(one for one in world.ask.standing(Household) if one.craft)
    with act(world) as tx:
        leave(tx, smith)
    world.advance()
    assert crafts_of(came(world, cohort, 1)) == ["smith"]


def test_the_shortest_craft_is_taken_up_first_whatever_the_order_in_the_pack() -> None:
    smith = Craft(name="smith", title="Smith", home=TANNER.home, share=0.5)
    tanner = Craft(name="tanner", title="Tanner", home=TANNER.home, share=0.5)
    taken = []
    for crafts in ((smith, tanner), (tanner, smith)):
        world = crossroads()
        cohort = founded(world, people(*crafts))
        # Each is short of 2, and only 3 come: the first by name takes 2.
        taken.append(crafts_of(came(world, cohort, 3)))
    assert taken == [["smith", "smith", "tanner"]] * 2


def test_one_more_craft_moves_no_draw_of_the_others() -> None:
    means: list[dict[str, float]] = []
    for crafts in ((), (SMITH,)):
        world = crossroads()
        cohort = founded(world, people(*crafts))
        means.append({one.name: one.means for one in came(world, cohort, 20)})
    assert all(means[0][name] == value for name, value in means[1].items() if "smith" not in name)


def test_shares_of_more_than_all_are_refused() -> None:
    with pytest.raises(ValueError, match="the shares of its crafts add up to 1.1"):
        people(Craft(name="tanner", title="Tanner", home=TANNER.home, share=1.0), SMITH)


# ---- What their work gives off


NUISANCE = Emission(name="nuisance", measures="Stench of work nearby", strength=0.6, reach=45)


def test_what_a_craft_gives_off_is_a_field_from_where_one_of_them_works() -> None:
    sorts = [people(Craft(name="tanner", title="Tanner", home=TANNER.home, share=0.5, emits=(NUISANCE,)))]
    [field] = emitted_fields(sorts, [one.name for one in fields_of_every_town()])
    assert (field.name, field.measures) == ("nuisance", "Stench of work nearby")
    world = crossroads(checks=CHECKS)
    cohort = founded(world, sorts[0])
    came(world, cohort, 2)
    respond(world, ActorSorts("a test", sorts))
    [tannery] = [plot for plot in world.ask.standing(Plot) if plot.trade == "tanner"]
    at = tannery.geom.centroid
    here = Places([(at.x, at.y), (at.x + 45, at.y), (at.x + 1000, at.y)])
    found = Outlook(world, Fields([field])).read("nuisance", here)
    assert np.allclose(found, [0.6, 0.6 * np.exp(-1), 0], atol=1e-6)
    # A tanner who has left gives off nothing.
    [tanner] = [one for one in world.ask.standing(Household) if one.craft]
    with act(world) as tx:
        leave(tx, tanner)
    assert np.allclose(Outlook(world, Fields([field])).read("nuisance", here), 0)


def test_a_name_of_a_field_that_is_there_is_left_out() -> None:
    water = Emission(name="water", measures="Water", strength=1, reach=10)
    sorts = [people(Craft(name="tanner", title="Tanner", home=TANNER.home, share=0.5, emits=(water,)))]
    assert emitted_fields(sorts, [one.name for one in fields_of_every_town()]) == []


# ---- A craft that buys out a household


MERCHANT = Craft(
    name="merchant",
    title="Merchant",
    home=TakePlot(
        because="Near the heart",
        form=STRIPS,
        house=BuildHouse(because="Built again", form=FrontHouse(), material=TIMBER.name, use="hall"),
        needs={"near.heart": 50.0, "taste": 0.0},
        buys=Buys(because="Sold to a merchant", price=0.1),
    ),
)
TRADERS = people(MERCHANT)
SORTS = ActorSorts("a test", [TRADERS])


def with_a_poor_household(its_means: float) -> tuple[World, Household, Plot]:
    """A household has taken the best place, by the heart. A merchant comes, with means of 0.5."""
    world = crossroads(checks=CHECKS)
    cohort = founded(world, TRADERS)
    [poor] = came(world, cohort, 1)
    respond(world, SORTS)
    plot = home_of(world.ask, poor)
    assert plot
    world.advance()
    merchant = merchant_comes(world, cohort, poor, its_means)
    respond(world, SORTS)
    return world, merchant, plot


def merchant_comes(world: World, cohort: Actor, poor: Household, its_means: float) -> Household:
    with act(world) as tx:
        tx.change(poor).means = its_means
        return tx.add(
            Household, name="household merchant 1010.1", belongs_to=[cohort.id], means=0.5, craft=MERCHANT
        )
    raise AssertionError("the act gave up")


def test_a_craft_buys_out_a_poorer_household_whose_place_is_better_by_more_than_the_price() -> None:
    world, merchant, plot = with_a_poor_household(0.2)
    assert home_of(world.ask, merchant) is plot
    [seller] = [one for one in world.ask.standing(Household) if not one.craft]
    assert home_of(world.ask, seller) is None
    [old] = [house for house in world.ask.ever(Building) if house.end is not None]
    assert old.why and old.why.key == "household.home.merchant.bought"
    words = Sentences()
    words.add("a test", SORTS.sentences())
    assert words(old.why) == "Sold to a merchant"
    new = house_on(world.ask, plot)
    assert new and (new.use, new.trade, new.replaces) == ("hall", "merchant", [old.id])
    # Who sold wants a home again, and finds one.
    world.advance()
    respond(world, SORTS)
    assert home_of(world.ask, seller) not in (None, plot)


def test_a_household_that_is_no_poorer_does_not_sell() -> None:
    world, merchant, plot = with_a_poor_household(0.8)
    assert home_of(world.ask, merchant) not in (None, plot)
    assert all(home_of(world.ask, one) is plot for one in world.ask.standing(Household) if not one.craft)
