# Sprint: cultures as parts, an oasis, and a Central Asian caravan city

Dec 27, 2026. Status: planned, nothing built yet.

## Goal

Make cultures easier to write, combine and reuse, then prove it with a new place and a new people.

- **Phase A, refactor.** A scenario gets a third part, a **context**, for what happens from outside. A culture becomes a **people** the code holds as one object, not a file it reads from everywhere. Pieces that several cultures share, such as a courtyard house or the institutions of an Islamic town, become **traditions** a culture can name. The scenario model is free to change; what towns do should change only on purpose.
- **Phase B, new content.** An oasis site, a Silk Road context and a Central Asian culture of its own, researched first. Together they make a caravan city. If there is time, two peoples live in that city at once.

Phase A is worth doing even if phase B slips. Every later culture (Greek, Egyptian, Maya) will be cheaper for it.

The data model and architecture are at an early stage, and this sprint is still finding the abstractions. The aim is towns that make sense, tell stories and differ from each other (`planning/what-makes-a-good-town.md`), not towns that stay as they are.

Background: `ideas/more-cultures-and-sites.md`.

## What makes cultures hard to change today

| Problem | Where | Effect |
| --- | --- | --- |
| A culture holds its whole history | Plague is in both `northwest-europe.toml` and `maghreb.toml`; the end of the western empire is in `roman.toml` | A period can't be shared by several peoples, or a people moved to another period |
| The town *is* one people at a time | `Town.adopt` swaps `self.sc` whole, and code reads `self.sc[...]` in about 50 places across `town.py`, `events.py`, `past.py`, `plan.py`, `shore.py` | Two peoples at once is impossible, and it is hard to see what a culture controls |
| Each culture is one long file | 324 to 615 lines each; the medina's mosques, baths and funduq would be copied whole into any other Islamic town | Writing a culture means copying another and editing it |
| Some features are special names in code | `T.market` and `T.hall` are checked by the sea (`shore.py`), lanes (`town.py`), the empty town (`past.py`) and the viewer (`export.py`) | A bazaar or a citadel can only stand in for them by pretending to be them |
| Every culture must give every word | `TEXTS` in `scenario.py` requires 19 words, including ones for mechanisms the culture never uses (rooms over lanes) | Noise in each file, and a word missing for one mechanism fails the whole culture |
| Small choices still in code | Rear buildings are always timber (`town.py`), an old wall is always stone (`past.py`), the lane reach is a formula in `Town.lane` | A desert town gets timber sheds |

## The parts after the refactor

| Part | Holds | Folder |
| --- | --- | --- |
| Site | Land, water, rock, and what nature does | `scenarios/sites/` |
| Context | Dated layers and events from outside: trade and its routes, rule, war, plague, faith | `scenarios/contexts/` (new) |
| Culture | One people: plots, streets, lanes, household needs, agents, materials, words, names, the techniques of its builders. May name traditions | `scenarios/cultures/` |
| Tradition | A piece several cultures share: a plot form with its settings, a set of agents, materials | `scenarios/traditions/` (new) |
| Scenario | This culture on this site in this context: map, name, founding words, events tied to the place, who comes after or lives alongside | `scenarios/` |

**What goes where.** If the same thing would happen to a different people in the same place and time, it is context. If it depends on how these people build or what they want, it is culture. If two cultures would write it the same way, it is a tradition. Calls that are not obvious go in `DECISIONS.md`.

**Principles for the refactor.**

- **The model may change freely.** File layout, keys and classes are what this phase is for. No test compares the old scenario data with the new.
- **Towns change only on purpose.** After each step, compare the viewer towns with those before it. Identical is the easy case. A difference is fine if it can be explained and the towns still look right; one nobody can explain is a bug. This is a check while working, not a test that stays.
- **Data says what, code says how.** No culture's word, material or date in Python.
- **Each mechanism declares what it needs** (settings, words, fields, site features), and the loader checks only those. This is already true of verbs and fields; it should be true of everything.
- **Features are asked for by role, not by name.** Code asks "what must the sea spare?", not "is this the hall?".

## Tasks

Sizes are relative: S is a small change in one place, M touches several, L needs design.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| | **Phase A: refactor** | | |
| 1 | Tests: rules, structure, small scenarios | L | |
| 2 | Context as a third part | M | 1 |
| 3 | Move the existing context out of the cultures | M | 2 |
| 4 | The people as one object | L | 1 |
| 5 | Roles instead of special features | M | 4 |
| 6 | Words and settings declared by mechanism | M | 4 |
| 7 | Traditions: shared pieces of culture | M | 2 |
| 8 | Trade routes whose weight changes over time | M | 2 |
| 9 | A written guide to the format | S | 2 to 8 |
| | **Phase B: new content** | | |
| 10 | Research note: Central Asian towns (**done**) | L | |
| 11 | Research note: oases and caravan trade (**done**) | M | |
| 12 | The oasis site | L | 11 |
| 13 | The Silk Road context | M | 8, 11 |
| 14 | The Central Asian culture | L | 7, 10 |
| 15 | Caravan city and Saharan ksar scenarios | M | 3, 12 to 14 |
| 16 | Two peoples in one town (stretch) | L | 4, 15 |

Tasks 10 and 11 need no code and can run alongside phase A.

If the sprint runs short, drop 16 first, then the Saharan ksar in 15, then 8 (the city keeps one trade volume). Phase A without 8 is still whole. The sprint is large; splitting it at the phase line into two sprints is a fair choice.

## Phase A: refactor

### 1. Tests: rules, structure, small scenarios

`pytest` and a `tests/` folder, run by hand with one command. Nothing runs on GitHub. Three kinds of test, and each later task adds its own:

**Rules every town must obey.** Task 3 of `planning/sprint-testing-and-speed.md` lists them, with two traps to avoid: plots do not overlap, every house reaches a road out, no lane crosses a standing wall without a gate, nothing stands in open water, every record has a maker, a cause and sensible dates. They run on a few seeds of every scenario, and a new scenario joins by itself. The five lanes already known to cross walls are listed as exceptions, not hidden by a looser rule.

**Structure.** These keep the parts apart after the refactor. Each arrives with the task that makes it true:

| Test | With task |
| --- | --- |
| A context, tradition or site that holds what belongs to another part is refused | 2, 7 |
| Only the loader and `people.py` read scenario data directly | 4 |
| No code asks for a feature by name where a role would do | 5 |
| Every word and setting the code reads while a town grows was declared by a mechanism | 6 |
| Adding, removing or moving a layer or event leaves the dates of the others alone | 3 |

**Small scenarios for new behaviour.** Tiny maps with few houses in `tests/scenarios/`, each made to show one thing, such as a route that closes. They test what the town does, not how the data is laid out, so they survive changes to the model. How small a town can be and still behave has to be tried.

**Sense, against chance.** For each agent with a strong need, a batch of towns is checked for whether it stands where that need says, more than random plots would. `planning/what-makes-a-good-town.md` explains this, and why story and variety are left to a report and a look.

Also a page, not a test, that shows a batch of seeds side by side with their events on timelines. And a script that regrows the viewer towns and reports what differs from `web/`, for the check described under "Principles".

*Done when* the check against chance passes for real towns and fails for dull ones, the rules run on all five scenarios, each rule has been seen to fail on a town broken on purpose, and one small scenario works as a pattern for the rest.

### 2. Context as a third part

- `[parts]` takes an optional `context` beside `site` and `culture`.
- A context may hold `[context]` (title and years), `[[layers]]`, `[[events]]`, `[[routes]]` (task 8) and `[names]` for the places its routes lead to. Any other key is an error that names it.
- `combine` lays the parts in the order culture, site, context, scenario. As now, two parts may not set the same thing.
- **Event order.** Events are tried in list order each turn. Context events go after the site's, and one that must run earlier names its place with `before`.
- **Settings.** A context's layer may change a setting the culture defines, such as `trade.volume`. The defaults stay in the culture.
- **`[[then]]`.** A later people inherits the context unless its entry names another. The Roman grid needs this: the Roman context ends with the empire, and the medieval one begins with the newcomers.
- The viewer says which part each event and layer came from.

*Done when* an empty context gives the same town as none, and a context that sets what the culture sets stops with a clear message.

### 3. Move the existing context out of the cultures

| Context | From | Takes |
| --- | --- | --- |
| `medieval-europe.toml`, 1000 to 1750 | northwest-europe | trade picks up, the land market, cannon, plague |
| `medieval-maghreb.toml`, 800 to 1900 | maghreb | caravans come more often, conquest, plague |
| `roman-west.toml`, 50 to 700 | roman | trade dries up, the decline, the last households leaving |

Stone, brick and upper floors stay (how the builders work), as do the hall, market, wall, suq, kasbah and church (what they build). A wall is a political decision with a culture's shape. It stays in the culture until a context can ask a culture to build something, which is left out.

A layer's and an event's draws come from the seed and their `id`, so moving them keeps their dates. The order of events may shift, and a town with it. Use `before` where the order matters to the story, not just to keep old towns alike.

*Done when* every scenario names a context, these items are out of the cultures, and any change in the viewer towns is explained.

### 4. The people as one object

A `People` class (in a new `rivertown/people.py`) built from a culture, holding what `Town.adopt` sets up today: plot form, words, names, layers, trades, dead-end rules, event fates and growth. It answers questions such as `people.needs('household')`, `people.word('gate', place=...)`, `people.setting('trade.volume', t)`.

- `Town` holds `self.peoples` (who has held the place, in order) and `self.people` (who holds it now). Every `self.sc[...]` and `T.sc[...]` outside the loader goes through the people, or through the town for what belongs to the place (map, time, site).
- Every plot, house and compound records its people. The viewer's "People" colouring and `export.form` read that, not the period dates.
- `adopt` becomes "a new people arrives and becomes the one that builds". Task 16 then only has to let more than one build.

This task is mostly moving lines, but it touches nearly every file. Do it in small commits, with the tests run on each.

*Done when* the structure test finds no scenario data read outside `scenario.py` and `people.py`, and any change in the viewer towns is explained.

### 5. Roles instead of special features

Replace `T.market`, `T.hall` and the checks against them with **roles** that any feature can have, given in data on the event or agent that makes it:

| Role | Meaning | Asked by |
| --- | --- | --- |
| `centre` | The wall goes round it, and lanes keep clear of it | `round_houses`, `Town.cut` |
| `spared` | The sea never takes it | `shore.py` |
| `shops` | Holds the cells that shop trades rent | `Town.let` |
| `trade` | Closed when nobody comes to trade | `past.finish` |

The hall gets `centre` and `spared`. The market gets those and `shops` and `trade`. A bazaar, a citadel or a caravanserai can then take whichever fits. Also move the two hard-coded materials into data: rear buildings take the culture's `yard_material`, and an old wall the material of the wall it came from.

*Done when* `T.market` and `T.hall` are gone, and any change in the viewer towns is explained.

### 6. Words and settings declared by mechanism

Each mechanism lists the words and settings it uses, as verbs list their parameters now. Rooms over lanes need `cover` and `cover_use` and `lane.cover_rate`; gates opened later need `gate_later`. The loader asks a culture only for what the mechanisms it turns on need, and says which mechanism wanted a missing word. The northwest European file then drops what it holds only to satisfy the check.

*Done when* a culture without rooms over lanes needs neither word nor setting, and any change in the viewer towns is explained.

### 7. Traditions: shared pieces of culture

A culture may begin with `uses = ["traditions/courtyard-house.toml", ...]`. Each tradition is laid under the culture in order, with the same rules as parts: tables combine key by key, and agents, events and layers combine by id. The culture can change any detail.

To start, two traditions taken out of the files that exist:

- `courtyard-house.toml`: the `courtyards` plot form with its settings, as the Maghreb and Roman cultures share them where they agree.
- `islamic-town.toml`: congregational and neighbourhood mosques, the bathhouse and the funduq, with their buildings and needs.

The Maghreb culture then names both, and keeps only what is its own. The Central Asian culture (task 14) will name both as well.

*Done when* the Maghreb culture uses both traditions, is much shorter, and any change in its towns is explained.

### 8. Trade routes whose weight changes over time

Today each place on the map edge gets one weight, drawn between 0.5 and 1.6 (`roads.destinations`). Only `trade.volume` changes it over time, for all places together.

- A context's `[[routes]]` names a route with an `id`, a `weight`, and the side it leaves from (a compass direction, or `any`). Each route takes one edge place.
- Each route has a setting, `route.<id>.weight`, which layers change.
- `roads.tracks` keeps each track's flow by route, as it already keeps the share that came by sea. `Town.traffic` weighs each share by its route's weight at the date.
- Places a context doesn't name stay as they are.

*Done when* a small test scenario that shuts one route at 1300 moves the busiest street off that road within decades, and any change in the viewer towns is explained.

### 9. A written guide to the format

Today the keys are explained in comments in `northwest-europe.toml`, and other files point there. Write `docs/scenario-format.md`: the five parts, what each may hold, how they combine, and every key with what it does. Keep the comments in files for what is particular to each.

*Done when* someone could write a new culture from the guide and an existing file, without reading Python.

## Phase B: new content

### 10. Research note: Central Asian towns

`ideas/central-asia-research.md`, marked the same way as the Roman and medina notes (documented, weak, disputed, not found). The region is Transoxiana and its neighbours, with Bukhara, Samarkand, Khiva, Merv and Kashgar as the models, and Panjikent for the town before Islam. Questions:

- **The parts of a town:** citadel (ark), inner town (shahristan), outer town (rabad), and how the town grew out of one into the next.
- **Quarters:** the mahalla, its size and who lived in it. Its centre (guzar), with a mosque, a pool (hauz), a teahouse and a few shops. Whether quarters were walled or gated.
- **Houses:** courtyard houses (hauli) with an outer and an inner court, plot sizes, flat roofs, upper rooms. Rammed earth (pakhsa), mud brick and fired brick, and who could afford which.
- **Streets:** how much the lanes resemble a Maghreb medina, and where they differ. Dead ends, and who owned them.
- **Water:** canals (aryk) through the streets, pools in each quarter, and how water decided where people built.
- **Trade:** domed crossings (chorsu, taq), covered bazaars along the main streets, caravanserais and where they stood (at the gates or inside), money changers, warehouses.
- **Institutions:** congregational mosque, madrasas, khanaqahs, baths, shrines, and cemeteries inside the town.
- **Peoples living together:** Sogdian, Persian, Turkic, Jewish, Armenian, Indian and Chinese merchants. Did they live in quarters of their own?
- **Periods:** Sogdian (before about 700), early Islamic and Samanid, Karakhanid, the Mongol destruction of 1220, Timurid, Shaybanid and the khanates, the Russian conquest from 1865.

*Done when* each question has an answer with a source, or is marked not found.

### 11. Research note: oases and caravan trade

`ideas/oasis-caravan-research.md`.

- **Water:** springs, wells, qanat, foggara, karez; how water was shared and who held shares; how much ground a flow could keep green, and how many people it could feed.
- **Layout:** where the old town stood against the gardens; covered lanes; the walled ksar. Models: Ghadames, the Mzab, Timimoun, Siwa, Turpan.
- **Caravanserais:** size, number in a town, where they stood.
- **Route dates:** Silk Road (Han, Tang, the break after 750, the Mongol peace, the sea route after 1500); trans-Saharan (8th century, Almoravids, Mali and Songhai, the shift to Atlantic ports).
- **What happens to oases:** springs that fail, sand, flash floods.

### 12. The oasis site

A new kind, `Oasis` in `rivertown/land.py`, with `scenarios/sites/oasis.toml`.

- **Land:** a dry plain, gently tilted, with low ridges. Water from one or two springs, or a qanat line surfacing at the foot of higher ground. No river; open water is a pool or none. A dry wadi may cross the map and flood rarely.
- **Gardens:** spread downhill from the outlet as far as the water reaches, about 1 to 2 ha of palms for each litre a second. A new field `garden` (1 inside, falling off at the edge) lets agents avoid building on them. That people did so on purpose is a guess: the sources give defence and the slope of the water as reasons. The map shows them as `trees` country.
- **Start:** at the outlet, or on a rise beside the gardens. The best houses are at the top of the water.
- **Size:** the site sets a ceiling of households from its flow, which lowers the culture's `max_houses` where that is higher.
- **Events:** the flow falls slowly over decades and the lowest gardens die first; a rare flash flood; sand advances where gardens are given up. How often any of these struck was not found.

`Land` measures distance from open water (`to_water`, `away`, `d`), and a site with almost none may break those. Check them first.

Left out: water shares that households own and trade. They were real property, but no source ties them to where people built.

*Done when* the medina culture on this site grows a compact town beside mostly unbuilt gardens on most seeds.

### 13. The Silk Road context

`contexts/silk-road.toml`, about 500 to 1900: routes east and west, a minor one north, and layers for the periods from the research. Events: a war closes the road east, conquest (1220 above all), plague along the route, the trade moving to the sea.

A `trans-saharan.toml` for the Saharan ksar is a small extra if time allows.

*Done when* it loads with the Central Asian culture, and the busiest street follows the busiest route of the time.

### 14. The Central Asian culture

`cultures/transoxiana.toml`, from `ideas/central-asia-research.md`. It names the `courtyard-house` and `islamic-town` traditions and changes what differs:

- **The quarter is the unit of growth**, not the dead end: one street with its lanes, about 50 houses, one mosque. When a rich resident builds a second mosque, the quarter slowly splits. This is new, and the best source of stories in the research.
- **Pools** fed by canals, each serving one or a few quarters, often beside the mosque and paid for by a rich resident. No neighbourhood teahouses, at least in Bukhara.
- **Bazaar streets** with a domed building where they cross, with the `shops` and `trade` roles.
- **Caravanserais among the bazaars**, about one to 290 houses, more when routes are busy. At the gates: not found.
- **Many madrasas** (about one to 110 houses) and few baths (about one to 700).
- **A citadel** beside the walled inner town, with the `centre` and `spared` roles. A later wall may take in the outer town.
- **Earth on timber frames** for houses, fired brick for monuments, almost no stone.
- **A sack can move the town** to a new site beside the old one, as at Samarkand and Merv after 1220.

The ratios are rough. Plot sizes and the share of dead ends were not found, so they are borrowed from the Maghreb culture and marked as guesses. The `islamic-town` tradition must leave its ratios to each culture.

Where the research shows a difference from the Maghreb, such as how many houses share a mosque, it becomes a different setting, not a new mechanism, if possible.

*Done when* the culture loads, its file holds only what differs from its traditions, and every choice is traced to the research note or marked as a guess.

### 15. Caravan city and Saharan ksar scenarios

| Scenario | Site | Culture | Context |
| --- | --- | --- | --- |
| `caravan-city.toml` | oasis | transoxiana | silk-road |
| `saharan-ksar.toml` | oasis | maghreb | trans-saharan |

Same site, different peoples and contexts, which is what the refactor is for. Both join the viewer menu with a chosen town.

*Done when* both grow on most seeds, and in the caravan city a period with the road east closed shows as a decline you can see.

### 16. Two peoples in one town (stretch)

With the people as an object (task 4), let a scenario list peoples who live **with** the first: `[[with]]`, each a culture and a `share` of newcomers, with optional `changes`.

- Newcomers are drawn by share, and each scores places by its own people's needs.
- A new field, `kin`, counts only one's own people nearby, so quarters can form.
- Each people founds its own compounds, by its own `when`.
- Shared: streets, lanes, plot form, materials, the context. These come from the first people.

Left out: a plot form for each people, and walls between quarters. Both need the plot form and lane rules to vary across the map.

*Done when* a caravan city with a second people of 15% shows a quarter of its own, with its own place of worship, on most seeds.

## Left out on purpose

- **A context that asks a culture to build something**, such as a war that brings a wall.
- **Water shares** at the oasis.
- **Plot forms that vary across the map**, which a Greek grid beside an Egyptian town would need.
- **Other cultures** from `ideas/more-cultures-and-sites.md`.

## Risks

- **The refactor touches nearly everything.** Small commits, the rules, and the comparison of viewer towns are the protection. The rules catch broken towns, not dull ones, so look at the maps too.
- **Traditions become a second inheritance tree.** Keep them one level deep: a culture uses traditions, and a tradition uses nothing.
- **The line between culture, tradition and context is blurry.** Record each call and move on.
- **Research for Central Asia is broader than for one town.** Keep to what the generator can use: plots, streets, quarters, institutions, water and dates. Leave architecture and ornament out.
- **The oasis site is the largest piece of new code**, and `Land` assumes open water.
