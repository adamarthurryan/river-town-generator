"""A household builds a house on its plot: when it comes, and again when the old one has fallen.

    HOUSE = BuildHouse(
        because="Built again",
        form=FrontHouse(),
        materials=(TIMBER, STONE),
        max_floors="building.max_floors",
        fill_yard=FillYard(material=TIMBER, because="The yard is built over as the town fills"),
    )
    TakePlot(form=STRIPS, house=HOUSE, ...)

**Why there are two ways to it.** Who takes a plot does so to live there, in the same half year, so the house
goes up in the act that takes the plot. If it were a want of its own, the plot would lie bare until the next
turn, for no reason but our clock. When a house falls and its plot does not, there is no place to be chosen,
and nothing of `take_plot` applies. Then the household wants a house, and this is the project for it. Both
build by `build_on`. `Households` makes the second want by itself, from the project of the home, and the wants
of what is built later beside the house: see `townkit.common.outbuildings`.

**What it is built of** is one draw over `materials`. Where a blow brought the last house down, what gave way
first in it is chosen less (`Material.after_loss`). And **how high** two draws, as in the old generator: a
second floor with a chance of `means + second`, a third with `means x third`, as far as the condition
`max_floors` allows. The draws belong to the plot and the year.
"""

from abc import ABC, abstractmethod
from collections.abc import Mapping
from functools import cached_property
from types import MappingProxyType
from typing import Any, ClassVar

import numpy as np
import shapely
import shapely.errors
from shapely import Polygon

from townkit.ground.ground import Ground
from townkit.ground.maps import Place
from townkit.ground.shapes import GRID, largest
from townkit.kernel.ask import Ask
from townkit.kernel.change import Transaction
from townkit.kernel.params import Parameters, guess, param
from townkit.kernel.reasons import Reason, check_facts
from townkit.kernel.views import View
from townkit.model.outlook import Outlook
from townkit.model.projects import Case, Chosen, Options, Project

from .centres import HEART
from .households import Household, home_of, house_on, last_houses
from .kinds import Building, Plot
from .materials import Material, chances, choose, salvage
from .outbuildings import FillYard, SpanLane, WorkYard
from .split_join import JoinPlots, Split
from .walking import ON_FOOT, Walking


class HouseForm(Parameters, ABC):
    """How a house stands on a plot. It is handed the plot and its frame, whatever form laid it out."""

    @abstractmethod
    def outline(self, plot: Plot, walk: float, rng: np.random.Generator) -> Polygon | None:
        """The walls, or None if there is no room. `walk` is how far the heart is on foot, in metres."""

    def door(self, ask: Ask, plot: Plot, walls: Polygon) -> Place | None:
        """Where the door is, if the form says. Most do not, and the viewer puts it on the street."""
        return None


class FrontHouse(HouseForm):
    """On the street, across most of the plot. Further out it may stand back a little, and leaves more room at
    the sides. The numbers are those of the old generator."""

    seldom_set: ClassVar[tuple[str, ...]] = (
        "most",
        "middle",
        "side",
        "side_further_out",
        "back",
        "inside",
        "least",
    )

    depth: tuple[float, float] = param(guess((8.0, 13.5)), "m", "from its front to its back", least=1)
    most: float = param(guess(0.5), "share", "of the depth of the plot, that it takes", least=0, most=1)
    middle: float = param(guess(330.0), "m", "a walk to the heart up to which houses stand close", least=0)
    side: float = param(guess(0.5), "m", "what it leaves open on each side there", least=0)
    side_further_out: float = param(
        guess(0.11), "share", "of the width, left open on each side further out", least=0, most=0.4
    )
    back: float = param(
        guess(0.1), "share", "of the depth, how far back it may stand further out", least=0, most=0.5
    )
    inside: float = param(guess(0.25), "m", "how far its walls keep from the edge of the plot", least=0)
    least: float = param(guess(22.0), "m2", "the smallest house", least=1)

    def outline(self, plot: Plot, walk: float, rng: np.random.Generator) -> Polygon | None:
        frame = plot.frame
        deep = min(rng.uniform(*self.depth) / frame.depth, self.most)
        off = rng.uniform(0, self.back)
        side = self.side_further_out
        if walk <= self.middle:
            off = 0
            side = min(side, self.side / frame.width)
        walls = frame.part((side, 1 - side), (off, off + deep))
        inner = plot.geom.buffer(-self.inside)
        try:
            within = inner.intersection(walls, grid_size=GRID)
        except shapely.errors.GEOSException:
            # On a sharp bend the sides of a frame may cross, and the walls are no sound shape. Most often
            # that does no harm, but it may fail (harbour seed 3, 1315). Then they are made sound first.
            within = inner.intersection(shapely.make_valid(walls), grid_size=GRID)
        house = largest(within)
        return house if house.area >= self.least else None


class BuildHouse(Project[Plot]):
    """A house on the plot of whoever builds: when they come, and again when the old one has fallen.

    The options are plots without one, each for its household."""

    seldom_set: ClassVar[tuple[str, ...]] = ("second", "third", "takes")

    name: str = "build_house"
    form: HouseForm
    materials: tuple[Material, ...]
    """All it may be built of, by one draw. Each is one of the culture's."""
    use: str = "house"
    when_new: str = "A house for a new household"
    when_changed: str = "Put to another use by who moved in"
    max_floors: str = ""
    """The condition of the times: the most floors. Without one, one."""
    second: float = param(guess(0.1), "share", "added to the means, the chance of a second floor", least=0)
    third: float = param(guess(0.7), "share", "times the means, the chance of a third floor", least=0)
    fill_yard: FillYard | None = None
    work_yard: WorkYard | None = None
    """What a craft builds in the yard with its house, if the yard has no building yet."""
    span_lane: SpanLane | None = None
    split: Split | None = None
    """Whether the heirs split a wide plot near the heart in two when the house is worn out."""
    join: JoinPlots | None = None
    """Whether the heirs buy the plot next door when the house is worn out, and a neighbour buys an empty
    plot. Without it, plots are never joined."""

    walking: Walking = ON_FOOT
    takes: float = param(guess(0.5), "years", "from the first beam to living there", least=0)

    def __post_init__(self) -> None:
        super().__post_init__()
        for name, sentence in (("when_new", self.when_new), ("when_changed", self.when_changed)):
            check_facts(name, sentence, self.quotes)
        if not self.materials:
            raise ValueError(f"{self}: a house needs one material at least, in `materials`")

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return (self.walking.ways_to(HEART), self.the_times)

    @cached_property
    def the_times(self) -> View[Mapping[str, float]]:
        """The conditions that it reads: the pull of each material, and how high houses may be."""
        names = [*dict.fromkeys(one.pull for one in self.materials if one.pull)]
        names += [self.max_floors] if self.max_floors else []

        def work_out(ask: Any) -> Mapping[str, float]:  # noqa: ANN401
            return MappingProxyType({name: ask.condition(name) for name in names})

        return View(f"the times, as {self} reads them", work_out, depends=(), conditions=names)

    def options(self, case: Case) -> Options[Plot]:
        own = [
            (plot, one)
            for one in case.want.members
            if isinstance(one, Household)
            and (plot := home_of(case.ask, one))
            and house_on(case.ask, plot) is None
        ]
        return Options([plot for plot, _ in own], only_for=[one for _, one in own])

    def years(self, option: Plot) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Plot]) -> None:
        # Here and not at the top, for who bids weighs places as a home does, and a home builds a house.
        from .change_hands import hand_over

        for plot, builder, why in hand_over(tx, chosen, tx.ask.find(Household, chosen.who.id), self):
            self.build_on(tx, plot, builder, chosen, why)

    def build_on(
        self, tx: Transaction, plot: Plot, household: Household, chosen: Chosen[Any], why: Reason
    ) -> Building:
        """Gives up if there is no room for a house, or nothing to build it of."""
        ground = tx.ask.ground(Ground)
        outlook = chosen.case.outlook
        walk = float(
            outlook.view(self.walking.ways_to(HEART)).distance[ground.cell_at(plot.frame.at(0.5, 0))]
        )
        outline = self.form.outline(plot, walk, chosen.rng)
        if outline is None:
            tx.give_up("there is no room for a house")
        material, floors = self.material_and_floors(tx, plot, household, outlook)
        door = self.form.door(tx.ask, plot, outline)
        before = tx.ask.view(last_houses).get(plot.id)
        house = tx.add(
            Building,
            cause=why,
            geom=outline,
            plot=plot.id,
            material=material,
            use=self.use,
            floors=floors,
            trade=household.craft.name if household.craft else None,
            door=door,
            replaces=[] if before is None else [before],
        )
        if self.work_yard:
            want = chosen.case.want
            key = want.actor.sort.reason_key(want.aim)
            self.work_yard.build(tx, plot, house, chosen.rng, Reason(f"{key}.yard"))
        return house

    def material_and_floors(
        self, tx: Transaction, plot: Plot, household: Household, outlook: Outlook
    ) -> tuple[str, int]:
        times = outlook.view(self.the_times)
        rng = tx.ask.draws_of(plot, f"a house of {tx.ask.year}")
        place = plot.frame.at(0.5, 0)
        weights = chances(
            self.materials,
            times,
            tx.ask.ground(Ground),
            place,
            household.means,
            salvaged=[salvage(tx.ask, one, place) for one in self.materials],
            shunned=shunned_on(tx.ask, plot),
        )
        chosen = choose(weights, rng)
        if chosen is None:
            tx.give_up("no material has a pull and a supply here")
        top = times[self.max_floors] if self.max_floors else 1
        second = rng.random() < household.means + self.second and top > 1
        third = rng.random() < household.means * self.third and top > 2
        return self.materials[chosen].name, 1 + int(second) + int(third)

    def move_into(self, tx: Transaction, house: Building, household: Household, why: Reason) -> Building:
        """A house that stood empty. If it is put to another use, the same walls are another building."""
        trade = household.craft.name if household.craft else None
        if (house.use, house.trade) == (self.use, trade):
            return house
        return tx.replace(
            [house],
            Building,
            cause=why,
            geom=house.geom,
            plot=house.plot,
            material=house.material,
            use=self.use,
            floors=house.floors,
            trade=trade,
            door=house.door,
            walls_since=house.built_in,
        )

    def sentences(self, key: str) -> dict[str, str]:
        split = {f"{key}.split": self.split.because} if self.split else {}
        join = {f"{key}.joined": self.join.joined} if self.join else {}
        return super().sentences(key) | split | join | self.yard_words(key)

    def words(self, key: str) -> Mapping[str, str]:
        """The sentences for a house that goes up, or changes hands, with a plot."""
        return {f"{key}.house": self.when_new, f"{key}.changed": self.when_changed} | self.yard_words(key)

    def yard_words(self, key: str) -> dict[str, str]:
        return {f"{key}.yard": self.work_yard.because} if self.work_yard else {}


def shunned_on(ask: Ask, plot: Plot) -> str:
    """The weakness of the materials that gave way first in the blow that brought the last house on this plot
    down, such as `burns`. Empty if none did, or if no blow did."""
    last = ask.view(last_houses).get(plot.id)
    house = None if last is None else ask.find(Building, last)
    return (house.gave_way or "") if house else ""
