"""The land as rows of the saved file, for any site: heights, rock, wet ground, contours, and a river.

    save(world, path, words, meta={"flow": currents(ground), ...}, rows=[*land_rows(ground), ...])

The keys are those of today's viewers. Give the first ground: the file shows that, and what moved later has
records of its own.
"""

import math

import numpy as np
from shapely import LineString

from townkit.kernel.export import Row
from townkit.kernel.records import coordinates

from .features import Flow
from .ground import Ground
from .raster import lines_at

EVERY = 2
"""The file has one cell in so many, both ways."""
CONTOURS = 4
"""Metres of height from one contour to the next."""
SHORTEST = 12
"""A contour of no more points than this is left out."""
CONTOUR_DETAIL = 0.9
WATER_DETAIL = 0.08
"""How far a saved line may be off, in metres."""
ARROWS = 190.0
"""Metres along a flow from one arrow to the next."""


def land_rows(ground: Ground) -> list[Row]:
    """The viewers need the grid and one contour or more, and the 3D one a river."""
    return [grid_row(ground), *contour_rows(ground), *river_rows(ground)]


def grid_row(ground: Ground) -> Row:
    """Heights are in tenths of a metre. The rock is the number of its layer, in one digit."""
    part = slice(1, None, EVERY)
    rock = ground.rock[part, part]
    if rock.min() < 0 or rock.max() > 9:
        raise ValueError("the saved file has one digit for the rock of a cell: 0 to 9, and no other layer")
    return {
        "kind": "grid",
        "cell": EVERY * ground.cell,
        "nx": rock.shape[1],
        "ny": rock.shape[0],
        "height": np.round(ground.elevation[part, part] * 10).astype(int).ravel().tolist(),
        "rock": "".join(map(str, rock.ravel().tolist())),
        "flood": "".join("1" if wet else "0" for wet in ground.wet[part, part].ravel().tolist()),
    }


def contour_rows(ground: Ground) -> list[Row]:
    surface = np.where(ground.water, ground.water_level, ground.elevation)
    return [
        {"kind": "contour", "z": height, "g": coordinates(LineString(line), CONTOUR_DETAIL)}
        for height in range(CONTOURS, int(ground.elevation.max()), CONTOURS)
        for line in lines_at(surface, height, ground.cell)
        if len(line) > SHORTEST
    ]


def river_rows(ground: Ground) -> list[Row]:
    """The open water of a land with a flow. A sea moves, so it is not told here."""
    if not ground.features_of(Flow):
        return []
    return [{"kind": "river", "g": coordinates(one, WATER_DETAIL)} for one in ground.water_outline.geoms]


def currents(ground: Ground) -> list[tuple[int, int, float]]:
    """Places along each flow, and the way it runs there, as an angle from the east towards the south."""
    found: list[tuple[int, int, float]] = []
    for flow in ground.features_of(Flow):
        for metres in np.arange(ARROWS / 2, flow.line.length, ARROWS).tolist():
            before, after = (flow.line.interpolate(metres + step) for step in (-6, 6))
            east, south = (before.x + after.x) / 2, (before.y + after.y) / 2
            angle = math.atan2(after.y - before.y, after.x - before.x)
            found.append((round(east), round(south), round(angle, 2)))
    return found
