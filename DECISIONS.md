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
