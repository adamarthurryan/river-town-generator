# Underground, and the redesigned architecture

Dec 28, 2026. A later idea, not planned. Written while the redesign (`planning/redesign-plan.md`) is being built, so that the thought is not lost. Nothing here changes that plan.

It asks two things. Could the new architecture carry the dungeon of [dungeon-generator.md](dungeon-generator.md)? And what would it mean to join what is built above ground with what is dug below? [settlement-generator.md](settlement-generator.md) names the join already: "the terrain surface. A town sends a request downward, such as a quarry or a crypt, and the dungeon side carves it from the same geology."

All of it is a judgement on a design on paper. Nothing was tried.

## In short

The **model** (actors, processes, the times) fits a dungeon almost as it stands. The **kernel** (records, transactions, views, chance, the clock) mostly does. What breaks is everything that takes the world to be a surface: the ground, the shapes, the cost of walking, the saved file, the viewer, and all of `townkit/common/`.

## What carries over

| The dungeon idea | In the redesigned architecture |
| --- | --- |
| A society that digs, with a motive and one or two obsessions | An actor with wants. An obsession is a want with a high urgency, and a taste in what counts as a good option |
| "Each group reads what is already there and decides what to keep, change or ignore" | A project: options, scored, one chosen, and the reason on the record |
| Rock and water, "slower and without motives" | Processes of the site, which are handed the ground only |
| Leaders, eras of technique, religion, art, war, as layers with dates | Conditions of the times |
| A plague, a silver strike, a breach into a cavern | Shocks of the times, and processes |
| A door bricked up, a shrine with another god's altar on it, a hall half carved | Dated records that are never erased, each with what it replaced |
| Goblins after dwarves | Peoples as sets of actors, and remains that later people put to use (phase 6) |
| A library of events that a language model writes | Packs in Python, with `check`, `try`, `look` and `explain` |

Three parts of the design fit the dungeon better than the town:

- **Nature apart from actors.** The dungeon note says it in its first lines.
- **A transaction that gives up.** A work left halfway is the dungeon's unfinished hall. In a town a project that gives up leaves nothing; underground it could leave what was done so far, as a record of its own.
- **"Why is this here" on every record.** Reading the past in the space is the dungeon's whole point.

## What breaks

| Part | Today's assumption | Underground |
| --- | --- | --- |
| **Ground** | A set of 2D maps: height, slope, water, cost | A volume. Air is a material. Rock has strength, beauty and wetness at every point |
| **Shapes** | A record's `geom` is a 2D shape; shapely does the work | Solids, voxels, or stacked sheets joined by links |
| **Movement** | Cost of walking over a raster | A way through a graph of voids, with stairs and shafts |
| **The saved file and the viewer** | A stack of dated 2D maps | Sheets by level, sections, or 3D |
| **`common/`** | Plots, strips, lanes, frontage | None of it. New projects: dig a gallery, follow a seam, hollow a hall, seal a door |
| **Fields** | A number for a place on the surface | A number for a place in the rock: how sound, how dry, how far from the way out, how fine the stone |
| **What a change is** | Things are *added* to ground | Ground is *removed* to make things. The void and the record are one object |
| **Loss** | Ground goes, and the kernel ends what stood on it | Also the other way: a roof falls, water rises, and a hall ends though no "ground" was lost beneath it |

The settlement note gives a cheaper way than a full volume, and it suits this architecture: rock layers as surfaces, buildings as stacked plans, and **voxels only where people dig**. Then the ground stays a set of maps, and a dug place is a local block that a record owns.

## The join between above and below

This is the part worth most thought, because it needs neither a full dungeon nor a third dimension everywhere. A town already reaches down: it quarries its stone, digs wells and cellars, buries its dead, mines, and drains. And what is below reaches up.

### Going down: wants that the rock answers

In the model, a town "sending a request downward" is nothing special. It is a want, and its options lie in the rock, not on the surface.

| A want above | What is dug | What it leaves |
| --- | --- | --- |
| Stone for a wall or a church | A quarry, in the nearest good rock | A pit, later a pond, a garden, a place for the poor, or an ossuary (Paris) |
| Water | A well, a cistern, a qanat or a foggara | Shafts in a line across the country; a town that dies when the channel falls in |
| Storage, cool and safe | Cellars under houses; undercrofts under halls | Cellars older than the house above them, and wider than its plot |
| A place for the dead | A crypt, a catacomb | Levels by age; a later people's dead in an earlier people's galleries |
| Safety from raiders | A refuge under the village (Cappadocia) | Hidden ways in, stone doors, air shafts that come up in someone's yard |
| Ore, salt, coal | A mine | Spoil heaps, adits, and ground that sinks |
| To be rid of water and filth | Drains, a covered stream, a sewer | A river that is still there, under a street |
| To get in unseen | A postern, a sally port, a siege mine | A passage that ends under a wall |

The town model already has the upper half of some of these. Stone is hauled from an outcrop today, by a field for the cost of haul; nothing is taken from the outcrop. A quarry would make that haul leave a mark.

### Coming up: what the underground does to the surface

These are processes, or the state of the ground, and people above respond to them, as to a storm.

- **Subsidence.** Ground over old workings sinks or falls in. Houses crack; a street is given up. The cause was people, long ago; the event is nature's, and it does not choose.
- **Water.** A mine drained by pumps lowers the wells of a town. Pumps stop, and the cellars flood.
- **What a later people finds.** A cellar when a house is rebuilt. A forgotten gallery when a well is sunk. This is "remains that later people use", pointed downward.
- **Value.** A plot with a good cellar is worth more. A plot over a void is worth less, once somebody knows.

### Why the join is interesting for stories

- **The surface forgets and the underground keeps.** Plots are joined and split, houses burn and are rebuilt. A cellar stays. So the underground is where an older plan survives: cellar walls on the lines of plots that were merged centuries ago. This is the same thing as Roman streets under a medieval town, and it should come out of the model in the same way, as a result and never as a target.
- **Cause runs both ways, across centuries.** The quarry that built the cathedral is the hollow that takes a street four hundred years on. The model can hold that chain already: every record has what it replaced and why.
- **Two peoples, one above the other.** One holds the town; another, or the same one in hiding, holds what is beneath. The design has peoples side by side (phase 8). This is the same, in section.
- **The town over the dungeon, and the dungeon under the town.** A castle with its undercroft, a monastery with its crypt, a mining town: each is one place with two halves, and a player goes from one to the other through a door.

### What the join needs from the architecture

Less than a dungeon does. In order of cost:

1. **A link between records in different sheets.** A stair, a shaft, a trapdoor: a record with an end in each. The saved file and the rules must allow it.
2. **A record that takes from the ground.** A quarry or a well ends nothing above it, but changes the rock. The transaction needs a way to say "this much of this rock is gone", and the ground must remember.
3. **A sheet below a plot.** A cellar is a plan with its own height, owned by a plot or outliving it. This is the settlement note's "stacked plans".
4. **A process that reads voids.** Subsidence needs to know where the ground is hollow. That is still "the ground only": the hollow is part of the ground once it is dug.
5. **A local block of voxels**, for what is truly dug and not merely roofed over. Only this step needs a third dimension in earnest.

Steps 1 to 4 would give quarries, wells, cellars, crypts and sinking ground in a town, with no dungeon at all. That may be the right first piece.

## What cannot be judged yet

- **Can "ground" be abstract enough?** If the kernel knows only "a medium that things occupy and processes change", both worlds fit. The redesign builds a 2D ground, which is right for now: there is no second user to design for.
- **Scales of time.** Rock forms over ages; a leader lasts thirty years. The clock's `every(years)` allows different paces, but nothing has been tried over such a range.
- **One builder or many.** The dungeon note has "one group in control at a time"; a town has many at once. The model handles many. Whether one obsessive builder is well served by wants and urgencies, or needs something more like a plan it follows, is open.
- **Whether a carved void wants options at all.** A household chooses among free plots. A digger chooses a direction, a metre at a time. That may be a different kind of project: one that goes on over many turns and reads the rock as it goes.

## Two cheap guards, if wanted

Neither is in the plan, and neither should be added without the user saying so.

1. The kernel's records and transactions do not assume that a shape is flat. Geometry stays a typed field that the ground package owns.
2. At a design review of the kernel, one question more: could a record hold a void in rock, and a link between two sheets?

## Open questions

- Is the first piece the join (quarries, wells, cellars in a town), or a small dungeon by itself, as the dungeon note's MVP has it?
- Does a cellar belong to the plot, to the house, or to itself?
- How does the viewer show what is below: a second sheet, a section, or both?
- Which real places to research first? Candidates: the quarries and catacombs of Paris; Cappadocia's underground towns; the cellars of Nottingham and of Lublin; the qanats of Yazd, which also serve the oasis of phase 5b.
