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

## A function from maps to a map

Later on the same call. **Not decided.**

- **It is fundamental, or could be.** The working-out of local travel cost is a function on maps that gives another map. See [travel and paths](travel-and-paths.md). The user thinks this idea is worth an abstraction of its own.
- **Helpers.** There could be helpers that make such functions easier to write. The user's first example was a raster-to-raster change, defined by a function on each point. The user then took it back as maybe not a good idea, and asked for thoughts.
- **Map algebra.** *Suggested:* GIS calls this map algebra. The per-point helper is its simplest case, so it is worth keeping. Other helpers read a neighbourhood and not a single point. The user wants this in the notes and likes the idea. (Heard as "the map option with a different tool"; the coordinator reads it as map algebra with different helpers.)

- **The more in map algebra, the better.** Said by the user after the call, confirming the reading above. The more that can be described at the level of map algebra, the better. It is a uniform way of describing an interpretation of the world. (The last words are as heard: "interpretation to the world".)

## Rasters of different fineness

- **Not every raster needs the same resolution.** Some layers need a fine one, such as the height of the terrain. Some need only a coarse one, such as desirability or the value of property, which are measures for an area in general.
- *Suggested:* this works if all layers share world coordinates, and a change region is given in those and not in cells.
- **Ask by coordinate, not by cell.** Said by the user after the call. A raster layer being defined has its own grid, and each cell has a coordinate. At that coordinate the other maps are asked: what is your value here? The one asking does not care what resolution those maps have. This is the idea only. It is not a claim about how the data or the control flows.
- **A rule for each case.** *The voice assistant:* when a coarse layer asks a fine one, a single point could miss a thin wall, so each input may need a rule such as the mean or the greatest value over the cell. The user: that makes sense, and the rule would be set case by case.
- **A raster drawing on shapes.** Raised by the user. The same question comes up when a raster layer draws on a layer of vector shapes. There the answer might be something like a mean over the areas of the shapes that lie within the cell.
- **Lines: does one exist in the cell.** For a road or a wall, one plain test is existence. If a road or a wall lies within the cell, that settles the value. The user said so after the call; the voice assistant had said much the same.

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
- Which helpers of map algebra are wanted: by point, by neighbourhood, by zone. Map algebra in GIS has not been looked into.
- Which rules there are for answering over a cell: the nearest value, the mean, the greatest, the share of the cell covered by shapes, and others. Who names the rule: the layer asked, or the one asking.
- What else a raster may read from lines and points beyond whether one exists: how many, what length, which kind.
- Whether a function from maps to a map may also give or read shapes, and not only rasters.
- Whether every calculated layer can be repaired locally, or only some.
