"""Draws belong to an owner and a purpose, and to nothing else. The kinds here are planted ones."""

from dataclasses import dataclass
from itertools import combinations

import pytest
from shapely import Point, Polygon, box

from townkit.kernel.chance import Chance, number_from
from townkit.kernel.clock import Clock
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Record, Source, record
from townkit.kernel.store import Entry
from townkit.kernel.world import World

RAIN = Source(Mover.PROCESS, "the rain")
WET = Reason("spring.wet")
FLOOD = [0.36336072276644693, 0.3443385716039289]
SPRING = [0.7586853709652175, 0.8567121080468346]


@record("spring")
class Spring(Record[Polygon]):
    pass


@record("well")
class Well(Record[Point]):
    pass


@dataclass(slots=True, kw_only=True, eq=False, repr=False)
class Band(Group):
    pass


@dataclass
class Plain:
    width: float = 800.0
    height: float = 600.0


def new_world(seed: int = 3) -> World:
    return World(Plain(), Clock(first=1200, last=1300, step=5), seed)


def square(west: float) -> Polygon:
    return box(west, 0, west + 10, 10)


def add_spring(world: World, west: float) -> Spring:
    with world.act(by=RAIN, why=WET) as tx:
        tx.add(Spring, geom=square(west))
    return world.ask.ever(Spring)[-1]


def add_band(world: World, name: str) -> Band:
    with world.act(by=RAIN, why=WET) as tx:
        tx.add(Band, name=name)
    return world.ask.ever(Band)[-1]


def draws(world: World, owner: Entry | str, purpose: str = "colour") -> list[float]:
    return world.rng(owner, purpose).random(3).tolist()


# ---- The same names, the same draws


def test_the_draws_are_the_same_in_every_run() -> None:
    # Written down once. They would differ between runs if `hash` had a part in them.
    assert Chance(3).rng("flood", "date").random(2).tolist() == pytest.approx(FLOOD, abs=1e-15)
    world = new_world()
    assert draws(world, add_spring(world, 20))[:2] == pytest.approx(SPRING, abs=1e-15)


def test_seed_owner_and_purpose_each_make_another_stream() -> None:
    world = new_world()
    some = [
        draws(world, "flood"),
        draws(world, "flood", "date"),
        draws(world, "frost"),
        draws(new_world(seed=4), "flood"),
    ]
    assert all(one != other for one, other in combinations(some, 2))


def test_names_that_look_alike_when_joined_are_kept_apart() -> None:
    names = [("a", "bc"), ("ab", "c"), ("abc",), ("a", "b", "c"), ("a, b", "c"), ('a", "b', "c")]
    numbers = [("7",), (7,), (7, 1), (71,), ("7", "1")]
    found = {number_from(3, one) for one in [*names, *numbers]}
    assert len(found) == len(names) + len(numbers)
    assert number_from(31, ("a",)) != number_from(3, (1, "a"))


# ---- Asking again


def test_a_stream_goes_on_when_it_is_asked_for_again() -> None:
    chance = Chance(3)
    each_turn = [chance.rng("flood", "strikes").random() for _ in range(5)]
    assert len(set(each_turn)) == 5
    assert each_turn == Chance(3).rng("flood", "strikes").random(5).tolist()


def test_an_act_that_is_given_up_does_not_give_its_draws_back() -> None:
    world = new_world()
    spring = add_spring(world, 0)
    tried: list[float] = []
    for _ in range(2):
        with world.act(by=RAIN, why=WET) as tx:
            tried.append(world.rng(spring, "depth").random())
            tx.give_up("too deep")
    assert tried[0] != tried[1]


# ---- What names a thing


def test_one_more_thing_leaves_the_draws_of_the_others_alone() -> None:
    without, more = new_world(), new_world()
    add_spring(more, 500)
    add_band(more, "The others")
    for one, same in (
        (add_spring(without, 20), add_spring(more, 20)),
        (add_band(without, "The first"), add_band(more, "The first")),
    ):
        assert one.id != same.id
        assert draws(without, one) == draws(more, same)


def test_an_id_that_is_used_again_brings_no_draws_with_it() -> None:
    world = new_world()
    undone: list[Spring] = []
    before: list[float] = []
    with world.act(by=RAIN, why=WET) as tx:
        undone.append(tx.add(Spring, geom=square(0)))
        before += draws(world, undone[0])
        tx.give_up("no")
    spring = add_spring(world, 50)
    after = draws(world, spring)
    assert spring.id == undone[0].id
    assert after != before
    # The same as in a world where the act was never tried.
    other = new_world()
    assert draws(other, add_spring(other, 50)) == after


def test_a_thing_keeps_its_stream_when_it_gets_another_shape() -> None:
    world, still = new_world(), new_world()
    spring = add_spring(world, 0)
    world.advance()
    with world.act(by=RAIN, why=WET) as tx:
        tx.reshape(spring, box(0, 0, 5, 5))
    assert draws(world, spring) == draws(still, add_spring(still, 0))


def test_things_that_were_born_alike_do_not_share_a_stream() -> None:
    world = new_world()
    owners: list[Entry | str] = [
        add_spring(world, 0),
        add_spring(world, 0),
        add_band(world, "spring"),
        add_band(world, "spring"),
        "spring",
    ]
    assert all(one != other for one, other in combinations([draws(world, owner) for owner in owners], 2))


def test_kind_place_and_year_each_name_a_thing() -> None:
    world = new_world()
    owners: list[Entry] = [add_spring(world, 0), add_spring(world, 1)]
    with world.act(by=RAIN, why=WET) as tx:
        tx.add(Well, geom=Point(0, 0))
        tx.add(Spring, geom=square(0), start=1195)
    owners += world.ask.ever(Record)[2:]
    assert len(owners) == 4
    assert all(one != other for one, other in combinations([draws(world, owner) for owner in owners], 2))


def test_a_fixed_stream_begins_anew_each_time_and_a_view_may_use_it() -> None:
    world, other = new_world(), new_world()
    add_spring(other, 500)
    spring, same = add_spring(world, 0), add_spring(other, 0)
    first = world.ask.draws_of(spring, "lots").random(3).tolist()
    draws(world, spring, "lots")
    assert world.ask.draws_of(spring, "lots").random(3).tolist() == first
    assert other.ask.draws_of(same, "lots").random(3).tolist() == first
    assert world.ask.draws_of(spring, "taste").random(3).tolist() != first
    assert draws(world, spring, "lots") != first
