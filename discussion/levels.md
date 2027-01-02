# The third dimension, and levels

Jan 2, 2027. Raised by the user on a voice call. **Not decided.** Written from the record of the call, which was machine-heard and not checked. Points marked *suggested* came from the voice assistant, with what the user said back.

## The points

- **Not full 3D.** The user first thought of the dwarves' caverns as fully three-dimensional. The user does not think the design now taking shape fits that.
- **Levels instead.** Two-dimensional levels, apart from each other, joined by connections. Examples the user asked about:
  - a building with several floors;
  - a complex of caverns on several levels;
  - a mountain with an inside and an outside, a village on it and caverns hidden below.
- **The user may drop the third dimension altogether**, because it is awkward. But the door should stay open to several levels.
- **Make room for it in the interface.** The user would like the interfaces to allow for levels from early on.

## Suggested

- Levels fit the design. Pathfinding works on a graph. Each level can be its own 2D map. A stair, a shaft or the mouth of a cave is a link from a point on one level to a point on another.
- The awkward cases are the upright ones: a tall hall that spans levels, and knowing what lies right above a tunnel.
- The cheap way to keep the door open: make "location" its own type. It carries a level beside x and y. The level is always zero for now. Every question put to maps takes locations, not bare coordinates. Links between levels can come later.

The user: that makes sense.

## Open

- Whether levels are ever built, or only allowed for.
- Whether a map layer belongs to one level, or spans all of them.
- How a change region names its level.
- How height, as a raster layer on the surface, relates to levels below the ground.
