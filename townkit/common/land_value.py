"""Land value: what a place is worth beside the homes of the town, as a field that people weigh.

    Culture(..., land_value=LandValue(needs={"centrality": 1.0, "traffic": 0.1, "nuisance": -0.5}))
    TakePlot(..., lean={"land_value": 1.0})          # the rich look for dear land, the poor for cheap

It is the old generator's `appraise` (`rivertown/fields.py`). The fields of `needs` are weighed on a grid of
points over the whole map, each read as if it stood on the nearest street. Away from a street the value fades.
The map is smoothed, for a street shares its name. Then it is measured against the plots people live on: 0 for
the average one, 1 for one spread dearer.

It is worked out once in a turn, when people look round, as all such maps are (row 377 of `DECISIONS.md`).
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from functools import cached_property
from typing import Any, ClassVar

import numpy as np

from townkit.ground.field import Field, Places, Sight, Unit, fading
from townkit.ground.ground import Ground
from townkit.ground.maps import Numbers
from townkit.ground.raster import read_between, smoothed
from townkit.kernel.ask import Ask
from townkit.kernel.capabilities import Capability
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.views import View
from townkit.model.fields import Weights

from .centres import HEART
from .fields import homes
from .walking import centres_of, streets

NAME = "land_value"


class LandValue(Parameters):
    """What makes land dear or cheap: fields, weighed as in `needs`, from the nearest street. It is the field
    `land_value`: 0 for the average home, 1 where it is a spread dearer, -1 as much cheaper."""

    needs: Mapping[str, float] = field(default_factory=dict[str, float])
    """The weight of each field, as a project has them."""
    smooth: float = param(guess(25.0), "m", "how far a street shares its name: the width of the smoothing")
    street: float = param(guess(40.0), "m", "ground this near a street is worth what the street is", least=0)
    fade: float = param(guess(60.0), "m", "beyond that, how far about a third is left", least=1)


GRID = 20.0
"""Metres between the points land is valued at, or the nearest whole number of cells, as in the old one."""
MOST = 2.0
"""Spreads. Dearer or cheaper than this counts as no more."""
LEAST_SPREAD = 0.1
"""What the spread of the values at homes is taken to be at least, so a hamlet of alike plots is not torn
apart by small differences."""


@dataclass(frozen=True, eq=False)
class Valued:
    """Land value at the points of a grid."""

    values: Numbers
    every: int
    """Cells from one point to the next. The first is in the middle of the cell at half of that."""

    def at(self, ground: Ground, places: Numbers) -> Numbers:
        """Read at places, from the four points round each."""
        rows = (places[:, 1] / ground.cell - 0.5 - self.every // 2) / self.every
        columns = (places[:, 0] / ground.cell - 0.5 - self.every // 2) / self.every
        return read_between(self.values, rows, columns)


class Appraised(Field):
    """Land value as a field. `land_value_field` makes it from a `LandValue` and the fields it weighs."""

    name: str = NAME
    meaning: str = (
        "what land is worth beside the plots that people live on: 0 for the average one, 1 where it is a "
        "spread dearer, -1 a spread cheaper, and no more than 2 either way"
    )
    low: str = "Cheap land"
    high: str = "Dear land"
    measures: str = "Value of the land, beside the average home"
    unit: ClassVar[Unit] = Unit()
    runs: ClassVar[tuple[float, float]] = (-MOST, MOST)

    value: LandValue
    weighed: tuple[Field, ...]
    """The fields of `value.needs`, in that order."""

    @property
    def requires(self) -> tuple[Capability, ...]:
        return tuple(dict.fromkeys(one for field in self.weighed for one in field.requires))

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.valued,)

    @cached_property
    def valued(self) -> View[Valued]:
        numbers = Weights(f"{self}", self.value.needs).numbers
        weights = [numbers[field.name] for field in self.weighed]

        def work_out(ask: Ask) -> Valued:
            ground = ask.ground(Ground)
            every = max(1, round(GRID / ground.cell))
            grid = Places.over(ground, every)
            found = ask.view(streets)
            cells = ground.cells_at(grid.middles)
            nearest = found.nearest[0][cells], found.nearest[1][cells]
            # Each point as if it stood on the street nearest to it, and faced that.
            places = Places(grid.middles, ground.places_of(nearest), found.ids[nearest])
            total = np.zeros(len(places))
            for weight, one in zip(weights, self.weighed, strict=True):
                total += weight * one.at(Sight(one, ground, ask), places)
            total *= fading(np.maximum(0, found.distance[cells] - self.value.street), self.value.fade)
            rows = len(range(every // 2, ground.rows, every))
            values = smoothed(total.reshape(rows, -1), self.value.smooth / (every * ground.cell))
            where = ask.view(homes)
            if not len(where):
                where = ask.view(centres_of(HEART))
            here = Valued(values, every).at(ground, where) if len(where) else np.zeros(1)
            return Valued((values - here.mean()) / max(float(here.std()), LEAST_SPREAD), every)

        depends = [streets, homes, centres_of(HEART), *(view for one in self.weighed for view in one.reads)]
        return View("the land value", work_out, list(dict.fromkeys(depends)), ground=True)

    def at(self, sight: Sight, places: Places) -> Numbers:
        values = sight.view(self.valued).at(sight.ground, places.middles)
        return np.clip(values, -MOST, MOST)


def land_value_field(value: LandValue, fields: Iterable[Field]) -> Appraised:
    """The field, with those that it weighs. A name in `needs` that is no field is left out here, and `check`
    refuses it."""
    by_name = {field.name: field for field in fields}
    weighed = tuple(by_name[name] for name in value.needs if name in by_name and name != NAME)
    return Appraised(value=value, weighed=weighed)
