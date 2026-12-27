# More cultures, sites and scenarios

Dec 27, 2026

## The idea in brief

The generator has three cultures (northwest Europe, the Maghreb, Rome) and two sites (a river crossing, a harbour). This note lists four more cultures, the sites they need, and scenarios that combine them. Nothing here is researched yet. Each culture would get its own research note, as Rome and the medina did, before its file is written.

All four cultures bring something the generator can't yet do. That matters more than the period, because each one is a reason to build a mechanism that later cultures can reuse.

| Culture | What it adds to the generator |
| --- | --- |
| Classical Greek | A grid laid out on a slope; an acropolis and an agora as separate centres |
| Aztec or Maya | Water as streets (Aztec); a ceremonial centre with scattered house groups instead of a dense town (Maya) |
| Ancient Egyptian | A river that floods every year on schedule; a planned town for workers next to an unplanned one |
| Ptolemaic Egypt | Two peoples in one town at once, each with its own quarter and rules |

## Cultures

### Classical Greek

- **Plots:** courtyard houses on narrow, equal plots in long blocks. Olynthus and Priene are the usual examples. The `courtyards` form may be enough, with the rows set in pairs back to back.
- **Streets:** an older town grows unplanned around the acropolis. A newer one, or a colony, is a grid on the Hippodamian model, and that grid often runs straight up a slope with stepped streets.
- **Centres:** two, not one. The acropolis holds temples on the high ground; the agora holds the market and civic buildings lower down. Today a scenario has one heart.
- **Agents:** temple, stoa, theatre (set into a hillside, which uses slope as a benefit rather than a cost), gymnasium outside the walls, potters' quarter outside a gate.
- **Layers:** colonisation (the grid arrives), walls in a time of war, Hellenistic display (larger agora, more public buildings).
- **What it needs:** a hill-town site with a defensible summit, and a grid that can be turned to fit a slope. The Roman research note lists that as "not found", so the same work serves both cultures.

### Aztec or Maya

These are two different problems and are better treated as two cultures.

- **Aztec (Tenochtitlan model):** a town on an island in a lake. Chinampas (narrow raised fields between canals) are the plots, canals are the lanes, and causeways are the roads to the shore. A walled ceremonial precinct sits at the centre, with calpulli (neighbourhood) temples spread through the town.
- **Maya (Tikal or Copán model):** low density. House groups around small patios are spread over a wide area with fields and gardens between them. Causeways (sacbeob) link the groups to a ceremonial centre of plazas and pyramids, and the centre is rebuilt on top of itself as each ruler enlarges the temples.
- **Agents for both:** temple builders who build over older temples, which fits the existing "one people after another" record; rulers with a strong wish to be remembered; markets on a plaza.
- **Layers:** a new ruler's building programme, drought, collapse and abandonment (Maya).
- **What it needs:** for the Aztec version, a lake site and canals as a street kind. For the Maya version, a plot form that isn't on a street at all, and a town that never fills its ground.

### Ancient Egyptian

- **Plots:** mud-brick houses, small and tightly packed, on low mounds above the flood. Rich houses are large walled compounds with gardens.
- **Streets:** an organic town around a temple, plus planned workers' towns laid out in rows in one act (Deir el-Medina, the workers' village at Amarna, Kahun).
- **Agents:** temple compounds that grow by adding courts and pylons along one axis over centuries, granaries, the palace, workshops.
- **Water:** the Nile floods each year on a known calendar. Height above the flood line is the main measure of good ground, and mounds rise as each generation builds on the remains of the last (a tell). The river site already has flood risk; this would make the flood regular and tie it to the year.
- **Layers:** dynasties as eras; Amarna as a whole town founded, used for about fifteen years and abandoned.
- **What it needs:** a Nile valley site (narrow green strip, desert on both sides, cliffs), a planned-village project, and ground that rises with occupation.

### Ptolemaic Egypt

- **Two peoples at once.** Greek settlers and Egyptians live in one town, often in separate quarters, under different laws. The generator has "one people after another" but not two at the same time.
- **Streets:** a Greek grid for new foundations or new quarters (Alexandria) set beside the older Egyptian town.
- **Agents:** a Greek gymnasium and theatre alongside Egyptian temples, which were still built and enlarged under the Ptolemies; a royal quarter; a harbour with a lighthouse in Alexandria's case.
- **What it needs:** two cultures active together, each with its own agents and plot form, and some rule for where their quarters meet. Most naturally it follows the ancient Egyptian culture as a succession on the same site.

## Sites these need

The table in `ideas/generalizing-the-generator.md` already lists site kinds. These are the ones the cultures above would use, in order of how many cultures share them.

| Site | Cultures that use it | Notes |
| --- | --- | --- |
| Hill town | Greek, Northwest Europe, Rome | Defensible summit, water at the foot. Probably the most reusable next site |
| Nile-style flood valley | Egyptian, Ptolemaic | Narrow fertile strip, desert edges, annual flood |
| Island in a lake | Aztec | Causeways to the shore, canals, raised fields |
| Lowland forest or plain | Maya | Little open water, reservoirs, wide spread of settlement |
| Delta coast | Ptolemaic (Alexandria), Egyptian | A harbour site with a lake behind it; could extend `harbour` |

## Scenarios

Each pairs a culture with a site, and some follow one people with another.

- **Greek hill town:** acropolis and agora, a grid added when the town is refounded.
- **Greek, then Roman:** a Greek grid that a Roman town reuses and extends. A mirror of the existing Roman-then-medieval scenario.
- **Egyptian temple town:** a temple that grows along its axis over two thousand years while the town rises on its own debris.
- **Egyptian, then Ptolemaic:** the old town stays and a Greek quarter is laid out beside it.
- **Amarna:** a capital founded, filled and abandoned within one reign. A short scenario that shows how fast the generator can build a whole town in one act.
- **Lake capital:** an Aztec town grows across the lake on chinampas.
- **Maya centre:** a ceremonial core rebuilt by successive rulers, then abandoned to the forest.

## Where to start

The **Greek hill town** is the smallest step. It reuses the courtyard plots and the planned grid from the Roman scenario, and the hill site and grids on slopes are needed by other cultures too. The **Egyptian then Ptolemaic** pair adds the most new mechanism (annual flood, rising ground, two peoples at once), so it is best left until the hill site and the second centre exist.

## Open questions

- Should the Aztec and Maya be one culture file with two variants, or two cultures?
- How should two peoples share a town at once: one scenario with two sets of agents, or two cultures with a boundary between their quarters?
- Is a town that never fills its ground (Maya) still a town for this generator, or a settlement-generator case (`ideas/settlement-generator.md`)?
