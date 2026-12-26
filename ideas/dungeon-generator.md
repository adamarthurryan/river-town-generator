# Procedural dungeon generator: vision and MVP

Dec 25, 2026 · Adam

## The idea in brief

The generator simulates the history of an underground place, and the dungeon is what that history leaves behind. Rock forms first, then cultures dig, reuse and abandon it, then water and decay take over.

The player reads that past in the space itself: how the walls were cut, which doors were bricked up, whose altar sits on whose shrine. Dwarf Fortress is the closest precedent, but its simulated history surfaces mostly as text. Here it is written into the architecture.

The long-term scale is a Khazad-dûm: one vast place with many eras. Small sites come first, because a history that doesn’t read in five rooms won’t read in five hundred.

## The big vision

### Geology and water

The rock has its own history, on the same timeline as everything else but slower and without motives.

- **Rock:** sediment is laid down in layers, then tilted, faulted and intruded by granite. Water dissolves caves in the limestone.
- **Surface:** air is just another material, so hills, valleys and cliffs bound the rock. Soil is deep in valleys and thin or absent on peaks.
- **Water:** a water table and wet layers produce springs, flooding and damp. Builders seek water and fight it; once they leave, it rises into the lower halls.

### Cultures as agents

The agent is a whole society, not an individual digger. Each has a motive, a skill level, a style, one or two obsessions and sometimes a leader. The motive matters more than the species. Several can be active at once or in sequence.

| Builders | Motive | What it does to the space |
| --- | --- | --- |
| Dwarves | Mine and settle | Square, deliberate halls that follow good rock |
| Goblins | Occupy | Winding, opportunistic tunnels punched through older walls |
| Refuge farmers (as in Cappadocia) | Hide from raiders | Hidden entrances, chokepoints, rolling stone doors, food stores, air shafts |
| Royal tomb builders | Honour the dead | One grand axis, symmetry, false passages and traps |
| Shadowy clerics | Secrecy and ritual | Concealed ritual rooms inside existing spaces |
| Quarry, then ossuary (as in Paris) | Extract, later reuse | Unplanned voids given a new purpose |

Reuse is the core behaviour. Each group reads what is already there and decides what to keep, change or ignore.

### Obsessions: realistic world, exaggerated people

Rock and water behave believably; the builders are a little mad. Real people would mostly dig practical tunnels, so each culture gets one or two motives pushed to extremes:

- **Dwarves:** grandeur and depth. They carve a vast hall because the rock is beautiful.
- **Refuge farmers:** hiding. Everything is tight, twisting and secret.
- **Kings:** being remembered. Scale, symmetry and their own image everywhere.

Strong obsessions also leave strong fingerprints, which makes the history easier to read.

### Leaders

Some cultures are anonymous, like a group of farmers. Others are defined for a time by one person, as Ramses II defined his temples. A leader is a temporary layer over the culture, with their own obsession and ego, lasting perhaps thirty years against the culture’s centuries.

- **Eras within an era:** the greedy king’s wing and the pious queen’s wing differ slightly in the same stone.
- **Unfinished work:** a vain king starts a giant hall, his cautious daughter stops it, and half-carved statues remain.
- **Erasure:** later rulers chisel out a predecessor’s name.
- **Recognition:** once a player learns a ruler’s name or symbol, they can spot that reign across the dungeon.

### Other layers over a culture

Leaders are one of several layers that shift how a culture builds. Each has its own start, end and pace, and several can overlap.

| Layer | What it changes | What the player might see |
| --- | --- | --- |
| Technological era | Which rock can be cut, how wide a hall can span, how deep pumps can keep dry | Rough pick marks giving way to smooth walls; new levels below the old water line |
| Dominant religion | Which rooms are sacred, how they face, how the dead are treated | A shrine converted to a new god, old symbols defaced, a change in burials |
| Artistic movement | Ornament, proportions, favoured materials | Plain early halls beside lavish later ones; old rooms redecorated in the new style |
| War | Need for defence, loss of people, change of owner | Sealed gates, scorched rooms, hurried repairs, a victor’s emblem over the old one |
| Exchange | Access to foreign materials, skills and ideas | Imported stone, a foreign mason’s doorway, motifs that blend two cultures |

War and exchange differ from the rest because they link two cultures. They are also how the other layers spread: a religion, a technique or a style can arrive by trade or by conquest.

All of them can share one form in the data: a start and end date, what it changes in the culture’s needs, skills or style, and the marks it leaves. A new kind of layer is then new data rather than new code.

Layers also tend to show up in different places: technology in how walls are cut, religion in a room’s focal point, art in the ornament, war in damage and repairs. That may help overlapping layers stay readable in a small site, though the interesting cases will often blur these lines.

### Events and story

Events such as plague, a silver strike, a cult splitting off or a breach into a cavern change what a culture needs. They come from a pre-written library, which an LLM can help generate in bulk. Each entry states what must be true for it to fire and what it changes, so no live AI is needed at runtime.

### Reading the past

- **Construction:** tool marks, wall finish, mismatched repairs, sealed doorways.
- **Ornament:** motifs that identify the culture and the room’s purpose.
- **Artifacts:** altars, stores and tools that show how a room was used.
- **Change:** defaced carvings, stalactites over reliefs, a goblin camp in a dwarven chapel.

### Knowledge as progression

Descriptions get richer as the character learns about the world. The same room might read three ways:

1. “An old stone room with a broken table.”
2. “A dwarven guard post, perhaps three centuries old.”
3. “The guard post faces inward. They were keeping something in.”

Learning about one culture gives new meaning to rooms already passed, which rewards curiosity as well as combat.

### Presentation

The first target is a Brogue-style ASCII view, where colour and light carry rock type, era and condition. A text panel describes the space as the player moves. The same data could later drive a full 3D game.

### Beyond dungeons

The same approach could build cities, castles and other structures above ground. Cultures, layers, events, reuse and provenance all carry over; what changes is the physical side.

- **Adding instead of removing:** underground, builders carve space out of rock. Above ground they bring material in, so supply, structure and roofs matter.
- **Different ground rules:** terrain, rivers, roads and farmland shape the site more than strata do.
- **Different decay:** walls fall, stone is carted off for new buildings, and street plans and foundations outlast what stood on them.

The two also connect. A quarry under a city supplies its walls, then becomes its catacombs, as in Paris. This is a later direction and stays out of the MVP.

## How it fits together

Cultures plan in a graph of rooms and links, then carve those plans into a 3D grid of rock. The rock can refuse: a weak layer, a flood or an unexpected cavern forces a change of plan.

![Geology, culture agents and events all read or change one world state, a voxel grid and a site graph, which feeds the ASCII view and room descriptions](images/dungeon-system-overview.svg)

Geology generator · Terrain, strata, soil, · caves, water table\
Culture agents · Needs, then projects, · then carving\
Event library · Preconditions and effects, · written ahead of time\
World state · Voxel grid · Material, solid or open, water, · who carved it and when · Site graph · Rooms, links, purposes, objects, · and the history of each\
ASCII view · Glyph, colour and light from the tags\
Room descriptions · Sentences assembled from the tags\
lays down rock\
reads and carves\
alters

### The simulation loop

1. **Assess:** compare population, resources and threats with what the culture wants.
2. **Choose a project:** a granary, more quarters, a shrine, a tunnel after silver.
3. **Place it:** score possible sites, including rooms that already exist, by rock, water and distance to what it connects to, then pick with some randomness.
4. **Carve it** in the culture’s style and tag every cell.
5. **Apply events,** which change the needs for the next turn.

A turn is roughly a decade. Failed projects stay on the map, so a half-dug hall is part of the story.

### Principles to protect

- **One timeline.** Geology, people and decay all run on it, and it can stop at any date: a living city or a flooded ruin.
- **Provenance on everything.** Every cell, room and object records who made it, when, why and what has happened since.
- **The simulation doesn’t know about rendering.** ASCII, text and 3D all read the same tags.
- **Same seed, same world.** Reproducible runs make tuning and debugging possible.
- **3D rock, mostly flat floors.** Builders plan level by level, with stairs, ramps, shafts and collapses as the links.

### Designing for emergence

Surprises can’t be scripted, but some choices make them likely. The richness of the culture model matters most: its motives, and how it weighs them against the physical surroundings.

- **General rules, not special cases.** Not “the temple floods” but “water fills any open space below the water table”. Then a tomb, a shrine or a goblin nest can flood too.
- **Every culture scores every space by its own needs.** Goblins may take the throne room because it is large and defensible; a cult may choose the ossuary because it is dark. Nobody scripts either.
- **Systems meet only in the shared world.** They interact through materials, open space, water and room tags, never by calling each other directly.

## Lessons from Dwarf Fortress

Dwarf Fortress supports five choices here, and the first three shape the MVP.

| What it does | What we take from it |
| --- | --- |
| Defines materials, creatures and civilizations in [plain text “raw” files](https://www.dwarffortresswiki.org/index.php/Raw) | Rock types, cultures, leaders and events are data files, so new content needs no new code |
| [Generates the world in stages](https://dwarffortresswiki.org/index.php/40d:World): elevation, temperature, rainfall and drainage, then biomes, erosion and rivers, then history | Each stage reads the one before: rock, then water, then people |
| [Rejects worlds](https://dwarffortresswiki.org/index.php/World_rejection) that miss set requirements, rerolls, and can log why | Check each finished site against a few tests, reroll failures and log the reason |
| Lets simple systems collide: spilled drink, wet paws and self-cleaning gave it [drunk cats](https://www.pcgamer.com/how-cats-get-drunk-in-dwarf-fortress-and-why-its-creators-havent-figured-out-time-travel-yet) | Prefer general rules over special cases, and expect odd results |
| Keeps world history coarse and builds local detail later (from memory, not yet confirmed) | For large sites, simulate history roughly and carve detailed rooms only where the player goes |

Its well-known slowdown in big forts, also from memory, is less of a risk here. We simulate whole cultures rather than individuals, and the simulation runs before play, more like a compile step. That changes if the world ever needs to keep evolving during play.

## The MVP

The MVP answers one question: does a single generated floor feel like it has a past? It uses real 3D geology but builds on only one level.

| Area | In the MVP | Later |
| --- | --- | --- |
| Geology | Heightmap, tilted layers, soil, one cave type | Faults, granite intrusions, erosion |
| Water | One water table height; open space below it floods | Springs, flow along layers, pumps |
| Construction | One floor, with an entrance cut into a hillside | Many levels, stairs, shafts, ramps |
| Cultures | Dwarves | Goblins next, then motive-driven human groups |
| Leaders and other layers | None; leave room for time-limited layers in the culture data | Reigns first, then technology, religion, art, war and exchange |
| Events | Breach a cave, abandon the site, flood | Large tagged library, LLM-assisted |
| Display | ASCII map coloured by rock, era and condition | Brogue-style lighting, 3D |
| Text | Template sentence for the current room | Descriptions that deepen with knowledge |
| Play | Walk around and look | Combat, items, progression |
| Code | Python with NumPy; content in data files; world exported as plain data | JavaScript front end reading the same export; Rust if speed demands it |

### How we’ll know it works

- Someone who hasn’t seen the simulation log can explore the floor and roughly retell what happened.
- Changing the rock visibly changes the layout.
- Ten different seeds give ten sites that feel distinct.

## Build plan

Each step ends with something visible on screen, so the idea can be judged early and often.

1. **Rock you can look at.** In Python, build the seeded voxel grid with terrain, tilted layers, soil and a water table, with rock types read from a data file. Done when any horizontal or vertical slice displays in coloured ASCII.
2. **Caves.** Carve natural voids into the soluble rock. Done when caves appear only where the geology allows them.
3. **First dig.** Dwarves choose a hillside, cut an entrance and place a handful of rooms. Done when they visibly favour good rock and avoid wet ground.
4. **History.** Add the turn loop, provenance tags and the three events. Export the world as plain data, and reroll sites that fail basic checks. Done when the map can be viewed at any date on the timeline.
5. **Reading it.** Add era colouring, sealed doors, wear and room descriptions. Done when standing in a room tells you who built it and what happened there.
6. **Walk and test.** Add a movable character with a limited view, then try it on someone new. Done when the success tests above have an answer.

The first addition after that is a goblin reoccupation. Two contrasting styles in one space is the strongest test of the whole idea.

## Open questions

The first two need answers before step 1; the rest can wait for the MVP.

- [ ] Which Python library for the ASCII display? It needs easy coloured text output.
- [ ] How big is a voxel, and how big is the MVP site? One to two metres per voxel is the working guess.
- [ ] Does the player only explore, or is there a goal, danger or combat?
- [ ] How does a character gain knowledge: inscriptions, artifacts, people, or repeated exposure?
- [ ] How much history can one small site hold before it stops being readable?
- [ ] What makes a generated site good enough to keep rather than reroll?
- [ ] How far can obsessions be pushed before the builders stop feeling believable?
