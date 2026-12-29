"""Compounds: one is founded, with a yard or without, buys what is in the way, and is a centre of its kind."""

from collections.abc import Sequence

import numpy as np
import pytest
from shapely import Point

from tests.common.river_people import STRIPS, TIMBER, household
from tests.model.small_world import act, crossroads, found_centre
from tests.model.stand_ins import arrive, founded, respond
from townkit.common.centres import FAITH
from townkit.common.consequences import built
from townkit.common.fields import fields_of_every_town
from townkit.common.found_compound import CompoundBuilding, FoundCompound, Yard, unserved
from townkit.common.households import Emission, Household, Households, emitted_fields, home_of, homes_agree
from townkit.common.kinds import Building, Compound, Plot, Road
from townkit.common.take_plot import Buys, TakePlot
from townkit.common.wear import Material, Wear
from townkit.ground.field import Places
from townkit.kernel.change import Check
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts, Aim, Body
from townkit.model.causes import Eyes
from townkit.model.fields import Fields
from townkit.model.outlook import Outlook
from townkit.model.works import kept_ground_is_left_alone

CHECKS: Sequence[Check] = (homes_agree, kept_ground_is_left_alone)
NAVE = CompoundBuilding(use="church", material="stone", parts=((0, 0, 18, 9.5), (12.5, 0, 8, 6)))
SANCTITY = Emission(name="sanctity", measures="Churches nearby", strength=1.0, reach=170.0)


def church(**given: object) -> FoundCompound:
    """It wants to be at the heart, whatever that costs, unless it is given a price."""
    numbers: dict[str, object] = {
        "because": "A place to pray",
        "title": "Church",
        "names": ("St Mary's",),
        "form": STRIPS,
        "buildings": (NAVE,),
        "yard": Yard(width=(42, 46), depth=(40, 44)),
        "buys": Buys(because="Bought for a churchyard", most=5, price=0.0),
        "centre_of": (FAITH,),
        "emits": (SANCTITY,),
        "facing": 90.0,
        "needs": {"near.heart": 50.0, "steepness": -9.0},
        "told": "A church is founded",
        "short": "Church",
    }
    return FoundCompound(**(numbers | given))  # pyright: ignore[reportArgumentType]


PEOPLE = Households(name="household", title="household", home=household(None))


def parish(project: FoundCompound) -> Body:
    when = unserved(project, serves=10)
    return Body(name="parish", title="the parish", aims=(Aim(name="worship", project=project, when=when),))


def with_homes(count: int = 16) -> tuple[World, Actor]:
    """Households have taken the plots along the streets by the heart."""
    world = crossroads(checks=CHECKS)
    cohort = founded(world, PEOPLE)
    arrive(world, cohort, count)
    respond(world, ActorSorts("a test", [PEOPLE]))
    world.advance()
    return world, cohort


def founds(world: World, project: FoundCompound) -> tuple[Compound, Actor]:
    body = founded(world, parish(project))
    respond(world, ActorSorts("a test", [PEOPLE, parish(project)]))
    [compound] = world.ask.standing(Compound)
    return compound, body


# ---- With a yard


def test_a_church_buys_the_plots_in_its_way_and_who_sold_wants_a_home_again() -> None:
    world, _ = with_homes()
    compound, body = founds(world, church())
    assert 1 <= len(compound.replaces) <= 5
    assert compound.geom.distance(Point(150, 150)) < 10
    assert (compound.title, compound.centre_of, compound.emits) == ("St Mary's", (FAITH,), (SANCTITY,))
    gone = [world.ask.find(Plot, one) for one in compound.replaces]
    assert all(plot.why and plot.why.key == "parish.worship.bought" for plot in gone)
    without = [one for one in world.ask.standing(Household) if home_of(world.ask, one) is None]
    assert len(without) == sum(1 for plot in gone if plot.empty)
    # Its buildings stand in its yard, and no plot is left in it.
    [nave] = [house for house in world.ask.standing(Building) if house.plot == compound.id]
    assert compound.geom.contains(nave.geom) and nave.use == "church"
    assert all(plot.geom.intersection(compound.geom).area < 1 for plot in world.ask.standing(Plot))
    # The parish has its seat in it, and the founding is told.
    assert world.ask.find(Actor, body.id).seat == compound.id
    [told] = [one for one in world.history.acts if one.told]
    assert told.told and told.told.title.key == "parish.worship.told"
    # Those who sold find a home in the next turn, elsewhere.
    world.advance()
    with act(world) as tx:
        tx.end(body)  # or it would found another, and buy more
    respond(world, ActorSorts("a test", [PEOPLE]))
    assert all(home_of(world.ask, one) for one in world.ask.standing(Household))


def test_without_the_right_to_buy_it_bends_round_every_plot() -> None:
    world, _ = with_homes()
    compound, _ = founds(world, church(buys=None))
    assert compound.replaces == []
    assert all(plot.geom.intersection(compound.geom).area < 1 for plot in world.ask.standing(Plot))
    assert all(home_of(world.ask, one) for one in world.ask.standing(Household))


def test_a_price_keeps_it_off_built_ground_if_free_ground_scores_nearly_as_well() -> None:
    world, _ = with_homes()
    price = Buys(because="Bought for a churchyard", most=5, price=100.0)
    compound, _ = founds(world, church(buys=price, needs={"near.heart": 3.0, "steepness": -9.0}))
    assert compound.replaces == []


def test_the_buildings_face_the_bearing_they_are_given() -> None:
    world, _ = with_homes(2)
    compound, _ = founds(world, church(facing=0.0))
    [nave] = [house for house in world.ask.standing(Building) if house.plot == compound.id]
    west, north, east, south = nave.geom.bounds
    assert south - north > east - west  # It faces north, so it is longer from north to south.


# ---- Without a yard


def test_without_a_yard_its_ground_is_cut_round_its_buildings_with_a_corner_on_the_street() -> None:
    world, _ = with_homes()
    mosque = church(yard=None, ground="paved", facing=None, buys=Buys(because="Given", most=4, price=0.0))
    compound, _ = founds(world, mosque)
    [hall] = [house for house in world.ask.standing(Building) if house.plot == compound.id]
    assert compound.ground == "paved"
    assert compound.geom.buffer(0.01).contains(hall.geom)
    assert compound.geom.area < 2 * hall.geom.area
    street = world.ask.find(Road, compound.road)
    assert compound.geom.distance(street.geom) < STRIPS.setback + 1
    assert all(plot.geom.intersection(hall.geom).area < 1 for plot in world.ask.standing(Plot))


# ---- Why it is wanted


def eyes_of(world: World, project: FoundCompound) -> Eyes:
    return Eyes(world.ask, Outlook(world, Fields([]), also=project.reads))


def test_households_are_unserved_while_there_is_no_centre_and_beyond_what_one_serves() -> None:
    world, _ = with_homes(16)
    project = church()
    body = founded(world, parish(project))
    homes = sum(plot.is_lived_on for plot in world.ask.standing(Plot))
    cause = unserved(project, serves=10)
    assert cause.look(eyes_of(world, project), body).size == pytest.approx(homes / 10)
    # One centre serves 10 of them. Fewer than that unserved is a smaller lack, which waits longer.
    found_centre(world, (150, 120), FAITH)
    assert cause.look(eyes_of(world, project), body).size == pytest.approx((homes - 10) / 10)
    assert unserved(project, serves=100).look(eyes_of(world, project), body).size == 0


def test_households_beyond_the_reach_of_a_walk_are_unserved_however_many_a_centre_serves() -> None:
    world, _ = with_homes(16)
    project = church()
    body = founded(world, parish(project))
    found_centre(world, (380, 150), FAITH)
    homes = sum(plot.is_lived_on for plot in world.ask.standing(Plot))
    near = unserved(project, serves=100, reach=1000).look(eyes_of(world, project), body)
    far = unserved(project, serves=100, reach=100).look(eyes_of(world, project), body)
    assert (near.size, far.size) == (0, pytest.approx(homes / 100))


def test_one_for_the_whole_town_is_wanted_until_it_stands_and_then_nobody_is_unserved() -> None:
    world, _ = with_homes(16)
    project = church()
    body = founded(world, parish(project))
    homes = sum(plot.is_lived_on for plot in world.ask.standing(Plot))
    cause = unserved(project, most=1, reach=100)
    assert cause.look(eyes_of(world, project), body).size == pytest.approx(homes / 160)
    found_centre(world, (380, 150), FAITH)
    assert cause.look(eyes_of(world, project), body).size == 0


def test_a_cause_for_a_compound_that_is_a_centre_of_no_kind_is_refused_with_what_to_do() -> None:
    with pytest.raises(ValueError, match=r"is a centre of no kind.*Give it one: `centre_of=\(FAITH,\)`"):
        unserved(church(centre_of=()))


# ---- What it gives off, and what it is not


def test_what_a_compound_gives_off_is_a_field_from_where_it_stands() -> None:
    sorts = [PEOPLE, parish(church())]
    [field] = emitted_fields(sorts, [one.name for one in fields_of_every_town()])
    assert field.name == "sanctity"
    world, _ = with_homes(2)
    compound, _ = founds(world, church())
    middle = compound.geom.centroid
    here = Places([(middle.x, middle.y), (middle.x + 170, middle.y)])
    assert np.allclose(Outlook(world, Fields([field])).read("sanctity", here), [1, np.exp(-1)], atol=1e-6)


def test_the_buildings_of_a_compound_do_not_wear() -> None:
    world, _ = with_homes(16)
    compound, _ = founds(world, church())
    houses = {piece.id for piece in world.ask.view(built)}
    assert houses and all(world.ask.find(Building, one).plot != compound.id for one in houses)


def test_a_building_of_a_material_that_is_not_known_is_refused() -> None:
    sorts = ActorSorts("a test", [PEOPLE, parish(church())])
    with pytest.raises(LookupError, match="the material 'stone'"):
        Wear(because="Worn out", materials=(TIMBER,)).check_materials(sorts)
    stone = Material(name="stone", lasts=(140, 320))
    Wear(because="Worn out", materials=(TIMBER, stone)).check_materials(sorts)


def test_a_household_buys_one_plot() -> None:
    with pytest.raises(ValueError, match="a household buys one plot"):
        TakePlot(
            because="A place",
            form=STRIPS,
            house=household().house,
            buys=Buys(because="Sold", most=3),
        )


def test_its_sentences_are_those_it_was_given() -> None:
    sentences = ActorSorts("a test", [parish(church())]).sentences()
    assert sentences["parish.worship.told"] == "A church is founded"
    assert sentences["parish.worship.bought"] == "Bought for a churchyard"
    assert sentences["parish.worship.short"] == "Church"
