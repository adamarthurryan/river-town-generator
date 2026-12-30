# The redesign: plan of work

Dec 29, 2026. Status: **approved by the user; under way. Phases 1, 2 and 3 are done, and all their reviews are held. Phase 4 is done: tasks 4.0 to 4.11, R4.a (rows 392, 393), the mends after 4.9b, and its end, held against batches of eight towns. The count of the code said stop and simplify (2.2 times what it replaced, with the packs); the lead held that stop: the three ways to lay a road are one ("Simplified before phase 5"), and the count is 2.21. Phase 5 is done: 5.1, the great works, 5.2, the wall, 5.6, the harbour site, 5.7, ground gained and lost, 5.9, the quay and trade by sea, 5.3, told acts, 5.4, fire, storm and earthquake (merged from a branch of its own), 5.5, the plague and households that leave, 5.8, the wants after a loss, 5.9b, the conqueror, and 5.10, the packs whole; a speed pass after it changed no town, and left the medina and the oasis over the 60 s limit ("Faster after 5.9b"). Phase 5b is done: 5b.1 to 5b.4 (the oasis site), and 5b.5, a medina on it ("Handover, 5b.5"). 5.10, the packs whole, ends phase 5: the four scenarios grow for seeds 1 to 8 and the town rules find nothing in any ("Handover, 5.10"). Next is the review of phases 4, 5 and 5b, with the user.** This plan takes the place of `docs/redesign/6-getting-there.md`, which was written before two of the user's answers.

## For whoever starts

**Where it stands.** The new generator grows villages: roads, plots, houses, lanes, tanners and churches, for north-west Europe on the river, from 1000 to 1750. They are ribbons along the roads, for there are no lanes yet. The design was tried in phase 3 and the user said to go on (rows 387 to 391).

**Do this first:**

1. `pip install -r requirements.txt -r requirements-dev.txt`, then the checks: `ruff format --check`, `ruff check`, `pyright`, `pytest` (some two minutes). All are clean.
2. Grow a town and look at it: `python -m townkit grow rivertown --seed 1`, `python -m http.server -d web`, `http://localhost:8000/grown/`. Then `python -m townkit try rivertown --seeds 1-3`, and `explain` on one house.
3. Read, in this order: `CLAUDE.md`; `DECISIONS.md` from row 350; this plan, down to "Standards", and phase 4; `planning/reviews/r3d-trial/README.md`; `docs/redesign/README.md`, `1-foundation.md`, `3-direction-b-actors.md`, `7-authoring-format.md`. For lanes, `docs/how-it-works.md` where it tells of them, and the lane cut in `rivertown/`.
4. The handover notes stand under their tasks, and are long. Read those of the tasks that yours leans on. For 4.1: 3.2, 3.4 and 3.7.
5. Phase 4 is done, with its end ("Handover, the end of phase 4"), and the stop that the count of the code asked for is held ("Simplified before phase 5"). 5.1 is done (great works as given wants; "Handover, 5.1"), 5.2 (the wall; "Handover, 5.2"), 5.6 (the harbour site), 5.7 (ground gained and lost), 5.9 (the quay and trade by sea), 5.3 (told acts; "Handover, 5.3"), 5.4 (fire, storm and earthquake; "Handover, 5.4", and "Handover, 5.4 merged") 5.5 (the plague; "Handover, 5.5") 5.8 (the wants after a loss: a home, a way to a yard, a way round, a landing, a centre; "Handover, 5.8") and 5.9b (the conqueror, and walls built again; "Handover, 5.9b"). Phase 5b is done: the oasis site, and a medina on it ("Handover, 5b.5"). 5.10 is done (the packs whole: `harbour` and `medina_harbour`, the Maghreb on a coast, the waterfront that moves out, and batches of eight towns of each scenario beside the old; "Handover, 5.10"), and with it phase 5. Next is the review of phases 4, 5 and 5b: its notes are in `planning/reviews/phases-4-5/README.md`. For lanes, read the handover of 4.1; for crafts and "only where", that of 4.2; for centres, errands and the order of homes and great works, that of 4.3; for compounds, buying several plots and causes of less than one lack, that of 4.3b; for materials, floors and what is built beside a house, that of 4.4; for land value, the lean of rich and poor and plots that change hands, that of 4.5; for plots split and joined, empty plots and what goes back to field, that of 4.6; for shops, markets and the trades that bid for them, that of 4.7; for courtyards, dead ends, `privacy` and `townkit.author.making`, that of 4.8; for the crafts' work yards, trade on the roads, the name of a town and what is grown, that of 4.9a; for the want of a way out, the first that is always there, that of 4.11; for sense against chance in the new towns, that of 4.10; for marked numbers in sums, `unserved(most=...)` and what costs time in `try`, "Mended after 4.9b"; for the batches beside the old towns without events, sense of compounds and the count of the code, "the end of phase 4"; for one way to lay a way (`LaysWay`), which the wall should build on, "Simplified before phase 5"; for great works in parts, given dates with odds, what a work draws and the bridge that travellers take, "Handover, 5.1"; for the wall, its gates, what is in the way of a walk (`barriers.walled`) and the ring street, "Handover, 5.2"; for the coast, `Landing` and processes of a site, "Handover, 5.6"; for the sea as records, "Handover, 5.7"; for the quay, places overseas and access by each way in, "Handover, 5.9"; for how acts, processes and shocks are told, `Telling`, the closing question and which part an event is from, "Handover, 5.3"; for blows, processes on the fabric and who builds again, "Handover, 5.4"; for households lost at one blow, who is hit by exposure, and the curve of arrivals lowered after, "Handover, 5.5"; for the army as a condition, the conqueror as an actor, `TearDown`, and `stood_for`, `gone_for` and `never_gone`, "Handover, 5.9b". For the oasis site (its land, channels, gardens and processes, and every place where the site contract was not enough), "Handover, 5b.1" to "5b.5", and `docs/redesign/1-foundation.md`, 1.9; for the field `water`, which reads every flow, "Handover, 5b.5".

**How the work is run:**

- The tasks of a phase are done one by one, each by a subagent with the task, its "done when", the standards and the handover notes it needs as its brief. A task is not begun before those it needs are done.
- **Whoever leads checks each task before the next begins:** reads the code and opens the pictures. The subagent runs the four checks, and the lead does not run them again (the user, Dec 29, 2026). From 4.5 to the end of phase 5b the work does not stop for the user: notes, decisions taken on the way and questions are gathered in `planning/reviews/phases-4-5/README.md`, for one review at the end (the user, Dec 29, 2026). A stop marked in the plan, or a measure that says stop, is then held by the lead, and written there. Then a handover note, a commit and a push.
- **Stop at each review.** Prepare what its row lists, with "For you to decide" first, in plain words, with a recommendation. Then wait. Answers go into `DECISIONS.md` if they are of direction, and into the design.
- The design in `docs/redesign/` is a sketch. Where building shows it to be wrong, change it there and say so. Do not bend the code to fit it.
- The old generator in `rivertown/`, `web/` and the old tests are not changed. They are the measure until phase 9.
- Nothing is tuned towards a story or a picture. See the principles in `CLAUDE.md`.

**What phases 1 to 3 taught:**

- A town that passes every test may still make no sense. A tanner on a hill, a hamlet in a wet meadow and a village of one line all passed. Pictures and `explain` found them.
- Give each review something real to look at, with numbers from a script that is kept beside it.
- A guess that decides something (a cut-off, a share) is measured on whole towns before it is put to the user. Sometimes the answer is that no cut-off is needed (row 389).
- A fresh author who may not read the code finds what those who wrote it cannot see.
- A name in a pack is part of the chances: a pack, an actor or an aim that is renamed grows another town.

## Goal

A new generator, beside the old one, that grows the five scenarios of today at least as well, and then the oasis without its kernel being opened.

- **A kernel** that holds state, time, chance, questions and changes, and no rule about towns.
- **A model** with three kinds of mover: actors (people, who want, weigh and act), processes (nature, which sees the ground only) and the times (the context: conditions, routes, shocks).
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
| The review of the towns of sprint 1a is skipped | user | 359 |
| The oasis site comes straight after phase 5 | user | 359 |
| Homes and great works take their turn by urgency; people respond in the same turn; nature sees the ground only | user | 381 to 386 |
| The design stands. Lanes come first, and the user sees those towns before the rest of phase 4 | user | 387 |
| About twice the code of the old generator is expected; it is counted at the end of phase 4 | user | 388 |
| What decided a choice is recorded as data, and named by what was measured | user | 389 |
| A pack may say "only where" | user | 390 |
| The format of a pack stands; its authors say how it was to use | user | 391 |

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
    ground/      Ground, features (crossing, flow, shore, bluff), the contract of a site, raster helpers (cost distance, distance transform)
    model/       actors, causes, wants, projects, works, processes, the times, fields, the turn
    common/      what every town needs: the kinds of record, households, centres, walking and traffic; the projects take_plot, build_house, cut_lane, found_compound, wear_road, way_out, and what those that lay a way share (lay_way);
                 the process wear; the plot forms strips and courtyards
    author/      the vocabulary a pack may import, and the commands check, describe, try, look, explain
packs/
    sites/       river, harbour, oasis
    cultures/    northwest_europe, maghreb, roman, central_asia
    traditions/  islamic_town, waterside
    contexts/    medieval_europe, medieval_maghreb, roman_west, silk_road
    scenarios/   rivertown, harbour, medina, medina_harbour, roman_grid, caravan_city
tests/
    kernel/, model/, common/     small and fast: one thing each
    packs/                       each pack checks, and grows a small town
    towns/                       whole towns against rules.py; batches
```

Three rules, each held by a test that reads the syntax tree:

- `townkit/kernel` and `townkit/ground` import nothing from `model`, `common` or `packs`, and hold no word for anything in a town but ground, thing, actor, process, condition and centre.
- A pack imports `townkit.author` and other packs. Nothing else, but for a site, which imports numpy and shapely too (2.4).
- A process's `step` is handed the ground (fire and wear: the fabric), its own state, the clock and a random stream. A shock is handed the measures of the town. None of them is handed the world, nor an object that holds it.

## Standards, for every task

- One statement to a line; full names; type hints everywhere. `ruff format`, `ruff check` and `pyright` are clean. Lines of 110 characters at most.
- Every number that is a judgement is a named parameter with a unit and a line of meaning; a guess is marked.
- No sentence that reaches a record is in `townkit/`, but for the defaults a pack may replace.
- Tests of the thing itself, in milliseconds, before any town is grown.
- A row in `DECISIONS.md` for a decision of principle or direction only. How a task was done goes in its handover note. Short, plain sentences.
- **Design reviews** are marked in phases 1 and 3, where the shapes are set that everything later stands on. At a review, work stops until the user has looked. What was decided there gets a row in `DECISIONS.md`, and `docs/redesign/` is changed to match.
- At the end of each phase: towns are **looked at** (`townkit look`, and the viewer), a batch report of eight seeds is laid beside the old generator's, and this plan gets a handover note under the phase, as the sprint plans have.
- No limit on how long a town takes (row 394). Clear code comes first; a speed pass changes no town.

## The phases

| # | Phase | Ends with | Size |
| --- | --- | --- | --- |
| 1 | The kernel | A hand-made world, changed through transactions, saved, shown in the viewer | L |
| 2 | Ground and the river site | The land of any seed, the same as the old generator's to the cell | M |
| 3 | The model, and a hamlet | A river village of 150 households, grown by actors, with tools that say what happened | L |
| 4 | The fabric of a town | The river town and the medina, without their great events | L |
| 5 | Great works, nature and the times | Four scenarios whole; the known faults gone as a class | L |
| 5b | The oasis site | A third kind of land, with its water, and no change to the kernel | M |
| 6 | One people after another | The Roman town that empties and is settled again | M |
| 7 | Cause in place of dates | Towns whose size and great works follow from what they live on (sprint 1b) | L |
| 8 | New ground | The caravan city, on the oasis of 5b, with no change to the kernel (sprint 1c) | L |
| 9 | The old generator goes | One generator, new viewer towns, the documents written again | M |

Phases 1 to 3 must go in order. After phase 3, the packs of phases 4 to 6 can be worked on side by side, a pack to a session.

---

### Phase 1: the kernel

Nothing here knows what a town is.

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

> **Handover, 1.1.** Made: the packages of `townkit/` and `packs/`, each with a docstring only; `pyproject.toml`; `tests/kernel/test_structure.py`, with the three rules and planted faults for each.
>
> - `ruff format`, `ruff check` and `pyright` read `townkit/`, `packs/` and every folder in `tests/` but `tests/scenarios/`. A new test folder joins by itself.
> - Pyright is strict, but for four rules that only say a library has no types. scipy and scikit-image have none, so state the type of what comes from them.
> - pytest now imports by path (`importlib`). Test files in different folders may share a name. Give test folders no `__init__.py`: with one, `tests/towns/` would hide `tests/towns.py`, and `tests/packs/` could hide `packs/`.
> - The kernel and the ground may hold none of the words in `TOWN_WORDS`, in names or in texts. So the kinds of 1.2 (plot, road, building) cannot be classes in `townkit/kernel/`. The base class can; the kinds need another home, such as `townkit/model/`. Settle this in 1.2.
> - The ground may import the kernel, but not the other way round. A pack may import `typing` and `__future__` besides the vocabulary.
> - The third rule sees only classes that name `Process` or `Context` as a base. It does not see the two base classes themselves, nor a subclass of a subclass. Look at it again when they are written.

> **Handover, 1.2.** Made: `townkit/kernel/records.py` (the base class `Record`, `Source`, the marks, `to_saved`), `townkit/kernel/reasons.py` (`Reason`, and the type of the lookup), `townkit/common/kinds.py` (the 18 kinds), `townkit/common/frame.py`, and tests beside them. The material for R1.a is in `planning/reviews/r1a-records/`. R1.a is held: the user agreed to all four recommendations (rows 367 to 370).
>
> - A kind is a class under `@record("name", detail=...)`. Each attribute is `Saved[...]` or `Working[...]`; one that is neither is refused by name when the class is defined. A class without `@record` is found only when it is saved.
> - A saved attribute is left out of the file while it has its default. Numbers with a fraction are rounded to 0.1, all of them. `metadata={"key": ...}` gives another name in the file: `by` is saved as `maker`, `geom` as `g`, `traffic` as `hist`.
> - One key is new, `by`: `actor`, `process` or `times`. No key of today is left out (`LEFT_OUT` in `tests/common/test_kinds.py` is where one would be listed). The rows without an id (`meta`, `grid`, `map`, `contour`, `river`, `depth`, `trees`, `field`, `regrowth`) are not records, and are for 1.9.
> - **How 1.4 changes a record:** by plain assignment, on commit. To end one, set `end` and `why`. To reshape one, append `Earlier(year, geom)` to `was`, set `geom`, and call `check_shape()`, which otherwise runs only when a record is made. Nothing stops other code from assigning; that packs do not is for `ask` and the transaction to see to.
> - **Only outlines can be reshaped.** `was` is on every kind, but `tests/rules.py` and the viewer read each earlier shape as an outline: on a road of two points the rules fail with an error. Today a line that is cut is ended and replaced. Keep that in 1.4, or change both readers.
> - A record is made whole: `id`, `start`, `by` and `cause` must be given. The sketch `tx.add(Wall(geom=line, material='stone'))` in `1-foundation.md` does not do that. The sketch is changed; the form is for R1.b.
> - Left for 1.9: a record made and unmade in one turn is not written, and what replaced it points through to what it replaced (`before` in `rivertown/export.py`). Left for 4.8: outlines of courtyards may be off by 0.15 m, not 0.08.
> - Working data is there only where it is sure to be needed (`frame`, `cells`, `flow`, `life`, `lasts_until`). The task that needs more adds it. `means` is left out, for it belongs to a household.
> - shapely says that `intersection` and its like give a `BaseGeometry`, so pyright asks a port to narrow the type before it goes on a record. That is the place to drop slivers and pick a piece.

> **Handover, 1.3.** Made in `townkit/kernel/`: `world.py` (`World`, and `Ground` as a stub), `ask.py` (`Ask`, the questions), `store.py` (`Store`, where all is kept and changed), `people.py` (`Group`), with tests in `tests/kernel/test_world.py`.
>
> - **Asking.** `world.ask` has `standing(Kind)`, `stood_in(Kind, year)`, `ever(Kind)` and `find(Kind, id)`, and the present `year`. A class finds its subclasses too, and the answer has the type that was asked for. `Record` finds all things, `Group` all people. Answers run from the lowest id up.
> - **Years.** A thing stands from its start until before its end. What starts and ends in one year stood never; only `ever` and `find` give it. An end may be set beforehand (the scar of a fire) and comes by itself. A thing may be recorded when it is over (ground that was lost). `stood_in` refuses a year to come.
> - **`stood_in` gives today's record, not its shape in that year.** The earlier shapes are in `was`.
> - **How 1.4 changes the world.** An act keeps one dict of drafts, by id. To make something, put in the whole new record; its id is `store.next_id` plus the number of new ones in the dict. To change something, put in `draft_of(record)`, once, and set its attributes: `end` and `why`; or `was`, `geom` and then `check_shape()`; or any other, such as the street a plot faces. To commit, call `store.apply(drafts)`. To give up, drop the dict: no id was used and nothing was touched.
> - **How an act sees its own work.** `Ask(store, drafts)` answers over the world and the drafts, with the same code. The world's own `Ask` has no drafts. The dict is read at each question, so one `Ask` serves the whole act.
> - `apply` checks all drafts before it changes anything. It refuses an id that is not the next, so of two acts open at once only one can add. It refuses to change what has ended, to move a start, and to set an end in the past.
> - `World._store` is private. `World.act` (1.4) should hand it to the transaction, so no other module needs it.
> - **For review R1.b: within an act there are two objects for one changed thing.** The draft has the new shape, and the record that a project held from before has the old one until the commit. Then the record takes the values of the draft, and the draft is of no more use. So `tx.reshape` should return the draft, `tx` should go by id when it is handed either, and code should compare ids. The other way is to change the world at once and undo it when the act is given up. Then there is one object, but the world is seen half changed while an act is open.
> - `draft_of` copies lists, dicts and sets, not arrays. Replace an array such as `cells`; do not write into it.
> - **People.** `Group` is few or many people who act as one: a name, `belongs_to` (ids of larger groups), start, end, source and reasons. A household and a parish will be subclasses, outside the kernel. Things and people share one count of ids, so an id says without doubt what it means. Not every id in the file will be a thing's. A `Group` is not a `Record`: it has no shape, no marks and is not saved. What of it is saved is for 3.3 and 1.9.
> - **For 1.6:** `world.advance(year)` goes to a later year, and does nothing else.
> - **For 2.1:** the `Ground` of the kernel is a protocol with a width and a height, for the saved file. Any class that has them will do. The type checker lets `world.ground` be used for those two only, so 2.1 must settle how the model gets the full type: the protocol grows, or `World` takes the ground as a type parameter.

> **Handover, 1.4.** Made in `townkit/kernel/change.py`: `Transaction` (what `world.act` gives), `Act`, `Told` and `History` (`world.history`), with tests in `tests/kernel/test_change.py`. The material for R1.b is in `planning/reviews/r1b-change/`. R1.b is held: the user agreed to all six recommendations (rows 371 to 373).
>
> - **The world is changed at once, and put back if the act is given up or fails.** This is not what the plan and the note of 1.3 say. With drafts, a project that held a plot from before saw its old shape inside the act. The drafts of 1.3 are gone: `Ask` takes only the store, and `Store.apply` is now `add`, `sort_out` and `forget_from`.
> - **Making.** `tx.add(Wall, title=..., geom=line)`. Pyright checks the attributes. The act gives `id` and `by`, which cannot be given by hand, and `start` and `cause`, which can. For this the four are marked `field(default=SUPPLIED)`: optional for pyright, still refused when run. A subclass of `Group` works the same way.
> - **Changing.** `tx.end(thing, why)`, `tx.replace([old], Kind, ...)`, `tx.reshape(thing, outline)` for outlines only, and `tx.change(thing).attribute = value` for the rest. `change` returns the thing itself. What has its own way (`NOT_BY_HAND`) is refused when the act ends.
> - **What replaces something that ended long ago** (a house on an empty plot) is made with `tx.add(Building, replaces=[old.id], ...)`. `tx.replace` ends the old one, so it refuses one that an earlier act ended.
> - **Giving up** raises `GivenUp`, which stops at the `with`. The caller reads `tx.done` and `tx.given_up`. Any other error undoes the act and goes on. An act inside an act is refused, and so is `advance` while one is open: parts of an act are functions that take `tx`.
> - **After the `with`**, pyright calls a name that was set inside it possibly unbound. Return from inside the `with`, or ask the world again.
> - **History.** An act keeps year, source, reason, the ids added, ended, reshaped and changed, and what is told. `history.of(id)` gives the acts that touched one thing, `history.log` those that are told. Only saved attributes count as changed. A `Group` has no marks, so each of its attributes counts: if a cohort of households changes every turn, 3.3 must say what of it is working data. An array on a `Group` cannot be compared yet.
> - **For 1.5, how a view learns what changed.** At the end of an act, in `Transaction._commit`, the classes of the values of `_before` are the kinds that were touched, also those of which only working data changed. That is the one place to mark views old. While an act is open the world is already changed, so a view of a kind that the act has touched must be worked out for that question and not kept. Then giving up needs no word to the views.
> - **For 1.7:** `why`, `cause`, and the title and note that are told are all a `Reason`. The text of `give_up` is for whoever reads a run, and reaches no file.
> - **For 1.9:** the log line of today also has `id`, `short`, `minor` and `part`. The viewer puts a label on the time line only for a line with `short`. Checks after each act belong near the start of `_commit`, after `_changed` and before the first `sort_out`: an error there undoes the act whole. Later is too late, for `_undo` does not put back what `sort_out` took from those that stand, nor take an act out of the history.
> - **Not caught:** setting an attribute without `tx`. It works, but is not in the history, and is undone only if the act had touched that thing. A wrong type that pyright was not shown is taken too, but for shapes.
> - `building.plot` is not an address: `tests/rules.py` wants what a building stands on to be older than the building. A house that stays when plots are joined keeps naming the old plot.

> **Handover, 1.5.** Made: `townkit/kernel/views.py` (`View`, the decorator `view`, the spatial index), `ask.view` and `ask.near` in `ask.py`, and marks in `store.py`, with tests in `tests/kernel/test_views.py`.
>
> - **A view** is a function of an `Ask` under `@view(depends=(Spring, other_view), year=False)`. `ask.view(it)` gives the answer, with its type. The function gets an `Ask` that refuses every kind, view or year that was not declared, so a circle is refused too. A kind stands for its subclasses.
> - **`ask.near(Kind, shape, metres)`** gives what stands within that distance, edge to edge, lowest id first. Its index is one view for each kind that is asked for, and a view that reads the kind may use it.
> - **How a view gets old.** The store has a number for each class, its mark. It goes up when an entry of that class or of a subclass changes, and never goes down. An answer is kept with the marks of all that the view reads, and holds as long as they are the same.
> - **Inside an act**, attributes can be set at any time after `tx.change` or `tx.add`. So at each question, what the act has touched is compared with a copy of it. Only a real change makes a view old. At the end of an act, done or undone, the marks of all kinds it touched go up once more, so nothing worked out from half an act is kept. This is done in `Store.end_act`, not in `_commit` as the note of 1.4 proposed.
> - **Working data counts as a change too**, for a view may read it. An array is compared by identity: replace it, do not write into it.
> - **Years.** `advance` sorts out what has its end by then, and raises the marks. `year=True` is only for a view that reads `ask.year`.
> - **Measured** with 500 and 3,000 things: a question to a kept index takes 0.1 ms, and a loop over all of them 0.5 and 2.9 ms. Working the index out takes 0.2 and 1.1 ms. A hundred questions in an act that has changed one thing take 11 and 14 ms; after 200 changes, some 75 ms. A hundred times adding one and asking takes 0.1 and 0.4 s.
> - **An answer is shared.** Arrays in it are locked, also inside tuples and frozen dataclasses. A list, dict, set, iterator or open dataclass is refused. Not protected: the records in an answer, what a library object holds, and the array that a locked one is a slice of. An array that belongs to a record is locked with the answer: copy it if that is not wanted.
> - **Not caught:** a view that reads something by another way than its `Ask`, such as a global; and a record that is changed without `tx`.
> - **For 2.1, the ground.** A view cannot read the ground yet, for `Ask` does not have it. Give `Ask` the ground, let a view declare `ground=True` as it does `year=True`, and add a count of the ground's changes to the marks in `Ask._answer`, as the year is. If an act can move the ground, undoing it must raise that count as well.
> - **For 3.2 and R1.c: for a costly view, by kind may be too coarse.** In the old generator, river town of seed 3, one survey takes 35 ms. It runs 166 times, and plots are claimed 2,847 times. A walking view that depends on plots would be old after each plot. Asked for between any two, it would take some 100 s in a town. So ask once for a turn and hold the answer while the households choose, or leave plots out of what walking depends on. The index is cheap enough either way.

> **Handover, 1.6.** Made in `townkit/kernel/`: `chance.py` (`Chance`) and `clock.py` (`Clock`), with tests beside those of the rest. A world is now made as `World(ground, Clock(first=1200, last=1500, step=5), seed)`. It has `world.rng(owner, purpose)` and `world.clock`, and `world.advance()` takes no year: it goes on by the step.
>
> - **An owner** is a thing, a group, or the name of something in a pack. A name is a plain text, so an event and a layer of one name and one purpose share a stream. Whoever hands out names in phase 3 must keep them apart.
> - **An id is not used as a name.** It counts all that was made before, so one more thing early in a run would change the draws of all later ones. An id is also used again after an act is given up. A thing is named by its kind, its start and the box around its first shape, to 0.1 m; a group by its class, its start and its name. Those that were born alike get a number, in the order in which they first ask. So no two ever share a stream.
> - **What this does not achieve.** A thing that ends up at another place or in another year has other draws. Groups of one class and one name that come in one year are told apart only by the order of asking: one more of them shifts the later ones. So 3.3 should give households names of their own, or draw from the plot. A thing that is reshaped in the year it was made, before it first draws, is named by the later shape.
> - **What is drawn before a thing is made** must come from something that exists: a plot's width from its street. All slots of a street then share one stream, and one more shifts those after it on that street.
> - **A stream goes on** when it is asked for again; it does not start anew. This keeps a chance taken every turn from being the same one every turn. It also means that asking one time more shifts the later draws of that owner and purpose. An act that is given up does not give draws back, so a second try is a new one. A thing that is made again in the same place after such an act has draws of its own too.
> - **For 2.5, the old streams** need nothing from the kernel. The seed is enough: `np.random.default_rng([seed, 1])` in the site, which makes its ground before there is a world.
> - **For 3.5:** a process and the times get a stream by their name, such as `world.rng(process.name, "step")`, and the clock, which holds only numbers. A process cannot move it, for a clock is never changed: each turn has another one.
> - **`clock.every(years)`** is a question, true or false. It is true on the first date, and in the turn that reaches or passes each full span since then. If the step is longer than the span it is true once in a turn, not several times. For a rate, use `clock.passed`, the dates since the turn before. It is 0 on the first date.
> - **The last turn is short** if the step does not fit, so the last date is always reached. Loop with `while world.clock.now < world.clock.last`. The first date is a turn too, before any `advance`, as in the old generator.
> - **For 3.4, durations.** `clock.dates(years)` rounds up: a house of half a year is over by the next date, so it gives 1. It does not say that the house takes a year. Two houses of half a year, one after the other, are 1 if their years are added first and 2 if they are not. What fits in a turn is for 3.4 to say.
> - **Measured:** a new stream takes 20 microseconds and some 1.2 kB, and asking again 0.6 microseconds. Ten thousand plots with two purposes each take 0.4 s and 25 MB.
> - The same draws on every machine hold for one version of numpy, which `requirements.txt` fixes.
> - The scripts of review R1.b were changed to make and move a world in the new way.

> **Handover, 1.7.** Made in `townkit/kernel/`: `params.py` (`Parameters`, `param`, `guess`, `source`, `parameters_of`), `Sentences` in `reasons.py`, and `names.py` (`not_known`), with tests beside those of the rest.
>
> - **One form for a number.** `gap: float = param(guess(44), "m", "...", least=5)` in a class that builds on `Parameters`. The class is a frozen dataclass without a decorator, and a pack sets the number by keyword, `CutLane(gap=30)`. A constant of a module has no form: a pack could not set it for one people only. Numbers that belong to no project get a small class of their own, and whoever reads them is handed an object of it.
> - **The type must be written**, `gap: float`. The sketch without it does not work: pyright then does not see a keyword. It is refused when the class is defined, as are a bare number, an empty unit and an empty meaning. What has no unit says "share" or "count".
> - **A number is an int, a float, or a tuple of these**, such as a width from 7 to 12.5. `least` and `most` hold for each number in it. That the first of a pair is the smaller is not checked. There is no form for a choice: use `Literal` for a word. Pyright checks it, but nothing does at run time yet.
> - **Guesses.** `guess(...)` and `source(..., "note, part")` go round a default and round a value that a pack sets, in the same way. So `guess=True` is gone. They are in the kernel because the class takes the mark off. They work only on a whole parameter: inside a tuple the mark is refused, and in a plain table such as `needs={...}` nothing takes it off. That is for 3.1 or 3.9.
> - **A value that is set without a mark has no origin**, also if the default was a guess. `dataclasses.replace` loses the marks of all values. `culture.change(...)` must not use it as it is.
> - **For 3.9:** `parameters_of(CutLane)` and `parameters_of(CutLane(gap=30))` give name, type, value, default, unit, meaning, guess, source and range. Other attributes, such as a title, are allowed and are not listed. `townkit.author` has to pass on `Parameters`, `param`, `guess` and `source`. Refusals do not name the file and line yet.
> - **Sentences.** `add(pack, {...})`, `change(pack, {...})` and `add_defaults({...})`. An object of `Sentences` is the `words` that `to_saved` wants. Defaults are kept in a table of their own, so the order does not matter. A key that is misspelt is found by `change`, but not by `add`, which takes it for a new one.
> - **Facts** are put in as they are; a number is rounded to 0.1, and 3.0 is written as 3. So give a share as per cent. In braces stands a name and nothing else. There are no plural forms: a fact brings its own word, "2 houses". Then that word is in code, which the standards do not want. Settle it when the first such sentence is ported.
> - **For 3.4 and 3.9, missing words.** A missing key is found only when the sentence is asked for. To find it before a town is grown, a project must list the reasons it can give, with example facts. `check` then calls `words(reason)` for each, and compares the keys to find sentences that nobody reads. Nothing lists them yet.
> - **For phase 6, and R1.c: two peoples with other words for one key.** There is one sentence to a key in a whole run. If two cultures each replace the default for one key, the second is refused, and with `change` its words go on the first one's records too. Either a pack's keys begin with its name, or the words are chosen by who made the record.
> - **For 1.8:** `not_known("the capability", name, known)` gives the text of a refusal, with the nearest match.

> **Handover, 1.8.** Made in `townkit/kernel/`: `capabilities.py` (`Capability`, `Contract`, `check_contracts`), and in `names.py` `nearest` and `not_declared`, with tests beside those of the rest.
>
> - **A capability is a typed constant**, declared once with its meaning: `FLOW = Capability("feature.flow", "water that runs one way")`. Pyright finds a misspelt one before anything runs. With texts, only a run could, and it would need a list of all names. Now there is no list and no registry.
> - **A part has a `Contract`**: who it is, in the words of a refusal, what it provides and what it requires. `contract.has(FLOW)` is for the `if` of a pack. `Site.has` (2.4) should pass on to it.
> - **A name that nobody declared** fails at the import. `not_declared(error)` puts that into words:
>
>   ```
>   land.words: the name 'FLWO' is not known. Did you mean 'FLOW'? Known: FLOW, SHORE.
>   ```
>
>   Python gives no nearest name for a module inside a package, such as `townkit.author`. **Nothing calls `not_declared` yet: `check` (3.9) must**, when it imports a pack. Until then a run shows Python's own text, without the nearest.
> - **A name in quotes is refused**, spelt well or not, in `has` and in a contract: `the site 'coast': 'feature.shroe' is not a capability. Import the constant that declares it, and give that in place of its name`. Not caught when run: `"feature.flow" in contract.provides`, which is false. Use `has`.
> - **A capability that no part here provides**, from `check_contracts`:
>
>   ```
>   the field 'downstream' needs 'feature.flow' (water that runs one way), which no part here provides. The nearest by name is 'feature.shore' (the edge of a sea).
>   Provided: 'feature.shore' by the site 'coast', 'salt' by the project 'salt pans'.
>   ```
>
>   There is a line for each part and each thing it lacks, and one line with all that is provided. It does not ask "did you mean", for the name is right. The nearest is by spelling only, so its meaning is given with it.
> - **Provided** means that a part has it or could make it. The project that founds a market provides `centre.trade`. Whether one stands is for `ask`. Not caught: a project that needs what only it can make passes the check, and may never begin.
> - **Provided twice** is fine, by two parts or by one. Two declarations with one name are the same capability, also if their meanings differ. That is not refused.
> - **What every site has is no capability**, so nothing requires the ground. A pack writes `site.has(SHORE)`, with an import from `townkit.author`. The sketches in `docs/redesign/` 3 and 7 are changed to match.
> - **For 2.2 and 3.2:** none is declared yet but in tests. Declare `feature.*` with the features and `centre.*` with the centres. Those that packs share belong in `townkit`, for a culture must not import from a site.
> - **For 3.1, fields:** packs write field names as texts (`'flow.below'`), so the table of fields refuses a misspelt one with `not_known("the field", ...)`. A field that is used becomes a `Contract` with what it requires. Name the user too: "the field 'flow.below', for the craft 'tanner'". `near.<centre>` is a family of fields: look the centre up by its name among the centres that are declared, and require the capability of that centre. A condition can do the same. Nothing in the kernel is needed for it.
> - **Row 190, a land that a culture does not know:** the warning is not built. It can compare the lands a culture lists with what the site's contract provides. It has nothing to do with `requires`, which always refuses.

> **Handover, 1.9.** Made in `townkit/kernel/`: `export.py` (`save`), `schema.py` (`schema_of`), checks in `change.py` and `world.py`, and the mark `Link` in `records.py`, with tests beside those of the rest. The hand-made town is `tests/common/hand_made_world.py`. The material for R1.c is in `planning/reviews/r1c-kernel/`. R1.c is held: the user agreed to all seven recommendations (rows 375 and 376). After the review a shape with heights is refused, in `Record.check_shape`.
>
> - **`save(world, path, words, meta, rows)`** writes `meta`, then `rows`, then the records. The kernel gives version, seed, size, dates, step and log. The caller gives the rest: more keys of `meta`, and rows with a `kind` and no `id`. A key that the kernel writes cannot be given. Nothing is written if anything fails. The end in `meta` is the present date, so a run that was stopped can be saved too.
> - **What today's viewer needs from outside, or it fails:** in `meta` `heart`, `places`, `layers` (may be empty), `rock`, `closing`; the rows `grid`, `trees`, and one `contour` or more; `river` for the 3D view; one plot, one road and one building. **An event must be told in the first year.** `META` and `land_rows` in the hand-made town show the least that will do. Settle in 2.4 and 3.11 who gives them.
> - **`version`** is 1, and a file without one is from the old generator. It goes up when a reader made for the old number would go wrong. No test finds a change that should have raised it: whoever takes a key away, or changes its form, must think of it.
> - **`Link`** marks a saved id: `road: Saved[Link]`, `Saved[Link | None]`, `Saved[list[Link]]`. Use it for every id of a record. The saved file follows it, and an id of a group, or of nothing, is refused by name when the file is saved.
> - **Made and unmade in one turn:** not written, and what replaced it points through to what it had replaced. The one exception is a record that something written names by a `Link`, such as a house on a plot that was joined in the turn it was made. Then the record is written, with its end in the year of its start. No reader draws such a one, and `ways_out` in `tests/rules.py` needs it to find the house. An empty `replaces` is left out, for the viewer takes one to mean "redrawn".
> - **The log:** `id` is the key of the title, so one sort of event has one id in every town. `tx.tell(title, note, short=...)` gives the label on the time line. `note` is always written, for the viewer prints it. **Left for 3.3:** `minor` (a label that gives way to others) and `part` (which pack an event is from). The 3D view knows events by a list of today's ids, and has no labels for new ones.
> - **Nothing of people is saved.** A row with an `id` and no shape breaks `tests/rules.py` and the viewer. If 3.3 wants households in the file, give the row another key than `id`, or change the readers.
> - **The schema** is made on demand, and no copy is kept. It has forms for the types that the kinds use now. Another type, such as a `Literal`, is refused by name: add its form to `SIMPLE` or `value_schema`. Test files need `jsonschema`, a new line in `requirements-dev.txt`: a checker of our own would be a second thing that can be wrong. `townkit/` does not need it.
> - **Checks:** `World(ground, clock, seed, checks=[check])`. A check is a function of `ask` and the `Act`, and gives what is wrong in words, or None. It raises `CheckFailed` with its name, and the act is undone whole. It is not a giving up: the run stops. An act that gave up is not checked, one that changed nothing is. The town's own checks (no plot in water) are for 3.5 and 3.7.
> - **North is at 0.** The second number of a place grows to the south, in the old generator and in the viewer. Two docstrings said the other way round, and are mended.

**1.2 Records.** The kinds of today, from `export.py` and `how-it-works.md`, section 10: road, plot, building, compound, landmark (hall, market), wall, gate, bridge, quay, ground, lost, sea, damage, trace, ruin, old wall. Each with `id`, `start`, `end`, `by` (a source: actor, process or the times), `cause` and `why` (reasons), `replaces`, `geom`, `was`. Working data (map cells, frames) is on the class too, marked not saved.

**1.6 Time.** The kernel takes a date to be a whole number, and does not ask what it counts. For a town it is years, and the turn is some of them. The clock turns a duration in years into dates, so that another run could count weeks (row 374). Nothing more is built for that now.

**1.4 Change.** `with world.act(by=..., why=...) as tx:` gives `tx.add`, `tx.end`, `tx.reshape`, `tx.replace`, `tx.give_up(text)`. Giving up leaves the world as it was: changes are made at once, and undone if the act is given up (row 371; first planned was to hold them back until the commit). An act may be marked as *told*, with a title and a note; those are the town's log.

**1.5 Views.** Dependence is by kind of record ("roads", "plots"), which is coarse and enough. A view may depend on other views.

#### Design reviews in phase 1

Three stops. At each, work halts and the user looks, before any later task builds on it. Whoever did the task prepares what is listed under "to look at", so the review takes minutes and needs no reading of the whole code.

| Stop | After | Why here | To look at | Questions to settle |
| --- | --- | --- | --- | --- |
| **R1.a Records** | 1.2 | Every later line of code reads and writes these classes. A change afterwards touches everything | The classes for three kinds (plot, road, building), each on one screen. One of each as it is written to the saved file, beside the same record from today's file. The same three written with plain dataclasses and with a library (open decision 3) | Is it plain what is saved and what is working data? Does `by` hold an actor, a process or the times without strain? Does a record read well where it is used (`plot.frame.width`, not `p['fr'].width`)? Which of the two ways of writing them? |
| **R1.b Change** | 1.4 | The transaction is the only way anything changes the world. Its shape decides how every project is written | Three short acts written against it: one that adds, one that ends and replaces, one that gives up halfway. The history they leave, printed. An act that is told, as a line of the town's log | Can code inside an act see its own changes before it commits? (A project that cuts a lane and then marks out plots along it needs to.) What does giving up cost? Is the history enough to answer "why is this here", and no more than that? Is one act the right unit: a whole wall, or each gate? |
| **R1.c The kernel's face** | 1.9, the end of the phase | Phase 2 and all after it use this and nothing behind it | Every public name of `townkit/kernel` on one page, each with one line. The hand-made world in the viewer. The saved file's schema | Is anything there that knows what a town is? Is anything missing that phase 3 will have to reach behind for? Are views by kind of record fine enough? Does a refusal by capability read well? Could a record hold a void in rock, and a link between two levels (`ideas/underground-and-the-redesign.md`)? Which places in the kernel take a shape to be flat? This is only to know the answer: nothing is built for it |

Tasks 1.3 and 1.5 to 1.8 need no stop of their own; they are seen at R1.c.

*Done when* a test builds a world of three streets and twenty plots by hand, ends some and reshapes others through transactions, gives one act up halfway and finds nothing changed, saves the world, `tests/rules.py` passes on the file, and the old viewer shows it. Every module has tests of its own, and `pyright` is clean.

> **Handover, phase 1.** All of the above holds: see `tests/common/test_hand_made_world.py` and the pictures in `planning/reviews/r1c-kernel/`. No town grows yet, so there is no batch report.
>
> What phase 2 should know:
>
> - **Task 2.1 must open the kernel in one place: the ground.** `Ask` does not have it, a view cannot say that it reads it, and an act cannot change it and take that back. The notes of 1.3 and 1.5 say how. Settle there too how the model gets the full type of `world.ground`.
> - **The kernel does not end what stood on lost ground**, though the sketch said so (now changed). What becomes of a street that loses a stretch is knowledge of towns. The ground reports what changed, and code in `townkit/common/` acts on it, in one act.
> - **Three more things are missing, for phase 3:** a place for the conditions of the times, which views can depend on (3.1 or 3.5); a way to say what of a `Group` is working data (3.3); and what `explain` reads, for the file holds no scores (3.10). `planning/reviews/r1c-kernel/README.md` goes through phase 3 task by task.
> - **A site gives the land rows of the file**: grid, contours, river, trees, fields.
> - **Features** need their capabilities declared outside the kernel (2.2).
> - The kernel takes shapes to be flat in seven places, listed in the review. The ground will add its own.

---

### Phase 2: ground and the river site

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 2.1 | `Ground`: the maps every site must give (height, slope, wet, water, distance to water, cost, rock and haul), the questions, and `sink` and `raise_` with the report of what changed | M | 1 |
| 2.2 | Features: `Crossing`, `Flow`, `Shore`, each a typed thing the ground holds a list of, and a capability | S | 2.1 |
| 2.3 | Raster helpers: cost distance with the way back, distance transform, sampling. Thin and typed, over `scikit-image` and `scipy` | S | |
| 2.4 | The site contract: `Site` makes a ground, lists its features, ways in, processes and fields, and where a town may start | S | 2.1, 2.2 |
| 2.5 | Port `River` as `packs/sites/river`: the valley, the ford as a `Crossing`, the river as a `Flow` | M | 2.4 |

> **Handover, 2.1.** Made in `townkit/ground/`: `ground.py` (`Ground`, `GroundChange`, `Going`, `Layer`, `Supply`), `maps.py` (places, cells, the types of maps), `shapes.py` (areas); in `townkit/kernel/`: `ground.py` (`AnyGround`, `GroundMove`), and the opening for it in `ask.py`, `views.py`, `change.py` and `store.py`. Tests are in `tests/ground/` and `tests/kernel/test_ground.py`.
>
> - **A ground never changes.** `sink` and `raise_` give a `GroundChange`, which has the ground before and another ground after. The world has the new one only when an act takes it: `change = tx.move_ground(ground.sink(area, depth=1.6))`. Giving up puts the old object back. A map that was worked out belongs to one ground, so none can be old.
> - **So a process may be handed the ground as it is** (3.5). It can try a move, look at the result, and give back the change. It cannot carry it out. If it makes two, the second starts from `first.after`. An act refuses a move that does not start from the present ground.
> - **The full type comes by asking with the class**, as for things: `ask.ground(Ground)`. This is neither of the two ways that 1.3 named. A type parameter on `World` would also be needed on `Ask`, `View`, `Transaction` and `Check`, and in every hint that names them. A wider protocol would put heights and water in the kernel. A class that is not that of the ground is refused when run, as in `ask.find`. `world.ground` has only a width and a height, for the saved file.
> - **A view says `ground=True`**, as it says `year=True`. `Act.ground_moved` says that an act moved the ground, but not where: that is in the records it made (`lost`, `ground`).
>
> **The maps.** All have one shape, [row, column], with north and west at 0. A place is (east, south). Cells are 5 m in the large scenarios and 4 m in the medinas.
>
> | Map | What it is | From |
> | --- | --- | --- |
> | `elevation` | Metres. Under open water, the height of the bed. Not `height`, which is the length of the map from north to south | The site |
> | `water`, `water_outline` | Open water, by cell and as a shape. Refused if the two are more than a cell apart, which finds a swap of east and south | The site |
> | `wet` | Low ground that floods. The site may mark water too, as the old river does | The site |
> | `rock` | The number of the layer at the surface; `layers` says what each gives. `NO_ROCK` where something was laid on it | The site |
> | `roughness` | A factor on the cost of going | The site |
> | `slope` | Metres for each metre. Open water counts as level, at `water_level` | Worked out |
> | `distance_to_water` | Metres, from middle to middle. Infinite if there is no water. Water off the map is not seen | Worked out |
> | `regions` | 1 is the largest piece of ground, 0 is water. Flood land is ground | Worked out |
> | `cost` | Metres of level going for each metre. Its numbers are in `Going`, all marked as guesses | Worked out |
> | `hauls` | One for each layer: the cost of carting from its nearest dry outcrop | Worked out |
>
> - **A region's number may mean another piece after a move.** Keep a place, and ask `is_same_region(place, other)`. A place in the water is in no region; the old `side` gave it one.
> - **The questions**: `cell_at`, `cells_at`, `cells_along`, `cells_in`, `places_of`, `elevation_at`, `slope_at`, `is_wet`, `is_same_region`, `meets_water`, `supplies`. Any map is read with `some_map[ground.cell_at(place)]`. A place off the map is in the nearest cell at the edge, as before.
> - **The report**: `lost` (was ground, is water), `gained` (the other way), `area` (all that was asked for, which is what matters when marsh is drained), `before` and `after`. The code in `common/` ends what is near `lost`. Neither side has a margin, and small pieces are not dropped: the old 5 m round the loss and 40 square metres are for that code.
> - An area that reaches off the map is refused. Cut it with `ground.outline`.
>
> **Held against `rivertown.land`** for seeds 1 to 8 of `rivertown`, `medina` and `harbour`, by giving a `Ground` the old maps (`water_level` 2 for a river, 1 for the sea): `slope`, `cost` and `hauls` are equal to the last bit, with the ford left out of the old one. Same region and same side agree at every place that was tried (400 on each map of `rivertown` and `harbour`).
>
> | Old | New |
> | --- | --- |
> | `W`, `H`, `C`, `NX`, `NY` | `width`, `height`, `cell`, `columns`, `rows` |
> | `XX`, `YY` | `cell_centres(rows, columns, cell)`, for the site; `cells_in(shape)` for the rest |
> | `h`, `bare` | `elevation`, and nothing: `bare` is the higher of `h` and `water_level` |
> | `flood`, `rock`, `layers`, `rough` | `wet`, `rock`, `layers`, `roughness`. The tops of the layers (`rock_top`) stay in the site |
> | `water_mask`, `water_poly` | `water`, `water_outline` |
> | `sl`, `base_cost`, `haul`, `sources` | `slope`, `cost`, `hauls`, `supplies` |
> | `to_water` | `distance_to_water`. The same on a coast. On a river the old one went by the middle line: up to 7 m off as a rule, 45 m at worst, near the edge of the map where water lies just outside it |
> | `away`, `clear` | `distance_to_water`. On a river `away` was the distance to the middle line less 23 m, so the limits that go with it change a little |
> | `side`, `sides` | `is_same_region`. Which banks the places outside lie on is for 2.4 |
> | `cell`, `xy`, `route` | `cell_at`, `places_of`; the route is for 2.3 |
> | `sink`, `make_ground` | `sink`, `raise_` |
> | `ford`, `ford_n`, `ford_w`, `wait`, `crossing` | A `Crossing` (2.2) |
> | `river`, `river_s`, `flow`, `current` | A `Flow` (2.2) |
> | `start`, `bluff`, `promise`, `ways`, `ways_in`, `reach`, `offing`, `climate`, the name of the water, `offers` | The site (2.4) |
> | `level`, `fill`, `made`, `born`, `tides`, `shelter`, `deep`, `depth` | The sea's process and `Shore` (5.6) |
> | `gone`, `lost`, `before` | **No home, and none needed**: the years and the outlines are in the records `lost`, and the first ground is an object that can be kept |
> | `wood` | **No home yet.** The site makes it (from noise, `slope`, and the distance to the middle line). The first tracks and the trees of the file read it: 2.4 |
>
> **What the next tasks should know:**
>
> - **2.2:** give `Ground` a field for its features. A crossing makes going easy (4 a cell, in place of 500), so `cost` must read the crossings; `hauls` then follows. Until then rock beyond a river costs 500 a metre of water to fetch. A crossing also changes when the bank beside it sinks, so `sink` must carry the features along.
> - **2.3:** four calls to scipy and scikit-image are in `ground.py`: smoothing, distance, pieces, and the cost distance in `_haul_from`. `Cells` here is a pair of arrays, rows and columns, which reads a map as it is. `Road.cells` in `kinds.py` still has a line for each cell; 3.6 should take the pair.
> - **2.4:** the saved file has one grid for all years, that of the first ground. The world does not keep the first ground, so whoever saves must.
> - **2.5:** give `flood` as it is, water and all. The cells of the river are a metre wider than its outline; that is allowed.
> - **5.6 and 5.7:** a bed that rises by different amounts, and stays under water, is the state of the process, which calls `raise_` when ground comes up. `raise_` with no water under it is no error: look at `gained`, and give the act up. Sunk ground now has a cliff behind it, and filled ground a steep edge (a slope of 0.12 beside water 2.1 m lower); the old maps kept the old slope, and 0.
>
> **Measured** on 220 by 300 cells, in ms, old in brackets: making a ground 3 to 5 (the old one is 800 to 1,900, but draws its land too); slope 2, distance 2 to 3, regions 1, cost under 1, once each; `hauls` 200 to 270, once, when first asked for after a move. Sinking a round of 60 m 1.2, its report 0.7, and all its maps but haul 5 (river 4, coast 237). An act that takes a move and undoes it 0.003. `slope_at`, `is_wet` and the like 0.0007 (0.0066); `is_same_region` 0.0013 (`side` 0.021); 500 places at once 0.027 (0.026); 100 m of a line 0.027 (0.4); the cells in a round of 60 m 0.06 (1.5). A ground with all its maps takes 3 MB.
>
> **Not caught:** an area narrower than a cell may change the outline and no cell, so a narrow channel does not part a region. A misspelt name in `supplies("stnoe", ...)` gives an empty list. Whoever unlocks an array on purpose can write in it.

> **Handover, 2.2.** Made in `townkit/ground/features.py`: `Feature`, `Crossing`, `Flow`, `Shore`, and the capabilities `CROSSING`, `FLOW`, `SHORE`; in `ground.py`: `features`, `features_of`, `provides`, `metres_below`, `shoreline`, `cost_without_crossings`, and `Going.crossing`. Tests are in `tests/ground/test_features.py`.
>
> - **There is one list**, `Ground(..., features=(ford, river))`, and `ground.features_of(Crossing)` finds them by class. So a site's pack can have a class of its own: a `Channel` that builds on `Flow` is found as both, and `provides = (*Flow.provides, CHANNEL)` gives both capabilities. The ground is not opened for it (5b.2).
> - **`Crossing`**, each number given by the site:
>
> | Attribute | Who needs it |
> | --- | --- |
> | `place`, `across`, `width` | The bridge (5.1): `line_beyond(5)` is its old line, and roads within 60 m of `place` meet there. The ways in and the start (2.4, 2.5) |
> | `wait` | The walking view (3.2): `wait / width` more on each metre of road in `water & cells_in(crossing.area)`. It is not in `cost`, nor was it in the old `base_cost` |
> | `approach` (old: 9) | `line`, whose cells are easy going, and whose ends are the ways in |
> | `breadth` (old: 20) | `area`, the water a street may run over (4.1, 5.8). Equal to the old `crossing` |
>
> - **`cost` puts 4 on every cell under the line of a crossing**, bank and water, whatever was there (`Going.crossing`). On an easy bank that is more than before, as in the old land. `hauls` follow.
> - **`Flow`** has a line, which runs the way the water does. In 2.5, turn the old line round where `flow` is -1. The field `flow.below` (3.1) is `ground.metres_below(centre, places) / 200`, cut off at -1 and 1. With several flows, each place goes by the flow nearest to it, and the centre is measured on that same flow. So the tail of every channel is below a centre at the outlet. The arrows of the saved file (`meta.flow`) can be read from the line; whoever saves does it.
> - **`Shore`** names a place out at sea, and nothing else. The line follows from the water of today: `ground.shoreline(shore, margin=25)`. So it cannot be old.
> - **What a move does** is said by each feature, in `after_move`. One that did not change is the same object.
>
> | | Ground sinks | Ground is raised |
> | --- | --- | --- |
> | Crossing | If the area touches it, it reaches to the first dry ground on both sides, and its middle moves. The wait stays the same in all. It is gone if a side has no ground left before the edge of the map | It is gone if no water is left under it. If some is, it stays as it was |
> | Flow | Stays | Stays, also where it is filled in. Whatever turns the water aside must make a new one |
> | Shore | The line follows | The line follows. It may be empty |
>
> - **For 5.1 and 5.8, a bridge and its crossing.** The bridge is a record, and does not change the crossing. A crossing is bridged if `ask.near(Bridge, crossing.area, 0)` finds one; then nobody waits. After the river took a bank, `width` may be more than the bridge is long: compare the two.
> - **For 2.4:** a site's contract can take `ground.provides`. Before there is a ground, each class has `Crossing.provides`.
> - **Left to 5.6:** `inland`, `shelter`, deep water, landings and the weak places of a shore. They need the sea bed and have no caller before that. How deep the water at a crossing is, is not asked: a ford over ground that sank deep is still a ford, as before.
> - **For 5b.4, a channel that dries up** changes a feature and no map. There is no method for it. `GroundChange(ground, replace(ground, features=...), MultiPolygon())` is taken by an act as it is.
>
> **Refused:** a flow of one point or off the map; a crossing that reaches off the map, ends in open water, or lies where going is easy without it (a pass needs no water); a shore whose sea is dry or meets no ground.
>
> **Held against `rivertown.land`**, seeds 1 to 8. `rivertown` and `medina`: `cost` with the ford and `hauls` equal to the last bit, and `metres_below` within 1e-11 m of the old `downstream` at 500 places each. `harbour`: the shoreline the same at the five margins in use. With a bank sunk beside the ford, the new width is 1 to 3 m less, for the old land looked for the bank in steps of 2 m; 0 to 3 of some 20 cells differ. To be equal, a crossing is looked at in 60 places, as before; `cells_along` misses corners.
>
> **Measured**, in ms, old in brackets: `metres_below` for 500 places 0.04 (0.04), the first time 460 to 560 (the old one paid the same when made), and not again after a move; `features_of` 0.0005; `cost` 0.3 to 0.4, with a ford or without; making a ground 6 to 7, 2 to 3 of it to check the features; sinking beside a ford 2.3, elsewhere 1.7 as before; `shoreline` 0.09 (0.04), asked once for a quay or a storm.
>
> **Not caught:** a ford with east and south swapped that lands on a steep hill or on the rim of the map, where going is dear too; a flow that runs the wrong way or lies beside its river; a river in one piece with the sea, whose banks are then part of the shore.

> **Handover, 2.3.** Made in `townkit/ground/raster.py`. Tests are in `tests/ground/test_raster.py`. All calls to scipy and scikit-image are in this module, and `ground.py` goes through it.
>
> | Name | What it gives | Who needs it |
> | --- | --- | --- |
> | `ways_from(cost, starts, cell)` | `Ways`, from one or many cells to all others | `hauls`; the walking view (3.2); a lane (4.1); what lies behind the shore (5.6) |
> | `ways.distance` | A map: metres of level going, infinite where there is no way | The same |
> | `ways.back(cell)` | The cells from there back to its start, both included. Its last cell says which start it was | A lane (4.1); which streets lead to the landing (5.9) |
> | `ways.count_back(cells)` | How many of the ways back from these cells go through each cell | Traffic on streets, once in a turn |
> | `route(cost, start, end)` | The cells from one to the other | Tracks (3.6), a way out (4.11), the way up to a stronghold (5.1), a way round (5.8) |
> | `nearest_marked(marks, cell)` | `distance`, and `cells`: which one, as two maps | The nearest street (3.2). `ways.distance[nearest.cells]` is what the walk is there |
> | `distance_to(marks, cell)` | The distance alone | `distance_to_water`; room for a dead end (4.8) |
> | `smoothed`, `pieces_of`, `grown` | What `ground.py` had | `slope`, `regions`, the check of the water; `smoothed` also for noise (2.5) and land value (4.5) |
>
> - **No way.** A cell of infinite cost lets no way in or out. What lies behind such cells has an infinite distance, and `back`, `count_back` and `route` raise `NoWayError`. So look at `np.isfinite(distance)` before you count. A high cost, such as 4000 for a wall in the old generator, is a price: a way goes through if there is no other.
> - **Refused:** a cost below 0 or not a number (scikit-image takes the first for a barrier, and crashes on the second), a cell off the map, the nearest of no cells. With no start at all, everything is infinite.
> - **A way slips between two barrier cells that touch only at a corner.** `regions` parts the ground there, and a way does not. For 5.2: mark the cells of a wall so that they meet side by side. `cells_along` does not promise that.
> - **The door to updating in place is open** (`ideas/walking-kept-up-to-date.md`): `Ways` is two plain maps, the distance and the cell before, and an update can make another from them.
> - **Not made: sampling.** `some_map[ground.cells_at(places)]` does it. The old `fields.sample` reads between the points of a coarse grid, for land value only. If 4.5 keeps such a grid, `map_coordinates` belongs in this module.
> - **The count of traffic** had no task, though `Road.traffic` and the field `traffic` need it. It is now part of 3.2.
>
> **Held against the old calls** on the towns of `rivertown` 3 and `medina` 9 at their end, over their walking cost and their bare ground: distances, every way back (373 and 321), their count, 12 routes each, and the nearest street are equal to the last bit and the last cell. The maps of 9 grounds, before and after a sinking, are the same bytes as with the `ground.py` of 2.2.
>
> **Measured** at 220 by 300 cells, in ms, the bare calls in brackets: `ways_from` 29 (28); 373 ways counted 0.5 (27); one way back 0.04 (0.01) for 9 cells and 0.07 (0.19) for 175; a short `route` 2.6 (2.4); `nearest_marked` 2.8 (2.7).

> **Handover, 2.4.** Made: `townkit/ground/site.py` (`Site`, `Land`, `WayIn`, `WaysByLand`, `MapSize`, `WATERWAY`), the feature `Bluff`, the map `Ground.wood`, and the first names in `townkit.author`. Tests are in `tests/ground/test_site.py`, on the two sites of `hand_made_sites.py`, which are written as a pack is. The hand-made town now stands on one of them.
>
> - **A `Site` is the same for every seed, a `Land` is what it makes for one.** `site.has(FLOW)` and `site.contract` need no ground. `site.make(seed, size)` gives the `Land` and checks it. The model calls `make`, never `make_ground`.
> - **`World` takes `land.ground`. Whoever sets a world up keeps the `Land`**, for the first tracks and for the saved file, which shows the first ground.
>
> | Of a site | Must it be given? | Who needs it |
> | --- | --- | --- |
> | `name`, `climate` | Yes | Refusals; the `if` of a culture (4.9); `meta.country` (3.11) |
> | `water_name` | If it has open water | `meta.water` (3.11), the records of the sea (5.6) |
> | `provides` | If it has features or ways by water | `has`, `check_contracts` (3.9) |
> | `make_ground(seed, size)`, `start(ground)` | Yes | `make` |
> | `ways_in(ground, start, seed)` | No: by land, found by `WaysByLand` | `make`. A coast adds those by water (5.6, 5.9) |
> | `by_land` | No: 4 ways, 420 m apart. The river needs `count=6` (2.5) | `ways_in` |
> | Of a land: `ground`, `start`, `ways_in` | | 3.6, 3.11 |
>
> | Old | New |
> | --- | --- |
> | `start` | `land.start`. It may lie in the water of a crossing, as the old ford does |
> | `bluff`, `promise` | A `Bluff`, a feature. The 1.2 it adds within 260 m is for 3.6 |
> | `clear` | **Not the site's**: how far from water people put a centre is a parameter of 3.6. Old: 22 by `away` on a river, some 33 m from the bank; 42 m on a coast, where `if site.has(SHORE)` can set it |
> | `ways` | `way.by`, and the capability `WATERWAY` for whatever needs trade by water (5.9) |
> | `destinations`, `sides` | `WaysByLand`. The sides are the regions that crossings join to the start |
> | `offing`, `places` | The coast's own `ways_in`, with `by="water"` (5.6) |
> | `weight`, the names, `lead` | The context and the culture (3.6, 3.11): see below |
> | `ways_in` (where a grid of streets may begin) | Worked out from the ends of a crossing's `line`, or from the start on a coast (6.2) |
> | `reach`, `drains` | The sea's process and landings (5.6, 5.9) |
> | The name of the water, `offers` | `water_name`, `provides` |
> | `wood` | `ground.wood`, given as it is. The old limits are for its readers: a track costs 0.5 more above 0.6 (3.6), trees stand above some 0.15 (3.11). It is 0 or less where ground was laid |
> | `ford_wait`, the shift of the river, `tilt`, the layers | `Crossing.wait`, and parameters of the river (2.5) |
>
> - **For 3.6, from the start to the first centre.** Tracks run between the ways in by land. What comes by water comes ashore at the start and goes on by land. The first centre is the best dry place on a track within 260 m of the start. `make` does not promise that there is one, so 3.6 must still be able to say no. An island may have no way in by land, and then no track.
> - **For 3.5 and 3.11, who comes.** A route takes the way in that lies furthest its way, as `roads.lead` does. The others are places nearby, with a name from the culture and a weight from the context (old: 0.5 to 1.6 by road, 1.2 to 2.4 by sea).
> - **Processes and fields are not here, and nothing stands in for them.** 3.5 adds a method to `Site` that makes the processes anew for each run, since they have a state. 3.1 adds the fields that only this land has.
> - **Chance before there is a world:** `site.rng(seed, "hills")`. It goes by the class of the site, so two sites of one class have the same valley for one seed, as the river and the dry valley do today. It starts anew each time it is asked. **For 2.5:** `make_ground` is handed the bare seed, so `np.random.default_rng([seed, 1])` works as it is.
> - **What a site may import:** numpy and shapely, besides the vocabulary, for a ground is given in these. scipy and scikit-image stay behind `raster.py`; 5.6 adds the helpers it needs to `townkit.author`. Cultures, traditions and contexts may no longer import a site, or they could get numpy by way of one.
> - **The land rows of the saved file are for 3.11**, where the first town is saved. General code can work out from `land.ground` the `grid`, the `contour`s, the `river` (the outline of the water, where there is a `Flow`), `meta.rock` (the names of the layers) and `meta.flow` (from the line of each `Flow`). The site gives `water_name` and `climate`. `trees` and `field` need `ground.wood` and the town, for people clear the one and lay out the other. That is the port of `export.countryside`, which had no task. `depth` is for 5.6.
> - **`provides` is held to the ground both ways.** So a feature that only some seeds have cannot be said, and is refused. If an oasis has a wadi on some maps only, settle it in 5b.1.
> - **For 5b.2:** a class of feature needs `dataclass`, which a pack may not import yet.
> - In the kernel, `params.py` now lets a subclass set a `ClassVar` without writing its type.
>
> **Refused:** no start, or one off the map or in open water; no way in; one that is more than 20 m inside the map, by land in water, or by water on ground; a promise that is not kept, and a feature that was not promised; open water without a name; a ground of another size.
>
> **Held against `roads.destinations`** on the old maps with the same draws, seeds 1 to 5. `harbour`: the same places. `rivertown`: the same six where both begin on the same bank (seeds 4 and 5). On the others the larger bank now comes first, and the places differ.
>
> **Not caught:** a way in by land from which one cannot get to the start; two ways in at one place; a draw that does not come from the seed; a start with no dry ground near it.

> **Handover, 2.5.** Made: `packs/sites/river.py`, the first real pack, with tests in `tests/packs/`. For it, `noise`, `slope_of` and `cells_at` in `townkit/ground/` and in `townkit.author`, and `float | None` as the type of a parameter.
>
> - **One class, two valleys.** `RiverValley` is put together from parts: `Meanders` (the river), `Hills` (with the bluff), `Rock`, `Cover` (wood and roughness), `Ford`. Each part is a class of `Parameters` with its numbers and the one thing it makes. `green_valley()` and `dry_valley()` differ in name, climate and rock. The parts live in the pack: a second site shows what is common.
> - **The old options** are `river_shift` and `rock_rises_towards`, on the site: `green_valley(river_shift=170, rock_rises_towards=90)`.
> - **All numbers are marked as guesses.** `ideas/` has no source for any.
> - **A parameter may now be left open**: `float | None = param(None, ...)`. Before this, such a number slipped past the rule that every number is declared.
> - **The slope is needed before there is a ground**, for the wood and the ford, and the ford is one of the features the ground is made with. So `slope_of(elevation, water_level, cell, going)` and `cells_at(places, shape, cell)` work on bare maps, and `Ground` uses the same two.
> - **`noise(rng, shape, cell, widths=, strengths=)`** is for the coast and the oasis too.
>
> **Held against `rivertown.land`**, by `tests/packs/test_river_as_before.py`: 3 lands in the quick set, 96 with `--full` (`rivertown` and `medina`, seeds 1 to 8, plain and with five settings of the two options). Equal to the last bit: height, water, flood land, rock, wood, roughness, slope, cost with the ford, hauls, the outline of the water, the place, way over, width and wait of the ford, the line of the river and its direction, the start, the bluff. The outline of `crossing` is held to 1e-9 m. **Not equal: the ways in**, by the new rule of 2.4. **The file goes in phase 9.**
>
> **What the old land does wrong, and is kept to be equal:**
>
> - The width at a cell is taken from the wrong point of the river, for the points are not evenly spaced. In 48 lands it is off by 2 to 8.4 m, so a bank of the cells lies up to 4.2 m from that of the outline. Up to 16 cells inside the outline are not marked as water. To mend it, find the point by its distance along the line, in `distance_and_width`.
> - A rule that kept the land from being too low (1.6 m, and 1 m more for each 120 m from the river) changed no cell in any of the lands. It could only matter some 1,190 m from the river. It is left out.
> - The hills are drawn cell by cell, so another size of map or cell gives other hills for the same seed. The river stays the same in shape.
>
> **Measured**, median of 8 seeds, in seconds: `make` 1.05 for the green valley and 0.91 for the dry one. The old land took 1.87 and 1.56, with hauls and the way along the river in it. The new one works these out when first asked, 0.26 and 0.57 more, which comes to the same. Most of `make` is the distance to the river, 0.86.
>
> **What the model may use of a land**, looked through once more: 70 names of the land are used in `rivertown/` outside `land.py`. The tables of 2.1, 2.2 and 2.4 have a home or a task for all but these: `Gained` and `Lost` are `GroundChange`; `KINDS`, `LANDS` and `offered` are the import of a site and its `provides`; `silt`, `STEP` and `weak_shore` are the sea's process (5.6); `Access` is for 5.9. Nothing is missing. To come are the processes (3.5) and the fields of a site (3.1).
>
> **For later:** 4.9 finds the land of the dry valley made; its earthquake is for 5.4. Drop the three old streams for `self.rng(seed, ...)` in phase 9.
>
> **Not caught:** a river that is moved so far that it leaves the map is refused only by what fails first, such as the ford. A pair of numbers, least and most, given the wrong way round.

**2.1.** Two sides of a river become **regions**: connected pieces of dry ground, numbered. "The same side" is "the same region", which a coast, an island and an oasis all have an answer to.

**2.5.** The land draws from streams 1, 2 and 11 only, and they are kept for this port. So the new land can be held against the old one exactly.

*Done when* for seeds 1 to 8, with and without `--river` and `--tilt`, the height, water, flood and rock of the new river site equal those of `rivertown.land.River`, cell for cell; and the base class of a site lists every attribute and question the model may use.

> **Handover, phase 2.** All of the above holds: see `tests/packs/`. Pictures of four lands, and the script that draws them, are in `planning/reviews/phase-2/`. No town grows yet, so there is no batch report.
>
> What phase 3 should know:
>
> - **To set up a world:** `land = green_valley().make(seed, MapSize(width=1500, height=1100, cell=5))`, then `World(land.ground, clock, seed)`. Keep `land`: the first tracks need its `start` and `ways_in` (3.6), and the saved file shows its first ground (3.11).
> - **Ask the ground with its class**, `ask.ground(Ground)`. A view that reads it says `ground=True`. The features are found by class: `ground.features_of(Crossing)`.
> - **A town will not start where the old one did.** The land is the same, but the ways in differ on most seeds, and so will the tracks and the first centre. Compare villages in kind, not place by place.
> - **How far the first centre keeps from water** is a parameter of 3.6, some 33 m from the bank on a river. What a bluff adds, 1.2 within 260 m, is there too.
> - **The wait at a ford is not in `ground.cost`.** The walking view adds it (3.2).
> - **Two things a site still lacks**, each a method on `Site`: its processes (3.5) and its own fields (3.1).
> - **Tests are quick on a coarse map**: cells of 20 m make a valley in a tenth of the time.

---

### Phase 3: the model, and a hamlet

The first phase in which something grows. It is also the trial of the design: if actors, wants and projects do not fit here, the design is changed here, and `docs/redesign/` with it.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 3.1 | Fields: a function of places, registered with what it requires; `score`; emitted fields. **A map laid over the town is worked out once in a turn, unless it says otherwise** (row 377). A field says so if it must see what others did this turn, such as who lives next door. What ground is free is no overlay, and is always asked as it is now | S | 2 |
| 3.2 | Centres and the walking view: cost of walking, distance to each kind of centre, distance to the nearest street, and the traffic on streets, counted along the ways back. **It does not depend on plots, and is worked out at most once in a turn** (R1.c, row 376): a street made this turn shortens walks from the next one. Measure it on a real town. If it must follow changes within a turn, it can be updated in place: `ideas/walking-kept-up-to-date.md` | M | 1.5, 2.3 |
| 3.3 | Actors and wants: households as a cohort, bodies, travellers; a want with its urgency, its source (the town, the times, given) and its project | M | 1 |
| 3.4 | Projects: the contract (`options` as a table, `carry_out` in a transaction); the reason taken from the field that did most for the winner; a duration, and the works of a project that takes longer than a turn | L | 3.1, 3.3 |
| 3.5 | Processes and the times: the contracts, and the turn that runs conditions, processes, shocks, wants, wear. Each want draws the years until somebody gets round to it (R3.a, row 381) | M | 3.3 |
| 3.6 | `wear_road`: travellers wear tracks between the places outside (port of `roads.py`); the first centre (port of `find_heart`) | M | 3.2, 3.4 |
| 3.7 | `take_plot` and `build_house`, with the plot form `strips` (port of `make_slots`, `claim`, `Strips`) | L | 3.4 |
| 3.8 | The process `wear`: houses age and fall in; their holders want a house again | S | 3.5, 3.7 |
| 3.9 | The vocabulary, first cut (`townkit.author`), and `check` with errors that name the line of the pack | M | 3.3, 1.8 |
| 3.10 | `try`, `look` and `explain` | M | 3.9 |
| 3.11 | A first culture, context and scenario: north-west Europe with households only, on the river. The land rows of the saved file, with the port of `export.countryside` (2.4) | M | 3.7, 3.9 |

> **Handover, 3.1.** Made: `townkit/ground/field.py` (`Field`, `Places`, `Sight`, `fading`), `townkit/model/fields.py` (`Fields`, `Weights`, `Emits`, `Emitter`, `Emitted`), `townkit/model/outlook.py` (`Outlook`, `Scores`), `townkit/common/fields.py` (six fields), `Site.own_fields`, `Plot.is_lived_on`. Tests are in `tests/model/`, `tests/common/test_fields.py` and `tests/ground/test_field.py`. The kernel was not opened.
>
> - **A field is a class of `Parameters`** with a name, a meaning, two short texts for its least and its most, `runs` (from where to where, as a rule), and `at(sight, places)`, which gives a number for each place. The `Sight` has the ground and the views that the field names in `reads`, and refuses others. A map is read with `some_map[ground.cells_at(places.middles)]`; a function of points uses the points. So one contract serves both.
> - **The contract is in `ground/`, not in `model/`**, because `Site.own_fields()` gives fields, and the ground may not import the model. 3.5 meets the same with processes.
> - **`Places` has `middles` and `fronts`.** 3.2 adds the street in front, for fields that read a street.
>
> **Once in a turn (row 377).** The turn takes an `Outlook(world, fields)` after nature and the times, and before anybody chooses. It asks every view that its fields read, there and then, and holds the answers. An answer of a view cannot be changed, so holding it is all that is needed.
>
> | Considered | Why not |
> | --- | --- |
> | Frozen when first asked | What people see depends on who asked first. One more actor would change the choices of all. If the first question comes inside an act that is then given up, half an act is held for the turn |
> | Frozen by `world.advance()` | Too early: nature and shocks come after it in the same turn, and people respond to those |
> | Frozen at the start, worked out when first asked | It needs a second store in the kernel that remembers how everything was. It saves only views that no one asks for, and `fields.used_by(needs, ...)` leaves those out |
>
> - **Inside an act** a field that is held gives the same as before it, also when it is asked for the first time there. A field with `live = True` sees what the act has done so far. If the act is undone, both are as they were. `neighbours` and `density` are live: else all who come in one turn would crowd into one good spot, and not see it fill. Whoever scores options once for many must read these two again after each claim.
> - **Refused:** an outlook taken while an act is open; one used in a later turn; a held view that answers with records or people, since these change during the turn.
> - **For 3.5:** one line in the turn, `outlook = Outlook(world, fields)`, just before the wants. A table of fields for each people makes an outlook for each; views they share are worked out once. If a shock reads a field (exposure, 5.5), it needs an outlook of its own.
> - **For 3.2 and 4.1:** a project that reads the walking map itself, and not through a field, must read the held one. `ask.view` gives the present one. Let `Outlook` take a list of further views and give their answers.
>
> **Scores.** `outlook.score(weights, places)` gives `Scores`: `values`, `shares` (weight times value), `total` (their sum) and `leads`.
>
> - **A lead is the share of an option less the mean share of all options that were weighed.** The reason is taken from the strongest lead (`scores.leading(option)`), not from the largest share. A field that is good everywhere has a large share in every score, and is not why this place won. With a weight below 0 no share is ever above 0, so "away from the smell" could never be a reason; its lead is above 0 where there is less smell than elsewhere. A field that is equally bad everywhere leads nowhere. The leads of an option add up to its score less the mean score.
> - **For R3.a:** a lead says "better than most here", and not "good". Where all places are far from the market, the nearest leads by it, and "Close to the market" would be false. Either sentences are worded as comparisons, or 3.4 also looks at the value. Where two leads are close, `leading` gives both with their size, and does not decide. With one option there is no lead, and so no reason from a field.
> - **For 3.3 and 4.5:** the values do not depend on the weights. A cohort can read the fields once, and weigh them with `values @ weights` for each member.
>
> **Names and capabilities.** `Weights("the craft 'tanner'", {...})` takes off the marks of `guess` and `source`, which a plain table did not (1.7), and keeps them in `marks` for `describe`. `fields.contracts(weights)` looks each name up and gives what `check_contracts` wants:
>
> ```
> the craft 'tanner': the field 'flow.bellow' is not known. Did you mean 'flow.below'? Known: density, flood, flow.below, ...
> the field 'flow.below', for the craft 'tanner' needs 'feature.flow' (water that runs one way), which no part here provides.
> ```
>
> A pack sets the numbers of a field with `fields.changed(Steepness(free=0.1))`. A second field of one name is refused.
>
> **Emitted fields** are as before: `strength * exp(-distance / reach)`, added up. An `Emitter` names a kind of record and which of them count. Nothing runs along the flow: no task needs it, for tanners go below the town by `flow.below`. 4.2 and 4.3 make the emitters of crafts and compounds.
>
> **For 3.2, `near.<centre>`:** a class with the centre as an attribute, whose `name`, `requires` and `reads` follow from it. `flow.below` is made this way: `FlowBelow(centre=...)` takes the view that says where the centre is, or None. 3.2 gives that view to `fields_of_every_town(centre)`.
>
> **Held against `rivertown/fields.py`** on the towns `rivertown` 3 and `medina` 2 at their end, at 500 free places and at every point of the old 20 m grid:
>
> | Field | Largest difference | Why |
> | --- | --- | --- |
> | `steepness`, `flow.below` (old: `downstream`) | 0, and 5e-15 | |
> | `flood` | 0 on the grid; 1 at 12 of 1,000 places | The old one looked a tenth of the way into the plot, and not at the front, as its own text said |
> | `water` | 0.02 to 0.09; 0.002 on average | Distance to the cells of water, not to a middle line (2.1) |
> | `neighbours`, `density` | 1 neighbour and 0.02, at 1 and 5 of 500 places in `rivertown`; none in `medina` | The middle of a plot is that of its shape, also after it was cut or split |
> | Emitted | 0.026, `medina` 1e-15 | The same |
>
> **Fields still to come, with the old formula.** `walk` is the walking distance in metres from the heart to the front.
>
> | Field | Old formula | Task |
> | --- | --- | --- |
> | `nearness`, `centrality`, `distance` | `exp(-walk / (80 + 6 * sqrt(households)))`, `exp(-walk / 260)`, `walk / 4800` | 3.2 |
> | `traffic` | `log(1 + flow)` of the street in front, whose flow is 1 if it is not known; 0 for a place with no street yet | 3.2 |
> | `taste` | A random share, fixed for each place. Whoever marks out the place draws it, so it is one more column of `Places` | 3.7 |
> | `privacy` | `(1 - exp(-metres to an open street / 15)) * exp(-flow / 8)`; 0 where nobody makes dead ends | 4.8 |
> | `land_value` | Weighed fields on the 20 m grid, fading beyond 40 m from a street (`/ 60`), smoothed, less the mean at homes, over their spread, cut at 2 | 4.5 |
> | `ring_street`, `inside_wall`, `outside_wall` | 1 or 0 | 5.2 |
> | `landing`, `exposed` | `exp(-metres / 90)`; `exp(-to water / 60) * clip((4.5 - height) / 3, 0, 1)`. The coast's `own_fields` | 5.6 |
> | `ruins`, `old_street`, `old_wall` | `min(1, stock / 250) * exp(-metres / 60)`, added up to 1; 1 or 0; the share that stands | 6.4 |
>
> For land value a view can call `field.at(Sight(field, ground, ask), places)` with its own `ask`, if it depends on the views of those fields.
>
> **Maps (row 99).** `outlook.map_of(name, every=4)` gives the field as an array, for `look` (3.10) too. For the viewer, 3.11 writes a row `kind: "map"` with `field`, `title`, `low`, `high` and `at`, a list of year and text. The text has one sign for each point, 0 to z over `runs`. `mapgrid` in `meta` says where the points are: `rivertown/fields.py` (`chart`) and `export.py` have both. A field that reads the front finds the middle of the cell there; 3.2 must give the nearest street.
>
> **Measured**, in ms, old in brackets: 500 places by 8 fields 2.8 (6.8) in `rivertown`, and by 7 fields 4.3 (8.8) in `medina`. An outlook of all six and the smells 1.5 after a change to plots, 0.03 without. A claim and `neighbours` asked again at 500 places 1.1 to 1.6. `map_of` density 5 to 7 at every fourth cell, 80 to 120 at every cell.
>
> **Not caught:** nature that moves after the outlook was taken; a record inside a frozenset or a mapping in a held answer; a `live` field that did not need to be; numbers outside `runs`. A culture's own field cannot import numpy, though it can use the arrays it is handed; see at 4.8 whether that is enough.

> **Handover, 3.2.** Made: `townkit/common/centres.py` (`CentreKind`, the kinds `HEART`, `TRADE`, `FAITH`, `POWER`, `WATER`), `townkit/common/walking.py` (`Walking`, `Streets`, `Traffic`, `centres_of`), the record `Heart`, the fields `near.<centre>`, `walk.<centre>` and `traffic`, `Places.facing`, `Outlook(..., also=)` with `outlook.view`. The kernel was opened in one place: a view can be an **overlay**. Tests are in `tests/common/test_walking.py`, and beside those of 3.1.
>
> **Centres.**
>
> - **A kind of centre is a capability.** `TRADE = CentreKind("centre.trade", "a place to trade")`. The one constant is what a project `provides`, what the field `near.trade` requires, and what the thing says it is: `tx.add(Market, ..., centre_of=(TRADE,))`. `Compound`, `Landmark` and `Heart` have `centre_of`. It is working data, and not in the file. For a gate or a quay, give the kind `centre_of` and add it to `CAN_BE_CENTRES`.
> - **These are in `common/`, not in `model/`**, for they read the kinds. The layout above is changed.
> - **The heart is a kind of its own.** It is a record, a point on a street, there before any market, and 3.6 makes the first. Traffic goes to it, and `flow.below` is measured from it. It does not stand in for a kind of which there is none: without a market, `near.trade` is 0 everywhere, and nobody is told that he lives close to one. So a household that wants to be central weighs `near.heart`, as today, and `near.trade` is for whoever needs the market itself. Whether the heart should stay special is a question for R3.a.
> - **For 3.6 and 5.8:** when it moves, `tx.replace([old], Heart, geom=...)`. `ask.ever(Heart)` then gives `heart` and `heart_was` of the saved file. That there is only one is not checked.
>
> **Walks.** The unit is a metre along a street. Off the streets a metre costs `4 + 5 * ground.cost`, so 9 on level ground, as before. The water of a crossing costs `wait / width` more, on a street or not.
>
> | Ask the outlook for | It gives |
> | --- | --- |
> | `ON_FOOT.ways_to(TRADE)` | `Ways` from the nearest centre of that kind; a walk ends at the edge of a yard or a market |
> | `streets` | Maps: the id of the street in each cell, metres to the nearest, and which cell that is |
> | `ON_FOOT.cost` | What a metre costs on foot |
> | `ON_FOOT.traffic` | `flow` of each street by its id, and `walkers`, how many households pass through each cell |
>
> **For 5.1 and 5.2, `Walking.cost` is the one place.** `Bridge`, `Wall` and `Gate` are kinds in `kinds.py`, as `Road` is, so there is nothing to register: name them in `depends` and add the lines. A crossing that a bridge meets costs no wait. A wall costs 4000 after the streets are laid, but for its gates; the old one let every street through, gate or not. What only one culture builds in the way cannot be added from its pack yet. No task needs it.
>
> **Once in a turn.** These are overlays: `@view(..., overlay=True)`. **`ask.view` refuses an overlay**, and says to ask whoever holds it. So a project cannot work a walk anew by mistake, in an act or out of one, nor can a live field. `now=True` is for whoever means it. What reads an overlay is one too. A project that reads a map itself names it in `also`; `outlook.view` refuses one that was not named, even if some field reads it, or the project would run in one culture and fail in the next. **For 3.4:** a project needs a `reads`, as a field has, from which the turn makes `also`.
>
> **Traffic is a view, not `Road.flow`.** Working data counts as a change, so setting it would make every view of streets old in each turn. `Road.flow` and `Road.cells` are gone: the cells follow from the line, by `ground.cells_along`. `Road.traffic` stays, the counts of some years for the saved file. Whoever writes one (3.6, 3.11), or widens a street, makes walks old for the next turn, which costs one sweep.
>
> - Each home sends one household to the heart. A street has 0.22 for each at its middle value along it, and `through` on top. **For 3.6:** `through` is taken as it is. The conditions of trade and the weights of routes multiply it there.
> - **For 4.6 and 5.2, whether anybody uses a street:** `walkers[ground.cells_along(line)].max() > 0`. `flow` is a middle value, and may be 0 where a few houses use one end.
>
> **Fields. Two in place of three.** `nearness` and `centrality` are both a fading of one walk: they put all places in the same order, and differ in the curve only. So there is `near.<centre>`, with `reach` and `growth` as parameters. `centrality` is `Near(centre=HEART, name="...", reach=260, growth=0)`, if 4.5 wants it. `distance` is `walk.<centre>`. It is needed, for far out `near` is all but 0 at every place and only it still says which is further. A pack that has its own kind of centre gives it to `fields_of_every_town(centres=...)`. Unused ones cost nothing after `fields.used_by`.
>
> - **`Places.facing`, the id of the street in front.** For `traffic` the nearest street will not do. It is another one at 20 of 342 free places (28 of 486, 28 of 452), mostly at corners, and then a back lane can get the traffic of the high street. A street that was made this turn is not on the held map at all, and counts as one with a traffic of 1, as before. Without `facing`, as for a map, the nearest is taken. The word street is not allowed in `ground/`, hence the name. 4.8, 5.2 and 6.4 need it too.
> - Refused before a town is grown: `the field 'near.trade', for the household needs 'centre.trade' (a place to trade), which no part here provides. The nearest by name is 'centre.heart' (the middle of the town).`
>
> **What leaving out the plots does**, on finished old towns. The old map made 25 more of each cell under a plot or a yard:
>
> | | `rivertown` 3 | `medina` 9 | `medina` 2 |
> | --- | --- | --- | --- |
> | Homes, streets | 373, 90 | 321, 94 | 499, 147 |
> | Homes whose walk changes; by how much, on average over all | 56%; 35 m less | 32%; 16 m less | 34%; 17 m less |
> | Free places whose walk changes; on average, at most | 16%; 12 m, 213 m | 19%; 10 m, 164 m | 23%; 12 m, 212 m |
> | Order of the free places by walk, old against new (1 is the same) | 0.994 | 0.984 | 0.979 |
> | Cells of the ways home that are streets, with and without | 98.5%, 98.5% | 99.0%, 99.0% | 99.3%, 99.3% |
> | Most that the walkers on any street change | 1 | 0 | 0 |
>
> So streets carry the ways as before: a metre beside one costs nine times as much. Most of the change at homes is no walk at all. The front of a plot may lie in a cell of the street or in one of the plot, and the old map charged the second half a cell of plot, some 60 m. The real change is at places behind the houses, which are now reached straight through the yards.
>
> **Held against the old `survey`** without plots, yards and wall, with the streets, homes and heart of these towns as records:
>
> | | `rivertown` 3 | `medina` 9 | `medina` 2 |
> | --- | --- | --- | --- |
> | Cells of streets that differ | 1 of 1,823 | 150 of 1,333 | 162 of 1,892 |
> | Walks at homes, 1 in so many off by more than 10 m | None | 1 in 19 (59 m at most) | 1 in 31 (47 m) |
> | `near.heart`: largest difference, mean | 0.007, 0.0000 | 0.14, 0.004 | 0.13, 0.002 |
> | `walk.heart`: the same, in hours | 0.011, 0.0000 | 0.014, 0.0006 | 0.013, 0.0004 |
> | `flow.below` | 0 | 0 | 0 |
> | `traffic` at places on streets that stand | 0.07, 0.004 | 0.74, 0.028 | 1.09, 0.017 |
>
> - **All of it comes from the cells of streets.** The old one looked at a line every 3 m, and the new one every 0.6 of a cell. In cells of 4 m the old one missed cells at corners, and the new one finds them. In cells of 5 m both are the same.
> - The flow of four streets is off by more than 2, the worst by 29. They are busy along half their length and quiet along the other, and a middle value falls on the one side or the other. The old one had this too.
> - Taken as if no bridge stood, `medina` 2 is up to 100 m less across the river. The old one charged the wait on every cell of a street that is marked as water, and two of those lie on the bank. The new one charges it at the crossing only.
> - With plots, yards and wall in the old one, `near.heart` differs by 0.27 at most and 0.02 on average.
>
> **Measured**, in ms, old in brackets: `streets` 6 to 8, `cost` 1, `ways_to` 24 to 31, `traffic` 6 to 9. A whole outlook of eight fields for a household takes 35 to 42 in a turn after streets changed (survey and traffic together: 49 to 70), 6 to 9 if only plots did, and 0.02 if nothing did. At 160 turns that is 7 s a town at most. Each further kind of centre that somebody weighs costs 25 to 30 more in a turn after streets changed.
>
> **Updating in place is not called for.** A street is made in many turns, and that is where it gains little (`ideas/walking-kept-up-to-date.md`). Plots, where it gains much, do not count.
>
> **For 3.7 and 4.1, a lane that was cut this turn** is still a field on the held map. So the places on it seem far, at 9 a metre to the next street, and few will take them before the next turn. The old town looked again after each lane. If towns grow too slowly by this, measure it there first. A project that cuts several lanes in one turn must see the first when it plans the second: `ask.view(streets, now=True)` costs 7 ms.
>
> **Not caught:** a landmark that is made without `centre_of` is no centre, and nobody is told, also if its project promises one; two hearts; two `Walking` with other numbers in one table of fields; a pass through hills whose crossing has a wait, for the wait is on water only.

> **Handover, 3.3.** Made: `townkit/model/causes.py` (`Eyes`, `Cause`, `Condition`, `above`, `at_least`, `none_stands`), `townkit/model/actors.py` (`Aim`, `Given`, `Body`, `Travellers`, `ActorSorts`, `Actor`, `bring_in`, `join`, `members_of`), `townkit/model/wants.py` (`Want`, `gather`) and `townkit/common/households.py` (`Households`, `Craft`, `Household`, `come`, `move_in`, `move_out`, `leave`, `homes_agree`). Tests are in `tests/model/`: `test_actors.py`, `test_wants.py`, `test_households.py`. The kernel was not opened.
>
> **Actors.** What a pack writes is a *sort* of actor. An `Actor` is one of that sort in the town, with a start and an end. So there may be two parishes, or no ruler yet.
>
> | Sort | Knows of itself | Who needs it |
> | --- | --- | --- |
> | All | Name, title (the maker on a record), aims, and the years drawn for dates that are given | 3.4, 5.1 |
> | `Households` | How a home is come by, for each craft and for the rest; how rare the rich are | 3.7, 4.2 |
> | `Body` | Its seat; its members are those who joined | Seat: 4.3, 5.1. Members: 4.3, 8.4 |
> | `Travellers` | Nothing more, and may have neither seat nor members | 3.6 |
> | A `Household` | Means, craft, home, and what it belongs to | 3.7, 4.2, 4.5, 6.1 |
>
> - **Each household is a `Group` of its own**, and not a line in arrays on the cohort. The cohort still acts for all: one want for those without a craft, and one for each craft, so places are scored once for many. But nothing of a single household is hidden, and undoing, chance, history and leaving all come from the kernel as it is. The marks on a `Group` that R1.c asked for are not needed.
> - **No act for a change of number.** All who come in a turn come in one act. The act that takes a plot also sets the home. `history.of(household.id)` is its life: it came, it was housed, it left.
> - **Where somebody lives is on the household only** (`home`, the id of a plot). `home_of` gives the plot if that still stands. So a plot that ends, for whatever cause, leaves people who want a home, and has nobody to tell. If only the house falls, the plot is still theirs; wanting a house again is another aim (3.8).
> - **`Plot.empty` and `Plot.trade` stay**, for the saved file and for the maps of 3.1 and 3.2. They say whether, and not who. `move_in`, `move_out` and `leave` write them in the same act. `homes_agree` is a check for a debug run. **For 3.7:** give it to every `World` in a test. It refuses a plot that nobody moved into.
> - **For 4.6, joining plots:** whoever joins two moves the household into the new one with `move_in`. If that is forgotten it wants a home. **For 3.7 and 4.6:** the gaps of a house (`Building.empty`) are not written yet.
> - **Names for chance.** `household tanner 1200.2` is the second tanner of 1200. One more tanner, or one more without a craft, moves no draw of the others. An heir (4.5) should be named after whom he follows, with a plain `tx.add(Household, name=...)`.
> - **Who belongs to whom** is on the member (`belongs_to`). When a body is dissolved nothing is cleaned up: only what stands counts.
> - The source of an act is `actor.source`, with the title of the sort. A craft is no actor: a tannery is made by `household`, as today.
>
> **Wants.** An `Aim` is what a pack writes: name, project, cause (`when`), patience, and maybe a date. While the cause holds it gives rise to a `Want`: actor, aim, urgency, members and `count`.
>
> - **A want is not kept.** `gather(eyes)` makes them anew each turn from what is so. A want is gone when its cause is, and nobody drops it. Before each is answered, `want.as_it_is(eyes)` asks again, with the urgency of the start of the turn.
> - **Urgency is one over the years they would still wait**: 0 is no want, 0.1 can wait ten years, 1 one year, 2 half a year. It is the size of the lack over the `patience` of the aim. A lack of 1 is just enough to be a want; a threat twice the limit is a lack of 2. A pack's author asks of each want alone how long these people would go on without it, and never what comes before what. Whether that is kept to, no code can check.
> - **Ties:** the want for fewer goes first, then by name. So tanners choose before the many, as today, without a number that says so. The order in a pack never counts. Who is richest choosing first is within one want, and for the project.
> - **Causes** are objects that print. `above("threat", 0.5) & none_stands(Wall)` calls as loudly as the weaker of the two. `at_least(households, 90)` takes a view, so a misspelt measure is found by pyright.
> - **A date that is given** (`Given`) says from when, and why it is given. The cause is still required, and says until when. Odds, a latest year and a chance for each turn are for 5.1.
> - **Going on with a works needs nothing of its own** (row 374). As long as no wall stands and the threat lasts, the ruler wants a wall, and the project finds its works. If the threat falls, the want is gone and the works stands still. **For 3.4:** a half-built thing must not count as the thing, and what is left to pay has to reach the urgency or the score.
> - **What people are handed** is `Eyes`: `ask`, the outlook, and the conditions of the times. Not the world, so a cause cannot act, draw, or see how the run ends.
>
> **Refused:** a craft, an actor or a condition that is not known, with the nearest name; a project given as a text; two aims, crafts or sorts of one name; a second actor of a name that is there. `ActorSorts.check_conditions` finds a condition the times do not have before a town is grown. **For 3.5 and 3.9:** nothing calls it yet.
>
> **Projects** (`Project` in `actors.py`) have only a name so far. **For 3.4:** fill that protocol. `Want.members` has the type `Group`, for the model does not know households, so `take_plot` must narrow it.
>
> **For R3.a:**
>
> 1. **The order says who goes first, and not how often.** All wants are answered every turn, so a church that can wait 30 years is tried for in the same turn as a roof. Today a chance in each turn sees to that. Urgency is a rate for one year, so the turn could take `1 - exp(-urgency * years)` as the chance that a want is acted on. Then one number gives both, and a ruler with three times the patience of the commune cuts one lane in four. Not built.
> 2. **Homes now come before great works.** Today events and compounds take their ground first in each turn, and homes what is left. By urgency it is the other way round. In one turn that is some twenty plots. Look at it in 3.7 and 4.3.
> 3. **Is it a hidden list?** Each number has a meaning by itself, and sizes move it. But the size of a lack is not on one scale by nature: a threat at twice its limit, and twice as many without a church, are both 2 because we say so.
> 4. A household that finds no home wants one for ever. When it gives up and leaves is for 3.7 or phase 7.
>
> **Measured**, for a cohort with ten crafts over 30 turns, for the whole run: with 1,000 households 50 ms to come, 45 ms to gather wants and ask again, 0.12 ms for each that takes a plot. With 4,000 (3,200 at once): 0.2 s, 0.15 s, and 0.26 ms each. The history has one act for each turn's newcomers and one for each plot taken or left.
>
> **Not caught:** a home that is set by hand, or a household ended with `tx.end`, outside a debug run; a cause that never ends, such as a wall wanted without `none_stands(Wall)`; working data that people should not know, such as `Building.life`, which `ask` shows; one large work at a time for a body, which is for 3.4.

> **Handover, 3.4.** Made: `townkit/model/projects.py` (`Project`, `Options`, `Column`, `Case`, `Chosen`), `townkit/model/pursue.py` (`pursue`, `Table`, `list_options`), `townkit/model/works.py` (`LongProject`, `Step`, `Part`, `Plan`, the record `Works`, `finished`, `works_that_keep`, `kept_ground_is_left_alone`), and on `ActorSorts` what all projects of a people need. Tests: `test_projects.py` and `test_works.py`; the patterns to copy are in `tests/model/toy_projects.py`. The material for R3.a is in `planning/reviews/r3a-actors/`. The kernel was not opened.
>
> **The contract.** A project writes `options(case)`, `years(option)`, `carry_out(tx, chosen)` and a sentence, `because`. All else has a default. `pursue(world, eyes, want)` does the rest.
>
> - **Fields and columns are weighed in one table.** A column (`own`) is a number that only the project knows, such as a price. It has a weight of its own, which a pack changes by naming it in `needs`. Both can be the reason. Chance in a choice is a column that `options` draws from `case.rng`.
> - **An option that gave up is closed for all in that turn**, and is tried again in the next. **For 3.7:** a lot that cannot be built on must be left out by the view that lists free lots, or it costs an act in every turn.
> - **After each act only live fields are read again.** Columns are not: what must follow others within a turn is a live field.
> - **`weights_for(who)`** may differ for each member, but names the same fields. **For 3.7 and 4.5:** the lean of rich and poor goes there. Give a field that only the lean uses the weight 0 in `needs`.
> - **For 4.3, a price that is costly to work out:** let `options` score the sites roughly with `case.outlook.score`, and give the best few with their price.
>
> **The reason** (changed after R3.c, see the note under 3.11) was at first the strongest lead, if it has a sentence in `because_of` and its number lies in the better half of what the field runs over (`good`, a parameter). Else it is `because`. No weaker field takes its place. Its key is `household.home.near.heart`: the sort, the aim, the field. 3.9 puts the name of the pack in front. **For 3.7:** `runs` now has a second use. A slope of 21% passes for level, so `Steepness.runs` needs a smaller range.
>
> **Works.**
>
> - A plain project that takes longer than a turn is refused when it is chosen. A `LongProject` that fits in a turn is one act, with all its steps.
> - A works is saved: title, ground, ids of its parts, `finished`. Who holds it, what is still planned and the years in hand are working data. A step that only puts in years leaves no act in the history.
> - **Ask `finished(ask, Wall)`, and not `ask.standing(Wall)`,** wherever the whole thing is meant. `none_stands` does. A measure in a pack must too, such as the number of households without a church.
> - **`works_that_keep(ask, shape)`** gives the works whose ground may not be built on. 3.7, 4.1, 4.3 and 5.1 must ask it. Give the check `kept_ground_is_left_alone` to the world in their tests.
> - `next_parts` should leave out what cannot be built as things are. `build` is not asked before all the years of a part have gone into it.
> - One crew for each builder: see `comes_first`. **For 7.4:** put what is left to pay in place of the years left.
>
> **For 3.5, the turn:** `respond` in `tests/model/stand_ins.py` is the part in which people act. If R3.a decides that urgency is also a chance, it goes there. It must not hold up a works that has been begun. **For 3.9:** `sorts.contracts(fields)` and `sorts.sentences()` are what `check` wants.
>
> **For 5.2, the wall:** a works has one outline, and a wall that the river cuts has two pieces of ground. `begin` checks the gates. Whether a stretch of an unfinished wall is in the way of a walk is open.
>
> **Changed on the way:** the view `homes` works out all middles at once, for it is asked again after each plot.
>
> **Measured** on a stand-in with 500 free places and eight fields: 1.6 ms a claim up to 510 homes, 4.5 ms on average up to 3,000. Reading `neighbours` and `density` again is most of it; without them 0.3 and 0.5 ms. If 3.7 finds it too slow, read them again only near the plot that was taken.
>
> **Not caught:** a project that builds on kept ground, outside a debug run; code that asks for what stands where it means what is finished; a crew that finishes one works loses the rest of its years in that turn; years in hand that stay when nothing can be built; a sentence that is false though its number is good.

> **Handover, 3.5.** Made: `townkit/ground/process.py`, `townkit/model/fabric.py`, `times.py` and `turn.py`, `townkit/common/consequences.py`; the toys in `tests/model/toy_times.py`. The contracts and the reasons are in `planning/reviews/r3b-turn/README.md`. Four questions there are open until the review is held.
>
> **For whoever writes a process, a shock or a site:**
>
> - `Site.processes` is an attribute, with descriptions. What a process remembers is made by `begin`, for each run. So 2.4's method that makes them anew is not needed.
> - `happens(rng, clock, each_year)` is how something comes by chance, whatever the length of the turn.
> - All that a process gives in a turn is asked for before any of it is carried out. A second move of the ground starts from `first.after`.
> - Water that weakens is a `GroundChange` with other features and an empty area.
> - A shock is handed only the conditions that it names in `conditions`, and may shift only those.
>
> **For whoever grows a town** (3.9, 3.11): make the world, bring in who is there, and give all to `Run`. It refuses conditions, fields and names that do not fit before the first turn. `run.times.conditions(year)` gives any year again, for the saved file. A route is written down and checked, and nothing uses it yet: **3.6** multiplies its weight by its condition. **3.11:** `arrivals` can be a `Course` with a curve, and a `Newcomers` in each turn, as in the toys.
>
> **What becomes of a town** (`InATown`) is one general rule by shape, tested by itself. A plot or a yard keeps its largest piece, if that is two thirds of its first ground. A line goes on in pieces. A house or a bridge falls whole, and a point is gone. Addresses follow. **Left open:** the conquest, which has no task yet; 5.4, how each material stands against each harm, and `Damage` and ruins; 5.6 to 5.8, streets joined again, a new heart, bridge or landing, and ground that people ask for; 3.8, that a household whose house fell wants another. A plot that lost its front keeps its frame.
>
> **Pursuing.** `go_on_with_works` is new, and works in every turn. `pursue` comes when the want has drawn its years. `respond` in the stand-ins is now for tests in which nobody waits.
>
> **The kernel was opened** in two places. Conditions are in the store: `world.set_conditions`, `ask.condition(name)`, and `conditions=` for a view, for R1.c had found that they had no place and that no view could know that they changed. And `tx.replace` takes its first two arguments by place only, since a street has an attribute called `old`. `Eyes` no longer holds the conditions.
>
> **Rule 3** of `test_structure.py` now follows sub-classes of sub-classes over all modules, holds `Shock` and `Course` too, and refuses an object that holds the world, such as `Eyes`.
>
> **Not caught:** a process that asks the clock when the run ends; a world that is reached through a global name; a process that is typed `Process[Ground]` and gives `Falls` by guessing ids. Two harms of one process in one turn draw from the same stream of each house, one after the other.

> **Handover, 3.6.** Made in `townkit/common/`: `comers.py` (who comes by which way in), `wear_road.py` (`Wayfarers`, `WearRoad`), `find_heart.py` (`FindHeart`), `road_net.py` (which roads join, and how a new one is joined on), `beginning.py` (`begin`). Old roads beside new ones: `planning/reviews/phase-3/roads.png`. `draw_roads.py --numbers 8` there gives the numbers.
>
> **To begin a town** (3.7, 3.9, 3.11): `run = Run(...)`, `begin(run, land)`, `run.to_the_end()`. One sort of the culture is `Wayfarers`, with sentences, and at least as many names for places nearby as the land has ways in. `begin` refuses a route that no way in can take, by name, before anything is made. It raises `NoTownError` if no road passes a dry place near the start.
>
> - **What was there before the town is set up openly, and not left to the draws.** Each want draws its years, so a house could come before the road. And all who act in a turn see the town as it was when it began. So `run.before_the_town(actor)` answers each want of the travellers once, and they look round again after each. That the heart comes after the roads follows from this: it is sought on them.
> - **For 3.7:** a road is some 110 m long, or shorter between two forks, and the heart lies anywhere along one. Travellers go round plots, buildings, yards, halls and walls, and by road through whatever a road leads through. If something is built over a road, they do not go round it: 3.7 must keep off roads.
> - **A road that something faces is not cut in two** when a track joins it later, so that addresses hold. The track ends beside its middle. `RoadNet` knows such joints. Whoever cuts a street copies `passing` too, as `the_same_along` does.
> - **For 3.11:** `one.place` and `one.begins` of each `Comers` are the `places` of the saved file. The keys of the reasons are `comers.came`, and `travellers.way` and `travellers.halt` with the name of the sort. The weights of today's contexts go into `Route`, and `nearby` of `Context` is what the rest weigh. By sea they weighed 1.2 to 2.4: that waits for a site with a sea.
> - **For 5.9, traffic:** `travellers_on(ask, road)` is what comes today, from who goes by there (`Road.passing`) and the times. `Road.through` is what came when it was last worn, for the file. The view `Walking.traffic` reads the first.
> - **For 4.1 and 4.11:** a road that is cut leaves its travellers without a way, so they wear another round the gap, by a crossing. If there is none they go on wanting it, at the cost of a search in each turn for each two places (some 10 ms). When more come than before, they may wear a second road. Left out: a road that nobody uses any more stays. A shorter way that opens later, such as a bridge, is not taken by those who have a way (4.10).
>
> **The contract was mended** in one place. An actor without members wanted one thing at a time, which holds for a crew, but travellers do not wait for one another. A `Lack` can now say how many `times` something is lacking. **The kernel was opened** in one: a view may name `EVERY_CONDITION`, for the condition of a route is a name in a context and cannot stand in the code of a view.
>
> **Tracks begin on the edge of the map**, and not 8 m inside it, where the ways in lie. `tests/rules.py` asks that a street comes nearer than 8 m, and the old roads met that only by how cells fall.
>
> **Measured:** 0.2 to 0.45 s for all first roads and the heart, on 55,000 to 66,000 cells. **Against the old roads**, eight seeds of each valley, with the same travellers: 93 to 100% of the new ones lie within 15 m of an old one, and the length is within 2%. Hearts are mostly under 15 m apart, twice more (33 and 55 m), where two places are nearly as good.
>
> **Not caught:** a bend may cut the bank by up to 4 m beside a ford. A track is as sharp as its cells where a smoothed one would touch water or a house. `few`, under which no track is worn, is a guess that no land has tried yet.

> **Handover, 3.7.** Made in `townkit/common/`: `plot_form.py` (`PlotForm`, `Lot`), `strips.py` (`Strips`), `take_plot.py` (`TakePlot`), `build_house.py` (`BuildHouse`, `HouseForm`, `FrontHouse`). Towns beside old ones: `homes.png` and `homes-close.png` in `planning/reviews/phase-3/`. `draw_homes.py --numbers` there gives speed and reasons.
>
> - **Plot and house come in one act.** Whoever takes a plot does so to live there. As two acts the plot would lie bare until the next turn, only because of our clock (row 384).
> - **For 3.8:** a house on one's own plot is also a want by itself, `house` or `house.tanner`, with the same `BuildHouse`. `Households` makes it from the project of the home, so no pack can forget it. A household whose house fell builds on its own plot, and nowhere else. `wear` only has to end the house. The new one names the old in `replaces`. `life` of a building is still to be set.
> - **Lots are a view.** `every_lot` follows the streets, `open_lots` leaves out water, streets, yards, halls and walls, and `free_lots` leaves out plots and kept ground. So what cannot be built on is never tried, and it is back when the ground is free. **For 4.1:** ask `ask.view(form.free_lots)` for the want "free places run short". All of a people must use one form object. A new lasting kind goes into `IN_THE_WAY` of `plot_form.py`.
> - **For 4.4, 4.6, 6.x:** `take_plot` knows no form by name. Courtyards write `lots_along`, `needs_open` and `outline`. A house form is handed the plot and its frame, so any goes with any plot form. Joining, splitting and filling are not in the contract yet, for nobody calls them.
> - **An option may be for one member only** (`Options(only_for=...)`). 4.4 to 4.6 need it too: a yard is filled by who lives there.
> - **`Building.empty` is written** by `move_in` and `move_out`, as that of the plot is, and `homes_agree` checks it. An empty house that is put to another use is replaced by another building with the same walls.
> - **For 3.11:** `tests/common/river_people.py` is a stand-in with today's numbers, and no pack. Its tanners come by a fixed share, which is for 4.2.
>
> **The kernel was opened** in one place: `ask.draws_of(thing, purpose)`, a stream that begins anew each time. A view may use it. Lots are drawn by their street, so one more lane, or one more tanner, moves no other lot. A street that is cut is replaced by new ones, and their lots are drawn anew.
>
> **Ranges for reasons,** set by six real towns: `steepness` to 0.05 (8.5% is still level), `walk.` to 0.15 hours (360 m is not far), `traffic` to 5 (busy from 11 passers, as the old rule was). With `walk.` up to 0.3, 720 m passed for not far.
>
> **A lane that was cut this turn** fills one or two years later than if it were seen at once. Three towns with four lanes grew no more slowly by it.
>
> **Who finds no home** goes on wanting one: 60 of 300 on green 1, without lanes. Four lanes gave all of them a home. For those who are left, the options are that they leave after some years, lodge with others, or settle for worse. Phase 7 decides.
>
> **Measured:** 300 homes in 1.7 s, over 30 or 100 turns; 1,000 homes among 2,500 lots in 6 and 10 s, with the maps and the walks. Some two thirds of that is to list the lots and to carry out each claim, by a profile of the last.
>
> **Not caught:** two form objects in one people, which would divide the streets in two ways; a plot form whose lots overlap each other; a house without a door or a way to its yard.

> **Handover, 3.8.** Made: `townkit/common/wear.py` (`Wear`, `Material`). It took the place of the toy of that name. A river town of 60 households over 300 years: `wear.png` in `planning/reviews/phase-3/`, by `draw_wear.py`, which prints the houses that fall in each turn.
>
> - **A material has two spans**: how old a house gets that is kept up (timber 45 to 130 years, as today), and how long it stands once it is left (10 to 60, today's `decay`). Both are guesses. Within a span any year is as likely as another. Both work at once, so an old house that is left goes sooner.
> - **`Building.life` is gone.** A life that was drawn is known beforehand, and `ask` showed it to people. Now nobody can know it. Nothing is lost for 4.4: a material gets its pull and its price beside `lasts`. In its place is `walls_since`, for walls that were put to another use, so that they do not grow young again. Ask `house.built_in` for the age of walls.
> - **A material that wear does not know** is refused by `begin`, from what the people build with. **For 3.9:** let a culture list its materials once, and make `Wear` from that list. **For 4.4:** `check_materials` reads `BuildHouse.material`, and must read all that a household may choose from.
> - **Everybody builds again**, in the same turn and on the same plot. Nobody leaves the place clear or moves elsewhere: there is nothing yet that would tell him to. **For 7.4:** the place for it is the cause `WithoutHouse` and the project `house`. Whoever gives up calls `move_out` or `leave`. **For 4.5 and 4.6:** the turn in which a house has fallen is when a plot can change hands, be split or be joined, as in the old `age()`.
> - **An empty plot stays** when its house has fallen, until somebody takes it. Today it goes back to open ground after some years: 4.6. A ruin is for 6.3.
>
> **Is there one wave?** A weak first one, for all 60 were built in 60 years: none fall until 1070, some 5 in each turn from 1120 to 1175, 2 in the 30 years after that, and then 3 or 4, with 0 to 8 in a single turn. In 1260 and in 1360 the houses are 45 years old on average, and the oldest 120.
>
> **Measured,** with 300 households, of whom 240 found a home: 22 ms for a turn with wear and 10 without. Wear itself takes 3, and most of the rest is the 13 or so houses that are built again.
>
> **Not caught:** a house stands until the turn in which it falls. So timber lasts 88 years on average with turns of 2 years, 90 with 5, and 98 with 20. The chance to fall by a date is the same for all. A material whose numbers are not set lasts as long as the defaults, which are a guess for no material in particular.

> **Handover, 3.9.** Made: `townkit/author/` (`culture.py`, `scenario.py`, `check.py` with `fit.py` and `imports.py`, `describe.py`, `commands.py`), `townkit/common/arrivals.py`, and the pattern `tests/author/hamlet.py`. How a pack is written, how it is changed, and who finds which mistake is in `docs/redesign/7-authoring-format.md`.
>
> - **The kernel was opened**, for constructors live there. `refusals.py`: the line a thing was made on (`spot_of`), and `refuse(error, spot)`, which raises, or inside `gathering()` writes down and goes on. Write a new check with `refuse` wherever the code can go on, and `check` finds it with all others. `params.py` now checks everything that is given to a class, not only its numbers.
> - **For 3.10:** a command is a function in `commands.py`. `begin_town(scenario, seed)` gives a run with roads and a heart; `to_the_end()` grows it. `put_together(scenario).words()` gives the sentence of any reason. `load(module_of(name))` in `check.py` finds a scenario by name.
> - **For 3.11:** the three packs are the parts of the hamlet, in files of their own. `Growth` and `Arrivals` are in the vocabulary, so no pack needs a class. The pattern should then be the real packs, and the introduction of `describe` name them.
> - **For 4.x:** a new project, field or class goes into `townkit.author.__all__` and `PARTS` of `describe.py`; a test asks for it. A project whose sentences have words in braces says so in `quotes`. **4.2:** when something names a craft, check it in `fit.py`. **4.4:** `check_materials` as said under 3.8. **4.8, 5.5:** `townkit.author.making`, see doc 7.
> - **A name is part of the chances.** The name of a culture, a context or a site stands before those of its parts, and so another name grows another town.
> - **pydantic was tried** (2.13) and turned down. It makes an object in 1 microsecond against our 15, and finds several faults in a call, as ours now does. But it takes 111 ms to import and 9 MB, names neither the nearest name nor the unit, and does not know a guess or a source. What it would save is `kernel/hints.py`, some 70 lines, and no town makes enough of these objects for the time to count.
>
> **Measured:** `check` takes 1.2 s, most of it imports and three coarse lands. Finding the line takes 1.2 microseconds for each object. `describe` is 3,500 words, some 4,900 tokens by its length.
>
> **Not caught:** a number that is allowed and makes no sense; a sentence that is not true; a cause that never holds; a route that finds no way in only on a seed after the third, which `begin` then refuses.

> **Handover, 3.10.** Made in `townkit/author/`: `trial.py` (`try`), `look.py`, `picture.py` (all drawing), `explain.py`, `growing.py` (what they share). Each has `--help`. The scripts in `planning/reviews/phase-3/` draw by `picture.py` now, so their pictures also show the crossing; those that are saved there are from before.
>
> - **What `explain` reads: it looks on while the town grows again.** Of each choice it keeps three lines of the table (taken, next best, average), under a megabyte for a town. Whole tables would be over a hundred in a large one, and to keep only the one that is asked for the town would have to be grown twice. Scores in the saved file would serve no reader.
> - **The model has one hook**, `Watcher` in `pursue.py`: `wanted(want)` and `tried(attempt)`. `Run` and `begin_town` take one, and without it nothing is told. A test holds that a town is the same with it. `Run.until(year)` stops early, and the town is then as a longer run had it in that year. `Best.rows` and `Table.runs` can be read. In `choose_in_turn`, all who are still seeking are now asked when nothing is left, so that each is told of. The kernel was not opened.
> - **`--small` is gone**: `--until` gives a small town, and it is a part of the whole one.
> - **For 3.11:** `grow` is not a command yet, for the file has no land. It is `grow(scenario, seed, year)` in `growing.py`, and `save`. `try` does not ask the rules, for `tests/rules.py` reads a saved file.
> - **For whoever adds a kind of thing:** `town_scene` in `picture.py` draws roads, plots, houses and the heart. Yards, halls and walls (4.3, 5.2) need a line there and in the key. `found_at` in `explain.py` knows yards and halls already. **4.2:** crafts have one colour. **4.10:** sense against chance belongs in `try`.
> - **What `try` warns of** holds for any town: nobody came, or none found a home; a craft that nobody has; a condition that nobody reads; a want that was never answered, or an aim in `aims` that was never wanted. The rest is fact without a mark.
>
> **Measured** on the hamlet: a town in 1.1 s, `try` with three seeds in 4.5 s, `look` and `explain` in 2.4 s, of which `check` is 1.2. A town of 400 homes over 300 years takes 3.5 s, and 1.5% more with `Choices`.
>
> **Not caught:** a watcher that changes the world, which only its docstring forbids; a weight that never made a difference; whether a sentence is true in more than its one number.

> **Handover, 3.11, the saved file.** `save_town(run, parts, path)` in `townkit/author/saving.py` writes a town whole. Its rows come from `townkit/ground/land_rows.py` (any land) and `townkit/common/countryside.py` (trees and fields). The command is `grow` (`grown.py`). The kernel was not opened.
>
> - **To open a town:** `grow` writes to `web/grown/`, which git leaves out, and puts copies of both viewers there that list what is in the folder. The 2D viewer has a fixed list of towns, and `web/` was not to change. The copies are made from `const TOWNS=[...]` in one line; if that is gone, `grow` says so.
> - **Traffic is counted while the town grows**, every 50 years, by `count_traffic` in `walking.py`. `Run` takes such things as `noted`. Nobody can work it out later. A test holds that a town is the same without it.
> - **The first year is told** by `bring_people`: `begin.title` and `begin.note`, which a culture may replace in `words`.
> - **Of the conditions only the eras are written**, as `layers`. The viewers use no more. `Course.told` gives them.
> - **Not written:** the maps of fields (`kind: "map"`, row 99), though 3.1 gave them to this task. No culture says yet which fields a reader should see, and it would have to be kept turn by turn. A way for it is `noted`; the need comes with land value (4.5). Also `widths` (5.1) and the closing question (5.3).
> - **For 4.9:** `country` has only the climate. The viewers then say "Ploughed strips" and "Water meadow", which is right for north-west Europe only. The medina needs a word from the culture for what is grown. **For 5.6:** a cell without rock is refused by `grid_row`, and the sea needs its `depth`. **For 6.1 and 6.3:** fields are never given up, and all peoples share one reach.
> - **`try` does not ask the rules.** They are in `tests/`, and to move them is a task of its own.
>
> **Measured:** a hamlet of 45 homes is saved in 0.1 s and 130 KB; a town of 305 homes over 300 years, on 2000 by 1500 m, in 0.3 s and 650 KB. The towns in `web/` have 1.2 to 1.7 MB, over 750 years. Counting the traffic adds 0.2 s to a hamlet, whose turns take 0.2 s without it. `planning/reviews/phase-3/viewer.png` shows a hamlet beside Millford.
>
> **Not caught:** a viewer that starts to read something new; nothing but the pictures holds the two together.
>
> **Handover, 3.11, the packs.** `packs/cultures/northwest_europe.py`, `packs/contexts/medieval_europe.py`, `packs/scenarios/rivertown.py`. They were written by a fresh agent that saw only `describe`, the hamlet and the old data, and no code. `check` found nothing wrong at the first try; what did not make sense was found by `try`, `look` and `explain`. Its log is `planning/reviews/r3c-pack/author-log.md`. The numbers are those of the old data, but for three: homes shun floods more (-2.0), the heart shuns wet ground more (-4.0), and tanners want water more (5.0), or they settled on a hill, 600 m from the river. `trade` and `wall.worth` are there, and nobody reads them yet.
>
> **After R3.c: what decided, as data (row 389).** The strongest lead is always the reason. It is saved with the plot: `"decided":["walk.heart",0.17,0.22]`, the measure, its value here and the average of what was free. Each `Field` and each `Column` of a project has a required `measures`, its name for readers, and may have a `Unit`. From these comes the sentence every pack gets for nothing: "Length of walk to the middle of the town: 10 min, average 13". `because` is for where nothing set the place apart, or no place was chosen. `because_of` is an option that most packs leave out. `good` is gone, and so is all that asked whether a sentence is true. Towns of seeds 1 to 3 are the same as before but for the wording. The kernel got `Reason.decided` and one column in the file.
>
> - **For whoever adds a field or a column:** give it a name that is true whether there is much of it or little.
> - The `trials.py` of R3.a and R3.c show how it was then, and do not run any more.
>
> **Reviews R3.c and R3.d, held Dec 29, 2026.** Rows 387 to 391. The order and size of phase 4 were changed to match, and the notes of phases 1 to 3 that had no owner were given one in the tables of phases 4 to 7. Not given a task: a pack that sets the numbers of a field, such as how far nearness reaches (when a culture needs it), and faults of the old river land that were kept to be equal to it, such as banks up to 4 m off (9.3).

> **Handover, 3.11, before the reviews R3.c and R3.d.** Mended after the log of the first author. The kernel was not opened.
>
> - `check` names a condition that nobody reads, as a note: it is no mistake, and the exit code stays 0. New notes go into `notes_on` in `fit.py`.
> - `describe` gives the numbers of each field, such as how far it reaches, and the length of a line. `try`, `look` and `explain` take `--as tanner`: all who come then settle as tanners do.
> - The hamlet had sentences for `walk.heart`, and `try` named fields without one. Both went with row 389.
> - A file outside the project is refused with what to do.
> - **Left for the user,** in the two reviews: how a reason is worded, a least value for a wish ("only where"), and whether to go on. What must change in this plan, with the notes that have no owner, is in `planning/reviews/r3d-trial/README.md`. It is not yet done here.

**3.3 Households as a cohort.** One actor stands for all households of a people. Its members are the households, each with its means and its craft. Its want "a home" has as many places to fill as there are members without one. So options are scored once for all, as today.

**3.4 Long works.** Every project says how long it takes, in years. One that takes no longer than a turn is one act. A longer one is a works: a founding act that takes the ground and sets the plan, then an act for each step, weighed anew each time. The plan may be open, so that each step picks the next. The design is in `docs/redesign/3-direction-b-actors.md`, "Long works" (row 374). Here only the contract is made, and one toy project of three steps, which is stopped after two. Real works come in 5.1 and 5.2. No duration is ever counted in turns.

**3.11 Where newcomers come from, for now.** Until phase 7 there are no livelihoods. The context gives a condition, `arrivals`, which follows today's growth curve, and newcomers are that many households without a home. This is steering, kept on purpose and in one place, so that phases 3 to 6 change the model before they change the behaviour. It is in the context, where what comes from outside belongs, and phase 7 takes it out.

**3.9 Errors.** A constructor notes the file and line it was called from. Every refusal says what, where, what is valid, and the nearest match (`docs/redesign/7-authoring-format.md`).

#### Design reviews in phase 3

This phase is the trial of the model, so it has four stops. The first two come **before** the ports of 3.6 and 3.7, which are large and would have to be done again if the contracts moved.

| Stop | After | Why here | To look at | Questions to settle |
| --- | --- | --- | --- | --- |
| **R3.a Actors, wants and projects** | 3.3 and 3.4, before 3.6 and 3.7 | This is the redesign's one new idea. Everything people do will be written in this shape | The contracts, on one page. One small project written against them from start to end (a household takes the nearest free place: no geometry, forty lines). The table of options it makes, printed for one turn, with scores and the winner. The reason that goes on the record | Does a project read as "who wants what, among which options, and why this one"? Does the cohort of households hide anything a single household would need (its means, its craft, where it lives now)? Are urgencies of different wants truly on one scale, or is the order between them a hidden list? Is the reason taken from the strongest field a true sentence, in cases where two fields are close? Can a project be tested with no town? **Long works:** the toy project of three steps, finished once and stopped once, with the history of its works. Does one rule by duration serve both a house and a wall? Is going on weighed fairly against other wants? What may others do with ground that a works has taken? Can a works with an open plan be written in the same contract? |
| **R3.b Processes, the times and the turn** | 3.5 | It fixes what nature and the context may see, which is a promise the whole design rests on | The three contracts side by side, with what each is handed. The turn, as code, on one screen. One toy process (ground that floods now and then) and one toy shock, with what the town did afterwards | Is "the ground only" enough for every process that is planned: silting, the sea, an earthquake, water that weakens? What exactly is fire handed? Which measures of the town may the context see, and is the list short? Is the order of the turn right: do people respond in the same turn, or the next? |
| **R3.c The pack, as a model writes it** | 3.9 and 3.11 | The format is for a language model, and this is the first real pack | The first culture and scenario, whole. Six mistakes planted in it one at a time (a misspelt field, a need the site cannot answer, a name used twice, a number of the wrong kind, a missing word, an import from outside the vocabulary), each with the message it gives. The output of `describe` | Could the pack be written from `describe` and the example alone, without reading `townkit/`? Does each message say what to do next? Is anything said twice in the pack? Is anything about one thing in two places? What did the model that wrote it get wrong on the way, and would a better vocabulary have stopped it? |
| **R3.d The trial as a whole** | 3.11, the end of the phase | Phase 4 ports most of the old generator onto this. It is the last cheap moment to change the design | Three villages, in pictures and in the viewer, beside the old generator's villages of the same seeds. `explain` on five houses. A short note: what did not fit, what was bent to make it fit, and what was added to the kernel that the design did not foresee | Do the villages make sense? Is the code of a project clearer than the method of `Town` it came from? What does the note say must change in `docs/redesign/` before phase 4? Go on, change the design, or stop |

Tasks 3.1, 3.2, 3.6, 3.7, 3.8 and 3.10 need no stop of their own.

*Done when* `python -m townkit try rivertown --seeds 1-3` grows three villages of about 150 households in under 30 s each, the rules find nothing, `look` writes PNGs in which houses line the roads near the ford, `explain` says for any house which want and which options led to it, and a misspelt field in the pack is refused with its line and the nearest match. Growing the same seed twice gives the same file.

---

### Phase 4: the fabric of a town

Everything that fills a town in, short of its great events. Ported from `Town` piece by piece, each as a project, a want or a view. **4.0 and 4.1 come first, then a stop (R4.a).** After that, do tasks in turn, or two at a time: many touch `take_plot`, `common/kinds.py` and the vocabulary.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 4.0 | Tools, which "done when" below leans on. `tools/grow.py` grows new towns too, so that `report.py` lays batches beside the old ones. A few small new towns are saved under `tests/`, as the measure of what a change did. `try` asks the town rules. A list of all guesses (`describe --guesses`), if it is a few lines | M | 3 |
| 4.1 | `cut_lane`, answering the want `frontage`, held by the commune and the ruler; a craft's own lane (`way`). What a lane keeps away from (once the role `apart`). Busy streets are widened and paved, by their traffic: records have a place for it, and nothing sets it | L | 4.0 |
| 4.2 | Crafts: a share of the households, their own needs, what they emit, buying out a household (`buys`). **"Only where"** (row 390): a least value for a wish. If no place will do, the want fails and says so; `try` tells how often. It is for what a thing cannot do without, not a way to steer | M | 4.1 |
| 4.3 | Centres: people walk to each kind of centre and not only to the heart; look again at homes choosing ground before great works (rows 382 and 383); one name for ground that floods, where homes say `flood` and the heart `wet` | M | 4.1 |
| 4.3b | Compounds: `found_compound`, answering "so many households unserved"; with and without a yard | M | 4.3 |
| 4.4 | Materials and the conditions that change their pull; floors; rooms over lanes; yards built over | M | 4.1 |
| 4.5 | Land value as a view; the lean of rich and poor; a plot changing hands. The maps of fields in the saved file (old row 99; left out in 3.11) | M | 4.1 |
| 4.6 | Plots split and joined; empty plots; lanes nobody built on, and roads that nobody uses any more | M | 4.1 |
| 4.7 | Shops, and the trades that bid for them | M | 4.3b |
| 4.8 | The plot form `courtyards`, and the project `dead_end` in the Maghreb pack: the first logic that belongs to one culture. It needs a new module, `townkit.author.making`: what a pack may import to write a project of its own | L | 4.1 |
| 4.9 | The packs: north-west Europe and the Maghreb in full but for great works; the traditions; the dry valley; both contexts' conditions, with trade that swells the traffic on the roads (`trade` is written down, and no route reads it); the name of a town; a word from the culture for what is grown. **Two authors for the Maghreb**, below | M | 4.1 to 4.8 |
| 4.10 | `tests/sense.py` for the new generator: do actors stand where their needs want them | M | 4.9 |
| 4.11 | The first standing want: a house with no street in reach wants a **way out** | M | 4.1 |

**4.1** is the proof that a town fills in behind its streets. The only sign so far is a trial in 3.7: with four lanes drawn by hand all of 300 households found a home, where 60 had not. Look also at houses at the edge of the map. If the next house weighs the walk and finds the ribbon as good as the lane, that is a finding about the design, to be shown and not tuned away.

| Stop | After | Why here | To look at | Questions to settle |
| --- | --- | --- | --- | --- |
| **R4.a Lanes** | 4.1 | The one large thing that phase 3 left unproven (row 387) | Towns of seeds 1 to 3 at some 50, 175 and all homes, beside those of `r3d-trial` and the old generator's. How far half of the homes live from the middle: 310 m in the ribbon of seed 1, 168 m in the old town. Who cut each lane, and why, for five lanes | Does a ribbon become a town? Does anybody cut lanes against another? Go on with the rest of phase 4? |

**4.9, two authors** (row 391). The Maghreb pack is written twice from one brief: by a fresh agent that sees only `describe` and the example, and by one that knows the code. Each fills in the log ("Writing a pack", below). Laid side by side: rounds of `check`, mistakes, ways round, questions, and how sensible the towns are. Where only the first stumbles, `describe` or a message is at fault; where both do, it is the format. One pair gives hints and no proof. The better pack is kept. That a blind author can write packs is a means to a good format, not an aim.

**4.8** is the proof of the first aim. The Maghreb's dead ends are today a table, `[lanes.closed]`, with switches all through `town.py`. Here they are one file in one pack. If the kernel or `common/` must change to let it in, that is a finding to write down.

**4.11** comes here, not in phase 5, because lanes that are given up (4.6) already need it.

*Done when* batches of eight river towns and eight medinas, with no great events, are laid beside the old generator's reports with events switched off: plots, streets, materials over time and the sorting of rich and poor are alike in kind; `sense` gives no agent a worse verdict than today; and the rule `ways_out` finds nothing in any of them. **The code is counted again** (`planning/reviews/r3d-trial/trials.py code`, row 388): if what the towns need, without the kernel and the author tools, is more than twice what it replaced, stop and simplify before phase 5.

> **Handover, 4.0.** The tools that the "done when" of phase 4 leans on. The kernel was not opened.
>
> - **Reports of new towns:** `python tools/report.py rivertown 1-8 --new` writes `planning/reports/now/rivertown-new.html`, beside `rivertown.html` of the old generator. `tools/grow.py` has `new_town(name, seed, until, left_out)`, which grows a scenario of `packs/scenarios/` by `townkit.author.grown.town_text`, and `pack(name)`, which gives the report what a pack has in the shape of a loaded scenario: its name, its file and the eras of its context. No events and no foundings, so the page has no table of events. The report now reads a file without `widths` (the viewer's widths then, as in `web/index.html`), an era without an `id` (its title is the id), and the founding as `begin.title`. Old towns give the same pages as before.
> - **Towns kept as a measure:** `tests/packs/grown/`, seeds 1 to 3 of `rivertown` until 1200 (79, 74 and 41 homes), listed in `towns.toml` there. They leave out the grid, the lines of height and the wood (`saving.LAND_AND_WOOD`), which were 170 of a file's 220 KB; the land is held by `test_river_as_before.py`. They are 70, 71 and 48 KB. `tests/packs/test_grown_as_saved.py` grows them again, wants the same text, and asks the town rules of each (some 4 s in all). `python tools/compare.py --new` says how they differ, with the diffing of the old towns, and `--write` saves them. **A change that moves the towns on purpose saves them in the same commit, and says why**, as `web/` is done for the old ones.
> - **`try` asks the town rules.** `tests/rules.py` stays where it is (the plan keeps it), and `trial.py` loads it by its path (`RULES_FILE`). Moving it into `townkit` would have meant two copies, or the old tests reading the new package. Each town is saved to a temporary file without land and wood, and read by `rules.from_file`. What they find stands under "What the town rules found", five lines a seed at most, and a seed with any is a warning. Without the file it says "not asked". It costs 0.15 s for a town of 1200 and 0.4 s for one of 1750.
> - **`describe --guesses SCENARIO`** (`townkit/author/guesses.py`, 70 lines): every number the scenario's parts hold that is marked as a guess, by the line of the pack or scenario that made what it is of, and last those that the vocabulary made by itself, such as the fields. It walks what is given to each class, with tuples, mappings, the actor sorts, the fields and `Weights.marks`. `rivertown` has 126 guesses. "(as the default)" means that the value is the one the class declares: the pack may have left it, or set the same.
> - **For 4.1:** look at a change with `compare.py --new` before the pictures; lanes will move all three towns, so save them with the task.
>
> **Measured:** `report.py rivertown 1-8 --new` in 15 s on four cores (the old one in 79 s); `compare.py --new` in 6 s; the quick set in 107 s, 1774 tests.
>
> **Not caught, and odd:** the pages of old and new towns have maps of another width (the window is fitted to each batch), so compare them by the scale bar. New roads are all of grade 0, and so drawn as thin as lanes, here and in the viewer. A town grown until 1200 lists in `layers` the eras of later years too (cannon in 1620); the report and the viewer show them past the end. The guesses of a craft's house, which copies that of the household, are listed twice.

> **Handover, 4.1.** Lanes, and streets widened by their traffic. The kernel was not opened.
>
> - **`CutLane`** (`townkit/common/cut_lane.py`) ports the old `lane()`, `cut()`, `trim` and `clear`. Its options are places on a grid of every second cell, on ground that no street reaches (`gap` 44 m to `farthest` 130 m from one), dry, not steep, `bank` 32 m from water, not on or near what stands for long (yards, halls, walls, kept works) nor within `apart` of anything. Each is read as if from the nearest street (`Places.facing` is `NEW_STREET`, which the fields take as a street made this turn), and weighed by the fields of `needs` and a column `opens`, the depth of ground it opens (to `deepest` 80 m). Those tried in a turn lie `spacing` 28 m apart. Places that cost more than `most` to reach over bare ground are left out (a view, `over_ground_to_streets`), so the same far place is not tried each turn.
> - **Carrying out:** the cheapest way from the place to the nearest street, over plots at `plots` 3 more, round yards, halls, kept works and what stands apart at 300, over a wall at 4000. It goes on to a street on the other side if one costs less than `through` (300 m of level going). The end near the street is trimmed, and the line smoothed over `bend` 20 m. It is given up if shorter than `shortest` 35 m, over water, or near what it keeps from. Plots in a band of `cut` 3.4 m are cut back or end by `InATown.cut_through`, the general rule for what is hit (`consequences.py`); a house on such a plot ends, and those who lived there want a home again by the usual causes (tested). The lane is laid by `road_net.lay`, grade 0, joined where it meets a street. One lane is one act of one actor.
> - **The want `frontage`** (`few_free_places(home, lane)`) is held in the north-west European pack by the commune ("households together", patience 3, a guess) and the ruler (patience 9, a guess). A plain count of free lots never lacks in a river town: some 800 are free at any time. So the cause asks how many free places suit those who seek a home (who came this year, or have none) nearly as well as the best ground behind the streets would, less `margin` 0.8 points: the worth of not having to cut a lane, after the old craft's `lane = 0.8`. It lacks when fewer than `enough` 0.75 of the seekers would find such a place. **The margin is the one number that decides how many lanes there are:** at 0 there were 95 lanes in seed 2 and the commune cut them every turn. It is a guess, for R4.a.
> - **A craft's own lane** is `Craft.way` (also `Households.way`), a `CutLane(weighs_as=home)` that scores places by the craft's own needs, held by the cohort, for it is the craftsmen who want it. Its cause, `better_behind`, lacks when the best ground behind beats the best free place by `way_margin` 0.8. No craft comes yet (4.2), so in a whole town it is never wanted; `try rivertown --as tanner` shows it: 21 lanes in seed 1, down to the water on both banks.
> - **What a lane keeps from** is `apart` (metres from its middle) on `Compound` and `Landmark`, set by whoever founds it. No pack sets one yet (4.3). Tested on a hand-made castle.
> - **`WidenStreet`** (`townkit/common/widen_street.py`) and its cause `busy_streets`: a street whose traffic (`Walking.traffic`, held for the turn) has passed thresholds `busy` (5, 14, 30, the old ones) gets that grade, as a `GradeChange`; a grade never goes down. The commune holds it as `paving` (patience 2, a guess). `widths` (2.6, 4.4, 6.2, 8 m) are on the project, and go to the saved file as `meta.widths`, which the viewer reads. `look` draws each grade as wide as it is, and no thinner than 5 m.
> - **Smaller changes:** `TakePlot.free_places` gives the free lots and empty plots with their places, for the cause. `PlotForm.every_lot` keeps the lots of each street while its line is the same, for a lane or a new grade made it work out all lots again (49 times in a town, 0.2 s each). A cause may weigh fields (`Cause.weighs`), so they are worked out for it. `look --as` and `try --as` give all comers the craft's lane too.
>
> **Measured** (seeds 1 to 3, to 1750; `try` finds nothing wrong by the town rules):
>
> | Seed | Homes | Year | Half live within | Nine in ten within | Before 4.1 (half, nine in ten) |
> | --- | --- | --- | --- | --- | --- |
> | 1 | 175 | 1300 | **151 m** | 348 m | 310 m, 463 m |
> | 1 | 343 | 1750 | 242 m | 442 m | 391 m, 568 m |
> | 2 | 175 | 1310 | **166 m** | 379 m | 317 m, 453 m |
> | 2 | 323 | 1750 | 211 m | 429 m | 343 m, 487 m |
> | 3 | 89 | 1300 | 118 m | 217 m | 140 m, 227 m |
> | 3 | 172 | 1750 | 157 m | 268 m | 224 m, 355 m |
>
> The old town of seed 1 had half within 168 m at 177 homes. Straight-line distance from the middle of each plot to the heart, as `r3d-trial` measured. Lanes cut: by the commune 12, 17 and 5; by the ruler 8, 6 and 1. Streets widened 46, 45 and 23 times. Lanes ended 1, 5 and 4 plots and 9, 15 and 9 houses. Give-ups: 0, 13 and 0, all "the nearest street is too far" once plots are counted. A town of seed 2 grows in 14 s (7 s before); `try` of three seeds in 38 s. The quick set: 1794 tests in 111 s.
>
> **For 4.2 to 4.11:** a craft's lane is wanted only once crafts come (4.2). `apart` waits for a pack that founds a castle or a church (4.3). Lanes that nobody built on stay (4.6). A lane does not yet cut a road that travellers use; if one did, they wear another (handover 3.7). The causes of `frontage` keep their last comparison in a module dictionary (`cut_lane._LAST`), keyed by the identity of the views it read, for several ask for it in a turn; a view of its own would be cleaner once causes may hold views.
>
> **`docs/redesign/`:** in `7-authoring-format.md` the widths moved from `Culture(streets=Streets(...))` to `WidenStreet`, for it is the project that makes streets wider; `few_free_places` takes the home and the lane, for "free places that will do" is measured against the ground behind.
>
> **Not caught, and odd:** in seed 1, 4 of the 20 lanes (6 of 24 pieces) have nobody living on them in 1750, cut in 1265, 1270, 1405 and 1440. I did not find out why: perhaps the ground along them suits nobody better than what is free, once the lack is met by another lane in the same turn. Nothing stops the commune and the ruler from both answering one lack in a turn. In seed 2 a small group of plots sits across the river, as before.


> **Handover, 4.2.** Crafts, and "only where". The kernel was not opened. In `model/` two things were added: `Project.only_where`, and `Options(open_to=...)`.
>
> - **Who takes up a craft** (`come_to_work` in `common/households.py`, called by `InATown.came`): of those who come in a turn, as many take up each craft as the town is short of, `round(share * households) - those who have it`. It is the old `short()`, and so a port and no draw: the stand-in of 3.7 did the same. Those who have the craft and no home yet count too. A craft that lost people is short again. The shortest goes first, then by name, so the order in a pack does not count. Names stay `household tanner 1260.1`, so one more craft moves no draw of the others (tested). `Craft.share` (a share, default 0); shares above 1 in all are refused; a craft with a share of 0 is a note of `check`.
> - **Their needs** are weighed by the craft's own `TakePlot`, in the want `home.tanner`, as before. Reasons have the key `household.home.tanner.water`. `weights_for` was not needed: all of a craft weigh alike until the lean of 4.5.
> - **What they give off:** `Craft.emits`, a tuple of `Emission` (an `Emits` with `name`, `measures`, `low`, `high`). `emitted_fields(sorts, known)` makes one `Emitted` field for each name, from plots lived on by one of the craft (`works_at`). `put_together` adds them to the fields. The tanner gives off `nuisance`, 0.6 within 45 m, the old numbers. **Nobody weighs it yet:** the old households had `nuisance = -0.8` in their `lean`, which works by means, and that is 4.5. Since it is not weighed it is not worked out, and costs nothing. `check` refuses an emission with the name of a field there is, and two of one name in other words (`fit.check_crafts`).
> - **Buying out** (`Buys`, on `TakePlot(buys=...)`): plots lived on by a household without a craft, in a house, are options too, open only to a buyer with more means (`Options(open_to=...)`). Each has the column `price` (weight -1, as it is in points already), which is 0 for free places, so a plot is bought if it beats the best free place by more than the price, as the old `offers`. Carrying out: the seller's house ends with `Buys.because` (key `...home.merchant.bought`), the seller moves out and wants a home again by `WithoutHome`, and the buyer builds a house that names the old one in `replaces`. No river craft buys. Tested on the crossroads (`tests/common/test_crafts.py`): bought, not bought from a richer one, the seller finds another home in the next turn.
> - **"Only where"** (`Project.only_where={"water": 0.2}`): a least value of a field that `needs` weighs. In `Table.best` an option below it is no option, and nor does it count in the average of the reason. A `CutLane(weighs_as=...)`, `best_behind` and the comparison of `few_free_places` leave such places out too, so a craft never cuts a lane to ground it cannot use, and a free place without it never "will do". If nothing is left, nothing is done this turn, and the watcher is told: `why_nothing` says "no place would do, only where water is 0.2 or more", and `try` counts it under "Tried for a want, and came to nothing". A name that `needs` does not weigh, or a column, is refused with the nearest name.
> - **The tanner** now has the old water weight, 2.4, and `only_where={"water": guess(0.2)}` (some 65 m from the water), in place of 5.0. `describe --guesses` lists `only_where` and, for the first time, the weights of `needs` (212 guesses, before 126: they were left out, for `weights` is no field).
> - `try` lists households by craft ("of these of the craft 'tanner'"). `look` draws them in the colour of a craft, which was there. The hamlet's fisher has a share now (0.045, the old one), so fishers come in the tests of the commands.
>
> **Measured** (seeds 1 to 3, to 1750; the town rules find nothing):
>
> | Seed | Homes | Tanners | Metres from water | Below the heart | Lanes: commune, ruler (before) | Lanes of tanners |
> | --- | --- | --- | --- | --- | --- | --- |
> | 1 | 343 | 12 | 10 to 45 | 7 of 12 | 12, 8 (12, 8) | 0 |
> | 2 | 323 | 11 | 14 to 35 | 8 of 11 | 16, 7 (17, 6) | 0 |
> | 3 | 172 | 6 | 10 to 38 | 0 of 6 | 5, 1 (5, 1) | 0 |
>
> Metres are from the middle of the plot to open water; all are 0.3 to 2.9 m above the river. Those not below the heart are by the bridge, within 80 m upstream. In seed 3 the town lies on one bank, and its only street along the water is at the crossing, so all six are 20 to 60 m upstream, on the flood plain. **What "only where" did:** with 2.4 and no `only_where`, seeds 1 and 2 are the same, and in seed 3 two tanners live 65 and 78 m from the water, by the heart. With 5.0 (before) all are by the water, but fewer below the heart (5 of 12, 7 of 11, 0 of 6). **"No place would do" happened 0 times**, in these three and in `try --as tanner --seed 1 --until 1300` (175 tanners, who cut 12 lanes of their own, all along the river). So it is a floor that the town never reaches yet; the tests show that it works.
>
> **The lane margin (row 392):** with tanners there, the frontage lanes are as before (above), so `margin` 0.8 is not changed. The tanners' own lane is never wanted at `way_margin` 0.8: some free place by the water is always nearly as good. At 0.4 it was cut 0, 1 and 0 times, at 0 2, 1 and 0 times (and then the town took another course, with 22 and 13 frontage lanes in seed 1). With 3.5% of the households the margin hardly matters, so nothing is changed. It may matter for a craft that is many (the dyers and fishers of 4.9).
>
> **Speed:** seed 2 to 1750 in 16.6 s (14.5 before); `try` of three seeds in 44 s. The quick set: 1808 tests in 142 s on four cores. The towns in `tests/packs/grown/` were saved again: tanners come.
>
> **For 4.3 to 4.11:** 4.5 gives households the weight of `nuisance` in their lean (-0.8, old), and land value reads it (-0.5). 4.3: a church that buys out houses needs `most` (how many plots), which `Buys` has not; it is for one plot. 4.9: the Maghreb's crafts give off nuisance (0.7 within 40 m for its tanners), its dyers weigh it (-0.6), and the harbour merchants buy at 0.8 (waterside). An `Emission` of one name says the same words for all crafts. 4.10: sense can ask whether tanners stand by the water better than chance.
>
> **`docs/redesign/`:** in `7-authoring-format.md` `emits` is a tuple of `Emission`, and not a mapping of `Emits`, for a field needs words for its readers. The tanner there shows `only_where`.
>
> **Not caught, and odd:** `explain` shows the row `price` at 0 in every choice of a plot. A plot that was empty when listed and taken by somebody else in the same turn is bought for nothing by a craft that buys; one that does not buy gives up ("somebody lives there since"). The old sentence for a seller who moved (`moved`) has no place: his new home has the ordinary reason. Tanners settle in the flood (their `flood` is -0.2, the old number). `describe` is now 5,254 words; its test allows 6,000.

> **Handover, 4.3.** Walks to each kind of centre, homes and great works looked at again, and one field for ground that floods. The kernel was not opened. In `model/` one thing was added: `Project.by_default`.
>
> - **Errands** (`Errand`, `Walking.errands` in `common/walking.py`): where households walk on an ordinary day, and how often. `Errand(to=TRADE, often=guess(0.5))` is to the market every second day. The view `walkers` sends each home to the nearest centre of each kind that stands, counted by `often`, and adds these up; a street's flow is `household` (0.22) times the middle value along it, as before. A home that cannot reach a centre does not go. **A kind of which none stands costs nothing:** its ways are not worked out (tested by counting them). The old generator had nothing to port: everybody walked to the heart (`docs/how-it-works.md`, section 13, point 8). So the default is `(Errand(to=HEART),)`, one walk a day to the heart, which is the old traffic, and a pack says the rest. `Traffic.walkers` is now a float map of walks, and no longer a count of households.
> - **The heart stays an errand of its own** (row 383): a market elsewhere does not take its traffic unless the pack leaves the heart out. Whether people still go to the middle once a market stands is for each pack to say.
> - **A culture says how its people walk:** `Culture(walking=...)`, default `ON_FOOT`. Its fields are made with it (`put_together`), the traffic counts of the saved file use it, and `c.change(errand, often=...)` reaches it as anything else. **`check` refuses a project whose `walking` is another object** (`fit.check_walking`): paving would follow other walks than people weigh. This was "not caught" in 3.2. So a pack with errands writes `WALKING = Walking(errands=...)` once and gives it to the culture, `WidenStreet` and `BuildHouse`, as it does the plot form. `Walking`, `Errand`, `CentreKind` and the five kinds `HEART`, `TRADE`, `FAITH`, `POWER`, `WATER` are in the vocabulary; `describe` lists the kinds under "Kinds of centre", apart from what a site can have, and shows a common kind by its name (`repr`).
> - **One field for ground that floods.** Homes weighed the field `flood` (`ground.wet` at the front plus at the middle, 0 to 2), and the heart a column `wet` of `FindHeart` (`ground.wet` at its point, 0 or 1). One map, one question. A point is its own front and middle, so `flood` there is 2 where it floods. The column is gone; `FindHeart` weighs the field, with `by_default = {"flood": guess(-1.1)}`, half the old -2.2, and the pack's -4.0 is now `"flood": guess(-2.0)`. The score of each place is the same, but for rounding. `flood` keeps its name and its scale, so the weights of homes and tanners stay the old ones; its `meaning` now says what a point is. `Project.by_default` is "fields it weighs if `needs` does not say", beside the columns of `own`; `describe` and `--guesses` list it.
>
> **Measured.** The three kept towns are the same but for one reason: the heart of seed 3 was chosen by `wet` ("Whether it floods now and then: 0, average 0.3") and is now by `flood` ("Parts of the place that flood, its front and its middle: 0 of 2, average 0.6"), on the same spot. Saved with `--write`. Seeds 1 to 3 to 1750 are as in 4.2 (343, 323 and 172 homes; lanes 12, 16, 5 and 8, 7, 1); the town rules find nothing. `try rivertown --seeds 2`, 17.5 s before and after, on the same machine. `describe` is 5,537 words (5,254); `--guesses` lists 213 (212: `Errand.often`).
>
> **Rows 382 and 383, looked at again: keep them.** What I measured, on seeds 1 to 3 to 1750: some 2.9, 2.8 and 1.8 homes are taken in a turn that has any (12 at most, in the first turn). Of the 38 to 40 plots that ever lie within 80 m of the heart, 8 to 12 are taken in the first turn, half by 1120 to 1160, three quarters by 1155 to 1250. In all but 4 to 6 turns, fewer than two homes are taken there in one turn. Homes that lost a plot to another in the same turn ("somebody has built there since"): 8, 0 and 3 of some 340, 320 and 170. So a church or a hall that comes in any turn after the first finds the middle built up by homes of earlier turns, whatever the order within its own turn. A rule "great works first" would decide a plot or two in a few turns. What decides is whether a great work can buy out several houses. The old generator could: `found` bought up to `most` plots at a `price` each, took the yard less that price, and cleared them ("{n} plots are bought and cleared to make room"). `Buys` (4.2) is for one plot. **Recommendation, for the user if they wish:** no change of principle. Order by urgency stays, and 4.3b gives `found_compound` a buy-out of several plots, as the old one had. Then a great work that comes late takes its ground from homes by a price, with a reason, and the sellers want a home again by the usual causes.
>
> **For 4.3b and later:** a compound that is a centre says so in `centre_of`, and `CAN_BE_CENTRES` has `Compound` already. For people to walk there, the pack adds an `Errand` for its kind; until then it is weighed by `near.<kind>` and draws no traffic. Each kind with an errand that stands costs one more map of ways in a turn after streets changed (25 to 30 ms, 3.2), and the count of walks back once a turn. `Buys` needs a `most` and a price for each household. What a lane keeps from (`apart`) waits for the first compound. 5.1: a market at the heart and an errand to each counts the walk twice; that is what the numbers say, and the pack chooses them.
>
> **`docs/redesign/`:** `7-authoring-format.md` shows `WALKING` with errands, given to the culture, the houses and `WidenStreet`. `3-direction-b-actors.md` says that traffic follows the errands.
>
> **Not caught, and odd:** a pack must hand `WALKING` to every `BuildHouse` and `WidenStreet` by hand; `check` tells it if it forgets, but it is three more keywords. An errand to a kind that no part provides is not refused: nobody walks there. At a corner a walk may cut from one street to the next diagonally and miss the cell where they meet (seen in the test, where the count at a junction is less than on either side); the flow, a middle value, does not mind.

> **Handover, 4.3b.** Compounds: a parish founds churches, with a yard or without. The kernel was not opened. In `model/` one sentence was added to `causes.py`: a cause may give less than one lack.
>
> - **`FoundCompound`** (`townkit/common/found_compound.py`) ports the old `found`, `ground` and `fit`. Each turn it is wanted it draws the size of the yard, the scale and the sway once. The options are all lots along the streets (`form.every_lot`), built on or not, with the middle of the yard `depth / 2` behind the front. All are scored roughly by `case.outlook.score` (fields of `needs` and the drawn taste), and tried best first for room (at most `TRIES`, 400), until the rough score of the next is no more than the best found less its price, as the old loop did. Those that fit are the options, each with the column `price` (`buys.price` for each plot that is lived on; empty plots go for nothing). So the table rescores a few, as 3.4 advised. **With a yard** (`Yard`): the rectangle less what stays for long (`form.lasting`, works that keep) must be `free` 0.85 of it; a plot with more than `bought` 0.35 of it inside is bought whole, up to `buys.most`; the yard bends round the rest, and must keep `left` 0.8; it is smoothed and must open on the street; the buildings are set inside by `inside` 2 m, nudged on a grid of 3 m from its middle. **Without a yard** (`yard=None`, for the mosque of 4.8 and 4.9): the buildings stand with a corner on the street, and their ground is cut round them; all plots they touch are bought. Both are tested on the crossroads (`tests/common/test_found_compound.py`, 13 tests).
> - **Buying several plots:** `Buys` got `most` (default 1), and serves both. `TakePlot` refuses a `most` other than 1. A bought plot ends with `buys.because`, as do the buildings on it; who lived there moves out and wants a home again by `WithoutHome` (tested: they find one in the next turn). The compound names the plots in `replaces`, as the old one did. Carrying out lays it out again at the same lot with the same draws, and gives up if it no longer fits.
> - **One act.** The old built a church at once, and the repo has no source for how long one took. A parish church of this size went up in a few years, so `takes` is `guess(4.0)` years and it is one act. A longer one (a cathedral) is a `LongProject` of phase 5; `refuse_long` says so if a pack sets more than a turn.
> - **What the record says:** `Compound` has `title`, `road`, `ground` and, working, `centre_of`, `apart` and `emits`; its buildings have `plot`, `material`, `use`, `floors`. That is what the old export wrote (compared with `web/millford.json`). The name is drawn from `names`, one that no standing compound has, else `title`. A body without a seat has it in the first compound it founds (`Actor.seat`). The founding is told in the log (`told`, `told_again`, `note`, and `short` on the time line for the first).
> - **The cause** `unserved(project, serves=..., reach=...)` (`Unserved`): households are unserved by the centres of the project's first kind, more than `serves` for each that stands, or more who live further than `reach` on foot from the nearest; whichever is more. **The lack is the unserved in so many `serves`, also below one.** The old gave a church a chance of 0.001 for each household unserved in a turn, with no least number. So a threshold at `serves` would have put off the first church until 160 households (some 1300 here), where the old towns had theirs from 1065. With the lack in `serves` and patience 31 years (5 / (0.001 x 160)), the chance in a turn is the old one. `reach` is new (the design's "420 households have no church within reach"): `guess(800)` m along streets, so that it seldom binds, as there was nothing to port. It reads `walking.ways_to(FAITH)` from the outlook; the project names it in `reads`.
> - **One parish**, as the old data had one agent: `Body(name="parish", title="the parish")` with the aim `worship`, there from the first year. Two parishes would need a cause about members, which nothing asks for yet.
> - **Keeping churches apart** is the old `sanctity`, ported as an emission of the compound (`FoundCompound.emits`, an `Emission`): strength 1, reach 170 m in a straight line, weighed -6 by the church. `emitted_fields` now makes a field from crafts and from compounds, and `check` refuses a compound's emission with a name that is taken, as for crafts. `near.faith` would have meant a map of walks each turn for what the old measured in a straight line.
> - **The pack:** north-west Europe has `CHURCH` as the old data (yard 42-52 by 40-48 m, `most` 5, `price` 0.4, facing 90 give or take 9, scale 0.85 to 1.1, the nave, chancel and tower, the nine names, and the old needs: `near.heart` 3, `walk.heart` -8, `density` 2.5, `traffic` 0.1, `steepness` -9, `flood` -2, `taste` 0.3, `sanctity` -6), all guesses, and `STONE` (life 140 to 320, the old). Households had no weight for a church, so they get no errand to it and do not weigh `near.faith`. **Buildings of a compound do not wear** (`consequences.built` leaves them out), as the old aged only houses on plots.
> - **`look`** draws yards (earth or paved), their buildings in a dark grey, and the name under the yard; the key says so. **`explain`** tells a compound with its buildings. **`try`** counts compounds. `describe` lists `FoundCompound`, `Yard`, `CompoundBuilding` and `unserved`.
>
> **Measured** (seeds 1 to 3, to 1750; the town rules find nothing):
>
> | Seed | Homes | Churches: year, metres from the heart, plots bought | Lanes: commune, ruler (4.3) |
> | --- | --- | --- | --- |
> | 1 | 343 | 1260, 20 m, 5; 1420, 413 m, 3; 1735, 378 m, 0 | 12, 8 (12, 8) |
> | 2 | 323 | 1200, 24 m, 5; 1395, 474 m, 0 | 28, 12 (16, 7) |
> | 3 | 172 | 1015, 45 m, 2 | 4, 1 (5, 1) |
>
> The old towns of `web/` have 2 to 4 churches, the first in 1065 to 1300 at 34 to 115 m from the heart, buying 0 to 5 plots, and the later ones 200 to 680 m out. So these are alike in kind. Houses ended by a churchyard: 8, 5 and 2. **Lanes are not steadied by this:** in seed 2 a church that buys 5 plots in 1200 gives 40 lanes by 1750, one that buys 3 gives 25, and one that buys none 18; in seed 4, 24 with buying and 83 without. So the count of lanes swings with any small change, either way. That is a finding about the margin of `frontage` (row 392), and not about churches. **Speed:** seed 2 to 1750 in 22 s (17.5 before), of which some 1.4 s is the map of walks to a church, some 1 s the choice of a site, and the rest the 17 more lanes; seed 1 in 16.6 s, seed 3 in 10 s; `try` of three seeds in 51 s (44). The quick set: 1831 tests in 112 s. The three kept towns were saved again: churches come in seeds 2 (1200) and 3 (1015), and seed 1 differs only in ids. `describe` is 6,109 words; its test allows 6,500 now, and says what could go.
>
> **For 4.4 to 4.11:** 4.7 (shops) can put booths round the inside of a yard, as the old `booths` did. 4.8 and 4.9: the Maghreb's mosques are `FoundCompound(yard=None, ground="paved")`; the great mosque wants one for the town (old `serves = 100000`), which `unserved(..., serves=100000)` gives, with a `reach` beyond the map; the neighbourhood mosque has no `serves` in the old data, so it needs a cause of its own (its old chance was for every household); the hammam and the funduqs give off `bathing` and `lodging` and weigh them, which `emits` does now. A compound with `apart` keeps lanes off (4.1), and none sets it yet. 4.5: land value may weigh `sanctity`. Phase 5: a cathedral is a `LongProject`; a compound is not worn, and fire may want it.
>
> **`docs/redesign/`:** nothing was wrong in the sketch. `causes.py` now says that a cause may give less than one lack.
>
> **Not caught, and odd:** a yard may keep thin inlets where a neighbour's plot reaches in, as the old ones did (seen in seed 1). Seed 3's first church came in 1015, with 8 households, at a chance of under 1% in a turn; that is the old rule. The reason of a church is often "Price of the plots: 0.8, average 1.4", which is true and reads oddly. The name of a church covers it in a whole map no more, but the name may stand on houses below the yard.

> **Mended after 4.3b: lanes nobody needed.**
>
> - **What was wrong.** `seekers` (`cut_lane.py`) counted all who came this year as seeking a home, also once they had found one. A want is looked at again when its turn comes (`Want.as_it_is`), and homes are wanted with a patience of 0.5 years, the commune's lane with 3 and the ruler's with 9. So nearly always the newcomers had settled first, on the best free places, and then still counted as seekers against the places left. The lack only grew by their settling. Of the lanes cut by `frontage` to 1750, 15 of 20 in seed 1, 32 of 40 in seed 2 and 18 of 24 in seed 4 were cut after every seeker of the turn had a home. A lane then served only those who came later, and late in a town few came: in seed 2, 16 of its 40 lanes never had a plot. Both actors answered the same settled newcomers, so the commune and the ruler often cut one each in a turn: in 5, 9 and 5 turns. Now in 1, 1 and 1.
> - **What was done.** A seeker is one who has no home (`seekers`, for `few_free_places` and `better_behind` alike). One test, `test_who_came_this_year_and_found_a_home_seeks_no_more`, fails without it. The margin and the giving up of lanes are untouched (row 392).
> - **Numbers,** to 1750 (pieces of street not worn by travellers, as R4.a counts them; empty: nobody lives on it at the end; half: of homes, within so many metres of the heart, when there were 175):
>
> | Seed | Homes | Pieces, before → after | Empty at the end | Half within at 175 homes | Seconds |
> | --- | --- | --- | --- | --- | --- |
> | 1 | 343 | 24 → 22 | 6 → 6 | 149 → 187 m | 16.5 → 16.4 |
> | 2 | 323 | 48 → 19 | 23 → 4 | 175 → 171 m | 21.8 → 16.3 |
> | 3 | 172 | 6 → 7 | 2 → 1 | (167 → 160 m at 172) | 10.0 → 10.3 |
> | 4 | 226 | 26 → 17 | 15 → 4 | 174 → 165 m | 15.9 → 14.3 |
>
> Over seeds 1 to 8, 72 of 162 pieces were empty at the end, and now 27 of 105. Homes are the same in every seed. Seed 1 is less close at 175 homes, for its first lane comes in 1200 and not 1150: a lane is now cut early only in turns in which the commune gets round to it before the newcomers settle. The three kept towns were saved again. The quick set passes.
> - **Not mended, for the user** (a question of design, not a fault of code): some lanes are still cut that nobody takes, as in seed 7, where 7 of 9 pieces are empty (6 of 12 before), up the slope north of the town. Two causes. (1) Ground behind the streets is read as if from the front of the nearest street (`CutLane.behind`, as the old `fields.behind`), so the walk down the lane is not counted. That promises more than the lots on the lane give, by about as much as the margin: in seed 7 the best ground behind scored 1.9 against 1.1 for the best free place, a lane was cut, and in the next turn the best free place, lane lots included, scored 0.9. So the lack stays, and the next turn cuts another. (2) The walks are worked out once a turn, so lots on a lane cut in this turn read as off the street, and its seekers settle elsewhere; the lane is taken up, if at all, from the next turn. Weighing lane places as a home does (`CutLane(weighs_as=HOME)`) was tried and is not the answer: fewer empty lanes in seeds 1, 2 and 4, but 17 of 23 empty in seed 7, and seed 1 at 252 m.

> **Handover, 4.4.** Materials, floors, yards built over and rooms over lanes.
>
> - **Materials** (`townkit/common/materials.py`). `Material` moved here from `wear.py`, which still exports it. It has a `pull` (a condition by name; without one, 1), `rich`, `rock`, `carry` and `imported`. A house is of one weighted draw, as the old `material`: `pull x supply x (1 + rich x means)`, where supply is 1 without a rock, else the best of `imported` and `quality x exp(-haul / carry)` of the site's layers (`Ground.supplies`). If nothing weighs, the house is given up ("no material has a pull and a supply here"). Salvage and `after_loss` (fire) are not ported: phases 5 and 6.
> - **`BuildHouse`** has `materials` (a tuple, not one name), `max_floors` (a condition), `second` and `third` (the old floor rule: a second floor at `means + 0.1`, a third at `0.7 x means`), `fill_yard` and `span_lane`. The material and the floors come from one stream of the plot and the year (`draws_of(plot, "a house of {year}")`). The conditions it reads are one view, `the_times`, so `Run` and `fit` see them. `check_materials` reads all of `materials`, `FillYard.material` and the compounds' buildings, and refuses a `Material` made twice under one name: the culture and each house must share the object, or `lasts` could differ.
> - **The context** (`medieval_europe.py`) has three eras, the old numbers that stood in the culture's layers: stone 0 to 1.05 from 1180 to 1750, brick 0 to 0.8 from 1420 to 1700, at most 2 floors and then 3 from 1255. The culture (`northwest_europe.py`) has timber, stone (rock `stone`, carry 120) and brick (rock `clay`, carry 300), with the old `rich`, `imported` and lives, and fills yards with timber. Nothing was tuned.
> - **What is built beside a house** (`townkit/common/outbuildings.py`): `Outbuilding`, a project of the household on its own plot, and two of them. `FillYard`: a workshop or store behind the house once the plot is `after` (50) years old, at `often` (0.01 a year, the old 0.05 a turn of five), twice as often within 220 m of the heart and 0.6 times further out, laid out by the old draws (in `Shed`). `SpanLane`: a room from the front of the house over a street of grade 1 or less to a house across, 3 to 5 m wide, 9.6 m across, 7 m from another, never over a yard or landmark (the numbers are in `Room`); its rate is a condition. A `Building` has `outbuilding`: it falls with its house (`fall_with_their_houses`, called wherever houses end), wear does not see it, it is not a home (`last_houses`) and `built` (for nature) leaves it out.
> - **Who wants them.** Each house that could have one has its own chance in a year, but a cohort want draws once for all members. So the cause `NowAndThen` draws for each house, from a stream of the house and the year, `1 - exp(-rate x fullness x years)`; the lack is the houses whose chance came up. `Eyes` got `years` (the turn's length) for this; `turn.py` passes it. The aims are `yard{whose}` and `span{whose}`, from `homes_and_houses`.
> - **Not ported as it was: the old "press".** The old chance was multiplied by households over the town's destined size, which is steering. Here it is households over `full` (215, a guess). So big towns build over their yards more than the old ones did.
> - **Numbers,** `try rivertown --seeds 1-3` to 1750. The town rules found nothing; households and lanes are as before. Houses of stone / brick / timber, in % of those standing:
>
> | Seed | 1300 | 1450 | 1600 | 1750 | Floors 1/2/3 at 1750 | Yards built over | Seconds |
> | --- | --- | --- | --- | --- | --- | --- | --- |
> | 1 | 17/0/83 | 42/8/50 | 47/32/21 | 39/45/16 | 162/120/61 | 181 of 343 | 16.4 → 19.8 |
> | 2 | 13/0/87 | 40/4/57 | 37/32/31 | 33/44/22 | 172/102/49 | 174 of 323 | 16.3 → 19.6 |
> | 3 | 25/0/75 | 53/4/43 | 60/20/20 | 51/35/13 | 91/61/20 | 87 of 172 | 10.3 → 12.2 |
>
> The old towns in `web/` (copewade, millford, harrowbridge) at 1750: brick 31 to 44%, stone 25 to 45%, timber 24 to 31%; floors about 50/31/18%; 22 to 30% of plots with a yard building. Alike in kind. Timber is lower here, for nothing burns and nothing is salvaged yet. Yards are built over about twice as often: the `full` guess above. No rooms over lanes: north-west Europe has no cover rate, as in the old data. A small town shows them (`tests/common/test_outbuildings.py`). Some yards are given up, "no room in the yard" (3, 14 and 0), as the old draws gave up.
> - **`look --materials`** colours houses by what they are made of, in the order the culture lists them. The plain picture shows what is built beside a house in a colour of its own. Seed 1 at 1300 is nearly all timber, stone first on the main streets; at 1750 brick and stone are spread through, timber left mostly at the edges and in yards.
> - **`describe`** is 6,498 words, just under its limit. Shed and Room were made parts of their projects so that their numbers do not show. What could go next: the many numbers of `CutLane`, which no pack sets.
> - The three kept towns were saved again: houses built before 1200 have other floors, some another material, and some yards are built over from 1075.
> - **For 4.5 to 4.11:** 4.9 (the Maghreb) gives `SpanLane(condition="lane.cover_rate")` to its houses, with the old rates divided by five (they were for a turn of five years: 0.001, 0.004, 0.007 a turn) and the old words. A room over a lane is a `Building` on a road: check that travellers and lanes do not take it for an obstacle. The old tan yard was built at once with the house; it is not ported. 4.6 (joining, splitting) must carry or end a plot's outbuildings. Nothing checks that the site's rock gives a material's `rock`: such a material is then only had as `imported`.
>
> **`docs/redesign/`:** doc 7 showed `material='timber'`; it now shows `materials` and `fill_yard`.
>
> **Not caught:** a span is only tried from the house whose plot is on the lane, so a lane between two backs never gets one. `Eyes.years` is a change to the model that no other cause uses yet.

> **Mended after 4.4: lanes go where they were wanted, judged by their plots.** Three trials on the branch `claude/lane-walk-trial`, merged after the user had seen them. The material, with pictures and tables over seeds 1 to 8, is in `planning/reviews/lane-walk/`.
>
> - **What was wrong.** Ground behind the streets was scored as if it stood at the front of the street the lane would join: the walk down the lane, and that a new lane has no traffic, were not counted. And the lane was then cut to another place, chosen by its own weights, or could not reach the place at all (behind a churchyard). So the lack never closed, and lanes were cut that nobody took.
> - **What was done.** The walk down a lane that is not there yet is counted (`walking.walk_from`, read by `near.*` and `walk.*`). A place on a street that is not there yet has no passers, and is read for flood at its middle. The cause measures the place the lane will go to: `CutLane.plan` lays out the line or says why not, `ranked` and `goes_to` pick the first place whose line can be laid, and `offers` scores the lots that the planned line would have (`lots_on`), the mean of the best of them, as many as there are seekers.
> - **The margin is now 0** (row 393, in place of the margin of row 392). The offer counts the walk, the empty street and the real lots, so a margin on top counted these twice.
> - **Numbers,** seeds 1 to 8 to 1750: before, 105 pieces of lane, 27 empty, half the homes at 175 homes within 169 m (152 to 187). Now, at margin 0: 58 pieces, 2 empty, 184 m (148 to 221). The old towns: 168 to 189 m.
> - **A finding about the design, not mended:** the long arms along the main roads stay at any margin. At the end of a road, traffic and neighbours weigh about as much as the walk saves, so it stays about as good as the best lot of a new lane. Neither nearness nor the walk holds a town together by itself. To look at again with the market (5.1); research is in `ideas/research/medieval-town-morphology-research.md`.
> - **Not mended:** the lane chooses its place by its own weights (`near.heart` and depth), and does not weigh steepness, so it may pick steep ground with few lots. Those weights were set in 4.1 as guesses; to be looked at with the research, at 4.9.
>
> **Research for 4.5 and 5.1** (`ideas/research/medieval-town-morphology-research.md`, asked by the user after row 393). Two rentals studied by regression (Gloucester 1455, Hull 1347) say: the street counted before the distance, a lane in the centre paid about half the rent of a main street there; rents fell as a power of the distance from a busy point (in Hull a crossroads between market and quays, about a quarter off for each doubling), not from the market place or the middle as such; plots near the market were taken first and split along the street; market places were built over. Arms along approach roads, and backs left as gardens until the 18th century, are historical. 4.5 (land value) and 5.1 (the market street) should read it first. Each number there is from one town, and is a guess for ours.

> **Handover, 4.5.** Land value, the lean of rich and poor, a plot that changes hands, and maps of fields in the saved file. Ported from `rivertown/fields.py` (`appraise`), `town.py` (`handover`, `leaning`, `arrive`) and the culture's `[land_value]`, `lean`, `bidders` and `stays`.
>
> - **Land value** (`townkit/common/land_value.py`). The culture gives `land_value=LandValue(needs=..., smooth=25)`; `put_together` makes the field `land_value` of it (`Appraised`), which any `needs` or `lean` may weigh. One overlay view, `valued`, works it out once a turn, as the old `appraise`: the weighed fields are read on a 20 m grid, each point as if it stood at the front of its nearest street (its traffic is that street's); times `exp(-max(0, metres to a street - street) / fade)` (40 m and 60 m); smoothed (σ = `smooth` metres); less the mean at the homes, over their spread (at least 0.1; without homes, measured at the heart); read between the four nearest points (`raster.read_between`) and cut at ±2. Its view depends on the streets, the homes, the heart and what each weighed field reads.
> - **`centrality`** (`common/fields.py`), the old field of that name: nearness on foot to the heart, alike in any town (reach 260 m, no growth with the town). Land value weighs it; homes still weigh `near.heart`.
> - **The lean** (`TakePlot(lean=...)`): weights a household of means m adds (2m - 1) times. `TakePlot.weights_for(who)` gives them, and `Table.best` already asked it; the lean's fields are in `weights` at 0, so the outlook reads them. North-west Europe: `land_value` 1.0, `nuisance` -0.8 (the old numbers). Means are drawn as before (`random ** few_rich`, 2.2).
> - **A plot changes hands** (`common/change_hands.py`, called from `BuildHouse.carry_out`). Only when the house was worn out (the wear process is named `wear` now, `households.WORN_OUT`). As the old `handover`: the heirs bid against `bidders` (3) newcomers, whose means are drawn from a stream of the plot and the year; a bid is (2m - 1) x the lean's worth of the plot + noise (`bids`, 0.5). If a newcomer wins, the heirs leave (`plot.sold`) and the newcomer, a household of the same actor, moves in and builds (`plot.bought`). A craft household first asks whether a free place suits its craft better than its own plot by more than `Craft.stays` (1.0, as the old); if so it moves out and its plot is sold the same way. A house that fell for another reason (a lane, a churchyard) is built again by who lived there, as before. `bidders=0` turns this off.
> - **Maps** (`common/charts.py`). `Culture(maps={"land_value": "Land value", ...})`: each named field is drawn on the first turn, every 50 years and on the last, every fourth cell (20 m), as the old rows `{"kind": "map", ...}` with the meta `mapgrid`, which the viewer reads. Kept towns in `tests/` leave them out (`saving.LAND_AND_WOOD` has `map`): they made the files too large (119 kB of 100).
> - **`check`** refuses a name in `LandValue.needs` or in `maps` that is no field, by name, with the nearest; `land_value` may not weigh itself.
> - **From research, one number:** the weight of `traffic` in land value is 0.2, not the old 0.1. Gloucester 1455: a lane in the centre paid about half a main street's rent (log -0.71); centrality's own weight is 1 for a log fall of about 0.30 a doubling of distance (Hull, -0.43 elasticity). The central street carries about 2.5 more in log(1 + flow) than a central lane, in old and new towns alike (measured), so 0.71 / 0.30 x 0.22 / 2.5 = 0.21. Marked guess in the pack, with the derivation.
> - **Proposed, not done** (each is bigger than one number): (1) value falls as a power of the distance (a constant cut each doubling), not by nearness on foot that falls off at 260 m; (2) it is measured from a busy point, a crossroads of the market and the roads or quays (5.1), not from the heart; (3) plots near the market are split along the street (4.6).
> - **How rich and poor sort**, `try rivertown --seeds 1-3` to 1750 (Spearman, over homes; the dear quarter by land value; distance from the heart):
>
> | Seed | means~value | means~distance | means, dear / cheap quarter | richest fifth / poorer half, median m | floors, dear / cheap |
> | --- | --- | --- | --- | --- | --- |
> | 1 | +0.68 | -0.13 | 0.76 / 0.13 | 262 / 358 | 2.48 / 1.34 |
> | 2 | +0.70 | -0.29 | 0.76 / 0.10 | 150 / 277 | 2.36 / 1.21 |
> | 3 | +0.71 | -0.48 | 0.77 / 0.11 | 113 / 245 | 2.26 / 1.21 |
>
> Without the lean and the bidders (a control, same seeds 1 and 2): means~value -0.02 and +0.07, floors dear / cheap 1.58 / 1.76 and 1.64 / 1.58. The old towns in `web/` keep no means, so floors stand in: at 1750 floors~value +0.32 to +0.37, floors dear / cheap 2.06–2.14 / 1.35–1.46, floors~distance -0.11 to -0.29 (millford, harrowbridge, stanbridge, copewade, harrowhythe, ellerhythe). The new towns sort more sharply by value, and about as much by distance; for land value here follows the long main street more than the heart (value~distance -0.35, -0.50, -0.62 against the old -0.38 to -0.74).
> - **Other numbers.** The town rules found nothing. Households as before (343, 323, 172). About 625, 623 and 293 plots changed hands by 1750. Lanes cut for frontage by the commune and the ruler: 4, 7, 3 (11, 8, 2 before); why fewer in seed 1 was not looked into (the rich now take the best free lots first, which may fill other places). Seconds 21.3, 25.5, 14.9 (20.4, 22.3, 13.0 before); the limit is 60.
> - **What the picture shows** (`look rivertown --seed 1 --year 1500 --field land_value`): dearest along the long street east of the heart to St Mary's; the heart itself only middling, and the crossing cheap, for the tanners by the river next to the heart give off nuisance there (`--field nuisance`), and it floods. The arms along the roads fade out. The richest therefore live along the east street, not at the heart: that is what the numbers say, not a fault of code; the proposals above would move value toward a busy point.
> - **`describe`** is 6,457 words of 6,500. Numbers that no pack sets are now listed on one line each part (`seldom_set`: `CutLane`, `Yard`); the test still asks that each is named with its value.
> - **Kept towns** saved again: from 1000, plots change hands and other households build; the houses of 1200 differ; `mapgrid` is in the meta.
> - **For 4.6:** `plot.sold` and `plot.bought` are where a split or a joined plot would be made. Dyer and smith (old `land_value` -0.2 and others) come with 4.9; the tanner has its -0.5.
>
> **`docs/redesign/`:** doc 7 shows `land_value`, `maps` and `bidders`.
>
> **Not caught:** an empty plot is never bid for, only a worn house; a household that loses its plot leaves the town, as in the old, and does not look for another.

> **Handover, 4.6.** Plots split and joined, empty plots bought by a neighbour, and streets and plots that go back to field. Ported from `rivertown/town.py` (`age`, `split`, `beside`, `join`, `merge`, `vacant`, `abandon`) and the old data: `split_over` and `join_up_to` of the culture's `[plots]`, the context's layer `plot.merge_rate`, and `joined` and `lapse` of the plague. The kernel and `model/` were not opened.
>
> - **Split** (`Split`, in `common/split_join.py`; `BuildHouse(split=...)`). When a house is worn out, its heirs choose in the act in which they build again (`change_hands.hand_over`, which now gives a list of plots to build on). As the old rule: a plot wider than `wider_than` (10.4 m), whose front is within `within` (330 m) on foot of the heart, is split with the chance `often` (0.3) times households over `full` (215, as in 4.4, for the old "destined size" is steering). The geometry is `PlotForm.halves`: cut across the front at the middle, as the old strips. Both halves must be `half` (60 m2) or more, or it is not split (the old code then kept one half and dropped the other). The heirs live on the first half, and a newcomer of the same cohort, whose means are drawn from a stream of the plot, on the second; both build. The old plot ends with `household.house.split` ("Split in two as rents rose"), with the width and the walk as facts. A craft does not split: the tanner's house has no `split`, and the code asks that the heirs have no craft, as the old `not p['trade']`.
> - **Joined at a worn house** (`JoinPlots`, `BuildHouse(join=...)`). If nothing was split, the heirs buy the plot next door with the chance of the condition `rate` (`plot.merge_rate`: 0 until about 1335, then 0.22, the old layer, now a `Dated` of `medieval_europe`). The neighbour is the first by id in the same row on the same street, whose front corner is within 0.6 m, nobody lives there or a household without a craft in a house, and the two are no wider than `up_to` (24 m) together (`beside`). The geometry is `PlotForm.joined`, the old one: the two outlines grown and shrunk by 0.15 m, without holes, refused if it reaches over another plot or loses 7% of the ground. Who lived next door leaves the town (as in the old, where that household was gone), its house and what stands beside it are pulled down, both plots end, and the heirs build on the new one. All with `household.house.joined` ("Two plots bought up and joined").
> - **An empty plot bought by a neighbour.** The aim `next_door` of households, made by `homes_and_houses` when the house has a `join` with `empty` above 0. Its cause `EmptyNextDoor` draws for each empty plot, from a stream of the plot and year, `1 - exp(-empty x years)` (`empty` 0.012 a year: the old 0.06 a turn of five, which was the plague's; here it is the neighbours' own, whatever emptied the plot); the first lived-on neighbour in the row with a house is the one who lacks it. `JoinPlots.carry_out` joins the two, and the house and what stands beside it go on as the same walls on the new plot: each is replaced by a record with the same outline, `walls_since` and `outbuilding`, for a house must name a plot older than itself (`tests/rules.py`, `links`). This carries over a plot's outbuildings, as 4.4 asked; where plots are joined at a worn house, they have fallen with it.
> - **Back to field** (`BackToField`, `nobody_uses`, in `common/back_to_field.py`). A project of the commune, aim `fields`, patience 8 (half the old 15 years between two looks; a guess). Its options: a street that no plot or compound faces, that is no `ring`, that no traveller takes (`travellers_on` is 0 and nobody `passing`), along which no household walks on its errands (the most `walkers` on its cells is 0, as the handover of 3.2 said), `streets` (55) years after it was laid; and a plot nobody has lived on for `plots` (90) years, which ends with what still stands on it (`commune.fields.plot`, "Left empty, and went back to open ground"). One in each act. **Not ported as it was:** the old `abandon` left every road alone that travellers had worn. Here such a road goes too once nobody takes it, as when travellers wore another way round (handover 3.6: "a road that nobody uses any more stays"). In seeds 1 to 8 none did.
> - **Smaller changes.** `Frame.piece`. `BuildHouse.sentences` gives the keys `.split` and `.joined`. `the_times` of `JoinPlots` is a view that names its condition, so `check` sees it read. `describe` was 6,916 words with this; the numbers that no pack sets of `WearRoad`, `FindHeart`, `FrontHouse`, `Strips`, `BuildHouse`, `FillYard`, `WidenStreet`, `TakePlot`, `JoinPlots` and `BackToField` went on one line each (`seldom_set`), and it is 6,383. The test's comment says so.
> - **Numbers,** `planning/reviews/phases-4-5/split_join.py 1 2 3 4 5 6 7 8`, to 1750 (old towns: `web/millford`, `copewade`, `harrowbridge`, `stanbridge`, `harrowhythe`, `ellerhythe`):
>
> | Seed | Homes | Split | First split | Halves standing | Joined at a worn house | First join | Streets to field |
> | --- | --- | --- | --- | --- | --- | --- | --- |
> | 1 | 345 (343) | 42 | 1185 | 60 | 102 | 1365 | 0 |
> | 2 | 324 (323) | 35 | 1145 | 43 | 89 | 1360 | 0 |
> | 3 | 172 (172) | 25 | 1295 | 39 | 51 | 1375 | 0 |
> | 4 | 226 | 27 | 1300 | 31 | 79 | 1305 | 0 |
> | 5 | 217 | 37 | 1165 | 50 | 82 | 1355 | 0 |
> | 6 | 209 | 55 | 1260 | 73 | 79 | 1310 | 1 |
> | 7 | 161 | 29 | 1280 | 43 | 59 | 1335 | 0 |
> | 8 | 209 | 34 | 1280 | 40 | 72 | 1330 | 0 |
> | old | 286 to 580 | 30 to 56 | | | 95 to 145 | | 21 to 53 |
>
> The old towns also had 26 to 36 plots bought empty after the plague, and 16 to 82 plots that went back to open ground. Here no plot stood empty at the end, none was bought empty and none went back to field: the only empty plots come when a craft moves out, and newcomers take them at once. They wait for the plague (phase 5). The one street given up is a lane of seed 6, cut by the commune in 1175, on which nobody built; it went in 1240. Pieces of street that travellers did not wear: 41 over seeds 1 to 8, and nobody lives on 0 of them at the end (row 392 counted 27 of 105 before the lane mends, 2 of 58 after; since 4.5 fewer lanes are cut). The town rules found nothing (`try rivertown --seeds 1-3`). Seconds 26.7, 22.4, 16.5 (21.4, 25.4, 15.0 before; partly run beside another job); the limit is 60.
> - **Against the research.** Splits come late and few near the heart: of some 100 plots within 250 m of it, 2 (seed 1) and 8 (seed 2) were halves in 1300, 28 in 1450. At Coventry some 80 of 260 burgages were divided by 1280, and at Thame there were half burgages within a generation. The old rule splits only when a house is worn out (45 to 130 years for timber) and by fullness. No number of the pack was changed: the gap is in when a split is chosen, not in a number. Proposed below.
> - **Kept towns** saved again: seed 1 from 1362 (the era, and a join), seed 2 from 1145 (a split; 71 homes in 1200, not 69), seed 3 only the era in `layers`.
> - **Picture:** `split_join.py --picture 1 1750`, to `looks/split-join-1-1750.png`: the plain close picture, with halves in gold and joined plots in blue. Halves lie east of the river near the heart and along the long east street; joined plots all over, more on the west bank and the arms.
> - **For 4.7 to 4.11, and phase 5:** a plague that empties plots (5.x) gives `EmptyNextDoor` and `BackToField.plots` their work; the plague's own `decay` is the `left` of materials. The courtyard form (4.8) must write its own `halves` (the old cut from front to back through the middle of the house) and keep `joined`, or say that its plots are never split. 4.11: a street is given up only if nobody walks along it, so no house loses its way out by it; a house behind a lane given up for another reason would.
>
> **Proposed, not done:** (1) a plot near the market is split when what it is worth rises (land value, 5.1), within a generation, not only when its house is worn out; (2) only a household richer than the one next door buys it, and perhaps not on the arms (Burford: "the wealthy built across several plots"). Today heirs of any means buy whoever lives next door.
>
> **`docs/redesign/`:** doc 7 shows `split`, `join` and the aim `fields` with `BackToField`.
>
> **Not caught:** a joined plot may later be split again, and a half joined, by the same rules. The heirs pay nothing for the plot next door. A street that is given up leaves its traffic count in the file, and no trace.

> **Handover, 4.7.** Small shops, markets, and the trades that bid for them. Ported from `rivertown/events.py` (`market_street`) and `town.py` (`cell`, `hold`, `booths`, `let`, and the wear of shops in `age`), with the Maghreb's numbers. The kernel and `model/` were not opened.
>
> - **What the old data had.** Shops only in the Maghreb: the suq, a market street laid out by an event of the endowment of the great mosque (60 houses, chance 0.08 a turn, `reach` 105 m, shops 2.4 to 3.6 m along and 2.6 to 3.4 m deep), and five trades with `project = "shop"`, their shares and needs. `northwest-europe.toml` and `medieval-europe.toml` have no shops, no shop trades and no booths; no compound of any scenario has a `shops` table. So **the river town is unchanged**: no pack number was set, and the kept towns are the same.
> - **`ShopStreet`** (`townkit/common/shops.py`), the old `market_street`. Streets with travellers or more than `busy` (4) passers are busy; their stretches within `reach` on foot of the heart, 8 m clear of another market and longer than four steps of 2 m, are lined on both sides with shops at the plot form's `setback`, each `front` by `depth`, clear of water, streets, compounds, landmarks and doors. Only shops on the one market are kept, at least `fewest` (6) on `shortest` (60 m) of street. Carrying out: the ground under the shops is cut by `InATown.cut_through` with `keeps` 0.5 (the old `clear(..., .5)`): houses at the front end (`...cleared`), plots keep what is behind, and who lived there builds again behind the shop. A `Market` record is made, of the street and its shops, with `centre_of` as the pack says (the old role `trade`), and its places for shops as `stalls`. Told as the old event.
> - **`Booths`** (`FoundCompound(shops=Booths())`), the old `booths`: round the inside of the yard, each with 1.5 m to stand in front, clear of the buildings and of the way in from the street. A compound without a yard is refused one.
> - **`LetShops` and `ShopTrade`**, the old `let`. Whoever laid out the shops holds an aim to let them, with the cause `empty_shops` (one lack, as many times as shops stand empty). Its options are every empty shop with every trade, with the column `bid`: the trade's score on its own needs plus a normal draw (`noise` 0.25, the old). The table takes the highest bid first, as the old `argsort`; a trade that has `round(share x shops)` gives up while another is short, and once all have their share the rest go to the highest bid, as the old second pass. The shop is a `Building` with `shop`, `use`, `floors` 1, of a material chosen as a household of means `means` 0.6 would (the old `material(front, .6)`), and `replaces` the last shop on that stall. Its cause is `...letting.<trade>`, with the trade's sentence and, as data, the field that led its bid (row 389). The maker is the landlord, as in the old file.
> - **Wear** sees shops as it sees houses (`consequences.built`); a worn shop is let again in the same turn. The buildings of compounds still do not wear.
> - **`try`** lists markets and shops by trade, if there are any. **`look`** draws markets as a light ground with their name, and shops in orange. `describe` lists the four classes and the cause; 6,874 words, so its limit is 7,000, with the reason in the test.
>
> **Measured.** Rivertown, seeds 1 to 3 to 1750: 345, 324 and 172 homes, as in 4.6; no shops; the town rules find nothing; 27.2, 22.9 and 16.4 s. `compare.py --new`: the same. **A demonstration** (`planning/reviews/phases-4-5/shops.py`, not a pack): the Maghreb's suq and five trades laid on the river town, with `congregation` read as `near.faith`. To 1500: the row in 1360, 1280 and 1285; 31, 116 and 141 stalls; 13 houses taken for it in seed 1; the shops of each trade are its share to the shop (seed 2: 12 booksellers, 21 perfumers, 31 cloth sellers, 29 shoemakers, 23 coppersmiths). The town rules find nothing in these either. Picture: `shops.py --picture 2 1500`, to `looks/shops-2-1500.png`: the street from the crossing past the heart to St Peter's, and the arm north, lined with shops; booksellers, perfumers and cloth sellers by the church, coppersmiths at the north end away from it, shoemakers where the traffic is, at the west end. 1,905 tests pass in 116 s.
>
> **For 4.8, 4.9 and 5.1:** the Maghreb pack (4.9) writes its five trades as `ShopTrade`s, with `congregation` as a field of the great mosque. The suq is an event, so its date and cause are 5.1's: the body of the endowment holds `ShopStreet` as a given want (or `at_least(households, 60) & none_stands(Market)`, patience 62), and `LetShops`. A second suq takes streets the first left free, as before. The courtyard houses of 4.8 have doors; the row keeps 0.9 m from each.
>
> **Not caught, and odd:** shops laid out in a turn are let in the next, for the want to let them was not there when people looked round; the old let them at once. Each let tries the pairs of a shop with each trade, so `try` lists many give-ups ("somebody has the shop since"); they cost little. The market is drawn over its street. A household whose house was taken builds again behind the shop on what is left of its frame, so its house is smaller.

> **Handover, 4.8.** Courtyard plots, and dead ends in a pack of their own: the first logic that belongs to one culture. Ported from `rivertown/plots.py` (`Courtyards`: `lots`, `grow`, `halves`, the house round a court and its door), `town.py` (`nook`, `cut(closed=True)`, `trim`) and `fields.py` (`privacy`), with the numbers of `[lanes.closed]`, `[lanes]`, `[streets]` and `[plots]` of `maghreb.toml`. The kernel and `model/` were not opened.
>
> - **`Courtyards`** (`townkit/common/courtyards.py`, in `common/` as the layout says, for the Roman culture has them too). Lots 8.5 to 13.5 m wide and 9 to 14 deep, wall to wall; rows seldom break (`breaks` 0.3) and leave no gap. Where a street ends blind, the first lot closes it, facing back along it, as far beyond the end as plots stand from the street. A new plot takes in the scraps beside it that nobody else could use, up to `fill` 6 m wide and `most` 0.5 of its ground (the old `grow`; the old did it again on each rebuild, which is not ported). `halves` cuts a plot from its front to its back, as 4.6 asked; no pack splits or joins courtyard plots yet. **`CourtyardHouse`**: the house fills its plot but for `inside` 0.12 m and builds round a court of 0.17 to 0.34 of it, with wings 2.5 m deep; no court below 5 m2. Its door is on the front, furthest from the doors across the way, at least `doors` 3 m from any (`HouseForm.door`, new, default none).
> - **`DeadEnd`** (`packs/cultures/maghreb/dead_ends.py`), a `CutLane` that ends blind. It is an aim of the households, not of the commune: they lay one out when free places will not do as well as its lots (`few_free_places(HOME, DEAD_END, enough=1.0, margin=guess(0.1))`, the old `bid` 0.1; patience 0.25). It may begin from a street or from a dead end of less than `branches` 2 (`may_join`); it leads only to ground `room` 9 m clear of plots; it is refused if longer than `longest` 62 m or if it cuts more than 5 m2 into a plot within `keep` 1.1 m. It is laid from the street inward and saved the other way, so that its line begins where it ends blind; `closed` is one more than the road it joins. Its plots stand `setback` 1.2 m from it and keep 1.1 m (`Road.setback`, `Road.keep`, new). Houses in its way are cut back ("Cut back for a new lane", the old `lane_cut`). The old 0.82 share of dead ends is not a draw: it comes from two actors, households who lay out dead ends and the commune that cuts lanes through (frontage, with the Maghreb's `[lanes]`).
> - **`privacy`**, a field of the pack (`Culture(fields=...)`, new): `(1 - exp(-metres to an open street / 15)) x exp(-passers / 8)`, as the old; for a place with no street yet, by the metres to any street.
> - **`townkit.author.making`**: what a pack imports to write a project, a cause, a field or a view (doc 7). A culture may not import numpy or shapely, so what it needs of them is a named helper there (`numbers`, `rows_of`, `distance_to_lines`, `clear_of`, `facing_streets`, `nearest_of`). `tests/kernel/test_structure.py` already lets a pack import it.
> - **What had to change outside the pack** (the finding the plan asked for): `Road.setback` and `Road.keep`; `PlotForm.frames_along` (any line, a setback, whether it ends blind) and a setback in `lots_along`; two hooks of `CutLane`, `frames_on` and `may_join`, and `reach` (how far a lane may look, so a short dead end looks at less of the map); `HouseForm.door`; `Culture.fields`. Each has a default that leaves other towns alone. Five small hooks, no switch: the dead end is one file of 200 lines, against switches all through `town.py`. `Culture.fields` is not reached by `change`, which is to be seen to when a change needs it.
> - **Faster lanes:** `CutLane.cost` marked lived-on plots by joining them all, on every plan; it now asks an STRtree for the cells under them (`cells_under`), the same marks three times faster. The kept towns are the same.
> - **`look`** draws dead ends darker and as narrow as they are, and the court of a house. `describe` is 7,199 words; its limit is 7,500, with the reason in the test.
>
> **Measured** (`tests/packs/dead_end_town.py`, a small scenario, not the Maghreb pack: the green valley, cells of 4 m, 900 to 1250, the Maghreb's numbers where the old data had them). Seeds 1 to 3: 343, 328 and 217 households, all housed; 23.6, 27.9 and 15.8 s; the town rules find nothing. Dead ends 39, 40 and 25 (15, 19 and 8 of them branches of another), against 8, 6 and 5 lanes cut through by the commune: 83, 87 and 83 % of lanes behind the streets end blind (the old share 0.82; old medinas 55 % of all lanes). Homes on a dead end 45, 45 and 48 % (old 46 %), 3.9, 3.7 and 4.2 to a dead end (old 4.2). Median length 30 m. 37 of 39 dead ends are closed by a plot. Privacy decided 16, 7 and 0 homes. Rivertown, seeds 1 to 3: 345, 324 and 172 homes, as before; 25.6, 22.3 and 16.1 s. `compare.py --new`: the same. Tests: `tests/common/test_courtyards.py` (10) and `tests/packs/test_dead_ends.py` (11), on hand-made worlds; 1,934 pass in 116 s.
>
> **For 4.9:** the Maghreb pack takes `DeadEnd` and `Privacy` from `packs/cultures/maghreb/dead_ends.py`, and `Courtyards` and `CourtyardHouse` from `townkit.author`; the small scenario shows how they are wired. Split and join of courtyard plots (`split_over` 17, `join_up_to` 25) are `BuildHouse(split=..., join=...)`. The mosques are compounds without a yard (4.3b).
>
> **Not caught, and odd:** most dead ends that are tried give up because they would cut into a plot (112, 390 and 49 times); each costs a plan. The cost of the dead end goes round lived-on plots by `plots` 60 and ignores empty ones; the old costed both. On the inside of a bend a lot of a dead end comes nearer than 1.2 m, and is not free then. The dead end acts at most once a turn; the old tried up to three times.

> **Handover, 4.9a.** North-west Europe in full but for great works, trade on the roads, the name of a town and what is grown round it. Ported from `scenarios/cultures/northwest-europe.toml` (`[agents.dyer]`, `[agents.smith]`, the `yard` of each craft, `[on.river]`, `[texts]`, `[names]`, `[country]`), `scenarios/contexts/medieval-europe.toml` (`trade.volume`) and `rivertown/town.py` (`traffic`, `yard`) and `people.py` (`town`). The kernel was not opened. In `model/` one field was added: `Context.trade`. 4.9b, the Maghreb by two authors, is next.
>
> - **Key by key.** Ported now: the dyer and the smith, with their needs, shares, emissions and `stays`; the yard of each craft (`tan yard`, `drying shed`, `forge`); the causes of the crafts by land; `downstream` of the dyer (`flow.below` 0.6); the words of the founding at a ford (`begin.title`, `begin.note`); `[names]` and the river's `town_b`; `[country]`. Already there: plots, streets, lanes, the household and its lean, the tanner, the church, land value, maps, materials, the three layers of builders and the context's eras. **Left for phase 5:** the events (hall, market, bridge, wall, fire, wall down; the plague of the context; the quay events of `[on.sea]`); the household's `ring_street`, `inside_wall` and `outside_wall`, for there are no walls yet; `burns` and `after_loss` of timber (fire); `cause_again` of the church (the record's cause is the measured reason, row 389; the second church is told "Another church is founded"). `[texts]` other than the founding have no reason in the new generator to belong to (gates, the ring street, the market). `through_weight` 1.0 is `Walking.household` 0.22 the other way round, as before. The maps' `range`, `low` and `high` come from the fields themselves (4.5).
> - **The dyer and the smith** (`packs/cultures/northwest_europe.py`), with the old numbers. The dyer: 0.025 of households, by the water and nearer the heart than the tanner, away from the tanners' nuisance (-0.5), gives off nuisance 0.35 within 35 m, and has a lane of its own. The smith: 0.025, weighs traffic 0.8 and the crowd -0.8, gives off nuisance 0.3 within 30 m and `fire_risk` 0.5 within 30 m, which nobody weighs until the fire (phase 5); no lane, as in the old. **Taken, to confirm:** the dyer has `only_where={"water": 0.2}`, as the tanner: cloth is rinsed in the water, and it cannot do without it (row 390).
> - **A craft's work yard** (`WorkYard`, `townkit/common/outbuildings.py`; `BuildHouse(work_yard=...)`), the old `yard()`: built in the act that builds the craft's house, when the yard has no building yet, laid out as a workshop in the yard (`in_the_yard`, the old draws, now shared with `FillYard`), of timber (the old `yard_material`), with the reason `<aim>.yard` and the sentence "The tanner needs room to work" (the old cause). It falls with its house. Where there is no room nothing is built, as in the old. `Wear.check_materials` reads its material.
> - **The crafts' own lanes: `way_margin` is 0** (`OWN_LANE_MARGIN`, a guess). `BetterBehind` uses the same `compare` and `CutLane.offers` as `few_free_places`, so the offer counts the walk, the empty street and the real lots there too, and the reasoning of row 393 holds. At 0.8, seed 1: 4 pieces of craft lane; at 0: 1 (the town took another course from the first lane; other seeds the same at both). Over seeds 1 to 8, 5 pieces of craft lane in all. **Taken, to confirm.**
> - **Trade on the roads** (`Context(trade="trade")`, the old `trade.volume`, which goes from 1 in 1000 to about 3.1 in 1750). `swollen_by_trade(ask)` (`comers.py`) is the condition today, and `Walking.traffic` multiplies the travellers on each road by it; the walkers are not. It is not in `travellers_on`, so it wears no road and moves no heart: in the old generator too it counted only in the flow. Each `Comers` carries the context's `trade` (new field), so the view reads it without the context. `check` counts the condition as read, and refuses a `trade` that is no condition of the context.
> - **The name of a town** (`TownName(parts=...)`, `Culture(town_name=...)`): one piece of each list, drawn from a stream of the seed alone (`Chance(seed)`, "the name of the town"), joined as written; north-west Europe takes the old `town_a`, and `town_b` of the river where the site has a crossing, else the plain one. It is `meta.name` (the old `T.name`); `grown.title_of` adds the scenario and seed. A culture without it keeps "River town 3". **What is grown** (`Farmland(planted="strips" | "trees", dry=..., wet=...)`, `Culture(farmland=...)`) goes to `meta.country`, which the viewer reads (`fields`, `dry_title`, `wet_title`). Both are in `describe`, in doc 7 and in `tests/author/hamlet.py`, for the authors of 4.9b.
> - **The dry valley** needs nothing more: `river.dry_valley()` has the old rock and the climate, and its earthquake is 5.4. **`waterside`** is left to 5.6: all three of its crafts weigh `landing`, which the harbour site brings.
> - **Numbers,** `try rivertown --seeds 1-3` to 1750: households 343, 323, 173 (345, 324, 172 before); tanners 12, 11, 6, dyers 9, 8, 4, smiths 9, 8, 4; work yards built with a craft's house 120, 127, 58; houses of brick / stone / timber in 1750 43/37/20, 34/48/19, 45/46/10; the town rules found nothing; 26.2, 25.2 and 17.1 s (25.6, 22.3, 16.1 before; the limit is 60). From `planning/reviews/phases-4-5/packs_49.py`, seeds 1 to 8, and the same without `trade`:
>
> | Seed | Half / nine in ten of homes within, at 175 homes | The same at 1750 | Lanes for frontage (pieces) | Streets widened | Without trade: at 175, at 1750, lanes, widened |
> | --- | --- | --- | --- | --- | --- |
> | 1 | 197 / 428 | 285 / 538 | 6 | 85 | 194, 250, 9, 50 |
> | 2 | 207 / 381 | 341 / 506 | 3 | 83 | 173, 217, 9, 47 |
> | 3 | 205 / 387 | 205 / 387 | 0 | 70 | 173, 164, 2, 27 |
> | 4 | 194 / 354 | 243 / 423 | 1 | 86 | 186, 209, 3, 44 |
> | 5 | 191 / 313 | 210 / 359 | 3 | 89 | 205, 189, 4, 43 |
> | 6 | 203 / 317 | 192 / 377 | 5 | 88 | 154, 163, 8, 35 |
> | 7 | 169 / 265 | 169 / 265 | 2 | 80 | 169, 169, 2, 36 |
> | 8 | 241 / 359 | 223 / 400 | 7 | 103 | 231, 223, 9, 48 |
>
> Before this task (seeds 1 to 3): 208, 221, 163 m at 175 homes; 253, 321, 163 at 1750; 8, 3, 4 pieces of lane; 52, 53, 26 widened. The old towns: 168 to 189 m at 175 homes, and 76 to 96 widenings of a grade (`web/`). **A finding: trade makes the arms longer.** It brings the widening of streets in line with the old towns, but it triples the travellers on the roads out of town, so `traffic` (0.4 for a home) favours the arms: half the homes at 1750 live a median 216 m from the heart with it and 199 m without, and the commune cuts 27 pieces of lane in eight towns with it, 46 without. It is the old rule and the old number, so it was not changed.
> - **How the new towns compare with the old in kind** (`report.py rivertown 1-8 --new`, beside `rivertown.html`). Plots: strips along the streets in both; the old towns have more plots behind the streets, round a market and inside a wall, which are events here (phase 5). Streets: the new towns are arms along the roads out with a few lanes; the old have a denser core. Their streets widen as often as the old now. Materials over time: alike (old at 1750 brick 31 to 44 %, stone 25 to 45 %, timber 24 to 31 %); timber is lower, for nothing burns yet. Rich and poor (`means` against the distance to the heart, Spearman, at 1750): +0.13, -0.16, -0.45 (4.5: -0.13, -0.29, -0.48); the richest fifth live a median 337, 229 and 140 m from the heart, the poorer half 180, 363 and 287 m. Without trade, seeds 1 and 2: +0.02 and -0.07. So the crafts, who give off nuisance by the river near the heart, and trade on the arms each draw the rich away from the heart; in seed 1 the rich live further out than the poor. The old towns keep no means; their floors fall with distance (-0.11 to -0.29). Not alike in kind for seed 1.
> - **Proposed, not done.** (1) The weight of `traffic` in land value (0.2, from 4.5) was derived from the traffic of towns without trade: a central street carried 2.5 more in log(1 + flow) than a central lane. With trade the arms carry more, so the same derivation would give less. It should be measured again before the market (5.1), and with 4.5's proposal that value falls from a busy point. (2) The lane still chooses its place by `near.heart` and depth and does not weigh steepness (the note after 4.4); not looked at here.
> - **Pictures:** `looks/crafts-1-1500-close.png` (`look rivertown --seed 1 --year 1500 --close`): crafts in blue by the river next to the heart and the church, with their work yards behind; and `looks/trade-2-1750-traffic.png` (`--seed 2 --field traffic`): the roads out are nearly as busy as the middle, and the houses stand along them for a kilometre.
> - **Kept towns** saved again: the name, the farmland and the words of the founding are new in all three; the traffic, grades and some houses differ from the first decades, for trade swells the traffic from 1000 and the crafts come.
> - **`describe`** is 7,465 words of 7,500.
>
> **`docs/redesign/`:** doc 7 shows `TownName`, `Farmland`, `WorkYard` and `Context(trade=...)`.
>
> **For 4.9b:** the Maghreb gives `TownName(parts=(("Ayn ",), ("ar-Rumman", ...)))`, `Farmland(planted="trees", dry="Olive grove", wet="Irrigated garden")`, and its context `trade`, for `medieval-maghreb.toml` has `trade.volume` (to 2.4). Its crafts with a `yard` take `WorkYard`; courtyard houses have no yard, and the old refused a `yard` there (`plots.py`), so it should be left out.
>
> **Not caught, and odd:** three of eight towns are called Aldhythe (twelve first pieces, four last): the old lists. The report's time line shows the key `parish.worship.told again` for a second church, not its words. A craft that moves into a house that stood empty builds no work yard, as in the old.

> **Handover, 4.9b.** The Maghreb pack, written twice from one brief (`planning/reviews/phases-4-5/maghreb-brief.md`): by a first author who saw only the commands, the examples and the sources, and by a second who knew the code. Each wrote a log (`maghreb-log-first.md`, `maghreb-log-second.md`). The second's pack is kept: the culture in `packs/cultures/maghreb/__init__.py`, the tradition `packs/traditions/islamic_town.py`, the context `packs/contexts/medieval_maghreb.py` and the scenario `packs/scenarios/medina.py`. The first's is kept for comparison, not imported, in `planning/reviews/phases-4-5/maghreb-first-pack/`. The towns of both are alike (homes 395/381/248 and 397/380/252, 36 to 46% on a dead end, the rules find nothing). The first had to leave out the ruler's lanes and rooms over lanes for time. One change to `common/`: `cut_lane.compare` keeps an answer for each home and lane, up to 8. Where both stumbled (a marked number in a sum; `unserved`, `serves`, `reach` and kinds of centre a pack makes; what a project costs in time), the format or `describe` is at fault: listed in the review page, for the lead to mend. The suq and shops, the wall and the events are phase 5. Medina seed 1 takes 62 s after 4.11, over the limit.

> **Handover, 4.11.** The first want that is always there: a house with no street in reach that leads out of the town wants a way out. Ported from `rivertown/losses.py` (`join`, `lay`, `give_up`, `REACH`) and `town.py` (`link`). The kernel and `model/` were not opened.
>
> - **The want** (`townkit/common/way_out.py`). `NoWayOut` lacks one whole way for each household whose lived-on plot has no street within `reach` (14 m, the old `REACH` and the rule's `FRONT`) among those that lead out: streets and market places that meet within 1 m, of which one comes within 8 m of the edge of the map (`led_out`, a view on roads and markets; the rule's `TOUCH` and `EDGE`). If no street leads out at all, as in the small test worlds, nobody lacks it. `Households.every_aim` gives it to every people (`households.way_out()`, aim `way_out`, patience 1 year: the guide in `Aim`). A pack can neither leave it out nor change it: its words and numbers are those of `WAY_OUT`. So the format is unchanged, and doc 7 too.
> - **The project** (`WayOut`). One option for each household that lacks it: its plot. In the act the way is planned anew, so a second household on the same cut-off street finds a way already laid and gives up. The way begins on the streets in reach of the plot and those that they meet, or, if there are none, on the edge of the plot; it is the cheapest way over the ground to the nearest street that leads out (`ways_from` from all these cells), with 3 more for each metre through a lived-on plot and 300 through a yard, a hall or a works (a cell further off, so that a step from cell to cell cannot clip a corner). It is smoothed, unless that cuts the corner of a yard. Plots in its way are cut back by `InATown.cut_through`, as for a lane, but not their own. It is laid in pieces of 110 m with grade 0. A plot whose street is gone faces the new one. **If no way can be laid** (over water, or costing more than `most`, 300 m of level going), the household leaves the town (`household.way_out.left`), as the old `give_up`; the plot stands empty. The old maker was "households together" after a loss; here it is the household that is cut off. **Taken, to confirm.**
> - **Back to field keeps a street that is a house's only way out** (`would_cut_off`, `BackToField.reach`). The note of 4.6 said a street is given up only if nobody walks along it; walks go over open ground too, so that does not prove it. A street given up mid-turn would be mended only in the next turn, and the rule counts the five years between. So the commune does not plough up a street that somebody needs to get out, which is also the old fault `abandoned` (`tests/known.py`).
> - **Numbers,** `planning/reviews/phases-4-5/ways_out.py`, to 1750. Houses that the rule `ways_out` finds without a way out, before and after: `rivertown` seeds 1 to 8, 0 and 0; `tests/packs/dead_end_town.py` seeds 1 to 8, 0 and 0. Nothing in today's towns cuts a house off, so no way was laid and the towns are the same. **A town where ways are lost:** `--floods` gives the river a flood that now and then takes a piece of the bank within 300 m of the ford (once in 40 years, 60 to 140 m by 25 to 50 m; made up, for the old town had none). Over seeds 1 to 8: 22 to 37 pieces of bank taken, 5 to 19 streets cut a town. Without the want (`--without`): 44, 1, 0, 0, 0, 5, 1 and 0 houses without a way out. With it: none in any; 3, 1, 0, 0, 0, 2, 2 and 0 ways laid, and 2 households of seed 2 left. `try rivertown --seeds 1-3`: the town rules found nothing; households 343, 323, 173 as before; 28.0, 25.9 and 17.7 s (26.2, 25.2, 17.1 before; the limit is 60).
> - **Kept towns** are the same: the want never arose in them.
> - **Picture:** `ways_out.py rivertown --picture 1 1750 --floods`, to `looks/ways-out-1-1750.png`: seed 1 with floods, whose river has eaten its banks by the ford; the three ways that households laid are red, on the west bank by the ford and south of it on the east bank.
>
> **Found, not mended:** `GroundChange._from` (`townkit/ground/ground.py`) fails with "Overlay input is mixed-dimension" when the sunk area meets the water along a line: `shapely.intersection` gives lines with the polygons. Seeds 2 and 8 with floods stopped on it. `ways_out.py` leaves such a flood out. The mend is to take `polygons_of` the intersection before the difference; it is outside this task's files.
>
> **For 5.2 and 5.8:** a gate, a home, a way round, a landing and a centre can be written as this one: a cause that measures the town every turn, a project that answers it, and an aim that `every_aim` gives every people. Compounds and halls that lose their way are not looked after yet: the rule `ways_out` asks it of them too. Their body would want it (5.8). The want is met in the same turn only when what cut the house off came before people looked round: nature, fire, the times. A people's own act that cuts off a house, as `BackToField` could have, is mended in the next turn.
>
> **Not caught, and odd:** a way out is laid where the river has just taken the bank, and a later flood may take it too; then the household lays another, with no memory of the first (seed 7, a way of 1520 taken in 1710, while it was tried). A way out may cut the plots of neighbours, who then want a house again. Nobody pays for it.
>
> **Handover, 4.10.** `tests/sense.py` judges the towns of the new generator: `python tests/sense.py rivertown 1-8 --new`. Nothing of the old judgement changed; `read`, `judge`, `verdicts` and `table` serve both. Nothing in `townkit/` or `packs/` changed, so the towns are the same.
>
> - **How** (`new_views`, `new_agent`). A `Watcher` sees every choice that was carried out: the options left to the chooser (open to him, and with what `only_where` asks), and each field at each as it was weighed (`best.scores`). The agent is the craft of a `FindHome` aim (`home.tanner`), or the sort if there is none (`household`), or the name of a `FoundCompound` (its title if it has none: `church`). Each choice adds its options as columns of one table, so chance draws one of what was left that day, for each place, as the old tool does. Columns that are not fields (`taste`, `price`) are not needs. A weight that differs between choosers (the lean of rich and poor) is read in the direction of each one's weight, with the mean size as its weight. Pull is the weight times the spread over all that was offered, where the old took the plots of the town.
> - **Not the saved file.** It keeps no list of what was left, and only two fields, as coarse maps. So the tool grows the town itself, as it does for the old generator. **Taken, to confirm,** in the review page: the fields are read when the place is chosen, not at the end. Nothing of the agent's own doing need be taken out; what the town did round it later is not seen.
> - **Verdicts, seeds 1 to 8** (table in `planning/reviews/phases-4-5/README.md`): household, tanner, dyer and smith yes in both scenarios; the river church unclear, as in the old; in the medina great mosque and hammam no, as in the old, and **mosque and funduq no, where the old said yes**. Compounds choose among 1 to 37 sites, and the price of the houses they must buy decides half the choices. The packs were not changed. `tests/known.py` lists them in `SENSELESS_NEW`; `pytest --full` holds seeds 1 to 3 of both scenarios to it (`test_new_agents_beat_chance`), and the quick set has a test on the hamlet.
> - **Left out:** `--dull` for the new generator; sense in `try` (the note of 4.0), for `townkit/author/` was another agent's meanwhile. Shop trades, for neither pack has shops yet.
>
> **Mended after 4.9b: the format, and speed.** What the lead mends from the two authors' logs of 4.9b ("Writing a pack", the last line), and a pass on speed. No town changed: medina seeds 1 to 3 and river seeds 1 to 3 are the same files, byte for byte, before and after, and `tools/compare.py --new` says the kept towns are the same.
>
> - **A marked number can be reckoned with** (`Marked` in `kernel/params.py`). `guess(5) / (chance * serves)` gives a `Marked` again: a guess if either was one, with the sources of both. A parameter set to it takes the value and the mark, so `describe --guesses` still lists it. `float(...)` and `int(...)` give the plain number; comparisons give a plain answer. A marked pair cannot be reckoned with, and says so: "reckon with plain numbers, and mark what comes of it: guess(a * b)". Chosen over a named way to take the value, for it keeps the mark, which is what both authors wanted: a tradition can work out a patience from a culture's sourced `serves`. The kernel change is the arithmetic of `Marked`, and nothing else.
> - **`unserved` says what it means** (`common/found_compound.py`): the first of `centre_of` is the kind counted; unserved are those beyond `serves` (160) for each centre that stands, or beyond `reach` (800 m) on foot, whichever are more; the lack is in so many `serves`, so `patience` is the wait when one centre's worth is unserved. **New: `most`**, how many of the kind may stand (no limit). `unserved(great_mosque, most=1)` is one for the whole town, without `serves=100000` and a reach beyond the map. The medina still says it the old way, for its towns were to stay the same; the pack can move to `most=1` with the next change that may change its towns. "A centre of no kind" now says what to do: give `centre_of=(FAITH,)` or a `CentreKind` of the pack's own, and names the compound's title. `describe`'s "Kinds of centre" says a pack may make a kind, and how `centre_of` and `unserved` use it.
> - **`describe`** lists a pack that is a folder by its `__init__.py` (`packs.cultures.maghreb`), with the first paragraph of each pack. The packs are not counted against the word limit, for they grow with every pack: 7,471 words without them (limit 7,600), some 320 with them. The introduction says that a marked number can be reckoned with, and that a culture hands a tradition what is of its region by keyword.
> - **`try` says what costs time:** "Seconds spent, the 12 that cost most", by want (seeing what is lacked, or doing it: options, scores, acts) and by part of the turn (nature, looking round, writing down); the rest and beginning the town on the last line. The `Watcher` is told by three new methods (`looked`, `spent`, `turned`), called in `model/turn.py` and `want_of`. A view that is worked out when first asked for counts for whoever asks first.
> - **Speed** (profiled with cProfile, medina seed 1). Four changes, each in one place:
>   1. The free lots: `Cuts` in `common/plot_form.py` keeps what was left of each lot and the room round each lasting thing, and cuts a lot again only if it, or the shapes that cut it, are new objects. `open_lots` took 5.6 s in 120 times, and now 1.0; `free_lots` 3.4 s, now 1.3.
>   2. The ways to each kind of centre (`Walking.ways_to`) are not worked out again when the cost of walking and the starts are those of the last time, as when a street is only widened. Some 40% of them were.
>   3. The turn asks "does the want still hold?" before going on with works only of a want whose project is a works (`LongProject`). It asked it of every want, and did nothing for the others. A cause cannot draw, so asking less changes nothing.
>   4. `protect` (the kernel's lock on what a view answers) returns at once for a record, which it never looked into. An index of thousands of buildings was walked through each time.
>
>   Seconds of `try`, before and after, in one run each: medina 58.9, 54.4, 40.0 and now 46.3, 45.7, 31.7; rivertown 25.8, 24.8, 16.9 and now 21.5, 20.2, 14.1. Where the medina's time goes now (seed 1): looking round 9.3 s (the ways to five kinds of centre, the walkers, land value), the dead end's and the commune's lane seeing what is lacked 6.6 and 4.8 (each plans the lane it would cut), finding homes 5.2, building houses 3.4.
> - **Not done, for the next review:** see the review page.

> **Handover, the end of phase 4.** The "done when" of the phase, held against batches of eight towns of each scenario. No town changed: `compare.py --new` says the kept towns are the same, and the medinas of seeds 1 to 3 have the same homes as after 4.9b. Nothing in the kernel or `model/` changed.
>
> - **Batches.** `python tools/report.py rivertown 1-8 --quiet` (new option) grows the old towns with no events (`grow.quiet`, which empties the events of every people), to `rivertown-quiet.html`, beside `rivertown-new.html`; the same for `medina`. The numbers that the pages do not give are made by `planning/reviews/phases-4-5/end_of_phase_4.py SCENARIO 1-8` (both generators; `--keep DIR` saves the towns). Floors stand in for means, for the old towns keep none. Medians of eight towns, old against new:
>
> | | river, old | river, new | medina, old | medina, new |
> | --- | --- | --- | --- | --- |
> | households at the end | 269 | 212 | 333 | 284 |
> | median plot, m2 | 348 | 358 | 128 | 125 |
> | street a home, m | 24.6 | 21.1 | 17.2 | 16.4 |
> | lanes, share of street length | 0.34 | 0.07 | 0.45 | 0.36 |
> | half the homes within, m | 225 | 213 | 132 | 129 |
> | materials at the end | brick 47, stone 30, timber 23 % | 47, 31, 22 % | brick 72, earth 20, stone 9 % | 70, 18, 12 % |
> | mean floors | 1.68 | 1.74 | 1.73 | 1.75 |
> | floors against land value | +0.36 | +0.40 | +0.29 | +0.25 |
> | floors, dear quarter / cheap | about 2.05 / 1.36 | 2.15 / 1.30 | 1.95 / 1.42 | 1.92 / 1.51 |
> | floors against distance | -0.20 | -0.08 | +0.18 | -0.02 |
> | land value against distance | -0.49 | -0.22 | +0.02 | -0.56 |
>
>   Materials at a third and two thirds of the time are as close (river 1250: timber 96 / 94 %; 1500: 58 / 55 %). **Alike in kind:** plots, materials over time, floors, the rich on dear land, the medina's compactness. **Not alike:** (1) the river towns have a fifth of the old share of lanes. Many old lanes have no house on them (the old code kept every lane it cut; 4.6 gives up such lanes), but the old towns also fill in behind the heart, where the new grow long arms on the roads (row 393's finding, made larger by trade, 4.9a). (2) In the new river towns land value follows the long streets more than the heart, so the rich sort by value as before but hardly by distance. (3) In the old medinas value does not fall from the heart (+0.02) and floors rise outwards; in the new it falls clearly (-0.56). (4) The new river towns' crafts gather at the crossing; the old ones stand along the streets by the water.
> - **`ways_out`** finds nothing in any of the 16 new towns (`tests/rules.py` on each), nor anything else.
> - **Sense.** The old `found` and `FoundCompound` are the same: both score every lot along the streets, try the best first (400 at most without a yard; the old tried all with one), and take the best score less `price` times the plots lived on (the old `buys.price`, with the same numbers). So it was a true port. What differed was the judge: 4.10 set a compound beside its options, which are only the sites laid out before the loop stops (1 to 37), and these are the best by the fields already. The old tool set it beside every lot along the streets. `tests/sense.py` now does the same for a compound (`FoundCompound.options` is wrapped while the tool grows a town, and the fields are read at every lot, before the act); `FoundCompound.places_of` gives those places, split out of `options` with no change to a town. **Verdicts, seeds 1 to 8: every agent of both scenarios beats chance**, the river church too (unclear before, and in the old), and the great mosque and the hammam (no in the old). Over seeds 1 to 3 the great mosque is unclear (3 places). `SENSELESS_NEW` in `tests/known.py` is empty.
> - **The code** (`planning/reviews/phases-4-5/code_count.py`, in the parts of `trials.py code`). What the towns need, `ground`, `model` and `common`, is 31,235 parts; with the packs 35,403. What it replaced of the old: every method of `Town` but events, walls, losses and nature, with what phase 4 ported of the other files, 15,983 (of 31,731 in all; the loader, `mechanisms` and `roles` are left out on both sides). **So 1.95 times without the packs, and 2.22 with them.** R3.d counted the packs in (1.8 then), so by its measure the line is crossed, and the plan says stop and simplify before phase 5. The kernel is 5,672 and the author tools 9,954 besides. Done here, with no town changed: one `largest` in `ground/shapes.py`, in place of seven copies (70 parts). The rest is not small, and is listed for the user in the review page. **The lead holds this stop.**
> - **Smaller things:** the report's time line shows the title of an event whose id is a reason key (a pack's "Another is founded"), not the key in words.
>
> **Measured:** `try rivertown --seeds 1-3`: 343, 323, 173 homes, 21.7, 21.5, 15.2 s; `try medina`: 395, 381, 248, 48.0, 43.7, 32.2 s; the rules find nothing. The quick set: 1963 passed in 118 s. Old towns without events: 290, 299, 285, 304, 104, 233, 254, 211 (river); 351, 359, 346, 362, 191, 304, 319, 282 (medina).

> **Handover, Simplified before phase 5.** The stop that the count asks for (row 388), held by the lead. No town changed: `rivertown` and `medina` seeds 1 to 3 and `tests/packs/dead_end_town.py` seeds 1 and 2 are the same byte for byte as before, and `compare.py --new` says the kept towns are the same. Nothing in the kernel or `model/` changed.
>
> - **One way to lay a way: `townkit/common/lay_way.py`.** `LaysWay`, a project that lays a way to a street, holds what the lane and the way out shared: the numbers `plots`, `gone_round`, `most`, `trim`, `bend`, `cut`, `piece`, `takes` and the rule of what is hit; what a metre costs in a part of the map (`cost`: the ground, more through plots lived on, `gone_round` through what it goes round, with a margin); which end is cheapest, or why none will do (`nearest`); the line back to where it began (`path`); and laying it, with the plots under it cut back (`put_down`). `GONE_ROUND` (yards and halls), `in_the_way` (what stands of some kinds, with ground kept for a works, in an area or anywhere) and `cells_under` are there too. `CutLane` and `WayOut` build on it, and keep what is their own: where a lane may end and what it opens, walls, the far side, what stands apart; which streets lead out, and where a way out begins. A lane is laid by the hook `CutLane.cut_along`, so `DeadEnd` writes only how it is laid (one street, owned, round the plots), and no longer copies `carry_out`. `WearRoad` shares `in_the_way` and `road_net` (`lay`, `smooth_line`): it goes between two places outside, over the roads there are and round all that stands, so its cost and its line are its own. `point_on` (the point of a line nearest a place) is in `road_net`. `PlotForm.still_free` uses `in_the_way` too. The wall (5.2) should build its ring street and gates on `LaysWay`.
> - **Other repetition.** Looked for by two scripts, of like statements and of like functions, over `ground`, `model`, `common` and the packs. What they find is data (the declarations of numbers, the crafts of the two cultures, one inner function beside the view that wraps it), not logic written twice. `vulture` finds no dead code but kinds kept for phase 5 (`Quay`, `Postern`, `Ruin`...). So nothing else was done. `shops.py` was left, for 5.1.
> - **The count, before and after** (`planning/reviews/phases-4-5/code_count.py`): `common` 21,862 to 21,815; the packs, but for sites, 2,707 to 2,677. What the towns need is 31,235 to 31,188 without the packs and 35,403 to 35,326 with them, so **1.95 and 2.22 times before, 1.95 and 2.21 after**. The three ways and what they lean on (`cut_lane`, `way_out`, `wear_road`, `road_net`, `plot_form`, `dead_ends`) were 6,144 parts and are 6,067 with `lay_way` (329). The review page guessed 600 to 900: the three shared less than their size suggested. Their numbers and their steps looked alike, but each costs, begins and ends in its own way, and the ground under it and the plots cut back were already in one place (`Ground.cost`, `InATown.cut_through`, `lay`). The line of row 388 is still crossed. What is large is not repeated: households, causes, crafts and compounds, which the old code did in fewer words or not at all, and the packs, which do the work of the old TOML files. For the user.
>
> **Measured** (the same machine, before and after): `try rivertown --seeds 1-3`: 343, 323, 173 homes; 23.6, 24.3, 15.1 s before, 23.0, 20.5, 14.3 s after. `try medina`: 395, 381, 248 homes; 50.7, 43.1, 32.6 s before, 50.6, 43.1, 32.4 s after. The rules find nothing. The quick set: 1971 passed in 130 s (6 new tests in `tests/common/test_lay_way.py`, on hand-made worlds).

> **Handover, 5.1.** The great works of the old events, as wants of the bodies that made them, with the old dates given. The wall is 5.2.
>
> - **Three long projects**, each begun in one act and built in parts (`LongProject`, 3.4). `Stronghold` (`common/stronghold.py`): 500 points round the heart at `away`, on the heart's side of any river (dry too), `bank` from water, `clear` of streets, yards and halls; weighed by height, slope and distance as the old score was. Begun: the ring is cleared (`InATown.cut_through`), the way up is routed from the gate to the nearest street over the ground (dear through lived plots, very dear through yards) and laid, and the `Hall` is added; then one `CompoundBuilding` a part, each in its `years` (new on `CompoundBuilding`). `OpenSquare` (`common/market_place.py`): the old octagon along the road nearest the heart, minus water and compounds, cleared, with a street round it inside its edge (`Market.ways`); one act. `BuildBridge` (`common/bridge.py`): at a crossing over water, an arch each `span` metres, each in `each` years; the `Bridge` is added with the last arch. The suq is the `ShopStreet` of 4.7.
> - **What counts is what is whole.** `none_stands` and `finished` count only finished works. A walker waits at no crossing that a finished bridge meets (`Walking.cost`). The travellers whose roads go over water within the crossing's breadth of the new bridge have their pull multiplied by its `traffic` on every road (`wear_road.take_the_bridge`), and a journey across the river laid later is multiplied by the bridges that stand (`over_bridges`).
> - **What a work draws** (`Draws`, `common/arrivals.py`): the old `attract`. A `Hall`, `Market` or `Bridge` with `draws` adds `min(households, per_year x years since it was finished)` to the view `drawn`; the `Measures` handed to the times carry it (`Measures.drawn`, model), and `Arrivals` brings in as many more. This is against the letter of row 385 (the times see only how many households there are): for the user, in the review page. `tests/model/test_times.py` says so.
> - **`Given.odds`** (model): the share of towns in which it is wanted at all, drawn by its own name apart from the date. Never is the year `NEVER`.
> - **Kinds:** `Landmark.ways` (streets laid to reach it, kept from `BackToField` while it stands), `Landmark.draws`, `Bridge.traffic` and `Bridge.draws`; `Draw` is the pair. The picture draws halls as yards with their name, and bridges as wide roads.
> - **The packs.** North-west Europe: the ruler's aims `seat` (hall), `market` and, at a crossing of a river, `bridge`, with the old words, dates (1060/50, 1120/70, 1170/80), odds (0.93, 0.92, 0.9), households (10, 28, 40), draws (35 at 0.4, 80 at 0.5, 70 at 0.5) and a patience of 5 / chance (42, 50, 50). The Maghreb: a body `waqf` ("the endowment of the great mosque"; the tradition's `endowment` keeps the baths and the funduq) with the suq and `LetShops` of the five old trades, `congregation` from the great mosque; `governor` with the kasbah (four corners, earth); `ruler` with the bridge (Fez, 1037 to 1049). Durations: keep 8 years (Orford, as cited), hall 2, stables 1; kasbah 3, 2, 1; 1.7 years an arch (Old London Bridge). All guesses.
> - **Mended:** `would_cut_off` keeps a street that another street needs to lead out, and `BackToField` asks it again when it ends a street. Before, a dead end laid in a turn could hang from a street that went back to the groves in the same turn (rule `ways_out`, medina seed 1, 1295).
> - **Tests:** `tests/common/test_great_works.py`, on hand-made worlds: a stronghold begun with its ring and way up and counted only when its buildings stand; nothing lived on left in its ring; a market place at the heart with its street round it; what it draws, from when; newcomers for what is drawn; a bridge in arches that takes the wait off and multiplies the travellers only when whole; odds that move no date. `describe` lists `LongProject`, the three projects, `Draws` and `none_stands`; its limit is 8400 (was 7600).
> - **Not done, and why** (the review page has the rest): value from a busy point (4.5) does not follow plainly from the market, which opens at the heart; building in the market place, splitting near the market and shops for north-west Europe are proposals. The market does not change phase 4's finding: lanes are 10 to 18 % of the street length in seeds 1 to 3, and seed 1 keeps its long arms.
>
> **Measured:** `try rivertown --seeds 1-3`: 527, 509, 358 homes, 31.0, 32.2, 22.7 s. `try medina`: 565, 548, 343 homes, 67.1, 84.8, 37.4 s, over the 60 s limit for two seeds: the towns are 40 % larger, and the dead end and the lane looking for what is lacked cost most. The rules find nothing. `compare.py --new`: the three kept river towns changed, on purpose (the hall in 1110 and 1025, bridge and market by 1200 in seeds 2 and 3), and are written again; seed 2 is 144 KB now, so a kept town may be 150 KB (was 100). The quick set: 1985 passed in 142 s.

> **Faster after 5.1.** No town changed: medina seeds 1 to 3, rivertown seeds 1 to 3 and the dead-end town (`tests/packs/dead_end_town.py`) seeds 1 and 2 are the same files, byte for byte, before and after. Profiled with cProfile, medina seed 2 (143 s under the profiler, 123 after). Most time went to lanes that are planned and not cut: the dead end and the commune's lane plan each lane they would cut, to see what is lacked, and some nine in ten of the plans fail. Two changes, each in one place:
>
> 1. **What a lane would cost** (`LaysWay.cost`, `common/lay_way.py`): the cells under each plot and yard that a lane goes round are kept for each shape (`cells_inside`), for shapes are kept from turn to turn, and are put in the window of the lane in one step. They were found again for every lane planned: 7.6 s in 3562 plans, now some 2.
> 2. **Where a lane may not end** (`CutLane.kept_off`, `common/cut_lane.py`): what stands for long, yards, halls and what stands apart is a view of its own, for each lane, worked out again only when a compound, a hall, a market or a wall changes. It was worked out for every lane planned: 5.4 s. Ground kept for a works is taken off apart, for it changes with the year.
>
> Seconds of `try`, before and after, in one run each, on a machine shared with another agent: medina 71.2, 85.6, 41.5 and now 66.3, 79.1, 36.9; rivertown 30.2, 33.5, 23.0 and now 28.3, 30.1, 21.3. The medina is still over the 60 s limit for seeds 1 and 2. Where its time goes now (seed 2): looking round 11.6 s, the dead end seeing what is lacked 13.6, finding homes 8.8, the commune's lane seeing what is lacked 6.9. What could go next: the dead end could ask first whether a lane would cut into a plot, which is why most of its plans fail, before it routes one.

> **Handover, 5.2.** The town wall of the old events `wall` and `unwall`, as wants of the ruler, raised a stretch at a time.
>
> - **`Enclose`** (`common/wall.py`), a long project. The line is the old one (`round_houses`, `wall_round`): round the houses on the heart's side of the water that are nearest on foot, `takes_in` of them, with the heart and halls and markets near them, rounded, cut into corners, ending short of the water and the map, and going round any yard it would cut. If no line will do it takes in fewer, down to `at_least` (left open: none fewer). It needs two streets to cross it. Begun: the ground along the line is kept (`keep`), and the line is cut into stretches of `stretch` metres, each built in `each` years (`RaiseStretch`): the plots under it are cleared (`clear`), the `Wall` is added (with `keep`, `encloses`, the ground it goes round, and `postern`, what a small gate in it is called), and each street that crosses it gets a way through. A gate on a road that travellers take and that has a grade, or on the first two streets, `apart` metres from another gate, named `gate.format(place=...)` after the way in that lies most nearly the way it faces from the heart; a postern on any other. The last stretch tells "closed", with `{gates}` and `{inside}`.
> - **What counts is a closed wall.** `none_stands(Wall)`, and the fields `wall.inside` and `wall.outside` (the old `inside_wall` and `outside_wall`, `WALL_FIELDS`) count only a wall whose works is finished. A stretch stands in the way as soon as it is up.
> - **Where a wall is in the way** (`common/barriers.py`): the view `walled`, the cells of all walls, which meet side by side (`side_by_side`: a cell more wherever two that follow each other touch only at a corner), open within `OPENING` (1.5 cells) of a gate or postern. `Walking.cost` puts `wall` (4000, the old cost) on them; `LaysWay.cost` its `gone_round` (300, the old cost of a link through a wall); `CutLane.lane_cost` its `wall` (4000; it marked the line with no care for corners before); the way up to a hall cannot cross one. A stronghold keeps clear of a wall as of a road.
> - **A street that meets a wall has a gate.** Whoever lays a way through a wall opens a postern at once, in the same act (`break_through`, called from `road_net.lay`), for the rule `gates_in_walls` asks at the end of every turn, and a want waits a turn. The standing want is `OpenGate` with `ungated_streets`: a postern for any crossing that is left. In the towns of seeds 1 to 3 it was never wanted, nor was a postern broken later: lanes go round a wall, at 300 a metre. The old fault `gate` (`tests/known.py`, no gate within 45 m of another) has no place to come from: a crossing nearer a gate than `apart` gets a postern. `known.py` is of the old towns, and is not changed.
> - **`TakeDown`** (a `LaysWay`): the stretches and their gates end, and a ring street is laid on the line, smoothed (`bends` tried in turn so that it clips no yard nor the river), with the plots under it cut back (`width`), marked `ring`, and with `draws` (the old `attract`, 95 households at 1.1 a year) on its first piece: `Road.draws` is new, and `Road` is in `DRAWING`. It tells "{outside}% of the houses were already outside". The field `ring` (`OnRing`) is 1 for a place that faces a ring street.
> - **Model:** two small conditions in `model/causes.py`, `below(name, limit)` and `stands(kind)` (a finished thing of a kind stands). **Kinds:** `Wall.keep`, `Wall.encloses`, `Wall.postern`, `Road.draws`. `PlotForm.room_of` honours `Wall.keep` as `Road.keep`. The picture draws walls, open at their gates.
> - **The packs.** North-west Europe: the ruler's aims `wall` (`above("wall.worth", 0.5) & at_least(households, 90) & none_stands(Wall)`, 1220, spread 80, odds 0.78, patience 125: 5 / 0.08 for a lack of 2 while walls are worth 1), `gate` and `unwall` (`below("wall.worth", 0.5) & stands(Wall)`, odds 0.75, patience 62.5), with the old words; stone, 150 m a stretch in 3 years (a guess); needs `wall.inside` 0.45, `wall.outside` -0.25, `ring` 1.6. The Maghreb: the ruler is there in every town, with `wall` (80 households, 1070, spread 60, odds 0.85, patience 42) and `gate`, and the bridge only at a crossing; rammed earth, 1.5 years a stretch (the Almohad walls of Fez took some ten to twenty years for a long circuit; a guess for a small one); needs 0.5 and -0.3; gates "Bab {place}". The old `latest` year is not ported: a want has no last year. The Maghreb's `rewall` and the conquest that takes walls down are 5.9b.
> - **Tests:** `tests/common/test_wall.py`, on the hand-made valley: cells side by side; a wall dear to walk through but at a gate; a wall that goes up a stretch at a time and counts only when closed; a way through for every street that crosses it, two gates and a postern; a street laid through it with a postern in the same act; a street put across it by hand, then a postern from the standing want; the wall taken down and a ring street on its line that draws. `describe` lists the three projects and three causes; its limit is 9100 (was 8400). `tests/test_tools.py::test_a_page_for_new_towns` asked that the new towns tell no events, which has not held since 5.1; it now asks that they are the pack's.
> - **Event for event** (`planning/reviews/phases-4-5/walls.py`; old first). River: seed 1 walled 1280, down 1615 / begun 1190, closed 1210, standing; seed 2 1180, down 1635 / 1180 to 1200, standing; seed 3 none / 1420 to 1450; seed 9 1290, standing / 1445 to 1475, down 1620 with 1666 m of ring street. In seeds 1 to 3 the new `unwall` was drawn never (odds 0.75), by chance. Lengths 1111, 1234, 1128 m / 1045, 981, 1696; gates 2, 2, 2 / 2, 3, 3; posterns later 6, 4, 1 / none. Medina: seed 1 1115 / 1120 to 1125; seed 2 1040 / 1070 to 1075; seed 3 none / 1110 to 1115; 808 to 1875 m / 619 to 958 m.
> - **Does the wall make the river towns more compact? No.** Half the homes live within 357, 357 and 238 m of the heart, against 265, 295 and 243 without it (nine in ten: 646, 662, 443 against 558, 578, 432); medina 184, 265, 155 against 181, 177, 138. The wall goes round the town of about 1200, which fills by 1300; then lanes do not cross it, and a walk from outside goes round to a gate, so newcomers settle along the roads beyond the gates. In seed 1 a fifth of the homes are inside in 1750. Not tuned toward.
> - **Not done:** a wall that the river cuts in two pieces is drawn as its longest piece, as the old one. The old latest year of a wall. The Maghreb's second wall and the conquest (5.9b).
>
> **Measured:** `try rivertown --seeds 1-3`: 527, 508, 356 homes, 27.3, 33.2, 21.9 s. `try medina`: 565, 547, 338 homes, 62.8, 59.2, 36.3 s, a little over 60 s for seed 1. The rules find nothing (before `break_through`, medina seed 2 had a street through the wall without a gate for one turn). `compare.py --new`: river seeds 1 and 2 changed, on purpose (walls begun in 1185 and 1175), and are written again; seed 2 is 151 KB, so a kept town may be 160 KB.

---

### Phase 5: great works, nature and the times

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 5.1 | Works of a body of people, as *given* wants at first: a stronghold, an open square, a market street, a bridge at a `Crossing`; travellers who have a way and take the new bridge | L | 4 |
| 5.2 | The wall: `enclose`, gates, the wall coming down and the ring street. The standing want: a street that people use and that meets a wall wants a **gate**. The cells of a wall must meet side by side, or walkers slip through the corners (2.3) | L | 4 |
| 5.3 | Told acts: titles and notes with facts, the words when nothing was hit, the closing question; labels on the time line that give way to others, and which pack an event is from | S | 5.1 |
| 5.4 | Processes of harm: fire (a process that starts and spreads, and stops at a town wall; holders who want to rebuild), storm, earthquake | M | 4 |
| 5.5 | Shocks from the times: plague (who is hit goes by exposure); households that leave | M | 4 |
| 5.6 | The harbour site: the coast, shelter, the sea bed, `Shore` and landings; silting and the sea taking land, as processes | L | 2 |
| 5.7 | Ground gained and lost, in the kernel: what stood there ends, and nothing more | M | 5.6 |
| 5.8 | Standing wants after a loss: a home, a way round, a landing, a centre. They take the place of `losses.py` | L | 5.7, 4.11 |
| 5.9 | The quay; trade by sea; access by each way in | M | 5.6 |
| 5.9b | The conqueror, as an actor (R3.b, row 386). The context says that an army is about, as a condition. The conqueror wants no walls that others could hold, and takes them down, for a reason of his own | M | 5.2, 5.5 |
| 5.10 | The packs whole: the four scenarios `rivertown`, `harbour`, `medina`, `medina_harbour` | M | 5.1 to 5.9b |

**5.1.** Each event of today becomes a want of the body that made it, with its date given, and its verb a project. No date is moved to a cause yet; that is phase 7. So the towns of this phase can be laid beside the old ones event for event. The given date is that of the founding act; a long work ends later than in the old towns.

**5.1 and 5.2. Great works go up in steps.** Each has a duration, researched or marked as a guess. The wall is raised a stretch at a time, each with its gates, and protects as a wall only when it closes. There is no money in the model until phase 7. Until then a works stops for plainer reasons: its cause is gone (the threat has fallen), its holders are gone, or a plague, a fire or the sea has struck. What stays of a works that stopped must keep the rules too.

**5.4 and 5.6.** A process is handed the ground only. Fire is the one that sits on the line: it spreads through what is built. It is handed the *fabric* (what stands, and of what), as `wear` is, and still no people and no values. This was agreed at R3.b (row 385).

**5.8.** The measure of this task is what it removes. Today's faults `gate`, `emptied`, `rerouted` and `abandoned` (`tests/known.py`) should not be mended one by one: they should have no place left to come from.

*Done when* the four scenarios grow whole for seeds 1 to 8; `tests/rules.py` finds nothing in any of them, with **no list of known faults**; a town that loses its market place to the sea moves its centre, joins its streets and houses its people with no code that says "after the sea"; and batch reports are laid beside the old generator's.

> **Handover, 5.6.** Made: `packs/sites/harbour.py` (`Coast`, `green_coast`, `dry_coast`, and the processes `Silting` and `SeaTakesLand`), `packs/traditions/waterside.py`, the coast in `packs/cultures/northwest_europe.py`, and the small scenario `tests/packs/harbour_town.py`. In `townkit/ground`: the feature `Landing` and the capability `LANDING`, `Ground.settle` and `Ground.inland`, and `first` for `lines_at`. In `townkit/common/fields.py` the field `landing`. Tests are in `tests/packs/test_harbour.py`, `test_harbour_as_before.py`, `tests/ground/` and `tests/common/test_fields.py`. The kernel and `townkit/model` were not opened.
>
> - **The coast is the old one, to the last bit**, for `harbour` and `medina-harbour`, seeds 1 to 8 (`test_harbour_as_before.py`, all with `--full`): water and its outline, flood land, rock, wood, roughness, slope, cost, hauls, the height of the land, the landing, the way inland and the start. Under the water the elevation is the bed, from the old `level`. A few cells of the drawn land lie in the water and keep their height (0 to 19 in seeds 1 to 3), and some 40 to 60 of the drawn sea are dry and lie level with it; neither changes the slope. **Not equal: the ways in by water**, drawn from the site's own stream.
> - **The parts** are those of the river: `Coastline`, `SeaBed`, `Heights`, `Landings`, `Shelter`, and `Rock` and `Cover` taken from `packs/sites/river.py`. Every number is the old one, marked a guess.
> - **The landing is a feature of the ground**, with its place on the edge of the water and the way inland. It keeps to the edge: where the shore moves it goes to the nearest place on the new one, as the old landing did while there was no quay. The quay of 5.9 is a record, and the landing in use is then where the quay is. The field `landing` (old numbers) reads the features, so 5.9 adds the quays to it.
> - **The sea bed rises by `Ground.settle(bed)`**: a new bed under the water, which stays where it is. What comes up is then made ground with `raise_`. So a process makes two changes in a turn, and the second starts from the first.
> - **Silting** comes to half the bays (old odds 0.5), and begins by a chance of 0.05 a year, between `earliest` and `latest`, which the scenario gives (the old event's years). Every 20 years the bed rises by `metres x 20 / years`, a fifth of that in open water. What comes up is marsh, 0.3 m above the sea, and is raised dry, to 1 m, 60 years later (the old `drains`). Held against the old silt over 160 years, seeds 1 and 3: the shore differs by less than 300 m2, and by up to 7 cells.
> - **The sea takes land** on a fifth of the coasts (old odds 0.2), once, by a chance of 0.03 a year: a lens 150 to 280 m long and up to 35 to 65 m deep, sunk 1.6 m, chosen along the shore by how open the water is over how high the ground. The old `weak_shore`, with its smoothing written again in the pack.
> - **Mended:** `GroundChange._from` failed with "Overlay input is mixed-dimension" where the area met the water along a line (4.11). It drops the lines first. Test: `test_an_area_over_the_river_that_meets_the_lake_along_a_line`.
> - **The culture on a coast** did not fail. Ported from the old `[on.sea]`: merchants, fishers and shipwrights by way of `waterside`, the tanner keeping from the landing, the words of the founding and the endings of names (`-mouth`, `-haven`). Fishers' and shipwrights' lanes have the margin of the culture's own crafts, 0.
>
> **What the next tasks should know:**
>
> - **5.7:** a silt change gives `gained`, then a change with nothing gained when the marsh dries. `NewGround.dry` is not set yet: the year is `start` + `Silting.dries`. The act of `settle` moves no ground that anyone stands on.
> - **5.9:** the quay needs the best landing near the last one. `Landings.best` scores the whole shore; give it a `near` and `within`, as the old `landings(near, within)`. The old `reach` goes by how far it is to deep water: `distance_to` of the water deeper than `Landings.deep` (`water_level - elevation`). Places overseas, their names (`Varrenholm`, ...) and their weights by sea (1.2 to 2.4) are not ported: ways in by water take a name from `nearby` and the weights by land.
> - **5.4:** the storm needs `exposed` (old: near the water and low), which is not ported.
> - **The saved file has no sea.** `land_rows` tells a river only, and the old file had the sea as records, with the depth of the bed (`depth`). So the web viewer shows no water for a coast; `look` does. For 5.7 or 5.10.
>
> **Measured:** making the land 0.7 s (old 0.95). Nature in a town of 600 years 2.5 to 2.8 s, most of it the shelter, worked out anew at each rise. The small town grows in 26, 28 and 11 s (seeds 1 to 3).

> **Handover, 5.7.** Made: the sea as records, `the_sea_as_found` and `chart_the_sea` in `townkit/common/consequences.py`; the bed of the sea for the viewer, `SeaBed` in `townkit/common/charts.py`; `dry` on `Ground.raise_` and `GroundChange`; `water_name` on `Land`. Tests are in `tests/common/test_sea.py`, on the hand-made island. The kernel and `townkit/model` were not opened.
>
> - **Most of the task was there already.** `InATown.ground_moved` (3.5) moved the ground, recorded what was lost and gained, and ended what stood on lost ground by the rules of `consequences.py`, in an act whose source is the process and whose reason is its `because`. 5.7 adds what the old `gained`, `losses.take` and `shore.chart` did besides, and nothing that mends.
> - **The sea is records**, as in the old file: kind `sea`, title the site's `water_name` ("The sea"). The first are made before the travellers come (`begin`), by the process `the sea`, "As the first people here found it" (`sea.found`, a default sentence). Each move that loses or gains ground ends them and makes the new ones, which replace them. A move of the bed alone (`settle`) leaves them. Only a ground with a `Shore` has them: a river keeps its `river` rows.
> - **The bed is a row** `depth`, as the old file had it: at each turn in which the ground moved, one sign a point on the grid of the maps, 0 to z for 0 to 9 m. The web viewer reads both as it did the old harbour's. I have not opened it in a browser.
> - **New ground keeps the year it dries.** `raise_(..., wet=True, dry=year)`; the ground does not dry by itself, so the process says when it will. `Silting` gives `year + dries`. The draining itself is the later `raise_(wet=False)`, as before.
> - **Ported:** pieces of new ground of 120 m2 or less and of lost ground of 40 m2 or less are not recorded (old `gained`, `losses.take`). Named params on `InATown`, guesses.
>
> **What the next tasks should know:**
>
> - **5.8:** forced with the sea taking 110 m round the landing in 1400 (`planning/reviews/phases-4-5/sea_took_the_landing.py`), each town lost some 60 houses, 35 plots, 3 or 4 streets, its church and its heart. In the same turn the travellers found a new heart and the households new homes (none was without one by 1600). The rules found 3 plots with no way out in seed 2, on a piece of street cut off south of the bite; none in seeds 1 and 3. No walls, so no `gate`.
> - **5.8 or 5.9: the ways in by water end at `land.start`.** When the start is under water, the travellers try every turn and give up ("no way over land from Tolland to Fenmarch"), 36 to 39 times a seed. That costs 13 to 27 s: seed 1 took 54 s against 26. They should come in at the landing, which moves.
> - **The ids of a harbour town are one higher** after the sea, and the small harbour town grows a little otherwise (334, 316, 170 households, from 338, 316, 169). Something orders or names by id. The river towns are the same.
> - The heart that the sea took ends; nothing moves it. `find_heart` found another in the same turn.

> **Handover, 5.9.** Made: `townkit/common/quay.py` (the landing in use, access by each way in, the cause `no_quay_serves` and the project `BuildQuay`); `WeighsLandings` and `Landing.best_near` in `townkit/ground/features.py`, and `QuayPlaces` with `near` and `within` on `Landings.best` in `packs/sites/harbour.py`; `overseas` on `Wayfarers` and on `Context`; `begins_at`, `drawn_to` and `ashore` in `townkit/common/comers.py`; the merchants and their quay in `packs/cultures/northwest_europe.py`; quays in `look`. Tests are in `tests/common/test_quay.py`, on the hand-made island with a landing. `townkit/model` changed by one param, `Context.overseas`; the kernel was not opened.
>
> - **The landing in use** is a view (`landing_in_use`): the middle of the last quay that ships still reach (within 12 m of the water, old `strand`), else the landing of the ground, which follows the shore. The field `landing` reads it, so merchants seek the quay.
> - **Those who come by water come ashore there** (`begins_at`): as many metres up from it as the site's start was from its landing. All comers are drawn to it too (`drawn_to`, for `find_heart`). When it moves, their pairs have no way, and they wear one from there: that is the old `reroute` of trade by sea, and the old new street after `landfall`. Where they come in, a cell that something stands beside is not closed to them (a quay's street keeps plots 2 to 3 m off).
> - **Access by each way in** is the old `shore.access`: by land 1; by water `(1 with a quay that serves, else 0.6) x exp(-max(0, metres to water 2.5 m deep - 25) / 100)`. It multiplies how many come from each place (`coming`), so it counts in the traffic, in what finds the heart, and in whether a track is worn at all. The river towns have no landing, so all is 1 there.
> - **Places overseas** take their names from `Wayfarers.overseas` (the old `[on.sea.names] sea`: Varrenholm, Lisk, Osmark, Tarrow, Brennet) and weigh `Context.overseas`, 1.2 to 2.4 (the old site's `weight`). Their chances go by the way in, as before. Without names they are as the places nearby.
> - **The quay** is the old verb: at the best landing within 60 m of the one in use (280 m for a later one), by the site's own measure of the shore less 0.01 points a metre; 110 to 170 m long, 7 to 11 m out, the water behind it filled to 3.1 m, a street 6.2 m behind its front, and one way from that street to the nearest other. The merchants want it from 1090 give or take 70 (the old event's years, `Given`), once there are 25 households, with a patience of 47.5 years (the old 0.1 in a turn of 5). One aim also gives the old `new_landing` and `rebuilt_quay`: they want a quay again whenever none serves.
> - **Kept small for 5.1:** the quay is done in one act, with `LaysWay.takes` of half a year, and is not a `Works`. A stranded quay is not ended: it stays, as a quay on dry ground, and serves no ships. The given date has no `odds` (the old 0.95).
>
> **What the next tasks should know:**
>
> - **5.1:** bring `BuildQuay` into line with how works are written: its steps, its duration, and what ends a stranded quay, if anything should.
> - **5.8:** forced by `sea_took_the_landing.py`, seeds 2 and 3 no longer give up (36 to 39 times before). Seed 1 still does, 36 times for each of five pairs: the sea cut the road to Corran, and plots and water close every way round. That is "a way round", and it costs 14 s of 44.
> - **5.5 or 5.10:** the old `decline` event waits on `access_below = { sea = 0.6 }`. `access_by_water` is the number to read.
> - **5.10:** the old `reclaim`, a second quay 32 to 46 m out with made ground behind it, is not ported. Its want would be the merchants' too; `BuildQuay` needs a `ground` title and to start from the quay there is.
> - `docs/redesign/7-authoring-format.md` should say how a pack names places overseas and gives the merchants a quay (kept out of this task's edits; the culture is the pattern).
>
> **Measured:** `try tests/packs/harbour_town.py --seeds 1-3`: the rules find nothing; 337, 315 and 168 households (338, 316, 169 before); 2, 2 and 1 quays, in 1155 and 1355, 1230 and 1370, and 1165; access by water 0.41 to 0.44 before a quay and 0.71 to 0.89 after; 28.4, 28.3 and 13.1 s (26, 28 and 11 before). `quays.py` in `planning/reviews/phases-4-5/` gives these. Forced by the sea: 44.3, 31.8 and 15.6 s (54 s for seed 1 before). `rivertown` seed 1 to 1750 is the same as before but for the seconds; `compare.py --new` finds all three the same. `describe` grew by some 250 words; its limit is 7900.


> **Handover, the harbour merged, and the quay as a works.** 5.6, 5.7 and 5.9 were done on a branch from before 5.1 and 5.2, and are merged in. The conflicts were where both added to the same lists (the culture's imports and bodies, `describe`, the picture, walking and the travellers' road): both are kept. The travellers' road now takes the bridge and comes ashore at the landing in use.
>
> - **The quay is a works** (`BuildQuay`, `common/quay.py`), in the shape of 5.1: a `LongProject` of the merchants, whose step `RaiseFront` puts up its front a stretch at a time, `stretch` 40 m in `each` 1.5 years (guesses; nothing was read on how long a town quay took), so 4.5 to 7.5 years for 110 to 170 m. Begun, it keeps the ground to be filled in; nothing of it counts until the last stretch, when the water behind is filled in, its street laid and joined to the town, and the quay serves. Its link to the town may cross its own kept ground.
> - **The old `odds` and `attract` are ported:** `Given(odds=0.95)`, which holds for the one aim, so a town that never wants a first quay wants no later one either; and `draws=Draws(70, 0.5)`, for the first quay only, as the old `new_landing` drew none. `Quay` has `draws`, and is among the kinds that draw (`arrivals.DRAWING`).
> - **A wall:** the quay's street and its link are laid by `road_net.lay`, which opens a postern where a street crosses a wall (`barriers.break_through`). In the harbour towns of seeds 1 and 2 the wall is closed by 1200, and ends short of the water; no street of a quay crosses it. The rules find nothing.
> - **Tests:** `tests/common/test_quay.py`: a quay of two stretches, longer than a turn, that serves and draws only when whole; only the first quay draws.
> - **Not done:** a stranded quay still stands and still draws. The old `reclaim` and `decline` wait for 5.10.
>
> **Measured:** `try tests/packs/harbour_town.py --seeds 1-3`: 522, 504 and 354 households (with the hall, the market and in seeds 1 and 2 the wall of 5.1 and 5.2; 337, 315, 168 before them); 2, 2 and 1 quays; 39.4, 41.2 and 18.8 s. `try rivertown`: 527, 508, 356; 36.0, 34.5, 21.9 s. `try medina`: 65.6, 59.4, 36.4 s, as after 5.2 (over 60 s for seed 1). The rules find nothing in any. `compare.py --new`: the kept towns are the same. `describe` grew by some 410 words with the quay and its works; the limit is 9600.

> **Handover, 5.3.** Told acts. Ported from the old telling: `title`, `title_none`, `note`, `note_none`, `short` and `closing` of the old events (`events.happen`, `Town.closing`), `minor` of the old compounds, and `part`, which part of the scenario an event is from. The viewer (`web/index.html`) reads all of these already; it was not changed.
>
> - **The kernel changed a little:** `Told` and `tx.tell` take `minor` (the mark gives way to others, as the old compounds' did) and `closing` (a `Reason`: the question the town ends with, if no later act has one). `save` takes `part_of`, which says for an act which part it is from; the log line then has `minor` and `part`, as the old file had. The schema knows both. The closing question is not written with the act: whoever saves the town picks it.
> - **`Telling`** (`townkit/ground/process.py`, in `townkit.author`): the words of the old event, for a process of the site or a shock of the context, which until now were never told. A process may quote `lost` (houses and shops it took or brought down, counted by the turn from `Consequences.built`) and `metres` (how far the shore moved in, from the corners of the lost ground); a shock `households` (how many went or came). With no house hit, `title_none` and `note_none` are used, and there is no closing question. `every_time=False` tells the first only. The turn tells (`Run.carry_out`, `Run.strike`). The word "houses" may not be in `ground/`, so the fact is `lost`, as in the old notes.
> - **The closing question** is that of the last act told that has one, or else `Scenario.closing`, or `Culture.closing` (`saving.closing`). Projects that had one in the old data have it: `Enclose.closing` (when the wall is closed), `TakeDown.closing`, `BuildQuay.closing_again` (the old `new_landing`). The packs have the old words: north-west Europe (its own, the wall, the wall down, a new quay), the Maghreb (its own, the wall), and the harbour site (`Silting`, told once; `SeaTakesLand`, with its words for no house hit and its question).
> - **Which part:** by who did it. An actor is of the culture, the times of the context, a process of the site if it is one of the site's, else of the culture (wear). The beginning, whose words are the common defaults, is from none, as the old `found` was.
> - **Mended on the way:** the fact `moved` of a later quay was its distance from the landing in use, so the note said "0 m from the old landing". It is now the distance from the last quay. The first quay has the old title, note and `short` ("Quay"), and a later one `short_again` ("New quay").
> - **Tests:** `tests/model/test_telling.py` (a toy earthquake and plague: facts, the words when nothing was hit, told once, no closing when nothing was hit, what is refused), `tests/kernel/test_export.py` (`minor` and `part` in the log), `tests/author/test_saving.py` (the closing question of the last act, of the scenario, and none; which part).
> - **Not done:** the old layers had `marks` (their note) and those of the culture (`masonry`, `upper-floors`...) were in the log; the new file has the context's eras only, with no note. The oasis processes have no telling: the old generator had none. The old `{cut}` (a street the sea cut) is not a fact. Plague, fire, storm and earthquake (5.4, 5.5) can now be told by a `Telling`. One people after another (the old first question) waits for phase 6.
>
> **Measured:** `try tests/packs/harbour_town.py --seeds 1-3`: 522, 504 and 354 households, as before; 39.0, 39.9 and 18.8 s. The rules find nothing. `compare.py --new`: in the kept river towns every record is the same; the log says which part each event is from, the churches are minor, and the closing question is the culture's. The harbour town seed 2 with the sea forced to take its landing tells 15 acts, 2 of them of the site. `describe` grew by some 150 words (and the oasis by some); the limit is 9900.


> **Handover, 5.4.** The old fire, storm and earthquake (`rivertown/events.py` `damage`, `downwind`, `struck`; `Town.rebuild`, `ruins`), with their data from the scenarios and contexts; salvage and `after_loss`; the smith's `fire_risk`; the harbour's `exposed`. Made: `townkit/common/harms.py` (`Fire`, `Earthquake`); `Storm`, `Exposure` and the field `exposed` in `packs/sites/harbour.py`; `AfterBlow` in `common/households.py`; `salvage` in `common/materials.py`. Tests in `tests/common/test_harms.py`, on hand-made worlds.
>
> - **A fire is a `Process[Fabric]`** (row 385). New in `townkit/model`: `OnFabric(Process[Fabric])`, whose `weighs` names fields; `Fabric.enclosed` (the ground inside a closed wall, from `Consequences.enclosed`) and `Fabric.likely`, the score of each piece by those fields, worked out only in a turn in which the fire acts (`Run.fabric(process)`). So the fire sees what is built, a number for each piece and the wall; not who lives there. The fields it weighs are `density` and `fire_risk`, as the old `crowding` and `fire_risk`. This is near the line of row 385: the fields come from where homes and smiths are. The fire begins among the 25 likeliest pieces, spreads downwind (the old `downwind`: along the wind / 2.4, against it × 1.5, across as it is) to a share of 0.15 to 0.35 of what is built, and keeps to the side of the water and of a closed wall it began on. It comes once, from 1200 to 1720, in a town of 100 houses or more (the old counted households), at 0.012 a turn, now 0.00241 a year. It is the culture's (`Culture.harms`), as the old `[fire]` was in the culture.
> - **Storm and earthquake are processes of the site** that see the ground only. The earthquake: force = share (0.2 to 0.45) + 2 × slope over 0.06, as the old; on the dry valley, with odds 0.6; the medina sets its years 1522 to 1760. The storm reaches low ground by the shore: exposure + 0.25 × chance above a level drawn from 0.3 to 0.45. **The level is derived**: the old storm took a share of houses (8 to 15%), which a process cannot see; on seed 2 at 1235 a level of 0.3 reaches 11% of the houses and 0.45 some 4%. Its years, 1180 to 1700, are the harbour town's.
> - **What gives way** is a word the blow names (`Struck.always`: "burns", "weak"), matched to the material's (`Material(burns=True)`, `weak=True`) by `InATown.harmed`, which now holds the culture's materials. Others fall by `Struck.others` (fire 0.55, earthquake 0.3, storm 0.75 of the force). New in `townkit/ground/process.py`: `Struck`, on `Harm` and `Falls`; `Falls` without it is wear, no blow. A house that fell to a blow has `gave_way` set. The ground it fell on is a `Damage` record, ending after `scar` years (fire and earthquake 25, storm 20), drawn in `look` as an orange outline.
> - **Who builds again**: a household keeps its plot, and the want `rebuild` (`AfterBlow`) comes to it after `Households.rebuild` years on average (north-west Europe 11.6, the old 0.35 a turn; the Maghreb 14.0, the old 0.3), each by a draw of its own plot and year. `WithoutHouse` leaves those households to it. They build with the house project, so the reason is "Built again on the same plot". Whoever builds on such a plot chooses the material that gave way less, by its `after_loss` (timber 0.5, earth 0.6; the old numbers). `Wear.check_materials` skips a project it has seen, for `house` and `rebuild` share one.
> - **Salvage is ported, but nothing feeds it**: `salvage` reads `Ruin` and `OldWall` records of a dug material (`exp(-d/carry)`), which come in phase 6. The old `rob` is not ported.
> - **Not done:** the storm's drowned households (the old `depopulate`), for 5.5 or 5.8; ways round, a new heart or centre after a blow, for 5.8; the rebuilt house's reason does not name the fire.
>
> **Measured:** `try rivertown --seeds 1-3`: fires in 1575 (68 houses) and 1310 (35), none in seed 2; 527, 508, 356 households. `try medina`: an earthquake in seed 3, 1605 (60 houses, 31 of earth); none in seeds 1 and 2 (odds 0.6, and its years). `try tests/packs/harbour_town.py`: fires in 1575 (68) and 1310 (53), a storm in seed 2, 1385 (11). The rules find nothing in any. Seconds (three run at once): rivertown 45, 63, 43; medina 102, 91, 41; harbour 66, 73, 29. Alone, medina seed 1 takes 60.1 s, as before; the fabric's scores are now lazy. `compare.py --new`: the kept towns are the same (they end in 1200, before any blow). `describe` is 9982 words; the limit went from 9600 to 10100. Comparison with the old towns, event by event, and pictures: the review page, "5.4". `planning/reviews/phases-4-5/harms.py` gives both, and forces a fire with `--forced`.


> **Handover, 5.5.** The plague, and households that leave. Ported from the old event `plague` and its verb `depopulate` (`rivertown/events.py`, `struck`; the slump in `town.py`), with the numbers of `scenarios/contexts/medieval-europe.toml` and `medieval-maghreb.toml`.
>
> - **`Depopulation`** (`townkit/common/depopulation.py`, in `townkit.author`): a shock of the context. It comes once at most, between `earliest` and `latest`, to a town of `least` households, in a share `odds` of towns (drawn before the first turn, by its name), `each_year` while it may. It yields a `Toll` of a share drawn from `share`, and a `Shift` of the condition `arrivals`: lower by those lost on average (`share` x households) and those still to come (`arrivals` + `drawn` - households), as the old `slumps`, made up over `recover` years, slowly at first, then faster, but for the share `lasting`.
> - **Who is hit goes by exposure.** What the plan and `docs/redesign/` mean (R3.b, row 385, `3-direction-b-actors.md`): the shock names fields of a home with weights, and common code (`InATown.struck`, since 3.5) gives each home a chance in proportion to its score. The times still see only how many there are. **Chosen:** the old `where`, as it was: crowding (`density` 0.6) and ground that floods (`flood` 0.4) for north-west Europe; crowding (0.3) for the Maghreb. Traffic and nearness to the landing were not chosen: the old data had neither, and the research has nothing on who was hit. The old `taste` (1.5 times a draw from 0 to 1 for each home, which made the choice of the top share loose) is its mean, 0.75, which every home counts besides its fields: `Shock.evenly`, new in `model/times.py`.
> - **What is left is the culture's** (4.6): the houses stand empty and wear brings them down by the materials' `left` (the old `decay`); a neighbour buys an empty plot at 0.012 a year (`JoinPlots.empty`, the old `joined`); the commune gives a plot nobody has lived on for 90 years back to field (the old `lapse`; 120 in the Maghreb); newcomers take what is left as the town grows again.
> - **Numbers.** Europe: 1340 to 1600, 80 households, odds 0.58, 0.0082 a year (the old 0.04 in a turn of five), a share of 0.25 to 0.5, recover 80 to 160 years, lasting 0 to 0.9. The Maghreb: 1348 to 1450, 80, odds 0.75, 0.0575 a year (old 0.25 a turn), 0.2 to 0.45, recover 100 to 220, lasting 0 to 0.7. All guesses, as the old.
> - **`townkit/model` changed a little:** `Shift.lasting` and `Shift.smooth` (and `Shift.left`), for the old slump; `Shock.evenly`; and a shock's telling may quote `before` and `percent` besides `households` (`Run.strike`), for the old "147 of 440 houses stand empty". The kernel was not opened.
> - **Mended on the way:** a courtyard plot failed with a GEOS "side location conflict" (medina seed 2, 1550, after the plague emptied plots there): the buffer round a lot had a speck inside it. `courtyards.mended` and `on_grid` take such a speck in. Test: `test_a_speck_that_mending_left_inside_another_piece_is_taken_into_it`.
> - **Not ported:** the harbour's `decline` (trade goes elsewhere when the access by water is below 0.6) needs a measure the times may not see (row 385): to be a condition, or merchants who leave, in 5.10 or phase 7. The storm's `depopulate` (those on low, open shore who leave) is the storm's (5.4); a process cannot give a toll. The losses' `leave` (those who lose their home to the sea and never come back) is 5.8's. The old named words ("A new household on a plot left empty by the plague", "Stood empty after the plague") are the culture's general ones from 4.6.
> - **Tests:** `tests/common/test_depopulation.py` (once, in its years, in a town large enough, where it may; the toll and the shift; a shift that eases and lasts in part; a toy town by the stream whose homes it empties and tells of; a town where it never comes is the same as one without it); `tests/common/test_consequences.py` (`evenly` spreads the toll); `tests/common/test_courtyards.py` (the speck).
>
> **Measured** (`planning/reviews/phases-4-5/plague.py`; old towns grown with `tools/grow.py`):
>
> | | Plague | Households lost | Most / least crowded third hit | On flood land / dry | Of its plots, at the end: lived on, bought, to field, other |
> | --- | --- | --- | --- | --- | --- |
> | rivertown 2 | 1385 | 164 of 419 | 0.46 / 0.34 | 0.67 / 0.35 | 39, 53, 45, 27 |
> | rivertown 1, 3 | none | | | | |
> | old rivertown 3 | 1475 | 147 of 440 | | | (seeds 1, 2: none) |
> | medina 2 | 1400 | 201 of 486 | 0.51 / 0.33 | 0.42 / 0.41 | 127, 63, 0, 11 |
> | medina 3 | 1380 | 66 of 331 | 0.24 / 0.17 | 0.16 / 0.21 | 29, 26, 6, 5 |
> | old medina 3 | 1350 | 200 of 499 | | | (seeds 1, 2: none) |
> | harbour town 2 | 1385 | 171 of 421 | 0.46 / 0.39 | 0.59 / 0.40 | 31, 51, 70, 19 |
> | old harbour 3 | 1480 | 157 of 472 | | | (seeds 1, 2: none) |
>
> Sixty years on about half the plots it emptied still stand empty (73 of 164 in rivertown 2, 86 of 171 in the harbour town, 78 of 201 in medina 2); none is empty at the end. Rivertown 2 had 419 households in 1380, 254 in 1385, 293 in 1445 and 348 in 1750 (508 without the plague). `try`: the town rules find nothing in any of the nine; rivertown 28.2, 28.7, 22.2 s; medina 62.6, 66.3, 37.3 s (over 60 s for seeds 1 and 2, as since 5.1); harbour town 39.0, 36.9, 18.7 s. `compare.py --new`: the kept towns end in 1200, before any plague, and are the same. `describe` grew by some 290 words; its limit is 10200.


> **Handover, 5.4 merged.** 5.4 was done on a branch from before 5.3 and 5.5, and is merged in. The conflicts were where both added to the same places (the culture's closing question and its harms, `Telling` and `Struck` in the vocabulary and the harbour's imports, the imports of the turn, `describe` and its limit, the plan, the review page, `CLAUDE.md`): both are kept. Then what each left to the other:
>
> - **The words.** The fire, the storm and the earthquake are told by a `Telling` with the old words: "The great fire" (`Fire`, "Houses it takes: {lost}. Owners rebuild on their old plots, more often in stone or brick.", none: "It is put out before it spreads."), "A storm surge" ("Houses it wrecks on the low ground by the shore: {lost}. Households it takes, drowned or never back: {gone}.", none: "The sea runs over the low ground by the shore, but wrecks no house."), "An earthquake" ("Houses it brings down, the weakest walls first: {lost}.", none: "The ground shakes, but no house comes down."), with `short` Fire, Storm, Earthquake. The old data had no closing question for any of them. `{lost}` is a number, as 5.3 made it for the sea.
> - **The storm's drowned households** (the old `depopulate` after a storm). A `Harm` may carry `takes`, a map of the chance that whoever has a home in a cell is lost (`townkit/ground/process.py`); `InATown.taken` asks who lives there, and they leave as after the plague, with their houses empty. So nature still sees the ground only, and common code finds the people, as for the force. The storm takes where its exposure and a draw of 0.3 are 0.45 or more (the old `where` and `least`), each with a chance drawn from 0.15 to 0.7. **Derived:** the old one took 1 to 5% of the households; in the harbour town of seeds 1 and 2 in 1380, 25 and 31 of some 420 homes are above the floor, so that chance takes 1 to 5% on average. A process's telling may quote `gone`, how many it took (`Run.carry_out`), and has hit if it took anyone.
> - **Not ported:** the slump in arrivals after a storm (the old `recover`, 40 to 90 years): a process may not shift the times' conditions. The old `decay`, `joined` and `lapse` of a storm are the culture's general ones (4.6), as for the plague.
> - **Tests:** `tests/common/test_harms.py` (a harm that takes empties the homes where it reaches, and leaves the houses; a storm takes on the low shore only); `tests/model/test_telling.py` (`gone` is told, and a blow that took people has hit).
>
> **Measured:** `try tests/packs/harbour_town.py --seeds 1-3`: the storm of seed 2 wrecks 35 buildings and takes 19 households (of some 395); in seed 3 a storm hits nothing and is told by its words for none; 522, 334, 352 households. `try rivertown`: 527, 348, 357; `try medina`: 565, 550, 321. The rules find nothing in any. `compare.py --new`: the kept towns are the same. `describe` is 10679 words; the limit is 10700.

> **Faster after 5.5.** No town changed: medina seeds 1 to 3, rivertown seeds 1 to 3 and the harbour town (`tests/packs/harbour_town.py`) seeds 1 and 2 are the same files, byte for byte, before and after; `compare.py --new` finds the kept towns the same. Since 5.1 the medina took 60 to 66 s for seeds 1 and 2. Timed by wrapping functions (cProfile misleads here: it makes the many small calls of the views seem dear), medina seed 2. Two places:
>
> 1. **Answers kept while what they come from is the same** (`plot_form.Last`). A view is worked out again whenever a thing of a kind it reads changes, and a market changes each time a stall in it is let, in most turns, without changing its shape. Where no lane may end (`CutLane.kept_off`, 3.9 s) and the open lots (`PlotForm.open_lots`, some 1.8 s) read markets; each now keeps its last answer with the objects it was worked out from (shapes, the ground, the lots along the streets), and gives it again if they are the same objects. The free lots are not kept so: `cut_lane.compare` knows a change of the plots by a new answer of the free lots, even when no shape changed (a plot that becomes lived on).
> 2. **Which plots have a way out** (`way_out.Served`): it was found anew in every turn, with a tree of the streets that lead out and a query of every plot lived on, 4.3 s. Now each plot's answer is kept while the streets that lead out are the same objects, and only new plots are asked; when the streets change, all are asked again.
>
> Seconds of `try --seeds 1-3`, each run alone, before and after: medina 60.0, 62.2, 37.4 and now 53.3, 53.1, 35.4; rivertown 28.7, 30.1, 25.3 and now 26.6, 27.3, 22.6; the harbour town 40.8, 38.0, 19.2 and now 38.0, 34.5, 17.6. The machine is noisy: the same town alone varies by 5 s from one run to the next. Runs one after the other, before and after in turn, gave medina 66.4 and 64.5 s for seeds 1 and 2 before, 58.3 and 56.6 after. **Not done:** the dead end asking first whether a lane would cut into a plot. In medina seed 2, 621 of its 1040 plans fail so, but all its plans take 2.6 s, so at most some 1.5 s is to be had, and the line is known only once it is routed. What costs most now: the commune's lane and the dead end weighing a lane against free places (`cut_lane.compare`, some 15 s with the free lots and the plans), and looking round each turn (`Outlook`, some 8 s).

> **Handover, 5.8.** The wants after a loss, ported from `rivertown/losses.py` and the rules it answered. Nothing says "after the sea": each is a want that is always there, or a rule of a project that holds at all times. Changed: `townkit/common/way_out.py`, `households.py`, `take_plot.py`, `wear_road.py`, `find_heart.py`, `market_place.py`, `quay.py`, `consequences.py`, `beginning.py` (a sentence), and `packs/cultures/northwest_europe.py` (words). Tests: `tests/common/test_after_a_loss.py` (13, on hand-made worlds). Numbers and pictures: `planning/reviews/phases-4-5/after_a_loss.py`.
>
> - **A home** (the old `rehouse`). A newcomer, or whoever lost a plot, takes a free lot only on a street that leads out, and an empty plot only with such a street within reach (`way_out.reached`, in `TakePlot.free_places`). Before, a household that left for want of a way out left a plot that the next comer took, and the rule `ways_out` found it. All places, when nothing leads out at all, as in a small world made by hand.
> - **A way to a yard or a hall** (what 4.11 left: the rule `ways_out` asks it of them too). `WayToYard`, the second want that every people has (`way_to_yard`): the households of the town lay a way from a yard or a hall on which something stands and that no street that leads out reaches, as for a house; if none can be laid, the yard and what stands on it are given up. The way out and the way to a yard share `LaysWayOut`, which holds what `WayOut` held. `would_cut_off` counts yards and halls, so no street is given back to field that a yard hangs on (the old fault `abandoned`).
> - **A way round** (the old `reroute`, and the forced town of seed 1 in 5.6 and 5.7). When the travellers find no way over land round plots, yards and water, they go through plots at `through` (12, the old `travel`), never through a yard, a hall or a wall; what lies under such a road ends ("Travellers wore a road through, for no way round was left"), and plots are cut back as for a lane (`InATown.cut_through`). A route that steps from one road to another that is not joined to it, as onto a stub the sea cut off, is worn there too, so that the road it gives is whole. They never end a road (the old fault `rerouted`).
> - **A landing.** A quay is not begun, and not finished, over ground the sea took in the same year (`quay.lost_this_year`): in seed 3 of the forced town a new quay was finished in 1400 on the ground lost that year, and the rule `ground_gone` found it. Where the merchants build again is 5.9's.
> - **A centre.** The travellers' heart is found again in the turn it is lost, as before; now it is told, "The middle of the town moves. It lies 60 m from where it was." (`FindHeart.told_again`, `note_again`), and the new heart replaces the old. A market place opened where one stood before is told by its own words (`OpenSquare.told_again`, `note_again`): "A new market place is laid out" (the 5.3 note: "a market chartered" was told twice).
> - **Who never comes back** (left by 5.5). Of the households whose plot the ground took, a share leaves for good, drawn for each loss from `Households.gone_for_good` (0.3 to 0.8, the old `drown.leave`, a guess); the rest want a home again. Those who leave lower `drawn` for good (`consequences.measures`), so the curve of arrivals does not bring them back. Which household goes is drawn by its own stream.
> - **The old faults.** `gate`: since 5.2 a street laid through a wall opens a postern at once, and `OpenGate` is the standing want. `emptied` and `abandoned`: `BackToField` asks `would_cut_off`, now of yards and halls too. `rerouted`: no road is ended for the travellers. None is mended in one place for one case.
>
> **Measured.** The forced town (`sea_took_the_landing.py`, the sea takes 110 m round the landing in 1400), seeds 1 to 3, to 1600 (`after_a_loss.py 1 2 3`): plots lost 41, 34, 30; households who left for good 34, 17, 7; ways out laid 0, 1, 0; through plots in seed 1: 5 (4 houses and a plot); the heart moved 56, 60, 98 m; a market place again in 1440, 1405, 1480; a quay again in 1540, 1420, 1420. The rules `ways_out` and `ground_gone` found a plot with no way out in seed 1 and a quay, two plots and a house on lost ground in seed 3 before; now nothing. Seed 1 took 41 to 43 s, against 58 s before, for the travellers no longer give up 24 times a pair. `try`, seeds 1 to 3: rivertown 527, 348, 357 households, 28.3, 29.3, 24.4 s; medina 565, 550, 321, 54.9 to 59.8 and 54.9 to 56.8 s for seeds 1 and 2 in `try`, 37.3 s (grown alone, before and after in turn, seeds 1 and 2 took 54.4 and 53.3 s before, 54.2 and 53.6 s after: the same; what 5.8 adds costs under 1 s); harbour town 522, 333, 352 (seed 2 one fewer: the sea takes land there, and some leave for good), 41.6, 38.6, 19.5 s. The rules find nothing in any. `compare.py --new`: the kept towns are the same. `describe` grew by some 120 words; its limit is 10800.
>
> - **Not done:** the four scenarios of the "done when" for seeds 1 to 8, and batch reports beside the old generator: only seeds 1 to 3 were grown. A wall that the sea cut is still held as a wall (the old `holds`); the old `reclaim`. A works that the sea cut reshapes rather than ends (5.7's rule).
> - **Odd:** a second market place draws households from nought again, as the first did (`Draws`). In the forced towns no household was cut off from a yard: the sea took the church and the yards stood on high ground.

> **Handover, 5.9b.** The conqueror, as an actor (row 386). Ported from the old event `conquest` of `scenarios/contexts/medieval-maghreb.toml` and its verb `unenclose`, the condition `walled_for`, and the Maghreb's `rewall` with its condition `unwalled_for` (`rivertown/events.py`), with the old numbers and words.
>
> - **The army is the context's.** `medieval_maghreb.ARMY`, a `Dated` condition `army`: 0, and 1 from 1145 to 1300, each spread by up to 40 years (the old `earliest`, `latest` and `spread`, both moved by one draw as the old `Fate.by`). Its era is marked on the time line ("A new dynasty's army is about"), as cannon are in Europe. The times know nothing of walls.
> - **The conqueror is the culture's.** A `Body` of the Maghreb, "a conqueror", there from the first year as the ruler is. His aim `open_town`: `above("army", 0.5) & stood_for(Wall, 25) & never_gone(Wall)`, patience 62.5 (the old chance 0.08 in a turn of five; `above` gives 2 and `stood_for` 1, so the lack is 1), with `Given(odds=0.5)`: whether a town is one that holds out is history's, as the old `odds`. He comes once: `never_gone` holds only until a wall that was whole has ended, for the walls built after are his dynasty's own.
> - **`TearDown`** (`common/wall.py`), the old `unenclose` alone: the stretches and their gates end, and nothing is laid on the line. It tells "The walls are torn down", "{outside}% of the houses were already outside. The town lies open.", short "Walls down", and the old closing question. It shares `pull_down` and `tell_down` with `TakeDown`, which keeps its ring street. Lanes may cross the line at once, for `barriers.walled` reads walls that stand (the old `lane_tabu[:] = 1`).
> - **`rewall`**, the ruler's: `gone_for(Wall, 40)`, `Given(odds=0.9)`, patience 62.5; an `Enclose` that takes in 0.94 of the houses, with the old words ("The walls are built again", "The town has grown, so they take in more ground..."). The first wall now asks `never_gone(Wall)` too, or it would be wanted again at once. The old `[on.sea]` form of `rewall` (`at_least` 0.6 and a sea gate) waits for `medina_harbour` (5.10), as the first wall's does.
> - **Model:** three small conditions in `model/causes.py`: `stood_for(kind, years)` (a thing of a kind has stood whole so long, counted from when its works was finished), `gone_for(kind, years)` (one stood whole once, none stands whole, and the last ended so long ago; a wall half built again does not end it) and `never_gone(kind)`. What "stood whole" means is the same as for `finished`: not a part of a works that was never finished. The kernel was not opened.
> - **Tests:** `tests/common/test_conquest.py` (5, on the hand-made town of `test_wall.py`): the conqueror waits for an army and for a wall that has stood, counted from its closing; torn down, the walls leave no street and are told by him; no first wall again, the second waits, and he does not tear down the walls built after; the want to build again holds while a wall is half built; a wall put up by hand counts from its start.
>
> **Measured** (`planning/reviews/phases-4-5/conquest.py medina 1-8`, old first). Walls: old 4 of 8 towns, new 8 of 8 (as since 5.2). Torn down: old seeds 1 (1160, 25 % outside) and 4 (1225, 6 %); new seeds 1 (1270, 42 %), 2 (1225, 50 %), 6 (1260, 30 %) and 7 (1215, 75 %). Built again: old seed 1 in 1305 (990 m, 67 % inside); new seeds 1 (1320 to 1335, 1264 m, 66 % inside) and 6 (1320 to 1335, 1056 m, 87 %). In new seed 2 no line will do for 0.94 of the houses (the wall would run off the map), so the ruler wants it for 128 turns and never builds it; in seed 7 the odds said no. `try medina --seeds 1-3`: 565, 561, 321 households (seed 2 was 550); the rules find nothing. `try rivertown`: the same towns, 527, 348, 357. `compare.py --new`: the kept towns are the same. `describe` grew by some 180 words; its limit is 11000. The quick set: 2149 passed.
>
> - **Slower, and over the limit.** Grown alone, medina seed 1 takes 63.4 s and seed 2 67.2 s (53.5 and 56.0 before, in the same session; `try`, three at once: 57.1, 73.5, 37.7). Two causes. In seed 2, each try at the second wall costs some 0.7 s, all of it in `Enclose.wall_round`, buffering the houses by 125 m (a union of some 470 plots in 96 pieces); it was tried 8 times: 5.8 s. A quicker buffer (each piece apart, then the union) gives other coordinates, and would change every wall there is. The rest is the open town: with no wall, more lanes and dead ends are cut (seed 2: 45 dead ends, 15 lanes and 5946 m of road against 23, 7 and 5026 m), and the walks over the map cost more. A speed pass is needed before 5.10: a cheap test that a wall will run off the map before the buffer, or the work in `cut_lane.compare` and `ways_from`.
> - **Not done:** the sea form of `rewall`. A wall that the sea cut counts as gone for `never_gone`, so the conqueror would not come to such a town; none of the towns grown has one.
> - **Odd:** the viewer says the conquest is the culture's, for the conqueror is an actor of it; the old file said the context's.

---

### Phase 5b: the oasis site

Moved up from phase 8 by the user, as an early test of the site contract and as new work. The culture and the context of the caravan city stay in phase 8. Read `planning/sprint-1c-caravan-city.md`, task 1 and 2, with this; its research is done.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 5b.1 | The land: a plain with a gentle tilt, higher ground on one side, outlets at its foot, perhaps a dry wadi | M | 5 |
| 5b.2 | Channels as features: each a `Flow`, and a new `Channel` with its outlet and its tail; the fields `upstream` and "water that can be drawn" | M | 5b.1 |
| 5b.3 | Gardens, over the area the flow can keep | M | 5b.2 |
| 5b.4 | Its processes: water that weakens, sand that comes | M | 5b.2 |
| 5b.5 | A town on it: the Maghreb pack as it stands, on the oasis, with what an `if site.has(CHANNEL)` adds | S | 5b.1 to 5b.4 |

**5b.5.** No new culture is written here. The point is to find out what a pack that was written for a river and a coast does on a land it has never seen, and what the site contract failed to say.

*Done when* a medina grows on the oasis for seeds 1 to 8 and the rules find nothing; tanners stand at the tail of the channels by the same field that puts them below a town on a river; and **the diff of `townkit/kernel`, `townkit/ground` and `townkit/model` for this phase is empty**, or every line of it is written down as a place where the site contract was wrong. What it teaches is written into `docs/redesign/1-foundation.md` before phase 6.

> **Handover, 5b.1.** The land of the oasis, in `packs/sites/oasis.py`, written with what `townkit.author` gives. No old site was ported: there was none. The research is `ideas/research/oasis-caravan-research.md`; a number with a source there says so, the rest are guesses.
>
> - **The parts**, each with its numbers and the one thing it makes, as in `river.py`. `Plain`: higher ground along one side of the map (drawn from the seed, or `high_side`), its foot 170 to 260 m in and swinging, crags on it, a fan of gravel at its foot, and a plain that falls 0.5 % away from it, with low ridges. A qanat falls 1 in 1000 to 1 in 1500 (the research), so the plain must fall faster, or the water would never come out: that is the `least` of `tilt`. `Wadi`: on 60 % of the maps, a dry bed 25 to 50 m wide that comes down through the higher ground in a gorge and crosses the plain aslant; its bed is `wet`, for it floods now and then. `Rock`: silt on the plain (clay), gravel on the fan and in the wadi (poor stone), limestone in the higher ground. `Cover`: no wood (all `wood` is -1), and rougher going on the higher ground. `Outlets`: one, or two on 60 % of the maps, 90 to 260 m beyond the foot, 320 m apart and 140 m from the wadi, each of 6 to 18 L/s (an Iranian qanat gave 15 on average in 1942 and 7.6 in 2005; a foggara of the Touat 3.4).
> - **An `Outlet` is a feature** (a place and a flow), for the start is found from the ground alone (`Site.start(ground)`), and the processes of 5b.4 must see and change the flow. It provides nothing, as a `Bluff`. The start is the outlet that gives most.
> - **No open water.** `water` is empty, `water_level` lies 6 m below all ground, and `distance_to_water` is infinite everywhere. Nothing refused that: the ways in, the regions and the start need no water.
> - **The wadi is no feature**: only a shape of the ground and its `wet` bed. So it is no `Flow` (it would pull `flow.below` towards itself), and a map with none promises nothing less. Row 2.4's question ("a wadi on some maps only") does not arise.
> - **Each part draws from its own stream** (`self.rng(seed, "plain")`, `"wadi"`, `"outlets"`...). The wadi draws all its numbers whether it is there or not.
>
> **Where the contract was not enough** (the measure of the phase; none of it is in `kernel`, `ground` or `model`):
>
> 1. **A feature of a site's own needs `dataclasses`.** A feature is a frozen dataclass; a pack could import numpy and shapely, but not that. `dataclasses` is now a third library for a site (`townkit/author/imports.py`). Foreseen in 2.4.
> 2. **Nothing brings travellers to the start on a plain.** On a river the ford does it, for water is dear to cross. Here tracks ran between the ways in and passed 300 m and more from the outlet, and no town began on seeds 1 to 3 (`NoTownError`), as the old trial found. New in `common/wear_road.py`: `WearRoad.by_the_draw` (default no), every way goes by what draws people here, as caravans go by the water. It is the culture's word, not the site's; `tests/packs/oasis_town.py` sets it. River towns are the same (`compare.py --new`).
>
> **Measured:** making a land 0.4 s at 1500 by 1100 m in cells of 5 m. `try tests/packs/oasis_town.py --seeds 1-3` (the Maghreb pack, 800 to 1100): 258, 270, 134 households, the rules find nothing. Tanners and dyers find no home: their `only_where` is the field `water`, which is open water (for 5b.2 and 5b.5).

> **Handover, 5b.2.** Channels as features, and the two fields that only an oasis has. In `packs/sites/oasis.py`; the capability in `packs/lands.py`.
>
> - **`Channel(Flow)`**: a frozen dataclass with `line` (from the outlet to its tail) and `flow` (litres a second); `outlet` and `tail` are the ends of its line. `provides = (*Flow.provides, CHANNEL)`, as 2.2 foresaw, so `features_of(Flow)` finds it, `flow.below` measures along it, and `site.has(FLOW)` is true on the oasis. Nothing in the ground was opened for it.
> - **`Channels`** draws them. At each outlet a comb splits the flow into 2 to 4 channels by shares drawn from a Dirichlet (evenness 4); the comb is documented for the Touat, the count a guess. They fan out over 100 degrees round the fall of the plain (taken over 250 m), each in steps of 10 m that wander 4 degrees and turn at most 30 degrees from the way it set out. A channel is dug, so it does not seek the hollows: a first try that turned towards the fall of the ground ran into the valleys between the ridges, joined its neighbours and circled in the hollows. One ends off the map, at a wadi's bed, at a rise of more than 1.5 m above the water in it, or 25 m from another channel.
> - **Its tail is where its water is used up** (`Channels.watered`). Each cell goes to the channel nearest it. It can be watered if it is within 70 m, no higher than the water in the channel there (the lowest ground along it so far, plus 0.5 m, as water is banked up), not of a wadi and not steeper than 6 %. Cells are watered from the outlet down, until the flow is used: 1.4 ha a litre a second (the research: palms need 15,000 to 35,000 m3 a hectare a year, so 0.9 to 2 ha). Ground just above an outlet is watered first, as gardens lie over the last stretch of a qanat too (documented). A channel that ends at a wadi or a rise before its water is used up loses the rest. The cells are kept for 5b.3.
> - **Two fields**, `own_fields`, both needing `CHANNEL`: `upstream`, 1 at an outlet and fading (a third at 250 m) with the metres along the nearest channel and then away from it, for the better-off live at the top of the water (documented for Iran); and `water.drawn`, 1 at a channel and a third at 30 m, for what tanners and dyers need where there is no open water. The field `water` of every town stays open water.
>
> **Where the contract was not enough:**
>
> 3. **A capability of one site has no home a culture can import.** A culture may not import a site, and `townkit.author` names only `CROSSING`, `FLOW` and `SHORE`. `CHANNEL` is in a new pack module, `packs/lands.py`, which a culture may import. So `describe` does not list it under "What a site can have"; it lists the module among the packs.
> 4. **`water` cannot mean "water that can be drawn" here.** Two fields of one name are refused, so a site cannot give its own `water`. The Maghreb tanners' `only_where={"water": 0.2}` keeps them out of every oasis town; on a river the same field is right. A culture must name `water.drawn` under `if site.has(CHANNEL)` (5b.5). The other way is a map of drawn water in the ground that `water` reads: that opens the ground.
> 5. **`describe` does not list a site's own fields**, only those of every town. An author of a culture learns of `upstream` and `water.drawn` only from the site's file.
> 6. **`collections.abc` is not allowed in a pack**, and ruff asks for it in place of `typing.Callable` and `Sequence`. Written round it.
>
> **For later:** the stronghold (5.1) keeps to the heart's side of every flow ("also where it runs dry"). Channels fan out from the heart, so a kasbah may only stand between two of them. Written for a river; for 5b.5.
>
> **Measured:** a land with its channels in 1.0 to 1.7 s (the watering is a distance to each channel from every cell). Seeds 1 to 3: 6, 4, 8 channels, of 0.9 to 9.2 L/s, 30 to 900 m long. `try tests/packs/oasis_town.py --seeds 1-3`: 258, 270, 134 households as before (nobody weighs the new fields yet), 19.0, 18.1, 14.4 s; the rules find nothing. Picture: `planning/reviews/phases-4-5/oasis-land.png`.

> **Handover, 5b.3.** Gardens, over the area the flow can keep.
>
> - **A channel holds its garden**: `Channel.garden`, a `MultiPolygon`, the cells that `Channels.watered` gave it (5b.2), as one shape (`outline_of`: a box for each run of cells along a row, joined, the steps smoothed off by 2 m). So a channel, its water and its gardens change together, in one feature, when the water weakens (5b.4). Gardens of two channels do not overlap: each cell goes to the nearest channel.
> - **How much:** 1.4 ha a litre a second (sourced in 5b.2), or less where a channel ends at a wadi, a rise or another channel with water left, or runs off the map, where its gardens go on beyond the edge. Seeds 1 to 3: 25, 20 and 20 ha of gardens, from 28, 28 and 20 L/s; the map is 165 ha. The research put a village of 10 to 15 L/s on one qanat, and the sprint plan 20 to 120 ha on a map of this size: these lie in that range.
> - **The field `garden`**: 1 in a garden, a third at 15 m beyond its edge, needing `CHANNEL`. That people kept off their gardens is a guess, and so marked: no source gives it as a motive. Nobody weighs it yet: the Maghreb town of `tests/packs/oasis_town.py` builds over the gardens at the outlet (`looks/`, field `garden`). That is for the culture (5b.5).
> - **`look` draws channels**: every flow that meets no open water is drawn as a line 1.5 m wide in the colour of water, and the key says "channel" (`townkit/author/picture.py`). A river is drawn as before.
>
> **Where the contract was not enough:**
>
> 7. **What is watered is not land that people use.** The garden is ground the site keeps watered; the ground has no idea of fields (and 4.9a's `Farmland` is only for the saved file). So a house built in a garden leaves the garden as it was, and its water does not go on to new gardens further down. Who owns and digs the gardens is phase 8's (the sprint's "water shares" are left out).
> 8. **The saved file cannot show channels or gardens.** The land rows draw open water only where there is a `Flow`, and the viewer has no layer for either; `web/` is not changed in this phase.
>
> **Measured:** a land in 1.0 to 1.7 s, as before; the shapes add some 0.1 s. `try tests/packs/oasis_town.py --seeds 1-3`: 258, 270, 134 households, 19.4, 18.9, 14.7 s; the rules find nothing. `compare.py --new`: the kept river towns are the same. Picture: `planning/reviews/phases-4-5/oasis-land.png` (seeds 1 to 3: the outlets with their flow, the channels and their tails, the gardens, the wadi, the ways in and the start).

> **Handover, 5b.4.** What nature does on the oasis: water that weakens, and sand that comes. Both are processes of the site (`Oasis.processes`), in `packs/sites/oasis.py`. They see the ground only, as row 2 of the cause and effect says.
>
> - **`WaterWeakens`**: in a turn, each outlet may begin to fail (1 in 1000 a year, a guess); then it loses 1.5 % of its water a year (a guess) for 20 to 80 years (a guess). The research: a qanat changes only slowly from wet years to dry; the lower reaches lose water first; foggaras gave less as the water under them fell (documented). Its outlet and its channels are put in place by new ones with less water. Each channel keeps that share of its gardens, those nearest its outlet, and its tail moves up to the last of them (`weakened`). So the lowest gardens die first. That is done when there is 15 % less water than the gardens were laid out for (a guess, `notice`), and once more when the fall is over, so the ground is not changed in every turn. The process remembers, by the place of each outlet, until when it falls and how much is left.
> - **`SandComes`**: from one low edge of the map (drawn once: no sand on the higher ground), the sand lies 40 m in at first and its edge moves in 0.5 m a year (guesses; the research has 1.2 to 150 m a year, both weak, and those are times of overgrazing). A drift comes 1 in 50 years (a guess), round, 35 to 80 m across from middle to edge, at a chance place behind the edge of the sand. Gardens and 10 m round them hold it off. It raises the ground under it to 1.5 m above its highest cell, dry; what stands under it is lost with a chance of a half (`Harm`). Drifts are rare on purpose: after every move the ground works out its costs of going again, some 250 ms.
> - **Seeds 1 to 3, the land alone, 800 to 1900** (`oasis_land.py nature 1-3`): in seed 1 no outlet fails and 18 ha of sand lie in the south by 1900; in seed 2 both outlets fail (16.5 to 3.9 and 11.4 to 7.8 L/s; gardens 20 to 8 ha), and 12 ha of sand come from the west; in seed 3 the east outlet fails from 1400 to 1650 (10.5 to 3.2 L/s, gardens 20 to 14 ha), and 17 ha of sand come from the north, into ground the gardens left. With the town (`oasis_land.py years 2 --scenario tests/packs/oasis_town.py`): the larger outlet of seed 2 falls from 16.5 to 5.4 L/s between 900 and 1100, its long channel keeps only its upper gardens, and a drift lies over the bare stretch of a channel.
>
> **Where the contract was not enough:**
>
> 9. **A change to features alone leaves no record of what was lost.** `consequences.ground_moved` writes down lost and new water, and the area of a `GroundChange`. When gardens die, the area is empty and nothing is written: the town learns only that the ground changed, and a reason is given with the act. The dead gardens are not a record. Whoever owns them is phase 8's.
> 10. **`GroundChange` was not in `townkit.author`.** A process of a site that changes a feature must build one by hand. It is exported now: one name, with no change to what it does (`townkit/author/__init__.py`).
> 11. **`raise_` takes one level** for all the area. A dune is not flat; the drift is a flat-topped mound. A raise by a map of heights would open the ground.
> 12. **The cost of a move.** Every move works out the costs of going over the whole map again. A process that moves the ground often, as sand would in nature, is too slow. So sand comes in large, rare drifts.
> 13. **Sand does not choke a channel.** A drift may lie over a channel's line, and it carries water as before. Channels have no state that can be harmed; to choke one is a change to the feature, which `SandComes` could make, and did not: whether people dig it out is the town's to say, and there is no way for them to.
>
> **Measured:** `try tests/packs/oasis_town.py --seeds 1-3`: 258, 270, 134 households, 20.8, 25.5, 20.0 s (from 19.4, 18.9, 14.7); the water fell 0, 5 and 2 times, and sand came 5, 6 and 4 times; the rules find nothing. The towns are the same size: a fall changes no place where people stand, and nobody weighs the gardens. `compare.py --new`: the same. `describe` 8814 words. Pictures: `planning/reviews/phases-4-5/oasis-nature.png` (seeds 1 to 3 in rows, in 800, 1100, 1400, 1650 and 1900) and `oasis-years-2.png` (seed 2 with its town, every 100 years).

> **Handover, 5b.5.** A medina on the oasis: the Maghreb pack as it stands, with its context, on `packs/sites/oasis.py`, in `tests/packs/oasis_town.py`. Now for the medina's years, 800 to 1900 (it ended in 1100). Only `WearRoad.by_the_draw` is changed for it, as in 5b.1. No culture's word was added, and the culture names no site.
>
> - **Tanners by a channel, by the field they use by a river.** The field `water` of every town (`townkit/common/fields.py`) reads the open water of the ground and the line of every `Flow` on the map, whichever is nearer. A channel is a flow (5b.2), so the tanners' and dyers' `water` and `only_where={"water": 0.2}` find it, and `flow.below`, which measures along the nearest flow, takes them down the channels from the heart. On a river the line lies inside the open water: on seeds 1 to 8 of both valleys no cell is nearer the line, clipped to the map, than the water, so river towns are the same (beyond the map a river runs on where the map has no water, hence the clip). The ground's `distance_to_water` still means open water, for banks, floods, the stronghold and lanes. The oasis's own `water.drawn` is gone: it said the same. `meaning` and `measures` of `water` say "open or running water", and the cause of a tanner's plot in a kept town says "Nearness to water" (`compare.py --new`: rivertown 1, that text only, written again).
> - **Why there, and not in the site.** A site may not give a field of a name that is taken, and a map of drawn water in the ground would open the ground (finding 4). A `Flow` already says it "may be too narrow for the map of water", so the field of every town ought to read it. No capability is added: a culture that wants water asks for `water` on any land.
> - **The town rules find nothing** in seeds 1 to 8, 800 to 1900.
>
> **Where the contract was not enough** (going on from 5b.4):
>
> 14. **The common code takes a flow to be a barrier too.** The stronghold keeps to the heart's side of every flow ("also where it runs dry"), so a kasbah stands between two channels, and it keeps `bank` from open water only, not from a channel. A river is water and a barrier; a channel is water only. Not mended: no rule broke, and a kasbah was built in 6 towns of 8. A property of the feature, or a capability, would say which.
> 15. **Nobody weighs what only the oasis has.** The Maghreb pack has no `upstream` or `garden`. Households build over the gardens nearest the heart (0.3 to 3.0 ha of 0.9 to 25), and tanners stay where their channel was when the water weakens and its tail moves up (seed 7: their `water` is 0.31 in 1900). For phase 8.
>
> The diff of `townkit/kernel`, `townkit/ground` and `townkit/model` for phase 5b is empty. What the oasis taught is in `docs/redesign/1-foundation.md`, section 1.9.
>
> **Measured** (`try tests/packs/oasis_town.py --seeds 1-8`, four at once): 505, 494, 263, 370, 372, 298, 344, 300 households in 1900; tanners 15, 14, 8, 11, 11, 9, 10, 10; dyers 10, 10, 5, 7, 7, 6, 7, 6 (none before). 73.5, 77.9, 47.6, 61.1, 78.7, 52.2, 63.3, 80.4 s; alone, seed 8 took 78.6 s and seed 5 76.1 s: over the 60 s limit in five seeds, as the medina was before "Faster after 5.5". The map is 20 % larger than the medina's, and the dead end and the lanes seeing what is lacked cost most; the field `water` costs 0.7 s of 71. `planning/reviews/phases-4-5/oasis_medina.py 1-8`: among the homes where a tanner may live (`water` 0.2 or more), the tanners' `flow.below` ranks 0.65, 0.71, 0.48, 0.73, 0.82, 0.73, 0.78, 0.63 down (0 the highest, a half by chance); in the river medina, seeds 1 to 3, 0.57, 0.60, 0.75. Their `water` is 0.31 to 0.90, against 0.16 to 0.45 for all homes. A kasbah in 6 of 8, a wall in all 8; no market or shops in seeds 3 and 6, as before. `describe` is 2 words shorter. Pictures: `planning/reviews/phases-4-5/oasis-medina-1.png`, `oasis-medina-1-garden.png`, `oasis-medina-4-close.png`.
>
> - **Not done:** a culture that keeps off its gardens, digs channels or follows the water (phase 8); batch reports beside the old generator (it has no oasis).


> **Faster after 5.9b.** No town changed: medina seeds 1 to 3, the oasis medina (`tests/packs/oasis_town.py`) seeds 1 to 3, rivertown seeds 1 and 2 and the harbour town seed 2 are the same files, byte for byte, before and after; `compare.py --new` finds the kept towns the same. Profiled with py-spy (a sampler; cProfile hides who calls shapely), medina seed 2 and oasis seed 2. Four small places, each an answer kept while what it comes from is the same:
>
> 1. **What it costs to reach a street over the ground** (`over_ground_to_streets`, `common/cut_lane.py`): a sweep of the whole map from every street cell, asked again whenever a street changes. A street made wider keeps its cells, so the last answer is given while the cost of the ground and the cells of the streets are equal: 27 of 95 sweeps in medina seed 2.
> 2. **The hauls of rock** (`Ground.hauls`): one sweep of the whole map for each layer, for each new ground. Water that weakens on the oasis changes only the features, so the hauls of the ground before are given again while the cost and the outcrops are equal: 21 of 84 sweeps in oasis seed 2, some 2 s.
> 3. **How far along each flow** (`along_line`, `ground/ground.py`): kept for each line, not for the set of lines, so when one channel of several dries, the others are not measured again.
> 4. **Locking an answer** (`views.protect`) passes over records in a tuple without a call for each.
>
> Seconds of `grow` alone, before and after side by side at the same moment (the machine is noisy, by 5 s from one run to the next; two at once share it alike): medina 58.9 and 62.1 → 58.2 and 66.6 (seed 1, two runs), 66.5 and 69.0 → 66.4 and 68.5 (seed 2), 40.3 → 37.0 (seed 3); oasis 70.5 and 71.6 → 70.0 and 71.1, 83.0 and 83.8 → 79.9 and 79.9, 45.3 → 41.6; rivertown 29.0, 29.2 → 27.9, 28.2; the harbour town 37.2 → 36.3. **Still over the 60 s limit:** medina seed 2 (66 to 69 s), medina seed 1 at times (58 to 67 s), and the oasis medina in seeds 1 and 2 (70 and 80 s) and, from the batch of 5b.5, seeds 4, 5 and 8. No town was changed to meet it.
>
> **Not done, and why.** Where the time goes now, medina seed 2 (shares of the samples): the lanes and dead ends weighed against free places (`cut_lane.compare`) 23 %, of which ranking the places 9 and planning lanes 7; looking round 14 %, half of it the ways to each kind of centre; the free and open lots 7 %; a failed second wall 7 %; building and taking plots 17 %. No one place is large. (a) **The failed wall** (`Enclose.wall_round`, 0.6 to 0.9 s each, 8 times in medina seed 2 and in no other town grown here; all fail because the line would run off the map): the time is in one call, buffering some 100 pieces of houses by 125 m. The houses differ at every try, so an answer kept while they stand unchanged is never given again; leaving out the holes changes nothing but saves nothing; and no test before the buffer can say the line runs off the map, for that needs the line broken in two by the water as well. A cheaper buffer moves the corners of a wall that is built. (b) **The ways to each centre** and the lanes' plans are sweeps of skimage's MCP, 12.6 % of medina seed 2 and 27 % of the oasis; a sweep cannot be mended in part without changing which way is taken where two cost the same. (c) **The free lots** cut each lot by what is in its way in the order of a tree of shapes; asking only near what changed would change that order, and with it, it may be, the last digit of a lot. (d) `check`, before a town is grown, makes the land of three seeds at full size, for the coarser cells fail on the river: 2.6 s for each `grow`, outside the seconds of `try`. What would help most: plans of lanes kept for each place while nothing near it changes, and the dead end planning fewer lanes that would cut into a plot. Both are larger than a speed pass.

> **Handover, 5.10.** The packs whole. Ported from `scenarios/harbour.toml`, `scenarios/medina-harbour.toml`, the `[on.sea]` forms of `scenarios/cultures/maghreb.toml` and the `reclaim` of `scenarios/cultures/northwest-europe.toml` (the verb `quay` with `ground`, `rivertown/events.py`), with the old numbers and words.
>
> - **The scenarios.** `packs/scenarios/harbour.py` (north-west Europe on the green coast, 1000 to 1750) and `packs/scenarios/medina_harbour.py` (the Maghreb on the dry coast, 800 to 1900, with the earthquake of the dry valley). Each gives its site the processes of the old file: storm, silt and the sea taking land, with their years. `townkit check` finds nothing in either.
> - **The Maghreb on a coast** (`packs/cultures/maghreb/__init__.py`, `on_the_coast` and `by_the_sea`): the waterside crafts on courtyard plots (sea merchant 0.035, fisher 0.045, shipwright 0.012), tanners who shun the landing, three centre kinds and three compounds of the old file (the customs house and the arsenal of the governor, the funduq of foreigners of a body "customs"), the quay as one aim of the ruler, the founding words above the beach, and names overseas. The medina, with no landing, is the same, byte for byte.
> - **A quay nobody builds along** (`BuildQuay.plots`, the old `plots = false`): its street has no frontage (`Road.frontage`, read by `lots_of`), and it is not begun where a wall stands within `wall_room` of it.
> - **The waterfront that moves out** (`BuildQuay.in_front`, the old `quay` with `ground`): built further out in front of the quay that serves, which it buries (`buried`); northwest Europe's merchants have it as `reclaim`, once, when 100 households live there and a quay has stood 60 years (`stood_for(Quay, 60) & never_gone(Quay)`).
> - **The sea wall** (`Enclose.sea_gate`, `AlongTheShore` in `common/wall.py`): with a sea gate, the wall takes in the yards by the water and runs along the shore, and closes as the old shut wall did. On the last stretch, the way through nearest the landing in use becomes the sea gate, if it lies within 60 m of the water (a postern becomes a gate). The Maghreb's `wall` and `rewall` on a coast have `at_least` 0.6 and "Bab al-Bahr".
> - **Two mends found by the batches.** Those who come by water step onto a street within `ashore` of the landing, at its nearer end (`comers.begins_at`): behind a quay their start fell inside a plot, and the travellers gave up some 300 times and 800 more. A house whose plot frame crosses itself on a sharp bend is drawn on its frame made valid (`FrontHouse.outline`; harbour seed 3 crashed in 1315).
>
> **Seeds 1 to 8 of the four scenarios: the town rules find nothing in any of the 32**, with no list of known faults. Rivertown and the medina are the same files as before 5.10, byte for byte; `compare.py --new` finds the kept towns the same. Households, medians, new against old with events: rivertown 352 against 428, medina 406 against 471, harbour 353 against 392, harbour medina 419 against 434. Batch pages: `planning/reports/now/<scenario>-new.html` beside `<scenario>.html` (the old with events; `--quiet` no longer applies, since the new towns have their events). Tables in `planning/reviews/phases-4-5/README.md`, "5.10".
>
> **A market lost to the sea.** In the 32 towns the sea takes ground in three (harbour 5, harbour medina 3 and 6), but never a market: none stood there yet. In the forced town of 5.8 (`after_a_loss.py 1 2 3`), the heart moves 36, 100 and 98 m and a market place is found again in 1440, 1405 and 1480; the rules find nothing.
>
> **Seconds** (`grow`, several at once on 4 cores, so slower than alone): rivertown 20 to 30 (4 at once), medina 41 to 75 (4 at once; 65 and 75 for seeds 1 and 2), harbour 24 to 46 (2 at once), harbour medina 54 to 107 (2 at once; seeds 1 and 2 took 125 and 105 s while the tests ran beside them). The old: rivertown 16 to 40, medina 50 to 67, harbour 23 to 33, harbour medina 58 to 74 (4 at once). The harbour medina is far over the 60 s limit: the shops let by the waqf, rooms over streets and dead ends are tried hundreds of times in vain (`try`). Not changed for speed.
>
> **The count of the code** (`planning/reviews/phases-4-5/code_count.py`, its phase-5 section): against the whole old generator less what has no counterpart yet (the loader, mechanisms, roles, the past and the plan; 25535 parts), and without the oasis, 1.67 times, code only, and 2.06 with the packs. The phase-4 formula, whose set of what was ported is stale now, gives 2.67 and 3.48.
>
> **Left undone.** The old harbour's `decline` (3 of 8 old harbours, 4 of 8 old harbour medinas): it needs the times to see access by water, against row 385; a proposal for the review. The second rule of the old sea gate, `gate_at` (another gate within 120 m of the landing). `reclaim` comes once, with no latest year.

---

### Phase 6: one people after another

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
| 9.4 | `docs/how-it-works.md` written again for the new generator; `docs/authoring.md` for whoever writes a pack; `CLAUDE.md` | M | 9.3 |

---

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
| The design is wrong somewhere | Phase 3 is its trial, and small. What it teaches is written into `docs/redesign/` before phase 4 |
| The kernel grows opinions | The three structure tests, from the first task |
| Towns get worse and nobody sees | Batch reports beside the old generator's at the end of every phase; `sense` from phase 4 |
| Long works are never finished, or always | The drive to finish comes from causes: what is left to pay, what the whole is worth. Batches are looked at; no share of unfinished works is aimed for |
| Balance cannot be found in phase 7 | Phases 3 to 6 keep every date. Phase 7 moves them one at a time, each with research, and a date may stay `given` |
| Ordering of wants turns out arbitrary | Start with the order of today's turn (trades before households, the richest first), written as urgencies. Change it only for a reason that is written down |
| It is slower | A budget of 60 s for a town, measured at the end of each phase; the spatial index is in phase 1 |
| A pack reaches round the vocabulary | The test on imports; `check` runs it |

## Earlier decisions, read against this plan

Row numbers in this section are those of `DECISIONS.md` before it was pruned (git, commit `f5cfe26`); many of the rows named are no longer in the file, and this section is what is left of them.

All 360 rows of `DECISIONS.md` were read on Dec 28, 2026. Most are about one culture's numbers, the viewer, or how the old code is cut up, and are untouched or simply end with `rivertown/` in phase 9. The rows below are the ones that matter. Old rows are not rewritten; this table is where they are answered.

**Overturned.** These do not hold for the new generator. They hold for `rivertown/` until phase 9.

| Rows | Said | Now |
| --- | --- | --- |
| 3 | Scenario files are TOML, for comments and editing by hand (user) | A pack is Python (rows 354, 355) |
| 26, 61 | No expression language; an event is a flat table of `when` and `do` | Conditions are objects that print; logic is a class in the pack |
| 38, 60, 265 | One told thing in a turn; compounds wait for a turn with no event | No such limit. A body of people does one large work at a time |
| 143, 247, 262, 278 | What comes first follows the order of the list, and the order of the parts | Order follows urgency. Nature and the times come before people in every turn |
| 62 to 64 | Verbs in `events.py`; a verb raises before it changes anything | Projects; a transaction that gives up |
| 106 | How closed the lanes are is a table, `[lanes.closed]` | A project in the Maghreb pack (task 4.8) |
| 130, 131, 246, 266 to 270 | How files are laid over each other; which file may hold which table | `import`, `if`, and the order of lines. The rule inside them stays: nothing is replaced silently |
| 228 to 237 | Words and settings declared by mechanism, in `mechanisms.py` | Declared in the constructor of the thing that reads them |
| 216 to 227 | `People`, the name `sc`, who may read the scenario | The rule on what a pack may import |
| 293 | Sense learns what was free by wrapping methods of `Town` | The table of options of a project says it |
| 337 to 343 | A guide to the format "for someone who does not read Python", held to the loader by a test | The vocabulary is the guide (`townkit describe`) |
| 7, 207, 345 | The viewer towns, and what made them | Chosen anew in phase 9 |

**Called into question.** Each needs an answer, at the place named.

| Rows | The question | Where it is settled |
| --- | --- | --- |
| 76, 77, 81, 145 | The user set rates: hall, market and bridge in about 9 towns of 10, a wall in 3 of 4, a fire in 2 of 3, a plague in half; 200 to 600 houses. With causes in place of dates these are results, and row 335 already says how often a thing happens is not a target. Phases 3 to 6 keep the rates. Phase 7 cannot both keep them and stop steering | **The user**, before phase 7 |
| 71, 82, 311, 318 | After a loss the town's goal drops and comes back over 80 to 160 years; a share never returns; a market is founded again after 10 years | They are steering, kept until phase 7, and go with `arrivals` (tasks 7.2 to 7.4) |
| 238 to 245 | Roles (`apart`, `enclosed`, `shops`, `trade`), so that no code asks for a market by name. The plan drops `roles.py` and does not say what takes their place. Centres cover `trade`. What tells a lane to keep away, and a wall to take a thing in, is not said | Tasks 4.1 (lanes) and 5.1. It did not come up at R3.a. The need stands; only the module goes |
| 316, 317 | One heart, which moves only when its own ground goes | Centres (task 3.2). The heart stays special for now (R3.a, row 383); task 4.3 looks again |
| 300 to 309 | The site reports ground gained, ground lost and access changed; people may ask the site for ground and be refused (row 304) | Kept in substance, as what a process gives back and what the ground answers. The asking and refusing must not be lost: task 5.7 |
| 259 to 261 | An earthquake is nature, and harms houses by their material without taking ground. A process sees the ground only | Settled at R3.b (row 385): nature sees the ground only and gives a force, and common code asks each house. Materials come in 5.4 |
| 190, 276 | A culture lists the lands it was written for, and on another the loader warns and goes on | Not in the plan. Phase 5b is the first people on a land they do not know: settle it there |
| 178 | The caravan city gets a culture of its own, not the Maghreb with changes | Phase 5b puts the Maghreb pack on an oasis. That is a test of the site, and must not be shown or kept as the caravan city |
| 204, 296 | Known faults and senseless agents are listed by name in `tests/known.py`, checked both ways | Phase 5 aims at no list. If one is needed, it is kept the same way |
| 99 | The viewer colours the town by fields the scenario lists in `[[maps]]` | The file can hold them: `save` takes rows of the kind `map` from outside (1.9). Who draws the maps belongs to 3.1 (fields) |
| 210, and the habit in `CLAUDE.md` | After a change, run `compare.py` against `web/`, and refresh it | The new generator has no saved towns to compare with until phase 9. Until then: batch reports beside the old generator's, and from phase 3 a few small towns saved under `tests/` as its own measure |
| 212 | The report reads links between events from the scenario | It reads the pack instead (noted under "kept, with a small change") |
| 4 | Run steps back to back, and stop only for a decision that is the user's | Still so, and the design reviews of row 357 are such stops |

**Hold, and are easy to lose in a port.**

- **122, 200:** shapes are joined and cut on a 1 cm grid, or the geometry library loses plots. Any ported geometry needs it.
- **164, 184, 185, 335:** what a town shows of its past is a result. No measure of story becomes a target, and no number is changed to get one.
- **191, 252:** parts never name each other's contents; they ask about the town.
- **194, 324, 327:** nature does not choose, and has no condition on the size of the town.
- **199, 213:** rules and tools read saved records only.
- **65, 55, 281:** a random draw belongs to a named thing and the seed.
- **1:** no maps of a region.

## Open decisions

None blocks the work. One waits for phase 7: what a household does that never finds a home (task 7.3). The rest were settled by the user, and are in "What is settled" above. The first below was settled at review R1.a: plain dataclasses for records (row 367), and both tried again for the vocabulary at task 3.9.

1. **Plain dataclasses with checks of our own, or a library** (such as pydantic) for records and the vocabulary? To be settled at review R1.a, by trying both on three records. One way through is a library at the edge, where packs are written, and plain dataclasses inside the kernel, where speed counts.
