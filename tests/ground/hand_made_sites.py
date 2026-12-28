"""Two tiny sites made by hand: a valley with a stream and a ford, and an island in the sea.

They are written as a site in packs/ is: `test_structure.py` holds this file to what such a one may import.
"""

import numpy as np
from shapely import LineString, MultiPolygon, Point, Polygon, box

from townkit.author import (
    CROSSING,
    FLOW,
    SHORE,
    WATERWAY,
    Crossing,
    Flow,
    Ground,
    Layer,
    MapSize,
    Place,
    Shore,
    Site,
    WayIn,
    WaysByLand,
    cell_centres,
    guess,
    param,
)

SMALL = MapSize(width=420, height=300, cell=10)

ROCK = (Layer("clay", {"clay": 1.0}),)


class Valley(Site):
    """A stream runs from west to east near the north edge. The land rises to the south from its bank."""

    provides = (CROSSING, FLOW)
    by_land: WaysByLand = WaysByLand(count=4, apart=150, from_water=10)

    north_bank: float = param(guess(22.0), "m", "how far the stream is from the north edge")
    south_bank: float = param(guess(48.0), "m", "where its other bank is, from the same edge")
    ford_wait: float = param(
        guess(150.0), "m", "what it costs to wade through, in metres of level going", least=0
    )

    def make_ground(self, seed: int, size: MapSize) -> Ground:
        _, souths = cell_centres(size.rows, size.columns, size.cell)
        water = (souths > self.north_bank) & (souths < self.south_bank)
        height = np.maximum(0, (souths - self.south_bank - 4) / 10)
        middle = (self.north_bank + self.south_bank) / 2
        ford = Crossing(
            place=(size.width / 2 + 19, middle),
            across=(0.0, 1.0),
            width=self.south_bank - self.north_bank,
            wait=self.ford_wait,
            approach=9,
            breadth=20,
        )
        return Ground(
            cell=size.cell,
            elevation=np.where(water, -2, height),
            water=water,
            water_outline=MultiPolygon([box(0, self.north_bank, size.width, self.south_bank)]),
            wet=~water & (height < 1),
            rock=np.zeros(water.shape, int),
            roughness=self.rng(seed, "roughness").uniform(0.9, 1.1, water.shape),
            wood=height / 20,
            layers=ROCK,
            water_level=-1,
            features=(ford, Flow(LineString([(0, middle), (size.width, middle)]))),
        )

    def start(self, ground: Ground) -> Place | None:
        [ford] = ground.features_of(Crossing)
        return ford.place


class Island(Site):
    """A round island, and sea on all sides. One can come only by boat."""

    provides = (SHORE, WATERWAY)

    radius: float = param(guess(100.0), "m", "how large the island is", least=20)

    def make_ground(self, seed: int, size: MapSize) -> Ground:
        easts, souths = cell_centres(size.rows, size.columns, size.cell)
        coast = Point(size.width / 2, size.height / 2).buffer(self.radius).exterior
        inland = self.radius - np.hypot(easts - size.width / 2, souths - size.height / 2)
        return Ground(
            cell=size.cell,
            elevation=inland / 20,
            water=inland < 0,
            water_outline=MultiPolygon([Polygon(box(0, 0, size.width, size.height).exterior, [coast])]),
            wet=np.zeros(inland.shape, bool),
            rock=np.zeros(inland.shape, int),
            roughness=np.ones(inland.shape),
            wood=np.zeros(inland.shape),
            layers=ROCK,
            water_level=0,
            features=(Shore(sea=(5, 5)),),
        )

    def start(self, ground: Ground) -> Place | None:
        """On the south coast."""
        return ground.width / 2, ground.height / 2 + self.radius - 15

    def ways_in(self, ground: Ground, start: Place, seed: int) -> list[WayIn]:
        by_land = super().ways_in(ground, start, seed)
        return [*by_land, WayIn((ground.width / 2, ground.height - 8), "water")]


def valley() -> Valley:
    return Valley(name="valley", climate="green", water_name="the stream")


def island() -> Island:
    return Island(name="island", climate="dry", water_name="the sea")
