"""Wear: houses age and fall in.

    TIMBER = Material(name="timber", lasts=guess((45, 130)), left=guess((10, 60)))
    run = Run(..., on_fabric=(Wear(materials=(TIMBER,)),))

Two things bring a house down: its age, and that nobody keeps it up. Each works between two bounds, and within
them any year is as likely as another. So houses that went up together do not come down together. How long
each material lasts is for the culture to say.

**It draws nothing, and nobody knows beforehand when a house will fall.** It says how likely it is that one
that stood at the turn before has fallen by now. So a turn may be of any length.

**It ends a house, and that is all.** Whoever lives there still has the plot and wants a house on it: see
`townkit.common.households.WithoutHouse`. If nobody lives there, the plot stays empty until somebody takes it.
"""

from collections.abc import Iterable, Mapping

import numpy as np

from townkit.ground.process import Effect, Falls, Process
from townkit.kernel.clock import Clock
from townkit.kernel.names import not_known
from townkit.kernel.params import Parameters, guess, param, spot_of
from townkit.kernel.refusals import refuse
from townkit.model.actors import ActorSorts
from townkit.model.fabric import Fabric, Piece
from townkit.model.times import refuse_twice

from .build_house import BuildHouse
from .found_compound import FoundCompound


class Material(Parameters):
    """What a house is made of, and how long it lasts. A culture sets the numbers for each it has."""

    name: str
    lasts: tuple[float, float] = param(
        guess((60.0, 110.0)), "years", "how old a house of it gets that is kept up: least and most", least=0
    )
    left: tuple[float, float] = param(
        guess((10.0, 60.0)), "years", "how long it stands once nobody keeps it up: least and most", least=0
    )

    def __post_init__(self) -> None:
        super().__post_init__()
        for first, last in (self.lasts, self.left):
            if first >= last:
                raise ValueError(f"the material '{self.name}': {first} to {last} years is no span")

    def still_stand(self, age: float, years_left: float) -> float:
        """The share of its houses that still stand at this age, if they were left so many years ago."""
        return share_beyond(age, self.lasts) * share_beyond(years_left, self.left)


def share_beyond(years: float, bounds: tuple[float, float]) -> float:
    """The share of what ends between two bounds that is not over after so many years."""
    first, last = bounds
    return min(max((last - years) / (last - first), 0), 1)


class Wear(Process[Fabric]):
    """What time does to houses."""

    name: str = "wear"
    title: str = "time"
    because: str = "Worn out"

    materials: tuple[Material, ...]
    """All that anybody builds with. `begin` refuses a house of anything else before a town is grown."""

    def __post_init__(self) -> None:
        super().__post_init__()
        refuse_twice("materials", self.materials)

    def step(self, state: None, sees: Fabric, clock: Clock, rng: np.random.Generator) -> Iterable[Effect]:
        known = {material.name: material for material in self.materials}
        yield Falls({piece.id: self.chance(piece, known, clock) for piece in sees.pieces})

    def chance(self, piece: Piece, known: Mapping[str, Material], clock: Clock) -> float:
        """How likely it is that this piece, which stood at the turn before, has fallen by now."""
        if piece.material not in known:
            raise LookupError(not_known(f"{self}: the material", piece.material, known))
        material = known[piece.material]

        def still_stand(date: int) -> float:
            left = date if piece.left is None else piece.left
            return material.still_stand(
                (date - piece.since) / clock.dates_per_year, (date - left) / clock.dates_per_year
            )

        before = still_stand(clock.now - clock.passed)
        return 1 - still_stand(clock.now) / before if before else 1

    def check_materials(self, sorts: ActorSorts) -> None:
        """Refuses a house, or a building of a compound, of a material that is not known here."""
        known = [material.name for material in self.materials]
        for sort, aim, stage in sorts.stages():
            given: list[tuple[str, Parameters]] = []
            if isinstance(stage, BuildHouse):
                given.append((stage.material, stage))
            if isinstance(stage, FoundCompound):
                given += [(building.material, building) for building in stage.buildings]
            for material, where in given:
                if material not in known:
                    what = f"{sort}, the aim '{aim.name}': the material"
                    refuse(LookupError(not_known(what, material, known)), spot_of(where))
