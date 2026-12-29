"""Small shops: a row along a busy street, booths round a yard, and the trades that bid for each."""

from collections.abc import Sequence
from dataclasses import replace

import numpy as np
import pytest
from shapely import Point, box

from tests.common.river_people import STRIPS, TIMBER, household
from tests.common.test_found_compound import NAVE
from tests.model.small_world import act, crossroads
from tests.model.stand_ins import arrive, eyes_of, founded, respond
from townkit.common.centres import FAITH, TRADE
from townkit.common.consequences import built
from townkit.common.found_compound import FoundCompound, Yard, unserved
from townkit.common.households import Households, homes_agree, households
from townkit.common.kinds import Building, Compound, Market, Road, Stall
from townkit.common.shops import Booths, LetShops, ShopStreet, ShopTrade, empty_shops, empty_stalls
from townkit.kernel.change import Check
from townkit.kernel.reasons import Reason
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts, Aim, Body
from townkit.model.causes import at_least
from townkit.model.works import kept_ground_is_left_alone

CHECKS: Sequence[Check] = (homes_agree, kept_ground_is_left_alone)
PEOPLE = Households(name="household", title="household", home=household(None))

BY_THE_HEART = ShopTrade(
    name="mercer",
    use="mercer's shop",
    because="Cloth sells where everybody comes",
    share=0.5,
    needs={"near.heart": 20.0},
)
ANYWHERE = ShopTrade(name="cobbler", use="cobbler's shop", because="Shoes sell to all who pass", share=0.5)
LET = LetShops(because="The shop goes to who bids most", trades=(BY_THE_HEART, ANYWHERE), materials=(TIMBER,))
ROW = ShopStreet(because="Rents from shops", title="Market", form=STRIPS, centre_of=(TRADE,), short="Market")


def landlord(*aims: Aim) -> Body:
    return Body(name="lord", title="the lord", aims=aims)


LETTING = Aim(name="letting", project=LET, when=empty_shops(LET), patience=0.5)
LAYING_OUT = Aim(name="market", project=ROW, when=at_least(households, 1), patience=1)


def with_homes(count: int = 16) -> World:
    world = crossroads(checks=CHECKS)
    cohort = founded(world, PEOPLE)
    arrive(world, cohort, count)
    respond(world, ActorSorts("a test", [PEOPLE]))
    world.advance()
    return world


def stalls_along(world: World, lord: Actor, east: Sequence[float]) -> Market:
    """A market of the lord's, with a stall at each of these places on the north side of the busy street."""
    stalls = tuple(Stall(box(x - 1.5, 141, x + 1.5, 144), (x, 144.0), 0) for x in east)
    with world.act(by=lord.source, why=Reason("lord.market")) as tx:
        return tx.add(Market, title="Market", geom=box(min(east) - 2, 140, max(east) + 2, 146), stalls=stalls)
    raise AssertionError("the act gave up")


def shops_of(world: World) -> list[Building]:
    return [house for house in world.ask.standing(Building) if house.shop]


# ---- A row of shops along the busy street


def test_the_busy_street_by_the_heart_is_lined_with_shops_and_houses_in_the_way_go() -> None:
    world = with_homes()
    houses_before = {house.id for house in world.ask.standing(Building)}
    lord = founded(world, landlord(LAYING_OUT))
    respond(world, ActorSorts("a test", [PEOPLE, landlord(LAYING_OUT)]))
    [market] = world.ask.standing(Market)
    assert len(market.stalls) >= ROW.fewest and market.centre_of == (TRADE,)
    assert market.by == lord.source
    # Within a walk of the heart, along the busy street, on both sides, at the front of the plots.
    middles = np.array([stall.outline.centroid.coords[0] for stall in market.stalls])
    assert (abs(middles[:, 0] - 150) < ROW.reach + 5).all()
    assert (abs(abs(middles[:, 1] - 150) - STRIPS.setback - 1.5) < 1.5).all()
    assert (middles[:, 1] < 150).any() and (middles[:, 1] > 150).any()
    # No shop lies over another, nor over the lane.
    outlines = [stall.outline for stall in market.stalls]
    assert all(a.intersection(b).area < 0.25 for i, a in enumerate(outlines) for b in outlines[i + 1 :])
    # Houses at the front of the plots there went for it, and the plots that are left keep what is behind.
    gone = [world.ask.find(Building, one) for one in houses_before if world.ask.find(Building, one).end]
    assert gone and all(house.why and house.why.key == "lord.market.cleared" for house in gone)
    [told] = [one for one in world.history.acts if one.told]
    assert told.told and told.told.title.key == "lord.market.told"


def test_no_row_where_no_street_is_busy() -> None:
    world = crossroads(checks=CHECKS)
    lord = founded(world, landlord(LAYING_OUT))
    with act(world) as tx:
        for road in tx.ask.standing(Road):
            tx.change(road).through = 0
    assert lord
    respond(world, ActorSorts("a test", [landlord(LAYING_OUT)]), {})
    assert not world.ask.standing(Market)


# ---- Letting


def test_each_trade_gets_its_share_and_the_one_that_wants_the_heart_gets_the_shops_by_it() -> None:
    world = crossroads(checks=CHECKS)
    lord = founded(world, landlord(LETTING))
    market = stalls_along(world, lord, [130, 140, 160, 170, 240, 250, 270, 280])
    respond(world, ActorSorts("a test", [landlord(LETTING)]))
    shops = shops_of(world)
    assert len(shops) == 8 and not empty_stalls(world.ask, lord)
    by_trade = {name: [shop for shop in shops if shop.shop == name] for name in ("mercer", "cobbler")}
    assert [len(one) for one in by_trade.values()] == [4, 4]
    assert all(abs(shop.geom.centroid.x - 150) < 25 for shop in by_trade["mercer"])
    mercer = by_trade["mercer"][0]
    assert mercer.use == "mercer's shop" and mercer.plot == market.id and mercer.by == lord.source
    assert mercer.cause.key == "lord.letting.mercer"
    assert mercer.cause.decided and mercer.cause.decided.name == "near.heart"
    # Each stall knows its shop.
    standing = {shop.id for shop in shops}
    assert {stall.shop for stall in world.ask.find(Market, market.id).stalls} == standing


def test_once_every_trade_has_its_share_what_is_left_goes_to_who_bids_most() -> None:
    world = crossroads(checks=CHECKS)
    few = LetShops(
        because="The shop goes to who bids most",
        trades=(replace(BY_THE_HEART, share=0.25), replace(ANYWHERE, share=0.25)),
        materials=(TIMBER,),
    )
    aim = Aim(name="letting", project=few, when=empty_shops(few), patience=0.5)
    lord = founded(world, landlord(aim))
    stalls_along(world, lord, [130, 140, 160, 170])
    respond(world, ActorSorts("a test", [landlord(aim)]))
    assert len(shops_of(world)) == 4


def test_a_worn_shop_is_let_again_and_names_the_old_one() -> None:
    world = crossroads(checks=CHECKS)
    lord = founded(world, landlord(LETTING))
    market = stalls_along(world, lord, [130, 140])
    respond(world, ActorSorts("a test", [landlord(LETTING)]))
    first = shops_of(world)
    # Wear sees shops, as it sees houses.
    assert {shop.id for shop in first} <= {piece.id for piece in world.ask.view(built)}
    world.advance()
    with act(world) as tx:
        tx.end(tx.ask.find(Building, first[0].id))
    assert len(empty_stalls(world.ask, lord)) == 1
    respond(world, ActorSorts("a test", [landlord(LETTING)]))
    again = [shop for shop in shops_of(world) if shop.id not in {one.id for one in first}]
    assert len(again) == 1 and again[0].replaces == [first[0].id]
    assert again[0].geom.equals(first[0].geom) and again[0].plot == market.id


def test_nobody_lets_shops_that_another_made() -> None:
    world = crossroads(checks=CHECKS)
    lord = founded(world, landlord(LETTING))
    other = Body(name="abbey", title="the abbey")
    abbey = founded(world, other)
    stalls_along(world, abbey, [130, 140])
    respond(world, ActorSorts("a test", [landlord(LETTING), other]))
    assert not shops_of(world) and lord.source != abbey.source


def test_with_no_empty_shop_nothing_is_wanted() -> None:
    world = crossroads(checks=CHECKS)
    lord = founded(world, landlord(LETTING))
    stalls_along(world, lord, [130, 140, 160])
    eyes = eyes_of(world, ActorSorts("a test", [landlord(LETTING)]))
    assert empty_shops(LET).look(eyes, lord).times == 3
    respond(world, ActorSorts("a test", [landlord(LETTING)]))
    eyes = eyes_of(world, ActorSorts("a test", [landlord(LETTING)]))
    assert empty_shops(LET).look(eyes, lord).size == 0


def test_a_trade_whose_shares_add_up_to_more_than_all_is_refused() -> None:
    with pytest.raises(ValueError, match="more than 1"):
        LetShops(
            because="x",
            trades=(BY_THE_HEART, replace(ANYWHERE, name="other", share=0.6)),
            materials=(TIMBER,),
        )


# ---- Booths round a yard


def test_a_compound_may_have_booths_round_the_inside_of_its_yard() -> None:
    world = with_homes()
    hall = FoundCompound(
        because="Merchants need a court",
        title="Hall",
        form=STRIPS,
        buildings=(NAVE,),
        yard=Yard(width=(42, 46), depth=(40, 44)),
        shops=Booths(),
        centre_of=(FAITH,),
        needs={"near.heart": 3.0, "steepness": -9.0},
    )
    body = Body(
        name="guild",
        title="the guild",
        aims=(
            Aim(name="hall", project=hall, when=unserved(hall, serves=10)),
            Aim(name="letting", project=LET, when=empty_shops(LET), patience=0.5),
        ),
    )
    founded(world, body)
    respond(world, ActorSorts("a test", [PEOPLE, body]))
    [compound] = world.ask.standing(Compound)
    assert len(compound.stalls) >= 6
    [nave] = [house for house in world.ask.standing(Building) if house.plot == compound.id]
    for stall in compound.stalls:
        assert compound.geom.contains(stall.outline)
        assert stall.outline.distance(nave.geom) >= 1.4
        assert compound.geom.contains(Point(stall.front))
    # They are let in the next turn, for the want was not there when the guild looked round.
    world.advance()
    respond(world, ActorSorts("a test", [PEOPLE, body]))
    assert {house.plot for house in shops_of(world)} == {compound.id}


def test_booths_need_a_yard() -> None:
    with pytest.raises(ValueError, match="no yard"):
        FoundCompound(because="x", title="Hall", form=STRIPS, buildings=(NAVE,), shops=Booths())
