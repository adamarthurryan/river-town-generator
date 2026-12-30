"""Wants: what each actor lacks this turn, how badly, and in which order they are answered.

    eyes = Eyes(world.ask, outlook)
    for want in gather(eyes):                       # the most pressing first
        if want := want.as_it_is(eyes):             # others have acted since: does it still hold?
            ...                                     # its project looks for an answer (task 3.4)

**Urgency is one over the years they would still wait.** 0 is no want. 0.1 can wait ten years, 1 can wait one,
and 2 half a year. It is the size of the lack divided by the patience of the aim, so what lacks twice as much
is waited for half as long.

**A want is not kept.** It is gathered anew each turn, and is gone when its cause is. Nobody has to drop it. A
great work that takes many turns needs nothing more: as long as the wall is not closed and the threat lasts,
its builders want it, and go on or do something else.
"""

import math
import time
from collections.abc import Callable
from dataclasses import dataclass, replace

from townkit.kernel.people import Group
from townkit.kernel.store import stands_in

from .actors import Actor, Aim
from .causes import Eyes

type Seen = Callable[[Actor, Aim, float], None]
"""Is told how many seconds it took to see what an actor lacks for an aim. It changes nothing: `try` says by
it what costs time."""


def unseen(actor: Actor, aim: Aim, seconds: float) -> None:
    """Nobody is told."""


@dataclass(frozen=True, eq=False)
class Want:
    """One thing that one actor wants this turn."""

    actor: Actor
    aim: Aim
    """What for, with which project, and why."""
    urgency: float
    members: tuple[Group, ...] = ()
    """The members who lack it, by when they came. Empty if the actor wants it as one."""

    lacking: int = 1
    """Without members: how many things the actor lacks. See `Lack.times`."""

    @property
    def count(self) -> int:
        """How many it is for: so many places are to be filled, or so many things done. A body wants one thing
        at a time."""
        return len(self.members) or self.lacking

    def __str__(self) -> str:
        return (
            f"{self.actor.name} wants {self.aim.name} for {self.count}, by {self.aim.project.name} "
            f"(urgency {self.urgency:.2f}, {self.aim.origin}: {self.aim.when})"
        )

    def as_it_is(self, eyes: Eyes, seen: Seen = unseen) -> "Want | None":
        """The want after what others have done this turn, or None if it is met or its actor is gone.

        The urgency stays that of the start of the turn, by which the order was made.
        """
        now = want_of(self.actor, self.aim, eyes, seen)
        return replace(now, urgency=self.urgency) if now else None


def want_of(actor: Actor, aim: Aim, eyes: Eyes, seen: Seen = unseen) -> Want | None:
    """What an actor wants now for the sake of one aim, if anything."""
    year = eyes.ask.year
    if not stands_in(actor, year) or (aim.given and year < actor.begins[aim.name]):
        return None
    began = time.perf_counter()
    lack = aim.when.look(eyes, actor)
    seen(actor, aim, time.perf_counter() - began)
    if not 0 <= lack.size < math.inf:
        raise ValueError(f"{actor.sort}, the aim '{aim.name}': a lack of {lack.size} is no size ({aim.when})")
    if lack.size == 0:
        return None
    return Want(actor, aim, lack.size / aim.patience, lack.members, lack.times)


def gather(eyes: Eyes, seen: Seen = unseen) -> list[Want]:
    """All that anybody wants, the most pressing first.

    Of two that press alike, the one for fewer goes first: a tanner has few places that will do, and takes
    little from the many who come after him. If that is alike too, they go by name. That means nothing, but it
    does not hang on the order in which a pack was written.
    """
    wants: list[Want] = []
    for actor in eyes.ask.standing(Actor):
        for aim in actor.sort.every_aim():
            if want := want_of(actor, aim, eyes, seen):
                wants.append(want)
    return sorted(wants, key=lambda want: (-want.urgency, want.count, want.actor.name, want.aim.name))
