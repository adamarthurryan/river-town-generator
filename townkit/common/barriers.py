"""Where a wall stands in the way: of walkers, of a lane or a way that is laid, of the way up to a hall. And
the postern of whoever lays a street through it (`break_through`, from `road_net.lay`).

    cost[ask.view(walled)] = 4000.0                 # dear to go through, but at a gate or a postern

The cells of a wall meet side by side, or a way slips through between two that touch only at a corner (2.3).
Round a gate or a postern its cells are open. A stretch that is half built stands in the way as well: it is
there, though it does not count as a wall until the wall is closed.
"""

import numpy as np
import shapely
from shapely import LineString, Point

from townkit.ground.ground import Ground
from townkit.ground.maps import Cells, Marks
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.views import view

from .kinds import Gate, Postern, Wall

OPENING = 1.5
"""Cells from a gate, as far as the cells of the wall round it are open. A street that goes through it aslant
passes over two cells side by side."""
SHARED = 6.0
"""Metres from a gate or a postern, within which a street that crosses the wall goes through it. A guess."""


@view(depends=(Wall, Gate), ground=True)
def walled(ask: Ask) -> Marks:
    """The cells that a wall stands on, but for those round its gates."""
    ground = ask.ground(Ground)
    marks = np.zeros((ground.rows, ground.columns), bool)
    for wall in ask.standing(Wall):
        marks[side_by_side(ground.cells_along(wall.geom))] = True
    if not marks.any():
        return marks
    reach = int(np.ceil(OPENING)) + 1
    for gate in ask.standing(Gate):
        row, column = ground.cell_at((gate.geom.x, gate.geom.y))
        rows = slice(max(0, row - reach), min(ground.rows, row + reach + 1))
        columns = slice(max(0, column - reach), min(ground.columns, column + reach + 1))
        near_rows, near_columns = np.mgrid[rows, columns]
        middles = ground.places_of((near_rows.ravel(), near_columns.ravel()))
        metres = np.hypot(middles[:, 0] - gate.geom.x, middles[:, 1] - gate.geom.y).reshape(near_rows.shape)
        marks[rows, columns] &= metres > OPENING * ground.cell
    return marks


def side_by_side(cells: Cells) -> Cells:
    """The cells along a line, with one more wherever two that follow each other touch only at a corner."""
    rows, columns = cells
    if len(rows) < 2:
        return cells
    aslant = (rows[1:] != rows[:-1]) & (columns[1:] != columns[:-1])
    return np.concatenate([rows, rows[:-1][aslant]]), np.concatenate([columns, columns[1:][aslant]])


def break_through(tx: Transaction, line: LineString) -> list[Postern]:
    """Whoever lays a street through a wall opens a postern there, in the same act, where no gate or postern
    is near. A want would wait a turn, and walkers would slip through a wall that has no way through."""
    made: list[Postern] = []
    for wall in tx.ask.near(Wall, line, 0):
        for east, south in shapely.get_coordinates(line.intersection(wall.geom)).tolist():
            place = Point(east, south)
            if not any(gate.geom.distance(place) <= SHARED for gate in tx.ask.near(Gate, place, SHARED)):
                made.append(tx.add(Postern, geom=place, title=wall.postern))
    return made
