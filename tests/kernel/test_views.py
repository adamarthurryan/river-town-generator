"""A view is worked out when it is asked for, kept until what it reads changes, and never kept wrongly."""

from collections.abc import Callable
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, assert_type

import numpy as np
import pytest
from numpy.typing import NDArray
from shapely import LineString, Point, Polygon, box

from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Record, Saved, Source, Working, record
from townkit.kernel.views import View, view
from townkit.kernel.world import World

RAIN = Source(Mover.PROCESS, "the rain")
WET = Reason("spring.wet")


@record("spring")
class Spring(Record[Polygon]):
    title: Saved[str] = ""
    depths: Saved[list[float]] = field(default_factory=list[float])
    flow: Working[float] = 0.0
    cells: Working[list[NDArray[np.intp]]] = field(default_factory=list[NDArray[np.intp]])


@record("geyser")
class Geyser(Spring):
    pass


@record("pool")
class Pool(Spring):
    pass


@record("brook")
class Brook(Record[LineString]):
    pass


@dataclass(slots=True, kw_only=True, eq=False, repr=False)
class Band(Group):
    animals: int = 0


@dataclass
class Plain:
    width: float = 800.0
    height: float = 600.0


def square(x: float) -> Polygon:
    return box(x, 0, x + 10, 10)


def act(world: World) -> Transaction:
    return world.act(by=RAIN, why=WET)


def world_with(*places: float, step: int = 10) -> World:
    """A world in 1200, with a spring at each of these places. Each is 10 m wide."""
    world = World(Plain(), Clock(first=1200, last=1300, step=step), seed=3)
    with act(world) as tx:
        for x in places:
            tx.add(Spring, geom=square(x))
    return world


def counted[Answer](
    work_out: Callable[[Ask], Answer],
    *depends: type[Record[Any]] | type[Group] | View[Any],
    year: bool = False,
) -> tuple[View[Answer], list[None]]:
    """A view, and a list that grows by one each time it is worked out."""
    times: list[None] = []

    def counting(ask: Ask) -> Answer:
        times.append(None)
        return work_out(ask)

    return View("planted", counting, depends, year), times


def total_flow(ask: Ask) -> float:
    return sum(spring.flow for spring in ask.standing(Spring))


# ---- Worked out when asked, and kept


def test_a_view_gives_a_typed_answer() -> None:
    @view(depends=(Spring,))
    def titles(ask: Ask) -> tuple[str, ...]:
        return tuple(spring.title for spring in ask.standing(Spring))

    assert_type(titles, View[tuple[str, ...]])
    answer = world_with(0, 50).ask.view(titles)
    assert_type(answer, tuple[str, ...])
    assert answer == ("", "")
    assert repr(titles) == "the view titles"


def test_a_view_is_worked_out_once_between_changes() -> None:
    world = world_with(0)
    flow, times = counted(total_flow, Spring)
    assert times == []
    assert world.ask.view(flow) == world.ask.view(flow) == 0
    assert len(times) == 1
    with act(world) as tx:
        tx.change(world.ask.find(Spring, 0)).flow = 2.0
    assert world.ask.view(flow) == world.ask.view(flow) == 2
    assert len(times) == 2


def test_a_change_to_another_kind_leaves_a_view_as_it_is() -> None:
    world = world_with(0)
    flow, times = counted(total_flow, Spring)
    world.ask.view(flow)
    with act(world) as tx:
        tx.add(Brook, geom=LineString([(0, 0), (9, 0)]))
        tx.add(Band, name="The first")
        tx.ask.view(flow)
    world.ask.view(flow)
    assert len(times) == 1


def test_a_view_may_depend_on_people() -> None:
    world = world_with()
    animals, _ = counted(lambda ask: sum(band.animals for band in ask.standing(Band)), Group)
    assert world.ask.view(animals) == 0
    with act(world) as tx:
        tx.add(Band, name="The first", animals=7)
    assert world.ask.view(animals) == 7


def test_two_worlds_do_not_share_an_answer() -> None:
    flow, _ = counted(lambda ask: len(ask.standing(Spring)), Spring)
    assert [world.ask.view(flow) for world in (world_with(0), world_with(0, 50))] == [1, 2]


def test_a_view_that_fails_is_not_kept() -> None:
    world = world_with(0)
    broken, times = counted(lambda ask: 1 / len(ask.standing(Brook)), Brook)
    for _ in range(2):
        with pytest.raises(ZeroDivisionError):
            world.ask.view(broken)
    assert len(times) == 2


# ---- Subclasses


def test_a_change_to_a_subclass_makes_a_view_of_its_base_old_but_not_one_of_a_sibling() -> None:
    world = world_with(0)
    of_springs, spring_times = counted(lambda ask: len(ask.standing(Spring)), Spring)
    of_geysers, geyser_times = counted(lambda ask: len(ask.standing(Geyser)), Geyser)
    of_pools, pool_times = counted(lambda ask: len(ask.standing(Pool)), Pool)
    views = (of_springs, of_geysers, of_pools)
    assert [world.ask.view(one) for one in views] == [1, 0, 0]
    with act(world) as tx:
        tx.add(Geyser, geom=square(50))
    assert [world.ask.view(one) for one in views] == [2, 1, 0]
    with act(world) as tx:
        tx.add(Spring, geom=square(90))
    assert [world.ask.view(one) for one in views] == [3, 1, 0]
    assert [len(spring_times), len(geyser_times), len(pool_times)] == [3, 2, 1]


# ---- Inside an act


def test_an_act_sees_its_own_work_through_a_view_at_any_moment() -> None:
    world = world_with(0)
    flow, times = counted(total_flow, Spring)
    with act(world) as tx:
        old = tx.change(world.ask.find(Spring, 0))
        assert tx.ask.view(flow) == 0
        old.flow = 1.0
        assert tx.ask.view(flow) == 1
        new = tx.add(Spring, geom=square(50), flow=10.0)
        assert tx.ask.view(flow) == 11
        new.flow = 20.0
        assert tx.ask.view(flow) == world.ask.view(flow) == 21
        tx.end(old)
        assert tx.ask.view(flow) == 20
    assert world.ask.view(flow) == 20
    # Once for each of the five moments with something new to see, and once after the act.
    assert len(times) == 6


def test_a_view_is_not_worked_out_for_each_question_inside_an_act() -> None:
    world = world_with(0)
    flow, times = counted(total_flow, Spring)
    with act(world) as tx:
        tx.add(Spring, geom=square(50), flow=10.0)
        for _ in range(100):
            assert tx.ask.view(flow) == 10
    assert len(times) == 1


def test_adding_to_a_list_and_replacing_an_array_in_one_are_seen_inside_an_act() -> None:
    world = world_with(0)
    depths, _ = counted(lambda ask: sum(sum(one.depths) for one in ask.standing(Spring)), Spring)
    cells, _ = counted(
        lambda ask: sum(int(c.sum()) for one in ask.standing(Spring) for c in one.cells), Spring
    )
    with act(world) as tx:
        spring = tx.change(world.ask.find(Spring, 0))
        spring.cells.append(np.array([1, 2]))
        assert (tx.ask.view(depths), tx.ask.view(cells)) == (0, 3)
        spring.depths.append(4.0)
        spring.cells[0] = np.array([5, 6])
        assert (tx.ask.view(depths), tx.ask.view(cells)) == (4, 11)


def give_up(tx: Transaction) -> None:
    tx.give_up("no")


def fail(tx: Transaction) -> None:
    raise ZeroDivisionError


@pytest.mark.parametrize("leave", [give_up, fail])
def test_what_was_worked_out_in_an_act_that_is_undone_is_not_kept(
    leave: Callable[[Transaction], None],
) -> None:
    world = world_with(0, 50)
    flow, _ = counted(total_flow, Spring)
    there, _ = counted(lambda ask: tuple(one.id for one in ask.near(Spring, square(0), 1)), Spring)
    assert (world.ask.view(flow), world.ask.view(there)) == (0, (0,))
    try:
        with act(world) as tx:
            tx.change(world.ask.find(Spring, 0)).flow = 5.0
            tx.reshape(world.ask.find(Spring, 1), square(8))
            tx.add(Geyser, geom=square(0))
            assert (tx.ask.view(flow), tx.ask.view(there)) == (5, (0, 1, 2))
            leave(tx)
    except ZeroDivisionError:
        pass
    assert (world.ask.view(flow), world.ask.view(there)) == (0, (0,))
    # Another act that makes as many changes must not bring back what the first one saw.
    with act(world) as tx:
        tx.change(world.ask.find(Spring, 0)).flow = 7.0
        tx.add(Geyser, geom=square(300))
        assert (tx.ask.view(flow), tx.ask.view(there)) == (7, (0,))


# ---- Years


def test_an_end_that_was_set_beforehand_makes_a_view_old_when_it_comes() -> None:
    world = world_with(0, step=9)
    with act(world) as tx:
        tx.add(Geyser, geom=square(50), end=1210)
    count, times = counted(lambda ask: len(ask.standing(Spring)), Spring)
    assert world.ask.view(count) == 2
    world.advance()
    assert world.ask.view(count) == 2
    assert len(times) == 1
    world.advance()
    assert world.ask.view(count) == 1
    assert world.ask.near(Spring, square(50), 0) == []


def test_a_view_that_reads_the_year_is_worked_out_each_year() -> None:
    world = world_with(0)
    age, times = counted(lambda ask: ask.year - ask.find(Spring, 0).start, Spring, year=True)
    twice, _ = counted(lambda ask: 2 * ask.view(age), age)
    assert (world.ask.view(age), world.ask.view(twice)) == (0, 0)
    world.advance()
    assert (world.ask.view(age), world.ask.view(twice)) == (10, 20)
    assert len(times) == 2


# ---- Views that ask views


def test_a_change_reaches_a_view_through_another() -> None:
    world = world_with(0)
    flow, flow_times = counted(total_flow, Spring)
    doubled, doubled_times = counted(lambda ask: 2 * ask.view(flow), flow)
    again, _ = counted(lambda ask: 2 * ask.view(doubled), doubled)
    assert world.ask.view(again) == 0
    with act(world) as tx:
        tx.change(world.ask.find(Spring, 0)).flow = 3.0
    assert world.ask.view(again) == 12
    assert world.ask.view(doubled) == 6
    assert (len(flow_times), len(doubled_times)) == (2, 2)


def test_a_circle_of_views_is_refused() -> None:
    @view(depends=(Spring,))
    def first(ask: Ask) -> int:
        return ask.view(second)

    @view(depends=(first,))
    def second(ask: Ask) -> int:
        return ask.view(first)

    @view(depends=())
    def itself(ask: Ask) -> int:
        return ask.view(itself)

    ask = world_with().ask
    with pytest.raises(ValueError, match="the view first asks the view second, and does not say"):
        ask.view(second)
    with pytest.raises(ValueError, match="the view itself asks the view itself"):
        ask.view(itself)


# ---- What a view may read


UNDECLARED: list[tuple[Callable[[Ask], int], str]] = [
    (lambda ask: len(ask.standing(Brook)), "the view planted reads Brook, and does not say"),
    (lambda ask: len(ask.standing(Spring)), "reads Spring"),
    (lambda ask: len(ask.ever(Record)), "reads Record"),
    (lambda ask: len(ask.stood_in(Pool, 1200)), "reads Pool"),
    (lambda ask: ask.find(Record, 0).id, "reads Record"),
    (lambda ask: len(ask.near(Brook, square(0), 1)), "reads Brook"),
    (lambda ask: ask.year, "reads the year"),
]


@pytest.mark.parametrize(("read", "message"), UNDECLARED)
def test_a_view_that_reads_what_it_did_not_declare_is_refused(
    read: Callable[[Ask], int], message: str
) -> None:
    planted, _ = counted(read, Geyser)
    with pytest.raises(ValueError, match=message):
        world_with(0).ask.view(planted)


def test_a_view_that_depends_on_a_kind_may_read_its_subclasses_and_the_past() -> None:
    planted, _ = counted(lambda ask: len(ask.standing(Geyser)) + len(ask.stood_in(Spring, 1200)), Spring)
    assert world_with(0).ask.view(planted) == 1


def test_a_view_can_depend_only_on_kinds_and_views() -> None:
    wrong: Any = "spring"
    with pytest.raises(TypeError, match="the view planted cannot depend on 'spring'"):
        View("planted", total_flow, [wrong])


# ---- Spoiling an answer


@dataclass(frozen=True)
class Wetness:
    cells: NDArray[np.float64]


@dataclass
class Open:
    cells: int = 0


def test_the_arrays_in_an_answer_are_locked() -> None:
    planted, _ = counted(lambda ask: (Wetness(np.zeros(3)), np.zeros(2)))
    wetness, plain = world_with().ask.view(planted)
    for array in (wetness.cells, plain):
        with pytest.raises(ValueError, match="read-only"):
            array[0] = 1


@pytest.mark.parametrize("answer", [[1], {1: 2}, {1}, (1, [2]), iter(()), Open()])
def test_an_answer_that_could_be_spoilt_is_refused(answer: object) -> None:
    planted, _ = counted(lambda ask: answer)
    with pytest.raises(TypeError, match="the view planted answers with a"):
        world_with().ask.view(planted)


@pytest.mark.parametrize(
    "answer", [None, 1.5, "wet", (1, (2,)), frozenset({1}), MappingProxyType({1: 2}), Point(0, 0)]
)
def test_an_answer_that_cannot_change_passes(answer: object) -> None:
    planted, _ = counted(lambda ask: answer)
    assert world_with().ask.view(planted) is answer


def test_an_answer_may_hold_records() -> None:
    planted, _ = counted(lambda ask: tuple(ask.standing(Spring)), Spring)
    world = world_with(0)
    assert world.ask.view(planted) == (world.ask.find(Spring, 0),)


# ---- What is near


def test_what_is_near_is_found_in_order_of_id_with_subclasses() -> None:
    world = world_with(60, 40, 0, 20)
    with act(world) as tx:
        tx.add(Geyser, geom=square(35))
        tx.add(Brook, geom=LineString([(40, 0), (40, 9)]))
    near = world.ask.near(Spring, Point(40, 5), 10)
    assert_type(near, list[Spring])
    assert [one.id for one in near] == [1, 3, 4]
    assert [one.id for one in world.ask.near(Geyser, Point(40, 5), 10)] == [4]
    assert [one.id for one in world.ask.near(Record, Point(40, 5), 10)] == [1, 3, 4, 5]


def test_near_agrees_with_a_look_at_every_one() -> None:
    stream = np.random.default_rng(1)
    world = world_with(*stream.uniform(0, 700, 60))
    for metres in (0, 5, 30):
        for x in range(0, 700, 50):
            shape = LineString([(x, -20), (x + 15, 12)])
            every = [one for one in world.ask.standing(Spring) if one.geom.distance(shape) <= metres]
            assert world.ask.near(Spring, shape, metres) == every


def test_near_measures_to_the_edge_and_with_0_metres_finds_what_touches() -> None:
    ask = world_with(0).ask
    assert len(ask.near(Spring, Point(10, 5), 0)) == 1
    assert ask.near(Spring, Point(11, 5), 0) == []
    assert len(ask.near(Spring, Point(13, 5), 3)) == 1
    assert ask.near(Spring, Point(13, 5), 2) == []


def test_near_finds_nothing_where_nothing_is() -> None:
    ask = world_with().ask
    assert ask.near(Spring, Point(0, 0), 100) == []
    assert world_with(0).ask.near(Spring, Polygon(), 100) == []


@pytest.mark.parametrize("metres", [-1.0, float("nan")])
def test_a_distance_that_is_none_is_refused(metres: float) -> None:
    with pytest.raises(ValueError, match="metres near"):
        world_with(0).ask.near(Spring, Point(0, 0), metres)


def test_near_follows_what_an_act_makes_moves_and_ends() -> None:
    world = world_with(0, 50)
    first, second = world.ask.standing(Spring)
    with act(world) as tx:
        assert tx.ask.near(Spring, square(0), 1) == [first]
        tx.reshape(second, square(5))
        assert tx.ask.near(Spring, square(0), 1) == [first, second]
        tx.add(Spring, geom=square(3))
        tx.end(first)
        assert [one.id for one in tx.ask.near(Spring, square(0), 1)] == [1, 2]
    assert [one.id for one in world.ask.near(Spring, square(0), 1)] == [1, 2]


def test_the_list_that_near_gives_belongs_to_whoever_asked() -> None:
    ask = world_with(0).ask
    ask.near(Spring, square(0), 1).clear()
    assert len(ask.near(Spring, square(0), 1)) == 1


# ---- Overlays


def test_an_overlay_is_not_asked_by_mistake() -> None:
    world = world_with(0, 50)
    wetness = View("wetness", total_flow, depends=[Spring], overlay=True)
    twice = View("twice", lambda ask: 2 * ask.view(wetness), depends=[wetness])
    for one in (wetness, twice):
        with pytest.raises(ValueError, match="is an overlay, which is worked out once in a turn and held"):
            world.ask.view(one)
        assert world.ask.view(one, now=True) == 0
