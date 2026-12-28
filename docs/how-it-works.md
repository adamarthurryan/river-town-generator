# How the town generator works

The generator grows one invented town over several centuries. It takes a **seed** (a whole number) and a **scenario** (a set of TOML files that say what kind of land and what kind of people), runs the town turn by turn, and writes every road, plot, building and event it ever made to one JSON file. Each record in that file has a start year and an end year, so the town in any year is just the records alive in that year.

This document covers the Python generator in `rivertown/`, the scenario files in `scenarios/`, and the file it writes. The viewers in `web/` are not described here.

**Contents**

1. [The big picture](#1-the-big-picture)
2. [Rule sets: scenarios, sites, contexts and cultures](#2-rule-sets-scenarios-sites-contexts-and-cultures)
3. [A river town, grown step by step](#3-a-river-town-grown-step-by-step)
4. [The land](#4-the-land)
5. [The first roads and the heart](#5-the-first-roads-and-the-heart)
6. [The turn](#6-the-turn)
7. [Algorithms in detail](#7-algorithms-in-detail)
8. [Events and their verbs](#8-events-and-their-verbs)
9. [Coasts, planned towns, and one people after another](#9-coasts-planned-towns-and-one-people-after-another)
10. [The output file](#10-the-output-file)
11. [Making the pictures](#11-making-the-pictures)

---

## 1. The big picture

### Three ideas

1. **Nothing is deleted.** `Town.add()` creates a record with `start` set to the current year and `end` empty. `Town.close()` sets `end` and a `why`. A record that takes over from others lists them in `replaces`. A plot that changes shape keeps its old outlines in `was`. The whole history is in the records, and "the town in 1400" is a filter on dates.
2. **Agents read fields, and the scenario weighs them.** Everyone who chooses a place (a household, a tanner, a church, a fire looking for somewhere to start) scores the candidates with a weighted sum of named *fields*: walking distance to the centre, slope, flood risk, traffic, nuisance, and so on. The shape of each field is code in `fields.py`; the weights are data in the scenario. Changing what people want means changing numbers in a TOML file.
3. **Every record has a maker and a cause.** The maker is who did it (`travellers`, `household`, `households together`, `ruler`, `the parish`, `accident`, `time`...). The cause is a plain sentence, such as "Frontage on a busy street" or "Cleared for the market place". These are written for a person reading the map.

### Two speeds of map

- **Slow maps** (`land.py`): height, water, rock, flood land and a cost of crossing each cell. They are made once from the seed. Only the land itself changes them, by nature or because people ask (silting, filling, land lost to storms), and it tells the town with a report ([section 4](#4-the-land)).
- **Fast maps** (`town.py` and the verb modules): roads, plots, buildings, compounds, walls. These change every turn.

Agents never read the slow arrays directly. They ask `Land` questions with the same names on every kind of site: `slope(x, y)`, `wet(x, y)`, `side(x, y)`, `sources(prop, x, y)`, `route(a, b, cost)`, `ways_in()`. That is what lets one town loop run on a river valley or on a coast.

### Modules

```mermaid
flowchart LR
    G[generate.py<br/>command line] --> S[scenario.py<br/>combine and check]
    S --> TOML[(scenarios/*.toml<br/>sites/, cultures/ and contexts/)]
    G --> T[town.py<br/>Town: the turn loop]
    T --> L[land.py<br/>River, Harbour]
    T --> R[roads.py<br/>places and tracks]
    T --> F[fields.py<br/>fields and scores]
    T --> O[people.py<br/>who builds, and how]
    O --> P[plots.py<br/>Strips, Courtyards]
    O --> Y[layers.py<br/>eras and settings]
    T --> OU[outside.py<br/>what the site and the context bring]
    OU --> Y
    S --> M[mechanisms.py<br/>words and settings needed]
    T --> E[events.py<br/>when, and the verbs]
    E -.verbs.- SH[shore.py]
    T --> LO[losses.py<br/>ground that is gone]
    LO --> SH
    E -.verbs.- PL[plan.py]
    E -.verbs.- PA[past.py]
    G --> X[export.py<br/>countryside and JSON]
    X --> J[(web/*.json)]
```

| Module | What it holds |
| --- | --- |
| `generate.py` | Reads the seed and options, loads the scenario, runs `Town`, rerolls if asked, calls `export`, prints the log |
| `rivertown/scenario.py` | Puts a culture together for its land, lays a scenario over its site, culture and context, adds the peoples who come later, and runs every module's `check` |
| `rivertown/land.py` | `Land` and its two kinds, `River` and `Harbour`: the slow maps, where the town starts, the questions agents ask, and what nature does each turn (`turn`), with its reports |
| `rivertown/roads.py` | `destinations` (named places on the map edge), `lead` (trade routes that take those places), `tracks` (roads worn between them), `smooth` |
| `rivertown/town.py` | `Town`: the record, roads and slots, walking surface, traffic, households, trades, compounds, shops, lanes, ageing, the loop and the final check |
| `rivertown/plots.py` | `Frame` (the four corners of a plot) and the two plot forms, `Strips` and `Courtyards` |
| `rivertown/fields.py` | Every field, the weighted score, emitted fields, land value |
| `rivertown/people.py` | `People`: one people's tables, what is drawn for them in this town (its name, eras, fates of events, size), and when they held the place. `Town.peoples` lists them, `Town.people` builds now, `Town.coming` are still to come |
| `rivertown/layers.py` | `Layers`: the value of a setting at a date |
| `rivertown/outside.py` | `Outside`: the events and layers of the site, or of a context with its trade routes, which outlive a change of people |
| `rivertown/mechanisms.py` | Which words and settings each part of the generator reads, the neutral value of each setting, when each part is on, and the check on `[texts]` |
| `rivertown/roles.py` | The roles a feature that stands can have, and the check on them |
| `rivertown/events.py` | `Fate` (whether and when an event can happen), `happen`, and the general verbs |
| `rivertown/shore.py` | The town's side of a moving coast: quays, the landing in use, how well each way in serves the town (`access`), and the verbs `quay`, `silt`, `drown` |
| `rivertown/losses.py` | What becomes of a town when ground goes from under it, on any site: `take`, for `Town.lost_ground` |
| `rivertown/plan.py` | Towns laid out in one act: `lay_grid`, `wall_grid` |
| `rivertown/past.py` | Towns that empty, ruins and old streets, and the change of hands: `dwindle`, `succeed` |
| `rivertown/shapes.py` | Small geometry helpers: largest piece, exact unions, building footprints |
| `rivertown/export.py` | Woods and fields round the town, then the JSON file |

`events.py` holds a registry, `VERBS`. The modules `shore`, `plan` and `past` add their verbs to it when imported, so a scenario can name any verb from any of them.

### Who reads the data

Only the loader (`scenario.py`, `mechanisms.py` and each module's `check`), `people.py` and `outside.py` read the scenario's tables. `Town.__init__` hands them out and keeps none:

| Asked of | What | How |
| --- | --- | --- |
| The people who build now | Plots, streets, lanes, agents, materials, growth, words | `T.people.streets['cut']`, `T.people.word('lane')` |
| A thing that stands | The form of its plot, the people who made it | `p['form']`, `T.peoples[e['people']]` |
| The site and the context | When their layers reach this town, and which of their events have happened | `T.site`, `T.context` |
| The town | A setting at the present, with the layers of people, site and context, the rules of the dead ends that stand, first and last year | `T.now('trade.volume')`, `T.dead_ends`, `T.time` |
| The land | Size, climate, water, rock, ford, how long new ground takes to dry. It reads its own tables once, while it is made | `T.land.water`, `T.land.drains` |

`tests/test_structure.py` fails if anything else reads them.

### Mechanisms

A **mechanism** is a part of the generator that reads words (`[texts]`) or settings. It says which, gives each setting a neutral value, and says when it is on. Every verb is one, and declares its words where it is registered. The others are in the table `OTHERS` in `mechanisms.py`:

| Mechanism | On when | Words | Settings, with the neutral value |
| --- | --- | --- | --- |
| trade routes | the context has them | | `route.<id>.weight` 1 |
| every town | always | `plot_first`, `plot_busy`, `lane`, `lane_cut` | `trade.volume` 1, `building.max_floors` 1 |
| building houses | always | | `material.<name>.pull` 0 |
| the founding of a town | these are the first people | `founded`, `founded_note`, `track` | |
| splitting plots | `[plots] split_over` is given | `split` | |
| joining plots | the setting, or a layer that sets it, is not neutral | | `plot.merge_rate` 0 |
| rooms over lanes | the same | `cover`, `cover_use` | `lane.cover_rate` 0 |
| dead ends | there is a `[lanes.closed]` | `plot_closed` * | |
| a place to trade | an event or a compound gives the role `trade` | `plot_market` * | |
| trades that open a lane | an agent has `lane` | `lane_trade` | |
| gates opened later | the word `gate_later` is given | `gate_later`, `postern` | |
| old streets used again | the word `lane_old` is given | `lane_old` | |
| the verbs `enclose` and `wall_grid` | an event uses them | `gate`, `gate_cause`, `postern`, `postern_cause`, `plot_outside` * | `wall.worth` 1 |
| the verb `wall_street` | an event uses it | `plot_ring` * | |

The loader refuses a scenario without a word that something needs, and names what needs it. A word nobody reads is refused as unknown. A word for something that is off may stay. A setting that is left out has its neutral value.

Words with a * are read for as long as the thing stands, by whoever holds the place then. So a later people needs them if any people before them had the mechanism.

`tests/scenarios/test_mechanisms.py` listens to every question while small towns grow, and fails if a word or a setting is read that nothing declares.

### Roles

What stands on ground of its own is of two sorts. **Compounds** (`Town.compounds`) are founded by agents or laid out with a planned town. **Landmarks** (`Town.landmarks`) are put up by events: today a hall or a market. Code never asks for a hall or a market. It asks `T.with_role(role)`, which gives the landmarks and compounds that stand and have the role, oldest first. The data gives the roles, in `roles` on the verb or the compound's agent, and they are written on the record, so they outlive a change of people.

| Role | Meaning | Who asks |
| --- | --- | --- |
| `apart` | Lanes keep 52 m from the point it was laid out round | `lane_ground`, for `lane`, `way`, `nook` and `cut` |
| `enclosed` | A new wall takes it in, if it is within 130 m of the houses to be walled | `events.round_houses` |
| `shops` | It holds cells that shop trades rent. Each cell knows whose it is (`of`) | `Town.hold`, `Town.let` |
| `trade` | It is closed when the town is empty and nobody comes to trade. While one stands, new plots may give it as their reason, and a heart that loses its ground moves near it. If it is lost, its event may found it again | `past.finish`, `Town.claim`, `Town.move_heart`, `events.again` |

The loader refuses a role that is not in the table (`roles.py`), or that the thing cannot have: an open square has no room for shops, and lanes cannot keep away from a market made of streets. A verb that puts up a landmark takes `most`, how many of its kind may stand at a time (1 if left out). `T.lose(record, why)` ends a landmark or a compound, with its buildings and shops. Lanes go round a hall whatever its roles, and may cross a market (`open` on the record).

### Seeds and random streams

Each part of the run draws from its own stream, `numpy.random.default_rng([seed, k])`. Adding an event, or moving a river, then disturbs as little else as possible.

| k | Used for |
| --- | --- |
| 1 | Hills, rock tilt, woodland and roughness noise |
| 2 | The river's course, or the coastline |
| 3 | The town's name and the outside places (with a third number for each later people) |
| 5 | The town: slots, houses, materials, ageing |
| 6 | Compounds (churches, mosques...) |
| 7 | When each layer arrives, keyed by the layer's id (with a third number for the layers of later people, and of a context that comes with them) |
| 8 | Each event's fate, keyed by the event's id (the same) |
| 9 | Trees and fields in the export |
| 10 | The town's final size |
| 11 | Which way the river runs |
| 12 | Each household's means, bids for plots |
| 13 | Lanes: dead end or through street |
| 14 | Woods that grow back between peoples |
| 15 | Each trade route's weight, name, and the way it leads if it may take any side, keyed by the route's id (with a third number for a context that comes with later people) |

`--river 150` moves the river with stream 2 unchanged and leaves the hill noise (stream 1) as it was. `--tilt` sets the direction the rock layers rise towards; the direction is still drawn from stream 1, so the rest of the land stays the same.

### Rejection

Two things may fail, and they are kept apart. If the **generator** fails, there is no town to look at: `Reject` is raised when there is no dry ground to start on, or when a lane crosses open water (`Town.check()`, at the end). If the **town** fails, that is a history like any other: it is kept, written and shown, however few people are left.

`generate.py` prints the number of households at the end. With `--at-least N` it stops, and writes nothing, if there are fewer. With `--reroll` it tries the next seed instead, and says what was wrong with the last one.

---

## 2. Rule sets: scenarios, sites, contexts and cultures

All behaviour that differs between towns is data. A **scenario** is one TOML file that names three parts:

- a **site**: what kind of land (`scenarios/sites/river.toml`, `dry-valley.toml`, `harbour.toml`), its climate, its rock and what nature does there, but no people
- a **culture**: who builds and how (`scenarios/cultures/northwest-europe.toml`, `maghreb.toml`, `roman.toml`), with forms for different lands, and perhaps **traditions** it shares with others (`scenarios/traditions/`)
- a **context**: the first and last year, and what comes from outside, whoever lives there, such as trade, rule, war and plague (`scenarios/contexts/medieval-europe.toml`, `medieval-maghreb.toml`, `roman-west.toml`). It may be left out if the scenario has a `[time]` of its own

and adds what is about that town alone: map size, its name, and dates that belong to this pair, such as those of storms.

| Scenario | Site | Culture | Context | Years |
| --- | --- | --- | --- | --- |
| `rivertown` | river | north-west Europe | medieval Europe | 1000 to 1750 |
| `harbour` | harbour | north-west Europe | medieval Europe | 1000 to 1750 |
| `medina` | dry valley | Maghreb | medieval Maghreb | 800 to 1900 |
| `medina-harbour` | harbour | Maghreb | medieval Maghreb | 800 to 1900 |
| `roman-grid` | river | Roman, then north-west Europe | Roman west, then medieval Europe | 50 to 1750 |

### How the parts are combined

`scenario.combine()` lays the site over the culture, the context over those, then the scenario file over all (`lay()`):

- tables merge key by key; any other value, and any plain list, replaces the old one
- `[[events]]`, `[[layers]]` and `[[routes]]` merge entry by entry, matched on `id`. A new `id` is added at the end, or in front of the entry named in `before`. A new agent can use `before` too
- no two parts may set the same key, or hold an event, a layer or a route with the same `id` (`apart()`). The scenario file may change anything
- each kind of file holds only what belongs to it (`HOLDS`), and anything else is refused by name. A context has `[context]` with a `title`, `[time]`, `[[layers]]`, `[[events]]` and `[[routes]]`; a site has `[site]`, `[rock]`, `[traffic]`, `[[layers]]` and `[[events]]`
- the loader writes on every event and layer the `part` it came from: `culture`, `site`, `context` or `scenario`. One that the scenario only changes keeps its part. The saved file and the viewer show it. A route is always the context's, also one that the scenario adds
- there is one list of events, in the order culture, site, context, scenario, but for `before`. Each turn they are tried in that order

**No event names another part.** `after` and `layer` may only name an event or a layer of the event's own part, and the scenario counts as a part of its own. Across parts, an event asks about the state of the town ([section 8](#8-events-and-their-verbs)), so any parts can be put together. The loader refuses the rest, and says which part holds what was named.

`scenario.load()` then runs each module's `check()`. Every unknown table, key, field name, verb, parameter, word or setting stops the run with a message naming it and listing the valid ones. A field or verb that needs something the site lacks (`downstream` needs a river; `quay` needs a sea) is refused by name, using the `offers` set on each kind of `Land`.

### Traditions and forms

A culture is put together before it meets the other parts (`read_people()`). Later pieces go over earlier ones, by the rules above:

1. **The traditions it `uses`**, a list of paths from its own file. A tradition is a file with `[tradition] title`, and otherwise what a culture may hold, but no `uses`, no forms and no `[culture]`. Two traditions may not set the same thing. What is in one may be incomplete, since only the whole is checked.
2. **Its core**: what these people do anywhere. It may change any detail of its traditions.
3. **Its forms**, tables `[on.<land>]`: what these people do where the land offers that. The lands are what the kind of site offers (`river`, `sea`) and its climate (`green`, `dry`). A form holds what a culture may hold, and may use traditions of its own, which are laid just under it. Two forms that both apply may not set the same thing.

All this counts as the culture's (`part`). The other parts may not set what any of these pieces sets, and the message names the piece.

| Tradition | Used by | Holds | The culture adds |
| --- | --- | --- | --- |
| `islamic-town` | Maghreb | Great mosque, neighbourhood mosque, bathhouse, funduq: buildings, needs, words | Households to each, which way mosques face, names |
| `waterside` | The `[on.sea]` of north-west Europe and the Maghreb | Merchant, fisher, shipwright: needs | Share, titles, houses, reasons |

The scenario may change `[site] climate`, and that counts before the forms are chosen: `medina-harbour` makes the shared coast dry. People who come later have their forms for the land the town stands on, whichever way they are named.

`[culture] lands` lists the lands a culture was written for. Where the site offers something else, the loader warns and goes on. It still stops if something is missing, such as names of places overseas (`[names] sea`) for people who never had a coast.

### What a culture holds

| Table | What it sets |
| --- | --- |
| `[growth]` | `max_houses` (a range; each town draws its size), `mid` and `width` of the growth curve |
| `[plots]` | The plot form (`strips` or `courtyards`), widths and depths, when plots split and join, what sheds in back yards are made of |
| `[streets]`, `[lanes]` | Setbacks, street widths by grade, when and how lanes are cut; `[lanes.closed]` for dead ends |
| `[agents.*]` | Who chooses places, and the field weights each uses (`needs`) |
| `[land_value]` | The fields that make land dear |
| `[settings]`, `[[layers]]` | Settings that change with the times, and the eras that change them |
| `[materials.*]` | Building materials: what rock they need, how far it can be carted, how long houses last |
| `[[events]]` | What may happen to the town, when, and the verbs that carry it out |
| `[texts]`, `[names]`, `[country]` | Every word the records use, names, and how the fields round the town look |
| `uses`, `[on.*]`, `[culture]` | Its traditions, its forms, and the lands it knows |

**Agents** come in four kinds, by `project`:

- `household`: everybody without a trade. Has `needs`, a `lean` (what the rich want more of and the poor less), `few_rich` and `bidders`.
- `plot`: a trade such as a tanner. A `share` of the households, with needs of its own, perhaps a yard building, fields it gives off (`emits`), and options to open its own lane (`lane`) or buy out poorer neighbours (`buys`).
- `compound`: one large plot with fixed buildings, such as a church or a mosque. Founded when enough households lack one.
- `shop`: a trade that rents small shops, along a market street or in the yard of a compound.

### The three cultures compared

| | North-west Europe | Maghreb | Roman |
| --- | --- | --- | --- |
| Plots | `strips`: 7 to 12.5 m wide, 28 to 44 m deep, house on the street, yard behind | `courtyards`: 8.5 to 13.5 m by 9 to 14 m, wall to wall, house round an open court | `courtyards`: large, 17 to 25 m by 27 to 31 m, never split or joined |
| Streets | Setback 4.2 m; widths 2.6 to 8 m | Setback 2.2 m; widths 2.4 to 4.2 m | Setback 5.4 m; widths 3 to 9.6 m |
| Lanes | Through lanes to ground 44 m or more from any street | Lanes at 21 m; 82% of new lanes are dead ends (`[lanes.closed]`) owned by those who live on them | Almost none: the plan lays the streets |
| Households want | Nearness, little slope, dry ground, some traffic; inside the wall | Nearness and short walks above all; `privacy` (deep in a dead end); no traffic | Nearness, dry ground |
| Trades | Tanner, dyer, smith (plots); church (compound). On a coast also merchant, fisher, shipwright | Tanner, dyer, smith (plots); booksellers, perfumers, cloth sellers, shoemakers, coppersmiths (shops); great mosque, mosques, bathhouses, funduqs (compounds). On a coast also merchant, fisher, shipwright, a customs house, an arsenal, funduqs for foreigners | Baths, amphitheatre (compounds) |
| Materials | Timber, then stone (from 1180) and brick (from 1420) | Rammed earth, stone, more and more brick | Timber, then stone |
| Eras | Masonry, upper floors, brick | Brick, an upper floor and rooms over lanes, three floors | Masonry |
| Events | Hall, market place, wall, fire, wall comes down | Suq, kasbah, wall, walls rebuilt | Grid laid out, wall |
| At a river | A bridge; tanners and dyers downstream | A bridge; tanners downstream | A bridge |
| On a coast | Quays, a waterfront that moves out | A quay kept clear, a wall with a sea gate | Not written |
| Context | Medieval Europe | Medieval Maghreb | Roman west |
| Its eras | Trade, a market in plots, artillery | Caravans | Trade fails after 385 |
| Its events | Plague | Conquest and walls torn down, plague | Decline, the last households leave |

The site adds its own: the two river sites add a ford whose crossing costs 150 m of walking until a bridge is built, and the field `downstream`, and the dry valley an earthquake. (`medina-harbour` holds the earthquake itself, because the coast is shared with north-west Europe.) The harbour site adds sea trade, the fields `landing` and `exposed`, and the events storm, silting, decline and drowning.

### One people after another

A scenario can list later peoples under `[[then]]`, each a scenario or a culture file with `changes` on top, and perhaps a `context` of its own. An event with the verb `succeed` hands the town over: from then on plots, agents, words, eras and events are the newcomers', each by their own dates. Land, streets, buildings, ruins and records stay, and so does what comes from outside ([section 9](#one-people-after-another-1)). In `roman-grid` a planned Roman town empties after about 400 and is settled again about 950 by the people of `rivertown.toml`, who are given three extra needs (`old_street`, `old_wall`, `ruins`) and find it cheaper to clear an old street than cut a new lane ([section 9](#one-people-after-another-1)).

---

## 3. A river town, grown step by step

This section follows one town of the `rivertown` scenario, seed 2, from its first houses to 1750. It is called Copewade. The pictures are drawn from the generator's own records and working maps by `docs/figures.py` ([section 11](#11-making-the-pictures)). Its log:

| Year | Event |
| --- | --- |
| 1000 | A few houses at the ford |
| 1065 | The ruler builds a hall |
| 1120 | A church is founded (St John's; 4 plots bought and cleared) |
| 1125 | A market is chartered |
| 1180 | The town is walled (2 gates; 92% of the houses inside) |
| 1190 | A bridge replaces the ford |
| 1350, 1365 | Two more churches, 550 m and 500 m from the centre |
| 1635 | The wall comes down; its line becomes a ring street (71% of houses were already outside) |
| 1685 | The great fire takes 96 houses |
| 1705 | A fourth church |

It ends with 580 plots and 4,509 records.

### The land

![Left: hill-shaded height with the river, flood land in green, the ford and the bluff. Right: the rock at the surface, clay along the valley, limestone and sandstone above](images/land.png)

The river recipe lays a meandering river across the map, raises hills away from it, and puts one bluff 150 to 210 m from the water, a place a ruler would notice. Flood land is low ground near the river. Three rock layers, clay at the bottom, then limestone, then sandstone, are tilted planes cut by the land surface, so the valley floor is clay and the hilltops are sandstone. The ford is the narrowest place with gentle, dry banks, not far from the middle of the map or the bluff ([section 4](#4-the-land)).

### Outside places and the first tracks

![Six outside places on the map edge with their trade weights, the tracks worn between them, thicker where more traffic runs, and the heart of the town marked by the ford](images/tracks.png)

Six named places are put on the map edge, alternating between the two banks. Travellers walk between every pair, the heaviest pairs first, and each path makes the ground it crosses cheaper for the next. The paths merge into a road network, and each road records how much through traffic it carries. The heart of the town is the busiest dry, level point on these roads near the ford ([section 5](#5-the-first-roads-and-the-heart)).

### Where people want to live

![Left: walking distance from the heart in 1150, short along the roads, cut off across the river except at the ford. Right: the town in 1150 with each free plot slot coloured by how much a new household wants it](images/score.png)

Each turn the generator computes the walking distance from the heart to every cell of the map. Roads are cheap, open ground costs more, steep ground much more, and before the bridge the ford counts as 150 m of extra walking, which is why the west bank is "far" in 1150. Along every road, plot-sized *slots* are marked out on both sides. A new household scores every free slot with the household `needs` in the scenario and takes the best. The slots close to the heart on the east bank score highest; the line on the colour bar is the score below which nobody will settle in an ordinary turn ([7.4](#74-settling-households)).

### Lanes into the backland

![Left: distance to the nearest street in 1265, with the deepest unreached ground marked. Right: the town in 1295 with the lane cut to that point](images/lane.png)

When the free slots run short, the town cuts a lane to the ground that is furthest from any street, weighted towards ground close to the heart. The lane follows the cheapest path to the nearest street, and goes on to a street on the far side if one is close. Its slots are then open to settlers ([7.5](#75-lanes)).

### Seven centuries

![The town in 1050, 1150, 1250, 1450, 1650 and 1750, houses coloured by material](images/growth.png)

- **1050**: a row of timber houses on the main road east of the ford.
- **1150**: the ruler's hall stands on the high ground; the market place has been opened at the heart and St John's church stands beside it.
- **1250**: the wall takes in the heart and the hall. It stops short of the river, so it is open on the water side. The bridge has replaced the ford, and houses spread along the west bank road. Stone has begun to replace timber.
- **1450**: lanes fill the space inside the wall. Outside, houses line the roads beyond the gates, and two more churches have been founded in the suburbs, 500 and 550 m out.
- **1650**: the wall is gone, and a ring street runs on its line. Brick has arrived and is most common on the clay of the valley floor.
- **1750**: the old town is dense; the suburbs run out along every road.

### Land value and nuisance

![Left: land value in 1500, dear inside the wall near the market, cheap on the west bank south of the bridge. Right: nuisance in 1500, concentrated where the tanners settled downstream](images/fields.png)

Land value is a smoothed, weighted sum of fields (nearness, traffic, density, flood, nuisance), measured against the average plot people live on. Rich households lean towards dear land and clean air, the poor towards what is cheap. The tanners want water below the town, and they cluster on the west bank downstream of the bridge; their stench (an *emitted* field) makes the land there the cheapest in town, which keeps the rich away ([7.2](#72-fields-and-scores), [7.10](#710-land-value)).

### Building materials

![Left: houses standing in 1750, coloured by material, over the rock map; stone on the limestone to the east, brick on the clay. Right: houses standing by material, year by year, with the eras of masonry and brick marked](images/materials.png)

Each new house draws one material. The chance of each is its pull at that date (set by the eras), times how easily it can be had at the plot (the haul from the nearest outcrop of the right rock), times what the household can pay. So stone houses cluster on the limestone, brick on the clay, and timber never quite disappears. The dip in 1685 is the fire ([7.7](#77-houses-and-materials)).

### The wall comes down, and the great fire

![Top: the walled town in 1630 and the same area in 1675 with a ring street on the wall's line. Bottom: the fire of 1685, burnt area dashed, and the same streets rebuilt by 1730](images/events.png)

The era of artillery arrives about 1550 and makes the wall useless; in 1635 the event `unwall` pulls it down, lays a ring street on its line (`wall_street`), and draws 95 more households (`attract`). In 1685 a fire starts among crowded houses and spreads furthest downwind. Every timber house it reaches burns; stone and brick houses burn 55% of the time. Owners rebuild on their old plots over the next decades, and because timber's pull is halved after a fire, more of them build in brick and stone ([8](#8-events-and-their-verbs)).

---

## 4. The land

`land.make()` picks the class named in `[site] kind` and builds it. `Land.__init__` is shared:

1. The kind's `shape()` sets the height `h`, the water outline `water_poly` and mask, `flood`, and distances to the water.
2. Slope `sl` is the gradient of a lightly smoothed height map.
3. **Rock.** `[[rock.layers]]` lists layers from the bottom up, each with the height of its top surface at the map centre. Each surface is a plane tilted by `[rock] tilt` metres per metre in a direction drawn from the seed (or `--tilt`). A cell's rock is the number of surfaces below the ground there.
4. **Base cost** of crossing each cell: `1 + min((13 * slope)^2, 60) + 1.6 * flood`, 500 in open water, times a smooth random roughness, and a little more along the map edge. Every later path search starts from this.
5. `begin()` finds `start`, the place the town begins by.
6. **Haul.** For each rock layer, one cost-distance pass (`skimage.graph.MCP_Geometric`) from every cell where that layer is at the surface and not buried under flood silt. `sources(prop, x, y)` answers "how good is the stone (or clay) and how far must it be carted here".

### The land moves its own ground

Every kind of site has these, so the town asks without knowing what kind it is:

- `ways`: the ways in, how people come here from outside. `road` everywhere, and `sea` on a coast.
- `reach(way, at)`: how well the land lets people come by a way, 0 to 1. A road is always 1 today.
- `turn(t)`: what nature does in a turn. It gives a list of reports, which is empty on most sites.

The land never touches the town or its records. A report (a namedtuple in `land.py`) holds the words for the record, which the land was given with the event. `Town.nature` hands each kind to one method:

| Report | Holds | What the town does |
| --- | --- | --- |
| `Gained` | `area`, the year it will be `dry` (None: it is), `maker`, `cause`, `title` (None: no record of its own) | `Town.gained`: records it, looks again at which places flood, and once more in the year it is dry |
| `Lost` | `area`, `maker`, `cause`, and the words for the record: `title`, `why` on all that went, `left` on what remains of a street or wall, `way` on streets round it; with a `note` it is told in the log | `Town.lost_ground`: closes, cuts and joins (below) |
| `Access` | `way`, and the words for what is left useless: `stranded`, `note`, `part` | `Town.reached`: strands quays, moves the landing, works out `T.access` again |

People ask the land for ground with `make_ground`. It gives a `Gained`, or raises `Refused` with a reason, which becomes the `Impossible` of the event. Ground lost comes from `sink(area, year, ...)`, from the land's own `turn` or for a verb. It is the same for every kind of site: it puts the ground under water and keeps all maps right, with `gone` (the outline), `lost` (the year for each cell) and `before` (the water until then). Only the height stays, since the saved file has one height map. On a river, a ford beside the lost ground grows as wide as the water.

**When ground is lost** (`losses.take`), whoever took it, everything within 5 m of it is hit:

1. A compound or a landmark is lost if a third of its first ground goes, or a building other than a small shop. Else it keeps the rest.
2. Plots, houses, the bridge and old remains there are closed.
3. **The wall** may be left in pieces. Each piece over 24 m stands on, as a record of its own that replaces the whole. `T.wall` holds them all (`parts`, `geom`, `area`, `built`, its years), and `T.walled` stays true: no other wall is built, and it is as old as it was. It is lost, and the pieces with it, if less than half of its first length is left, or if the heart or every home is outside.
4. What is left of each street becomes a street of its own, as old as it was when it is asked whether anybody will ever build there. From now on, an unused lane stays if streets that people live on hang on it. If no road leads out of town, travellers wear new ones.
5. **The heart** moves if it stood there ([section 5](#5-the-first-roads-and-the-heart)).
6. Loose parts are joined again by a street round the water, the nearest first. Houses with no street in reach are given up, and so is a part that leads nowhere.
7. `shore.landfall` closes the quays, finds a new landing with a street to it, and moves the trade by sea.
8. Those without a home look for a place in the next turns. The event may say that a share of them leaves for good.

It gives back what the note of an event may quote, `lost` and `also`.

### The river site

- **River**: a line across the map (north to south or west to east), offset by three sine waves of random phase and amplitude. Width varies along it between about 12 and 36 m.
- **Height**: 2.2 m at the water, rising about 25 m with distance from the river, plus layered noise hills that grow with distance, plus the bluff (a 15 m Gaussian hill).
- **Flood land**: below 4.6 m and within 200 m of the river.
- **Ford** (`begin`): every point along the middle of the river is scored on its width, the slope and wetness at 40, 80 and 130 m on both banks, distance from the map centre, and distance from 190 m off the bluff. The best is the ford. The cells across it are made cheap, and roads through the water there cost `ford_wait / width` extra per cell until a bridge is built.
- **Flow direction** is a coin toss; `downstream` reads it.

### The harbour site

- **Coast**: a shoreline across the map facing one of four directions, with a bay and two headlands that lean towards it, then noise. The largest sea and the largest piece of land are kept (no lakes, no islands).
- **Sea bed**: a shelf that deepens with distance from the shore, faster off the headlands.
- **Shelter**: for each point of water, rays in 32 directions out to 800 m; shelter is high where most rays hit land. It is worked out again whenever the shore has moved, by silting, a quay or the sea (0.1 to 0.2 s each time, at most some 15 times in a town). So a bay that fills up grows more sheltered, and silts faster.
- **Landing** (`landings`, `begin`): every point along the shore is scored on shelter, nearness to water 2.5 m deep, room for a town behind it, gentle dry slopes inland, and an easy route inland. The best is where the town starts.
- The shore can move later: `silt()` begins the silting, `turn()` raises the bed every 20 years and dries out new ground after `drains` years, `make_ground()` fills the water in, `weak_shore()` says which piece the sea takes next, and `sink()` gives land to the sea ([section 9](#9-coasts-planned-towns-and-one-people-after-another)).

---

## 5. The first roads and the heart

`Town.__init__` sets the town up before the first turn. The first people arrive (`adopt`) and name the town, and then the places outside it.

**Outside places** (`roads.destinations`). Candidate points every 20 m along the map edge, at least 47 m from water. For each entry in the site's `sides` (river: 1, -1, 1, -1, 1, -1, alternating banks), the lowest candidate on that side (plus a random amount) that is at least 420 m from every place chosen so far. Each gets a name from `[names] place` and a trade weight from 0.5 to 1.6. A harbour adds places out at sea, with heavier weights from `[site] weight`. Each place is reached by one `way` in.

**Trade routes** (`roads.lead`). A context may have `[[routes]]`. None of the three has any yet.

```toml
[[routes]]
id = "east"
title = "The road to China"
weight = [2.0, 3.0]          # a number, or a range to draw from. Other places weigh 0.5 to 1.6
side = "east"                # north, east, south, west or any
names = ["Samarkand"]        # the town takes one that no other place has
```

Each route takes a place on the map edge that is there already, and gives it its own weight and name: the free place furthest towards its side, and of places as far, the one nearest the middle of that side. Routes choose in list order, those for `any` side last, by a way that is drawn. If places run out, the routes left over are not there. Places overseas are not taken. Each route has a setting, `route.<id>.weight`, 1 unless a layer changes it. The tracks are laid by the weights of that day, and a closed route then counts as 0.05.

**Tracks** (`roads.tracks`), a desire-line model:

1. Every pair of places gets a weight: the product of their weights, times 1.6 if they are on opposite banks (or one is overseas), else 0.5. Sea trade runs from its port to the landing.
2. Pairs are routed heaviest first, each by least-cost path over the base cost (plus a little in thick woods). Cells already on a path cost 30% as much, so later travellers follow worn ground.
3. The paths form a graph whose edges add up the weight of every pair that used them. Tiny diagonal triangles are collapsed.
4. Chains of cells between junctions become roads, smoothed, each with `through` traffic equal to the median weight along it, `by`, how much of that came by a way in other than road, and `pairs`, the traffic of each pair of places by itself.

`add_road()` cuts each road into pieces of about 110 m, records the map cells under it, and marks out slots along both sides ([7.3](#73-slots-and-plot-forms)).

**The heart** (`pick_heart`). Points every 10 m along the roads within 260 m of `start`, far enough from the water, scored `0.35 * through - 14 * slope - 2.2 * wet - distance / 90`, plus what the land promises (1.2 within 260 m of the river bluff). The best point is the heart: where households walk to, where the market goes, and the centre of `nearness`.

It moves only if its ground is lost (`move_heart`). The measure is the same (`find_heart`), but from the market if one stands, or else from the old heart, and with `2 * density` for the homes around. If nothing dry is left within 260 m, it looks further. `T.moved` keeps where it was.

---

## 6. The turn

`Town.run()` repeats this every `[time] step` years (5 in all three cultures):

1. `nature()`: the land has its turn, and the town deals with what it reports.
2. If the town is emptying, or remains of an older town lie about, `past.turn()`.
3. If nobody lives here, only an event can change anything; skip to the next turn unless one does.
4. `fields.appraise()`: land value over the whole map.
5. `rebuild()` houses lost to damage, a few each turn; `vacant()` handles empty plots; `age()` wears out houses, splits and joins plots, builds over yards and lanes.
6. `events()`: the first event in the scenario's list whose conditions hold and whose chance comes up. At most one per turn.
7. `act()`: compound agents may found a church, mosque, bathhouse... Not in a turn with an event.
8. The growth goal:

   `goal = 5 + size / (1 + exp(-(t - mid) / width))`, plus what `attract` events add (`houses`, arriving at `per_year`), minus what `depopulate` events took (eased back over `recover` years, all but the share `lasting`).

   `size` is drawn once for each people from `[growth] max_houses` (`People.base`), and `mid` and `width` are theirs too.
9. Every 15 years, `abandon()`: lanes nobody built on for 55 years go back to field.
10. If any road changed, `survey()`.
11. `want = round(goal - households ± 1)`. If more people are wanted:
    - each trade short of people may open a lane to ground that suits it (`way`)
    - where the culture lays out dead ends, newcomers may lay out up to three (`nook`)
    - `settle(min(want, 22))`
    - if that placed fewer than 75% of `want` (and the town has 22 plots or more), up to three times: cut a lane (`lane`) and settle up to 14 more
    - if still short, settle up to 14 on poorer ground (score cut-off -0.2 instead of 0.95)
12. `survey()` every 10 years or when stale, and `traffic()` every turn.
13. Every 50 years, the fields listed under `[[maps]]` are charted for the viewer.

At the end, `check()`.

---

## 7. Algorithms in detail

### 7.1 The walking surface

`survey()` builds the cost of walking each cell: `5 * base_cost + 4`, plus 25 on every plot and compound yard, 4000 on a standing wall (only gates let people through), and 1 on road cells (more on the ford's water cells before the bridge). Remains of an older town change it too ([section 9](#9-coasts-planned-towns-and-one-people-after-another)).

One `MCP_Geometric` pass from the heart gives `far`, the walking distance in metres to every cell. A Euclidean distance transform of the road mask gives `road_d` (distance to the nearest road) and, through its indices, `road_far` (the walking distance of that nearest road point). These three maps drive most choices. The walking graph is kept, so `traffic()` can trace each household's way home.

### 7.2 Fields and scores

A *place* is a small table: a point on the street (`front`), a point in the plot (`c`), the road it faces, slope, wetness and a random `taste`. A field takes the town and a list of places and returns one number each. `fields.score(T, needs, places)` returns `sum(weight * field)` over the agent's needs.

| Field | Meaning |
| --- | --- |
| `nearness` | 1 at the heart, `exp(-walk / (80 + 6 sqrt(households)))`; reaches further as the town grows |
| `centrality` | The same with a fixed 260 m scale |
| `distance` | Walk to the heart in hours |
| `traffic` | `log(1 + flow)` on the road in front |
| `privacy` | 1 deep in a dead end, 0 on a street; 0 everywhere where nobody lays out dead ends |
| `steepness` | Slope beyond 6% |
| `flood` | 0, 1 or 2: how much of front and plot is flood land |
| `water` | 1 at the water, a third 40 m away |
| `downstream` | River only: -1 above the heart to 1 below it, over 200 m |
| `landing`, `exposed` | Coast only: nearness to where ships land; low ground a storm surge reaches |
| `land_value` | See [7.10](#710-land-value) |
| `neighbours`, `density` | Plots within 26 m (up to 3); households within 100 m, per 50 |
| `ring_street`, `inside_wall`, `outside_wall` | Where the wall stands or stood |
| `taste` | Random, fixed for each place |
| `ruins`, `old_street`, `old_wall` | What an older people left ([section 9](#9-coasts-planned-towns-and-one-people-after-another)) |

Any name an agent `emits` is a field too: each source gives `strength * exp(-distance / reach)`, and sources add up. Tanners emit `nuisance`, smiths `fire_risk`, churches `sanctity`, the great mosque `congregation`. A negative weight on one's own emission keeps the next church, mosque or bathhouse in another part of town.

`tests/sense.py` asks of grown towns whether agents stand where their needs want them, better than chance.

### 7.3 Slots and plot forms

`make_slots()` walks along each side of a road, setback metres from its middle, and cuts the edge into frontages of random width from `[plots] width`. Each slot is a `Frame` (front corners a, b; back corners d, c) of a random depth from `[plots] depth`. Rows break now and then, leaving a gap. Slots are candidates only: a slot becomes a plot when someone claims it and enough of it is free.

`claim()` cuts away everything in the way (neighbouring plots, compound yards, water, the street's `keep` band, landmarks with their `margin` (0.5 m for a market, 3 m for a hall), the band kept clear along a wall, ruins) and accepts the rest if it is at least half the slot and still touches the street along most of its front. A slot that fails is not tried again for 40 years.

The **plot form** decides shapes:

- `Strips`: the plot is what was left of the slot. The house stands on the front, 8 to 13.5 m deep and almost full width; away from the centre it may stand back a little. Behind it the yard can get a workshop or a trade's yard building. Split plots are cut across the frontage.
- `Courtyards`: plots take in the scraps of ground up to `fill` metres wide left between them and their neighbours (up to half their area), so plots fill a block to its core. The house covers the whole plot round an open court whose share is drawn from `court`; a plot too small for wings `wing` metres deep has no court. A door is placed on the front where it does not face another door (`doors`). When rebuilt, a house takes in any scraps left beside it. Dead ends get a house closing their end.

### 7.4 Settling households

`free()` is every unused slot whose road still stands, plus every empty plot.

1. **Trades first.** For each trade, `short()` is `share * households` minus those already working. Each newcomer of that trade scores the free places on the trade's needs. A trade with `buys` (the harbour merchants) compares that with buying out a poorer household that has no trade (place score minus `price`); if buying is better, the seller's house is pulled down and the merchant builds, and the seller looks for the best other place or leaves.
2. **Then everyone else**, richest first. Means are `random() ^ few_rich`, so there are few rich households. Each scores the free places on the household needs, plus `(2 * means - 1) * lean`: the rich add the `lean` weights in full (dear land, clean air), the poor subtract them, the middle ignore them. Only places scoring at least the cut-off (0.95) will do.
3. `choose()` tries the best place; if the claim fails on geometry, the next best.

So the town sorts itself: the rich near the market on dear, clean land, the poor and the noisy trades at the edges and downwind.

### 7.5 Lanes

A town whose road frontage is full grows inwards by cutting lanes. There are three ways a lane is chosen and one way it is cut.

**`lane()`, the ordinary way.** Every cell is weighted

`min(road_d, deepest) * exp(-road_far / reach) * [road_d > gap] * [slope < 0.2] * [not flood] * [away from water > bank] * [road_far < 2.1 reach]`

with `reach = 85 + 6.5 sqrt(households)`. Ground inside a standing wall counts 1.7 times, outside 0.8. Ground near anything `apart` and in compound yards is excluded, and so is ground within 28 m of an earlier lane's target. The best cell is cut to, if its weight is high enough.

**`way()`, a trade's own lane.** A trade short of people that has `lane` in its table scores a 20 m grid of ground no street reaches (between `gap` and `farthest` metres from one) on its own needs, read as if from the nearest street. If the best beats every free place by `lane`, it cuts there. This is how tanners reach the riverbank.

**`nook()`, a dead end.** Only where the culture has `[lanes.closed]`. Cells behind the streets with room around them are scored on the household needs as if a dead end led there (so `privacy` counts). If the best beats the last free place newcomers would otherwise take by `bid`, they lay out a lane; with chance `share` it is closed, otherwise a through street.

**`cut()`** runs a least-cost search from the target over the base cost, with plots costed a little extra (3 for strips, 12 for courtyards, 60 for a dead end, which must go round houses), yards, halls and the ground round what stands `apart` at 300 and a standing wall at 4000. The path goes to the cheapest street cell (or, for a dead end, to a street or lane it may branch from, up to `branches` levels deep). An open lane also looks for a second street in roughly the opposite direction within cost 60, and becomes a through lane if it finds one. The path is smoothed (`bend`), checked (long enough, clear of water and compounds), and the plots in its way are trimmed or removed (`clear`). The maker is `household` while the town has under 60 plots, then the ruler a quarter of the time, otherwise "households together".

### 7.6 Traffic and street grades

`traffic()` traces every household's walking path to the heart and counts walkers per cell. A road's flow is

`0.22 * median walkers along it + through * trade.volume * through_weight`

where `through` is outside traffic, less what cannot get here (`Town.arrives`), and `trade.volume` is a setting the eras raise. The grade is the number of thresholds passed (5, 14, 30), and only ever goes up; `[streets] widths` gives the drawn width for each grade. Flow is also what `traffic` reads, and loaded animals need a grade of at most 1 under a room built over the lane.

**Access** (`T.access`). A number from 0 to 1 for each way in. Traffic between two places outside uses the way in of both, and counts by the access of each: a road at 0.3 leaves 0.09 of what goes from road to road. All roads into a town share one number.

**When a route changes** (`Town.passing`). `through` stays what it was when the tracks were laid. Each pair of places counts for its share of it, times what both ends weigh now against what they weighed then (`Town.against`). So when a route closes, the traffic of its road falls, and with it the price of the land and the pull on shops. The road keeps its line and its width, and the heart stays. A street with no pairs of its own, such as one along a new quay, counts as before.

### 7.7 Houses and materials

`build()` puts a house on a plot in the shape its form asks for. The **material** is one weighted draw over `[materials]`:

`pull(t) * supply(plot) * (1 + rich * means) * (after_loss if the material failed in the last disaster)`

- `pull` is the setting `material.<name>.pull`, changed by eras (masonry raises stone's pull from 0 to 1.05 between 1180 and 1750).
- `supply` is 1 for a material with no `rock`; otherwise the best of `imported`, salvage from ruins, and for each rock layer with that property `quality * exp(-haul / carry)`.
- `rich` makes stone and brick favoured by those who can pay.

Because every material keeps some pull and some supply, no town is ever all one thing. **Floors**: one, plus a second with chance `means + 0.1` and a third with chance `0.7 * means`, as far as `building.max_floors` allows. **Life** is drawn from the material's `life` range.

**Ageing** (`age()`), for each house older than its life:

- it is pulled down, with its yard buildings
- within 330 m' walk of the heart, a plot wider than `split_over` may be split in two (chance `0.3 * households / size`)
- with `plot.merge_rate` above 0, it may be joined to the next plot if together they are no wider than `join_up_to`
- otherwise the plot changes hands (`handover`): the heirs bid against `bidders` newcomers, each offering more the better the place suits their means. A trade stays unless another place now suits it better by `stays`
- a courtyard house takes in scraps left beside it, and the house is rebuilt

A house that is not worn out may get a room built over the lane (`span`, at `lane.cover_rate`, only over lanes of grade 0 or 1) or, after 50 years, a workshop in its back yard, of the culture's `yard_material`.

### 7.8 Compounds

`act()` gives each compound agent a chance each turn of `chance * (households - n * serves)`, where `n` is how many it has. `found()`:

1. Every live slot becomes a candidate site, with the yard's middle `depth / 2` behind the street. Sites are scored on the agent's needs.
2. Best first, `site()` tries to fit the yard (a rectangle `width` by `depth`). Plots mostly inside it are bought, up to `buys.most`; the yard bends round the rest. The buildings are footprints (unions of boxes, or a ring) turned to the compass bearing `facing` give or take `sway`, or away from the street, and shifted until they fit inside the yard. An agent without `yard` (a mosque in the medina) uses `fit()` instead: its ground is cut round its buildings, set with a corner on the street.
3. Each site's value is its score minus `price` times the occupied plots bought. The best is built, and the bought plots are closed with `buys.why`.

### 7.9 Shops

`market_street` ([8](#8-events-and-their-verbs)) lines busy streets near the heart with small shop cells. A compound with the role `shops` has them in rows round the inside of its yard (`booths`), opening inward, clear of its buildings and its way in. `let()` gives each empty shop to the shop trade that bids most for it (its score on the trade's needs plus a little noise), while that trade has fewer than its `share` of the shops, then fills any left over. So the booksellers and perfumers end up next to the great mosque and the coppersmiths away from it.

### 7.10 Land value

`appraise()` weighs `[land_value] needs` at points on a 20 m grid, each read as if it stood on the nearest street, fading with distance from the street beyond 40 m. The map is smoothed with a Gaussian of `smooth` metres (a street shares its reputation), then measured against the plots people live on: 0 for the average, 1 for about one in six dearest. It feeds the `land_value` field and, through `lean`, sorts households by means.

### 7.11 Eras

`Layers` holds `[settings]` and `[[layers]]`. The people have their own, and the site and the context have layers only; `T.now(name)` puts all of them together. Each layer has a `start`, perhaps `full` and `end`, and the settings it `sets`. Each town gets each layer up to `spread` years early or late, drawn from the seed and the layer's own id. The value of a setting at a date is the one in `[settings]`, or the neutral one if it is not there, changed by each layer that holds then, whoever's it is, in order of start; a number moves evenly from `start` to `full`. The code never asks for a year, only for `trade.volume`, `building.max_floors`, `plot.merge_rate`, `lane.cover_rate` `material.<name>.pull` or `route.<id>.weight` at the current turn. One setting, `wall.worth`, is read by nothing but events: the `artillery` layer takes it to 0, and `unwall` waits until it is `below` 0.5.

---

## 8. Events and their verbs

An event is a table in `[[events]]`: an `id`, a `maker`, a `title`, a `cause`, a `note` for the log, conditions under `when`, and under `do` a list of verbs with their parameters. Each event happens at most once, and none has to. Only what people come to trade at (the role `trade`) may be founded again: when it has been lost for 10 years, by the same event under the same conditions (`events.again`). Then only the verb that put it up is done, so it draws nobody twice. A hall is not built again.

**Fate.** Before the first turn, each event draws from `[seed, 8, crc32(id)]` whether it can happen in this town at all (`odds`) and how many years early or late (`spread`). The same stream decides everything the event does later, so events leave each other's draws alone (`tests/test_draws.py`). They can still shift each other by a turn or so: an event that happens takes the turn, and those after it in the list do not try their `chance`.

**When.** `Fate.ready()` checks, with the shifted year: `earliest` and `latest`, at least `houses` households, `layer` holding, `after` another event by at least `gap` years, the questions below, and then `chance` per turn. `layer` and `after` name something in the event's own part. The questions ask about the town, so an event of any part may use them:

| Condition | Holds when |
| --- | --- |
| `walled_for = N` | A wall has been standing for N years or more (0: one stands) |
| `unwalled_for = N` | These people had a wall, and have been without one for N years or more |
| `below = { wall.worth = 0.5 }` | Every setting named is below its value now |
| `quay_dry_for = N` | The last quay was left dry when the sea drew back, N years ago or more. Coast only |
| `quay_lost_for = N` | The sea took the ground of the last quay, N years ago or more. Coast only |
| `access_below = { sea = 0.6 }` | By every way in named, people reach the town worse than this now. Any site; a way it does not have is refused by name |

Each is a function registered with `@condition` in `events.py` or `shore.py`. A wall that is left in pieces stands, and counts from when it was first built. One of which too little is left is gone from that year. A wall that fell before these people came is no loss of theirs. A quay that was buried behind a new one is neither dry nor lost.

**The last question.** The viewer ends with a question to the reader, `closing`. It is that of the last event to happen that has one and hit something (`Town.closing`), or else the people's own. Where one people follows another, the event that brought them is asked about first.

**Whose it is.** `Town.events` goes through one list and asks the owner of each event (`T.owner(e)`: the people, the site or the context) for its fate and whether it has happened.

**Happening.** `happen()` runs the verbs in order. A verb raises `Impossible` before changing anything if the town has no place for it. If the first verb cannot be done, the event does not happen this turn; a later verb that cannot be done is left out. The verbs return facts (`{gates}`, `{lost}`...) that the note quotes.

**When nothing was hit.** Nature does not wait for a town: storms, earthquakes and lost ground have no `houses` in their conditions. `damage` and `drown` give the fact `none` when the town lost nothing. Then the log takes `title_none` and `note_none`, if the event has them, and its `closing` is not asked (`spared` on the owner of the event). Some texts of verbs are facts as well, and empty unless they are true: `cut` of `drown`, `gone` of `depopulate`, `mended` of `enclose`.

| Verb | What it does |
| --- | --- |
| `stronghold` | A ruler's seat: 500 random points `away` from the heart on its side of the water, at least 42 m from roads; the highest, least steep, nearest wins. A ring (or `corners`-sided yard) of `radius`, its buildings, plots cleared without payment, and a road up to it |
| `open_square` | The street at the heart widened into a market place of `length` by `width`, plots in the way cleared, new slots round its edge. A second one goes where a busy street runs among many houses, 90 m or more from any landmark |
| `market_street` | Shop cells `front` by `depth` along the busier streets within `reach` metres' walk of the heart, keeping house doors free; let to shop agents. A second one takes streets the first left free |
| `bridge` | River only: a bridge at the ford; roads within 60 m get `traffic` times their through traffic, and the ford's wait is gone |
| `enclose` | A town wall (below) |
| `unenclose` | The wall and gates are pulled down; ground along them can be built on |
| `wall_street` | A ring street on the line of the wall that was; if that stood in pieces, on each piece that meets a street |
| `attract` | `houses` more households in the end, at `per_year` |
| `damage` | Houses destroyed (below); owners rebuild with chance `rebuild` per turn |
| `depopulate` | The share `share` of households highest on `where` leave; houses stand empty for `decay` years; neighbours may buy the plots; after `lapse` years they go back to open ground. Growth makes up the loss over `recover` years, all but `lasting` |
| `quay`, `silt`, `drown` | Coast only ([section 9](#9-coasts-planned-towns-and-one-people-after-another)) |
| `lay_grid`, `wall_grid` | A planned town and its wall |
| `dwindle`, `succeed` | A town that empties; the next people take over |

**The wall** (`enclose`). Plots on the heart's side of the water are sorted by walking distance, and the nearest `takes_in` share is taken, with a 70 m circle round the heart, and everything `enclosed` within 130 m of those. What does not touch them comes with a strip of ground between it and the heart. `wall_round()` closes that shape (buffer out 125 m, in 103 m), takes its outline resampled every 46 m, keeps it 9 m back from the water, and removes the stretch along the water, so a river wall is open on the river side. It must be at least 350 m long, on the map, and in one piece. If it would cut through a churchyard it is widened round it, up to five times; if no line fits, it takes in 10% fewer houses, down to `at_least`. Gates go where roads cross the line, at least 45 m apart; those on busy or through roads are named after the outside place in their direction (`{place} Gate`), the rest are posterns. A 7 m band is cleared and a band along both sides is kept free of building while the wall stands. On a coast, `sea_gate` makes it run along the shore instead, with a gate by the landing. With `repair`, an older wall that still partly stands is mended instead, if that is less work per house inside. A lane cut later through a standing wall gets a postern (`gate_later`). The wall is of the `material` the event says; that is for the records and the viewer.

**Damage.** With `where`, the hit houses are the `share` highest on those fields (a storm takes the most `exposed`). Without it the damage spreads like a fire: it starts at one of the 25 most crowded houses (or the 25 highest on `starts`; the river-town fire starts sooner near a forge's `fire_risk`), a wind direction is drawn, and houses are taken in order of a distance stretched 2.4 times downwind and shrunk 1.5 times upwind, on the same bank and the same side of a standing wall, until `share` are reached. Houses of a material with the property `always` (`burns`, `weak`) all go; the rest with chance `others`. An event of a site or a context may name a property that these people's materials have not got. A scar shows for `scar` years, and when owners rebuild, the material that failed has its pull multiplied by `after_loss`.

---

## 9. Coasts, planned towns, and one people after another

### The moving coast (`shore.py`)

The sea itself is in `land.py`: the water, the bed, the marsh and the silting under way. `shore.py` has the town's side: the records, the quays and the landing in use. `town.py` and `events.py` do not ask whether there is a sea (`tests/test_structure.py` checks it).

Where there is a sea, `shore.begin()` records it as the first people found it. `shore.access()` works out how well each way in serves the town. By sea that is `(1 with a quay, else 0.6) * exp(-max(0, distance from the landing to deep water - 25) / 100)`: people build the first part, and the land says the second (`reach`). A silted harbour so loses trade.

- `silt` only tells the land that silting begins. In the land's own `turn`, every 20 years over `years`, the bed rises by up to `metres` in proportion, most in sheltered water. The new shore is charted; ground the sea left floods until it has drained (`[site] drains` years). A quay more than 12 m from the water is stranded and the landing moves to the nearest shore. The `decline` event waits on `access_below`, and `new_landing` on `quay_dry_for`. A quay that ends in either way says how on its record (`lost`: `dry` or `taken`), which is not saved.
- `quay`: a quay `length` long, `out` metres beyond the shore, at the landing in use (or the best landing `within` so many metres). The land is asked to fill the water behind it (`make_ground`), and may refuse; a street runs along it with a frontage on the landward side, and links join it to the town. Sea traffic is moved from the streets it used to take to the streets from the new landing. The north-west `reclaim` event puts a second quay 32 to 46 m in front of the first, and the old quay street becomes an inland street.
- `drown`: the land picks the piece (`Harbour.weak_shore`) and knows nothing of the town. Lens-shaped pieces every 20 m along the whole shore of the map each get a weight: how open the water is (1 less its shelter), divided by the mean height of the ground, because high ground gives the sea more to carry off. One is drawn by weight from the event's own stream. So it may be empty coast, or the market. The piece is sunk (`Land.sink`), and the report goes to `Town.lost_ground` with the share `leave` of those who lose their home and never come back ([section 4](#4-the-land)).

### Planned towns (`plan.py`)

`lay_grid` lays out a grid of streets in one act. It draws a block size and a block count, then searches over the ways in (both banks of the ford, or the landing), an orientation (`along` the water, the busiest road or the slope, give or take `turn` degrees in 9 steps), the distance `back` from the water, and which row the main street takes. Each candidate is scored by the share of good ground (dry, less steep than `steepest`) under each block, sampled on a 6 by 6 grid. Blocks less than 60% good are left out with the streets only they would need; if fewer than `least` are good overall, there is no plan. The main street runs from the crossing straight through, a second crosses it in the middle, and that crossing becomes the heart. The block beside it holds the `centre` buildings (the forum). `wall_grid` then puts a wall `out` metres outside the plan, with gates where the main streets leave.

Planned streets are graded and named in advance; households settle them through the ordinary slots and scores.

### A town that empties (`past.py`)

`dwindle` sets the town emptying over `years`: each turn, households highest on `where` move out until about `keep` are left. Empty houses stand for `decay` years and their plots lapse later. Compounds are given up partway through. Planned streets nobody lives on become **traces**. A building of a material with `rock` leaves a **ruin** with a stock of stone equal to its area. When fewer than 12 households are left, the wall becomes stretches of **old wall** about 24 m long, of the wall's own material, and the bridge and every place with the role `trade` are given up. Each remnant lasts a drawn number of years (times one draw of `luck` for the town), then is lost under the soil.

`wear()` lets travellers find their way again over what stands: paved planned streets and traces are cheap to walk (traces by their drawn `ease`), ruins cost a little more, old walls much more. Through roads nobody needs any more are given up, and planned streets that travellers use get through traffic. The weights of the trade routes are taken anew, as they are that year.

### One people after another

`succeed` hands the town to the next people listed under `[[then]]`. `Town.adopt()` makes them a `People`, with their plots, agents, words, layers and events, and `Town.people` is them from then on. Peoples still to come wait in `Town.coming` as the loader gives them.

What comes from outside goes on. `T.site` and `T.context` (`Outside`) hold the events and layers of those parts: their dates are drawn once, and what has happened does not happen again. The later people have the context that their `[[then]]` entry names, or that of the scenario file it names, or else the one there is. The same file simply carries on, with the first scenario's changes to it; `changes` may not touch it, nor the site's events. Another file takes the place of the old one, and draws with the number of the people it came with. `T.contexts` lists all there have been. The first and last year are always those of the first context.

Every record keeps the number of the people who held the place when it was made (`people`); the town gets a new name, and the outside places new names, except those a route of the same context leads to. Another context brings its own routes, which take places by the same rule. The places and roads stay where they are; a place that no route takes any more weighs what it did when the tracks were laid. Trades the newcomers do not have are dropped. If fewer than `settled` households are left, the newcomers choose their own heart by the usual rules plus weights of their own (`centre`, such as `old_wall` and `ruins`). Slots are marked out afresh along every road.

What the remains do afterwards follows from costs and weights, not from any rule about Romans:

- **Old streets** make walking cheaper (`going`), so lanes and travellers follow them. A new lane that runs along a trace takes its exact line (`snap`). Instead of cutting a new lane, the town may clear an old street that starts from a live one, if the ground it reaches is wanted at least as much, with `[lanes] old` as the advantage (`reopen`). A new street on a trace's line is marked `old`, which the `old_street` field reads.
- **Ruins** are quarries: they add to the supply of stone (`salvage`), a stone building takes its stone from the nearest ruin within a day's carting (`rob`) until the stock runs out, and ground built over is cleared of them.
- **Old walls** block building and walking until robbed or fallen. The `old_wall` field rewards living inside one, and `enclose` with `repair` mends what stands if that is less work.
- A plot that meets an old street ends there, if that leaves it most of its ground (`build_over`), so the old grid shows in the line of the plot ends.

---

## 10. The output file

`export.export()` writes a JSON array with one record per line. Nothing in it depends on Python.

1. A `meta` record: name, seed, the scenario and options it was made with, map size, years, the heart (and `heart_was`, as [until, place], if it moved), street widths, the log, the eras that reached this town (both with the `part` they came from), rock layer names, outside places, the trades, the closing question, and with several peoples, who held the town when.
2. A `grid` record: height, rock and flood land at twice the cell size.
3. `map` records: charted fields (land value, nuisance, privacy) every 50 years.
4. `contour` lines every 4 m, the `river` outline as it was at first (what it took since are records of the kind `lost`), and on a coast the sea `depth` at each chart.
5. The countryside (`countryside()`): trees on a jittered 13 m grid, each with the year it was cut; fields as Voronoi cells about 118 m across, minus water and roads. How far out fields reach grows with the town (`150 + 21 sqrt(plots)` metres from the heart, by decade); a field is laid out when that reach covers it, gives way where lanes cross it, and ends when more than 22% of it is built over. Between two peoples, given-up fields may grow back to wood (`regrowth`).
6. Every record of the town: `id`, `kind`, `start`, `end`, `maker`, `cause`, `why`, `replaces` and the kind's own keys (`road`, `plot`, `material`, `use`, `trade`, `floors`, `grade`, `through`...), with geometry `g` as a flat list of coordinates. Courts are written as `holes`, earlier outlines of a plot as `was`, and years a plot or house stood empty as `empty`. A plot, building or compound has `people`, the number of the people who built it, unless it was the first (0). A house put up later on a Roman plot is the later people's, and the plot stays Roman.

Records made and unmade in the same turn are left out, and anything that replaced them points through to what they replaced.

---

## 11. Making the pictures

The images in [section 3](#3-a-river-town-grown-step-by-step) come from `docs/figures.py`:

```bash
pip install matplotlib
```

```bash
python docs/figures.py
```

It grows the `rivertown` scenario with seed 2 once (about a minute), copies a few working maps out of the run without changing it (the free slots and their scores, the walking distance, the target of a lane, land value and nuisance), and draws the town in any year by filtering the records on their dates. It writes `docs/images/*.png`.
