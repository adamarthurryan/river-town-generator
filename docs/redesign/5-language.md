# 5. Python or TypeScript

The default is Python, if Python works. This note asks whether it does, and what TypeScript would give and cost.

Short answer: **Python works. Stay.** The flaws found in the review are flaws of structure. None of them is the language's doing, and every part of the foundation can be built in Python as it stands.

## What the generator leans on

A town of 580 households makes about 27,000 buffers and 7,000 unions of polygons, several hundred cost-distance passes over a 300 by 220 grid, and a few hundred distance transforms and blurs. So three libraries carry it:

| Need | Python today | TypeScript |
| --- | --- | --- |
| Polygon work that does not fail: buffer, union, difference, on shapes that all but touch | `shapely`, on GEOS. The best there is, and still needs care (`shapes.joined`) | `jsts`, a port of the Java library GEOS came from: complete, untyped, slower. `geos-wasm`, GEOS itself compiled for the browser: young. `clipper2-wasm`: fast and exact, on whole-number coordinates, with another idea of what a buffer is. `polyclip-ts` and `turf`: unions and differences, no sound buffer |
| Cost-distance over a grid, with the path back | `skimage.graph.MCP_Geometric` | Nothing ready. To be written: Dijkstra on a typed array, some 150 lines |
| Distance transform, Gaussian blur, contours, labelling | `scipy.ndimage`, `skimage.measure` | Nothing ready of that quality. To be written, or found one by one |
| Arrays | `numpy` | Typed arrays and loops. Fast, but every `np.where` becomes a loop |
| Graphs, spatial index | `networkx`, `STRtree` | Small libraries exist (`flatbush` for the index) |

The raster side is work but not risk: those are well-known algorithms, and loops over typed arrays are fast. **The geometry side is the risk.** The generator's plots, yards and walls are cut with chains of buffers and differences, and it took care to make that hold even on GEOS. A port would find out, town by town, where another library differs. *What is said here about the JavaScript libraries is from their descriptions, not from trying them; a trial would have to come before any decision.*

## What TypeScript would give

1. **Types that are checked.** A record with a kind and exactly its own keys, a project that must have `options` and `carryOut`, a field name that must exist. This answers the "records are dicts" flaw at the root, and makes direction C safe.
2. **One language with the viewer.** The viewers in `web/` are JavaScript. The record types could be shared, not kept in step by hand.
3. **A town grown in the browser.** No server and no saved files: move a weight, and watch the town grow again; step through the turns; click a house and see the options it was chosen from. For a project about towns that explain themselves, this is the one prize that Python does not offer as well.
4. **Speed in loops.** The traffic count, which is a Python loop over households today, would be quick without thought.

## What Python can do about each

1. **Types.** Dataclasses for records, `Protocol` for contracts, and a type checker (`pyright`) in the tests. Not as tight as TypeScript's, but it catches a misspelt attribute, which is most of the gain. The loader's checks stay for the data.
2. **The viewer.** Generate a JSON schema from the record classes, and TypeScript types for the viewer from that. The saved file is the boundary, and it gets a version.
3. **The browser.** Python runs in the browser by way of Pyodide, which carries `numpy`, `scipy`, `scikit-image` and `shapely`. It starts slowly and runs slower than on a desk, so a town would take minutes, not seconds (*a guess*: it was not tried). Enough to show a small town growing; not enough for play.
4. **Speed.** The slow parts are known ([the old guide, section 12](../how-the-old-generator-works.md#where-the-time-goes)): a search through all plots that a spatial index removes, and a path traced for each household that one pass over the walking tree replaces. Neither needs another language.

## The cost of moving

- Some 3,800 dense lines to write again, and with them every judgement they hold.
- The tests, tools and reports: another 2,000 lines.
- A new geometry library to learn the faults of.
- Raster algorithms to write and prove against `scipy`.
- No town to compare with: `compare.py` works because the same code grows the same town.

All of that, before the first step of the redesign itself. And a move of language and a change of model at the same time means that when a town looks wrong, nobody can say which of the two did it.

## Verdict

- **Now: Python**, with typed records and a type checker.
- **Keep the door open.** The foundation makes a later port much smaller: packs touch the world through `ask` and transactions only, so the kernel could be written again behind that interface, and the packs' data would not change at all.
- **The reason to go through that door** is growing towns in the browser, if that becomes a goal (it is a question in the [README](README.md#open-questions-for-the-user)). Before deciding, two trials of a few days each: cut the plots of one saved town with `geos-wasm` and with `jsts` and compare with shapely; and run the walking survey of one town in typed arrays.
