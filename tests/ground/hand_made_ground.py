"""A small ground made by hand, 300 by 200 metres: a river from north to south, and a lake with an island.

The west bank is the largest piece of ground, then the east bank, then the island. All of it rises to the
east. Clay comes to the surface in the west, and stone further on.
"""

from typing import Any

import numpy as np
from shapely import MultiPolygon, Polygon, box

from townkit.ground.ground import Ground, Layer
from townkit.ground.maps import cell_centres

CELL = 5.0
ROWS = 40
COLUMNS = 60
WATER_LEVEL = 2.0

RIVER = box(160, -20, 180, 220)
ISLAND = box(225, 85, 255, 115)
LAKE = Polygon(box(200, 60, 280, 140).exterior.coords, [ISLAND.exterior.coords])

WEST = (50.0, 100.0)
EAST = (190.0, 30.0)
ON_ISLAND = (240.0, 100.0)
IN_RIVER = (170.0, 100.0)


def given(**others: Any) -> dict[str, Any]:  # noqa: ANN401
    """All that a site has to give. Tests put faults in it."""
    easts, souths = cell_centres(ROWS, COLUMNS, CELL)
    water = (easts > 160) & (easts < 180)
    in_lake = (easts > 200) & (easts < 280) & (souths > 60) & (souths < 140)
    on_island = (easts > 225) & (easts < 255) & (souths > 85) & (souths < 115)
    water |= in_lake & ~on_island
    values: dict[str, Any] = {
        "cell": CELL,
        "elevation": np.where(water, 0.0, 5 + 0.02 * easts),
        "water": water,
        "water_outline": MultiPolygon([RIVER, LAKE]),
        "wet": (easts > 140) & (easts < 160),
        "rock": np.where(easts < 100, 0, 1),
        "roughness": np.ones((ROWS, COLUMNS)),
        "wood": 0.01 * easts - 1,
        "layers": (Layer("clay", {"clay": 1.0}), Layer("limestone", {"stone": 0.8})),
        "water_level": WATER_LEVEL,
    }
    return values | others


def make_ground(**others: Any) -> Ground:  # noqa: ANN401
    return Ground(**given(**others))
