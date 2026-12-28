"""The frame a plot hangs from. It gives places on a plot as shares of its width and depth."""

import math
from dataclasses import dataclass

type Place = tuple[float, float]
"""Metres to the east and to the south, from the north-west corner of the map."""


def between(first: Place, second: Place, share: float) -> Place:
    return (
        first[0] + (second[0] - first[0]) * share,
        first[1] + (second[1] - first[1]) * share,
    )


@dataclass(frozen=True, slots=True)
class Frame:
    """Two corners on the street and two at the back. The back corners run the same way as the front ones."""

    front_start: Place
    front_end: Place
    back_start: Place
    back_end: Place

    @property
    def width(self) -> float:
        """Metres along the street."""
        return math.dist(self.front_start, self.front_end)

    @property
    def depth(self) -> float:
        """Metres from the middle of the front to the middle of the back."""
        return math.dist(self.at(0.5, 0), self.at(0.5, 1))

    def at(self, along: float, back: float) -> Place:
        """The place at a share of the way along the front, and a share of the way to the back."""
        front = between(self.front_start, self.front_end, along)
        behind = between(self.back_start, self.back_end, along)
        return between(front, behind, back)


# When shapes are cut from a frame, or joined, do it on a grid of 1 cm. Without it the geometry library loses
# plots whose edges all but coincide. Nothing here cuts or joins yet.
