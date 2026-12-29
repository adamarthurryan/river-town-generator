"""Maps of fields for the viewer, such as land value, drawn now and then while a town grows; and the sea bed.

    charts = Charts(fields, {"land_value": "Land value"})
    run = Run(..., noted=(charts,))
    ...
    rows = charts.rows()                    # for the saved file, with `charts.grid(ground)` in its meta

Nobody in the town reads them. A field is read as it is at the end of a turn, at one cell in so many each way,
and written as text: one sign for each point, from 0 at the low end of what the field `runs` over to z at the
high end. The old generator did the same (`rivertown/fields.py`, `chart`; row 99 of the old decisions).
"""

from collections.abc import Mapping

import numpy as np

from townkit.ground.features import Shore
from townkit.ground.ground import Ground
from townkit.kernel.export import Row
from townkit.kernel.world import World
from townkit.model.fields import Fields, Weights
from townkit.model.outlook import Outlook

CHARTED_EVERY = 50
"""Years from one map to the next. The last turn has one too."""
EVERY = 4
"""Cells from one point of a map to the next: 20 m on cells of 5 m, as the old maps."""
SIGNS = "0123456789abcdefghijklmnopqrstuvwxyz"


class Charts:
    """The maps that a culture shows its readers, each by the name of its field, with a title."""

    def __init__(self, fields: Fields, titles: Mapping[str, str]) -> None:
        self.fields = fields.used_by(Weights("the maps for the viewer", dict.fromkeys(titles, 1.0)))
        self.titles = dict(titles)
        self.drawn: dict[str, list[tuple[int, str]]] = {name: [] for name in titles}

    def __call__(self, world: World) -> None:
        clock = world.clock
        if not self.titles or not (clock.every(CHARTED_EVERY) or clock.now == clock.last):
            return
        outlook = Outlook(world, self.fields)
        for name, drawn in self.drawn.items():
            low, high = self.fields.find(name, "the maps for the viewer").runs
            values = outlook.map_of(name, every=EVERY).ravel()
            signs = np.clip(np.round((values - low) / (high - low) * (len(SIGNS) - 1)), 0, len(SIGNS) - 1)
            drawn.append((world.year, "".join(SIGNS[int(one)] for one in signs)))

    def rows(self) -> list[Row]:
        """A row of the kind `map` for each field, with the maps of all years."""
        rows: list[Row] = []
        for name, title in self.titles.items():
            field = self.fields.find(name, "the maps for the viewer")
            at = [[year, text] for year, text in self.drawn[name]]
            rows.append(
                {"kind": "map", "field": name, "title": title, "low": field.low, "high": field.high, "at": at}
            )
        return rows


class SeaBed:
    """How deep the sea is, drawn each time the ground has moved, for the viewer to shade the water by.

    Nobody in the town reads it. The points are those of the maps of fields. Each is one sign, from 0 at the
    water's edge to z at `DEEP` metres and deeper; dry ground is 0 too. As the old `Land.depth`.
    """

    DEEP = 9.0
    """Metres. The sea is drawn as deep as can be from here on."""

    def __init__(self) -> None:
        self.drawn: list[tuple[int, str]] = []
        self._last: Ground | None = None

    def __call__(self, world: World) -> None:
        ground = world.ask.ground(Ground)
        if ground is self._last or not ground.features_of(Shore):
            return
        self._last = ground
        part = slice(EVERY // 2, None, EVERY)
        depth = np.where(ground.water, ground.water_level - ground.elevation, 0)[part, part]
        signs = np.clip(np.round(depth / self.DEEP * (len(SIGNS) - 1)), 0, len(SIGNS) - 1)
        self.drawn.append((world.year, "".join(SIGNS[int(one)] for one in signs.ravel())))

    def rows(self) -> list[Row]:
        """A row of the kind `depth`, with the beds of all years. None, where there is no sea."""
        return [{"kind": "depth", "at": [[year, text] for year, text in self.drawn]}] if self.drawn else []


def grid(ground: Ground) -> Row:
    """Where the points of the maps are, for the meta of the saved file."""
    columns = len(range(EVERY // 2, ground.columns, EVERY))
    return {"cell": EVERY * ground.cell, "nx": columns, "first": (EVERY // 2 + 0.5) * ground.cell}
