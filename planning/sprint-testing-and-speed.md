# Sprint: automatic tests, and timing for the generator

Dec 27, 2026. Status: planned, nothing built yet.

**Changed since:** the test setup and the rules (tasks 1 and 3) move to `planning/sprint-1a-cultures-as-parts.md`, task 1. Nothing runs on GitHub, so task 7 is dropped. Task 2 becomes a script to use while refactoring, not a test (DECISIONS.md, rows 180 to 182). Statistics are no longer all left out: whether agents stand where they want to is tested against chance (row 185). Tasks 4, 5, 6, 8 and 9 are still open here.

## Goal

A change that breaks a town is caught by one command, and by GitHub, without anybody looking at a map. After that, the generator can say where its time goes. Clear, flexible code comes before speed: a speed-up is taken only if the code stays as simple or gets simpler.

Until now each step was checked with throwaway scripts. They worked, but none are in the project.

## Tasks

Sizes are relative: S is a small change in one place, M touches several, L needs design. Tasks are in the order to do them.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 1 | Test setup, with pinned library versions | S | |
| 2 | Same seed, same town | S | 1 |
| 3 | Rules every town must obey | L | 1 |
| 4 | Lanes through walls | M | 3 |
| 5 | Shifted dates | M | 1 |
| 6 | Unit tests where they pay off | M | 1 |
| 7 | Run the tests on GitHub | S | 2, 3 |
| 8 | Timing built into the generator | S | |
| 9 | Three small clean-ups that also save time | S | 2 |

If the sprint runs short, drop 9 first, then 5. Tasks 1 to 3 are the core.

### 1. Test setup

Add `pytest` and a `tests/` folder, with two sets: **quick** (unit tests and one or two towns, about a minute) and **full** (every scenario and all 17 viewer towns). Towns are grown in parallel, and each only once per run, then shared by all tests that need it.

Pin exact library versions. `requirements.txt` pins none today except a minimum for shapely, and a different version of numpy, shapely or scikit-image could change a town without any change of ours.

*Done when* one documented command runs each set, and a fresh install gets the same versions.

### 2. Same seed, same town

Regenerate each viewer town and compare it with the file in `web/`. The seeds and options that made them are not written down in one place in the project, so add that list; a script can also use it to rebuild all the towns.

This fails on every deliberate change too, so it needs:
- a command that accepts the new towns
- a failure message that says what changed (how many records, of which kinds, from which year), not just that the files differ

*Done when* all 17 pass, and changing one weight in a scenario fails with a readable message.

### 3. Rules every town must obey

These hold whatever the town looks like, so they survive changes to the scenarios. Run them on the towns from task 2 and on a few fresh seeds per scenario.

- Plots that stand at the same time do not overlap
- Every house can reach a road out of town
- No lane crosses a standing wall without a gate
- No house or plot stands in open water
- Nothing ends before it starts, and every record has a maker and a cause
- Everything a record points back to exists and is older

Two traps, both met while planning this:
- **Plots change shape.** Earlier shapes are kept, with dates, in `was`. Comparing only final shapes reports overlaps of up to 42 m² that never existed.
- **Saved files are rounded to 0.1 m.** Neighbouring strips then overlap by up to about 2 m². Measure how *deep* an overlap is, not its area, or test the town before it is saved.

State of the 17 viewer towns today, from a trial of some of these rules:

| Rule | Result |
| --- | --- |
| Plots overlap by more than 0.3 m | None |
| Ends before it starts, or lacks a maker or cause | None |
| Newer lane crosses a wall without a gate | None |
| Older lane crosses a wall without a gate | 5, in Millcaster (3), Marlhaven (1) and Stancester (1) |
| The other rules | Not tried yet |

Earlier checks of medinas on other seeds found overlaps of about 1 m² in 4 of 24 towns. Check those with the depth rule before treating them as a flaw.

*Done when* every rule runs on all five scenarios, and each has been seen to fail on a town broken on purpose.

### 4. Lanes through walls

A lane laid before a wall is not always given a gate when the wall is built. Fix it in `enclose` and `wall_grid` if that is simple; the towns it touches must then be accepted anew (task 2). If it is not simple, list the cases as known exceptions. Do not loosen the rule.

*Done when* the rule in task 3 passes everywhere, or each exception is listed with a reason.

### 5. Shifted dates

Move every date in a scenario by 300 years and check that the same town comes out 300 years later. This catches calendar years creeping back into the code. One town for the river scenario and one for the Roman grid, where a change of people makes dates easiest to get wrong, are enough.

*Done when* both pass, and a year written into the code on purpose makes it fail.

### 6. Unit tests where they pay off

- **Loading scenarios** (`scenario.py`): how site, culture and overrides combine, and clear errors for unknown keys, names and verbs
- **When events happen** (`events.py`) **and what a setting is at a date** (`layers.py`)
- **Shape helpers** (`shapes.py`): empty, invalid and touching shapes

No unit tests for the scoring weights or for whole agents: the rules in task 3 cover those better.

### 7. Run the tests on GitHub

The quick set on every push, the full set on pull requests. Task 2 compares exact files, and another kind of machine could round differently: if GitHub's machines do not give identical towns, compare with a small tolerance there.

*Done when* a pull request shows both results.

### 8. Timing built into the generator

Add `--timings` to `generate.py`: seconds and number of calls for each phase (survey, traffic, settling, rebuilding, lanes, events, saving), plus the town's size. It must not change the town or slow a normal run. Report processor time, not only elapsed time.

Also add a script that times a fixed set of four towns, so two versions can be compared.

*Done when* the phases add up to nearly the whole run.

### 9. Three small clean-ups that also save time

Each leaves the code as simple as it was, or simpler:

| Where | Today | Change |
| --- | --- | --- |
| `Town.blocked` | Works out the same centre point again for every plot in town | Work it out once |
| `fields.neighbours` | Compares every place with every household | Use the search tree that `density` uses |
| `Land.cell` | Uses numpy to clamp single numbers | Plain `min` and `max` |

Together with a fourth change, to traffic, these saved about 7% in a trial and left four towns identical. The timings were noisy, and the three alone were not timed. The traffic change is left out because it makes the code harder to read.

*Done when* all 17 towns are identical.

## Larger speed-ups: looked at, and not planned

- **There is no big gain in walking distances or traffic.** Under the profiler, the town-wide survey and traffic together take about a fifth to a third of a run. If both cost nothing, a town would still take at least two thirds of the time.
- **The survey already uses the right kind of algorithm:** one search outward from the heart gives every distance at once, in compiled code. It is run about 130 to 250 times a town because the streets and houses keep changing.
- **Updating only what changed** would save part of that, but needs careful bookkeeping that every new feature would have to respect.
- **Walking on a network of streets instead of a grid of cells** is the one real change of method. It would change every town, and the grid is what lets slopes, water, walls and ruins all act in one simple way.
- **Coarser cells** are the simplest lever if speed ever matters. They also change every town.

Look again if towns become much larger, or if somebody has to wait for one on a page.

## Growing many towns

For batches the bigger win is using every processor. Growing four towns at once is what made the checks bearable so far, so task 1 builds it in. A town takes about 20 to 30 seconds, and the 17 viewer towns should take around two minutes on four processors.

## Left out on purpose

- **Statistics as tests**, such as "tanners gather downstream" or "37% of the grid survives". They need dozens of towns, and they are design choices that may change. They belong in a report to run when tuning, which could be a later sprint.
- **Comparing pictures of the viewer.** Small drawing changes would break them all the time. One check that the page opens each town without errors would be worth adding later.

## Risks

- **Accepting new towns becomes a habit.** If every change is accepted without looking, task 2 protects nothing. The message about what changed is there to prevent that.
- **Clean-ups that nearly keep the towns.** A tiny difference early on grows into another town. The files must be exactly the same, not just look alike.
