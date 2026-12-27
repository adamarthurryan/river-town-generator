# Generalizing the river town: more agents, cultures, periods and places

Dec 26, 2026

## The idea in brief

The river town grows one kind of place: a medieval northwest European town at a ford, from 1000 to 1750, built by households and one ruler. That story is spread through the code as year numbers, weights and named methods.

To grow other towns, three things need to come out of the code and into data:

- **Who builds,** and what each of them wants. Today: households, a ruler and accident.
- **When and where in culture** the town is. Today: dates such as 1180 and 1400 stand in for technology, law and taste.
- **What the ground offers.** Today: one river, one planted bluff, and rock that nothing reads.

The method stays the same. Maps are redrawn by agents who ask questions of them, every feature keeps its dates and maker, and the plan is what the history leaves behind. What changes is that the agents, the questions and the eras become things a data file can describe.

This document looks at what the code assumes now, then at each of the three directions, then at the changes to the code that would open all three, in an order that keeps something visible at each step.

## What is fixed today

Most of the generator is already general: the record, the slow and fast maps, the traffic loop, the plot frames, and the export. The fixed parts are fewer than they look, but they sit in the middle of the loop.

| Assumption | Where it lives | What it stops |
| --- | --- | --- |
| Map size and cell size are constants | `W, H, C` in `rivertown/land.py` | Larger regions, finer plans |
| There is one river, and a bluff is placed near it on purpose | `Land._river`, `self.bluff` in `land.py` | Coasts, confluences, hill towns, passes, oases |
| The rock map is computed but nothing reads it | `self.rock` in `land.py`; `Town.build` picks stone by date and nearness only | Towns that look like their geology |
| Calendar years stand in for eras | `town.py`: traffic growth from 1000, stone from 1180, upper floors after 1250, merging after 1330 | Any other period, or the same period at another pace |
| Growth is one S-curve to a fixed ceiling | `rules.json`: `max_houses`, `growth_mid`; `Town.run` | Decline, plague, booms, abandonment |
| Household needs are one hand-tuned formula | `Town.score` | Other agents, other motives, cultural differences in what a good site is |
| Events are data in name only | `events.json` lists them, but each needs a `do_<id>` method | New events without new code |
| Only the ruler can take land, and always wins | `Town.clear` | Negotiation, law, rival powers |
| Plots are street-front strips | `Frame`, `make_slots` | Courtyard houses, compounds, planned grids, cul-de-sacs |
| The checks test one story | `Town.check`: every event must happen, a wall, a fire, 260 plots | Any history that is good in a different way |

The pattern is that the code mixes three things: the mechanics (how a plot is cut, how traffic is counted), the content (what a market is, when stone arrives), and the calibration (the numbers that make this one town look right). Generalizing is mostly about separating the second and third from the first.

## 1. More agents and motivations

### Agents as scorers and builders

Each agent in the current code does the same two things: it scores places on the map, and it makes something at the best one. Households score street-front slots in `Town.score`; the ruler scores hill sites in `do_hall`; lanes score unreached land in `Town.lane`.

So an agent can be described in data as:

- **Needs:** a weighted list of fields it reads, such as traffic, distance to the centre, slope, flood risk, or nearness to its own kind.
- **Project:** what it builds when it acts, from a small set of shapes the code knows (a plot and house, a compound, a street, an enclosure, a clearance).
- **Power:** what it can take from others, and how.
- **Pace and trigger:** how often it acts, and what has to be true first.
- **Effects:** which fields its buildings change for everyone else.

The last one is what makes agents interact through the maps rather than by calling each other, which is the principle the dungeon design states as "systems meet only in the shared world".

```json
{"id": "tanner", "kind": "household", "share": 0.04,
 "needs": {"water": 2.0, "downstream_of_centre": 1.2, "traffic": 0.3, "nuisance": 0, "land_value": -1.0},
 "project": {"type": "plot", "building": "workshop", "yard": "vats"},
 "emits": {"nuisance": {"radius": 60, "strength": 1.0}},
 "power": "buy"}
```

### Fields: the shared language

The household formula already reads six fields: travel distance to the heart, road flow, slope, flood, neighbours and whether a slot is inside the wall. Naming these and putting them in one place lets any agent use them, and lets agents write new ones.

| Field | Made by | Read by |
| --- | --- | --- |
| Travel distance to the centre | `survey()` today | Almost everyone |
| Traffic | `traffic()` today | Shops, inns, households |
| Slope, flood, height | `Land` today | Everyone |
| Land value | Traffic, centrality and neighbours, smoothed | Rich and poor households in opposite ways |
| Nuisance | Tanners, butchers, dyers, later factories | Rich households avoid it, poor ones accept it |
| Sanctity | Churches, shrines, cemeteries | Religious houses, burials, pilgrims |
| Prestige | Halls, palaces, big houses | Rich households, institutions |
| Defence | Walls, high ground, water | Rulers, refuge seekers |
| Water access | River, springs, wells, the water table | Mills, dyers, breweries, everyone in dry places |
| Fire risk | Timber density and crafts that use fire | Rulers who pass building laws |

Once land value and nuisance exist, the social map of the town can emerge without being drawn: rich streets near the centre and upwind, crafts downstream, the poor on the flood land and outside the gate.

### Agents worth adding

| Agent | Motive | What it does to the plan | What it needs from the code |
| --- | --- | --- | --- |
| Church or temple | Presence, centrality, income | Takes a large plot near the heart early, then a churchyard that blocks building for centuries | A compound project; a sanctity field |
| Religious house | Seclusion, then land | Settles at the edge, is surrounded by growth, later dissolved and its site reused | A seclusion need that the town's growth defeats |
| Craft trades | Profit, with physical needs | Tanners and dyers downstream, mills on a head of water, smiths at the edge | Water and nuisance fields; a share of new households |
| Merchants | Profit from trade | Quays, warehouses and long plots on the waterfront | A waterfront project; trade traffic separate from local traffic |
| Guild or commune | Self-rule, regulation | Guildhall on the market; building rules that change plot sizes | Power through law rather than force |
| Rival lord or bishop | Control | A second core with its own market, so the town grows from two seeds and fuses | More than one ruler; a heart per ruler |
| Developer | Rent | Plants whole streets or a grid at once, often on bought fields | Projects larger than one plot |
| The poor and migrants | Shelter at any price | Fill flood land, yards and the space outside the gate | Low thresholds; acceptance of bad fields |
| Garrison | Security | Citadel, barracks, cleared ground in front of walls | A no-build zone that a ruler enforces |
| Nature | Nothing | Floods, a river that moves, a silted harbour, fire, plague | Events driven by the land and the population, not the calendar |

### Motives and obsessions

The dungeon design gives each culture one or two motives pushed to extremes, and lets leaders lay a short-lived obsession over them. The same works here, as weights on the needs above:

- A **pious** ruler adds weight to sanctity, so the church gets the best site and the hall the second.
- A **planner** ruler builds straight streets and grids, which leave the clearest marks of a reign.
- A **mercantile** commune weights traffic and waterfront over defence, and may never build a wall at all.

A leader is then a record with a start, an end and changes to some weights, which the loop applies like any other layer.

### Resolving conflicts

Today `clear()` gives the ruler any land it asks for. A more general rule lets each agent use one of a few means: **buy** (pay over the land's value), **take** (by force or right, with a cost in goodwill), **petition** (wait for a ruler or council), or **creep** (a household moving into a lane a little at a time). Which means work, and at what cost, belongs to the culture. That is what separates a town where the ruler cuts a straight street through houses from one where the street has to bend around them.

## 2. Cultures and historical periods

### Separate the clock from the era

The calendar years in `town.py` stand for things that happened at about that time in one region: carts got heavier, stone became affordable, plots began to merge. Replacing each year with a named state makes the same mechanics run in any period.

| Today | In general |
| --- | --- |
| Stone share rises from 1180 | `material.stone.cost`, set by technology, wealth and what the rock offers |
| Upper floors after 1250 | `building.max_floors`, set by the era |
| Plot merging after 1330 | `plot.merge_rate`, set by the land market |
| Through traffic grows from 1000 | `trade.volume`, set by the era and by events |
| The wall comes down because of cannon | `defence.wall_obsolete` becomes true when artillery arrives |

Eras then become layers, in the shape the dungeon design already proposes: a start and end, what they change, and the marks they leave.

```json
{"id": "artillery", "kind": "technology", "start": 1450, "spread": 120,
 "sets": {"defence.wall_obsolete": true, "defence.forms": ["bastion"]},
 "marks": "Old walls are either rebuilt low and thick, or pulled down"}
```

The `spread` matters: a layer arrives at different times in different places, which is how the same technology reads differently in two towns.

### Cultures as bundles of data

A culture sets defaults for everything a town needs that the land doesn't decide. Most of these already exist as numbers or methods; the bundle just gathers them.

| Part of the culture | What it sets | Where it lives today |
| --- | --- | --- |
| Plot form | Strips on the street, courtyards, compounds, planned lots | `Frame` and `make_slots` |
| Street form | Through streets, dead-end lanes, a planned grid, an axis | `lane()`, `roads.py` |
| Agents and weights | Who builds, what each wants | `score()` and the `do_` methods |
| Land holding | Who owns the ground, and who can take it | `clear()` |
| Building types and materials | What is built, from what, how tall | `build()`, `rules.json` |
| Events and layers | What can happen, and when it is possible | `events.json` |
| Names | Towns, places, gates, streets | `names.json` |
| Checks | What makes a history worth keeping | `check()` |

Some contrasting bundles show what each would push on the code. Each needs research before it is built; these are sketches of what differs, not descriptions to rely on.

| Culture or period | What differs most | What it asks of the code |
| --- | --- | --- |
| Medieval northwest Europe (today) | Strip plots, ruler and households, a wall and its later removal | Nothing new |
| A planned Roman town | Grid and walls first, laid out by a ruler in one act; then centuries of decay and reuse | A ruler that builds before households; reuse of an old plan by later people |
| A courtyard-house city, such as a traditional Middle Eastern or North African medina | Inward-facing houses, privacy over frontage, dead-end lanes, religious endowments holding land | A courtyard plot form; a privacy need; lanes that end |
| A planned imperial capital, such as a Chinese walled city | Orientation to the compass, nested walls, wards, a ruler's axis | Planning by rule before settlement; enclosures within enclosures |
| A frontier or railway town | A survey grid that comes before the people; the station as the heart | A pre-drawn plot map; a destination that arrives mid-history |
| An industrial town, 1780 to 1900 | Mills on water, then on coal; terraces built by developers; canals and railways that cut through everything | Developers; large projects; infrastructure that ignores old plots |
| A water town, such as a delta town with stilt houses or canals | Water as the main road; boats, not carts, set traffic | Traffic on water; plots that front a canal |

### Succession: one place, many cultures

The strongest test of the dungeon design is a goblin reoccupation: two styles in one space. The town version is a conquest or a collapse that swaps the culture partway through. A Roman grid, abandoned, then resettled by people who build strips along the old main street and ignore the side streets, then cut through by a railway, would give a plan with three readable layers.

This needs little beyond the above: a culture is a layer too, with a start and end, and an event can end one and start another. What carries over is whatever the new culture's agents choose to reuse, scored the same way as everything else: an old wall is a ready foundation, an old amphitheatre a ready ring of houses.

## 3. Environments: terrain, geology and resources

### From one river to a set of site kinds

`Land` builds one landscape: a valley with a river through it and a bluff placed near the river "where a ruler would notice". The crossing is then found by scoring. A general version keeps the scoring and drops the planting: a site kind decides the shape of the land, and the generator finds the good places in it.

| Site kind | Terrain | The heart is | Main pressures |
| --- | --- | --- | --- |
| River crossing (today) | Valley, one river | The ford, then the bridge | Traffic between banks |
| Confluence | Two rivers meeting | The point between them | Defence, two sets of traffic |
| Harbour or estuary | Coast, tide, a river mouth | The landing | Silting, storms, trade by sea |
| Hill town | Isolated hill in open land | The summit | Defence, water, steep plots |
| Pass or gap | Two ranges, one way through | The narrowest point | Tolls, one long street |
| Spring or oasis | Dry land, one water source | The water | Water share, shade, courtyards |
| Mine or quarry | Hills with a known resource | The mine head | Boom and bust |
| Lake shore | Flat shore, marsh | A dry rise by the water | Flood, fishing, mills on the outflow |

Each kind is a recipe for the slow maps that `Land` already holds (height, water, rock, flood, wood) plus a list of edge destinations and their weights. The rest of the generator reads those maps the same way.

### Geology the town can see

The rock map exists and the viewer can show it, but no agent reads it: `build()` chooses stone by date and distance from the centre. Using it is the cheapest change in this document with the largest visible effect.

Each rock layer gets properties in a data file:

```json
{"id": "limestone", "buildable": 0.9, "quarry_cost": 1.0, "soluble": true, "aquifer": true, "soil": "thin, good pasture"},
{"id": "clay",      "buildable": 0,   "brick": true, "fuel_needed": 1.0, "aquifer": false, "soil": "heavy, wet arable"}
```

Then the town reads them:

- **Materials come from the ground.** A household builds in stone if a quarry is close and stone is affordable in its era, in brick if there is clay and fuel, in timber if there is wood, in earth if there is none of these. Two towns with the same history but different rock look different, which is exactly what the MVP's second test asks.
- **Quarries are agents' projects.** They open on outcrops of good stone, leave pits on the map, and are the join with the dungeon generator, as the settlement document already proposes.
- **Water follows the rock.** Wells work where the water table is shallow; springs appear where a permeable layer meets an impermeable one at the surface. In a dry site kind this decides where the town is at all.
- **Soil decides the fields.** The countryside in `export.py` clears woods by distance alone. Soil from the rock below would decide what is ploughed first, what stays pasture, and what stays wood.

### Resources as data

A resource needs four things: where it occurs (a rule over the slow maps), who extracts it (an agent), what that leaves on the map, and what it does to the town (material, trade, wealth).

| Resource | Occurs | Extracted by | Leaves | Effect on the town |
| --- | --- | --- | --- | --- |
| Building stone | Outcrops of a buildable layer | Quarrymen | Pits, later ponds or cellars | Stone houses, walls |
| Clay | Clay layers near the surface | Brickmakers | Pits, kilns | Brick houses, kilns as nuisance |
| Timber | Woods | Everyone | Clearings | Timber houses; when it runs out, a shift to stone or brick |
| Ore | Veins in a set layer | Miners | Shafts, spoil heaps | A boom, a mine head as a second heart |
| Salt | Springs or seams | Salt boilers | Pans, a market | Trade traffic out of proportion to the town |
| Water power | Fall in a river | Millers | Weirs, leats, mills | Mills as fixed points; industry later |
| Fish and tide | Coast, estuary | Fishers | Quays, drying grounds | A waterfront district |

Resources also set trade. An edge destination in `roads.py` has a weight; a resource the town exports adds a destination, or raises the weight of the one it goes to. A salt town is a crossing with more traffic than its size explains.

### A landscape that changes

The land is the slowest map, but not fixed. Some of its changes are what make old towns odd, and each is a rule over the land rather than a scripted event:

- **Rivers move,** leaving a quay inland and a street that follows the old bank.
- **Harbours silt,** and trade moves to a new port downstream.
- **Woods run out,** which raises the cost of timber and pushes building into stone or brick.
- **Floods follow height,** so a flood event takes the low plots, not a chosen district.
- **People dig,** and quarries, cellars and ditches change the ground under later builders.

### Scale

`W`, `H` and `C` are global constants, and `survey()` runs a full cost-distance pass over the grid every few steps. A larger place, or a city of several cores, needs these to be per-world settings. A regional level above the town is out of scope for this project (see [DECISIONS.md](../DECISIONS.md)); the outside world stays as weighted destinations on the map edge.

## Changes to the code

None of this needs a new language for content. The code keeps a small set of verbs; the data says which to use, where and with what weights.

| Verb | Today | Parameters from data |
| --- | --- | --- |
| Settle a plot | `claim()`, `plot()` | Plot form, size, needs |
| Build | `build()` | Building type, material rules, floors |
| Cut a street | `lane()`, `add_road()` | Who may, how straight, through or dead-end |
| Enclose | `do_wall()` | Shape rule, gates, what is kept out |
| Found a compound | `do_hall()`, `do_market()` | Size, shape, siting needs |
| Clear | `clear()` | Who may, by what means |
| Damage | `do_fire()` | Spread rule, what resists it |
| Depopulate | none | Share lost, which plots empty first |
| Start or end a layer | none | Any layer: era, leader, culture |

Events then become data: a precondition over the town's state (population, layers in force, fields, what has already happened), one or more verbs with parameters, and a log line. The existing six events can be rewritten in this form first, so the river town stays the same while the code changes under it.

### Build plan

Each step keeps the current town working, and ends with something visible.

1. [x] **A scenario file.** Move map size, dates, rules, names and the event list into one file that `generate.py` takes. Done when the current towns come out the same from it. *The file later split into a site and a culture that any scenario can combine.*
2. [x] **Geology in the buildings.** Give rock layers properties and let `build()` choose material from them. Done when moving the rock tilt changes which streets are stone. *Rock leans on the choice rather than deciding it, with brick as a third material.*
3. [x] **Fields in one place.** Name the fields `score()` reads and move its weights into the scenario. Done when the same town comes out, and changing a weight in data changes it. *The choice of centre, new lanes and the hall kept scoring of their own in code.*
4. [x] **One new agent.** Add a church as a compound with a sanctity field, defined only in data. Done when it takes a site near the heart and later plots avoid its yard. *Church size, price and spacing are data too, and more churches come with growth.*
5. [x] **Eras instead of years.** Replace each year literal with a layer setting. Done when shifting every layer by 300 years gives the same town at a different date. *Each era reaches a town in its own year, so two towns differ.*
6. [x] **Events from verbs.** Rewrite the six events as data over the verbs. Done when a new event, such as a plague, needs no new method. *Every event became optional, and any history that can be read is accepted.*
7. [x] **Nuisance and land value.** Add tanners and the two fields. Done when crafts gather downstream without being placed there. *Tanners gather downstream; dyers only partly do, and were left so.*
8. [x] **A second plot form.** Add courtyard plots and dead-end lanes. Done when a scenario using them gives a plan that reads as a different kind of town. *It became a modelled place, a North African medina, with shops and gated lanes.*
9. [x] **A second site kind.** Add a harbour or a hill town. Done when a ruler's hall and the market land in sensible places without being planted. *A harbour, for both cultures, on a coast that silts up or is lost.*
10. [x] **Succession.** Let an event end one culture and start another. Done when a planned grid, abandoned and resettled, still shows in the later plan. *A Roman grid, empty for about four centuries, then the river town. In 52 towns, 22 to 61% of its street length is in use in 1750 (chance: 3%). Lost streets show in plot edges only a little.*

Steps 1 to 3 change nothing a user can see in the current towns, which is the point: they prove the refactor before anything new is added.

### Checks per scenario

`check()` rejects histories that miss any event, fall short of 260 plots, or lack a big enough fire. Those are tests of one story. Each scenario should bring its own checks, and a few general ones can hold for all:

- The plan has a readable oldest part.
- At least one feature outlived its cause (a street on a wall line, a plot shape from a field).
- No agent got everything it wanted.

## What stays the same

- **The record.** Start, end, maker, cause and `replaces` already fit any agent and any era. New makers are new strings.
- **Slow and fast maps.** Geology and water change over ages, plots over centuries, buildings over decades, in any culture.
- **Traffic as the main feedback.** Only what carries it changes: carts, boats, rail.
- **The export and the viewer.** New feature kinds need a colour and a layer switch; the date slider needs nothing.

## Open questions

- [ ] How many agents can a town hold before the plan reads as noise? The settlement document asks the same about conflict; three or four kinds at once is a guess.
- [x] Where is the line between data and code? Plot forms, site kinds and verbs are code; who builds, what they want, when, and what happens are data. Two scratch scenarios, a medina taken over by the river-town people and the reverse, ran without new code.
- [ ] How do we tune many scenarios? Every new culture brings numbers like the ones `rules.json` already needed, and seeds that pass for one may fail for another.
- [ ] How carefully must real cultures be modelled? A sketch that reads well may still misrepresent a real place. Invented cultures built from the same parts may be safer for play, with real ones as references.
- [x] Is the regional level part of this project? No: out of scope.
- [ ] Should eras and leaders share the dungeon generator's layer format from the start, so the two projects converge on one schema?
