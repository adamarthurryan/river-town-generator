# More cultures, sites and scenarios

Dec 27, 2026

## The idea in brief

The generator has three cultures (northwest Europe, the Maghreb, Rome) and two sites (a river crossing, a harbour). This note lists four more cultures, the sites they need, four more sites, and scenarios that combine them. Each culture gets its own research note, as Rome and the medina did, before its file is written.

**Research so far:** `research/greek-research.md`, `research/egypt-research.md` (ancient and Ptolemaic), `research/oasis-caravan-research.md` and `research/central-asia-research.md`. This list was written before them. Where they disagree with it, the notes are right, and the corrections are marked **Found** below. Aztec, Maya, the mountain village and the city core are not researched.

**Planned:** the oasis and the caravan city, with a Central Asian culture, in `planning/sprint-1c-caravan-city.md`.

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
- **Streets:** an older town grows unplanned around the acropolis. A newer one, or a colony, is a grid on the Hippodamian model, and that grid often runs straight up a slope with stepped streets. **Found:** blocks about 35 m wide and 47 to 105 m long, with near-square lots of 11 to 20 m in two rows back to back.
- **Centres:** two, not one. The acropolis holds temples on the high ground; the agora holds the market and civic buildings lower down. Today a scenario has one heart.
- **Agents:** temple, stoa, theatre (set into a hillside, which uses slope as a benefit rather than a cost), gymnasium outside the walls, potters' quarter outside a gate.
- **Layers:** colonisation (the grid arrives), walls in a time of war, Hellenistic display (larger agora, more public buildings).
- **What it needs:** a hill-town site with a defensible summit, and a grid on a slope. **Found:** at Priene the grid was not turned to fit the slope. Cross streets became stairs, and the ground was terraced. So the need is steps and terraces, not a turned grid.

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
- **Water:** the Nile floods each year on a known calendar. Height above the flood line is the main measure of good ground, and mounds rise as each generation builds on the remains of the last (a tell). **Found:** the plain rises about 0.1 m a century and towns 0.2 to 0.6 m. The river site already has flood risk; this would make the flood regular and tie it to the year.
- **Layers:** dynasties as eras; Amarna as a whole town founded, used for about fifteen years and abandoned.
- **What it needs:** a Nile valley site (narrow green strip, desert on both sides, cliffs), a planned-village project, and ground that rises with occupation.

### Ptolemaic Egypt

- **Two peoples at once.** Greek settlers and Egyptians live in one town, often in separate quarters, under different laws. **Found:** separate quarters are known for Alexandria; elsewhere Greeks and Egyptians lived side by side. The generator has "one people after another" but not two at the same time.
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
| Desert oasis | Maghreb, Egyptian (Western Desert oases), caravan scenario | One water source in dry land |
| Mountain village | Northwest Europe (Alpine), Greek, Maya highlands | Steep valley, little flat ground, avalanches |
| Core of a large city | Any | A district inside a city that goes on past the map edge |

### Desert oasis

- **The land:** flat or gently sloping desert, with water from springs or wells in one place, or along a line of underground channels (qanat or foggara) running from higher ground.
- **What is scarce:** water, not land. **Found:** a litre a second keeps about 1 to 2 ha of palms, and shares were property, but no source ties shares to where people built. Each household and garden gets a share of the flow by time or volume, and the channels and their shares are a record that lasts for centuries. A `water` field that is used up as plots take from it would be new: today water is a place to be near, not something that runs out.
- **Shape of the town:** a compact walled ksar or old town at the edge of the palm gardens, so the gardens keep the good ground. **Found:** no source says people spared the gardens on purpose; they give defence and the slope of the water as reasons. Narrow covered lanes for shade. The gardens are plots too, with their own owners and channels.
- **Events:** a spring fails or a channel collapses, sand advances, a new well is dug.
- **Fits:** the Maghreb culture with almost no changes (Ghadames, the Mzab, Timimoun are all in its region), and the caravan scenario below.

### Silk Road caravan meeting place

This is better as a **scenario** than a site. The site underneath it is an oasis or a pass. What makes it a caravan town is the weight of trade from far away, and the people who serve it:

- **Agents:** caravanserais (**found** among the bazaars; at the gates was not found) (larger, walled versions of the funduq the Maghreb culture already has), money changers and brokers, a covered bazaar, warehouses, and quarters for merchants from different peoples, each with their own temple, church or mosque.
- **Trade:** two or three destinations at the map edge with very high weight, like sea trade in the harbour site. Their weight rises and falls with layers: a route opens, a war closes it, the sea route takes the trade away and the town shrinks.
- **Several peoples at once:** Sogdian, Persian, Chinese and Turkic merchants in one town, which is the same mechanism Ptolemaic Egypt needs. Building it once serves both.
- **Models:** Kashgar, Bukhara, Samarkand, Turpan, Merv. Each needs checking for how far the town was shaped by trade rather than by its own farmland.

### Mountain village

- **The land:** a steep valley with a river at the bottom, a few terraces or alluvial fans with flat ground, forest on the slopes and pasture high up. Height and slope matter more here than anywhere else.
- **Shape:** a loose cluster or one street along the valley road, houses facing the sun, barns and haylofts apart from the houses (fire). Common land (alpine pasture, forest) is held by the village, not by households.
- **Seasons:** people and animals move up to summer pastures, so there may be a second, smaller settlement of huts higher up. That may be outside one map, or it may be the edge destination that matters most.
- **Events:** avalanche and rockfall on known paths (a protective forest is kept uncut above the village, and is a feature with its own history), floods from the torrent, a road over the pass bringing traffic and inns, later tourism.
- **What it needs:** a mountain site with real relief, and a hazard map that agents avoid and that sets where nobody may cut trees. It overlaps with the "pass or gap" kind in `ideas/generalizing-the-generator.md`: a pass village is the same site with a through road.

### Core of a large city

This is the one that changes the scale rather than the culture. The map is a district in the middle of a city, so the edges are not country but more city.

- **Edges:** every edge carries heavy traffic, and pressure for land comes from outside the map as well as inside. Growth doesn't stop at a ceiling; it turns into rebuilding: plots merged, houses raised, then replaced.
- **Agents:** institutions and their compounds (cathedral, palace, guild halls, a university), rich families buying up whole blocks, and authorities who cut new streets through old fabric (the Haussmann type of event, or a fire followed by a new plan, as in London after 1666).
- **What the player reads:** layer upon layer in one place: a medieval street line kept by a modern facade, a square where a church was demolished.
- **What it needs:** row 1 of `DECISIONS.md` keeps regional maps out of scope, and that still holds here: the map stays one place, and the rest of the city is weighted destinations and pressure on the edges. Map size is already per-world (row 11), but a dense core may need a finer cell and more plots than the current runs handle, so the speed work in `planning/sprint-testing-and-speed.md` comes first.

## Scenarios

Each pairs a culture with a site, and some follow one people with another.

- **Greek hill town:** acropolis and agora, a grid added when the town is refounded.
- **Greek, then Roman:** a Greek grid that a Roman town reuses and extends. A mirror of the existing Roman-then-medieval scenario.
- **Egyptian temple town:** a temple that grows along its axis over two thousand years while the town rises on its own debris.
- **Egyptian, then Ptolemaic:** the old town stays and a Greek quarter is laid out beside it.
- **Amarna:** a capital founded, filled and abandoned within one reign. A short scenario that shows how fast the generator can build a whole town in one act.
- **Lake capital:** an Aztec town grows across the lake on chinampas.
- **Maya centre:** a ceremonial core rebuilt by successive rulers, then abandoned to the forest.
- **Saharan ksar:** a Maghreb oasis town that shares out its water, and loses part of its gardens when a channel fails.
- **Caravan city:** an oasis on the Silk Road with several merchant peoples. It grows while the route is busy and shrinks when trade moves to the sea.
- **Alpine village, 1200 to 1900:** pasture, forest kept against avalanches, then a road over the pass and inns along it.
- **Old city centre:** a medieval core inside a growing city, rebuilt over and over, with a great fire or new streets cut through it near the end.

## Where to start

After the oasis and the caravan city, the **Greek hill town** is the smallest step. It reuses the courtyard plots and the planned grid from the Roman scenario, and the hill site is needed by other cultures too. It also needs a second centre and stepped streets (see `backlog.md`). The **Egyptian then Ptolemaic** pair adds the most new mechanism (annual flood, rising ground, two peoples at once), so it is best left until the hill site and the second centre exist.

## Open questions

- Should the Aztec and Maya be one culture file with two variants, or two cultures?
- How should two peoples share a town at once? A first version is sprint 1c's last task: two cultures, shared streets and plot form, and quarters that form because people settle near their own.
- For the city core, how much of the outside city should press on the map: a fixed weight at each edge, or one that grows over time?
- Is a town that never fills its ground (Maya) still a town for this generator, or a settlement-generator case (`ideas/settlement-generator.md`)?
