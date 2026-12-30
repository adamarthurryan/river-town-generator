"""Busy streets are widened and paved, by somebody, for a reason, and never made narrower."""

import pytest

from tests.common.river_people import household, people_of
from tests.model.small_world import crossroads
from tests.model.stand_ins import arrive, eyes_of, founded, respond
from townkit.common.kinds import Road
from townkit.common.widen_street import WIDTHS, WidenStreet, busy_streets, grade_of, street_widths
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts, Aim, Body

HOME = household(least=None)
PEOPLE = people_of(HOME)
WIDEN = WidenStreet(because="So many passed", busy=(1.0, 3.0, 1000.0))
COMMUNE = Body(
    name="commune",
    title="households together",
    aims=(Aim(name="paving", project=WIDEN, when=busy_streets(WIDEN), patience=2),),
)
SORTS = ActorSorts("a test", [PEOPLE, COMMUNE])


def busy_town() -> World:
    """A crossroads where a few households live, who walk to the heart."""
    world = crossroads()
    cohort = founded(world, PEOPLE)
    arrive(world, cohort, 12)
    respond(world, ActorSorts("households", [PEOPLE]))
    founded(world, COMMUNE)
    world.advance()
    return world


def test_streets_are_given_the_grade_their_traffic_calls_for() -> None:
    world = busy_town()
    flow = eyes_of(world, SORTS).outlook.view(WIDEN.walking.traffic).flow
    due = WIDEN.due(world.ask, flow)
    assert due
    done = respond(world, SORTS)
    widened = [chosen for chosen in done if chosen.case.want.aim.name == "paving"]
    assert widened
    for road in world.ask.standing(Road):
        wanted = sum(flow.get(road.id, 0) > threshold for threshold in WIDEN.busy)
        assert grade_of(road) in (0, wanted)
    paved = [road for road in world.ask.standing(Road) if grade_of(road)]
    assert paved
    assert all(road.grade[-1].since == world.year for road in paved)


def test_the_cause_is_met_once_they_are_widened_and_no_grade_goes_down() -> None:
    world = busy_town()
    for _ in range(4):
        respond(world, SORTS)
    eyes = eyes_of(world, SORTS)
    commune = next(one for one in world.ask.standing(Actor) if one.sort is COMMUNE)
    assert busy_streets(WIDEN).look(eyes, commune).size == 0
    grades = {road.id: grade_of(road) for road in world.ask.standing(Road)}
    quieter = WidenStreet(because="So many passed", busy=(1000.0, 2000.0, 3000.0))
    assert not quieter.due(world.ask, eyes.outlook.view(quieter.walking.traffic).flow)
    assert grades == {road.id: grade_of(road) for road in world.ask.standing(Road)}


def test_a_grade_in_an_earlier_year_is_the_one_it_had_then() -> None:
    world = busy_town()
    before = world.year
    world.advance()
    respond(world, SORTS)
    paved = [road for road in world.ask.standing(Road) if grade_of(road)]
    assert paved
    assert all(grade_of(road, before) == 0 for road in paved)


def test_there_is_a_width_for_each_grade() -> None:
    with pytest.raises(ValueError, match="widths"):
        WidenStreet(because="So many passed", busy=(5.0, 14.0))
    with pytest.raises(ValueError, match="least"):
        WidenStreet(because="So many passed", busy=(14.0, 5.0, 30.0))
    assert street_widths(SORTS) == WIDTHS
    assert street_widths(ActorSorts("none", [PEOPLE])) == WIDTHS
