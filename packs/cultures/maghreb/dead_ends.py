"""Lanes that end blind, which the households who will live on them lay out together, and own in common.

    DEAD_END = DeadEnd(weighs_as=HOME, because="Laid out to reach their houses, and owned by them in common")
    Households(..., aims=(
        Aim(name="dead_end", project=DEAD_END, when=few_free_places(HOME, DEAD_END, enough=1, margin=0.1),
            patience=0.25),
    ))
    Culture(..., fields=(Privacy(walking=WALKING),))

**Who wants what.** Newcomers who seek a home lay out a dead end when the free places run short of those that
would suit them nearly as well as the lots along it, by `margin` (`few_free_places`, as for any lane). They do
it before they settle, so it is more pressing than a home. **Among which options.** Places behind the
streets with no plot within `room`, weighed as a home would weigh them. **How.** The cheapest way to the
nearest street, or to a dead end of fewer than `branches`, going round houses, never on to another street,
and no longer than `longest`. Its plots stand closer to it than to a street (`setback`), and one closes its
far end, if the plot form says so (`Courtyards`).

**The field `privacy`** is how far a place lies down a dead end, where only those who live there pass: 1 deep
down one, 0 on a street or where many pass. A place behind the streets has it by its distance from any street,
as if a dead end led there.

This is the old generator's `nook`, `cut` and `privacy`, and the table `[lanes.closed]` of
`scenarios/cultures/maghreb.toml`, with its numbers. The research is `ideas/research/medina-research.md`:
dead ends of 1.84 to 2 m were found, owned in common by those whose doors open on them. Every other number has
no source.
"""

from typing import Any, ClassVar

from townkit.author import CutLane, Field, Sight, Walking, fading, guess, param
from townkit.author.making import (
    NEW_STREET,
    ON_FOOT,
    Ask,
    Behind,
    Chosen,
    Draws,
    Frame,
    GradeChange,
    Ground,
    LineString,
    Numbers,
    Places,
    Plot,
    PlotForm,
    Reason,
    Road,
    Target,
    Transaction,
    View,
    clear_of,
    distance_to_lines,
    facing_streets,
    nearest_of,
    numbers,
    rows_of,
    streets,
)


class DeadEnd(CutLane):
    """A lane from a place behind the streets to the nearest street, or to a dead end not too deep, that ends
    blind. It is laid out round the plots and does not cut them."""

    name: str = "dead_end"
    title: str = "Dead-end lane"
    """What the lane is called, as a reader sees it."""

    setback: float = param(guess(1.2), "m", "from its middle to the front of a plot along it", least=0)
    keep: float = param(guess(1.1), "m", "from its middle, how far no plot may reach", least=0)
    longest: float = param(guess(62.0), "m", "a longer dead end is not laid out", least=1)
    room: float = param(guess(9.0), "m", "a dead end leads only to ground with no plot so near", least=0)
    branches: int = param(
        guess(2), "count", "it may begin from a street, or from a dead end fewer deep than this", least=1
    )
    cut_into: float = param(guess(5.0), "m2", "it is not laid out if it takes more of any plot", least=0)

    # The old `[lanes]` of the Maghreb, and what the old `cut` did for a closed lane.
    gap: float = param(guess(21.0), "m", "ground further than this from any street is unreached", least=0)
    farthest: float = param(guess(48.0), "m", "no dead end leads to a place further from a street", least=0)
    bank: float = param(guess(15.0), "m", "no dead end leads to a place nearer open water", least=0)
    bend: float = param(guess(6.5), "m", "how far along it its bends are spread out", least=0)
    shortest: float = param(guess(14.0), "m", "a shorter one is not worth laying out", least=0)
    trim: float = param(guess(3.0), "m", "the end of a way nearer the street than this is left out", least=0)
    through: float = param(0.0, "m", "it never goes on to another street", least=0, most=0)
    plots: float = param(
        guess(60.0), "share", "what a metre through a plot adds: it goes round them", least=0
    )
    clear: float = param(guess(1.0), "m", "how far it keeps from a yard or a hall", least=0)
    # 62 cells of 4 m, as the old cost was counted in cells.
    most: float = param(
        guess(248.0),
        "m",
        "a dead end to a street that costs more to reach, as level going, is not cut",
        least=1,
    )

    seldom_set: ClassVar[tuple[str, ...]] = (*CutLane.seldom_set, "cut_into")

    def behind(self, ask: Ask) -> Behind:
        """Places behind the streets, as for any lane, with room round them: no plot within `room`."""
        found = super().behind(ask)
        if not len(found):
            return found
        return found.part(rows_of(clear_of(ask, found.places.middles, (Plot,), self.room)))

    def frames_on(self, form: PlotForm, line: LineString, rng: Draws) -> list[Frame]:
        """Its lots are as near to it as `setback`, and one closes its far end."""
        return form.frames_along(line.reverse(), rng, self.setback, blind=True)

    @property
    def reach(self) -> float:
        return min(self.most, self.longest)

    def may_join(self, road: Road) -> bool:
        return road.closed < self.branches

    def fault(self, ask: Ask, ground: Ground, line: LineString) -> str | None:
        found = super().fault(ask, ground, line)
        if found:
            return found
        if line.length > self.longest:
            return f"the dead end would be {line.length:.0f} m long, longer than {self.longest:g}"
        band = line.buffer(self.keep)
        if any(plot.geom.intersection(band).area > self.cut_into for plot in ask.near(Plot, line, self.keep)):
            return "the dead end would cut into a plot"
        return None

    def carry_out(self, tx: Transaction, chosen: Chosen[Target]) -> None:
        line = self.plan(tx.ask, chosen.option)
        if isinstance(line, str):
            tx.give_up(line)
        joined = nearest_of(filter(self.may_join, tx.ask.standing(Road)), line.coords[0])
        if joined is None:
            tx.give_up("no street is within reach")
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        self.rule.cut_through(tx, line.buffer(self.keep), Reason(f"{key}.through"))
        # It begins at its blind end, where a plot may close it.
        tx.add(
            Road,
            geom=line.reverse(),
            grade=[GradeChange(tx.ask.year, 0)],
            closed=joined.closed + 1,
            title=self.title,
            setback=self.setback,
            keep=self.keep,
        )


def metres_to_open_streets(ask: Ask) -> Numbers:
    ground = ask.ground(Ground)
    return distance_to_lines(ground, [road.geom for road in ask.standing(Road) if not road.closed])


OPEN_STREETS = View("metres to a street open at both ends", metres_to_open_streets, [Road], ground=True)


class Privacy(Field):
    """How far a place lies down a dead end, where only those who live there pass."""

    name: str = "privacy"
    meaning: str = (
        "how far down a dead end a place lies, where few pass: 0 on a street open at both ends or where many "
        "pass, 1 deep down a dead end. A place with no street yet has it by its distance from any street"
    )
    low: str = "Street, with people passing"
    high: str = "Quiet dead end"
    measures: str = "Depth down a dead end, and quiet"

    walking: Walking = ON_FOOT
    """Whose traffic is counted: the culture's."""
    reach: float = param(
        guess(15.0), "m", "from an open street, after which about two thirds is reached", least=1
    )
    busy: float = param(
        guess(8.0), "passers", "a traffic in front that leaves about a third of it", least=0.1
    )

    @property
    def reads(self) -> tuple[View[Any], ...]:
        return streets, OPEN_STREETS, self.walking.traffic

    def at(self, sight: Sight, places: Places) -> Numbers:
        ground = sight.ground
        found = sight.view(streets)
        behind = 1 - fading(found.distance[ground.cells_at(places.middles)], self.reach)
        flow = sight.view(self.walking.traffic).flow
        passing = numbers(flow.get(one, 0.0) for one in facing_streets(found, ground, places).tolist())
        deep = 1 - fading(sight.view(OPEN_STREETS)[ground.cells_at(places.fronts)], self.reach)
        quiet = deep * fading(passing, self.busy)
        new = places.facing == NEW_STREET
        return new * behind + ~new * quiet
