"""Households: who has a home, who wants one, what is drawn for each, and what is left when one goes."""

from collections.abc import Callable
from copy import deepcopy
from dataclasses import fields

import numpy as np
import pytest

from tests.ground.hand_made_sites import SMALL
from tests.model.small_world import act, add_plot, land
from tests.model.stand_ins import StandIn, arrive, founded, look
from townkit.common.fields import fields_of_every_town
from townkit.common.households import (
    Craft,
    Household,
    Households,
    come,
    dweller_of,
    home_of,
    homes_agree,
    households,
    leave,
    move_in,
    move_out,
)
from townkit.common.kinds import Building, Plot, Vacancy
from townkit.ground.field import Places
from townkit.ground.maps import Place
from townkit.kernel.change import CheckFailed, Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason
from townkit.kernel.world import World
from townkit.model.actors import Actor, Travellers, bring_in, members_of
from townkit.model.causes import Eyes
from townkit.model.fields import Fields, Weights
from townkit.model.outlook import Outlook
from townkit.model.wants import Want, gather

PEOPLE = Households(
    name="household",
    title="household",
    home=StandIn(name="take a plot"),
    crafts=(
        Craft(name="tanner", title="Tanner", home=StandIn(name="take a plot by the water")),
        Craft(name="smith", title="Smith", home=StandIn(name="take a plot by the road")),
    ),
)


def new_town() -> tuple[World, Actor]:
    """A world that checks after each act whether plots and households agree, and its cohort."""
    clock = Clock(first=1000, last=1100, step=10)
    world = World(land().ground, clock, seed=1, checks=[homes_agree])
    return world, founded(world, PEOPLE)


def housed(world: World, household: Household, place: Place) -> Plot:
    with act(world) as tx:
        plot = add_plot(tx, place)
        move_in(tx, household, plot)
        return plot
    raise AssertionError("the act gave up")


def wanted(world: World) -> dict[str, int]:
    """How many each want is for, the most pressing first."""
    return {want.aim.name: want.count for want in gather(look(world))}


# ---- The want for a home


def test_a_home_is_wanted_for_as_many_as_have_none() -> None:
    world, cohort = new_town()
    assert wanted(world) == {}
    first, *_ = arrive(world, cohort, 5)
    arrive(world, cohort, 2, "tanner")
    # Alike in urgency, so the few go before the many. No smith came, so none wants a place.
    assert list(wanted(world).items()) == [("home.tanner", 2), ("home", 5)]
    housed(world, first, (100, 150))
    assert wanted(world) == {"home.tanner": 2, "home": 4}
    assert world.ask.view(households) == 7


def test_a_craft_goes_first_or_later_as_its_patience_says() -> None:
    patient = Craft(name="tanner", title="Tanner", home=StandIn(name="plot"), patience=3)
    people = Households(name="household", title="household", home=StandIn(name="plot"), crafts=(patient,))
    world, _ = new_town()
    with act(world) as tx:
        cohort = bring_in(world, tx, people, name="others")
        come(world, tx, cohort, 9)
        come(world, tx, cohort, 1, craft="tanner")
    assert list(wanted(world)) == ["home", "home.tanner"]


def test_a_craft_that_is_not_known_is_refused_with_the_nearest() -> None:
    world, cohort = new_town()
    with (
        pytest.raises(
            LookupError, match="the actor 'household': the craft 'taner' is not known. Did you mean 'tanner'"
        ),
        act(world) as tx,
    ):
        come(world, tx, cohort, 1, craft="taner")
    merchants = founded(world, Travellers(name="merchants", title="travellers"))
    with pytest.raises(TypeError, match="'merchants' has no households"), act(world) as tx:
        come(world, tx, merchants, 1)


def test_two_crafts_of_one_name_are_refused() -> None:
    tanner = PEOPLE.crafts[0]
    with pytest.raises(ValueError, match="two crafts of the actor 'household' with the name 'tanner'"):
        Households(name="household", title="household", home=StandIn(name="plot"), crafts=(tanner, tanner))


# ---- Whose home it is, and what becomes of it


def test_a_household_moves_and_the_plot_it_leaves_is_empty() -> None:
    world, cohort = new_town()
    tanner, smith = arrive(world, cohort, 1, "tanner") + arrive(world, cohort, 1, "smith")
    old = housed(world, tanner, (100, 150))
    assert (old.trade, dweller_of(world.ask, old)) == ("tanner", tanner)
    world.advance()
    new = housed(world, tanner, (200, 150))
    assert home_of(world.ask, tanner) is new
    assert dweller_of(world.ask, old) is None
    assert old.empty == [Vacancy(1010, None)]
    world.advance()
    with act(world) as tx:
        move_in(tx, smith, old)
    assert old.empty == [Vacancy(1010, 1020)]
    assert old.trade == "smith"
    assert wanted(world) == {}


def test_a_plot_that_is_taken_again_in_the_same_year_was_never_empty() -> None:
    world, cohort = new_town()
    first, second = arrive(world, cohort, 2)
    plot = housed(world, first, (100, 150))
    with act(world) as tx:
        move_out(tx, first)
        move_in(tx, second, plot)
    assert plot.empty == []
    assert wanted(world) == {"home": 1}


def test_if_the_house_falls_the_plot_is_still_theirs() -> None:
    world, cohort = new_town()
    [one] = arrive(world, cohort, 1)
    plot = housed(world, one, (100, 150))
    with act(world) as tx:
        tx.add(Building, plot=plot.id, material="wood", use="house", floors=1, geom=plot.geom)
    with act(world) as tx:
        [house] = tx.ask.standing(Building)
        tx.end(house)
    assert home_of(world.ask, one) is plot
    assert wanted(world) == {}


def test_if_the_plot_ends_they_want_a_home_and_nobody_had_to_tell_them() -> None:
    world, cohort = new_town()
    [one] = arrive(world, cohort, 1)
    plot = housed(world, one, (100, 150))
    with act(world) as tx:
        tx.end(plot, Reason("lost.to_sea"))
    assert home_of(world.ask, one) is None
    assert wanted(world) == {"home": 1}
    with pytest.raises(ValueError, match="cannot live on plot 2, which ended in 1000"), act(world) as tx:
        move_in(tx, one, plot)
    housed(world, one, (200, 150))
    assert plot.empty == []
    assert wanted(world) == {}


def test_a_household_that_leaves_is_kept_with_its_reason_and_its_plot_is_empty() -> None:
    world, cohort = new_town()
    [one] = arrive(world, cohort, 1)
    plot = housed(world, one, (100, 150))
    world.advance()
    with act(world) as tx:
        leave(tx, one, Reason("died.of_plague"))
    assert one.end == 1010
    assert one.why == Reason("died.of_plague")
    assert not plot.is_lived_on
    assert members_of(world.ask, cohort, Household) == []
    assert wanted(world) == {}
    # It came, it was housed, it left.
    assert len(world.history.of(one.id)) == 3


def test_nobody_moves_in_where_somebody_lives() -> None:
    world, cohort = new_town()
    first, second = arrive(world, cohort, 2)
    plot = housed(world, first, (100, 150))
    with act(world) as tx:
        move_in(tx, first, plot)
    with pytest.raises(ValueError, match="2 cannot live on plot 3: Household 1 does"), act(world) as tx:
        move_in(tx, second, plot)


def test_a_plot_and_households_that_do_not_agree_are_found_in_a_debug_run() -> None:
    world, cohort = new_town()
    [one] = arrive(world, cohort, 1)
    with pytest.raises(CheckFailed, match="says that it is lived on, and 0 households"), act(world) as tx:
        add_plot(tx, (100, 150))
    housed(world, one, (100, 150))
    with pytest.raises(CheckFailed, match="homes_agree"), act(world) as tx:
        tx.end(one)
    assert one.end is None


# ---- An act that is undone


def everything(world: World) -> list[dict[str, object]]:
    entries = [*world.ask.ever(Actor), *world.ask.ever(Household), *world.ask.ever(Plot)]
    skipped = ("geom", "sort", "craft")
    return [
        {one.name: deepcopy(getattr(entry, one.name)) for one in fields(entry) if one.name not in skipped}
        for entry in entries
    ]


def test_an_act_that_is_undone_leaves_the_cohort_as_it_was() -> None:
    world, cohort = new_town()
    first, second, _ = arrive(world, cohort, 3)
    plot = housed(world, first, (100, 150))
    before, wants, acts = everything(world), wanted(world), len(world.history.acts)
    with act(world) as tx:
        come(world, tx, cohort, 4)
        leave(tx, first)
        move_in(tx, second, plot)
        assert len(members_of(tx.ask, cohort, Household)) == 6
        assert dweller_of(tx.ask, plot) is second
        tx.give_up("a test")
    assert everything(world) == before
    assert wanted(world) == wants == {"home": 2}
    assert dweller_of(world.ask, plot) is first
    assert len(world.history.acts) == acts


# ---- What is drawn for each


def test_one_more_household_moves_no_draw_of_the_others() -> None:
    def draws(arrivals: Callable[[World, Transaction, Actor], None]) -> dict[str, tuple[float, float]]:
        world, cohort = new_town()
        for _ in range(2):
            with act(world) as tx:
                arrivals(world, tx, cohort)
            world.advance()
        return {
            one.name: (one.means, float(world.rng(one, "taste").random()))
            for one in world.ask.standing(Household)
        }

    def few(world: World, tx: Transaction, cohort: Actor) -> None:
        come(world, tx, cohort, 3)
        come(world, tx, cohort, 1, craft="tanner")

    def more(world: World, tx: Transaction, cohort: Actor) -> None:
        come(world, tx, cohort, 2, craft="tanner")
        come(world, tx, cohort, 3)
        come(world, tx, cohort, 1)

    without, with_more = draws(few), draws(more)
    assert (len(without), len(with_more)) == (8, 12)
    assert "household tanner 1010.1" in without
    assert without.items() <= with_more.items()
    assert len({means for means, _ in with_more.values()}) == 12


def test_few_are_rich() -> None:
    world, cohort = new_town()
    means = np.array([one.means for one in arrive(world, cohort, 400)])
    assert means.min() >= 0
    assert means.max() <= 1
    # Half of them have less than 0.5 to the power of 2.2, which is 0.22.
    assert np.median(means) == pytest.approx(0.22, abs=0.05)


# ---- From a want to homes, with a toy in place of the project


def take_the_best(world: World, eyes: Eyes, want: Want, places: Places, weights: Weights) -> None:
    """Scores the places once, and the richest choose first. The real one is for task 3.7."""
    total = eyes.outlook.score(weights, places).total
    best = iter(np.argsort(-total, kind="stable").tolist())
    without = [one for one in want.members if isinstance(one, Household)]
    for one in sorted(without, key=lambda one: -one.means):
        east, south = places.middles[next(best)].tolist()
        with world.act(by=want.actor.source, why=Reason("plot.wanted")) as tx:
            move_in(tx, one, add_plot(tx, (east, south)))


def test_a_cohort_is_housed_with_places_scored_once() -> None:
    world, cohort = new_town()
    came = arrive(world, cohort, 6)
    needs = Weights("the household", {"water": 1.0})
    places = Places([(100, south) for south in range(60, int(SMALL.height) - 20, 15)])
    outlook = Outlook(world, Fields(fields_of_every_town()).used_by(needs))
    eyes = Eyes(world.ask, outlook)
    [want] = gather(eyes)
    take_the_best(world, eyes, want, places, needs)
    assert want.as_it_is(eyes) is None
    homes = {one: home_of(world.ask, one) for one in came}
    richest = homes[max(came, key=lambda one: one.means)]
    poorest = homes[min(came, key=lambda one: one.means)]
    assert richest is not None
    assert poorest is not None
    assert richest.geom.centroid.y < poorest.geom.centroid.y
    assert richest.by.name == "household"
    # One act for all who came, and one for each who took a plot.
    assert len(world.history.acts) == 1 + 1 + 6
