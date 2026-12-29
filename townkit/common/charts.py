"""Maps of fields for the viewer, such as land value, drawn now and then while a town grows.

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


def grid(ground: Ground) -> Row:
    """Where the points of the maps are, for the meta of the saved file."""
    columns = len(range(EVERY // 2, ground.columns, EVERY))
    return {"cell": EVERY * ground.cell, "nx": columns, "first": (EVERY // 2 + 0.5) * ground.cell}
