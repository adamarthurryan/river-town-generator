"""What a pack may import to write logic of its own: a project, a cause, a field or a view.

Most of a pack describes, with `townkit.author`. What only one people does, such as the dead ends of
the Maghreb, is a class in its pack, in a file of its own. It is written with this module, and with nothing
else of `townkit`, nor numpy, nor shapely. So what it may lean on is said here, and stays put while what is
behind it changes.

**A project** builds on `Project` and writes `options`, `years` and `carry_out` (see
`townkit.model.projects`). Or it builds on one of the vocabulary, such as `CutLane`, and writes only what
differs: each method that a subclass may write says so in its docstring. It is handed a `Case` for its
options, and a `Transaction` and a `Chosen` to carry one out. What it makes or ends is a record of `common`:
`Road`, `Plot`, `Building`. Why is a `Reason`, whose key begins with that of the want, and whose sentence the
project gives in `sentences`.

**A cause** builds on `Condition`, or on `Cause` if it is about members, and says how much is `Lack`ing.

**A field** builds on `Field` (in `townkit.author`) and reads the views it names in `reads`. **A view** is a
`View` of what stands: its name, how it is worked out from an `Ask`, and what it depends on.

**The shapes** of what stands are those of the geometry library, and a pack uses their methods (`buffer`,
`intersection`, `reverse`, `area`). It makes no new shape but by these, and by the helpers below. **The maps**
are arrays, read at cells (`Ground.cells_at`) and added up as numbers are. A helper below makes an array of a
list.
"""

from collections.abc import Iterable, Sequence
from typing import Any

import numpy as np
import shapely
from shapely import LineString

from townkit.common.consequences import IN_A_TOWN, InATown
from townkit.common.cut_lane import Behind, FewFreePlaces, Target
from townkit.common.frame import Frame
from townkit.common.kinds import Building, Compound, GradeChange, Landmark, Plot, Road
from townkit.common.plot_form import Lot, PlotForm
from townkit.common.walking import NEW_STREET, NO_STREET, ON_FOOT, Streets, streets
from townkit.ground.field import NOT_SAID, Places
from townkit.ground.ground import Ground
from townkit.ground.maps import Cells, Counts, Marks, Numbers, Place
from townkit.ground.raster import distance_to
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Record
from townkit.kernel.views import View, view
from townkit.model.causes import Cause, Condition, Eyes, Lack
from townkit.model.projects import Case, Chosen, Column, Options, Project

Draws = np.random.Generator
"""A stream of draws, such as a project is handed with its options, or a plot form to lay out lots."""

__all__ = [
    "IN_A_TOWN",
    "NEW_STREET",
    "NO_STREET",
    "NOT_SAID",
    "ON_FOOT",
    "Ask",
    "Behind",
    "Building",
    "Case",
    "Cause",
    "Draws",
    "Cells",
    "Chosen",
    "Column",
    "Compound",
    "Condition",
    "Counts",
    "Eyes",
    "FewFreePlaces",
    "Frame",
    "GradeChange",
    "Ground",
    "Group",
    "InATown",
    "Lack",
    "Landmark",
    "LineString",
    "Lot",
    "Marks",
    "Numbers",
    "Options",
    "Place",
    "Places",
    "Plot",
    "PlotForm",
    "Project",
    "Reason",
    "Record",
    "Road",
    "Streets",
    "Target",
    "Transaction",
    "View",
    "clear_of",
    "distance_to_lines",
    "facing_streets",
    "nearest_of",
    "numbers",
    "rows_of",
    "streets",
    "view",
]


def numbers(values: Iterable[float]) -> Numbers:
    """An array of numbers, to be added up with maps and fields."""
    return np.array(list(values), float)


def rows_of(marks: Marks) -> Counts:
    """The numbers of the lines that are marked: to keep those of a table, such as `Behind.part`."""
    return np.flatnonzero(marks)


def distance_to_lines(ground: Ground, lines: Sequence[LineString]) -> Numbers:
    """Metres from each cell to the nearest of some lines, in a straight line. Infinite if there are none."""
    marks = np.zeros((ground.rows, ground.columns), bool)
    for line in lines:
        marks[ground.cells_along(line)] = True
    return distance_to(marks, ground.cell)


def clear_of(ask: Ask, places: Numbers, kinds: Sequence[type[Record[Any]]], metres: float) -> Marks:
    """Which places have nothing of these kinds standing within so many metres."""
    shapes = [thing.geom for kind in kinds for thing in ask.standing(kind)]
    clear = np.ones(len(places), bool)
    if not shapes or not len(places):
        return clear
    tree = shapely.STRtree(shapes)
    near, _ = tree.query(shapely.points(places), predicate="dwithin", distance=metres)
    clear[near] = False
    return clear


def facing_streets(found: Streets, ground: Ground, places: Places) -> Counts:
    """The id of the street in front of each place: what it says it faces, or else the street nearest to its
    front. `NEW_STREET` for one that is not there yet, and `NO_STREET` if there is no street at all."""
    rows, columns = found.nearest
    fronts = ground.cells_at(places.fronts)
    nearest = found.ids[rows[fronts], columns[fronts]]
    return np.where(places.facing == NOT_SAID, nearest, places.facing)


def nearest_of[Thing: Record[Any]](things: Iterable[Thing], place: Sequence[float]) -> Thing | None:
    """Of some things, the one nearest to a place, or None if there are none."""
    point = shapely.Point(place)
    return min(things, key=lambda thing: thing.geom.distance(point), default=None)
