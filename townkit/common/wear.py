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
from townkit.kernel.params import Parameters, spot_of
from townkit.kernel.refusals import refuse
from townkit.model.actors import ActorSorts
from townkit.model.fabric import Fabric, Piece
from townkit.model.times import refuse_twice

from .build_house import BuildHouse
from .found_compound import FoundCompound
from .households import WORN_OUT
from .materials import Material
from .outbuildings import FillYard
from .shops import LetShops


class Wear(Process[Fabric]):
    """What time does to houses."""

    name: str = WORN_OUT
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
        """Refuses what is built of a material that is not known here: a house, whatever a household may
        choose from, a building in a yard, a shop, or one of a compound. One of a known name and other
        numbers is refused too, for wear would not read them."""
        known = {material.name: material for material in self.materials}
        seen: set[int] = set()
        for sort, aim, stage in sorts.stages():
            # A house is the project of more than one aim: to build it, and to build it again after a blow.
            if id(stage) in seen:
                continue
            seen.add(id(stage))
            given: list[tuple[str, Parameters, Material | None]] = []
            if isinstance(stage, BuildHouse):
                given += [(one.name, one, one) for one in stage.materials]
                if stage.work_yard:
                    given.append((stage.work_yard.material.name, stage.work_yard, stage.work_yard.material))
            if isinstance(stage, FillYard):
                given.append((stage.material.name, stage.material, stage.material))
            if isinstance(stage, LetShops):
                given += [(one.name, one, one) for one in stage.materials]
            if isinstance(stage, FoundCompound):
                given += [(building.material, building, None) for building in stage.buildings]
            for name, where, material in given:
                what = f"{sort}, the aim '{aim.name}': the material"
                if name not in known:
                    refuse(LookupError(not_known(what, name, known)), spot_of(where))
                elif material is not None and material is not known[name]:
                    text = (
                        f"{what} '{name}' is another `Material` than the culture's, at "
                        f"{spot_of(known[name])}. Make it once, and give that to the culture and each house"
                    )
                    refuse(ValueError(text), spot_of(where))
