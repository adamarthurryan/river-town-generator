"""The frame a plot hangs from. It gives places on a plot as shares of its width and depth."""

import math
from dataclasses import dataclass

from shapely import Polygon

from townkit.ground.maps import Place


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

    def part(self, along: tuple[float, float] = (0, 1), back: tuple[float, float] = (0, 1)) -> Polygon:
        """A piece of it, from one share of its width to another, and of its depth. Without either, all of it.

        On a sharp bend the sides of a frame may cross. Then this is no sound shape.
        """
        (left, right), (near, far) = along, back
        return Polygon([self.at(left, near), self.at(right, near), self.at(right, far), self.at(left, far)])

    def piece(self, along: tuple[float, float]) -> "Frame":
        """The frame of a piece of it, from one share of its width to another, as deep as it is."""
        left, right = along
        return Frame(self.at(left, 0), self.at(right, 0), self.at(left, 1), self.at(right, 1))
