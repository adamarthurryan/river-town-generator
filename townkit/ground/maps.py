"""Maps, places and cells: what they are, and the few helpers that every ground needs.

A map is an array with a number for each cell, as [row, column]. Row 0 is the north edge, and column 0 the
west edge. A place is the other way round, metres to the east first and then metres to the south.
"""

from collections.abc import Sequence
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray

type Numbers = NDArray[np.floating[Any]]
type Marks = NDArray[np.bool_]
"""A map that says yes or no of each cell."""
type Counts = NDArray[np.int64]

type Place = tuple[float, float]
"""Metres to the east and to the south, from the north-west corner of the map."""

type Cell = tuple[int, int]
"""The row and the column of one cell. `some_map[cell]` reads the map there."""

type Cells = tuple[NDArray[np.intp], NDArray[np.intp]]
"""The rows and the columns of many cells. `some_map[cells]` reads the map at all of them."""


def locked[Kind: np.generic](values: NDArray[Kind]) -> NDArray[Kind]:
    """The same array, which can now only be read."""
    values.setflags(write=False)
    return values


def same_maps(these: Sequence[NDArray[Any]], those: Sequence[NDArray[Any]]) -> bool:
    """Whether two lists of maps are the same, map by map: the same objects, or equal."""
    return len(these) == len(those) and all(
        one is other or np.array_equal(one, other) for one, other in zip(these, those, strict=True)
    )


def cell_centres(rows: int, columns: int, cell: float) -> tuple[Numbers, Numbers]:
    """Two maps: how far to the east the middle of each cell is, and how far to the south, in metres."""
    easts, souths = np.meshgrid((np.arange(columns) + 0.5) * cell, (np.arange(rows) + 0.5) * cell)
    return locked(easts), locked(souths)


def cells_at(places: ArrayLike, shape: tuple[int, ...], cell: float) -> Cells:
    """The cells that places are in, on maps of a shape: `slope[cells_at(places, slope.shape, cell)]`.

    For a site that looks at its maps before there is a ground. A ground has a `cells_at` of its own. A place
    off the map is taken to be in the nearest cell at the edge.
    """
    easts, souths = np.asarray(places, float).reshape(-1, 2).T
    rows = np.clip((souths // cell).astype(np.intp), 0, shape[0] - 1)
    columns = np.clip((easts // cell).astype(np.intp), 0, shape[1] - 1)
    return rows, columns
