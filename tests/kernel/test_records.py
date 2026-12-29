"""What a record is, what is saved of it, and what is refused. The kinds here are planted ones."""

from dataclasses import field
from typing import Any, ClassVar

import numpy as np
import pytest
from shapely import LineString, MultiPolygon, Point, Polygon, box

from townkit.kernel.reasons import Measured, Reason
from townkit.kernel.records import (
    Earlier,
    Mover,
    Record,
    Saved,
    Source,
    Working,
    record,
    saved_keys,
    to_saved,
)

RAIN = Source(Mover.PROCESS, "the rain")
WET = Reason("spring.wet", {"years": 3})
SQUARE = box(0, 0, 10, 10)


@record("spring", detail=0.5)
class Spring(Record[Polygon]):
    LIMIT: ClassVar[int] = 3

    title: Saved[str | None] = None
    source: Saved[int | None] = None
    depths: Saved[list[float]] = field(default_factory=list[float], metadata={"key": "deep"})
    salt: Saved[bool] = False
    flow: Working[float] = 0.0


@record("well")
class Well(Record[Point]):
    pass


@record("brook", detail=0.5)
class Brook(Record[LineString]):
    pass


def words(reason: Reason) -> str:
    return f"{reason.key} {dict(reason.facts)}"


def spring(**others: Any) -> Spring:  # noqa: ANN401
    given: dict[str, Any] = {"id": 7, "start": 1200, "by": RAIN, "cause": WET, "geom": SQUARE, **others}
    return Spring(**given)


# ---- What is saved


def test_a_record_is_saved_as_a_plain_row() -> None:
    assert to_saved(spring(), words) == {
        "id": 7,
        "kind": "spring",
        "start": 1200,
        "maker": "the rain",
        "by": "process",
        "cause": "spring.wet {'years': 3}",
        "g": [10.0, 0.0, 10.0, 10.0, 0.0, 10.0, 0.0, 0.0],
    }


def test_a_default_is_left_out_and_any_other_value_is_not() -> None:
    full = spring(title="Old spring", source=0, depths=[1.26], salt=True, end=1300, why=Reason("dry"))
    row = to_saved(full, words)
    assert row["title"] == "Old spring"
    assert row["source"] == 0
    assert row["deep"] == [1.3]
    assert row["salt"] is True
    assert row["end"] == 1300
    assert row["why"] == "dry {}"


def test_the_first_record_of_all_is_a_good_one_to_replace() -> None:
    assert to_saved(spring(replaces=[0]), words)["replaces"] == [0]


def test_what_decided_is_saved_beside_the_sentence() -> None:
    row = to_saved(spring(cause=Reason("spring.near", decided=Measured("slope", 0.012345, 12.34))), words)
    assert row["cause"] == "spring.near {}"
    assert row["decided"] == ["slope", 0.0123, 12.3]


def test_working_data_is_never_saved() -> None:
    assert "flow" not in to_saved(spring(flow=3.0), words)
    assert "flow" not in saved_keys(Spring)


def test_earlier_shapes_and_holes_are_saved() -> None:
    ring = Polygon(SQUARE.exterior, [box(4, 4, 6, 6).exterior])
    row = to_saved(spring(geom=ring, was=[Earlier(1250, box(0, 0, 20, 10))]), words)
    assert row["was"] == [[1250, [20.0, 0.0, 20.0, 10.0, 0.0, 10.0, 0.0, 0.0]]]
    assert row["holes"] == [[6.0, 4.0, 6.0, 6.0, 4.0, 6.0, 4.0, 4.0]]


def test_points_and_lines_are_saved_as_flat_lists() -> None:
    line = LineString([(0, 0), (5, 0.1), (10, 0)])
    well = Well(id=1, start=0, by=RAIN, cause=WET, geom=Point(1.26, 2))
    brook = Brook(id=2, start=0, by=RAIN, cause=WET, geom=line)
    assert to_saved(well, words)["g"] == [1.3, 2.0]
    assert to_saved(brook, words)["g"] == [0.0, 0.0, 10.0, 0.0]


def test_numbers_from_an_array_are_saved_as_plain_ones() -> None:
    row = to_saved(spring(source=np.int64(4), depths=list(np.array([1.26]))), words)
    assert type(row["source"]) is int
    assert row["deep"] == [1.3]


def test_the_keys_of_a_kind_are_known_without_a_record() -> None:
    base = {"id", "kind", "start", "end", "maker", "by", "cause", "decided", "why", "replaces", "was", "g"}
    assert saved_keys(Well) == base
    assert saved_keys(Spring) == base | {"holes", "title", "source", "deep", "salt"}


# ---- What is refused when a kind is defined


def test_an_attribute_without_a_mark_is_refused_by_name() -> None:
    with pytest.raises(TypeError, match=r"Pond\.depth must be marked as Saved.* or as Working"):

        @record("pond")
        class Pond(Record[Polygon]):  # pyright: ignore[reportUnusedClass]
            title: Saved[str]
            depth: float = 0.0


def test_two_attributes_under_one_key_are_refused() -> None:
    with pytest.raises(TypeError, match=r"Pond\.author would be saved as 'maker', which is taken"):

        @record("pond")
        class Pond(Record[Polygon]):  # pyright: ignore[reportUnusedClass]
            author: Saved[str] = field(metadata={"key": "maker"})


def test_a_class_without_the_decorator_is_not_saved() -> None:
    class Pond(Spring):
        depth: float = 0.0

    pond = Pond(id=1, start=0, by=RAIN, cause=WET, geom=SQUARE)
    with pytest.raises(TypeError, match="Pond is not a kind of record"):
        to_saved(pond, words)


# ---- What is refused of a record


def test_a_record_needs_a_source_and_a_cause() -> None:
    with pytest.raises(TypeError, match="'by' and 'cause'"):
        Spring(id=1, start=0, geom=SQUARE)  # pyright: ignore[reportCallIssue]


def test_an_attribute_that_was_not_declared_cannot_be_set() -> None:
    with pytest.raises(AttributeError):
        spring().flwo = 3.0  # pyright: ignore[reportAttributeAccessIssue]


@pytest.mark.parametrize("shape", [LineString([(0, 0), (1, 1)]), MultiPolygon([SQUARE, box(20, 0, 30, 10)])])
def test_a_shape_of_another_type_is_refused(shape: object) -> None:
    with pytest.raises(TypeError, match=f"spring 7 needs a Polygon, not a {type(shape).__name__}"):
        spring(geom=shape)


def test_an_empty_shape_is_refused() -> None:
    with pytest.raises(ValueError, match="spring 7 has an empty shape"):
        spring(geom=Polygon())


def test_a_shape_with_heights_is_refused() -> None:
    sloping = Polygon([(0, 0, 1), (10, 0, 1), (10, 10, 2)])
    with pytest.raises(ValueError, match="spring 7 has a shape with heights"):
        spring(geom=sloping)


def test_a_value_the_file_cannot_hold_is_refused_by_name() -> None:
    with pytest.raises(TypeError, match="spring 7, title: the saved file cannot hold a set"):
        to_saved(spring(title={"a"}), words)


# ---- How a record behaves


def test_a_record_is_itself_and_no_other() -> None:
    one = spring()
    assert one == one
    assert one != spring()
    assert len({one, spring()}) == 2


def test_a_record_ends_and_changes_its_shape_by_plain_assignment() -> None:
    thing = spring()
    thing.was.append(Earlier(1300, thing.geom))
    thing.geom = box(0, 0, 5, 5)
    thing.end = 1400
    row = to_saved(thing, words)
    assert row["end"] == 1400
    assert row["g"] == [5.0, 0.0, 5.0, 5.0, 0.0, 5.0, 0.0, 0.0]
