"""What the kernel asks of the ground, which is made elsewhere and is much more than this.

A ground never changes. What would change it gives a move, with the ground before and after. The world has
the new ground only when an act takes the move. So whatever is handed the ground can try a move, and cannot
carry it out.
"""

from typing import Protocol


class AnyGround(Protocol):
    @property
    def width(self) -> float:
        """Metres from west to east."""
        ...

    @property
    def height(self) -> float:
        """Metres from north to south. A shape counts its second number the same way: 0 is the north edge."""
        ...


class GroundMove(Protocol):
    """A move of the ground that can be carried out by an act. It may say more, such as where it is."""

    @property
    def before(self) -> AnyGround: ...

    @property
    def after(self) -> AnyGround: ...
