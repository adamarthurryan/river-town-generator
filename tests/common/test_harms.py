"""Blows: a fire that spreads through what is built, an earthquake and a storm that see the ground only, what
gives way in them, and who builds again (task 5.4)."""

from dataclasses import replace

import numpy as np
import pytest
from shapely import box

from packs.sites.harbour import Exposed, Exposure, Storm
from tests.common.first_roads import small_land
from tests.common.river_people import STRIPS, WEAR, people_of, river_town
from tests.ground.hand_made_sites import SMALL, island
from tests.model.small_world import act, add_plot, crossroads, land
from tests.model.stand_ins import arrive, founded, look, respond
from townkit.common.build_house import BuildHouse, FrontHouse
from townkit.common.consequences import IN_A_TOWN
from townkit.common.harms import Earthquake, Fire
from townkit.common.households import AfterBlow, Household, WithoutHouse, home_of
from townkit.common.kinds import Building, Damage, OldWall, Ruin
from townkit.common.materials import Material, chances, salvage
from townkit.common.take_plot import TakePlot
from townkit.ground.field import Places, Sight
from townkit.ground.process import Falls, Harm, Struck
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts
from townkit.model.fabric import Fabric, Piece
from townkit.model.outlook import Held

TIMBER = Material(name="timber", burns=True, after_loss=0.0)
"""Nobody who lost a house to a fire builds of it again: so a test can tell."""
STONE = Material(name="stone")
EARTH = Material(name="earth", weak=True)
THE_FIRE = Fire(each_year=1000, share=(1.0, 1.0))
"""It comes in the first turn it may, and takes all it can reach."""


def in_the_year(passed: int = 5, now: int = 1050) -> Clock:
    return Clock(first=now - passed, last=9999, step=passed, turns=1)


def row(*places: tuple[float, float], material: str = "timber") -> tuple[Piece, ...]:
    return tuple(
        Piece(number, box(east - 4, south - 4, east + 4, south + 4), material, 1000, None)
        for number, (east, south) in enumerate(places, start=1)
    )


def burnt(fire: Fire, fabric: Fabric, seed: int = 1) -> set[int]:
    state = fire.begin(fabric, np.random.default_rng(seed))
    found: set[int] = set()
    for falls in fire.step(state, fabric, in_the_year(), np.random.default_rng(seed)):
        assert isinstance(falls, Falls)
        assert falls.struck == Struck("burns", fire.others, fire.scar)
        found |= set(falls.chances)
    return found


# ---- The fire


def test_a_fire_does_not_cross_water() -> None:
    # Two houses north of the stream, and three south of it.
    pieces = row((100, 8), (120, 8), (100, 70), (120, 70), (140, 70))
    fabric = Fabric(land().ground, pieces)
    seen = {frozenset(burnt(THE_FIRE, fabric, seed)) for seed in range(12)}
    assert seen == {frozenset({1, 2}), frozenset({3, 4, 5})}


def test_a_fire_does_not_cross_a_closed_wall() -> None:
    pieces = row((100, 100), (120, 100), (200, 100), (220, 100))
    inside = box(80, 80, 140, 120)
    fabric = Fabric(land().ground, pieces, enclosed=inside)
    seen = {frozenset(burnt(THE_FIRE, fabric, seed)) for seed in range(12)}
    assert seen == {frozenset({1, 2}), frozenset({3, 4})}


def test_a_fire_begins_where_it_is_likeliest_and_reaches_furthest_downwind() -> None:
    pieces = row(*[(60.0 + 20 * number, 150.0) for number in range(10)])
    likely = np.zeros(10)
    likely[0] = 1.0
    fabric = Fabric(land().ground, pieces, scores=lambda: likely)
    fire = replace(THE_FIRE, share=(0.3, 0.3), among=1, weighs={"density": 1.0})
    for seed in range(8):
        found = burnt(fire, fabric, seed)
        assert 1 in found
        assert len(found) == 3


def test_a_fire_comes_only_in_its_years_to_a_town_large_enough_and_once() -> None:
    fabric = Fabric(land().ground, row((100, 100), (120, 100)))
    assert not burnt(replace(THE_FIRE, earliest=1100), fabric)
    assert not burnt(replace(THE_FIRE, latest=1000), fabric)
    assert not burnt(replace(THE_FIRE, houses=3), fabric)
    state = THE_FIRE.begin(fabric, np.random.default_rng(1))
    rng = np.random.default_rng(1)
    first = list(THE_FIRE.step(state, fabric, in_the_year(), rng))
    again = list(THE_FIRE.step(state, fabric, in_the_year(), rng))
    assert (len(first), len(again)) == (1, 0)


# ---- What gives way, and the scar


def houses_of(world: World, *built_of: tuple[tuple[float, float], str]) -> list[Building]:
    with act(world) as tx:
        houses = []
        for middle, material in built_of:
            plot = add_plot(tx, middle)
            east, south = middle
            outline = box(east - 4, south - 4, east + 4, south + 4)
            houses.append(
                tx.add(Building, geom=outline, plot=plot.id, material=material, use="house", floors=1)
            )
        return houses
    raise AssertionError("the act gave up")


def strike(world: World, harm: Harm | Falls) -> None:
    rules = replace(IN_A_TOWN, materials=(TIMBER, STONE, EARTH))
    with world.act(by=Source(Mover.PROCESS, "the great fire"), why=Reason("fire")) as tx:
        rules.harmed(world, tx, harm, THE_FIRE)


def test_what_burns_falls_and_of_the_rest_some_and_the_ground_shows_it() -> None:
    world = crossroads()
    timber = houses_of(world, *[((60.0 + 12 * number, 200.0), "timber") for number in range(10)])
    stone = houses_of(world, *[((60.0 + 12 * number, 240.0), "stone") for number in range(30)])
    strike(world, Falls({house.id: 1.0 for house in [*timber, *stone]}, Struck("burns", 0.5, 25)))
    standing = {house.id for house in world.ask.standing(Building)}
    assert not standing & {house.id for house in timber}
    assert 5 < len(standing) < 25
    fell = [house for house in world.ask.ever(Building) if house.end]
    assert {house.gave_way for house in fell} == {"burns"}
    scars = world.ask.standing(Damage)
    assert {scar.end for scar in scars} == {world.year + 25}
    assert {scar.title for scar in scars} == {THE_FIRE.because}
    assert any(scar.geom.contains(timber[0].geom) for scar in scars)


def test_an_earthquake_brings_down_the_weak_first_and_leaves_what_it_does_not_reach() -> None:
    world = crossroads()
    earth = houses_of(world, *[((60.0 + 12 * number, 200.0), "earth") for number in range(10)])
    stone = houses_of(world, *[((60.0 + 12 * number, 240.0), "stone") for number in range(10)])
    force = np.zeros(land().ground.elevation.shape)
    force[land().ground.cell_at((150, 200))[0]] = 1.0  # one row of cells, through the houses of earth
    strike(world, Harm(force, Struck("weak", 0.3, 0)))
    standing = {house.id for house in world.ask.standing(Building)}
    assert not standing & {house.id for house in earth}
    assert {house.id for house in stone} <= standing
    assert not world.ask.standing(Damage)


def test_what_falls_of_age_is_no_blow() -> None:
    world = crossroads()
    [house] = houses_of(world, ((100.0, 200.0), "timber"))
    strike(world, Falls({house.id: 1.0}))
    assert world.ask.find(Building, house.id).gave_way is None


def test_the_earthquake_of_the_vocabulary_reaches_a_share_and_more_on_slopes() -> None:
    ground = land().ground
    quake = Earthquake(each_year=1000, odds=1.0, share=(0.3, 0.3))
    state = quake.begin(ground, np.random.default_rng(1))
    [harm] = quake.step(state, ground, in_the_year(), np.random.default_rng(1))
    level, steep = np.argmin(ground.slope + ground.water), np.argmax(ground.slope)
    assert harm.force.flat[level] == pytest.approx(0.3)
    assert harm.force.flat[steep] > 0.3
    assert not harm.force[ground.water].any()
    assert harm.struck == Struck("weak", 0.3, 25.0)


def test_a_storm_reaches_the_low_shore_and_not_the_high_ground() -> None:
    ground = island().make(seed=1, size=SMALL).ground
    exposure = Exposure().of(ground)
    assert exposure[ground.water].max() == 0
    assert exposure.max() > 0.5
    storm = Storm(each_year=1000, odds=1.0, level=(0.6, 0.6))
    state = storm.begin(ground, np.random.default_rng(1))
    [harm] = storm.step(state, ground, in_the_year(), np.random.default_rng(1))
    reached = harm.force > 0
    assert reached.any()
    assert (exposure[reached] >= 0.6 - storm.chance).all()
    assert harm.struck == Struck("", 0.75, 20.0)
    assert harm.takes is not None
    taken = harm.takes > 0
    assert taken.any() and not taken[ground.water].any()
    assert (exposure[taken] >= storm.takes_above - storm.takes_chance).all()
    assert set(np.unique(harm.takes[taken]).tolist()) <= {float(harm.takes.max())}
    assert storm.takes[0] <= harm.takes.max() <= storm.takes[1]
    field = Exposed()
    middle_of_the_island = Places([(210.0, 150.0)])
    assert field.at(Sight(field, ground, Held({})), middle_of_the_island)[0] == pytest.approx(0)


# ---- Who builds again


FIRE_HOUSE = BuildHouse(because="Built again", form=FrontHouse(), materials=(TIMBER, STONE))
FIRE_PEOPLE = replace(
    people_of(TakePlot(because="Room", form=STRIPS, house=FIRE_HOUSE, needs={"near.heart": 1.0})),
    rebuild=0.01,
)


def test_a_household_whose_house_burnt_builds_again_by_a_want_of_its_own_and_not_in_timber() -> None:
    world = crossroads()
    sorts = ActorSorts("a test", [FIRE_PEOPLE])
    cohort = founded(world, FIRE_PEOPLE)
    arrive(world, cohort, 6)
    respond(world, sorts)
    houses = world.ask.standing(Building)
    assert len(houses) == 6
    world.advance()
    strike(world, Falls({house.id: 1.0 for house in houses}, Struck("burns", 1.0, 0)))
    assert not world.ask.standing(Building)
    after, plain = AfterBlow(rebuild=0.01), WithoutHouse()
    eyes = look(world)
    assert len(after.look(eyes, cohort).members) == 6
    assert not plain.look(eyes, cohort).members
    rebuild = [aim for aim in FIRE_PEOPLE.every_aim() if aim.name == "rebuild"]
    assert [getattr(aim.when, "rebuild", None) for aim in rebuild] == [0.01]
    assert not AfterBlow(rebuild=1e9).look(eyes, cohort).members
    respond(world, sorts)
    again = world.ask.standing(Building)
    assert len(again) == 6
    assert {house.material for house in again} == {"stone"}
    assert {house.cause.key for house in again} == {"household.rebuild"}
    for one in world.ask.standing(Household):
        assert home_of(world.ask, one)


def test_a_blow_that_takes_people_empties_the_homes_where_it_reaches_and_tells_how_many() -> None:
    world = crossroads()
    sorts = ActorSorts("a test", [FIRE_PEOPLE])
    cohort = founded(world, FIRE_PEOPLE)
    arrive(world, cohort, 6)
    respond(world, sorts)
    world.advance()
    ground = land().ground
    homes = {one.id: home_of(world.ask, one) for one in world.ask.standing(Household)}
    first = next(iter(homes.values()))
    assert first
    takes = np.zeros(ground.elevation.shape)
    middle = first.geom.centroid
    takes[ground.cell_at((middle.x, middle.y))] = 1.0
    nothing = np.zeros(ground.elevation.shape)
    strike(world, Harm(nothing, Struck(others=0.0), takes))
    left = {one.id for one in world.ask.standing(Household)}
    assert 1 <= len(homes) - len(left) < 6
    assert first.id not in {home.id for one, home in homes.items() if one in left and home}
    assert len(world.ask.standing(Building)) == 6
    with pytest.raises(ValueError, match="takes"):
        Harm(nothing, takes=takes * 2)


def test_after_a_blow_what_gave_way_is_shunned_and_ruins_are_quarried() -> None:
    ground = land().ground
    place = (200.0, 100.0)
    assert chances((TIMBER, STONE), {}, ground, place, 0.0, shunned="burns") == [0.0, 1.0]
    assert chances((TIMBER, STONE), {}, ground, place, 0.0, shunned="") == [1.0, 1.0]
    with pytest.raises(ValueError, match="no weakness"):
        TIMBER.has("rots")
    dug = Material(name="ashlar", rock="stone", carry=100, imported=0.06)
    world = crossroads()
    assert salvage(world.ask, dug, place) == 0
    with act(world) as tx:
        tx.add(Ruin, geom=box(190, 90, 210, 110), title="A ruin", material="ashlar")
        tx.add(OldWall, geom=box(0, 0, 1, 1).exterior, title="An old wall", material="brick")
    assert salvage(world.ask, dug, place) == pytest.approx(1)
    assert salvage(world.ask, dug, (300.0, 100.0)) == pytest.approx(np.exp(-1), abs=0.01)
    assert salvage(world.ask, TIMBER, place) == 0
    assert dug.supply(ground, place, salvage(world.ask, dug, place)) == pytest.approx(1)


def test_in_a_town_a_fire_begins_where_its_fields_say_and_those_who_lost_their_houses_build_again() -> None:
    fire = Fire(each_year=1000, earliest=1060, latest=1060, weighs={"density": 1.0}, share=(0.5, 0.5))
    run = river_town(small_land(), 1, 30, years=60, steady=40, on_fabric=(fire, WEAR))
    ask = run.world.ask
    run.until(1055)
    assert not any(run.fabric(fire).likely == 0) and not ask.standing(Damage)
    run.until(1060)
    fell = [house for house in ask.ever(Building) if house.why and house.why.key == "fire"]
    assert len(fell) > 5
    assert ask.standing(Damage)
    run.to_the_end()
    again = [house for house in ask.ever(Building) if house.cause.key.startswith("household.rebuild")]
    before = [ask.find(Building, house.replaces[0]) for house in again]
    assert {house.why.key for house in before if house.why} == {"fire"}
    assert len(again) >= len(fell) - 3
