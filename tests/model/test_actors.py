"""Actors come and go, have members, and have aims that are refused if they make no sense."""

from typing import Any

import pytest

from tests.model.small_world import act, new_world
from tests.model.stand_ins import StandIn, arrive, founded, look
from townkit.common.households import Household, Households
from townkit.common.kinds import Wall
from townkit.kernel.params import guess, parameters_of
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.model.actors import (
    Actor,
    ActorSorts,
    Aim,
    Body,
    Given,
    Travellers,
    bring_in,
    join,
    members_of,
)
from townkit.model.causes import above, none_stands
from townkit.model.wants import gather

HOUSEHOLDS = Households(name="household", title="household", home=StandIn(name="take a plot"))
PARISH = Body(
    name="parish",
    title="the parish",
    aims=(Aim(name="walls", project=StandIn(name="build"), when=none_stands(Wall)),),
)


# ---- A body, its members, and its end


def test_a_body_is_founded_has_members_and_is_dissolved() -> None:
    world = new_world()
    cohort, parish = founded(world, HOUSEHOLDS), founded(world, PARISH)
    first, second, _ = arrive(world, cohort, 3)
    with act(world) as tx:
        join(tx, second, parish)
        join(tx, first, parish)
        join(tx, first, parish)
    assert members_of(world.ask, parish, Household) == [first, second]
    assert len(members_of(world.ask, cohort, Household)) == 3
    assert [want.actor for want in gather(look(world))] == [cohort, parish]

    world.advance()
    with act(world) as tx:
        tx.end(first, Reason("moved.away"))
    assert members_of(world.ask, parish, Household) == [second]
    with act(world) as tx:
        tx.end(parish, Reason("parish.joined"))
    assert world.ask.standing(Actor) == [cohort]
    assert second in world.ask.standing(Household)
    assert [want.actor for want in gather(look(world))] == [cohort]
    with pytest.raises(ValueError, match="nobody can join parish"), act(world) as tx:
        join(tx, second, parish)


def test_there_may_be_two_of_a_sort_if_each_has_a_name() -> None:
    world = new_world()
    founded(world, PARISH)
    with pytest.raises(ValueError, match="an actor with the name 'parish' already"):
        founded(world, PARISH)
    hill = founded(world, PARISH, name="the parish on the hill")
    assert hill.source == Source(Mover.ACTOR, "the parish")
    assert len(gather(look(world))) == 2


def test_travellers_have_no_members_and_no_seat() -> None:
    world = new_world()
    cohort = founded(world, HOUSEHOLDS)
    merchants = Travellers(name="merchants", title="travellers")
    passing = founded(world, merchants)
    assert gather(look(world)) == []
    [one] = arrive(world, cohort, 1)
    with pytest.raises(ValueError, match="nobody can join merchants"), act(world) as tx:
        join(tx, one, passing)
    with pytest.raises(ValueError, match="'merchants' cannot have a seat"), act(world) as tx:
        bring_in(world, tx, merchants, name="others", seat=0)


# ---- What is refused


def test_a_body_that_is_not_known_is_refused_with_the_nearest() -> None:
    sorts = ActorSorts("the culture 'small'", [HOUSEHOLDS, PARISH])
    assert sorts.find("parish") is PARISH
    with pytest.raises(
        LookupError, match="the culture 'small': the actor 'parrish' is not known. Did you mean 'parish'"
    ):
        sorts.find("parrish")
    with pytest.raises(ValueError, match="two sorts of actor with the name 'parish'"):
        ActorSorts("the culture 'small'", [PARISH, PARISH])


def test_a_condition_that_the_times_do_not_have_is_refused_before_a_town_is_grown() -> None:
    aim = Aim(name="safety", project=StandIn(name="enclose"), when=above("thraet", 0.5) & none_stands(Wall))
    sorts = ActorSorts("a test", [Body(name="ruler", title="the ruler", aims=(aim,))])
    sorts.check_conditions(["thraet"])
    message = (
        "the actor 'ruler', the aim 'safety': the condition 'thraet' is not known. Did you mean 'threat'"
    )
    with pytest.raises(LookupError, match=message):
        sorts.check_conditions(["threat", "trade"])


def test_a_project_by_its_name_only_is_refused() -> None:
    text: Any = "enclose"
    with pytest.raises(
        TypeError, match="Aim.project must be of type Project, not 'enclose'. Import what it names"
    ):
        Aim(name="safety", project=text, when=none_stands(Wall))


def test_other_mistakes_of_a_pack() -> None:
    aim = PARISH.aims[0]
    with pytest.raises(ValueError, match="the actor 'parish' has two aims with the name 'walls'"):
        Body(name="parish", title="the parish", aims=(aim, aim))
    with pytest.raises(ValueError, match="needs a name and a title"):
        Body(name="parish", title=" ")
    with pytest.raises(ValueError, match="needs a reason"):
        Given(because="", earliest=1050)
    with pytest.raises(ValueError, match=r"Aim.patience must be 0.01 or more \(years\)"):
        Aim(name="walls", project=StandIn(name="build"), when=none_stands(Wall), patience=0)


def test_a_limit_keeps_its_mark_for_the_guide() -> None:
    [limit] = parameters_of(above("threat", guess(0.5)))
    assert limit.value == 0.5
    assert limit.guess
