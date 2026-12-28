"""What nature, fire and wear are handed, and what they may give back."""

from collections.abc import Iterable
from dataclasses import fields, replace

import numpy as np
import pytest
from shapely import box

from tests.ground.hand_made_sites import valley
from tests.model.small_world import land
from tests.model.toy_times import Earthquake, Fire, RestlessBank, Undercut, Wear
from townkit.ground.ground import GroundChange
from townkit.ground.process import Falls, Harm, happens
from townkit.kernel.clock import Clock
from townkit.model.fabric import Fabric, Piece


def in_the_year(passed: int, now: int = 1050) -> Clock:
    """So many years after the turn before."""
    return Clock(first=now - passed, last=9999, step=passed, turns=1)


def pieces(*wests: float, since: int = 1000, left: int | None = None) -> tuple[Piece, ...]:
    return tuple(
        Piece(number, box(west, 0, west + 8, 8), "timber", since, left)
        for number, west in enumerate(wests, start=1)
    )


def test_what_happens_by_chance_does_not_hang_on_the_length_of_a_turn() -> None:
    def share(step: int) -> float:
        """Of the runs of 20 years, those in which it came at least once."""
        rng = np.random.default_rng(1)
        clock = in_the_year(step)
        return float(
            np.mean([any(happens(rng, clock, 0.05) for _ in range(20 // step)) for _ in range(4000)])
        )

    assert share(5) == pytest.approx(1 - np.exp(-1), abs=0.03)
    assert share(20) == pytest.approx(share(5), abs=0.03)


def test_a_site_lists_its_processes_and_begins_with_none() -> None:
    assert valley().processes == ()
    restless = replace(valley(), processes=(RestlessBank(),))
    assert [process.name for process in restless.processes] == ["restless_bank"]


def test_the_bank_gives_way_again_and_again_from_the_ground_alone() -> None:
    process, ground = RestlessBank(), land().ground
    rng = np.random.default_rng(3)
    state = process.begin(ground, rng)
    assert state == Undercut(0)
    lost = 0.0
    for _ in range(60):
        for change in process.step(state, ground, in_the_year(5), rng):
            assert isinstance(change, GroundChange)
            assert change.before is ground
            lost += change.lost.area
            ground = change.after
    assert lost > 1000
    assert ground.water.sum() > land().ground.water.sum()


@pytest.mark.parametrize("force", [-0.1, 1.1, np.nan])
def test_a_force_is_a_chance(force: float) -> None:
    with pytest.raises(ValueError, match="from 0 to 1"):
        Harm(np.full((3, 3), force))


def test_an_earthquake_shakes_slopes_the_most() -> None:
    ground = land().ground
    rng = np.random.default_rng(1)
    [harm] = Earthquake(each_year=100).step(None, ground, in_the_year(5), rng)
    assert isinstance(harm, Harm)
    level, steep = np.argmin(ground.slope), np.argmax(ground.slope)
    assert 0.3 <= harm.force.flat[level] < harm.force.flat[steep]


def test_fire_leaps_to_what_stands_close_and_stops_at_a_gap() -> None:
    town = Fabric(land().ground, pieces(0, 12, 24, 100, 112))
    fire = Fire(each_house=100, catches=1)
    burned: set[tuple[int, ...]] = set()
    for seed in range(20):
        for falls in fire.step(None, town, in_the_year(5), np.random.default_rng(seed)):
            assert isinstance(falls, Falls)
            burned.add(tuple(sorted(falls.chances)))
    assert burned == {(1, 2, 3), (4, 5)}


def fallen_by(age: int, step: int) -> float:
    """The chance that a house has fallen by some age."""
    stands = 1.0
    for now in range(1000 + step, 1000 + age + 1, step):
        [falls] = Wear().step(
            None, Fabric(land().ground, pieces(0)), in_the_year(step, now), np.random.default_rng(1)
        )
        assert isinstance(falls, Falls)
        stands *= 1 - falls.chances[1]
    return 1 - stands


@pytest.mark.parametrize("step", [5, 10])
def test_a_house_falls_between_two_ages_whatever_the_length_of_a_turn(step: int) -> None:
    assert [round(fallen_by(age, step), 2) for age in (60, 80, 100, 110)] == [0, 0.4, 0.8, 1]


def test_what_nobody_keeps_up_falls_sooner() -> None:
    kept, left = (
        Wear().chance(pieces(0)[0], in_the_year(5)),
        Wear().chance(pieces(0, left=1040)[0], in_the_year(5)),
    )
    assert kept == 0 < left < 0.2


def test_fire_and_wear_are_handed_no_people() -> None:
    assert [one.name for one in fields(Fabric)] == ["ground", "pieces"]
    assert Piece._fields == ("id", "outline", "material", "since", "left")


def test_a_process_may_give_nothing() -> None:
    nothing: Iterable[object] = Earthquake(each_year=0).step(
        None, land().ground, in_the_year(5), np.random.default_rng(1)
    )
    assert list(nothing) == []
