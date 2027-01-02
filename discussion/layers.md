# Layers, and how they are held apart

Jan 1, 2027. Raised by the user while going through `DECISIONS.md`. **Not decided.** It follows from [content as code](content-as-code.md): if everything is code, something must say what code in each place may do.

## The points

- **A layered architecture.** Deeper layers never talk to the layers above them. The user had this work well in an earlier project.
- **Build tools can enforce it.** Some of the relations between parts of the architecture could be held by tools such as linters, and not only by habit.

## A first picture of the layers

From the bottom up:

1. **Fundamentals.** Geometric primitives, algorithms, data structures.
2. **Maps.** Map and GIS kinds of function.
3. **Layers between**, not yet named.
4. **Content.** What the generators are specialized with, such as a culture or a kind of map.

## A second picture of the layers

Jan 2, 2027. From a voice call; written from a machine-heard record that was not checked. **Not decided.**

The basic rule, said again: each layer may import the layers below it, and not the layers above.

From the bottom up:

1. **Maps.** The idea of a map, its data structures and algorithms, geometry tools, data formats. The kind of thing used in GIS.
2. **The structure of the simulation.** Agents, actions, maybe projects or intentions, and how they bear on maps. See [agents and time](agents-and-time.md).
3. **The particular simulation.** One kind is a town: ownership of property, a pool of labour, a way of settling competing priorities.
4. **How the agents behave.** Maybe. Within a town simulation, the cultures that build towns: north-western European, classical Greek, ancient Egyptian, Islamic North African. Each could be defined and its map watched as it grows. One could follow another, or two could work in the same region at once.

This names the middle of the first picture.

**Fundamentals and maps are two layers.** The user said so after the call, and added that it is not essential. Fundamentals are geometry tools and algorithms. Maps make use of them. So can every layer above. That makes five layers: fundamentals, then the four above.

*Suggested by the voice assistant, not answered:* test the boundary by vocabulary. The simulation layer knows agents, actions and time, and never words such as house, labour or ownership. Sketching a second kind of simulation would keep that layer honest.

## Libraries for the two bottom layers

Jan 2, 2027. Said by the user after the call. **Not decided.**

- **Use leading libraries.** Python has robust geometry tools. Bring in the leading, standard libraries of the Python world for algorithms and data structures, where it makes sense.
- **Look to GIS.** Both for its abstractions of maps and for its libraries.
- This takes Python as the language. The user spoke of it as given; it is not a row in `DECISIONS.md`.

*Candidates named by the coordinator, not the user, and not looked into:* NumPy and SciPy for rasters and algorithms, Shapely for shapes, NetworkX for graphs, GeoPandas and Rasterio for GIS data.

The map layers of a map are a different thing from these layers of software. See [map layers](map-layers.md).

## Open

- Which libraries, and whether the layers above see them directly or only through the project's own layers.
- Whether the layers in the middle are the ones in the second picture.
- Which rules a linter can check, and which need something else.
- Whether a layer may reach any layer below it, or only the next one down. The user's words on Jan 2 point to any layer below: all layers can use fundamentals.
