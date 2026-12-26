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
