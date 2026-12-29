"""The ground in the world: asked for by class, read by views, and moved by acts only. The ground here is a
planted one, and has nothing but a colour."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import NamedTuple, assert_type

import pytest
from shapely import Polygon, box

from townkit.kernel.ask import Ask
from townkit.kernel.change import CheckFailed, Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Record, Source, record
from townkit.kernel.views import View, view
from townkit.kernel.world import World

SUN = Source(Mover.PROCESS, "the sun")
WARM = Reason("sun.warm")


@record("spring")
class Spring(Record[Polygon]):
    pass


@dataclass(frozen=True)
class Meadow:
    colour: str
    width: float = 800.0
    height: float = 600.0

    def turn(self, colour: str) -> "Turned":
        return Turned(self, Meadow(colour))


@dataclass(frozen=True)
class Desert:
    width: float = 800.0
    height: float = 600.0


class Turned(NamedTuple):
    before: Meadow
    after: Meadow


def new_world() -> World:
    return World(Meadow("green"), Clock(first=1200, last=1300, step=10), seed=3)


def act(world: World) -> Transaction:
    return world.act(by=SUN, why=WARM)


def colour_of(ask: Ask) -> str:
    return ask.ground(Meadow).colour


def counted[Answer](
    work_out: Callable[[Ask], Answer], *depends: View[str]
) -> tuple[View[Answer], list[None]]:
    """A view that reads the ground, or that depends on views, and a list that grows when it is worked out."""
    times: list[None] = []

    def counting(ask: Ask) -> Answer:
        times.append(None)
        return work_out(ask)

    return View("planted", counting, depends, ground=not depends), times


# ---- Asking for it


def test_the_ground_has_the_type_that_was_asked_for() -> None:
    world = new_world()
    meadow = world.ask.ground(Meadow)
    assert_type(meadow, Meadow)
    assert meadow is world.ground


def test_ground_of_another_class_is_refused() -> None:
    with pytest.raises(TypeError, match="the ground is a Meadow, not a Desert"):
        new_world().ask.ground(Desert)


# ---- Moving it


def test_an_act_moves_the_ground_and_the_history_says_so() -> None:
    world = new_world()
    with act(world) as tx:
        move = tx.move_ground(world.ask.ground(Meadow).turn("yellow"))
        assert_type(move, Turned)
        assert colour_of(tx.ask) == "yellow"
    assert colour_of(world.ask) == "yellow"
    [done] = world.history.acts
    assert (done.ground_moved, done.by, done.added) == (True, SUN, ())


def test_an_act_that_leaves_the_ground_says_so() -> None:
    world = new_world()
    with act(world) as tx:
        tx.add(Spring, geom=box(0, 0, 10, 10))
    assert not world.history.acts[0].ground_moved


def test_a_move_alone_changes_nothing() -> None:
    world = new_world()
    world.ask.ground(Meadow).turn("yellow")
    assert colour_of(world.ask) == "green"


def test_a_second_move_starts_from_what_the_first_one_left() -> None:
    world = new_world()
    green = world.ask.ground(Meadow)
    with act(world) as tx:
        first = tx.move_ground(green.turn("yellow"))
        with pytest.raises(ValueError, match="starts from a ground that is not the present one"):
            tx.move_ground(green.turn("red"))
        tx.move_ground(first.after.turn("brown"))
    assert colour_of(world.ask) == "brown"


def test_the_ground_moves_only_while_an_act_is_open() -> None:
    world = new_world()
    with act(world) as tx:
        pass
    with pytest.raises(RuntimeError, match="is not open"):
        tx.move_ground(world.ask.ground(Meadow).turn("yellow"))
    assert colour_of(world.ask) == "green"


def give_up(tx: Transaction) -> None:
    tx.give_up("no")


def fail(tx: Transaction) -> None:
    raise ZeroDivisionError


@pytest.mark.parametrize("leave", [give_up, fail])
def test_an_act_that_is_undone_puts_back_the_very_same_ground(leave: Callable[[Transaction], None]) -> None:
    world = new_world()
    green = world.ask.ground(Meadow)
    colour, _ = counted(colour_of)
    louder, _ = counted(lambda ask: ask.view(colour).upper(), colour)
    assert world.ask.view(louder) == "GREEN"
    try:
        with act(world) as tx:
            first = tx.move_ground(green.turn("yellow"))
            assert tx.ask.view(louder) == "YELLOW"
            tx.move_ground(first.after.turn("brown"))
            assert tx.ask.view(louder) == "BROWN"
            leave(tx)
    except ZeroDivisionError:
        pass
    assert world.ground is green
    assert world.ask.view(louder) == "GREEN"
    assert not world.history.acts
    # Another act with as many moves must not bring back what the first one saw.
    with act(world) as tx:
        tx.move_ground(green.turn("red"))
        assert tx.ask.view(louder) == "RED"


def test_a_check_that_refuses_an_act_puts_the_ground_back() -> None:
    def stays_green(ask: Ask, _: object) -> str | None:
        return None if colour_of(ask) == "green" else "it is not green"

    world = World(Meadow("green"), Clock(first=1200, last=1300, step=10), seed=3, checks=[stays_green])
    with pytest.raises(CheckFailed, match="it is not green"), act(world) as tx:
        tx.move_ground(world.ask.ground(Meadow).turn("yellow"))
    assert colour_of(world.ask) == "green"


# ---- Views of it


def test_a_view_of_the_ground_is_old_when_the_ground_moves_and_only_then() -> None:
    world = new_world()
    colour, times = counted(colour_of)
    assert world.ask.view(colour) == "green"
    with act(world) as tx:
        tx.add(Spring, geom=box(0, 0, 10, 10))
    world.advance()
    assert world.ask.view(colour) == "green"
    assert len(times) == 1
    with act(world) as tx:
        tx.move_ground(world.ask.ground(Meadow).turn("yellow"))
        assert tx.ask.view(colour) == "yellow"
    # What was worked out in the act is kept if the act is done.
    assert world.ask.view(colour) == "yellow"
    assert len(times) == 2


def test_a_view_of_things_stays_when_the_ground_moves() -> None:
    world = new_world()
    times: list[None] = []

    @view(depends=(Spring,))
    def springs(ask: Ask) -> int:
        times.append(None)
        return len(ask.standing(Spring))

    world.ask.view(springs)
    with act(world) as tx:
        tx.move_ground(world.ask.ground(Meadow).turn("yellow"))
    world.ask.view(springs)
    assert len(times) == 1


def test_a_view_that_does_not_say_it_reads_the_ground_is_refused() -> None:
    @view(depends=(), ground=True)
    def colour(ask: Ask) -> str:
        return colour_of(ask)

    @view(depends=(colour,))
    def by_the_back_door(ask: Ask) -> str:
        return colour_of(ask)

    with pytest.raises(
        ValueError, match="by_the_back_door reads the ground, and does not say so with ground="
    ):
        new_world().ask.view(by_the_back_door)
