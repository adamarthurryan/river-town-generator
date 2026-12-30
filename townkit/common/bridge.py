"""A bridge takes the place of a ford. It is built an arch at a time, and counts only when it is whole.

    BRIDGE = BuildBridge(because="Carts were waiting on high water", title="Bridge", traffic=1.35)
    Aim(name="bridge", project=BRIDGE, when=at_least(households, 40) & none_stands(Bridge),
        given=Given(because="...", earliest=1170, spread=80), patience=50)

**Who wants what.** Whoever the pack says, from the year it gives, while no bridge stands. **Among which
options.** Each crossing of the ground over water. **How.** The arches go up one after the other, each in
`each` years, so many as the width of the crossing takes at `span` metres an arch. When the last is up, the
bridge stands: walkers no longer wait at the crossing (`Walking.cost`), and travellers whose way goes over it
come more often, by `traffic` (`wear_road.take_the_bridge`). Until then nothing of it counts.

This is the old generator's `bridge` (`rivertown/events.py`), with its numbers. The old one stood at once,
and multiplied the travellers on all roads within 60 m of the ford. Here it is those whose roads go over
the water within the breadth of the crossing, on all their way.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, ClassVar

from shapely import LineString

from townkit.ground.features import Crossing
from townkit.ground.field import Places
from townkit.ground.ground import Ground
from townkit.kernel.change import Transaction
from townkit.kernel.params import guess, param
from townkit.kernel.reasons import Fact, Reason, check_facts
from townkit.kernel.records import Record
from townkit.model.projects import Case, Chosen, Options
from townkit.model.works import LongProject, Part, Plan, Step, Works

from .arrivals import Draws
from .kinds import Bridge
from .wear_road import take_the_bridge


@dataclass(frozen=True, eq=False)
class Arch(Part):
    """One arch of a bridge. With the last, the bridge stands."""

    line: LineString
    last: bool
    title: str
    traffic: float
    draws: Draws | None
    key: str
    """With what the keys of its reasons begin."""
    within: float
    """How near it the roads go over the water whose travellers take it: the breadth of the crossing."""


class BuildArch(Step[Arch]):
    """The next arch, from one bank to the other."""

    name: str = "build_arch"
    because: str = "The next arch"

    def build(self, tx: Transaction, works: Works, part: Arch) -> Sequence[Record[Any]]:
        if not part.last:
            return ()
        bridge = tx.add(
            Bridge,
            title=part.title,
            geom=part.line,
            traffic=part.traffic,
            draws=part.draws.draw if part.draws else None,
        )
        take_the_bridge(tx, bridge, part.within)
        key = part.key
        facts: dict[str, Fact] = {"name": part.title}
        tx.tell(Reason(f"{key}.told", facts), Reason(f"{key}.note", facts), short=Reason(f"{key}.short"))
        return (bridge,)


class BuildBridge(LongProject[Crossing]):
    """A bridge over the water at a crossing, an arch at a time."""

    seldom_set: ClassVar[tuple[str, ...]] = ("beyond",)

    name: str = "build_bridge"
    quotes: ClassVar[Mapping[str, str]] = {"arches": "how many arches it has"}

    title: str
    """Its name: `Bridge`."""
    step: Step[Any] = field(default_factory=BuildArch)
    traffic: float = param(
        guess(1.35), "share", "what it multiplies those by who go over it, next to the ford", least=0
    )
    span: float = param(guess(10.0), "m", "of water for each arch", least=1)
    each: float = param(guess(1.7), "years", "to build one arch", least=0)
    beyond: float = param(guess(5.0), "m", "that it reaches past the water on each side", least=0)
    draws: Draws | None = None
    """How many more households come to live in the town once it stands."""
    told: str = "{name} replaces the ford"
    note: str = "More carts come this way."
    short: str = "Bridge"
    """On the time line, when it stands."""

    def __post_init__(self) -> None:
        super().__post_init__()
        for name, sentence in (("told", self.told), ("note", self.note)):
            check_facts(name, sentence, ("name", *self.quotes))

    def arches(self, crossing: Crossing) -> int:
        return max(1, math.ceil(crossing.width / self.span))

    def years(self, option: Crossing) -> float:
        return self.arches(option) * self.each

    def facts(self, option: Crossing) -> Mapping[str, Fact]:
        return {"arches": self.arches(option)}

    def options(self, case: Case) -> Options[Crossing]:
        ground = case.ask.ground(Ground)
        found = [crossing for crossing in ground.features_of(Crossing) if ground.meets_water(crossing.line)]
        return Options(found, Places([crossing.place for crossing in found]))

    def begin(self, tx: Transaction, chosen: Chosen[Crossing]) -> Plan:
        crossing = chosen.option
        line = crossing.line_beyond(self.beyond)
        count = self.arches(crossing)
        key = chosen.case.want.actor.sort.reason_key(chosen.case.want.aim)
        parts = tuple(
            Arch(
                f"arch {number} of {count}",
                self.each,
                line,
                number == count,
                self.title,
                self.traffic,
                self.draws,
                key,
                crossing.breadth,
            )
            for number in range(1, count + 1)
        )
        return Plan(ground=line.buffer(crossing.breadth / 2), parts=parts)

    def sentences(self, key: str) -> dict[str, str]:
        told = {f"{key}.told": self.told, f"{key}.note": self.note}
        return super().sentences(key) | told | {f"{key}.short": self.short}
