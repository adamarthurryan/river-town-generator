"""What a world holds, what can be asked of it, and how changes reach it. The kinds here are planted ones."""

from dataclasses import dataclass, field
from typing import Any, assert_type

import pytest
from shapely import Point, Polygon, box

from townkit.kernel.ask import Ask
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Earlier, Mover, Record, Saved, Source, record
from townkit.kernel.store import Entry, Store, draft_of
from townkit.kernel.world import World

RAIN = Source(Mover.PROCESS, "the rain")
WET = Reason("spring.wet")
SQUARE = box(0, 0, 10, 10)
SMALLER = box(0, 0, 5, 5)


@record("spring")
class Spring(Record[Polygon]):
    depths: Saved[list[float]] = field(default_factory=list[float])


@record("geyser")
class Geyser(Spring):
    pass


@record("well")
class Well(Record[Point]):
    pass


@dataclass(slots=True, kw_only=True, eq=False, repr=False)
class Band(Group):
    animals: int = 0


@dataclass
class Plain:
    width: float = 800.0
    height: float = 600.0


def spring(entry_id: int, start: int = 1200, **others: Any) -> Spring:  # noqa: ANN401
    return Spring(id=entry_id, start=start, by=RAIN, cause=WET, geom=SQUARE, **others)


def geyser(entry_id: int, start: int = 1200) -> Geyser:
    return Geyser(id=entry_id, start=start, by=RAIN, cause=WET, geom=SQUARE)


def well(entry_id: int, start: int = 1200) -> Well:
    return Well(id=entry_id, start=start, by=RAIN, cause=WET, geom=Point(1, 1))


def band(entry_id: int, **others: Any) -> Band:  # noqa: ANN401
    return Band(id=entry_id, start=1200, by=RAIN, cause=WET, name="The first", **others)


def store_of(*entries: Entry, year: int = 1200) -> Store:
    store = Store(year)
    store.apply({entry.id: entry for entry in entries})
    return store


def end(store: Store, entry: Entry) -> None:
    draft = draft_of(entry)
    draft.end = store.year
    store.apply({entry.id: draft})


# ---- The world


def test_a_world_holds_the_year_and_the_ground() -> None:
    ground = Plain()
    world = World(ground, 1200)
    assert world.ground is ground
    assert world.ask.standing(Record) == []
    world.advance(1205)
    assert (world.year, world.ask.year) == (1205, 1205)


@pytest.mark.parametrize("year", [1200, 1195])
def test_a_world_does_not_go_back(year: int) -> None:
    with pytest.raises(ValueError, match="the world is in 1200"):
        World(Plain(), 1200).advance(year)


# ---- Asking by class and by id


def test_a_class_finds_its_subclasses_in_order_of_id() -> None:
    first, second, third, fourth = geyser(0), spring(1), well(2), geyser(3)
    ask = Ask(store_of(first, second, third, fourth))
    assert ask.standing(Spring) == [first, second, fourth]
    assert ask.standing(Geyser) == [first, fourth]
    assert ask.standing(Record) == [first, second, third, fourth]


def test_an_answer_has_the_type_that_was_asked_for() -> None:
    ask = Ask(store_of(geyser(0), band(1)))
    assert_type(ask.standing(Spring), list[Spring])
    assert_type(ask.stood_in(Geyser, 1200), list[Geyser])
    assert_type(ask.ever(Band), list[Band])
    assert_type(ask.find(Spring, 0), Spring)


def test_one_is_found_by_id_after_it_has_ended_too() -> None:
    source = geyser(0)
    store = store_of(source)
    end(store, source)
    assert Ask(store).find(Spring, 0) is source


def test_an_id_of_another_class_or_of_nothing_is_refused() -> None:
    ask = Ask(store_of(spring(0)))
    with pytest.raises(TypeError, match="spring 0 is not a Well"):
        ask.find(Well, 0)
    for unknown in (1, -1):
        with pytest.raises(LookupError, match=f"nothing has the id {unknown}"):
            ask.find(Spring, unknown)


def test_changing_an_answer_does_not_change_the_world() -> None:
    ask = Ask(store_of(spring(0)))
    ask.standing(Spring).clear()
    ask.ever(Spring).clear()
    assert len(ask.standing(Spring)) == len(ask.ever(Spring)) == 1


# ---- Years


def test_a_thing_stands_from_its_start_until_before_its_end() -> None:
    source = spring(0)
    store = store_of(source)
    ask = Ask(store)
    store.year = 1210
    assert ask.standing(Spring) == [source]
    end(store, source)
    assert ask.standing(Spring) == []
    store.year = 1220
    stood = [year for year in (1199, 1200, 1209, 1210, 1220) if ask.stood_in(Spring, year)]
    assert stood == [1200, 1209]


def test_what_is_made_and_unmade_in_one_year_stood_never() -> None:
    source = spring(0)
    store = store_of(source)
    end(store, source)
    ask = Ask(store)
    assert ask.standing(Spring) == ask.stood_in(Spring, 1200) == []
    assert ask.ever(Spring) == [source]


def test_an_end_that_is_set_beforehand_comes_by_itself() -> None:
    store = store_of(spring(0, end=1210))
    ask = Ask(store)
    store.year = 1209
    assert len(ask.standing(Spring)) == 1
    store.year = 1210
    assert ask.standing(Spring) == []


def test_what_is_recorded_when_it_is_over_stood_in_the_past_only() -> None:
    ask = Ask(store_of(spring(0, start=1100, end=1200)))
    assert ask.standing(Spring) == []
    assert len(ask.stood_in(Spring, 1100)) == 1


def test_the_present_year_gives_what_stands_and_a_later_one_is_refused() -> None:
    ask = Ask(store_of(spring(0), spring(1, end=1200)))
    assert ask.stood_in(Spring, 1200) == ask.standing(Spring)
    with pytest.raises(ValueError, match="what stands in 1201 is not known in 1200"):
        ask.stood_in(Spring, 1201)


# ---- People


def test_people_are_asked_for_as_things_are_and_kept_apart_from_them() -> None:
    parish = Group(id=0, start=1200, by=RAIN, cause=WET, name="The hill")
    source, travellers = spring(1), band(2, belongs_to=[0])
    store = store_of(parish, source, travellers)
    ask = Ask(store)
    assert ask.standing(Group) == [parish, travellers]
    assert ask.standing(Record) == [source]
    assert [ask.find(Group, larger).name for larger in travellers.belongs_to] == ["The hill"]
    end(store, travellers)
    assert ask.standing(Band) == []


# ---- Taking in changes


def test_a_change_reaches_whoever_holds_the_thing() -> None:
    source = spring(0)
    store = store_of(source)
    draft = draft_of(source)
    draft.was.append(Earlier(1200, draft.geom))
    draft.geom = SMALLER
    draft.depths.append(3.0)
    assert (source.was, source.geom, source.depths) == ([], SQUARE, [])
    store.apply({0: draft})
    assert Ask(store).find(Spring, 0) is source
    assert (source.was, source.geom, source.depths) == ([Earlier(1200, SQUARE)], SMALLER, [3.0])
    assert Ask(store).standing(Spring) == [source]


def test_a_refused_change_leaves_nothing_behind() -> None:
    source = spring(0)
    store = store_of(source)
    draft = draft_of(source)
    draft.end = 1200
    with pytest.raises(ValueError, match="spring 5 is new, and should have the id 2"):
        store.apply({0: draft, 1: spring(1), 5: spring(5)})
    assert source.end is None
    assert store.next_id == 1
    assert Ask(store).ever(Record) == Ask(store).standing(Record) == [source]


@pytest.mark.parametrize(
    ("draft", "message"),
    [
        (spring(2, start=1220), "spring 2 would start in 1220, and it is 1210"),
        (spring(2, end=1190), "spring 2 would end in 1190, before its start in 1200"),
        (spring(0, end=1205), "spring 0 cannot end in 1205, for it is 1210"),
        (spring(0, start=1100), "spring 0 started in 1200, and that cannot change"),
        (spring(1), "spring 1 ended in 1200, and can no longer change"),
    ],
)
def test_a_change_that_history_forbids_is_refused(draft: Spring, message: str) -> None:
    store = store_of(spring(0), spring(1, end=1200))
    store.year = 1210
    with pytest.raises(ValueError, match=message):
        store.apply({draft.id: draft})


def test_a_draft_of_another_class_is_refused() -> None:
    with pytest.raises(TypeError, match="well 0 cannot take the place of spring 0"):
        store_of(spring(0)).apply({0: well(0)})


# ---- Asking with drafts, as an act will


def test_drafts_are_seen_by_whoever_is_given_them_and_by_no_other() -> None:
    kept, ended, reshaped = spring(0), geyser(1), spring(2)
    store = store_of(kept, ended, reshaped)
    drafts: dict[int, Entry] = {}
    inside, outside = Ask(store, drafts), Ask(store)

    smaller = drafts[2] = draft_of(reshaped)
    smaller.geom = SMALLER
    gone = drafts[1] = draft_of(ended)
    gone.end = 1200
    new = drafts[3] = geyser(3)

    assert inside.standing(Spring) == [kept, smaller, new]
    assert inside.stood_in(Spring, 1200) == [kept, smaller, new]
    assert inside.ever(Spring) == [kept, gone, smaller, new]
    assert inside.standing(Well) == []
    assert inside.find(Geyser, 3) is new
    assert inside.find(Spring, 2).geom is SMALLER
    assert outside.standing(Spring) == [kept, ended, reshaped]

    store.apply(drafts)
    drafts.clear()
    assert inside.standing(Spring) == outside.standing(Spring) == [kept, reshaped, new]
    assert reshaped.geom is SMALLER


def test_what_is_made_and_ended_among_the_drafts_does_not_stand() -> None:
    store = store_of()
    drafts: dict[int, Entry] = {0: spring(0, end=1200)}
    assert Ask(store, drafts).standing(Spring) == []
    store.apply(drafts)
    assert Ask(store).standing(Spring) == []


def test_what_stands_is_found_without_looking_through_what_ended() -> None:
    store = store_of(*(spring(number, end=1200) for number in range(50)), spring(50))
    assert [entry.id for entry in store.maybe_standing(Spring)] == [50]
