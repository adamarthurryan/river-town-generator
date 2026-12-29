"""Travellers stop where their ways meet, and that becomes the heart of the town.

They look along the roads, near what drew them here, such as a ford. The best place is busy, level, dry and
not far from there. Dry is the field `flood`, which homes weigh too. It keeps off the water. It is a place on
a road, so it is there before any house is.

If the heart is lost, as to the sea, they stop again where their ways meet now, and the middle of the town
moves. That is told, as the old generator told it (`losses.take`).
"""

from collections.abc import Mapping
from typing import ClassVar

import numpy as np
import shapely
from shapely import Point

from townkit.ground.features import Bluff
from townkit.ground.field import PERCENT, Places, Unit
from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.kernel.capabilities import Capability
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.reasons import Fact, Reason, check_facts
from townkit.model.actors import members_of
from townkit.model.projects import Case, Chosen, Column, Options, Project

from .centres import HEART
from .comers import Comers, drawn_to, travellers_on
from .kinds import Heart, Road


class FindHeart(Project[Place]):
    """Travellers stop at the best place on their roads, and that becomes the middle of the town.

    The numbers are those of the old generator. It has no source for them."""

    seldom_set: ClassVar[tuple[str, ...]] = ("within", "dry", "in_sight", "step")

    name: str = "find_heart"
    own = (
        Column("passing", guess(0.35), "travellers who come by", "Travellers who come by"),
        Column(
            "away",
            guess(-1 / 90),
            "metres from what draws people here",
            "Distance to what draws people here",
            Unit(" m"),
        ),
        Column("slope", guess(-14.0), "metres up for each metre along", "Slope of the ground", PERCENT),
        Column(
            "bluff",
            guess(1.2),
            "1 if a height that stands out is near",
            "Whether a height that stands out is near (1 if so, 0 if not)",
        ),
    )

    # A point is its own front and middle, so where it floods, `flood` is 2. The old weight of wet ground was
    # -2.2, for 1 where it floods.
    by_default: ClassVar[Mapping[str, float]] = {"flood": guess(-1.1)}

    within: float = param(guess(260.0), "m", "how far from what draws people here they stop", least=0)
    dry: float = param(guess(33.0), "m", "how far from open water, or more", least=0)
    in_sight: float = param(guess(260.0), "m", "how near a height must be to count", least=0)
    step: float = param(guess(10.0), "m", "how far apart the places are that are looked at", least=1)
    told_again: str = "The middle of the town moves"
    note_again: str = "It lies {metres} m from where it was."

    @property
    def provides(self) -> tuple[Capability, ...]:
        return (HEART,)

    def options(self, case: Case) -> Options[Place]:
        ground = case.ask.ground(Ground)
        draws = {drawn_to(case.ask, one) for one in members_of(case.ask, case.want.actor, Comers)}
        spots: list[Place] = []
        facing: list[int] = []
        passing: list[float] = []
        away: list[float] = []
        for road in case.ask.standing(Road):
            travellers = travellers_on(case.ask, road)
            for metres in np.arange(0, road.geom.length, self.step).tolist():
                spot = road.geom.interpolate(metres)
                place = (spot.x, spot.y)
                far = min((spot.distance(Point(draw)) for draw in draws), default=np.inf)
                if far > self.within or ground.distance_to_water[ground.cell_at(place)] < self.dry:
                    continue
                spots.append(place)
                facing.append(road.id)
                passing.append(travellers)
                away.append(far)
        cells = ground.cells_at(spots)
        bluffs = [bluff.place for bluff in ground.features_of(Bluff)]
        in_sight = shapely.dwithin(
            shapely.points(np.reshape(spots, (-1, 2))), shapely.MultiPoint(bluffs), self.in_sight
        )
        own = {
            "passing": passing,
            "away": away,
            "slope": ground.slope[cells],
            "bluff": in_sight,
        }
        return Options(spots, Places(spots, facing=facing), own)

    def years(self, option: Place) -> float:
        return 0

    def __post_init__(self) -> None:
        super().__post_init__()
        check_facts("note_again", self.note_again, ("metres",))

    def carry_out(self, tx: Transaction, chosen: Chosen[Place]) -> None:
        before = tx.ask.ever(Heart)
        here = Point(chosen.option)
        if not before:
            tx.add(Heart, geom=here)
            return
        last = before[-1]
        tx.add(Heart, geom=here, replaces=[last.id])
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        facts: dict[str, Fact] = {"metres": int(round(last.geom.distance(here), -1))}
        tx.tell(Reason(f"{key}.told_again"), Reason(f"{key}.note_again", facts))

    def sentences(self, key: str) -> dict[str, str]:
        again = {f"{key}.told_again": self.told_again, f"{key}.note_again": self.note_again}
        return super().sentences(key) | again
