"""Wants arise from the town, from the times or from a date, and are answered by how urgent they are."""

import math
from dataclasses import fields

import pytest
from shapely import LineString

from tests.model.small_world import act, add_plot, new_world, put_heart
from tests.model.stand_ins import StandIn, founded, look
from townkit.common.kinds import Heart, Plot, Wall
from townkit.kernel.ask import Ask
from townkit.kernel.people import Group
from townkit.kernel.records import Record, Working, record
from townkit.kernel.views import view
from townkit.kernel.world import World
from townkit.model.actors import Actor, Aim, Body, Given
from townkit.model.causes import Condition, Eyes, Origin, above, at_least, none_stands
from townkit.model.wants import Want, gather


class Planted(Condition):
    """Lacks as much as it is told, whatever the town is like."""

    lacks: str

    def size(self, eyes: Eyes, actor: Group) -> float:
        return float(self.lacks)

    def __str__(self) -> str:
        return "it is planted"


def lacking(name: str, size: float, patience: float) -> Aim:
    return Aim(name=name, project=StandIn(name="build"), when=Planted(lacks=str(size)), patience=patience)


def body(world: World, name: str, *aims: Aim) -> Actor:
    return founded(world, Body(name=name, title=name, aims=aims))


def names(wants: list[Want]) -> list[str]:
    return [f"{want.actor.name}: {want.aim.name}" for want in wants]


@view(depends=(Plot,))
def plots(ask: Ask) -> int:
    return len(ask.standing(Plot))


# ---- Urgency, and the order


def test_urgency_is_the_lack_over_the_years_they_would_wait() -> None:
    world = new_world()
    body(world, "commune", lacking("a church", 1, 30), lacking("a way out", 1, 1), lacking("a lane", 2, 10))
    wants = gather(look(world))
    assert names(wants) == ["commune: a way out", "commune: a lane", "commune: a church"]
    assert [want.urgency for want in wants] == pytest.approx([1, 0.2, 1 / 30])
    assert [want.count for want in wants] == [1, 1, 1]


def test_nothing_that_is_not_lacking_is_wanted() -> None:
    world = new_world()
    body(world, "commune", lacking("a church", 0, 30))
    assert gather(look(world)) == []


@pytest.mark.parametrize("size", [-1, math.nan, math.inf])
def test_a_lack_that_is_no_size_is_refused(size: float) -> None:
    world = new_world()
    body(world, "commune", lacking("a church", size, 30))
    with pytest.raises(ValueError, match="the actor 'commune', the aim 'a church': a lack of"):
        gather(look(world))


def test_a_tie_does_not_hang_on_the_order_in_which_a_pack_was_written() -> None:
    first, second = lacking("a bath", 1, 10), lacking("a church", 1, 10)
    for aims in ((first, second), (second, first)):
        for bodies in (("commune", "ruler"), ("ruler", "commune")):
            world = new_world()
            for name in bodies:
                body(world, name, *aims)
            assert names(gather(look(world))) == [
                "commune: a bath",
                "commune: a church",
                "ruler: a bath",
                "ruler: a church",
            ]


# ---- Where wants come from


def test_a_want_from_the_times_lasts_as_long_as_they_call_for_it() -> None:
    world = new_world()
    raids = above("threat", 0.4) & none_stands(Wall)
    ruler = body(world, "ruler", Aim(name="safety", project=StandIn(name="enclose"), when=raids, patience=5))
    assert gather(look(world, {"threat": 0.4})) == []
    [want] = gather(look(world, {"threat": 0.8}))
    assert want.actor is ruler
    assert want.aim.origin is Origin.TIMES
    # A threat twice as high, but a wall that lacks only once: the weaker of the two counts.
    assert want.urgency == pytest.approx(1 / 5)
    assert str(want) == (
        "ruler wants safety for 1, by enclose "
        "(urgency 0.20, the times: threat is above 0.4, and no wall stands)"
    )
    with act(world) as tx:
        tx.add(Wall, title="The wall", material="stone", geom=LineString([(50, 100), (90, 100)]))
    assert gather(look(world, {"threat": 0.8})) == []


def test_a_threat_twice_as_high_is_waited_for_half_as_long() -> None:
    world = new_world()
    body(
        world, "ruler", Aim(name="safety", project=StandIn(name="arm"), when=above("threat", 0.4), patience=5)
    )
    [want] = gather(look(world, {"threat": 0.8}))
    assert want.urgency == pytest.approx(2 / 5)


def test_a_condition_that_is_not_known_is_refused_with_the_nearest() -> None:
    world = new_world()
    body(world, "ruler", Aim(name="safety", project=StandIn(name="arm"), when=above("thraet", 0.4)))
    with pytest.raises(LookupError, match="the condition 'thraet' is not known. Did you mean 'threat'"):
        gather(look(world, {"threat": 0.8}))


def test_a_want_from_the_town_reads_a_measure() -> None:
    world = new_world()
    body(
        world,
        "commune",
        Aim(name="a hall", project=StandIn(name="build"), when=at_least(plots, 2), patience=10),
    )
    assert gather(look(world)) == []
    with act(world) as tx:
        for east in (100, 120, 140):
            add_plot(tx, (east, 150))
    [want] = gather(look(world))
    assert want.aim.origin is Origin.TOWN
    assert want.urgency == pytest.approx(1.5 / 10)


def test_a_date_that_is_given_says_from_when_and_the_cause_until_when() -> None:
    world = new_world()
    charter = Given(because="the charter of 1030", earliest=1030)
    hall = Aim(name="a hall", project=StandIn(name="found"), when=none_stands(Heart), given=charter)
    body(world, "ruler", hall)
    years: list[int] = []
    while world.clock.now < world.clock.last:
        if wants := gather(look(world)):
            assert wants[0].aim.origin is Origin.GIVEN
            years.append(world.year)
        if world.year == 1050:
            put_heart(world, (100, 100))
        world.advance()
    assert years == [1030, 1040, 1050]


def test_the_spread_of_a_date_is_drawn_for_each_actor_by_name() -> None:
    charter = Given(because="the charters", earliest=1050, spread=30)
    hall = Aim(name="a hall", project=StandIn(name="found"), when=none_stands(Heart), given=charter)

    def dates(*bodies: str) -> dict[str, int]:
        world = new_world()
        return {name: body(world, name, hall).begins["a hall"] for name in bodies}

    alone, both = dates("ruler"), dates("abbey", "ruler")
    assert alone["ruler"] == both["ruler"] != both["abbey"]
    assert all(1020 <= year <= 1080 for year in both.values())


# ---- In the course of a turn


def test_a_want_is_dropped_if_another_has_met_it_or_its_actor_is_gone() -> None:
    world = new_world()
    ruler = body(world, "ruler", Aim(name="a heart", project=StandIn(name="found"), when=none_stands(Heart)))
    commune = body(
        world, "commune", Aim(name="a heart", project=StandIn(name="found"), when=none_stands(Heart))
    )
    eyes = look(world)
    first, second = gather(eyes)
    assert (first.actor, second.actor) == (commune, ruler)
    assert first.as_it_is(eyes) is not None
    with act(world) as tx:
        tx.end(commune)
    assert first.as_it_is(eyes) is None
    assert second.as_it_is(eyes) is not None
    put_heart(world, (100, 100))
    assert second.as_it_is(eyes) is None


@record("works")
class ToyWorks(Record[LineString]):
    """A wall in the making. The real one is for task 3.4."""

    steps_left: Working[int] = 2


def test_going_on_with_a_works_is_the_same_want_until_it_is_done_or_the_cause_is_gone() -> None:
    """Nothing is added for it (row 374). It stands among the others by the urgency it has this turn."""

    def grow(threats: list[float]) -> list[list[str]]:
        world = new_world()
        raids = above("threat", 0.5) & none_stands(Wall)
        safety = Aim(name="safety", project=StandIn(name="enclose"), when=raids, patience=4)
        body(world, "ruler", safety, lacking("a seat", 1, 8))
        with act(world) as tx:
            tx.add(ToyWorks, geom=LineString([(50, 100), (90, 100)]))
        [works] = world.ask.standing(ToyWorks)
        turns: list[list[str]] = []
        for threat in threats:
            wants = gather(look(world, {"threat": threat}))
            turns.append([want.aim.name for want in wants])
            if wants and wants[0].aim is safety:
                with act(world) as tx:
                    tx.change(works).steps_left -= 1
                    if works.steps_left == 0:
                        tx.replace([works], Wall, title="The wall", material="stone", geom=works.geom)
            world.advance()
        return turns

    assert grow([0.6, 0.6, 0.6]) == [["safety", "a seat"], ["safety", "a seat"], ["a seat"]]
    assert grow([0.6, 0.1, 0.6]) == [["safety", "a seat"], ["a seat"], ["safety", "a seat"]]


def test_people_are_not_handed_the_world() -> None:
    assert [one.name for one in fields(Eyes)] == ["ask", "outlook", "conditions"]
    eyes = look(new_world())
    assert not any(isinstance(getattr(eyes, one.name), World) for one in fields(Eyes))
