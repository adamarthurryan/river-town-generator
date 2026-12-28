"""A stand-in for a culture, to grow river towns with nothing but roads and homes. **It is not the pack.**
That comes in task 3.11, and is written from its sources.

The numbers and sentences are those of `scenarios/cultures/northwest-europe.toml`, which has no source for
them. Left out is what no task has built yet: land value, walls, stench. As many come in each turn as are
missing to a curve, which is planted here and says nothing of real towns.
"""

import math
from collections.abc import Iterable, Mapping, Sequence

import numpy as np

from townkit.common.beginning import begin
from townkit.common.build_house import BuildHouse, FrontHouse
from townkit.common.consequences import InATown
from townkit.common.fields import fields_of_every_town
from townkit.common.find_heart import FindHeart
from townkit.common.households import Craft, Household, Households, come
from townkit.common.strips import Strips
from townkit.common.take_plot import TakePlot
from townkit.common.wear import Material, Wear
from townkit.common.wear_road import Wayfarers, WearRoad
from townkit.ground.process import Process
from townkit.ground.site import Land
from townkit.kernel.change import Check, Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.params import guess, param
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.kernel.world import World
from townkit.model.actors import Actor, ActorSorts, bring_in
from townkit.model.fabric import Fabric
from townkit.model.fields import Fields
from townkit.model.times import Blow, Context, Measures, Newcomers, Shock
from townkit.model.turn import Run

TRAVELLERS = Wayfarers(
    name="travellers",
    title="travellers",
    nearby=("Saltmere", "Highfold", "Corran", "Westerby", "Dunmoor", "Ashwick", "Tolland"),
    way=WearRoad(because="The easiest way from {one} to {other}"),
    halt=FindHeart(because="Travellers rest here, near the crossing"),
)

TIMBER = Material(name="timber", lasts=guess((45, 130)), left=guess((10, 60)))
"""How long it lasts once it is left is `decay` of `scenarios/contexts/medieval-europe.toml`."""
WEAR = Wear(because="Worn out and pulled down", materials=(TIMBER,))

STRIPS = Strips(width=(7, 12.5), depth=(28, 44))

BECAUSE = {
    "near.heart": "Close to the middle of the town",
    "walk.heart": "Not far from the middle of the town",
    "traffic": "Frontage on a busy street",
    "steepness": "Level ground",
    "flood": "A dry spot",
    "neighbours": "Next to others who live here",
}


def household(least: float | None = -0.2) -> TakePlot:
    """`least` is what today's households settle for on poorer ground, if there is no better."""
    return TakePlot(
        because="Room for one more house",
        form=STRIPS,
        house=BuildHouse(because="Built again on the same plot", form=FrontHouse(), material=TIMBER.name),
        needs={
            "near.heart": guess(3.2),
            "walk.heart": guess(-10.0),
            "traffic": guess(0.4),
            "steepness": guess(-9.0),
            "flood": guess(-1.1),
            "neighbours": guess(0.22),
            "taste": guess(0.5),
        },
        because_of=BECAUSE,
        least=least,
    )


TANNER = Craft(
    name="tanner",
    title="Tanner",
    home=TakePlot(
        because="Hides need room to dry",
        form=STRIPS,
        house=BuildHouse(
            because="The tannery is built again",
            when_new="Built for a tanner",
            form=FrontHouse(),
            material=TIMBER.name,
            use="tannery",
        ),
        needs={
            "water": guess(2.4),
            "flow.below": guess(1.2),
            "near.heart": guess(1.5),
            "walk.heart": guess(-8.0),
            "steepness": guess(-9.0),
            "flood": guess(-0.2),
            "taste": guess(0.3),
        },
        because_of={
            "water": "Hides need running water",
            "flow.below": "Nobody upstream wants the smell",
            "near.heart": BECAUSE["near.heart"],
        },
    ),
)


def people_of(home: TakePlot) -> Households:
    return Households(name="household", title="household", home=home, crafts=(TANNER,), patience=guess(0.5))


class Growing(Shock):
    """No shock: as many come in each turn as are missing to a curve."""

    name: str = "growing"
    title: str = "people looking for a living"
    because: str = "There was room here"

    most: int = param(100, "count", "how many households the town grows to", least=1)
    years: float = param(150.0, "years", "how long that takes, or nearly all of it", least=1)

    def strike(
        self,
        state: None,
        measures: Measures,
        conditions: Mapping[str, float],
        clock: Clock,
        rng: np.random.Generator,
    ) -> Iterable[Blow]:
        gone = (clock.now - clock.first) / clock.dates_per_year / self.years
        wanted = 5 + (self.most - 5) / (1 + math.exp(-12 * (gone - 0.5)))
        missing = (self.most if gone >= 1 else round(wanted)) - measures.households
        if missing > 0:
            yield Newcomers(missing)


class WithTanners(InATown):
    """Of those who come, so many are tanners. Task 4.2 gives crafts their share."""

    tanners: float = param(guess(0.035), "share", "of all households", least=0, most=1)

    def came(self, world: World, tx: Transaction, newcomers: Newcomers) -> None:
        there = tx.ask.standing(Household)
        cohort = next(actor for actor in tx.ask.standing(Actor) if isinstance(actor.sort, Households))
        wanted = round(self.tanners * (len(there) + newcomers.count))
        more = max(0, wanted - sum(one.craft is TANNER for one in there))
        come(world, tx, cohort, newcomers.count - more)
        come(world, tx, cohort, more, craft=TANNER.name)


def river_town(
    land: Land,
    seed: int,
    most: int,
    *,
    years: int = 150,
    steady: int = 0,
    on_fabric: Sequence[Process[Fabric]] = (),
    least: float | None = -0.2,
    tanners: float = 0.035,
    checks: Sequence[Check] = (),
) -> Run:
    """A run that has begun: the roads and the heart are there, and nobody lives here yet. It grows for
    so many `years`, and then stays as large as it is for `steady` more."""
    people = people_of(household(least))
    world = World(land.ground, Clock(first=1000, last=1000 + years + steady, step=5), seed, checks=checks)
    run = Run(
        world,
        context=Context(name="quiet times", shocks=(Growing(most=most, years=years),)),
        sorts=ActorSorts("the stand-in", [TRAVELLERS, people]),
        fields=Fields(fields_of_every_town()),
        on_fabric=on_fabric,
        consequences=WithTanners(tanners=tanners),
    )
    begin(run, land)
    with world.act(by=Source(Mover.TIMES, "quiet times"), why=Reason("people.came")) as tx:
        bring_in(world, tx, people)
    return run
