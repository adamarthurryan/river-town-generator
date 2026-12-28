"""The frame of a plot."""

import pytest

from townkit.common.frame import Frame

# 10 m wide at the street, 14 m at the back, 30 m deep.
FRAME = Frame(front_start=(0, 0), front_end=(10, 0), back_start=(-2, 30), back_end=(12, 30))


def test_width_and_depth_are_in_metres() -> None:
    assert FRAME.width == 10
    assert FRAME.depth == 30


@pytest.mark.parametrize(
    ("along", "back", "place"),
    [
        (0, 0, (0, 0)),
        (1, 0, (10, 0)),
        (0, 1, (-2, 30)),
        (1, 1, (12, 30)),
        (0.5, 0.5, (5, 15)),
        (0, 0.5, (-1, 15)),
    ],
)
def test_a_place_is_a_share_of_the_width_and_of_the_depth(
    along: float, back: float, place: tuple[float, float]
) -> None:
    assert FRAME.at(along, back) == pytest.approx(place)
