# Decisions

One line per decision, newest last. Who: **user** or the agent for a build step (**step N**). The plan is in [ideas/generalizing-the-generator.md](ideas/generalizing-the-generator.md).

| # | Date | Who | Decision | Why |
| --- | --- | --- | --- | --- |
| 1 | 2026-12-26 | user | Regional-level maps are out of scope for this project | Keep the project to one town at a time |
| 2 | 2026-12-26 | user | Refactor steps (1, 3, 5, 6) may drift slightly from the committed towns; judged by plot count, event log and a look at the map, not byte equality | Allow cleaner refactors |
| 3 | 2026-12-26 | user | Scenario and new data files are TOML (read with `tomllib`, Python 3.11+) | Comments and easier hand-editing |
| 4 | 2026-12-26 | user | Run steps back to back; stop only when a decision is genuinely the user's | Keep momentum |
| 5 | 2026-12-26 | user | One subagent per build step, run in order | User request |
| 6 | 2026-12-26 | coordinator | Add `networkx` to `requirements.txt` | `roads.py` imports it but it was missing |
| 7 | 2026-12-26 | coordinator | The four committed towns are the regression set: seed 3, seed 3 `--river 150`, seed 10, seed 15. Regenerate `web/*.json` whenever a step changes output | Keep the viewer in step with the code |
| 8 | 2026-12-26 | step 1 | Scenario lives at `scenarios/rivertown.toml`, default for `generate.py --scenario`; read by `rivertown/scenario.py` | Data outside the package, one file per town kind |
| 9 | 2026-12-26 | step 1 | Scenario grouped into tables `[map]`, `[time]`, `[growth]`, `[plots]`, `[traffic]`, `[materials.<name>]`, `[names]`, `[[events]]`; code reads them directly (no flat `rules` dict) | Later steps add sibling tables (`[fields]`, `[rock]`, `[[layers]]`); materials keyed by name so step 2 can add brick, earth |
| 10 | 2026-12-26 | step 1 | `rules.json` keys renamed in the move: `growth_mid/width` -> `growth.mid/width`, `plot_width/depth` -> `plots.width/depth`, `timber_life/stone_life` -> `materials.<m>.life` | Fits the grouped layout |
| 11 | 2026-12-26 | step 1 | Map globals removed: `Land` holds `W, H, C, NX, NY, XX, YY`; `noise`, `cell`, `xy` became `Land` methods; others read `self.land` | Per-world size, as the plan's Scale section asks; small change |
| 12 | 2026-12-26 | step 1 | `rivertown/data/*.json` deleted | Nothing reads them; one source of truth |
| 13 | 2026-12-26 | step 1 | Year literals in code (1000, 1180, 1250, 1330, 1400) and the founding log line left in code | Step 5 and step 6 own them |
| 14 | 2026-12-26 | user | River town materials are timber, stone and brick; no earth | Brick gives clay towns their own look |
| 15 | 2026-12-26 | user | Rock effect is "clear but shared": rock, haul distance, date and wealth all count; every town stays mixed | Visible geology without uniform towns |
| 16 | 2026-12-26 | step 2 | Rock lives in `[rock]` (`tilt`) and `[[rock.layers]]` from the bottom up, with `id`, `top` and only `stone` and `clay` (0 to 1); same heights and tilt as before | Geology map unchanged; no property nothing reads |
| 17 | 2026-12-26 | step 2 | `Land.sources(prop, x, y)` answers with quality and haul for each layer; haul is one cost-distance pass per layer over the ground, from any outcrop off the flood land (silt hides rock there) | Hills and the ford count in the haul; three cheap passes, once per town |
| 18 | 2026-12-26 | step 2 | Material is a weighted draw: pull x date x supply x nearness to the centre, with timber always in the draw and a small `imported` supply everywhere | No cut-offs, so every town stays mixed |
| 19 | 2026-12-26 | step 2 | One random draw per choice as before, and the tilt direction is always drawn even when `--tilt` sets it | Land and first roads are identical for any tilt; later history still drifts, because materials change how long houses last |
| 20 | 2026-12-26 | step 2 | Numbers set so timber at 1300 and 1500 stays near the old share; brick from 1420, full by 1700 | Keeps the great fire, and the rejection rate, as before |
| 21 | 2026-12-26 | step 2 | After a fire, timber's pull is halved (`after_fire`), replacing the flat bonus to stone and its year 1400 test | Works for any masonry; the fire cannot come before 1410 anyway |
| 22 | 2026-12-26 | step 2 | `burns` marks a material that always burns; stone and brick burn 55% of the time once the fire reaches them, as stone did | No material names in `do_fire` |
| 23 | 2026-12-26 | step 2 | Yard buildings stay timber, and the ruler's hall keeps its fixed materials | Sheds were cheap; a ruler can cart stone from anywhere |
| 24 | 2026-12-26 | step 2 | Viewer: brick takes the red that stone had, stone becomes slate blue-grey, gates stay red; a key now names the colours, and the rock layers when shown | Red reads as brick; the viewer had no key |
| 25 | 2026-12-26 | step 2 | `--tilt` is the compass bearing the layers rise towards (lower layers surface on that side) | Easier to read than an angle from the x axis |
| 26 | 2026-12-26 | step 3 | Fields are plain functions in `rivertown/fields.py`, registered by name; a field's shape and constants (reach, 0.06 slope, 26 m, cap of 3) are code, its weight is data | No expression language in TOML |
| 27 | 2026-12-26 | step 3 | Agents are `[agents.<name>.needs]` tables of `field = weight`; an unknown field stops the load and lists the valid names | A second agent is another table; typos fail before the run |
| 28 | 2026-12-26 | step 3 | A field works on a whole list of places at once, not one at a time | No slower than before (24 to 28 s a town), output byte-identical |
| 29 | 2026-12-26 | step 3 | `distance` is in hours on foot (4.8 km/h), so its weight is a round -10 instead of 1/480 per metre | Readable in the scenario |
| 30 | 2026-12-26 | step 3 | Inside and outside the wall are two fields, both 0 when no wall stands | The +0.45 and -0.25 are separate weights, and a later agent may want the outside |
| 31 | 2026-12-26 | step 3 | `wealth` is a named field with its fixed 260 m reach, separate from `nearness`, whose reach grows with the town; `build()` reads it | Same stand-in as before, now replaceable in one place |
| 32 | 2026-12-26 | step 3 | `pick_heart`, `lane` and `do_hall` keep their own scoring, and `settle` its cut-offs (0.95, then -0.2) | They multiply rasters or use raw height and straight-line distance, so moving them adds fields with one reader each; left for step 6 |
| 33 | 2026-12-26 | user | A town gets one church near the heart, then more in newer districts as it grows | Later churches mark where the town spread |
| 34 | 2026-12-26 | user | The first church may come before or after the market, varying by town | Some towns form around a church, others around a market |
| 35 | 2026-12-26 | user | No minimum size for the great fire; a small one no longer rejects a town | More stone and brick makes fires smaller |
| 36 | 2026-12-26 | step 4 | An agent with `project = "compound"` founds compounds: `act`, `found` and `site` in `town.py` do the work, `[agents.church]` holds everything about churches | The code never names a church; a scratch hospital needed only a new table |
| 37 | 2026-12-26 | step 4 | A compound's chance each turn is `chance` x the households without one, each compound serving `serves` (0.001 and 160 for churches) | One rule gives the first church, by chance and town size, and the later ones; the first comes before the market in half the towns |
| 38 | 2026-12-26 | step 4 | Compounds act only in turns without an event, and draw from their own random stream | One log entry a year; with no compound agent the towns are byte-identical |
| 39 | 2026-12-26 | step 4 | What an agent `emits` is a field by that name, summed over its sources and fading with straight-line distance; an unknown name still stops the load | Step 7 can add nuisance the same way; churches read `sanctity` with weight -6, so later ones go to other districts |
| 40 | 2026-12-26 | step 4 | New field `density`: households within 100 m, over 50 | `neighbours` stops at 3 within 26 m, too small for a yard; without it later churches went out into open country |
| 41 | 2026-12-26 | step 4 | Taking land is a `buys` table: at most `most` plots, each costing `price` off the site's score; without it an agent uses only free ground | The only means the church needs; `take` or `petition` can be added beside it |
| 42 | 2026-12-26 | step 4 | A plot more than 35% inside a new yard is bought whole, and the yard bends round the rest | No half-cleared plots; yards take their edges from the plots, as real ones do |
| 43 | 2026-12-26 | step 4 | Churches are always stone, and the great fire goes round them and their yards | Like the ruler's hall; churches outlast houses, and the open yard stops the fire |
| 44 | 2026-12-26 | step 4 | The market shares its edge with a yard already there and opens on the roomier side; the wall goes out round a yard it would touch; the ring street is smoothed less if it would clip one | Nothing cuts a yard |
| 45 | 2026-12-26 | step 4 | A fire that burns nothing leaves a log line and no burnt area | Follows from dropping the minimum |
| 46 | 2026-12-26 | step 4 | Viewer: any compound is drawn green with its buildings outlined, and named after the gates and events, below its yard if there is no room above; only the first of each kind is marked on the slider, by the log's `short` | Any new kind shows without viewer changes; labels do not crowd |
| 47 | 2026-12-26 | user | Each era reaches a town earlier or later depending on the seed | Variety between towns |
| 48 | 2026-12-26 | user | Plague can strike the river town after about 1340, in some towns only: houses empty, plots merge, growth takes decades to recover | Variety; proves events need no new code |
| 49 | 2026-12-26 | user | All events are optional, including hall, market, bridge, wall, fire and wall removal; `check()` no longer requires any | Variety in generated towns is desirable |
| 50 | 2026-12-26 | user | First churches may keep buying 2 to 5 plots near the centre | They stay close in, and the buying leaves history to find |
| 51 | 2026-12-26 | user | Step 7 trades are tanners, dyers and smiths; no mills | Three patterns to compare; mills need weirs and channels, a new kind of feature |
| 52 | 2026-12-26 | step 5 | A setting is a named number: `[settings]` gives its default, a layer's `sets` changes it, `Town.now(name)` reads it. The names live in `rivertown/layers.py`; an unknown, missing or non-numeric one stops the load | A layer cannot set something no code reads, and step 10 can add names for a culture |
| 53 | 2026-12-26 | step 5 | Six layers: trade, masonry, upper floors, land market, brickmaking, artillery. A layer has `id, kind, title, marks, start, full, end, spread, sets`; `end` works but no layer uses it yet | Shape shared with the dungeon plan; room for leaders, cultures and religion |
| 54 | 2026-12-26 | step 5 | With `full`, a number moves evenly from its old value at `start` to the new one; without it, it changes at once. Where layers overlap, the later start goes on top | Covers trade, stone and brick (gradual) and floors and merging (sudden) with one rule |
| 55 | 2026-12-26 | step 5 | A layer comes up to `spread` years early or late, evenly spread, in whole turns: trade, floors and plot joining 40, masonry and artillery 50, brick 60. The draw uses only the seed and the layer's id | Stone always comes before brick (130 years at least), and adding or reordering layers moves no other layer |
| 56 | 2026-12-26 | step 5 | Each material's pull is a setting (`material.<name>.pull`) in place of `pull`, `from` and `full` | One rule for all materials; a later layer can lower timber's pull when woods run out |
| 57 | 2026-12-26 | step 5 | Upper floors start in 1255 and plot joining in 1335, not 1250 and 1330; trade is written as 4 times by 2050 | The old tests were `> 1250` and `> 1330`, so these are the same turns; trade keeps its old slope. With all spreads 0 the towns are identical to before |
| 58 | 2026-12-26 | step 5 | An event may name a `layer` it waits for; the wall comes down once artillery has arrived, in place of `earliest = 1590` | That was always the reason given; step 6 can fold it into general preconditions |
| 59 | 2026-12-26 | step 5 | Turn cadences count from the first year, with lanes given up on every third turn from the second | Any shift works, not only multiples of 150 years, and the old towns stay the same |
| 60 | 2026-12-26 | step 5 | Viewer: slider, playback and age colours take their range from the file. Layers that arrive while the town stands show in the line of text and with the step buttons, but get no mark on the slider and no log entry; an event in the same year goes first | Tells the story without crowding the slider; a log entry would also hold up compounds that turn |
