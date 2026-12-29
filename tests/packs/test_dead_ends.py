"""Dead ends, the first logic of one culture in its own pack: where newcomers lay one out, how it is laid,
how deep they branch, and the field `privacy`."""

from dataclasses import replace

import numpy as np
import pytest
from shapely import LineString, Point

from packs.cultures.maghreb.dead_ends import DeadEnd, Privacy
from tests.model.small_world import act, make_street, new_world, put_heart
from tests.model.stand_ins import arrive, founded
from townkit.common.build_house import BuildHouse
from townkit.common.courtyards import CourtyardHouse, Courtyards
from townkit.common.cut_lane import Target, few_free_places
from townkit.common.fields import fields_of_every_town
from townkit.common.frame import Frame
from townkit.common.households import Households
from townkit.common.kinds import Plot, Road
from townkit.common.take_plot import TakePlot
from townkit.common.walking import NEW_STREET
from townkit.common.wear import Material
from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.kernel.reasons import Reason
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts, Aim
from townkit.model.causes import Eyes
from townkit.model.fields import Fields
from townkit.model.outlook import Outlook
from townkit.model.projects import Case, Chosen
from townkit.model.pursue import pursue
from townkit.model.wants import Want, gather

COURTYARDS = Courtyards(setback=2.2, keep=2.0)
HOME = TakePlot(
    form=COURTYARDS,
    house=BuildHouse(
        form=CourtyardHouse(), materials=(Material(name="earth", lasts=(80, 210)),), because="Again"
    ),
    needs={"near.heart": 3.6, "walk.heart": -26.0, "privacy": 1.3, "steepness": -7.0},
    because="A home",
)
DEAD_END = DeadEnd(weighs_as=HOME, because="Laid out to reach their houses", cuts="Cut back for a new lane")
PEOPLE = Households(
    name="household",
    title="household",
    home=HOME,
    aims=(
        Aim(
            name="dead_end",
            project=DEAD_END,
            when=few_free_places(HOME, DEAD_END, enough=1.0, margin=0.1),
            patience=0.25,
        ),
    ),
)
SORTS = ActorSorts("a test", [PEOPLE])
PRIVACY = Privacy()
FIELDS = Fields([*fields_of_every_town(), PRIVACY])


def eyes_of(world: World) -> Eyes:
    return Eyes(world.ask, Outlook(world, FIELDS.used_by(*SORTS.weights()), also=SORTS.reads()))


def high_street() -> World:
    """One street from west to east, with the heart in its middle."""
    world = new_world()
    make_street(world, (10, 150), (410, 150))
    put_heart(world, (210, 150))
    return world


def built_up(world: World) -> None:
    """Plots of 12 by 12 m along both sides of the street, all lived on, so that no lot is free. To the south
    a gap of 4 m is left between two of them, too narrow for a plot, through which a lane may pass."""
    with act(world) as tx:
        for north in (136.0, 152.2):
            for west in np.arange(12, 400, 12.0).tolist():
                west += 4 if north > 150 and west >= 204 else 0
                corners = (west, north), (west + 12, north), (west, north + 12), (west + 12, north + 12)
                frame = Frame(*corners)
                tx.add(Plot, geom=frame.part(), frame=frame, road=1)


def street_of(world: World) -> Road:
    return min(world.ask.standing(Road), key=lambda road: road.id)


def lay(world: World, project: DeadEnd = DEAD_END) -> Road:
    """Lays out a dead end to the best place that can be reached, as newcomers would."""
    going = project.goes_to(eyes_of(world))
    assert going
    chosen = chosen_for(world, going[0])
    with act(world) as tx:
        project.carry_out(tx, chosen)
    return max(world.ask.standing(Road), key=lambda road: road.id)


def chosen_for(world: World, target: Target) -> Chosen[Target]:
    actor = founded(world, PEOPLE)
    case = Case(eyes_of(world), Want(actor, PEOPLE.aims[0], 1.0), np.random.default_rng(1))
    return Chosen(case, target, actor, 0.0, Reason("household.dead_end"), np.random.default_rng(1))


# ---- Where


def test_it_leads_only_to_ground_with_room_round_it() -> None:
    world = high_street()
    with act(world) as tx:
        frame = Frame((200, 180), (212, 180), (200, 192), (212, 192))
        tx.add(Plot, geom=frame.part(), frame=frame, road=1)
    behind = DEAD_END.behind(world.ask)
    assert len(behind)
    plot = world.ask.standing(Plot)[0]
    metres = np.array([plot.geom.distance(Point(place)) for place in behind.places.middles.tolist()])
    assert metres.min() > DEAD_END.room
    assert (behind.depth <= DEAD_END.farthest).all()


# ---- How


def test_it_ends_blind_and_begins_there() -> None:
    world = high_street()
    road = lay(world)
    assert road.closed == 1
    assert road.title == "Dead-end lane"
    assert (road.setback, road.keep) == (DEAD_END.setback, DEAD_END.keep)
    street = street_of(world)
    start, end = road.geom.coords[0], road.geom.coords[-1]
    assert street.geom.distance(Point(end)) < 0.01  # it meets the street at its end
    assert street.geom.distance(Point(start)) > DEAD_END.gap - 5
    assert DEAD_END.shortest <= road.geom.length <= DEAD_END.longest


def test_one_may_branch_from_another_but_not_deeper_than_branches() -> None:
    world = high_street()
    first = lay(world)
    with act(world) as tx:
        tx.add(Road, geom=LineString([(0, 0), (0, 30)]), closed=2)
    deeper = max(world.ask.standing(Road), key=lambda road: road.id)
    assert DEAD_END.may_join(street_of(world))
    assert DEAD_END.may_join(first)
    assert not DEAD_END.may_join(deeper)


def test_it_never_goes_on_to_another_street() -> None:
    world = new_world()
    make_street(world, (10, 150), (410, 150))
    make_street(world, (10, 200), (410, 200))
    put_heart(world, (210, 150))
    road = lay(world)
    ends = [Point(road.geom.coords[0]), Point(road.geom.coords[-1])]
    streets = [road.geom for road in world.ask.standing(Road) if not road.closed]
    assert sum(min(street.distance(end) for street in streets) < 0.5 for end in ends) == 1


def test_it_is_not_laid_through_a_plot() -> None:
    world = high_street()
    with act(world) as tx:
        frame = Frame((200, 170), (212, 170), (200, 182), (212, 182))
        tx.add(Plot, geom=frame.part(), frame=frame, road=1)
    line = LineString([(206, 151), (206, 190)])
    assert DEAD_END.fault(world.ask, world.ask.ground(Ground), line) == "the dead end would cut into a plot"
    long = LineString([(300, 151), (300, 151 + DEAD_END.longest + 5)])
    found = DEAD_END.fault(world.ask, world.ask.ground(Ground), long)
    assert found and "longer than" in found


def test_its_lots_stand_near_it_and_one_closes_it() -> None:
    world = high_street()
    road = lay(world)
    lots = [lot for lot in world.ask.view(COURTYARDS.every_lot) if lot.street == road.id]
    assert lots
    # On the inside of a bend a lot comes nearer. It is not free then, if it comes into the room kept.
    metres = [road.geom.distance(lot.ground) for lot in lots]
    assert max(metres) == pytest.approx(DEAD_END.setback, abs=0.01)
    assert float(np.median(metres)) == pytest.approx(DEAD_END.setback, abs=0.01)
    end = road.geom.coords[0]
    assert any(np.hypot(*np.subtract(lot.frame.at(0.5, 0), end)) < DEAD_END.setback + 0.01 for lot in lots)


# ---- Who wants one


def test_newcomers_lay_one_out_when_no_free_place_would_do() -> None:
    world = high_street()
    built_up(world)
    cohort = founded(world, PEOPLE)
    arrive(world, cohort, 4)
    eyes = eyes_of(world)
    wants = [want for want in gather(eyes) if want.aim.name == "dead_end"]
    assert wants and wants[0].urgency > 0
    pursue(world, eyes, wants[0])
    assert [road.closed for road in world.ask.standing(Road)] == [0, 1]


def test_on_an_open_street_only_those_who_weigh_privacy_want_one() -> None:
    # Free lots along the street are nearer the heart. A dead end gives nothing else but quiet.
    for weight, wanted in ((0.0, False), (1.3, True)):
        home = replace(HOME, needs={**HOME.needs, "privacy": weight})
        aim = replace(PEOPLE.aims[0], when=few_free_places(home, DEAD_END, enough=1.0, margin=0.1))
        people = replace(PEOPLE, home=home, aims=(aim,))
        world = high_street()
        arrive(world, founded(world, people), 4)
        sorts = ActorSorts("a test", [people])
        eyes = Eyes(world.ask, Outlook(world, FIELDS.used_by(*sorts.weights()), also=sorts.reads()))
        assert bool([want for want in gather(eyes) if want.aim.name == "dead_end"]) is wanted


# ---- Privacy


def test_privacy_is_nought_on_a_street_and_grows_down_a_dead_end() -> None:
    world = high_street()
    road = lay(world)
    outlook = eyes_of(world).outlook
    middle = road.geom.interpolate(0.5, normalized=True)
    start = road.geom.coords[0]
    places = Places(
        [(100, 160), (middle.x, middle.y), start],
        [(100, 152.2), (middle.x, middle.y), start],
        [1, road.id, road.id],
    )
    on_street, half_way, deep = outlook.read("privacy", places, whose="a test").tolist()
    assert on_street == pytest.approx(0, abs=0.05)
    assert 0 < half_way < deep <= 1


def test_a_place_with_no_street_yet_has_it_by_its_distance_from_any_street() -> None:
    world = high_street()
    outlook = eyes_of(world).outlook
    places = Places([(200, 180), (200, 200)], [(200, 150), (200, 150)], [NEW_STREET, NEW_STREET])
    near, far = outlook.read("privacy", places, whose="a test").tolist()
    assert near == pytest.approx(1 - np.exp(-30 / 15), abs=0.1)
    assert far > near


def test_a_field_of_the_culture_comes_into_the_town() -> None:
    from tests.packs.dead_end_town import scenario
    from townkit.author.scenario import put_together

    assert isinstance(put_together(scenario).fields.find("privacy", "a test"), Privacy)
