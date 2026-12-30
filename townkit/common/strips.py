"""The plot form `strips`: long plots side by side that hang from a street, with the short side on it.

The house stands on the front, and the yard behind it has room for work, beasts and later building.
"""

from collections.abc import Iterable
from typing import ClassVar

import numpy as np
import shapely
from shapely import LineString

from townkit.ground.maps import Numbers, Place
from townkit.kernel.params import guess, param

from .frame import Frame
from .plot_form import PlotForm


class Strips(PlotForm):
    """Long plots side by side, with the short side on the street.

    The shape is that of the old generator, and so are the numbers that have a default here."""

    seldom_set: ClassVar[tuple[str, ...]] = ("bank", "apart", "least", "uneven", "breaks", "gap", "turn")

    width: tuple[float, float] = param((7.0, 12.5), "m", "along the street: the least and the most", least=1)
    depth: tuple[float, float] = param((28.0, 44.0), "m", "back from the street: the same", least=1)
    uneven: float = param(guess(1.5), "m", "how much deeper or less deep one is than the rest of its row")
    breaks: float = param(guess(0.12), "share", "how often a row of plots stops", least=0, most=1)
    gap: tuple[float, float] = param(guess((2.5, 5.0)), "m", "what is left open where a row stops", least=0)
    turn: float = param(
        guess(5.0), "m", "the piece of street, each way, that says how a side runs", least=0.1
    )

    def lots_along(self, line: LineString, rng: np.random.Generator, setback: float) -> Iterable[Frame]:
        for side in (1, -1):
            row = self.row(line.length, rng)
            starts, ends, depths = np.array(row).reshape(-1, 3).T
            fronts = [self.beside(line, along, side) for along in (starts, ends)]
            corners = [
                corner
                for places, across in fronts
                for corner in (
                    places + setback * across,
                    places + (setback + depths[:, None]) * across,
                )
            ]
            for start, back_start, end, back_end in zip(
                *(corner.tolist() for corner in corners), strict=True
            ):
                frame = Frame(as_place(start), as_place(end), as_place(back_start), as_place(back_end))
                if frame.part().is_valid:
                    yield frame

    def row(self, length: float, rng: np.random.Generator) -> list[tuple[float, float, float]]:
        """Plots along so many metres: from where to where, and how deep. Those of a row are about as deep."""
        found: list[tuple[float, float, float]] = []
        along = float(rng.uniform(0, 3))
        depth = float(rng.uniform(*self.depth))
        while along + (width := float(rng.uniform(*self.width))) <= length:
            found.append((along, along + width, depth + float(rng.uniform(-self.uneven, self.uneven))))
            along += width
            if rng.random() < self.breaks:
                along += float(rng.uniform(*self.gap))
                depth = float(rng.uniform(*self.depth))
        return found

    def beside(self, line: LineString, along: Numbers, side: int) -> tuple[Numbers, Numbers]:
        """Places on a street, and the way across it there: one metre to one side."""
        before, here, after = (
            shapely.get_coordinates(shapely.line_interpolate_point(line, np.clip(metres, 0, line.length)))
            for metres in (along - self.turn, along, along + self.turn)
        )
        ahead = after - before
        ahead /= np.maximum(np.hypot(*ahead.T), 1e-6)[:, None]
        return here, side * np.column_stack([-ahead[:, 1], ahead[:, 0]])

    def needs_open(self, frame: Frame) -> LineString:
        """Most of the front, and the ground behind it as far as a house reaches."""
        return LineString([frame.at(0.15, 0.04), frame.at(0.85, 0.04), frame.at(0.5, 0.28)])


def as_place(numbers: list[float]) -> Place:
    east, south = numbers
    return east, south
