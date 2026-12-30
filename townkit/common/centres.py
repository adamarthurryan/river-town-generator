"""Centres: what people go to, by kind. `near.trade` is a field for whoever wants to live close to one.

    tx.add(Market, title=..., geom=square, centre_of=(TRADE,))
    Contract("the project 'market place'", provides=[TRADE])
    Weights("the craft 'potter'", {"near.trade": 2.2})

A kind of centre is a capability: it is provided by whatever can make one, and required by whoever weighs it.
There may be none of a kind, one or several. What stands now is asked of the records, which say what they are
a centre of. A pack can declare kinds of its own, and give things several.

**The heart is a kind of its own.** It is the one place that everybody walks to, and is there from the start,
when there is not a market yet. It does not stand in for a kind of which there is none: where nothing is built
to pray in, nobody is near it. Often the first market is laid out at the heart, and then being near the one is
being near the other. The heart does not follow it if a market opens elsewhere.
"""

from dataclasses import dataclass

from townkit.kernel.capabilities import Capability


@dataclass(frozen=True)
class CentreKind(Capability):
    """A kind of centre. Its meaning says what such a place is, as in "a place to trade"."""

    def __post_init__(self) -> None:
        Capability.__post_init__(self)
        if not self.name.startswith(PREFIX) or not self.short.strip():
            raise ValueError(f"a kind of centre has a name such as '{PREFIX}trade', not '{self.name}'")

    def __repr__(self) -> str:
        """As a pack writes it."""
        if self in COMMON_CENTRES:
            return self.short.upper()
        return f"CentreKind({self.name!r}, {self.meaning!r})"

    @property
    def short(self) -> str:
        """The name in a field: `trade` in `near.trade`."""
        return self.name.removeprefix(PREFIX)


PREFIX = "centre."

HEART = CentreKind("centre.heart", "the middle of the town")
TRADE = CentreKind("centre.trade", "a place to trade")
FAITH = CentreKind("centre.faith", "a place to pray together")
POWER = CentreKind("centre.power", "the seat of whoever rules")
WATER = CentreKind("centre.water", "a place to draw water")

COMMON_CENTRES = (HEART, TRADE, FAITH, POWER, WATER)
"""Those that every pack can weigh by name."""
