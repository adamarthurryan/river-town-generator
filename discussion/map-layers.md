# Map layers, and layers that are worked out from others

Jan 2, 2027. Raised by the user on a voice call. **Not decided.** Written from the record of the call, which was machine-heard and not checked. Points marked *suggested* came from the voice assistant, with what the user said back.

"Layer" here means a layer of a map. The layers of the software are in [layers](layers.md).

## The points

- **The map is the organizing idea.** The project is centred on maps. A map is a bunch of map layers.
- **Base layers.** Examples the user gave: terrain, height (a raster), kind of vegetation, kind of rock (maybe polygons or regions), height of the water table. For a town: who owns what land, and buildings.
- **Calculated layers.** Some layers are worked out from other layers. Example: a measure of how desirable a place is.
- **When calculated layers are worked out again.** Two ways were raised.
  - All of them again at every step of the simulation.
  - Each watches for changes, and works out again only the part that a change bears on.
- **Change regions.** *Suggested:* a layer says which region of it changed. Each calculated layer picks its own way: all of it again if that is cheap, a local repair if it is dear. The user liked this. The user added that a calculated layer could subscribe to the changes of one or more other layers.
- **Agents break the cycles.** Desirability leads to building, building changes distance, distance feeds desirability. The user agreed that this loop goes through what agents do, not through the layers themselves. See [agents and time](agents-and-time.md).

## Why: what went wrong before

The first generator had a distance measure. It picked a central point of the town and worked out the walking distance to it from everywhere, allowing for roads and for buildings in the way. That was dear for the number of steps being run.

So it was worked out again only after a batch of agents had acted. Then the agents were acting on an old distance measure, and that made other trouble.

The thought that came from it: a better-suited data structure could keep a distance tree up to date, and repair only what a change touches.

## Suggested, and not answered by the user

- Algorithms for repairing a distance field: D* Lite, Lifelong Planning A*. Not looked into.
- Work out calculated layers in the order of what depends on what, so none reads inputs that are half updated.
- A rule: only agents write to base layers, and calculated layers are pure functions of the layers they read.
- If repair is cheap, calculated layers can be settled after every single action. That would end the trouble with old knowledge.

## Open

- Which layers are rasters and which are shapes, and how the two are read together.
- What a change region is: a box, a set of cells, a shape.
- Whether every calculated layer can be repaired locally, or only some.
