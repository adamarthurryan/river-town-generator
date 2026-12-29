"""An act is done whole or not at all, and leaves its history. The kinds here are planted ones."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, fields
from typing import Any, assert_type

import numpy as np
import pytest
from numpy.typing import NDArray
from shapely import LineString, MultiPolygon, Polygon, box

from townkit.kernel.ask import Ask
from townkit.kernel.change import Act, Check, CheckFailed, Told, Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Earlier, Mover, Record, Saved, Source, Working, record
from townkit.kernel.world import World

RAIN = Source(Mover.PROCESS, "the rain")
WET = Reason("spring.wet")
DRY = Reason("spring.dry")
SQUARE = box(0, 0, 10, 10)
SMALLER = box(0, 0, 5, 5)
SMALLEST = box(0, 0, 2, 2)
LINE = LineString([(0, 0), (9, 0)])


@record("spring")
class Spring(Record[Polygon]):
    title: Saved[str]
    depths: Saved[list[float]] = field(default_factory=list[float])
    flow: Working[float] = 0.0
    cells: Working[NDArray[np.intp] | None] = None


@record("brook")
class Brook(Record[LineString]):
    spring: Saved[int | None] = None


@dataclass(slots=True, kw_only=True, eq=False, repr=False)
class Band(Group):
    animals: int = 0


@dataclass
class Plain:
    width: float = 800.0
    height: float = 600.0


def world_with(*titles: str, checks: Sequence[Check] = ()) -> World:
    """A world in 1210, with a spring for each title, made in 1200 by one act."""
    world = World(Plain(), Clock(first=1200, last=1300, step=10), seed=3, checks=checks)
    with world.act(by=RAIN, why=WET) as tx:
        for title in titles:
            tx.add(Spring, title=title, geom=SQUARE)
    world.advance()
    return world


def act(world: World, why: Reason = DRY) -> Transaction:
    return world.act(by=RAIN, why=why)


def contents(world: World) -> list[object]:
    """Everything in a world that can be told apart: the objects, their values, what stands, and the acts."""
    everything = [*world.ask.ever(Record), *world.ask.ever(Group)]
    values = [(id(one), {f.name: repr(getattr(one, f.name)) for f in fields(one)}) for one in everything]
    standing = [[one.id for one in world.ask.standing(kind)] for kind in (Record, Spring, Brook, Group, Band)]
    return [
        values,
        standing,
        list(world.history.acts),
        [list(world.history.of(one.id)) for one in everything],
    ]


# ---- Making


def test_what_is_made_gets_its_id_year_source_and_cause_from_the_act() -> None:
    world = world_with("Old")
    with act(world, WET) as tx:
        spring = tx.add(Spring, title="New", geom=SQUARE)
        assert_type(spring, Spring)
    spring = world.ask.find(Spring, 1)
    assert (spring.id, spring.start, spring.by, spring.cause) == (1, 1210, RAIN, WET)
    assert tx.done


def test_a_start_and_a_cause_of_its_own_can_be_given() -> None:
    world = world_with()
    with act(world) as tx:
        tx.add(Spring, title="Lost", geom=SQUARE, start=1100, end=1210, cause=WET)
    spring = world.ask.find(Spring, 0)
    assert (spring.start, spring.end, spring.cause) == (1100, 1210, WET)
    assert world.ask.standing(Spring) == []


@pytest.mark.parametrize(
    ("values", "message"),
    [
        ({"titel": "Old", "geom": SQUARE}, "unexpected keyword argument 'titel'"),
        ({"geom": SQUARE}, "missing 1 required keyword-only argument: 'title'"),
        ({"title": "Old", "geom": LINE}, "spring 0 needs a Polygon, not a LineString"),
        ({"title": "Old", "geom": SQUARE, "id": 7}, "multiple values for keyword argument 'id'"),
        ({"title": "Old", "geom": SQUARE, "by": RAIN}, "multiple values for keyword argument 'by'"),
    ],
)
def test_a_wrong_value_is_refused_by_name(values: dict[str, Any], message: str) -> None:
    world = world_with()
    with pytest.raises(TypeError, match=message), act(world) as tx:
        tx.add(Spring, **values)
    assert world.ask.ever(Record) == []


def test_a_record_that_is_made_outside_an_act_is_still_refused_when_it_is_not_whole() -> None:
    with pytest.raises(TypeError, match="missing 4 required .* 'id', 'start', 'by', and 'cause'"):
        Spring(title="Old", geom=SQUARE)


def test_people_come_change_and_go_through_acts() -> None:
    world = world_with()
    with act(world, WET) as tx:
        larger = tx.add(Group, name="The hill")
        band = tx.add(Band, name="The first", belongs_to=[larger.id])
        assert_type(band, Band)
    larger, band = world.ask.find(Group, 0), world.ask.find(Band, 1)
    with act(world) as tx:
        tx.change(band).animals = 3
        tx.end(larger)
    assert world.ask.standing(Group) == [band]
    assert [one.why for one in world.history.of(band.id)] == [WET, DRY]
    assert world.history.of(band.id)[1].changed == (band.id,)


# ---- Ending and replacing


def test_the_reason_of_the_act_is_why_things_end_unless_they_have_their_own() -> None:
    world = world_with("First", "Second")
    first, second = world.ask.standing(Spring)
    with act(world) as tx:
        tx.end(first)
        tx.end(second, WET)
    assert (first.end, first.why, second.why) == (1210, DRY, WET)
    assert world.ask.standing(Spring) == []


def test_what_is_replaced_ends_and_the_new_one_says_what_it_replaces() -> None:
    world = world_with("First", "Second")
    first, second = world.ask.standing(Spring)
    with act(world) as tx:
        tx.end(first, WET)
        both = tx.replace([first, second], Spring, title="Both", geom=SQUARE)
        assert_type(both, Spring)
    both = world.ask.find(Spring, 2)
    assert both.replaces == [0, 1]
    assert (first.why, second.why, both.cause) == (WET, DRY, DRY)
    assert world.ask.standing(Spring) == [both]


def test_one_thing_can_be_replaced_by_several() -> None:
    world = world_with("Whole")
    whole = world.ask.find(Spring, 0)
    with act(world) as tx:
        for title in ("West", "East"):
            tx.replace([whole], Spring, title=title, geom=SMALLER)
    assert [half.replaces for half in world.ask.standing(Spring)] == [[0], [0]]
    assert world.history.of(0)[-1].ended == (0,)


def test_what_has_ended_can_no_longer_change() -> None:
    world = world_with("Old")
    spring = world.ask.find(Spring, 0)
    with act(world) as tx:
        tx.end(spring)
    changes: list[Callable[[Transaction], object]] = [
        lambda tx: tx.end(spring),
        lambda tx: tx.change(spring),
        lambda tx: tx.reshape(spring, SMALLER),
        lambda tx: tx.replace([spring], Spring, title="New", geom=SQUARE),
    ]
    for change in changes:
        with (
            pytest.raises(ValueError, match="spring 0 ended in 1210, and can no longer change"),
            act(world) as tx,
        ):
            change(tx)


# ---- Reshaping, and other changes


def test_an_outline_is_reshaped_and_keeps_the_shape_it_had() -> None:
    world = world_with("Old")
    spring = world.ask.find(Spring, 0)
    with act(world) as tx:
        assert_type(tx.reshape(spring, SMALLER), Spring)
        # The shape in between was there for no year, so it is not kept.
        tx.reshape(spring, SMALLEST)
    assert spring.was == [Earlier(1210, SQUARE)]
    assert spring.geom is SMALLEST
    assert world.history.acts[-1].reshaped == (0,)


def test_a_line_is_not_reshaped() -> None:
    world = world_with()
    with act(world) as tx:
        tx.add(Brook, geom=LINE)
    line: Any = world.ask.find(Brook, 0)
    with pytest.raises(TypeError, match="brook 0 has no outline to reshape: replace it"), act(world) as tx:
        tx.reshape(line, SQUARE)


def test_a_shape_in_several_pieces_is_refused_before_anything_changes() -> None:
    world = world_with("Old")
    spring = world.ask.find(Spring, 0)
    pieces: Any = MultiPolygon([SMALLER, box(6, 6, 9, 9)])
    with act(world) as tx:
        with pytest.raises(TypeError, match="spring 0 needs a Polygon, not a MultiPolygon"):
            tx.reshape(spring, pieces)
        assert spring.geom is SQUARE
    assert spring.was == []


def test_other_attributes_are_set_through_change() -> None:
    world = world_with("Old")
    with act(world) as tx:
        tx.add(Brook, geom=LINE)
    brook = world.ask.find(Brook, 1)
    with act(world) as tx:
        tx.change(brook).spring = 0
        tx.change(world.ask.find(Spring, 0)).depths.append(3.0)
    assert brook.spring == 0
    assert world.history.acts[-1].changed == (1, 0)


def test_working_data_leaves_no_history() -> None:
    world = world_with("Old")
    before = list(world.history.acts)
    spring = world.ask.find(Spring, 0)
    with act(world) as tx:
        tx.change(spring).flow = 4.0
        tx.change(spring).cells = np.zeros((2, 2), dtype=np.intp)
    assert tx.done
    assert spring.flow == 4.0
    assert world.history.acts == before


@pytest.mark.parametrize(
    ("name", "value"),
    [("end", 1210), ("geom", SMALLER), ("start", 1100), ("cause", DRY), ("replaces", [3]), ("id", 4)],
)
def test_what_has_its_own_way_is_not_set_through_change(name: str, value: object) -> None:
    world = world_with("Old")
    before = contents(world)
    with (
        pytest.raises(ValueError, match=rf"spring 0: {name} cannot be set through change\(\)"),
        act(world) as tx,
    ):
        setattr(tx.change(world.ask.find(Spring, 0)), name, value)
    assert contents(world) == before


# ---- Seeing its own work


def test_an_act_sees_its_own_work_at_once() -> None:
    world = world_with("First", "Second")
    first, second = world.ask.standing(Spring)
    with act(world) as tx:
        tx.end(first)
        tx.reshape(second, SMALLER)
        third = tx.add(Spring, title="Third", geom=SQUARE)
        assert tx.ask.standing(Spring) == [second, third]
        assert tx.ask.find(Spring, 1).geom is second.geom is SMALLER
        assert world.ask.standing(Spring) == tx.ask.standing(Spring)


# ---- Giving up


def change_everything(tx: Transaction) -> None:
    first, second, third = tx.ask.standing(Spring)
    tx.add(Brook, geom=LINE)
    tx.add(Band, name="The first")
    tx.end(first)
    tx.change(second).depths.append(3.0)
    tx.change(second).flow = 2.0
    tx.reshape(second, SMALLER)
    made = tx.replace([third], Spring, title="New", geom=SMALLER)
    tx.end(made)
    tx.tell(DRY)


def test_giving_up_halfway_leaves_the_world_as_it_was() -> None:
    world = world_with("First", "Second", "Third")
    before = contents(world)
    went_on = False
    with act(world) as tx:
        change_everything(tx)
        assert contents(world) != before
        tx.give_up("the brook runs uphill")
        went_on = True
    assert not went_on
    assert contents(world) == before
    assert (tx.done, tx.given_up) == (False, "the brook runs uphill")

    # The ids are free again, and the next option can be tried.
    with act(world) as tx:
        assert tx.add(Brook, geom=LINE).id == 3
    assert tx.done
    assert [brook.id for brook in world.ask.ever(Brook)] == [3]


@pytest.mark.parametrize("error", [LookupError, KeyboardInterrupt])
def test_an_error_undoes_the_act_and_goes_on_to_the_caller(error: type[BaseException]) -> None:
    world = world_with("First", "Second", "Third")
    before = contents(world)
    with pytest.raises(error), act(world) as tx:
        change_everything(tx)
        raise error
    assert contents(world) == before
    assert (tx.done, tx.given_up) == (False, None)


def test_an_act_that_catches_its_own_giving_up_is_still_given_up() -> None:
    world = world_with("First", "Second", "Third")
    before = contents(world)
    with act(world) as tx:
        change_everything(tx)
        try:
            tx.give_up("the brook runs uphill")
        except Exception:
            with pytest.raises(RuntimeError, match=r"the act spring\.dry is not open"):
                tx.add(Brook, geom=LINE)
    assert not tx.done
    assert contents(world) == before


def test_what_a_given_up_act_made_is_not_in_the_world() -> None:
    world = world_with()
    left: list[Spring] = []
    with act(world) as tx:
        left.append(tx.add(Spring, title="Left", geom=SQUARE))
        tx.give_up("too dry")
    with pytest.raises(LookupError, match="nothing has the id 0"), act(world) as tx:
        tx.end(left[0])
    with pytest.raises(ValueError, match="spring 0 is not in the world"), act(world) as tx:
        tx.add(Spring, title="Other", geom=SQUARE)
        tx.end(left[0])


# ---- One act at a time, and only while it is open


def test_an_act_inside_an_act_is_refused_and_so_is_a_new_year() -> None:
    world = world_with("Old")
    before = contents(world)
    with pytest.raises(RuntimeError, match=r"spring\.wet cannot begin while another is open"), act(world):
        with act(world, WET):
            pass
    with pytest.raises(RuntimeError, match="cannot leave 1210 while an act is open"), act(world):
        world.advance()
    assert contents(world) == before
    world.advance()


def test_an_act_is_of_no_use_before_and_after_its_with() -> None:
    world = world_with("Old")
    spring = world.ask.find(Spring, 0)
    tx = act(world)
    with pytest.raises(RuntimeError, match=r"the act spring\.dry is not open"):
        tx.add(Spring, title="New", geom=SQUARE)
    with tx:
        tx.end(spring)
    uses: list[Callable[[], object]] = [
        lambda: tx.add(Spring, title="New", geom=SQUARE),
        lambda: tx.change(spring),
        lambda: tx.tell(DRY),
        lambda: tx.give_up("too late"),
    ]
    for use in uses:
        with pytest.raises(RuntimeError, match=r"the act spring\.dry is not open"):
            use()
    with pytest.raises(RuntimeError, match=r"the act spring\.dry is over"), tx:
        pass
    assert tx.done


# ---- The history


def test_the_history_says_what_made_a_thing_and_what_ended_it() -> None:
    world = world_with("First", "Second")
    first, second = world.ask.standing(Spring)
    with act(world) as tx:
        tx.end(first)
        tx.reshape(second, SMALLER)
        tx.add(Brook, geom=LINE)
        tx.change(second).title = "Only"
    assert world.history.acts == [
        Act(1200, RAIN, WET, (0, 1), (), (), (), False, None),
        Act(1210, RAIN, DRY, (2,), (0,), (1,), (1,), False, None),
    ]
    made, ended = world.history.of(first.id)
    assert (made.why, ended.why) == (WET, DRY)
    assert world.history.of(99) == []


def test_an_act_that_changed_nothing_is_done_and_leaves_no_trace() -> None:
    world = world_with()
    with act(world) as tx:
        pass
    assert tx.done
    assert world.history.acts == []


def test_the_log_is_the_acts_that_are_told() -> None:
    world = world_with("Old")
    with act(world) as tx:
        tx.tell(Reason("drought.title"), Reason("drought.note", {"lost": 0}))
        with pytest.raises(ValueError, match=r"spring\.dry is told already, as drought\.title"):
            tx.tell(DRY)
    assert [one.told for one in world.history.log] == [
        Told(Reason("drought.title"), Reason("drought.note", {"lost": 0}))
    ]


# ---- Checks, in a debug run


def two_at_most(ask: Ask, act: Act) -> str | None:
    springs = ask.standing(Spring)
    return f"{len(springs)} springs stand" if len(springs) > 2 else None


def test_a_check_that_finds_nothing_changes_nothing() -> None:
    seen: list[Act] = []

    def watch(ask: Ask, act: Act) -> None:
        seen.append(act)

    world = world_with("Old", checks=[watch, two_at_most])
    assert seen == world.history.acts
    assert len(world.ask.standing(Spring)) == 1


def test_a_check_refuses_an_act_by_name_and_all_of_it_is_undone() -> None:
    world = world_with("Old", "Lost", checks=[two_at_most])
    old, lost = world.ask.standing(Spring)
    before = contents(world)
    assert world.ask.near(Spring, SQUARE, 0) == [old, lost]
    tx = act(world)
    with pytest.raises(CheckFailed, match=r"two_at_most, after the act spring\.dry in 1210: 3 springs stand"):
        with tx:
            tx.end(lost)
            tx.reshape(old, SMALLER)
            tx.change(old).title = "Other"
            tx.add(Spring, title="Second", geom=SQUARE)
            tx.add(Spring, title="Third", geom=SQUARE)
            tx.tell(WET)
            assert len(tx.ask.near(Spring, SQUARE, 0)) == 3
    assert not tx.done
    assert contents(world) == before
    assert world.ask.near(Spring, SQUARE, 0) == [old, lost]


def test_the_world_goes_on_after_a_check_has_refused_an_act() -> None:
    world = world_with("Old", "Lost", checks=[two_at_most])
    with pytest.raises(CheckFailed), act(world) as tx:
        tx.add(Spring, title="Third", geom=SQUARE)
    with act(world) as tx:
        tx.end(world.ask.standing(Spring)[0])
        tx.add(Spring, title="Third", geom=SQUARE)
    world.advance()
    assert [spring.title for spring in world.ask.standing(Spring)] == ["Lost", "Third"]


def test_an_act_that_gave_up_is_not_checked() -> None:
    world = world_with("Old", "Lost", checks=[two_at_most])
    with act(world) as tx:
        tx.add(Spring, title="Third", geom=SQUARE)
        tx.give_up("no room")
    assert tx.given_up == "no room"
