# Sprint: context as its own part, an oasis, and caravan towns

Dec 27, 2026. Status: planned, nothing built yet.

## Goal

A scenario is put together from three parts instead of two: a **site** (the land), a **culture** (who builds, and how) and a **context** (what happens to them from outside: trade, rule, war, plague, faith). The same context can then be used with several cultures, and the same culture can live through several contexts.

The sprint then uses the new part. It adds an oasis site and a Silk Road context, and from those it builds caravan towns. If there is time, it lets two peoples live in one town at once.

Background: `ideas/more-cultures-and-sites.md` describes the sites and cultures, and the answer that led here is summed up under "Why a third part" below.

## Why a third part

Today a culture file holds a people's whole history. The northwest European culture has the Black Death in it, and so does the Maghreb, each with its own copy and its own dates. The Roman culture has the end of the western empire written in as "Trade dries up". There is nowhere to say "the Silk Road is busy from 600 to 1400" once and have it apply to every people in a caravan town.

| Part | Holds | Does not hold |
| --- | --- | --- |
| Site | Land, water, rock, and what nature does (storms, silting, sand) | People |
| Culture | Plots, streets, lanes, agents and their needs, materials, words, names, and the techniques of its own builders | Dated events that come from outside |
| Context | Dated layers and events of kinds economy, politics, war, religion and disease; trade routes and how busy they are | How anything is built |
| Scenario | This culture on this site in this context: map, name, founding words, events tied to the place, who comes after | |

**Rule of thumb for what moves.** If the same thing would happen to a different people in the same place and time, it goes to the context. If it depends on how these people build or what they want, it stays in the culture.

Some events sit across the line. A wall is political (a ruler decides to build it, in war) but its shape and gates are the culture's. In this sprint such events stay in the culture. A later step could let a context *trigger* an event that a culture *describes*, but that needs design and is left out.

## Tasks

Sizes are relative: S is a small change in one place, M touches several, L needs design. Tasks are in the order to do them.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 1 | A way to tell that towns stay the same | S | |
| 2 | Context as a third part | M | 1 |
| 3 | Move the existing context out of the cultures | M | 2 |
| 4 | Trade routes whose weight changes over time | M | 2 |
| 5 | Research note: oases and caravan towns | M | |
| 6 | The oasis site | L | 5 |
| 7 | The Silk Road and trans-Saharan contexts | M | 4, 5 |
| 8 | Caravan town scenarios | M | 3, 6, 7 |
| 9 | Two peoples in one town (stretch) | L | 8 |

If the sprint runs short, drop 9 first. It is the largest piece of new design, and it is worth a sprint of its own. Tasks 2, 3 and 6 are the core.

### 1. A way to tell that towns stay the same

Tasks 2 and 3 are pure refactors and should leave every viewer town byte for byte the same. Task 2 of `planning/sprint-testing-and-speed.md` (same seed, same town) does exactly this, but that sprint has not been built. Either do its tasks 1 and 2 first, or write a small script here that regenerates the 17 viewer towns and compares them with `web/`, to be folded into the test sprint later.

*Done when* one command says whether all 17 towns are unchanged, and changing one weight makes it fail.

### 2. Context as a third part

- `[parts]` takes an optional `context = "contexts/<name>.toml"` beside `site` and `culture`. The files live in a new folder, `scenarios/contexts/`.
- A context may hold only `[[layers]]`, `[[events]]`, `[[routes]]` (task 4), `[names]` for routes and places, and a short `[context]` table with its title and the years it covers. Anything else is an error that names the key, as for sites and cultures today.
- `combine` in `rivertown/scenario.py` lays the parts in the order culture, site, context, scenario. As today, two parts may not set the same thing (`own`).
- **Order of events.** Events are tried in list order each turn, and the site's events come after the culture's so that "what the water does comes last". Context events go after the site's. A context event that must run earlier names its place with `before`, as a scenario's can now.
- **Layers and settings.** A context's layer may change any setting the culture defines in `[settings]`, such as `trade.volume`. The defaults stay in the culture. A setting the culture does not have is an error, as now.
- **`[[then]]`.** A later people inherits the context unless its entry names another with `context = ...`. The Roman grid scenario needs this: the Roman context ends with the empire, and the medieval one starts with the newcomers.
- The viewer's event list and key show which part an event or layer came from. The context's title goes in the town's header.

*Done when* a scenario with an empty context file gives the same town as one without, and a context that sets something the culture also sets stops with a clear message.

### 3. Move the existing context out of the cultures

Three contexts to start with. This list is a proposal, to check against the files:

| Context | Takes from | Layers and events |
| --- | --- | --- |
| `medieval-europe.toml`, 1000 to 1750 | northwest-europe | trade picks up, the land market, cannon (artillery), plague |
| `medieval-maghreb.toml`, 800 to 1900 | maghreb | caravans come more often, conquest, plague |
| `roman-west.toml`, 50 to 700 | roman | trade dries up, and the decline and the last households leaving |

What stays in the cultures: stone, brick and upper floors (how their builders work), and the hall, market, wall, suq, kasbah and church (what they build, with their shapes). The earthquake belongs to the site in principle, but only the Maghreb has one. Move it to a site only if a second site wants it.

Two things to watch:

- **Identical towns.** A layer's and an event's draws come from the seed and their `id` (`Layers`, `events.Fate`), so moving them keeps the dates. What changes a town is the order of events, so each moved event keeps its old place with `before`.
- **Plague in two places.** Both cultures date plague to 1348, but the contexts stay separate. They differ in more than plague, and a shared "Black Death" file can come later if a third context wants it.

*Done when* every scenario names a context, the three cultures hold no layers or events from the table, and all 17 viewer towns are unchanged (task 1).

### 4. Trade routes whose weight changes over time

Today the places on the map edge get a weight drawn once, between 0.5 and 1.6 (`roads.destinations`). Only one setting, `trade.volume`, changes it over time, for all of them together. A caravan town needs routes that rise and fall on their own: the road east busy under the Tang and the Mongols, quiet in between, and the sea route taking the trade at the end.

- A context's `[[routes]]` names a route with an `id`, a `weight`, and the side of the map it leaves from (`side`: a compass direction, or `any`). Each route takes one of the places on the edge, and its weight replaces the drawn one.
- Each route gets a setting, `route.<id>.weight`, which layers can change like any other.
- Traffic keeps how much of each track's flow belongs to each route, as it already does for the sea (`sea` in `roads.tracks`). `Town.traffic` then weighs each share by its route's weight at the date, where today it uses `trade.volume` alone.
- Places a context does not name stay as they are, so no existing town changes.

*Done when* a scratch context that shuts one route at 1300 moves the busiest street away from that road within a few decades, and the towns from task 3 are unchanged.

### 5. Research note: oases and caravan towns

`ideas/oasis-caravan-research.md`, marked the same way as the Roman and medina notes (documented, weak, disputed, not found). Questions:

- **Water.** How oases got their water: springs, wells, qanat or foggara, karez. How it was shared out (by time, by volume) and who held the shares. How much ground a given flow could keep green, and how many people.
- **Layout.** Where the old town stood against the palm gardens. House and lane forms, covered lanes, the walled ksar. Models: Ghadames, the Mzab (Ghardaïa), Timimoun, Siwa; and Turpan and Kashgar for Central Asia.
- **Caravan towns.** Caravanserais: size, where they stood (at the gates or inside), how many in a town. Bazaars, money changers, warehouses. Merchant quarters by people and faith in Samarkand, Bukhara, Kashgar, Turpan.
- **Dates.** When each route was busy, and why it fell away. Silk Road: Han, Tang, the break after 750, the Mongol peace, the sea route after 1500. Trans-Saharan: the 8th century, Almoravids, Mali and Songhai, 16th-century decline.
- **What happens to oases:** springs that fail, sand, flash floods in a wadi.

*Done when* each question has an answer with a source, or is marked not found.

### 6. The oasis site

A new kind of site, `Oasis` in `rivertown/land.py`, with its file `scenarios/sites/oasis.toml`.

- **The land:** a dry plain, gently tilted, with low ridges or dunes. The water is one or two springs, or a line of qanat that surfaces at the foot of higher ground. There is no river, and open water is a small pool or none. A dry wadi may cross the map and flood in rare storms (the `flood` map).
- **Gardens:** the palm gardens spread from the water, as far as it reaches. They are good ground that people keep green and build on only when they must: building on them costs a household as a negative need (`garden`), and on the map they show as the existing `trees` country.
- **The start** is at the edge of the gardens, on dry ground just above them, where the caravan roads arrive (`Land.begin`, `promise`).
- **Fields for agents:** `water` already exists, as nearness to water. Add `garden`, which is 1 inside the gardens and falls off at their edge.
- **How big the town can grow** follows the water: the site sets a household ceiling from its flow, which lowers the culture's `max_houses` where that is higher.
- **Site events:** a spring weakens and part of the gardens dies (`depopulate` where `garden` is low), and sand advances on one side.

Left out: water as shares that households own and trade. That is the most interesting thing about oases, and the research will say whether it shaped where people built. It is a new mechanism, so it goes on the list for later.

*Done when* the medina culture on the oasis site grows a compact town beside its gardens on most seeds, and the gardens are mostly unbuilt.

### 7. The Silk Road and trans-Saharan contexts

- `contexts/silk-road.toml`, about 500 to 1600: routes east and west, plus a minor one north, and a later sea route that takes trade away. Layers for the periods from the research. Events: a war closes the road east, a conquest, plague along the route.
- `contexts/trans-saharan.toml`, about 750 to 1900: routes north to the coast and south to the Sahel. Its layers follow the empires and the shift of trade to Atlantic ports.

Both carry trade by caravan, so the caravanserai (task 8) feeds on their routes' traffic.

*Done when* both load with each culture they are meant for, and the busiest street follows the busiest route of the time.

### 8. Caravan town scenarios

| Scenario | Site | Culture | Context |
| --- | --- | --- | --- |
| `saharan-ksar.toml` | oasis | maghreb | trans-saharan |
| `caravan-city.toml` | oasis | see below | silk-road |

The two share the site and differ in context, so they show what the refactor buys.

- **A caravanserai**, a compound agent like the funduq but larger and walled, near a gate or on the road in. It grows in number with route traffic, by a `when` that reads the setting.
- **Which culture for the caravan city.** There is no Central Asian culture. Using the Maghreb culture with changes is quick and close in form (courtyard houses, quarters with their own mosque, bazaar, bathhouses). A culture file of its own (`cultures/transoxiana.toml`) is more honest but needs its own research. **This is the user's call**; the plan assumes the Maghreb culture with changes in the scenario, and a separate culture later.
- Both scenarios join the viewer menu, with a town chosen for each.

*Done when* both grow on most seeds, the viewer shows them, and in the caravan city a period with the road east closed shows as a decline you can see.

### 9. Two peoples in one town (stretch)

Today the town has one people at a time: `Town.adopt` swaps `self.sc` whole, and plots, agents, words, layers and events all follow it. A caravan city had merchants of several peoples at once, and Ptolemaic Egypt had Greeks and Egyptians.

A first version, kept small:

- A scenario lists peoples who live **with** the first: `[[with]]`, each a culture file and a `share` of newcomers, and optional `changes`.
- Each household and compound records its people. Newcomers are drawn by share, and each scores places by its own culture's household needs.
- A new field, `kin`, is like `neighbours` but counts only one's own people, so quarters can form. Each culture weights it in its needs.
- Each people founds its own compounds (its mosque, church or temple), by its own `when`.
- What stays shared: streets and lanes, plot form, materials, words, layers and the context. These all come from the first people.

Left out of the first version: a different plot form for each people (a Greek grid beside an Egyptian town), and walls between quarters. Both need the plot form and the lane rules to vary by place on the map, which is a larger change.

*Done when* a caravan city with a second people of 15% shows a quarter of its own, with its own place of worship, on most seeds.

## Left out on purpose

- **Context that triggers a culture's events**, such as a war in the context that makes the culture build its wall. Useful, but it needs a design for how the two refer to each other.
- **Water shares** at the oasis (task 6).
- **A Central Asian culture** of its own (task 8).
- **Other cultures from `ideas/more-cultures-and-sites.md`.** The Greek hill town and the Egyptian cultures come after this sprint.

## Risks

- **The line between culture and context is blurry.** The rule of thumb above will be wrong for some layers. Record each such call in `DECISIONS.md` and move on, rather than designing a perfect split.
- **Refactors that nearly keep the towns.** Moving an event can change the order in which events are tried, and that changes a town. Task 1 is there to catch it.
- **The oasis site is the largest piece of new code.** `Land` assumes some water to measure distance from (`to_water`, `away`, `d`). A site with almost no open water may break those, so check them first.
- **Research may change task 6.** If the sources show that water shares decided where people built, the oasis without them will be a weak model. The note should say so plainly.
