"""Who comes from outside, by which way in, and how many: a site and a context joined."""

import pytest

from tests.common.first_roads import (
    EAST,
    NEARBY,
    SOUTH,
    STEADY,
    WEST,
    begun,
    comers_of,
    lines_of,
    on_a_route,
    run_on,
    small_land,
)
from townkit.common.beginning import begin
from townkit.common.comers import Comers, coming, swollen_by_trade, travellers_on
from townkit.common.kinds import Road
from townkit.common.walking import ON_FOOT
from townkit.ground.site import WayIn
from townkit.kernel.records import Record
from townkit.model.times import Context, Route
from townkit.model.turn import Run

COAST = Route(name="the coast road", side="west", weight=3.0)


def by_name(run: Run) -> dict[str, Comers]:
    return {one.name: one for one in comers_of(run)}


def test_a_route_takes_the_way_in_on_its_side() -> None:
    found = by_name(begun(on_a_route(COAST, Route(name="the hill road", side="south"))))
    assert found["the coast road"].way == WEST and found["the hill road"].way == SOUTH
    assert (found["the coast road"].place, found["the coast road"].weight) == ("the coast road", 3.0)


def test_the_greatest_route_chooses_first_however_they_are_written() -> None:
    small = Route(name="a small road", side="west", weight=1.0)
    for routes in ((small, COAST), (COAST, small)):
        # No other way in lies in the west of this land, so the small road is refused, and not the great one.
        with pytest.raises(ValueError, match="'a small road' comes from the west"):
            begun(on_a_route(*routes), small_land(WEST, EAST))


def test_a_route_from_any_side_leaves_the_others_their_side() -> None:
    great = Route(name="a wandering road", side="any", weight=9.0)
    assert by_name(begun(on_a_route(great, COAST)))["the coast road"].way == WEST


def test_a_route_that_finds_no_way_in_is_refused_before_anything_is_made() -> None:
    land = small_land(WEST, EAST)
    routes = [Route(name=f"road {number}", side="any") for number in range(3)]
    run = run_on(land, on_a_route(*routes))
    with pytest.raises(ValueError, match="'road 2' finds no way in"):
        begin(run, land)
    assert not run.world.ask.ever(Record) and not run.world.history.acts


def test_who_comes_by_water_is_of_no_route() -> None:
    boats = WayIn((5, 35), "water")
    found = begun(on_a_route(COAST), small_land(boats, WEST, EAST, SOUTH))
    assert by_name(found)["the coast road"].way == WEST
    with pytest.raises(ValueError, match="has 0 by land"):
        begun(on_a_route(COAST), small_land(boats))


def test_too_few_names_are_refused() -> None:
    ways = [WayIn((5, 100 + 20 * number), "land") for number in range(7)]
    with pytest.raises(ValueError, match="7 ways in, and there are 6 names"):
        begun(land=small_land(*ways))


def test_places_have_names_of_their_own() -> None:
    places = [one.place for one in comers_of(begun())]
    assert len(set(places)) == 4 and set(places) <= set(NEARBY)
    far = Route(name="the coast road", side="west", places=("Bruges", "Ghent"))
    assert by_name(begun(on_a_route(far)))["the coast road"].place in ("Bruges", "Ghent")


def test_one_more_route_changes_nothing_for_the_others() -> None:
    before = by_name(
        begun(on_a_route(Route(name="the hill road", side="any", places=("Roe", "Stag", "Hart"))))
    )
    after = by_name(
        begun(on_a_route(COAST, Route(name="the hill road", side="any", places=("Roe", "Stag", "Hart"))))
    )
    alike = set(before) & set(after)
    assert len(alike) == 3
    for name in alike:
        assert (before[name].place, before[name].weight) == (after[name].place, after[name].weight)
        assert before[name].way == after[name].way


def test_the_same_seed_gives_the_same_roads_and_another_does_not() -> None:
    first, again, other = begun(), begun(), begun(seed=2)
    assert lines_of(first) == lines_of(again)
    assert [one.weight for one in comers_of(first)] == [one.weight for one in comers_of(again)]
    assert [one.weight for one in comers_of(first)] != [one.weight for one in comers_of(other)]


def test_how_many_come_follows_the_times() -> None:
    route = Route(name="the coast road", side="west", weight=3.0, condition="trade")
    run = begun(on_a_route(route, trade=STEADY))
    ask = run.world.ask
    coast = by_name(run)["the coast road"]
    roads = ask.standing(Road)
    run.world.set_conditions({"trade": 1.0})
    then = [travellers_on(ask, road) for road in roads]
    run.world.set_conditions({"trade": 2.0})
    now = [travellers_on(ask, road) for road in roads]
    assert coming(ask, coast) == 6.0
    assert max(now) > max(then)
    run.world.set_conditions({"trade": -1.0})
    assert coming(ask, coast) == 0


def test_trade_swells_the_traffic_and_not_the_travellers_on_a_road() -> None:
    context = Context(name="trading times", conditions=(STEADY,), routes=(COAST,), trade="trade")
    run = begun(context)
    ask = run.world.ask
    roads = ask.standing(Road)
    run.world.set_conditions({"trade": 1.0})
    then = [travellers_on(ask, road) for road in roads]
    flow_then = ask.view(ON_FOOT.traffic, now=True).flow
    run.world.set_conditions({"trade": 3.0})
    assert [travellers_on(ask, road) for road in roads] == then
    assert swollen_by_trade(ask) == 3.0
    flow_now = ask.view(ON_FOOT.traffic, now=True).flow
    assert [flow_now[road.id] for road in roads] == pytest.approx([3 * flow_then[road.id] for road in roads])


def test_without_trade_as_many_pass_as_the_routes_send() -> None:
    run = begun(on_a_route(COAST, trade=STEADY))
    run.world.set_conditions({"trade": 3.0})
    assert swollen_by_trade(run.world.ask) == 1.0


def test_trade_must_be_a_condition_of_the_context() -> None:
    with pytest.raises(LookupError, match="the condition 'traed'"):
        Context(name="trading times", conditions=(STEADY,), trade="traed")
