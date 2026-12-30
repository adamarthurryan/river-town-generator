# The redesign: plan of work

**On hold before phase 6 (row 399, Dec 30, 2026)**, until the user has read `planning/fresh-start/`.

Dec 30, 2026. **Approved by the user; under way. Phases 1 to 5 and 5b are done, and the review of phases 4, 5 and 5b is held (rows 394 to 398). Next is phase 6.** How each task was done is in `planning/build-log/`. This plan takes the place of `docs/redesign/6-getting-there.md`.

## Handoff notes for phase 6

Only what the agent of phase 6 must know. All else is in the build log, which you need not read.

**The review's answers (Dec 30, 2026).**

- No limit on how long a town takes (row 394). Clear code comes first. A speed pass is no longer wanted.
- Row 385 is dropped (row 395). A part may read what it needs, as long as each cause is a logical one: the plague reads crowding, the fire what is built and how close, the times how many a town draws.
- Row 388 is dropped (row 396). The size of the code against the old is no reason to stop.
- The river towns stand as they are (row 397): fewer lanes than the old, arms along the roads, a market that comes late. Work goes on from them.
- A pack may state targets of form: a measure, a range over a batch of seeds, and a source or a guess (row 398). Tools report how each fared; no tool changes a number by itself. Nothing of this is built yet, and no task holds it: the lead places it.
- Who owns an actor only says in which part's file it is written, and whom it is told as from. The conqueror is the culture's; the army is a condition of the context.
- The smaller decisions marked "taken, to confirm" in `planning/reviews/phases-4-5/README.md` stand.

**Left open by phase 5 that touches phase 6 or later.**

- Ruins, traces and old walls are kinds (`Ruin`, `Trace`, `OldWall` in `townkit/common/kinds.py`), and `salvage` (`common/materials.py`) reads ruins and old walls of a dug material, but nothing makes them yet. That is 6.3 and 6.4. The old `rob` is not ported.
- One sentence to a key in a whole run (`Sentences` in `townkit/kernel/reasons.py`). If two cultures replace the default of one key, the second is refused. Settle in 6.1: keys that begin with the pack's name, or words chosen by who made the record.
- `Scenario.peoples` must have one people. The closing question "one people after another" of the old telling waits for phase 6.
- The old harbour's `decline` is not ported. Row 395 now allows it: a want of the sea merchants to leave, of the culture, when no quay serves, was the proposal.
- The old `reclaim` (the waterfront that moves out) comes once, with no latest year.
- The sea form of `gate_at` (another gate within 120 m of the landing) and the sea form of `rewall` are not ported.
- A wall the sea cut counts as gone for `never_gone`, so the conqueror would not come to such a town; it is still held as a wall for walkers. A wall the river cuts is drawn as its longest piece.
- Nothing of people is in the saved file (task 7.8, row 375).
- A proposal waits for the user: packs written as intent (`docs/redesign/8-intent-packs.md`), a layer on top (A) or a new format (B). Not to be begun without the user.
- The site contract has gaps that the oasis found: `docs/redesign/1-foundation.md`, 1.9, and `docs/how-it-works.md`, section 13.

**Stale spots in the docs. Mend them when you touch them.**

- `docs/redesign/3-direction-b-actors.md`, the row "May see", and the docstrings of `townkit/common/harms.py` and `townkit/model/fabric.py` still assume row 385.
- `docs/redesign/7-authoring-format.md` says `try` will run the town rules. It already does.

**Working habits.** In phases 4 and 5 about two thirds of an agent's time went to waiting on the machine.

- Wait for a background run with a tool that wakes you when it ends. Never `sleep N`.
- While you work, try a small seed (seed 3) and the kept towns (`tools/compare.py --new`). Grow seeds 1 to 8 only at the end of the phase.
- Run the tests of the files you touched first, and the quick set once before you hand back.
- Write status in one place: these notes, and your log, `planning/build-log/phase-6.md`. Not in five places.

**Where to start.** `docs/overview.md`, three pages. Then `docs/how-it-works.md`, which now covers the new generator: read "Start here", then section 12 (how to change it) and section 13 (where it is weak).

## For whoever starts

1. `pip install -r requirements.txt -r requirements-dev.txt`, then the checks: `ruff format --check`, `ruff check`, `pyright`, `pytest`. All are clean.
2. Grow a town and look at it: `python -m townkit grow rivertown --seed 3`, `python -m http.server -d web`, `http://localhost:8000/grown/`. Then `python -m townkit try rivertown --seeds 3`, and `explain` on one house.
3. Read, in this order: `CLAUDE.md`; `DECISIONS.md`, all of it; the handoff notes above; this plan down to "Standards", and your phase; `docs/overview.md`, then `docs/how-it-works.md`; `docs/redesign/README.md`, `1-foundation.md`, `3-direction-b-actors.md`, `7-authoring-format.md`.
4. The build log (`planning/build-log/`) only for a module you change.

**How the work is run:**

- The tasks of a phase are done one by one, each by a subagent with the task, its "done when", the standards and the handoff notes as its brief. A task is not begun before those it needs are done.
- **Whoever leads checks each task before the next begins:** reads the code and opens the pictures. The subagent runs the four checks, and the lead does not run them again (the user, Dec 29, 2026). Then a note in the phase's build log, a commit and a push.
- Questions for the user, and decisions taken on the way, are gathered on one review page for the phase, as `planning/reviews/phases-4-5/README.md` was.
- **Stop at each review.** Prepare what it lists, with "For you to decide" first, in plain words, with a recommendation. Then wait. Answers go into `DECISIONS.md` if they are of direction, and into the design.
- The design in `docs/redesign/` is a sketch. Where building shows it to be wrong, change it there and say so. Do not bend the code to fit it.
- The old generator in `rivertown/`, `web/` and the old tests are not changed. They are the measure until phase 9.
- Nothing is tuned towards a story or a picture. See the principles in `CLAUDE.md`.

**What the phases so far taught:**

- A town that passes every test may still make no sense. A tanner on a hill, a hamlet in a wet meadow and a village of one line all passed. Pictures and `explain` found them.
- Give each review something real to look at, with numbers from a script that is kept beside it.
- A guess that decides something (a cut-off, a share) is measured on whole towns before it is put to the user. Sometimes the answer is that no cut-off is needed (row 389).
- A fresh author who may not read the code finds what those who wrote it cannot see.
- A name in a pack is part of the chances: a pack, an actor or an aim that is renamed grows another town.

## Goal

A new generator, beside the old one, that grows the five scenarios of today at least as well, and then the oasis without its kernel being opened.

- **A kernel** that holds state, time, chance, questions and changes, and no rule about towns.
- **A model** with three kinds of mover: actors (people, who want, weigh and act), processes (nature) and the times (the context: conditions, routes, shocks).
- **Packs** for sites, cultures and contexts, written as Python that describes, by a language model, with tools that tell it quickly and exactly what is wrong.

## What is settled

| Decided | By | Row in `DECISIONS.md` |
| --- | --- | --- |
| Today's towns may be lost | user | 350 |
| Python. Growing a town in the browser is not a goal | user | 350, 351 |
| Cultures and scenarios are written by an LLM, not by non-programmers. The format is what serves that | user | 354 |
| What people do comes out of the town, with pressures from outside. What nature does is chance | user | 352 |
| Nature and the context are not actors | user | 353 |
| Records are plain dataclasses, whole when made; the kernel has the base class, `townkit/common/` the kinds; wear is a process | user | 367 to 370 |
| An act changes the world at once and is undone if it gives up; one act is one decision; the history keeps no old values | user | 371 to 373 |
| Projects have realistic durations; one that takes longer than a turn is built in steps, each weighed anew, and may be left unfinished | user | 374 |
| What comes from outside keeps the dates of history: the plague, the coming of cannon | user | 359 |
| The new generator is built beside the old one. `townkit` and `packs` will do as names for now | user | 359 |
| The oasis site comes straight after phase 5 | user | 359 |
| Homes and great works take their turn by urgency; people respond in the same turn | user | 381 to 384, 386 |
| A part may read what it needs, as long as each cause is logical (row 385 dropped) | user | 395 |
| What decided a choice is recorded as data, and named by what was measured | user | 389 |
| A pack may say "only where" | user | 390 |
| The format of a pack stands; its authors say how it was to use | user | 391 |
| Lanes are judged by the lots they would have | user | 393 |
| No limit on how long a town takes; the size of the code is no reason to stop (row 388 dropped) | user | 394, 396 |
| The river towns stand as they are | user | 397 |
| A pack may state targets of form, from research; no tool changes a number by itself | user | 398 |

## Three choices this plan makes

The user has agreed to the first (row 359). The other two follow from rows 350 and 354.

**1. Build beside, do not refactor in place.** `6-getting-there.md` planned six steps that kept today's towns, proved by `compare.py`. That guard is worth little now that the towns may be lost, and its price is high: the `Town` class would be rebuilt as an interface in step 3 and then taken apart again when the model changes. So the new code goes in new packages (`townkit/`, `packs/`), and `rivertown/` stays, runs, and is the measure until the last phase. Algorithms are **ported**, not thought up again: the land, the tracks, the plot forms, the lane cut, the line of a wall. They are the tested part of what exists.

**2. Packs are Python.** See `docs/redesign/7-authoring-format.md`.

**3. The saved file stays the boundary.** It gets a version, and new keys where the model has new things, but a town of the new generator opens in today's viewer from phase 1 on. `tests/rules.py` reads only that file, so it judges both generators with no change.

## What is kept, ported, written new, and dropped

| | What |
| --- | --- |
| **Kept as it is** | `web/` (the viewers), `tests/rules.py` (it reads saved files only), `ideas/`, `DECISIONS.md`, the research in the sprint plans |
| **Kept, with a small change** | `tools/report.py` and `tools/compare.py`: they read saved files, but grow towns by way of `tools/grow.py`, which gets a switch for the new generator; the report's table of events reads the scenario, and reads the pack instead |
| **Ported** (same algorithm, clear code, typed) | `land.py`, `roads.py`, `plots.py`, `shapes.py`, `fields.py`, the geometry of `Town.cut`, `claim`, `ground`, `fit`, `booths`, of `events.stronghold`, `open_square`, `market_street`, `wall_round`, of `shore.quay`, `plan.lay_grid`, `export.countryside` |
| **Written new** | The kernel; actors, wants, projects, processes, the times; the authoring vocabulary and its tools; standing wants; centres; livelihoods |
| **Dropped** | `scenario.py` (the loader), `mechanisms.py`, `roles.py`, `losses.py` as an orchestrator, `Town`, the TOML files, `docs/scenario-format.md` and `tests/test_guide.py` (the vocabulary is the guide) |

## Layout

```
townkit/
    kernel/      world, store, ask, people, records, change (transactions, history), views, chance, clock, params, reasons, names, capabilities, export, schema
    ground/      Ground, features (crossing, flow, shore), the contract of a site, processes, fields, raster helpers (cost distance, distance transform)
    model/       actors, causes, wants, projects, works, the fabric, the times, fields, the turn
    common/      what every town needs: the kinds of record, households, centres, walking and traffic, and the projects and processes that every people uses
    author/      the vocabulary a pack may import, and the commands check, describe, try, look, explain
packs/
    sites/       river, harbour, oasis
    cultures/    northwest_europe, maghreb, roman, central_asia
    traditions/  islamic_town, waterside
    contexts/    medieval_europe, medieval_maghreb, roman_west, silk_road
    scenarios/   rivertown, harbour, medina, medina_harbour, roman_grid, caravan_city
tests/
    kernel/, ground/, model/, common/, author/   small and fast: one thing each
    packs/                                       each pack checks, and grows a small town; grown/ keeps three small towns
```

`docs/how-it-works.md` lists every module as it is now.

Three rules, each held by a test that reads the syntax tree (`tests/kernel/test_structure.py`):

- `townkit/kernel` and `townkit/ground` import nothing from `model`, `common` or `packs`, and hold no word for anything in a town but ground, thing, actor, process, condition and centre.
- A pack imports `townkit.author` and other packs. Nothing else, but for a site, which imports numpy and shapely too.
- A process's `step` is handed the ground (fire and wear: the fabric), its own state, the clock and a random stream. A shock is handed the measures of the town. None of them is handed the world, nor an object that holds it.

## Standards, for every task

- One statement to a line; full names; type hints everywhere. `ruff format`, `ruff check` and `pyright` are clean. Lines of 110 characters at most.
- Every number that is a judgement is a named parameter with a unit and a line of meaning; a guess is marked.
- No sentence that reaches a record is in `townkit/`, but for the defaults a pack may replace.
- Tests of the thing itself, in milliseconds, before any town is grown.
- A row in `DECISIONS.md` for a decision of principle or direction only. How a task was done goes in the phase's build log, `planning/build-log/phase-N.md`. Short, plain sentences.
- At the end of each phase: towns are **looked at** (`townkit look`, and the viewer), a batch report of eight seeds is laid beside the old generator's, and the build log gets a note for the phase.
- No limit on how long a town takes (row 394). Clear code comes first; a speed pass changes no town.

## The phases

| # | Phase | Ends with | Size | State |
| --- | --- | --- | --- | --- |
| 1 | The kernel | A hand-made world, changed through transactions, saved, shown in the viewer | L | done |
| 2 | Ground and the river site | The land of any seed, the same as the old generator's to the cell | M | done |
| 3 | The model, and a hamlet | A river village of 150 households, grown by actors, with tools that say what happened | L | done |
| 4 | The fabric of a town | The river town and the medina, without their great events | L | done |
| 5 | Great works, nature and the times | Four scenarios whole; the known faults gone as a class | L | done |
| 5b | The oasis site | A third kind of land, with its water, and no change to the kernel | M | done |
| 6 | One people after another | The Roman town that empties and is settled again | M | **next** |
| 7 | Cause in place of dates | Towns whose size and great works follow from what they live on (sprint 1b) | L | |
| 8 | New ground | The caravan city, on the oasis of 5b, with no change to the kernel (sprint 1c) | L | |
| 9 | The old generator goes | One generator, new viewer towns, the documents written again | M | |

Phases 1 to 3 had to go in order. After phase 3, the packs of phases 4 to 6 can be worked on side by side, a pack to a session.

---

### Phase 1: the kernel (done)

Nothing here knows what a town is. Notes: `planning/build-log/phases-1-3.md`.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 1.1 | Tooling: `ruff`, `pyright`, the layout, the three structure tests (empty packages pass them) | S | |
| 1.2 | Records: a base class, the kinds as typed classes, saved attributes told from working ones | M | 1.1 |
| 1.3 | The world: ground (as a stub), things by kind, people; `ask` for what stands, at a year | M | 1.2 |
| 1.4 | Change: transactions that commit or give up; the history of acts, each with its source and reason | M | 1.3 |
| 1.5 | Views: declared with what they depend on, made old by changes, worked out when asked. A spatial index as the first | M | 1.4 |
| 1.6 | Chance and time: streams by owner and purpose; a clock with `every(years)` | S | 1.3 |
| 1.7 | Parameters and reasons: `param(...)` with unit, meaning and `guess`; `Reason(key, facts)`, and words looked up in the pack | S | 1.3 |
| 1.8 | Capabilities: provide, require, and the refusal by name with the nearest match | S | 1.7 |
| 1.9 | Export: the saved file from the record classes, with `version`; a JSON schema; checks after each act in a debug run | M | 1.4 |

*Done when* a test builds a world of three streets and twenty plots by hand, ends some and reshapes others through transactions, gives one act up halfway and finds nothing changed, saves the world, `tests/rules.py` passes on the file, and the old viewer shows it.

---

### Phase 2: ground and the river site (done)

Notes: `planning/build-log/phases-1-3.md`.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 2.1 | `Ground`: the maps every site must give (height, slope, wet, water, distance to water, cost, rock and haul), the questions, and `sink` and `raise_` with the report of what changed | M | 1 |
| 2.2 | Features: `Crossing`, `Flow`, `Shore`, each a typed thing the ground holds a list of, and a capability | S | 2.1 |
| 2.3 | Raster helpers: cost distance with the way back, distance transform, sampling. Thin and typed, over `scikit-image` and `scipy` | S | |
| 2.4 | The site contract: `Site` makes a ground, lists its features, ways in, processes and fields, and where a town may start | S | 2.1, 2.2 |
| 2.5 | Port `River` as `packs/sites/river`: the valley, the ford as a `Crossing`, the river as a `Flow` | M | 2.4 |

*Done when* for seeds 1 to 8, with and without `--river` and `--tilt`, the height, water, flood and rock of the new river site equal those of `rivertown.land.River`, cell for cell.

---

### Phase 3: the model, and a hamlet (done)

The first phase in which something grows, and the trial of the design. Notes: `planning/build-log/phases-1-3.md`.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 3.1 | Fields: a function of places, registered with what it requires; `score`; emitted fields; a map laid over the town is worked out once in a turn (row 377) | S | 2 |
| 3.2 | Centres and the walking view: cost of walking, distance to each kind of centre and to the nearest street, traffic on streets; it does not depend on plots, and is worked out at most once in a turn (row 376) | M | 1.5, 2.3 |
| 3.3 | Actors and wants: households as a cohort, bodies, travellers; a want with its urgency, its source (the town, the times, given) and its project | M | 1 |
| 3.4 | Projects: the contract (`options` as a table, `carry_out` in a transaction); the reason taken from the field that did most for the winner; a duration, and the works of a project that takes longer than a turn | L | 3.1, 3.3 |
| 3.5 | Processes and the times: the contracts, and the turn that runs conditions, processes, shocks, wants, wear. Each want draws the years until somebody gets round to it (row 381) | M | 3.3 |
| 3.6 | `wear_road`: travellers wear tracks between the places outside (port of `roads.py`); the first centre (port of `find_heart`) | M | 3.2, 3.4 |
| 3.7 | `take_plot` and `build_house`, with the plot form `strips` (port of `make_slots`, `claim`, `Strips`) | L | 3.4 |
| 3.8 | The process `wear`: houses age and fall in; their holders want a house again | S | 3.5, 3.7 |
| 3.9 | The vocabulary, first cut (`townkit.author`), and `check` with errors that name the line of the pack | M | 3.3, 1.8 |
| 3.10 | `try`, `look` and `explain` | M | 3.9 |
| 3.11 | A first culture, context and scenario: north-west Europe with households only, on the river. The land rows of the saved file, with the port of `export.countryside` | M | 3.7, 3.9 |

**3.11 Where newcomers come from, for now.** Until phase 7 there are no livelihoods. The context gives a condition, `arrivals`, which follows today's growth curve, and newcomers are that many households without a home. This is steering, kept on purpose and in one place, so that phases 3 to 6 change the model before they change the behaviour. It is in the context, where what comes from outside belongs, and phase 7 takes it out.

*Done when* `python -m townkit try rivertown --seeds 1-3` grows three villages of about 150 households, the rules find nothing, `look` writes PNGs in which houses line the roads near the ford, `explain` says for any house which want and which options led to it, and a misspelt field in the pack is refused with its line and the nearest match. Growing the same seed twice gives the same file.

---

### Phase 4: the fabric of a town (done)

Everything that fills a town in, short of its great events, ported from `Town` piece by piece, each as a project, a want or a view. Notes: `planning/build-log/phase-4.md`.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 4.0 | Tools: `tools/grow.py` grows new towns too, so that `report.py` lays batches beside the old ones; small new towns saved under `tests/` as the measure of a change; `try` asks the town rules; `describe --guesses` | M | 3 |
| 4.1 | `cut_lane`, answering the want `frontage`; a craft's own lane (`way`); busy streets widened by their traffic | L | 4.0 |
| 4.2 | Crafts: a share of the households, their own needs, what they emit, buying out a household; **"only where"** (row 390) | M | 4.1 |
| 4.3 | Centres: people walk to each kind of centre and not only to the heart; one name for ground that floods | M | 4.1 |
| 4.3b | Compounds: `found_compound`, answering "so many households unserved"; with and without a yard | M | 4.3 |
| 4.4 | Materials and the conditions that change their pull; floors; rooms over lanes; yards built over | M | 4.1 |
| 4.5 | Land value as a view; the lean of rich and poor; a plot changing hands; maps of fields in the saved file | M | 4.1 |
| 4.6 | Plots split and joined; empty plots; lanes nobody built on, and roads that nobody uses any more | M | 4.1 |
| 4.7 | Shops, and the trades that bid for them | M | 4.3b |
| 4.8 | The plot form `courtyards`, and dead ends in the Maghreb pack: the first logic that belongs to one culture, with `townkit.author.making` | L | 4.1 |
| 4.9 | The packs: north-west Europe and the Maghreb in full but for great works; the traditions; the dry valley; both contexts' conditions, with trade on the roads; the name of a town; what is grown. Two authors for the Maghreb (row 391) | M | 4.1 to 4.8 |
| 4.10 | `tests/sense.py` for the new generator: do actors stand where their needs want them | M | 4.9 |
| 4.11 | The first standing want: a house with no street in reach wants a **way out** | M | 4.1 |

*Done when* batches of eight river towns and eight medinas, with no great events, are laid beside the old generator's reports with events switched off: plots, streets, materials over time and the sorting of rich and poor are alike in kind; `sense` gives no agent a worse verdict than today; and the rule `ways_out` finds nothing in any of them. (The count of the code that was here is dropped, row 396.)

---

### Phase 5: great works, nature and the times (done)

Notes: `planning/build-log/phase-5.md`.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 5.1 | Works of a body of people, as *given* wants at first: a stronghold, an open square, a market street, a bridge at a `Crossing`; travellers who take the new bridge | L | 4 |
| 5.2 | The wall: `enclose`, gates, the wall coming down and the ring street | L | 4 |
| 5.3 | Told acts: titles and notes with facts, the words when nothing was hit, the closing question; labels on the time line, and which pack an event is from | S | 5.1 |
| 5.4 | Processes of harm: fire (starts and spreads, stops at a town wall; holders who rebuild), storm, earthquake | M | 4 |
| 5.5 | Shocks from the times: plague (who is hit goes by exposure); households that leave | M | 4 |
| 5.6 | The harbour site: the coast, shelter, the sea bed, `Shore` and landings; silting and the sea taking land, as processes | L | 2 |
| 5.7 | Ground gained and lost: what stood there ends, and nothing more | M | 5.6 |
| 5.8 | Standing wants after a loss: a home, a way round, a landing, a centre. They take the place of `losses.py` | L | 5.7, 4.11 |
| 5.9 | The quay; trade by sea; access by each way in | M | 5.6 |
| 5.9b | The conqueror, as an actor (row 386): the context says an army is about; the conqueror takes down walls others could hold | M | 5.2, 5.5 |
| 5.10 | The packs whole: the four scenarios `rivertown`, `harbour`, `medina`, `medina_harbour` | M | 5.1 to 5.9b |

**5.1 and 5.2. Great works go up in steps.** Each has a duration, researched or marked as a guess. Each event of today became a want of the body that made it, with its date given; no date is moved to a cause before phase 7. There is no money in the model until phase 7. Until then a works stops for plainer reasons: its cause is gone, its holders are gone, or a plague, a fire or the sea has struck.

*Done when* the four scenarios grow whole for seeds 1 to 8; `tests/rules.py` finds nothing in any of them, with **no list of known faults**; a town that loses its market place to the sea moves its centre, joins its streets and houses its people with no code that says "after the sea"; and batch reports are laid beside the old generator's.

---

### Phase 5b: the oasis site (done)

Moved up from phase 8 by the user, as an early test of the site contract. The culture and the context of the caravan city stay in phase 8. Notes: `planning/build-log/phase-5.md`; what it taught the site contract is in `docs/redesign/1-foundation.md`, 1.9.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 5b.1 | The land: a plain with a gentle tilt, higher ground on one side, outlets at its foot | M | 5 |
| 5b.2 | Channels as features: each a `Flow`, and a `Channel` with its outlet and its tail; the fields `upstream` and "water that can be drawn" | M | 5b.1 |
| 5b.3 | Gardens, over the area the flow can keep | M | 5b.2 |
| 5b.4 | Its processes: water that weakens, sand that comes | M | 5b.2 |
| 5b.5 | A town on it: the Maghreb pack as it stands, on the oasis, with what an `if site.has(CHANNEL)` adds | S | 5b.1 to 5b.4 |

*Done when* a medina grows on the oasis for seeds 1 to 8 and the rules find nothing; tanners stand at the tail of the channels by the same field that puts them below a town on a river; and the diff of `townkit/kernel`, `townkit/ground` and `townkit/model` for this phase is empty, or every line of it is written down as a place where the site contract was wrong.

---

### Phase 6: one people after another

Next. Its notes go in `planning/build-log/phase-6.md`.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 6.1 | Peoples as sets of actors: several may be in a town; each thing knows whose it is | M | 5 |
| 6.2 | The Roman pack: the grid laid out in one act (`lay_grid`), its wall, the forum | L | 5 |
| 6.3 | A town that empties: households leave, what they held decays; remains as things (trace, ruin, old wall) with their own wear | L | 6.1 |
| 6.4 | What remains do to those who come after: old streets that are easy going, ruins as quarries, an old wall to mend | M | 6.3 |
| 6.5 | The scenario `roman_grid`: a people that leaves, and one that arrives | M | 6.2 to 6.4 |

**6.3.** For now the leaving is a shock of the context, dated, as `dwindle` is today. Phase 7 gives it its cause.

*Done when* `roman_grid` grows for seeds 1 to 8, the rules find nothing, and how much of the Roman town is used again is a result of weights and traffic, as today (row 164), and is reported, not aimed at; and no code names Romans.

---

### Phase 7: cause in place of dates

This is `planning/sprint-1b-livelihoods.md`, on the new model. Its research task, its questions and its order of dropping stand; read it with this.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 7.1 | The research note on towns that shrank or failed (1b, task 1) | M | |
| 7.2 | Livelihoods: things offer livings; the context says how many people look for one; `arrivals` goes | L | 6, 7.1 |
| 7.3 | People leave when a livelihood ends; a town may fail. What a household does that never finds a home: leave after some years (suggested), lodge, or settle for worse. To be put to the user | M | 7.2 |
| 7.4 | Rebuild, move or give up: a want lasts while its cause does, and needs someone who can pay | L | 7.2 |
| 7.5 | Upkeep of what is public | M | 7.4 |
| 7.6 | Wants with a cause, one at a time, each with its research: a market from trade that passes; a wall from threat and wealth; a bridge from traffic at the crossing | L | 7.2 |
| 7.7 | Nature's dates go: each process has a rate that follows from its own state | M | 5.4, 5.6 |
| 7.8 | How a town ended, in the record and the viewer; households in the saved file (row 375) | M | 7.3 |
| 7.9 | Balance, on batches. No number is changed to get a story | M | 7.2 to 7.8 |

**7.4 and 7.5.** Going on with a long work is weighed the same way: what is left to pay, against what else its holders want. The plainer reasons of 5.1 give way to this.

**7.6.** A date that stays is listed in the pack as `given`, and `townkit describe --given` prints them all: the causes still to be found.

*Done when* no scenario has the condition `arrivals`; a town with no trade stays a village; a harbour that silts up shrinks or dies, and which of the two depends on what else it lives on; and the report of a batch shows towns of one scenario that differ in whether and when they were walled.

---

### Phase 8: new ground

This is `planning/sprint-1c-caravan-city.md`, on the new model. Its research is done; its tasks stand.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 8.1 | What the oasis still lacks for a caravan city, found in 5b | S | 5b, 7 |
| 8.2 | The Silk Road context: routes whose weight changes | M | 7 |
| 8.3 | The Central Asian culture, from the Islamic tradition and its own projects | L | 7 |
| 8.4 | Quarters: mosques and pools as centres of their own kind | M | 8.3 |
| 8.5 | The scenarios: the caravan city, and the Saharan ksar | M | 5b, 8.2 to 8.4 |
| 8.6 | Two peoples in one town (1c's stretch) | M | 6.1 |

*Done when* the caravan city grows, and **the diff of `townkit/kernel`, `townkit/ground` and `townkit/model` for this phase is empty**, or every line of it is written down as a place where the design was wrong. This is the test of the whole redesign.

---

### Phase 9: the old generator goes

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 9.1 | The viewer towns chosen anew, with the user | M | 8 |
| 9.2 | The viewers read what is new: centres, peoples side by side, how a town ended | M | 9.1 |
| 9.3 | `rivertown/`, `scenarios/`, `generate.py`, `docs/scenario-format.md` and their tests are removed | S | 9.1 |
| 9.4 | `docs/how-it-works.md` written again for the new generator (**done early**, Dec 30, 2026; trim what it says of the old one after 9.3); `docs/authoring.md` for whoever writes a pack; `CLAUDE.md` | M | 9.3 |

---

## Reviews

At a review, work stops until the user has looked. What was decided gets a row in `DECISIONS.md`, and `docs/redesign/` is changed to match. What each review looked at and asked is in the build log.

| Review | After | About | Held |
| --- | --- | --- | --- |
| R1.a | 1.2 | Records | rows 367 to 370 |
| R1.b | 1.4 | Change: the transaction | rows 371 to 373 |
| R1.c | 1.9 | The kernel's face | rows 375, 376 |
| R3.a | 3.3, 3.4 | Actors, wants and projects | rows 381 to 384 |
| R3.b | 3.5 | Processes, the times and the turn | rows 385 (since dropped), 386 |
| R3.c, R3.d | 3.11 | The pack as a model writes it; the trial as a whole | rows 387 to 391 |
| R4.a | 4.1 | Lanes | rows 392, 393 |
| Phases 4, 5 and 5b | 5.10 | The towns, the speed, what parts may see, the size of the code | rows 394 to 398; `planning/reviews/phases-4-5/` |

No review is marked in phase 6. The lead may hold one at its end, with the towns of `roman_grid`.

## Writing a pack: the loop, for a model

From phase 3 on, this is how every pack in this plan is written, and how later ones will be.

1. A research note in `ideas/`, with sources marked. No pack before its note.
2. `python -m townkit describe` for what there is: fields, projects, capabilities. Read the small example culture.
3. Write the description. Numbers without a source are `guess()`.
4. `python -m townkit check <pack>`, until it is clean.
5. `python -m townkit try <scenario> --seeds 1-3`. Read the warnings, what came to nothing, and the sentences that were never given. `--until` gives a small town.
6. `python -m townkit look`, and open the pictures. A town that ran is not a town that makes sense. Ask `explain` about whatever looks odd.
7. Logic the vocabulary lacks: a class in the pack. If two packs need it, it moves to `common/`. If the kernel must change, stop and write down why.
8. A batch of eight with `tools/report.py`.
9. **Leave a log** beside the review or the note (row 391), with the same questions each time. The first is `planning/reviews/r3c-pack/author-log.md`.
   - What was unclear in `describe` or the example, and what did you guess?
   - Which word meant something else than you took it for? What showed it?
   - What could not be said, and what did you do instead?
   - Which messages were enough to mend a fault at once, and which were not? Quote them.
   - What did you say twice?
   - How many rounds of `check` and of `try`, and what changed after each?
   - What would you change first?

   Whoever leads mends what is small, and lists the rest for the next review.

## Risks, and what guards against each

| Risk | Guard |
| --- | --- |
| The second system: a rewrite that grows and never ends | Each phase ends with towns that can be looked at. Algorithms are ported, not invented. The old generator runs until phase 9 |
| The design is wrong somewhere | Phase 3 was its trial. Phase 8 is the test of the whole: no change to the kernel |
| The kernel grows opinions | The three structure tests |
| Towns get worse and nobody sees | Batch reports beside the old generator's at the end of every phase; `sense`; the kept towns of `tests/packs/grown/` |
| Long works are never finished, or always | The drive to finish comes from causes: what is left to pay, what the whole is worth. Batches are looked at; no share of unfinished works is aimed for |
| Balance cannot be found in phase 7 | Phases 3 to 6 keep every date. Phase 7 moves them one at a time, each with research, and a date may stay `given` |
| Ordering of wants turns out arbitrary | Urgencies, from the order of the old turn. Change it only for a reason that is written down |
| Agents spend their time waiting on the machine | The working habits in the handoff notes: small seeds while working, seeds 1 to 8 at the end of a phase |
| A pack reaches round the vocabulary | The test on imports; `check` runs it |

## Earlier decisions, read against this plan

Row numbers here are those of `DECISIONS.md` before it was pruned (git, commit `f5cfe26`). Old rows are not rewritten; this is where they are answered.

**Overturned.** These do not hold for the new generator. They hold for `rivertown/` until phase 9.

| Rows | Said | Now |
| --- | --- | --- |
| 3 | Scenario files are TOML, for comments and editing by hand (user) | A pack is Python (rows 354, 355) |
| 26, 61 | No expression language; an event is a flat table of `when` and `do` | Conditions are objects that print; logic is a class in the pack |
| 38, 60, 265 | One told thing in a turn; compounds wait for a turn with no event | No such limit. A body of people does one large work at a time |
| 143, 247, 262, 278 | What comes first follows the order of the list, and the order of the parts | Order follows urgency. Nature and the times come before people in every turn |
| 62 to 64 | Verbs in `events.py`; a verb raises before it changes anything | Projects; a transaction that gives up |
| 106 | How closed the lanes are is a table, `[lanes.closed]` | A class in the Maghreb pack (4.8) |
| 130, 131, 246, 266 to 270 | How files are laid over each other; which file may hold which table | `import`, `if`, and the order of lines. The rule inside them stays: nothing is replaced silently |
| 228 to 237 | Words and settings declared by mechanism, in `mechanisms.py` | Declared in the constructor of the thing that reads them |
| 216 to 227 | `People`, the name `sc`, who may read the scenario | The rule on what a pack may import |
| 337 to 343 | A guide to the format "for someone who does not read Python", held to the loader by a test | The vocabulary is the guide (`townkit describe`) |
| 7, 207, 345 | The viewer towns, and what made them | Chosen anew in phase 9 |

**Still to be answered.**

| Rows | The question | Where it is settled |
| --- | --- | --- |
| 76, 77, 81, 145 | The user set rates: hall, market and bridge in about 9 towns of 10, a wall in 3 of 4, a fire in 2 of 3, a plague in half; 200 to 600 houses. With causes in place of dates these are results, and row 335 says how often a thing happens is not a target. Phases 3 to 6 keep the rates. Phase 7 cannot both keep them and stop steering | **The user**, before phase 7 |
| 71, 82, 311, 318 | After a loss the town's goal drops and comes back over 80 to 160 years; a share never returns; a market is founded again after 10 years | Steering, kept until phase 7, and goes with `arrivals` (7.2 to 7.4) |
| 190, 276 | A culture lists the lands it was written for, and on another the loader warns and goes on | Not built. The Maghreb on the oasis (5b.5) ran with no warning. Phase 8, or drop it |
| 178 | The caravan city gets a culture of its own, not the Maghreb with changes | Phase 8. The medina on the oasis is a test of the site, and must not be shown or kept as the caravan city |

**Hold, and are easy to lose in a port.**

- **122, 200:** shapes are joined and cut on a 1 cm grid, or the geometry library loses plots. Any ported geometry needs it.
- **164, 184, 185, 335:** what a town shows of its past is a result. No measure of story becomes a target, and no number is changed to get one.
- **191, 252:** parts never name each other's contents; they ask about the town.
- **194, 324, 327:** nature does not choose, and has no condition on the size of the town.
- **199, 213:** rules and tools read saved records only.
- **65, 55, 281:** a random draw belongs to a named thing and the seed.
- **1:** no maps of a region.

## Open decisions

None blocks phase 6.

1. What a household does that never finds a home (task 7.3). For the user, in phase 7.
2. The rates the user set (rows 76, 77, 81, 145), before phase 7.
3. Where targets of form (row 398) are built, and by which task. For the lead.
4. Words of two peoples for one key (handoff notes). Settled in 6.1.
