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

## Open

- What the layers in the middle are.
- Which rules a linter can check, and which need something else.
- Whether a layer may reach any layer below it, or only the next one down.
