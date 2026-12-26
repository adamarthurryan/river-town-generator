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
