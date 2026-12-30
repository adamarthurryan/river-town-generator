"""The turn: nature and the times change what is so, and then people respond to what is left.

    run = Run(world, nature=site.processes, on_fabric=(fire, wear), context=context,
              sorts=sorts, fields=fields, consequences=CONSEQUENCES)
    run.to_the_end()

**Whatever nobody wants comes first**: the times, nature, fire and wear, and the shocks. Then people look
round, once for all of them, and act. So they respond in the same turn. What people do to each other, such as
buying a neighbour out, is met in the same turn if that want has not had its go yet, and else in the next.

**How often something is done** (row 381 of `DECISIONS.md`). A want has an urgency, one over the years they
would still wait. Each turn it draws how long it takes until somebody gets round to it. What takes longer
than the turn is not done in it, and draws anew in the next, if it is still wanted. That is no loss: such a
wait has no memory, so two turns of 5 years are the same as one of 10. The earliest is done first.

- A want of many, such as homes, draws once for all of them. In the turn in which somebody gets round to it,
  each who has none looks for one.
- A works that is begun draws nothing, and waits for nobody. It goes on before anything new is begun.
- What was there before the town, such as the tracks of those who pass by, is no part of the first turn. It is
  done before it: see `Run.before_the_town`.
- The first date stands for the years in which the town began. People have a whole turn in it, or the map
  would be empty. Nature and shocks have none, for nothing has passed.
"""

import time
from collections.abc import Callable, Iterable, Sequence
from typing import Any, Protocol

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry

from townkit.ground.field import Places
from townkit.ground.ground import Ground, GroundChange
from townkit.ground.maps import Numbers
from townkit.ground.process import Effect, Falls, Harm, Process
from townkit.kernel.change import Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.names import not_known
from townkit.kernel.reasons import Reason
from townkit.kernel.records import Mover, Source
from townkit.kernel.views import EVERY_CONDITION, View
from townkit.kernel.world import World

from .actors import Actor, ActorSorts
from .causes import Eyes
from .fabric import Fabric, OnFabric, Piece
from .fields import Fields
from .outlook import Outlook
from .pursue import NOBODY, Watcher, go_on_with_works, pursue
from .times import Blow, Context, Measures, Newcomers, Shift, Shock, Times, Toll, refuse_twice
from .wants import Want, gather, want_of
from .works import LongProject


class Consequences(Protocol):
    """What becomes of a town. Only code that knows what is in one can say, so it is in `townkit.common`."""

    @property
    def measures(self) -> View[Measures]:
        """What the times may know."""
        ...

    @property
    def built(self) -> View[tuple[Piece, ...]]:
        """What fire and wear may know."""
        ...

    @property
    def enclosed(self) -> View[BaseGeometry | None]:
        """The ground inside a town wall that is closed, which a fire does not cross."""
        ...

    def ground_moved(
        self, world: World, tx: Transaction, change: GroundChange, process: Process[Any]
    ) -> None:
        """The ground moves, and what has nothing to stand on is gone."""
        ...

    def harmed(self, world: World, tx: Transaction, harm: Harm | Falls, process: Process[Any]) -> None:
        """What is built falls, each piece by its own chance."""
        ...

    def struck(self, world: World, tx: Transaction, toll: Toll, shock: Shock, outlook: Outlook) -> None:
        """Households are gone, each by its own chance."""
        ...

    def came(self, world: World, tx: Transaction, newcomers: Newcomers) -> None: ...


class Run:
    """One town from its first year to its last. Whoever makes one has put into the world who is there at the
    start. Nothing changes the world here but `turn`."""

    def __init__(
        self,
        world: World,
        *,
        context: Context,
        sorts: ActorSorts,
        fields: Fields,
        consequences: Consequences,
        nature: Sequence[Process[Ground]] = (),
        on_fabric: Sequence[Process[Fabric]] = (),
        noted: Sequence[Callable[[World], None]] = (),
        watcher: Watcher = NOBODY,
    ) -> None:
        """Refuses, before anything has grown, names that are there twice, and conditions and fields that are
        not there. `nature` is `site.processes`, and `on_fabric` is fire and wear. Each of `noted` writes
        down, at the end of a turn, what the saved file tells and nobody in the town reads. `watcher` is told
        what people want and try, and changes nothing."""
        self.world = world
        self.first_ground = world.ask.ground(Ground)
        """The ground before anything moved. The saved file shows this one."""
        self.noted = tuple(noted)
        self.watcher = watcher
        self.context = context
        self.sorts = sorts
        self.nature = tuple(nature)
        self.on_fabric = tuple(on_fabric)
        self.consequences = consequences
        self.fields = fields
        self.weighed = fields.used_by(*sorts.weights())
        """The fields that people weigh."""
        refuse_twice("processes", [*self.nature, *self.on_fabric])
        self._check_conditions()
        self.times = Times(world, context)
        world.set_conditions(self.times.conditions(world.year))
        ground = world.ask.ground(Ground)
        self._states: dict[str, Any] = {
            process.name: process.begin(ground, world.rng(str(process), "begin")) for process in self.nature
        }
        for process in self.on_fabric:
            fabric = self.fabric(process)
            self._states[process.name] = process.begin(fabric, world.rng(str(process), "begin"))

    def _check_conditions(self) -> None:
        known = [course.name for course in self.context.conditions]
        self.sorts.check_conditions(known)
        exposed = self.fields.used_by(
            *[shock.weights for shock in self.context.shocks],
            *[process.weights for process in self.on_fabric if isinstance(process, OnFabric)],
        )
        of_fields = [
            (str(field), view) for some in (self.weighed, exposed) for field in some for view in field.reads
        ]
        for whose, view in [*of_fields, *(("a project", view) for view in self.sorts.reads())]:
            for name in view.all_conditions:
                if name not in (*known, EVERY_CONDITION):
                    raise LookupError(not_known(f"{whose}: {view!r} reads the condition", name, known))

    # ---- Before the town

    def before_the_town(self, actor: Actor) -> None:
        """What somebody did who was here before anybody lived here, such as those who pass through.

        It took them as long as it took, so nobody draws how long he waits. Each of their wants is answered
        once. They look round again after each, so what can only be done after something else comes after it.
        """
        aims = list(actor.sort.every_aim())
        while True:
            eyes = self.look_round()
            wants = [want for aim in aims if (want := want_of(actor, aim, eyes))]
            met = next((one.aim for one in wants if pursue(self.world, eyes, one, self.watcher)), None)
            if met is None:
                return
            aims.remove(met)

    # ---- The turn

    def to_the_end(self) -> None:
        self.until(self.world.clock.last)

    def until(self, year: int) -> None:
        """From the first turn to the last one that is not after this year. The town is then as it was in that
        year of a longer run."""
        self.turn()
        while self.world.clock.now < self.world.clock.last and self.world.clock.next().now <= year:
            self.world.advance()
            self.turn()

    def turn(self) -> None:
        """All that happens at one date. This is the whole of it, and its order."""
        world, watcher = self.world, self.watcher
        world.set_conditions(self.times.conditions(world.year))  # how the times are this year

        began = time.perf_counter()
        for process in self.nature:  # nature is handed the ground, and nothing else
            for effect in self.step(process, world.ask.ground(Ground)):
                self.carry_out(process, effect)
        for process in self.on_fabric:  # fire and wear are handed what is built, and not who lives there
            for effect in self.step(process, self.fabric(process)):
                self.carry_out(process, effect)
        for shock in self.context.shocks:  # the times are handed a few numbers, and no place
            for blow in self.times.strikes(world, shock, world.ask.view(self.consequences.measures)):
                self.strike(shock, blow)
        watcher.turned("nature, fire, wear and the times", time.perf_counter() - began)

        began = time.perf_counter()
        eyes = self.look_round()  # once for all who act in this turn
        watcher.turned(
            "looking round: the fields, and what is held for the turn", time.perf_counter() - began
        )
        wants = gather(eyes, watcher.looked)
        for want in wants:
            watcher.wanted(want)
        for want in wants:  # what they have begun goes on, the most pressing first
            if isinstance(want.aim.project, LongProject) and (now := want.as_it_is(eyes, watcher.looked)):
                began = time.perf_counter()
                go_on_with_works(world, eyes, now, watcher)
                watcher.spent(now, time.perf_counter() - began)
        for want in in_time(world, wants):  # and what somebody gets round to, the earliest first
            if now := want.as_it_is(eyes, watcher.looked):
                began = time.perf_counter()
                pursue(world, eyes, now, watcher)
                watcher.spent(now, time.perf_counter() - began)

        began = time.perf_counter()
        for write_down in self.noted:
            write_down(world)
        watcher.turned("written down for the saved file", time.perf_counter() - began)

    # ---- Its parts

    def look_round(self) -> Eyes:
        """The town as people find it now."""
        outlook = Outlook(self.world, self.weighed, also=self.sorts.reads())
        return Eyes(self.world.ask, outlook, years_of(self.world.clock))

    def fabric(self, process: Process[Fabric]) -> Fabric:
        """What is built, as it is now, with the score of each piece by what the process weighs."""
        ask = self.world.ask
        pieces = ask.view(self.consequences.built)

        def scores() -> Numbers:
            if not isinstance(process, OnFabric) or not process.weighs or not pieces:
                return np.zeros(len(pieces))
            weights = process.weights
            middles = [piece.outline.centroid.coords[0] for piece in pieces]
            outlook = Outlook(self.world, self.fields.used_by(weights))
            return outlook.score(weights, Places(middles)).total

        return Fabric(ask.ground(Ground), pieces, ask.view(self.consequences.enclosed), scores)

    def step[Sees](self, process: Process[Sees], sees: Sees) -> list[Effect]:
        """All that a process does in this turn, by its own chance and its own state. It is asked for before
        any of it is carried out."""
        rng = self.world.rng(str(process), "step")
        return list(process.step(self._states[process.name], sees, self.world.clock, rng))

    def carry_out(self, process: Process[Any], effect: Effect) -> None:
        """One act for each effect, with the process as its source."""
        by = Source(Mover.PROCESS, process.title)
        with self.world.act(by=by, why=Reason(process.name)) as tx:
            before = {piece.id for piece in tx.ask.view(self.consequences.built)}
            lived = tx.ask.view(self.consequences.measures).households if process.told else 0
            if isinstance(effect, GroundChange):
                self.consequences.ground_moved(self.world, tx, effect, process)
            else:
                self.consequences.harmed(self.world, tx, effect, process)
            told = process.told
            if told and (told.every_time or not self.was_told(process.name)):
                lost = len(before - {piece.id for piece in tx.ask.view(self.consequences.built)})
                gone = max(0, lived - tx.ask.view(self.consequences.measures).households)
                facts = {"lost": lost, "metres": shore_moved_in(effect), "gone": gone}
                told.tell(tx, process.name, facts, hit=lost > 0 or gone > 0)

    def was_told(self, key: str) -> bool:
        """Whether an act of this reason is in the log already."""
        return any(act.why.key == key and act.told for act in self.world.history.log)

    def strike(self, shock: Shock, blow: Blow) -> None:
        """A shift of the conditions holds from now on. The rest is an act, with the times as its source."""
        world = self.world
        if isinstance(blow, Shift):
            self.times.shift(shock, blow, world.year)
            world.set_conditions(self.times.conditions(world.year))
            return
        # Where the homes are, how crowded it is: as things are now, and not as people find them later.
        outlook = Outlook(world, self.fields.used_by(shock.weights) if isinstance(blow, Toll) else Fields([]))
        with world.act(by=Source(Mover.TIMES, shock.title), why=Reason(shock.name)) as tx:
            before = tx.ask.view(self.consequences.measures).households
            if isinstance(blow, Toll):
                self.consequences.struck(world, tx, blow, shock, outlook)
            else:
                self.consequences.came(world, tx, blow)
            told = shock.told
            if told and (told.every_time or not self.was_told(shock.name)):
                households = abs(tx.ask.view(self.consequences.measures).households - before)
                facts = {
                    "households": households,
                    "before": before,
                    "percent": round(100 * households / max(1, before)),
                }
                told.tell(tx, shock.name, facts, hit=households > 0)


# ---- What is told


def shore_moved_in(effect: Effect) -> float:
    """How far the shore lies further in, in metres, where a move of the ground took land: the furthest any
    corner of what was lost lies from the water before. Nothing, for any other effect."""
    if not isinstance(effect, GroundChange) or effect.lost.is_empty:
        return 0.0
    water = effect.before.water_outline
    corners = shapely.points(shapely.get_coordinates(effect.lost.boundary))
    return round(float(shapely.distance(water, corners).max()))


# ---- When somebody gets round to it


def years_of(clock: Clock) -> float:
    """How long people have in this turn. On the first date a whole turn: see above."""
    return (clock.passed or clock.step) / clock.dates_per_year


def in_time(world: World, wants: Iterable[Want]) -> list[Want]:
    """The wants that somebody gets round to in this turn, the earliest first.

    Each draws from a stream of its own, so one more actor or aim moves the draws of no other.
    """
    drawn = [
        (float(world.rng(want.actor, f"{want.aim.name}: years").exponential(1 / want.urgency)), want)
        for want in wants
    ]
    soon = [one for one in drawn if one[0] <= years_of(world.clock)]
    return [want for _, want in sorted(soon, key=lambda one: one[0])]
