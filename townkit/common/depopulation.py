"""Households lost at one blow, by sickness or by hard times: the old `depopulate`.

    Depopulation(
        name="plague",
        title="the plague",
        because="Sickness came up the road with the traders",
        earliest=1340, latest=1600, least=80, odds=0.58, each_year=0.0082,
        share=(0.25, 0.5),
        exposure={"density": 0.6, "flood": 0.4}, evenly=0.75,
        recover=(80, 160), lasting=(0, 0.9),
    )

**Who is hit goes by exposure.** The shock names the fields of a home that make it likelier to be hit, and
common code looks up who that is (`InATown.struck`): a home with twice the score has twice the chance. The
shock itself knows only how many live in the town.

**What is left.** Whoever is hit leaves the town, or dies, and the house stands empty. Nothing else is done
here. Wear brings an empty house down after so many years (`Material.left`), a neighbour may buy the plot
(`JoinPlots.empty`), the commune gives it back to field after so many years (`BackToField.plots`), and
newcomers may take it. All of these are the culture's, whatever emptied the plot.

**Fewer come afterwards.** The town would hold that many households fewer, and those who were still to come
do not come either. It makes up the loss over `recover` years, slowly at first, then faster, all but the
share `lasting`, which it never does. That is a shift of the condition `arrivals`, the curve that says how
large the town would be. It is steering, as that curve is: see `townkit.common.arrivals`.

It comes once at most to a town. The years, the share and how long it takes to recover are drawn when it
comes, from its own stream.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import numpy as np

from townkit.ground.process import happens
from townkit.kernel.clock import Clock
from townkit.kernel.params import guess, param
from townkit.model.times import Blow, Measures, Shift, Shock, Toll

from .arrivals import ARRIVALS


@dataclass
class Fate:
    """What is settled for one town before the first turn, and whether it has come."""

    may: bool
    """Whether it comes to this town at all."""
    came: bool = False


class Depopulation(Shock):
    """Households are lost at one blow, by sickness or hard times, once at most. Who is hit goes by exposure.
    Their houses stand empty, and the town would hold that many fewer, and those still to come, for years."""

    earliest: int | None = param(None, "year", "not before this year. None: any year")
    latest: int | None = param(None, "year", "nor after this one. None: any year")
    least: int = param(0, "households", "it comes only to a town of so many", least=0)
    odds: float = param(guess(1.0), "share", "of towns to which it may come at all", least=0, most=1)
    each_year: float = param(guess(0.01), "a year", "how often it comes, while it may", least=0)
    share: tuple[float, float] = param(
        guess((0.25, 0.5)), "share", "of all households who are lost: the least and the most", least=0, most=1
    )
    recover: tuple[float, float] = param(
        guess((80.0, 160.0)),
        "years",
        "how long the town takes to make up the loss: the least and the most",
        least=1,
    )
    lasting: tuple[float, float] = param(
        (0.0, 0.0), "share", "of the loss that is never made up: the least and the most", least=0, most=1
    )

    @property
    def conditions(self) -> tuple[str, ...]:
        return (ARRIVALS,)

    def begin(self, clock: Clock, rng: np.random.Generator) -> Fate:
        return Fate(bool(rng.random() < self.odds))

    def strike(
        self,
        state: Fate,
        measures: Measures,
        conditions: Mapping[str, float],
        clock: Clock,
        rng: np.random.Generator,
    ) -> Iterable[Blow]:
        comes = happens(rng, clock, self.each_year)
        year = clock.now / clock.dates_per_year
        early = self.earliest is not None and year < self.earliest
        late = self.latest is not None and year > self.latest
        if not comes or not state.may or state.came or early or late or measures.households < self.least:
            return
        state.came = True
        share = float(rng.uniform(*self.share))
        # Those who are lost, as many as there would be on average, and those who were still to come.
        waiting = max(0.0, conditions[ARRIVALS] + measures.drawn - measures.households)
        fewer = share * measures.households + waiting
        yield Toll(share)
        yield Shift(
            ARRIVALS,
            by=-fewer,
            years=float(rng.uniform(*self.recover)),
            lasting=float(rng.uniform(*self.lasting)),
            smooth=True,
        )
