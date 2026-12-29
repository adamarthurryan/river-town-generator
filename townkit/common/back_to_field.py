"""Streets that nobody uses, and plots that have stood empty for long, go back to field.

    BACK = BackToField(
        because="Nobody built here, and it went back to field",
        left="Left empty, and went back to open ground",
    )
    Aim(name="fields", project=BACK, when=nobody_uses(BACK), patience=8)

**Who wants what.** Whoever holds the aim, such as the commune, wants the ground back for the plough. **Among
which options.** A street that nobody lives on, that no household walks along on its errands and no traveller
takes, and that is no house's or other street's only way out of the town (`would_cut_off`, asked again when
it ends), `streets` years after it was laid; and a plot that nobody has lived on for `plots` years. **How.**
The street ends; or the plot ends, with whatever still stands on it. Each in an act of its own.

This is the old generator's `abandon`, which looked every 15 years for lanes nobody built on for 55 years, and
the end of `vacant`, in which a plot that the plague emptied went back to open ground after 90. The old
`abandon` left alone every road that travellers had worn. Here a road is given up when nobody takes it any
more, as when travellers have worn another way round.
"""

from typing import Any, ClassVar

import numpy as np

from townkit.ground.ground import Ground
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.people import Group
from townkit.kernel.reasons import Reason
from townkit.kernel.store import stands_in
from townkit.kernel.views import View
from townkit.model.causes import Cause, Eyes, Lack
from townkit.model.outlook import Outlook
from townkit.model.projects import Case, Chosen, Options, Project

from .comers import travellers_on
from .households import fall_with_their_houses, house_on
from .kinds import Compound, Landmark, Plot, Road
from .walking import ON_FOOT, Walking
from .way_out import REACH, would_cut_off


class BackToField(Project[Road | Plot]):
    """A street that nobody uses, or a plot that has stood empty for long, goes back to field."""

    seldom_set: ClassVar[tuple[str, ...]] = ("takes", "reach")

    name: str = "back_to_field"
    left: str
    """Why a plot that stood empty ended, and what stood on it."""
    streets: float = param(
        guess(55.0), "years", "after it was laid, that a street nobody uses is kept", least=0
    )
    plots: float = param(guess(90.0), "years", "that a plot nobody lives on is kept", least=0)
    walking: Walking = ON_FOOT
    takes: float = param(guess(0.5), "years", "to plough it in", least=0)
    reach: float = param(
        guess(REACH), "m", "a street is kept that is the only way out of a house so near it", least=0
    )

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.walking.traffic,)

    def due(self, ask: Ask, outlook: Outlook) -> list[Road | Plot]:
        """The streets that nobody uses, and the plots that have stood empty for long, the oldest first."""
        year = ask.year
        faced = {one.road for one in [*ask.standing(Plot), *ask.standing(Compound)]}
        faced |= {way for landmark in ask.standing(Landmark) for way in landmark.ways}
        walkers = outlook.view(self.walking.traffic).walkers
        ground = ask.ground(Ground)
        found: list[Road | Plot] = []
        for road in ask.standing(Road):
            if road.id in faced or road.ring or year - road.start < self.streets:
                continue
            if travellers_on(ask, road) > 0 or road.passing:
                continue
            if float(np.max(walkers[ground.cells_along(road.geom)], initial=0)) > 0:
                continue
            if would_cut_off(ask, road, self.reach):
                continue
            found.append(road)
        found += [
            plot
            for plot in ask.standing(Plot)
            if not plot.is_lived_on and year - plot.empty[-1].since >= self.plots
        ]
        return found

    def options(self, case: Case) -> Options[Road | Plot]:
        return Options(self.due(case.ask, case.outlook))

    def years(self, option: Road | Plot) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Road | Plot]) -> None:
        thing = chosen.option
        if not stands_in(thing, tx.ask.year):
            tx.give_up("it is gone already")
        if isinstance(thing, Road):
            if would_cut_off(tx.ask, thing, self.reach):
                tx.give_up("a street was laid from it since")
            tx.end(thing)
            return
        if thing.is_lived_on:
            tx.give_up("somebody lives there since")
        want = chosen.case.want
        why = Reason(f"{want.actor.sort.reason_key(want.aim)}.plot")
        if house := house_on(tx.ask, thing):
            tx.end(house, why)
        tx.end(thing, why)
        fall_with_their_houses(tx, why)

    def sentences(self, key: str) -> dict[str, str]:
        return super().sentences(key) | {f"{key}.plot": self.left}


class NobodyUses(Cause):
    """Streets that nobody uses, or plots that have stood empty for long. Each goes by itself."""

    back: BackToField

    def look(self, eyes: Eyes, actor: Group) -> Lack:
        due = self.back.due(eyes.ask, eyes.outlook)
        return Lack(1 if due else 0, times=max(1, len(due)))

    def __str__(self) -> str:
        return "a street nobody uses, or a plot long empty"


def nobody_uses(back: BackToField) -> NobodyUses:
    """A cause for an aim with `BackToField`: a street that nobody uses, or a plot that has stood empty for
    long."""
    return NobodyUses(back=back)
