# Settlement generator: a world made of maps

Dec 25, 2026 · Adam

## The idea in brief

The world is a stack of maps that share one place and one timeline. Rock, terrain, water, roads, plots, buildings and floor plans are each a map. History is the process of redrawing them.

A settlement is what builds up when many people redraw the same maps for centuries. A river crossing becomes a market, the market gets a wall, the town outgrows it, and the old wall survives as a curved street.

Map-making is also what ties this to the [dungeon generator](dungeon-generator.md). A dungeon is the same kind of world where the geology map does most of the work. In a town, the roads and plots do.

## The map stack

Each map is drawn over the ones listed above it, and each uses whatever geometry suits its content.

| Map | What it holds | Stored as | Changes over |
| --- | --- | --- | --- |
| Geology | Rock layers, building stone, ores | Stacked surfaces | Ages |
| Terrain | Height, slope, soil | Height grid | Ages, plus local digging |
| Water | Rivers, springs, water table, flood land | Lines and grid | Centuries |
| Land use | Woods, fields, pasture, districts | Areas | Decades |
| Culture | Territory, faith, language, wealth | Overlapping areas | Generations |
| Roads and walls | Tracks, streets, bridges, gates, defences | Network | Centuries |
| Plots | Property lines and ownership | Shapes between roads | Centuries |
| Buildings | Footprint, floors, materials, use | Objects on plots | Decades |
| Floor plans | Rooms, doors, stairs, furnishings | One plan and room graph per floor | Years |

The difference in pace is what makes history visible. Buildings are replaced often, while streets and property lines outlast them, so each new building inherits an older shape.

Urban morphology, the study of how settlements form, already works this way. M.R.G. Conzen split the town plan into [streets, plots and buildings](https://en.wikipedia.org/wiki/Urban_morphology), and later work describes the [street and plot layout as usually the part most resistant to change](https://kuscholarworks.ku.edu/bitstream/1808/33150/1/2020_Rashid_Urban%20Morphology%20and%20Historic%20Landscape%20Management.pdf).

Maps are proven on the graphics side too. Parish and Müller’s 2001 city generator takes [image maps such as water boundaries and population density](https://history.siggraph.org/?p=116923), then produces streets, lots and buildings. What we add is time: every map carries its past.

## Keeping the third dimension

Maps lose depth only if they are treated as flat pictures. Here every map carries heights, so a 3D scene or a vertical slice can be rebuilt from the stack.

![Cross-section of a castle on a hill, a town and a river, over layered rock](images/settlement-cross-section.svg)

Terrain:\
one height per point\
Buildings: a stack of floor plans\
Streets and plots: drawn on terrain\
Voxels: only\
where people dig\
Water table\
Rock layers: stored as the surfaces between them

- **Rock layers are surfaces.** Storing the boundary between two layers as a height map gives solid geology without filling a volume. Any point’s rock type is a lookup.
- **Buildings are stacked plans.** Each floor is a map with its own height, linked by stairs, ladders and shafts.
- **Voxels appear only on demand.** Cellars, crypts, quarries and dungeons get a local block of voxels, cut from the same geology.
- **Sections sit beside plans.** Castles on hills, terraces and cellars read best from the side, so the vertical slice is a standard view.

The hard cases are places where one spot has two answers: overhangs, bridges, arcades, streets that run over streets. They are handled as separate sheets joined by links, the same way a floor is. Anything truly sculptural is left to the 3D renderer.

## How a settlement grows

A dungeon can have one builder at a time. A town always has several, working at different scales and often against each other.

| Who | What they want | Which maps they redraw |
| --- | --- | --- |
| Households | Shelter, income, a frontage on a busy street | Buildings, floor plans, split or merged plots |
| Institutions (temple, guild, market) | Presence, a central site, income | Large plots, squares, landmark buildings |
| Rulers | Control, defence, display | Walls, gates, castles, straight new streets |
| Neighbours and enemies | Trade or conquest | Roads in, damage, new districts |
| Nature | Nothing | Floods, silted harbours, fire, decay |

Leaders, religions, technology, art, war and exchange work as they do in the dungeon design: time-limited layers that change what these groups want and how they build.

### The loop

1. **Read the maps.** Each group scores places by its own needs: water, slope, passing traffic, safety, sanctity.
2. **Propose changes,** from a new shed to a new city wall.
3. **Settle conflicts** by power, money, law and custom. A ruler can cut a street through houses; a household can only creep into the lane.
4. **Redraw,** keeping the old version with its dates and its maker.
5. **Update the flows.** People, goods and water move differently, which changes the scores for the next turn.

Traffic is the main feedback. Roads attract buildings, buildings create traffic, and busy tracks harden into streets.

### Towns and castles

- **Towns** grow mostly from the bottom up, plot by plot, with occasional large acts by a ruler.
- **Castles** are the opposite: one owner, one purpose and a commanding site. They are small enough to plan room by room, and they are rebuilt as weapons and taste change.
- **Cities** are several of these grown together, so old villages, castles and monasteries survive as districts.

### What the past leaves in the plan

- A curved street follows a wall that is gone.
- Long, narrow plots keep the shape of the fields they were cut from.
- A straight street through a tangle marks a powerful ruler or a great fire.
- Castle stone turns up in farmhouse walls once the castle is abandoned.

## Maps as the way in

If the world is made of maps, the maps can also be the interface, for the designer and for the player.

**For the designer,** a viewer with three controls covers most needs: which maps are showing, what date it is, and where to cut a section. Clicking anything shows who made it, when and why.

**For the player,** maps can be objects inside the world:

- **Every map has an author.** A tax map shows plots and owners, a pilgrim’s map shows shrines, a military map shows walls and gates. Each leaves out what its maker didn’t care about.
- **Old maps are wrong in useful ways.** A gate on a 200-year-old plan that no longer exists is a clue.
- **Comparing maps is detective work.** Lay the old plan over the present town and the missing wall appears in the street line.
- **Knowledge unlocks layers.** The dungeon design deepens room descriptions as the character learns. Here, learning opens another map.

Players could also draw their own map, and compare it with what they find.

## Technical shape

The core is a small set of map types with a shared coordinate system and a shared clock. Everything else reads or redraws them.

- **Three kinds of geometry:** grids for things that vary everywhere (height, soil, moisture), networks for things that connect (roads, rivers, rooms), and shapes for things that are owned or enclosed (plots, buildings, districts).
- **Dates on everything.** Each feature has a start, an end, a maker, a cause and a link to what it replaced. Asking for the year 1240 means filtering by date.
- **Agents ask questions.** They call things like “how steep is it here?”, “how much traffic passes?” or “what can I build on?” and never touch the storage directly.
- **Detail on demand.** The simulation works at the level of plots and buildings. Floor plans are generated when someone looks, from the building’s history and a fixed seed, so they come out the same each time.
- **Content as data.** Building types, cultures, layers and events live in data files.

The working stack is Python: NumPy for grids, NetworkX for networks and Shapely for shapes. The world exports as plain data to a browser viewer in JavaScript, where maps can be drawn as SVG.

### Shared with the dungeon generator

| Shared | Specific to dungeons | Specific to settlements |
| --- | --- | --- |
| Timeline and provenance | Voxel rock as the main model | Roads, plots and buildings as the main model |
| Geology and terrain | Carving and collapse | Building, demolition and reuse of materials |
| Cultures, layers and events | One group in control at a time | Many groups competing at once |
| Room graphs and descriptions | Water as the main threat | Traffic as the main driver |

The join is the terrain surface. A town sends a request downward, such as a quarry or a crypt, and the dungeon side carves it from the same geology.

## The MVP

The MVP grows one small town at a river crossing and asks whether its plan shows its past. It stays entirely in map view.

| Area | In the MVP | Later |
| --- | --- | --- |
| Land | Height grid, one river, simple soil and building stone | Full geology, floods, coasts |
| Roads | Tracks to a crossing that harden into streets | Planned grids, bridges, canals |
| Plots and buildings | Plots along streets, simple footprints, houses replaced over time | Floor plans, yards, architectural styles |
| Groups | Households and one ruler | Institutions, guilds, rival cultures |
| Events | A town wall, a great fire, growth past the wall | Sieges, new religions, decline |
| View | Map with layer switches and a date slider | Sections, in-world maps, 3D |

### How we’ll know it works

- Someone who sees only the final map can point to the oldest part and guess where the wall stood.
- Moving the river or a hill gives a clearly different town.
- Dragging the date slider is interesting to watch in itself.

### Build plan

1. **Land.** Generate terrain and a river, and show them in the browser. Done when a map with contour lines looks like a place.
2. **Tracks.** Link outside destinations through the best crossing. Done when routes follow valleys and avoid steep ground.
3. **Plots and houses.** Let households settle along the busiest stretches. Done when a village forms where you’d expect one.
4. **Time.** Add dates, replacement and the slider. Done when any year can be shown.
5. **The ruler and the wall.** Add the wall and gates, then growth outside them. Done when suburbs form along the roads beyond the gates.
6. **Fire and memory.** Burn a district, rebuild it, and later remove the wall. Done when the new streets still show the old lines.

A castle is the natural next step, since it brings in floor plans and sections at a manageable size.

## Open questions

The first one decides how both projects start.

- [ ] Is this one project with the dungeon generator, sharing a core from day one, or two prototypes that merge once both work?
- [ ] Which comes first: the dungeon floor, the river town, or a castle that needs a bit of both?
- [ ] What is the game here: exploring the finished place, reading its maps, or steering its history?
- [ ] How large should the first town be? A few hundred buildings is a working guess.
- [ ] How much conflict between groups is needed before a plan looks organic rather than random?
- [ ] Should in-world maps be generated with their makers’ errors, or only with things left out?
