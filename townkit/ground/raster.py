"""Work over whole maps: ways and what they cost, the nearest of some cells, smoothing, connected pieces.

    ways = ways_from(cost, ground.cells_at(centre), ground.cell)
    ways.distance[ground.cell_at(place)]                # metres of level going, infinite if there is no way
    ground.places_of(ways.back(ground.cell_at(place)))  # from the place to the centre

    nearest = nearest_marked(on_track, ground.cell)
    ways.distance[nearest.cells]                        # for each cell, that from the track nearest to it

All calls to scipy and scikit-image are here, for neither has types. Nothing here knows what a map is about.

A map of cost says what each metre through a cell costs, where a metre of level going costs 1. A way goes from
the middle of a cell to the middle of one of the eight round it, half of it at the cost of each cell. What a
cell may cost:

- **Infinite:** no way goes in or out. A cell behind such cells cannot be reached, and nor can they.
- **Very much:** a way goes through all the same if there is no other, or if all others cost more. So 4000 is
  a high price and no barrier.
- **Nothing** is allowed. Less than nothing is refused, and so is what is no number.

Two cells that touch only at a corner do not close the gap between them: a way slips through aslant. The cells
of a barrier must meet side by side.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import NamedTuple, cast

import numpy as np
from numpy.typing import NDArray
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, label, map_coordinates
from skimage.graph import MCP_Geometric
from skimage.measure import find_contours

from .maps import Cell, Cells, Counts, Marks, Numbers, locked

# ---- Ways, and what they cost


class NoWayError(Exception):
    """There is no way between two places: cells of infinite cost lie between them, or under one of them."""


@dataclass(frozen=True, eq=False, repr=False)
class Ways:
    """The cheapest way from the nearest of some starts to every cell. `ways_from` makes it.

    It is these two maps and nothing else, so whatever can bring them up to date can make another.
    """

    distance: Numbers
    """What the way to each cell costs, in metres of level going. Infinite where there is none."""
    before: NDArray[np.intp]
    """The cell that each was reached from, by its number in the flattened map. A start has its own number,
    and so has a cell that cannot be reached."""

    def back(self, cell: Cell) -> Cells:
        """The way from a cell back to the start it was reached from, with both ends. Or `NoWayError`."""
        number = int(np.ravel_multi_index(cell, self.distance.shape))
        self._check_reached(np.array([number]))
        numbers = [number]
        while (before := self.before.item(number)) != number:
            number = before
            numbers.append(number)
        rows, columns = np.unravel_index(numbers, self.distance.shape)
        return rows, columns

    def count_back(self, cells: Cells) -> Counts:
        """How many of the ways back from these cells go through each cell of the map, both ends counted.

        A cell that is given twice counts twice. `NoWayError` if one of them cannot be reached.
        """
        numbers = np.ravel_multi_index(cells, self.distance.shape)
        self._check_reached(numbers)
        count = np.zeros(self.distance.size, np.int64)
        # All go one step at a time, side by side. Whoever is at a start is done.
        while numbers.size:
            np.add.at(count, numbers, 1)
            before = self.before[numbers]
            numbers = before[before != numbers]
        return count.reshape(self.distance.shape)

    def _check_reached(self, numbers: NDArray[np.intp]) -> None:
        lost = numbers[np.isinf(self.distance.ravel()[numbers])]
        if lost.size:
            row, column = np.unravel_index(lost[0], self.distance.shape)
            raise NoWayError(f"row {row}, column {column} cannot be reached from any start")


def ways_from(cost: Numbers, starts: Cells, cell: float) -> Ways:
    """The cheapest ways from one or many cells to all others, over a map of cost. `cell` is in metres.

    With no start, no cell can be reached. A start on a cell of infinite cost reaches only itself.
    """
    check_cost(cost)
    numbers = np.arange(cost.size)
    # This also refuses a start off the map.
    if not np.ravel_multi_index(starts, cost.shape).size:
        return Ways(locked(np.full(cost.shape, np.inf)), locked(numbers))
    sweep = MCP_Geometric(cost, fully_connected=True)
    found, directions = sweep.find_costs(np.column_stack(starts))
    direction = np.asarray(directions).ravel()
    # A number below 0 is no direction: the cell is a start, or cannot be reached.
    moved = direction >= 0
    steps = np.asarray(sweep.offsets) @ [cost.shape[1], 1]
    before = numbers.copy()
    before[moved] -= steps[direction[moved]]
    return Ways(locked(np.asarray(found) * cell), locked(before))


def route(cost: Numbers, start: Cell, end: Cell) -> Cells:
    """The cheapest way from one cell to another, with both. `NoWayError` if there is none.

    It looks no further than it must, so for one way it is quicker than `ways_from`.
    """
    check_cost(cost)
    # This refuses a cell off the map.
    np.ravel_multi_index(np.transpose([start, end]), cost.shape)
    sweep = MCP_Geometric(cost, fully_connected=True)
    found, _ = sweep.find_costs([start], [end])
    if np.isinf(found[end]):
        raise NoWayError(
            f"there is no way from row {start[0]}, column {start[1]} to row {end[0]}, column {end[1]}"
        )
    rows, columns = np.array(sweep.traceback(end), np.intp).T
    return rows, columns


def check_cost(cost: Numbers) -> None:
    """Refuses what scikit-image would take for a barrier without a word, or crash on."""
    fine = cost >= 0
    if not fine.all():
        row, column = np.argwhere(~fine)[0]
        raise ValueError(
            f"the map of cost has {cost[row, column]} in row {row}, column {column}: a cost is 0 or more, "
            "and infinite where nobody can go"
        )


# ---- The nearest of some cells, in a straight line


class Nearest(NamedTuple):
    distance: Numbers
    """Metres from each cell to the nearest marked one, middle to middle."""
    cells: Cells
    """Which one that is. Two maps, of rows and of columns: `some_map[nearest.cells]` is a map of what each
    cell finds at the marked cell nearest to it."""


def distance_to(marks: Marks, cell: float) -> Numbers:
    """Metres from each cell to the nearest marked one, middle to middle. Infinite if none is marked."""
    if not marks.any():
        return locked(np.full(marks.shape, np.inf))
    return locked(cast(Numbers, distance_transform_edt(~marks)) * cell)


def nearest_marked(marks: Marks, cell: float) -> Nearest:
    """The same, and which one it is. Refused if none is marked, for then there is no nearest."""
    if not marks.any():
        raise ValueError("no cell is marked, so none is the nearest")
    found = distance_transform_edt(~marks, return_indices=True)
    distance, (rows, columns) = cast(tuple[Numbers, NDArray[np.int32]], found)
    return Nearest(locked(distance * cell), (locked(rows.astype(np.intp)), locked(columns.astype(np.intp))))


# ---- Smoothing, noise and pieces


def smoothed(values: Numbers, width: float) -> Numbers:
    """The map with each cell made the mean of those round it, the near ones counting most (a Gaussian). The
    width is in cells."""
    return cast(Numbers, gaussian_filter(values, width))


def read_between(values: Numbers, rows: Numbers, columns: Numbers) -> Numbers:
    """A map read at rows and columns that need not be whole, each from the four cells round it. Beyond the
    edge it is the nearest cell."""
    return cast(Numbers, map_coordinates(values, [rows, columns], order=1, mode="nearest"))


def noise(
    rng: np.random.Generator,
    shape: tuple[int, int],
    cell: float,
    *,
    widths: Sequence[float],
    strengths: Sequence[float],
) -> Numbers:
    """A map of humps and hollows at random, such as hills: broad ones, with smaller ones on top of them.

    `widths` says how broad each sort is, in metres (a Gaussian): the tops of two humps are some four times as
    far apart. `strengths` says how high each sort is, as a standard deviation. Each has exactly that on every
    map, so a small map of broad humps has as much height in it as a large one. The mean is only near 0.
    """
    if len(widths) != len(strengths):
        raise ValueError(f"{len(widths)} widths of noise need as many strengths, not {len(strengths)}")
    rows, columns = shape
    margin = NOISE_MARGIN
    total = np.zeros(shape)
    for width, strength in zip(widths, strengths, strict=True):
        draws = rng.standard_normal((rows + 2 * margin, columns + 2 * margin))
        humps = smoothed(draws, width / cell)[margin:-margin, margin:-margin]
        total += strength * humps / humps.std()
    return locked(total)


NOISE_MARGIN = 100
"""Cells drawn round the map and cut off again, for humps are drawn out along the edge of what is smoothed."""


def grown(marks: Marks) -> Marks:
    """The marked cells, and the eight round each."""
    return cast(Marks, binary_dilation(marks, np.ones((3, 3), bool)))


def pieces_of(marks: Marks) -> Counts:
    """The connected pieces of the marked cells, numbered from 1, the largest first. The rest is 0.

    Cells that touch only at a corner are not connected.
    """
    pieces, count = cast(tuple[Counts, int], label(marks))
    sizes = np.bincount(pieces.ravel(), minlength=count + 1)[1:]
    number = np.zeros(count + 1, np.int64)
    number[1 + np.argsort(-sizes, kind="stable")] = np.arange(1, count + 1)
    return locked(number[pieces])


def lines_at(values: Numbers, level: float, cell: float, first: float = 0.5) -> list[Numbers]:
    """The lines along which a map has a value, each as an array with a line for each place.

    `first` says where the middle of the first cell is, in cells: less than 0.5 for a map with a margin.
    """
    return [(line[:, ::-1] + first) * cell for line in cast(list[Numbers], find_contours(values, level))]
