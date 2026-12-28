# Sprint 1a: tests, and cultures as parts

Dec 27, 2026. Status: done on Dec 28. What came of it is at the end: "Sprint 1a, as it ended". Followed by `sprint-1b-livelihoods.md` and `sprint-1c-caravan-city.md`.

## Goal

Make cultures easier to write, combine and reuse, without making towns duller.

- A scenario gets a third part, a **context**, for what happens from outside.
- A culture becomes a **people**: one object the code asks, not a file it reads from everywhere.
- Tests catch broken towns and keep the parts apart.

The model is at an early stage, and this sprint is still finding the abstractions. The aim is towns that make sense, tell stories and differ from each other (`what-makes-a-good-town.md`), not towns that stay as they are.

This sprint is worth doing even if the next ones never happen: every later culture gets cheaper.

## What is hard to change today

| Problem | Where | Effect |
| --- | --- | --- |
| A culture holds its whole history | Plague is in both `northwest-europe.toml` and `maghreb.toml`; the end of the western empire is in `roman.toml` | A period can't be shared by several peoples, nor a people moved to another period |
| The town *is* one people at a time | `Town.adopt` swaps `self.sc` whole; `.sc[...]` is read in about 50 places in seven modules | Two peoples at once is impossible, and it is hard to see what a culture controls |
| Some features are special names in code | `T.market` and `T.hall`, in `events.py`, `shore.py`, `past.py`, `town.py` | A bazaar or a citadel can only stand in for them by pretending to be them |
| Every culture must give every word and setting | `TEXTS` in `scenario.py`, `SETTINGS` in `layers.py` | The Roman and north-west European files hold words and settings only to satisfy the check |
| Small choices still in code | Rear buildings are always timber (`Town.yard`); an old wall is always stone (`past.finish`) | A desert town gets timber sheds |

## The parts after the sprint

How they talk to each other is in `parts-and-interfaces.md`. Read it before task 6.

| Part | Holds | Folder |
| --- | --- | --- |
| Site | Land, water, rock, climate, what nature does, and its own changes | `scenarios/sites/` |
| Context | First and last year; dated layers and events from outside: trade and its routes, rule, war, plague, faith | `scenarios/contexts/` (new) |
| Culture | One people: plots, streets, lanes, needs, agents, materials, words, names, its builders' techniques, and its **forms** for different lands. May use traditions | `scenarios/cultures/` |
| Tradition | A piece several cultures share, such as the institutions of an Islamic town | `scenarios/traditions/` (new) |
| Scenario | This culture on this site in this context: map, founding words, events tied to the place, who comes after | `scenarios/` |

**What goes where.**

1. Would the same thing happen to a different people in the same place and time? Context.
2. Does it depend on how these people build or what they want? Culture.
3. Would two cultures write it the same way? Tradition.

Record calls that are not obvious in `DECISIONS.md`.

**Principles.**

- **The model may change freely.** No test compares old scenario data with new.
- **Towns change only on purpose.** After each task, regrow the viewer towns and compare. Identical is the easy case. A change that can be explained, in a town that still looks right, is fine. One nobody can explain is a bug.
- **Data says what, code says how.**
- **Each mechanism declares what it needs**, and the loader checks only that. Verbs and fields already do this.

## Tasks

S is a small change in one place, M touches several, L needs design. Do them in this order.

| # | Task | Size | Needs |
| --- | --- | --- | --- |
| 1 | Test setup, town rules, small towns | L | |
| 2 | A script to compare viewer towns, and a report page | M | 1 |
| 3 | The people as one object | L | 1, 2 |
| 4 | Words and settings declared by mechanism | M | 3 |
| 5 | Roles instead of special features | M | 3 |
| 6 | Context as a third part | L | 3 |
| 7 | Move the existing context out of the cultures | M | 4, 6 |
| 8 | Traditions, and forms of a culture | M | 6 |
| 9 | Trade routes whose weight changes | M | 6 |
| 10 | Sense, against chance | M | 1 |
| 11 | The site moves its own ground | L | 5 |
| 12 | A guide to the format | S | 3 to 11 |

If time runs short, drop 9 first (1c then gives the city one trade volume), then the traditions half of 8. Task 11 has to stay: 1b needs markets and halls that can be lost.

The people object now comes before context. Contexts have to keep their own dates and events when one people follows another, and that needs a clean line between what belongs to the people and what belongs to the place.

### 1. Test setup, town rules, small towns

`pytest` and a `tests/` folder, run by hand. Nothing runs on GitHub.

- **Setup.** Pin library versions in `requirements.txt`, and put `pytest` in `requirements-dev.txt`. The trials here ran on Python 3.13, numpy 2.5.5, scipy 1.18.1, scikit-image 0.26.0, shapely 2.2.0 and networkx 3.7. Each town is grown once per run, in parallel, and shared by the tests that need it.
- **Quick set:** small towns, loader tests, one normal town. Aim for about a minute. **Full set:** a few seeds of every scenario. A new scenario joins by itself.
- **Rules every town must obey** (`tests/rules.py`, also usable from scripts):
  - standing plots do not overlap
  - every house reaches a road out of town
  - no lane crosses a standing wall without a gate
  - no house or plot stands in open water
  - nothing ends before it starts; every record has a maker and a cause
  - whatever a record points back to exists and is older
- **Two traps.** Plots change shape, so use the dated shapes in `was`; final shapes alone give overlaps that never existed. Saved files are rounded to 0.1 m, so measure how *deep* an overlap is, not its area, or test the town before it is saved.
- **Known exceptions.** Five old lanes cross walls: Millcaster 3, Marlhaven 1, Stancester 1. List them; do not loosen the rule.
- **Small towns for new behaviour** (`tests/scenarios/`). A trial grew towns of 45 to 112 households on small maps, with the events and checks taken out:

| Culture | Map | Households | Years | Seconds each |
| --- | --- | --- | --- | --- |
| North-west Europe | 700 m | 46 to 49 | 200 | 1.4 |
| North-west Europe | 900 m | 64 to 72 | 300 | 2.3 |
| North-west Europe | 900 m | 108 to 112 | 300 | 2.9 |
| Maghreb | 700 m | 45 to 46 | 200 | 2.6 |
| Maghreb | 900 m | 65 to 66 | 300 | 5.3 |
| Maghreb | 900 m | 105 to 106 | 300 | 6.7 |

  Six seeds each, none failed. So a small-town test costs seconds. Write one helper that takes a scenario and a few changes and gives a grown town. Each test then adds back the one event or layer it is about.

*Done when* the rules run on all five scenarios, each has been seen to fail on a town broken on purpose, and one small town (say, a wall with gates) is the pattern for the rest.

**Handover, task 1.**

*Built.* `pytest` runs the quick set (94 tests, 31 s on 4 cores) and `pytest --full` everything (178 tests, 3 min 42 s). Both pass.

- `tests/rules.py`: six rules, for a grown town (`from_town(T)`) or a saved one (`from_file(path)`). Also a script.
- `tests/known.py`: faults in today's towns, by record id. A new fault fails, and so does a listed one that has gone.
- `tests/towns.py`: `whole(name, seed)`, and `small(name, seed, events, houses, years, metres, changes)`.
- `tests/test_rules.py` breaks a small walled town on purpose, for every rule, as grown and as saved. `tests/scenarios/test_wall.py` is the pattern for small towns. `tests/test_loader.py` holds the loader tests.
- The full set grows seeds 1 to 3 of each file in `scenarios/`. A new scenario joins by itself.

*Differs from the plan.*

- Six viewer lanes cross walls, not five: Ras al-Qasab has one too (lane 385). Three of the six cross their wall twice, and have a gate at one crossing only. The cause of nearly all is one line: `raise_wall` opens no gate within 45 m of another. It is common, also in towns not in the viewer: 9 streets in `medina-harbour` 1, one of them a main road.
- The rule for ways out found houses that lose their street: 13 plots in Stancester, one in Millcaster, the amphitheatre in Aldcaster, the kasbah in Ras al-Qasab. The three causes are in `known.py`. The generator was not touched.
- `road` on a plot is not a pointer back but an address, rewritten when a street is replaced. So the rule asks only that the street stood at the same time.
- A run in parallel needs `pytest-xdist`. The pins need Python 3.12.

*The next tasks need to know.*

- A changed town has new ids, so its entries in `known.py` will fail. Print the new list with `rules.py`, say why it changed, and then edit it. Mark tests that use one town with the same `xdist_group`, or it is grown twice.
- **A crash, not fixed.** `cut_back` builds a house on a plot that stands empty. When somebody moves in, `resettle` fails with `KeyError: 'gaps'`. To see it: `towns.small('roman-grid', 1, events={'plan': 50, 'empty': 250, 'resettled': 450}, years=700)`. Any town of courtyard plots that has empty houses can meet it.
- A few plots of strips never get a house: they are halves with no street front (plot 1916 in Copewade, 1462 in Ellerwick, 1267 in Stanbridge). They count as households. No rule covers them.
- A house that stays when two plots are joined still names its old plot (`plot`), which has ended. This matters for task 3, where each house records its people.
- Intersect shapes with `grid_size=.01`. Without it, harbour 3 seemed to have two plots on top of each other.
- Today's code gives Copewade (seed 2) and Millford (seed 3) exactly as saved, record for record. The other viewer towns were not regrown.

### 2. A script to compare viewer towns, and a report page

**Compare.** `tools/compare.py` regrows the viewer towns and says what differs from `web/`: how many records, of which kinds, from which year. It needs a list of what made each town. From the saved files:

| Scenario | Towns and seeds |
| --- | --- |
| `rivertown` | millford 3, harrowbridge 10, stanbridge 15, copewade 2, harrowhythe 11, ellerhythe 7 |
| `rivertown`, river moved | millford-moved 3 (the shift is not in the file; the README example uses `--river 150`, so try that) |
| `medina` | ayn-al-qasab 9, wadi-al-kharrub 8 |
| `harbour` | ellerwick 7, harrowwick 11, marlhaven 19 |
| `medina-harbour` | ras-al-qasab 9, marsa-as-sarw 23 |
| `roman-grid` | stancester 47, aldcaster 38, millcaster 33 |

Put this in a file the script reads, and have `generate.py` write the scenario and options into the town's `meta` from now on. First confirm that today's code still gives these towns; that has not been checked.

**Report.** `tools/report.py SCENARIO SEEDS` writes one page: small maps side by side, each town's events and eras on a timeline, which events followed from others, the longest quiet stretch, how often each event happens at all, and the number of different causes in the records. No thresholds. Save one report of today's scenarios before task 3, as the thing to compare with.

*Done when* a changed weight gives a readable difference, and the report exists for all five scenarios.

**Handover, task 2.**

*Built.* Today's code gives all 17 viewer towns exactly as saved, byte for byte. The river of `millford-moved` was moved 150 m, as guessed.

- `tools/viewer-towns.toml`: what made each viewer town. `generate.py` and the tools write `scenario` and `options` into `meta`. The files in `web/` now have them, and nothing else in them changed.
- `tools/compare.py`: regrows the viewer towns and says what differs. 2 min 35 s for all 17 on 4 cores, 30 s or so for one or two. Takes names of towns or scenarios, `--against DIR` and `--write`. The exit status is 1 if anything differs.
- `tools/report.py SCENARIO SEEDS`: one page with maps at one scale, timelines, chains of events, a table of numbers, and how often each thing happened. Works without a server, in light and dark.
- `planning/reports/before-task-3/`: seeds 1 to 8 of all five scenarios, 220 to 380 kB each. Eight seeds take one to two minutes.
- `tests/test_tools.py`: 10 quick tests, on saved towns.

*Differs from the plan.*

- The report also shows eras, foundings (churches, mosques, inns) and households at the end. A quiet stretch is given twice: with events only, and with eras. Foundings do not break it.
- The number of different causes counts the texts in both `cause` and `why`.
- `--write` ends with status 0, because `web/` then holds what the code gives.

*The next tasks need to know.*

- **When towns change on purpose:** explain the change, then refresh `web/` (`compare.py --write`) and `tests/known.py` in the same commit. The next task then starts from a clean comparison.
- Work in steps with `--against DIR --write`: it saves today's towns in a folder of your own, to compare the next step with.
- Records are matched by kind, first year and first shape, never by id. If only ids moved, the tool says so, and still counts it as a difference, because `known.py` lists ids.
- Read the first year that differs, and what differs in it. What comes later is mostly knock-on: a tanner's weight for water, changed from 2.4 to 1.8, moved one tannery in Millford in 1035, and of more than 2,700 buildings 49 stayed the same, none of them from after 1205.
- The tools read saved rows and the loaded scenario, never the `Town` object. They call `Town(seed, river, sc, tilt).run()`, `export` and `scenario.load` in `tools/grow.py` only. From the scenario the report reads `events`, `layers`, `agents`, `people` and `then`. If task 3 or 6 changes what `load` returns, look there and in `report.py`.
- A new condition on an event shows up in the report by itself, as a question about the town. If it names an event or an era, add it to `LINKS` in `report.py`; if it is only a date, a chance or a size, add it to `PLAIN`.
- `port_below` is shown as a question. The data does not say which event made the port worse. `stranded` is in the log but is no event of the scenario, so its cause (silting) is not shown.
- In Roman towns the longest quiet stretch is often the time when nobody lived there.
- What the reports show, for later sprints: medinas are quietest, with 320 to 740 years without an event in all eight, nearly always up to 1900. In five of eight river towns, six of eight medinas and one of eight harbours nothing follows from anything else. In the medina harbour two events never happen: the walls built again (they were torn down in 2 of 8) and the quay rebuilt (the sea took land in 1 of 8). Eight seeds are too few to say more.

### 3. The people as one object

A `People` class in a new `rivertown/people.py`, holding what `Town.adopt` sets up: plot form, words, names, layers, trades, rules for dead ends, event fates, growth.

| Belongs to the people | Belongs to the place |
| --- | --- |
| plots, streets, lanes, agents, materials, words, names, land value, country, techniques | map, land, rock, time, the context, everything that stands |

- `Town.peoples` is who has held the place, in order; `Town.people` is who holds it now. They replace `periods`, `cultures` and `self.sc`.
- Start with an object that wraps the scenario tables, and replace reads module by module: `fields`, `export`, `events`, `shore`, `plan`, `past`, then `town`. One commit each.
- Prefer a few plain attributes (`people.streets['cut']`, `people.materials`) over a method for every question. Add a method where there is a rule behind it: `people.word('gate', place=...)`, `people.setting('trade.volume', t)`.
- Every plot, house and compound records its people. `export.form` and the viewer's "People" colouring read that instead of comparing dates.
- `adopt` becomes "a new people arrives and is now the one that builds". Sprint 1c's last task lets more than one build.
- Names of random streams stay as they are (`more = [n]` for the n-th people), so towns should come out identical from this task.

*Done when* a structure test finds no scenario data read outside `scenario.py` and `people.py`, and the viewer towns are identical or the difference is explained.

**Handover, task 3, step 1.**

*Built.* 14 viewer towns are byte for byte the same. The three Roman ones differ in nothing but the new key `people`, and are saved again.

- The crash from task 1 is fixed. A lane cut back a plot whose house stood empty, and `cut_back` built a new house there for nobody. That house had no `gaps`, which `resettle` looks for. Now the house goes, and the next household builds.
- `rivertown/people.py`: `People`, one people's tables, what is drawn for them, and when they held the place. `Town.peoples` holds who has been here, `Town.people` who builds now, `Town.coming` who is still to come (scenario tables, as loaded).
- `events.py`, `fields.py`, `export.py` and `docs/figures.py` read no scenario data any more, apart from the loader's checks (`check(sc)`).
- Every record has `people`, the number of who held the place when it was made. It is saved for plots, buildings and compounds, if not 0. `export.form` and the People colouring use it.
- `tests/scenarios/test_resettled.py`: a small town that empties and is settled again. It covers the crash, the change of hands and `people`.

*Differs from the plan.*

- `periods` and `cultures` are gone already, not just less used. Keeping them beside `peoples` meant writing everything twice. For that, `succeed` in `past.py` and `adopt`, `events`, `now` and `closing` in `town.py` were changed. `T.layers`, `T.fates` and `T.done` are gone too: they are on the people.
- `people` is on all records, not only on what is built. It is one line in `Town.add`, and gives ruins and other shapes their form without comparing dates.
- A people has two closing questions: `closing` is their own, and `asked` comes from the event that brought them.
- `Strips`, `Courtyards` and `Layers` take their own tables, not the whole scenario.
- The loader refuses a text with a quote in it that nothing fills in.
- `web/3d.html` has no People colouring, so nothing changed there.

*The next step needs to know.*

- **What is left for step 2.** `adopt` still sets the old names `self.sc`, `form`, `texts`, `names`, `trades`, `closed` and `base` on the town, in one line marked as such. Take that line out last. The reads:

| Module | Reads |
| --- | --- |
| `shore.py` | `chart`: the name of the water (use `T.land.water`). `tide`: `drains` of the site (give `Land` an attribute, as for `water`). `quay`, `link`: `streets['cut']`. `link`: the text `lane_cut` |
| `plan.py` | `streets['setback']`, four times: `lay_grid` three, `wall_grid` one |
| `past.py` | `materials` in `ruin`, `salvage`, `rob`. `lanes`, `streets['cut']` and the texts `lane_cut`, `lane_old`, `lane` in `reopen`. `T.trades` in `succeed`, and `T.coming[0]['names']`, which reads the tables of a people not here yet |
| `town.py` | 32 reads of `self.sc` besides the line in `adopt`, and all of `self.texts`, `names`, `form`, `trades`, `closed`, `base`. `run` holds `growth` in `G_`, and reads it again after an event. `check` reads `checks`, which belongs to the place |
| `Town.__init__` | `time`, `names` (for the first name and the places outside), and `maps` of all peoples, for `charts` |
| `land.py` | `map`, `site`, `rock` and `ford_wait`, all in `Land` and `River`. It is site data. Decide whether the structure test lets `land.py` read it |

- `lane_old` is where `has_word` is needed: `word('lane_old' if has_word('lane_old') else 'lane')`. `add_road` tests `gate_later` in the same way. Nothing calls `has_word` yet.
- `salvage` finds a material's name with `is`. `people.materials` holds the same tables, so that keeps working.
- `T.dead_ends` is not `people.closed`. It is the rules of the dead ends that stand, which may be an earlier people's.
- `p['form']` on a plot is the form it was marked out in, and `people` says who marked it out. A plot joined from two Roman ones is the later people's, with a Roman form.
- `size`, `booms`, `slumps` and `waning` stay on the town: they are what events did to it. `adopt` starts them afresh.
- `succeed` runs inside `events`, so after `happen` the town may have another people. `events` keeps the old one in `p` for that reason.
- In `test_resettled.py` the rule `ways_out` is left out: this town shows the known fault `emptied`.

**Handover, task 3, step 2.**

*Built.* All 17 viewer towns are the same after every commit.

- `shore`, `plan`, `past` and `town` ask the people, the land or the thing itself. The old names on the town (`sc`, `form`, `texts`, `names`, `trades`, `closed`, `base`) are gone.
- `Town.__init__` hands the scenario out and keeps none of it but `time`, `least` (from `[checks] houses`) and `coming`.
- A people draws the name of its town when it arrives (`People.town`). `People.naming` is the stream, and names the places outside after that, for the first people and for later ones.
- The land keeps `water`, `drains`, `places` and `weight` as values. `Land.site` is gone.
- `tests/test_structure.py`: no scenario data is read outside `scenario.py` and `people.py`. The functions that may are listed there with reasons. Planted reads show that it works.

*Differs from the plan.*

- `succeed` no longer reads the names of the people to come. They arrive first, and then name things.
- `charts` gets its fields as each people arrives, not from all of them at the start.
- `run` reads `growth` and `base` once a turn, after the events and new compounds.
- The test also forbids `T.coming[...]`, `people._texts` and calling the loader. A second test checks that the land holds none of the scenario's tables. No test follows a table that some other code keeps under a new name.

*Left as it was, but it looks wrong.* The people of the day are asked about an older people's things. Nothing fails in the scenarios of today: the later people know the Roman materials, and Romans have no dead ends.

| Where | What it asks | What could go wrong |
| --- | --- | --- |
| `events.damage` | `people.materials` for the material of every house hit | Fails if a house is of a material these people do not know |
| `past.ruin` | The same, for a building that falls in | An older stone building leaves no ruin if they do not know its stone |
| `past.salvage`, `past.rob` | Ruins of a material by its name in their own table | Stone that only the older people had can never be used again |
| `Town.cut` | `people.form.yards`, for what it costs a lane to cross any plot | A lane passes a Roman courtyard house as easily as a strip with a yard behind it |
| `Town.blocked`, `span`, `beside`, `fit`, `events.market_street` | `people.form.union`, for joining outlines of plots of any form | Slits or overlaps between plots of two forms |
| `Town.age`, `beside` | `split_over` and `join_up_to`, for plots of any form | May be right: these people decide what is too wide. The widths were chosen for their own form |
| `Town.adopt` | `dead_ends` is replaced as soon as the new people have rules of their own | Older dead ends then get the new setback and `keep` |
| `join_roads`, `survey`, `cut` | `closed['branches']`, for dead ends of any people | The same |
| `fields.privacy` | `people.closed` | Where the new people lay out no dead ends, living in an old one counts for nothing |
| `Town.emitters`, `short` | `trades`, for plots kept from before by a trade both have | The old tannery smells as the new people's do. May be right |
| `Town.act` | Compounds of any people under the same agent name | An older church serves the newcomers. May be right |

*The next tasks need to know.*

- **`sc` means the scenario, always.** Do not use the name for anything else. New code that needs a table asks `T.people`; a loader's check is called `check(sc)` and goes in the test's list with a reason.
- **Task 4.** Every word goes through `People.word` or `has_word`, and every setting through `People.setting`, which only `Town.now` calls. A test can wrap those to see what is read. Some names are put together or chosen while running: `material.<name>.pull` in `Town.material`, the six `plot_...` words in `Town.claim`, and `lane_old` or `lane` in `past.reopen`. `has_word` is used twice: for `gate_later` in `add_road` and `lane_old` in `reopen`. `setting` fails on a name that has no base value, so neutral defaults go where `People` makes its `Layers`. The materials in code are still in `Town.yard` (timber) and `past.finish` (stone).
- **Task 5.** `T.market` and `T.hall` are read in `events`, `past`, `shore` and `town`. A role on a feature belongs to the thing that stands, so keep it on the record, not on the people.
- **Task 6.** What must outlive a change of people:
  - Make the context in `Town.__init__`, before the first `adopt`, and keep it on the town. `adopt` starts afresh all that is on `People`, and `size`, `booms`, `slumps` and `waning` on the town.
  - Layers: `Town.now` is the one place that asks for a setting at the present, and has to combine both. Conditions with `layer` are asked in `Fate.ready` (`events.py`), through `T.people.layers`.
  - Fates and what has happened: `Town.events` goes through `people.events`, `fates` and `done`, and `Fate.ready` reads `T.people.done` for `after`. `Town.events` holds the people of before in `p`, because the event may bring another. An event of the context has to be written down in the context's own `done`.
  - `Town.closing` and `export` (`known`, the eras in the file) go through the peoples as well.
  - The loader lays all parts into one table. It has to keep the context's events and layers apart, or a `People` draws them again. `People` reads `time.step` from its scenario; take it from the town once `[time]` is the context's.
  - Fates draw by `[seed, 8, id, *more]`, and layers the same with 7. A context's should have no `more`, which also keeps today's dates for the first people.
  - Add the context's module to `READERS` in `tests/test_structure.py`.
- **Task 9.** The places outside are named in `roads.destinations` and again in `succeed`, both with `people.naming`. `destinations` also draws where they lie from that stream.
- **Task 11.** `Town.least` is where `[checks] houses` ends up. `Town.check` alone reads it.

### 4. Words and settings declared by mechanism

- Each mechanism lists the words and settings it reads, as verbs list their parameters. Rooms over lanes: `cover`, `cover_use`, `lane.cover_rate`. Gates opened later: `gate_later`.
- A mechanism is on when the data turns it on. The loader asks only for what is on, and says which mechanism wanted a missing word.
- **Settings get neutral defaults** from the mechanism: `trade.volume` 1, `lane.cover_rate` 0, `plot.merge_rate` 0. All three cultures now write `trade.volume = 1.0`, and two write zeros only to pass the check.
- Move the two materials out of code: rear buildings take the culture's `yard_material`; an old wall takes the material of the wall it came from, so `enclose` gets a `material`.

*Done when* a culture without rooms over lanes needs neither their words nor their setting, and a test shows that every word and setting read while a town grows was declared.

**Handover, task 4.**

*Built.* The towns differ from before in one key: walls now say their `material`. Old walls and sheds have a material from the data, but it is the same as before in all towns. No draw, shape, date or number of records changed.

- `rivertown/mechanisms.py`: which words and settings each part of the generator reads, the neutral value of each setting, when each part is on, and the check on `[texts]`. The table of all mechanisms is in `docs/how-it-works.md`, "Mechanisms".
- A verb declares its words with `words=`, `stands=` and `settings=` in `@verb(...)`. `words` are read when something is made, `stands` as long as it stands.
- Neutral settings are filled in where `People` makes its `Layers`.
- `[plots] yard_material`, and `material` for `enclose` and `wall_grid`. The kind of parameter `material` is checked against the materials of the culture.
- `Town.made_of(building)`: the properties of the material of a building that stands. `damage` uses it, and no longer stops the town on a material the people of the day do not know.
- `tests/towns.py` listens to every question a people is asked in any town grown for a test. `towns.undeclared(T)` lists those nobody declared. `tests/scenarios/test_mechanisms.py` asks it of four small towns that use every verb and every mechanism, and `test_towns.py` of the whole towns.
- The viewers name the material of a wall. In `index.html` an old wall has the colour of its material; in `3d.html` a wall of earth is brown. `3d.html` called everything but stone timber, and now gives the right name.

*What the cultures dropped.*

| Culture | Words | Settings and other keys |
| --- | --- | --- |
| North-west Europe | `plot_closed`, `cover`, `cover_use` | `trade.volume`, `lane.cover_rate`, `plot.merge_rate`, the pulls of stone and brick |
| Maghreb | `plot_ring` | `trade.volume`, `building.max_floors` |
| Rome | `plot_ring`, `plot_closed`, `plot_market`, `split`, `lane_trade`, `cover`, `cover_use` | `trade.volume`, `lane.cover_rate`, `plot.merge_rate`, `[plots] split_over` |

*Differs from the plan.*

- Rear buildings did not change anywhere. Only strips have back yards, and the one culture with strips uses timber. The Maghreb never had a shed. So `yard_material` is asked only of a culture with strips and of people who come after one.
- `split_over` became optional, so that splitting plots is a mechanism like the others.
- `wall.worth` and the like do not exist yet, so no verb declares a setting today. `settings=` is there for task 6.

*The next tasks need to know.*

- **A new word or setting** has to be declared, or the loader refuses it. If it is declared and nothing reads it, or it is read while its mechanism is off, `test_mechanisms.py` fails. A new verb has to be added to one of its small towns.
- **Task 5.** `plot_market` is read in `Town.claim` if `T.market` is there, and is declared as `stands` by `open_square` and `market_street`. When a compound can be `enclosed` or hold `shops`, a mechanism has to declare the word for it, with `stands`, because a feature with a role outlives its people.
- **Task 6, settings.** `mechanism(...)` without `on` looks at `[settings]` and `[[layers]]` of the people's own scenario (`moved`). A layer of a context that raises `lane.cover_rate` has to count too, or the words `cover` and `cover_use` are not asked for and the town stops. As long as the loader checks the combined tables this works by itself; once a context's layers are kept apart, hand them to `at_work`. `neutral(sc)` gives the names of all settings, for checking a context's layers. A context cannot know the materials of a culture, so `material.<name>.pull` is refused if that culture has no such material.
- **Task 6, events.** A verb needs its words whoever uses it. A context's `unenclose` or `depopulate` needs none, but `enclose` in a context needs the gate words of the culture, and a `material` the culture knows. The message names the verb.
- **Task 8.** A tradition or a form is laid under the culture before the check, so it may bring words, and mechanisms with them. Checks run on the sum. A later people is checked with the scenarios of those before (`checked(sc, before)`), so a form for a land has to be laid before that.
- Not changed: the other rows of the table in the handover of task 3. `past.ruin`, `salvage` and `rob` still ask the people of the day.
- Rammed earth is known for the walls of Fez. For the other towns of the Maghreb it is a guess.

### 5. Roles instead of special features

A feature gets roles in data, on the event or agent that makes it, and code asks for the role.

| Role | Meaning | Asked today by |
| --- | --- | --- |
| `apart` | Lanes keep their distance | `offhall`, in `Town.lane`, `way`, `nook`, `cut` |
| `enclosed` | A new wall takes it in | `events.round_houses` |
| `shops` | Holds the cells shop trades rent | the shop code in `town.py` |
| `trade` | Closed when nobody comes to trade | `past.finish` |

The hall gets `apart` and `enclosed`; the market gets `enclosed`, `shops` and `trade`. There is no role for what the sea spares, because it will spare nothing (task 11). Until then `bites` keeps its rule, asking for features that are `enclosed`. (The earlier plan had one role, `centre`, for the first two, but the market is walled in and lanes do not keep away from it.)

- `T.with_role('enclosed')` gives all standing features with a role. `offhall` becomes a map worked out from features with `apart`.
- "There is one already" becomes a rule in data: a verb's optional `most`, 1 by default, so a town can have two bazaars.
- `T.wall` and `T.bridge` stay single for now. A second ring of walls is common in history, but nothing in 1c needs both standing at once.

*Done when* `T.market` and `T.hall` are gone, and a small town with a compound that has `shops` lets shops in it.

**Handover, task 5.**

*Built.* All 17 viewer towns are the same.

- `T.market`, `T.hall` and `T.offhall` are gone. `T.landmarks` lists what events have put up that stands. Each record has `roles`, `margin`, `c` (the point it was laid out round) and `open` (whether lanes may cross it). None of these is saved.
- `T.with_role(role)`: landmarks and compounds with a role, oldest first. `T.lose(record, why)` ends either sort, with its buildings and shops, and returns the buildings that stood. `T.lane_ground()` is the map of where lanes may run.
- `rivertown/roles.py`: the four roles, one sentence each, and the check.
- A verb that puts up a landmark is registered with `makes` (the kind of record), `can` and `must` (roles). It takes `roles` and `most` by itself.
- Shops: each cell says whose it is, in `of`. A compound with a `yard`, the role `shops` and `shops = { front, depth }` has them round the inside of its yard.
- `tests/scenarios/test_roles.py`: a trading hall with shops, two suqs, two squares, two halls with and without `apart`. `tests/test_structure.py` refuses the names.

*Differs from the plan.*

- An open square cannot have `shops`, since it holds no cells. The north-west European market has `enclosed` and `trade`. `market_street` must have `shops`.
- The two markets cannot be `apart`, because they are made of streets.
- The rule for walls: everything `enclosed` within 130 m of the houses and the 70 m round the heart is taken in. What does not touch them brings the ground between it and the heart. A strip for the market too moved the walls of `ayn-al-qasab` and `marsa-as-sarw` a little. This wording moves none.
- A second `open_square` could not stand at the heart as well. It goes where a busy street runs among many houses, 90 m or more from any landmark.
- Lanes go round a hall also without `apart`. Before, only the distance kept them out of its buildings.
- `plot_market` is declared by a mechanism of its own, "a place to trade", which is on where anything has the role `trade`.
- The shop houses of a market that closes now end with it. Before, they stood on for good. No viewer town had such a case.

*The next tasks need to know.*

- **Task 6.** A condition that asks what stands can use `T.with_role`, `T.landmarks`, `T.walled` and `T.bridge`. What stood once is in `T.f`, with `end` and `why`. Nothing asks yet how long ago something was lost. A context whose event gives the role `trade` turns on "a place to trade", so `roles.given` has to see its events, or `plot_market` is not asked for. `T.people.done` tells whether an event has happened, not whether what it made still stands.
- **Task 8.** `roles` and `shops` on an agent are plain keys, so a tradition can hold them, and a culture on top can replace them. A list is replaced whole. `shops` the role and `shops` the table have to come together, and the check runs on the sum. The funduq has no roles today. The forum of a planned town (`lay_grid`) has none and cannot be given any.
- **Task 11, losing a market or hall.** Call `T.lose`. In `drown` the loop goes through `T.compounds` only; add `T.landmarks`, and take the role out of `bites`. What still assumes that a market or a hall is there, or stays:
  - An event happens once, so its market is never founded again. A second event can do it: one that is lost no longer counts for `most`.
  - `attract` adds its households for good.
  - `open_square` and `market_street` start from `T.heart`, `heart_road` and `heart_dir`, which never move.
  - After `T.lose` the slots round a square stay as they were, on the old edge, and the way up to a hall is `kept`, so `abandon` never gives it up.
  - `past.finish` closes places of trade, compounds, wall and bridge. A hall stands on in an empty town.
  - `damage` goes round compounds and does not look at landmarks.
  - A market street that loses a part is not handled: `T.lose` takes all of it.
- **Sprint 1c.** Shops are shared out over the whole town: the `share` of a shop trade is of all shops, in every market and yard together. Where nobody has the project "shop", the cells stay empty, and nothing warns of it.

### 6. Context as a third part

- `[parts]` takes an optional `context`. A context may hold `[context]` (title), `[time]`, `[[layers]]`, `[[events]]`, `[[routes]]` (task 9) and names for the places its routes lead to. Any other key is refused by name.
- Parts are laid in the order culture, site, context, scenario. As now, two parts may not set the same thing.
- **`[time]` moves to the context.** The first and last year are the period, not the people. `[growth]` stays with the culture for now, though its `mid` is also a year; writing it as years after founding would let a people move to another period.
- **Event order.** Events are tried in list order, one a turn. Context events go after the site's; `before` moves one forward.
- The viewer says which part each event and layer came from.
- Leave space for more settings that contexts change. Sprint 1b adds the pressure of people outside and the weight of rule, beside `trade.volume`.

**Events that refer across the line.** Moving events apart breaks two links in today's files:

| Event | Waits for | Trouble |
| --- | --- | --- |
| `conquest` (to context) | `after = "wall"` (culture) | A context can't know the ids of every culture |
| `rewall` (culture) | `after = "conquest"` (context) | Without that context, the loader refuses the culture |
| `unwall` (culture) | `layer = "artillery"` (context) | The same |

**Events ask about the town, not about other files.** New conditions replace the names:

| Event | Asks |
| --- | --- |
| `conquest` | Is there a standing wall? |
| `rewall` | Did we lose our walls, and how long ago? |
| `unwall` | Are walls still worth having? A setting, `wall.worth`, is 1 by default, and the `artillery` layer lowers it |

`port_below` already works this way. `after` stays for events in the same part, and naming one in another part is an error.

**One people after another.** Today `adopt` draws all events and layers anew and forgets which have happened. For a context that carries on, that would let one plague strike twice, or an era change its date at the handover. So a context's layers, fates and list of what has happened belong to the town, and only a culture's start afresh. In `[[then]]`, a later people keeps the context unless its entry names another.

*Done when* an empty context gives the same town as none; a context that sets what a culture sets is refused with a clear message; and a small town that changes hands keeps the dates of its context.

**Handover, task 6.**

*Built.* All 17 viewer towns are the same but for the new key `part` in `meta`. Of seeds 1 to 8 of both harbour scenarios, one has events at other dates: in `medina-harbour` 3 the new quay comes in 1650, not 1580. Its port was bad from 1495, but the quay fell dry only in 1565, and now the wait starts there.

- `[parts]` takes a `context`. `scenario.py` reads each part with `read_part`, compares them with `apart`, and lays them in the order of `PARTS`. `CONTEXT` is what a context may hold, `ONLY` which parts may hold a table.
- Every event and layer has a `part`. The loader writes it.
- `rivertown/outside.py`: `Outside`, the events and layers of the site or of one context, with their dates and what has happened. `T.site`, `T.context`, and `T.contexts` for all there have been. `T.owner(e)` says whose an event is. `T.now` puts all layers together, and `T.eras` lists those that reached the town.
- `[[then]]` takes a `context`. `followers` decides which one holds, and `carry_on` puts what goes on into the later people's lists.
- Six conditions that ask about the town, in `CONDITIONS` (`events.py`, `shore.py`). `rewall`, `conquest`, `unwall`, `new_landing` and `rebuilt_quay` use them.
- `tests/scenarios/test_context.py`, with test contexts as text. `towns.variant` makes a copy of a scenario with a context.
- The viewer (`index.html`) has the part in the tooltip of the line under the map. `3d.html` does not. The report shows `below` as "wall.worth below 0.5".

*Differs from the plan.*

- The harbour events broke the rule too: they waited for the site's `silting` and `drowning`. They now ask what became of the last quay.
- `[time]` is checked: it needs `start`, `end` and `step`.
- `Town.site` was a method; it is called `ground` now.
- A bare culture that comes later now has the site's events. Before, it had none.

*The next tasks need to know.*

- **Task 7, what to move.**
  - The table in section 7 holds, with `[time]` of each culture. Name the contexts in all five scenarios. `roman-grid` names `roman-west` and keeps its `[time] end`. Its later people get `medieval-europe` through `rivertown.toml`, and the dates stay, because the draws are the same.
  - Then take `'culture'` out of `ONLY['time']`. A culture with a `[time]` is refused from then on. No list says which events are "outside", so the loader cannot refuse a plague in a culture, unless the context has one too.
  - No event needs a new condition: `conquest`, `rewall` and `unwall` already ask about the town, and `empty` goes with `decline`.
  - **The closing question will change.** The last event *in the list* that happened wins. `conquest` will come after `rewall`, so Ayn al-Qasab would ask about walls torn down, not about walls built again. Either let the last to happen win, or say why it may change.
  - One event a turn, in list order. `plague` and `conquest` will be tried after the site's events and before the scenario's. That can shift a town.
  - `compare.py` says "from another part: Plague, culture to context" for what only moved.
  - `harbour` and `medina-harbour` change events of the site and of the culture by id. Changes to events that move keep working.
- **Task 8.** Lay traditions under a culture in `read_part`, before `marked`, so their events count as the culture's. A form needs the site: apply it in `combine` once both are read, and before `apart`; and in `followers`, where a bare culture is put on the site. That branch takes only `[site]`, `[rock]`, `[traffic]` and the site's events and layers, not its agents (merchants, fishers), because a culture without forms has no words for them. When climate moves, `ONLY` can refuse it in a culture.
- **Task 9.** Add `routes` to `CONTEXT` and to `BY_ID`; then ids, `part` and `carry_on` work for them too. `Outside` is the place to keep them. The settings `route.<id>.weight` have to be in `mechanisms.neutral(sc)`, as the pulls of materials are. What a road does when a later context has other routes is not decided.
- **Task 11.** `port_below` is used by `decline` only, an event of the site. `lost` on a quay (`dry` or `taken`) is written in `tide` and `drown`; when the site only reports, the town has to write it. `quay_dry_for` and `quay_lost_for` can stay, or become one question about access. A quay lost to the sea after it fell dry counts as dry. `walled_for` follows `replaces` from wall to wall, so whatever cuts a wall has to keep that link.
- `sc['new_context']` says whether a people brings a context. A scenario made by hand in a test needs it; `scenario.load` sets it.

### 7. Move the existing context out of the cultures

| Context | Layers | Events | Stays in the culture |
| --- | --- | --- | --- |
| `medieval-europe`, 1000 to 1750 | `trade`, `land-market`, `artillery` | `plague` | `masonry`, `upper-floors`, `brickmaking`; `hall`, `market`, `wall`, `fire`, `unwall` |
| `medieval-maghreb`, 800 to 1900 | `trade` | `conquest`, `plague` | `brick`, `upper-floors`, `tall-houses`; `suq`, `kasbah`, `wall`, `rewall` |
| `roman-west`, 50 to 700 | `trade-fails` | `decline`, `empty` | `masonry`; `plan`, `bridge`, `wall` |

- The earthquake in the Maghreb file is nature. It belongs to a site, but the site file is shared with north-west Europe. With climate and nature in the site, the dry river valley could be a site file of its own and hold it. Decide in this task.
- `fire` stays: it depends on how these people build.
- A wall is a political decision with a culture's shape. It stays in the culture until a context can raise a need that a culture answers (`ideas/backlog.md`).
- Dates keep, because draws come from the seed and the id. Order within a turn may shift, and a town with it.
- Test: adding, removing or moving one layer or event leaves the *dates drawn* for the others alone. (Whether they then happen still depends on the town.)

*Done when* every scenario names a context, and any change in the viewer towns is explained.

**Handover, task 7.**

*Built.* 14 of the 17 viewer towns are the same but for `part` in `meta` (Ellerwick also has another closing question). Marlhaven, Ras al-Qasab and Marsa as-Sarw changed.

- `scenarios/contexts/`: `medieval-europe`, `medieval-maghreb`, `roman-west`, as in the table. All five scenarios name one. A culture with a `[time]` is refused, and a scenario with no years at all is told to name a context.
- `scenarios/sites/dry-valley.toml`: the river kind, the medina's rock, and the earthquake. `medina-harbour` holds the earthquake itself.
- The cultures are shorter: north-west Europe 541 lines (was 598), Maghreb 531 (614), Rome 248 (314).
- `Town.closing` takes the question of the last event to happen.
- `tests/test_draws.py`: removing, moving or adding any event or layer, for each people of each scenario, leaves what is drawn for the others alone. Moving one between culture and context keeps its own dates too.

*Why three towns changed.* One cause for all. An event that happens takes the turn, and those after it in the list do not try their `chance`, so they use one draw less from their own stream. The order of the list changed, and with it who loses a try:

| Town | First difference | What follows |
| --- | --- | --- |
| Marlhaven | 1340: the sea takes land. `plague` was tried before `drowning`, and now comes after it | Plague 1350, not 1345. The storm gets a try in 1345, so it comes in 1455, not 1460. 531 households, not 550 |
| Ras al-Qasab | 1140: the conquest. `storm` came after it, and is now tried first | The storm comes in 1270, not 1275. 270 households, not 272 |
| Marsa as-Sarw | 1155: the conquest. `silting` came after it, and is now tried first | Silting 1190, not 1195, and with it the dry quay and the decline, each five years earlier. 295 households, not 280 |

All three still look right, and still show what their labels say. In `tests/known.py`, Marlhaven now has two streets shut out by the wall of 1490 (it had one) and Marsa as-Sarw one, by the known fault `gate`. The grown towns there did not change.

*Closing questions that changed.* Ellerwick asks where the sea once came up to the old quay (the new quay, 1630), not where the old shore was (the decline, 1515). Marlhaven asks where the wall stood (pulled down 1705), not which part lies under the sea (1340). That is duller, and its label in the menu still speaks of the sea. Left as it is, for the coordinator.

*Differs from the plan.*

- The dry valley's earthquake has no years and does not speak of rammed earth. `medina.toml` says both, as `harbour.toml` does for storms.
- `always` may name a property that no material of these people has, if the event is of a site or a context. Without this only the Maghreb culture could live in the dry valley.

*The next tasks need to know.*

- **Task 8.** `dry-valley` is ready to take `[country] ground = "dry"`. The coast is green for one culture and dry for the other, so `medina-harbour` has to say that itself. The earthquake in `medina-harbour` can stay there. `medina` still changes the tanner for the river (`downstream`), as `rivertown` does: a case for a form.
- **Task 9.** Routes go into the three contexts, beside their `trade` layers. The later people of `roman-grid` bring `medieval-europe`, so roads there meet a second set of routes.
- **Task 11.** Two events may then happen in one turn; the closing question already goes by the log. If events no longer take the turn from each other, the shifts in the table above cannot happen again. The dry valley's earthquake still waits for 80 houses.
- **Sprint 1c.** The Roman context and the harbour site both have an event `decline`, so they cannot be combined until one is renamed. This was so before, with the culture.
- **Tests.** `towns.variant` puts a context in place of the scenario's own; `''` takes it away, and then the scenario needs a `[time]`. A `[[then]]` that names a scenario file now brings that file's context, unless the entry names another.

### 8. Traditions, and forms of a culture

A culture may begin with `uses = ["../traditions/islamic-town.toml"]`. Traditions are laid under the culture in order, by the same rules as other parts, and the culture may change any detail. A tradition uses nothing itself, so there is one level only.

Take one out now: **`islamic-town`**, with the great mosque, neighbourhood mosque, bathhouse and funduq, their buildings and needs. Ratios (`serves`) stay in each culture, because Bukhara and Fez differ widely.

The earlier plan also had `courtyard-house`, shared by the Maghreb and Rome. A comparison of the files shows they agree on only one plot setting besides the form (`doors = 3.0`), so there is nothing to share yet. Look again in 1c, when the Central Asian culture is the second real user.

**Forms.** A culture may hold changes that apply only where the land offers something, such as `[on.sea]`. `parts-and-interfaces.md` gives the rules.

- Move into `[on.sea]` of each culture what `harbour.toml` and `medina-harbour.toml` say about these people on any coast: merchants, fishers, shipwrights and what tanners want there. What is about one town or one coast stays in the scenario.
- A culture lists the lands it knows; another pairing gives a warning.
- **Climate moves to the site** (`[country] ground`). The river site then serves both a green and a dry valley, so the medina scenario sets the climate.

*Done when* the Maghreb culture uses the tradition, both harbour scenarios are much shorter, their towns are the same or the difference is explained, and a culture on a land it does not know gives a warning and still grows.

**Handover, task 8.**

*Built.* 16 of the 17 viewer towns have the same records and dates; at most `part` in `meta` changed, because bridges and quays are now the culture's. Marlhaven changed a little. The loaded scenarios are the same before and after, but for order, `part` and where the climate stands.

- `scenario.read_people` puts a culture together for a site, in pieces: its traditions, its core, and the forms that apply, each on top of the traditions it uses. `combine` compares each piece with the site and the context, so a message names the tradition or the form. `followers` uses it for a bare culture.
- `HOLDS` lists what a culture, a tradition, a form, a site and a context may hold. It replaces `ONLY` and `CONTEXT`.
- `land.LANDS`, all the lands there can be, and `land.offered(site)`. They follow from `offers` of each kind of site, so a kind that offers `channels` makes `[on.channels]` possible with no other change.
- `scenarios/traditions/islamic-town.toml` and `waterside.toml`.
- `[site] climate`, kept on the land as `T.land.climate`. `[country]` has no `ground`; the saved file still does.
- `[culture] lands`, and a warning. `generate.py` prints it as one line.
- `tests/scenarios/test_lands.py`. It also grows Romans on a coast, north-west Europeans in the dry valley, and a bare culture that comes second on a coast.

*Why Marlhaven changed.* The order of tries again, as in task 7. In 1385 the quay is built again. The storm was tried before it, and is now tried after it, so it loses one try. It comes in 1460, not 1455, and the houses it takes are others. The wall of 1490 then takes in 91% of the houses, not 92%, and the town ends with 532 households, not 531. It still shows the land the sea took, as its label says, and looks right. In `tests/known.py` one lane there is shut out by the wall, by the known fault `gate`; there were two.

*Length, in lines.*

| File | Before | Now |
| --- | --- | --- |
| `harbour.toml` | 167 | 33 |
| `medina-harbour.toml` | 253 | 62, of which 26 are the earthquake |
| `rivertown.toml` | 70 | 26, mostly the explanation of parts |
| `medina.toml` | 55 | 20 |
| `roman-grid.toml` | 78 | 73 |
| `cultures/northwest-europe.toml` | 541 | 741 |
| `cultures/maghreb.toml` | 531 | 669 |
| `cultures/roman.toml` | 248 | 259 |
| `sites/harbour.toml` | 175 | 130 |
| `traditions/` | | 125 and 48 |

*Left out of `islamic-town`, and why.* `serves` of the neighbourhood mosque, bathhouse and funduq (counted in Fez), `facing` and `sway` of the mosques (measured in the Maghreb), and all names. The suq, shops and tanners stay in the culture too: nobody has compared them with another region yet.

*Differs from the plan.*

- The one great mosque for the town stays in the tradition (row 272).
- A form's traditions are laid over the core, not under it (row 268).
- The core has founding words and name endings for any land (row 274). These are new, and no scenario shows them yet.

*The next tasks need to know.*

- **Task 9.** Add `routes` to `HOLDS['context']`. If a context is to name the places its routes lead to, add `names` there too, or keep the names in the route.
- **Task 11.** `[on.sea]` of both cultures holds the quays, with `quay_dry_for` and `quay_lost_for`. They are tried before the site's own events now. When the site moves its ground in its own `turn`, that order no longer matters. The words of the site's storm speak of a quay, also in a town that has none. The site holds no people, so what is left in `sites/harbour.toml` is only what nature does.
- **Task 12.** The rules are in the comments at the top of `rivertown.toml`, and above the forms in `northwest-europe.toml`.
- **Sprint 1c.**
  - The buildings in `islamic-town` are drawn after the Maghreb: a square minaret in a corner of the court, a funduq of three floors, bearings aside. Central Asia will want its own `buildings`; a list replaces the whole list. If it replaces most of them, move the buildings to the Maghreb.
  - The words `funduq` and `hammam` are ids and lists of names. Titles can be changed by the culture. The titles of a funduq say "funduq".
  - A dry oasis needs `dry` and what it offers in `lands`. Neither culture has a form for a climate yet.
  - People who follow others may need a table those had: a Maghreb after north-west Europeans needs `[plots] yard_material` (row 234). A form cannot give that, because it depends on people and not on land. It goes in `changes`.
  - The harbour site and the context `roman-west` still both have an event `decline`. Romans on a coast need another context.
  - People with no coast in their file need `[names] sea` from the scenario.

### 9. Trade routes whose weight changes

Each place on the map edge now gets one weight, 0.5 to 1.6 (`roads.destinations`), and `trade.volume` changes them all together.

- `[[routes]]` in a context: `id`, `title`, `weight`, `side` (a compass direction, or `any`), and names for the place it leads to. Each takes one edge place. Places not named stay as they are.
- Each route has a setting, `route.<id>.weight`, 1 by default, which layers change.
- `roads.tracks` sends traffic between *pairs* of places and adds it up per track; the share by sea is already kept apart. Keep a share per pair in the same way, and let `Town.traffic` weigh each by both ends at the date.
- A road keeps its line when its route closes; only its traffic falls. The heart does not move either. Expect the effect in street grades, shops and land value, not in the plan.

*Done when* in a small town that shuts one route, traffic on that road falls within decades and the busiest street is another.

**Handover, task 9.**

*Built.* All 17 viewer towns are the same. No context has routes yet: the research does not say which roads those trades took, and every town would change. Sprint 1c brings the first real ones.

- `[[routes]]` in a context: `id`, `title`, `weight`, `side`, `names`. The keys are explained at the top of `rivertown.toml`, and the rules in `how-it-works.md`, section 5.
- `roads.py`: `check`, `route` (what is drawn for one), and `lead`, which gives routes their places. `Outside.routes` holds them. A place in `T.dests` that a route took has it as `route`.
- `roads.tracks` also gives the traffic of each pair of places, kept on a road as `pairs`.
- `Town.pull` is what a place weighs today, `against` that weight against the one when the tracks were laid, and `passing` the outside traffic on a road today. `weigh` sets the weights before tracks are laid.
- `tests/scenarios/test_routes.py`. `test_draws.py` adds three routes to every scenario by hand.

*What a shut route does.* River town, seed 3, 60 houses, with routes of 3 (east), 2 (west), 0.8 and 0.8. The east one shuts from 1150 to 1170:

| Flow | 1150 | 1200, open | 1200, shut | 1300, open | 1300, shut |
| --- | --- | --- | --- | --- | --- |
| The road at the east edge | 31.7 | 34.6 | 0 | 40.6 | 0 |
| The busiest street of 1150 | 46.9 | 51.5 | 22.6 | 60.3 | 26.4 |
| The busiest street of the day | 46.9 | 51.5 | 29.4, another | 60.3 | 34.8, another |

*Differs from the plan.*

- A route brings its own names. A context may not hold `[names]`.
- Tracks are laid by the weights of the day, not by a route's weight alone. A route that is shut at that time counts as 0.05. Its road is there, but no other track bends towards it.

*The next tasks need to know.*

- **`r['through']` is the traffic when the tracks were laid.** Ask `T.passing(r, T.against())` for today's. Code that only asks whether a road is a through road may go on reading `through`; it is never 0 because a route shut.
- **A shut road stays.** It is not given up, keeps its grade, and `market_street` still counts it as busy, because that asks for `through`.
- **Trade falls faster than one might think.** A pair goes by both ends, so two routes at half weight leave a quarter of the trade between them. A route at 0 takes all of its pairs.
- **Task 11.** Streets along a new quay, and those the sea trade moves to, have no `pairs` for it, so that part counts as before. No harbour has routes yet. Pieces of a street that was cut keep their pairs. If the town gets one place where streets are joined again, hand the pairs on there too.
- **Sprint 1b.** "Passing trade" can read `passing` on the roads that meet at the heart. `trade.volume` is still on top of it, for all roads alike.
- **Sprint 1c.**
  - A route needs a place on its edge. Where places lie follows from the site's `sides` and the ground, and a route goes to the furthest there is, even if that is not really on its side. The oasis should put places on all four sides. Look at where the routes went before anything else.
  - A layer opens, shuts or moves a route: `sets = { route.east.weight = 0.0 }`, with `full` to do it slowly. For one that opens later, start with a layer from before the first year, or set it in the scenario's `[settings]`.
  - When travellers find new ways (`wear`: a planned wall, or a town that emptied) weights are taken anew. With another context after that, a place that loses its route keeps the weight of that day, so 0.05 if it was shut then. In a town whose tracks were never laid again, it goes back to the full weight.

### 10. Sense, against chance

For each agent with a strong need, over a batch of seeds: compare the field at its plots with the field at the same number of random plots in the same town, many times over, and count how often chance does as well.

- The needs are in the data, so a new agent is covered without a new test.
- Use agents with several plots. In the trial, tanners stood nearer the water than chance in all 20 real towns, and showed no pattern in 7 or 8 of 10 dull ones.
- Judge the batch, not each town. An agent that does no better than chance is either overridden or has a need that does nothing; report which agent and which need.
- **Keep the dull control**: the river town with no events, and with every trade's needs set to `taste` alone. A measure that passes there too is worthless.

*Done when* it passes for real towns and fails for dull ones.

**Handover, task 10.**

*Built.* Nothing in the generator changed, and all 17 viewer towns are the same.

- `tests/sense.py`: the measure, and a command: `python tests/sense.py harbour 1-8`, with `--dull` for the control. What is compared with what is at the top of the file.
- `tests/test_sense.py`: the measure on made-up plots in the quick set. In `pytest --full`, one verdict for each scenario over its seeds 1 to 3, and three dull towns.
- `SENSELESS` in `tests/known.py`: the agents that do no better than chance in those three towns, each with a reason.
- `grow.town` in `tools/grow.py` gives the grown `Town` itself, from a scenario that may be changed first.
- `pytest --full` takes 4 min 12 s, 24 s more than without. That is nearly all for growing the three dull towns; reading a town takes under a second. No other town is grown twice.

*The before picture.* Seeds 1 to 8 of all five scenarios; none was thrown away. Scores are in spreads of the draws. Strong needs only:

| Scenario | Clearly better than chance | Not |
| --- | --- | --- |
| `rivertown` | tanner (downstream +12), dyer (water +21, nearness +19, distance +7, downstream +4), smith (traffic +11) | church: unclear |
| `harbour` | merchant (landing +57, distance +15, traffic +12), fisher (water +43, cheap land +21, distance +4), tanner (water +34, distance +5), shipwright (water +24, distance +4), dyer (water +17, nearness +15, distance +8), smith (traffic +13) | church: no |
| `medina` | tanner (water +42, nearness +19, downstream +5), dyer (water +28, nearness +18), smith (traffic +15), cloth seller, coppersmith and bookseller (the great mosque +8, +7, +5), mosque (density +6), funduq (traffic +6, privacy +3), shoemaker (traffic +5) | great mosque and hammam: no. Perfumer: unclear |
| `medina-harbour` | all 18: the trades and shops as above, customs house and foreign funduq (landing +9, +5), arsenal (water +9), great mosque (nearness +6), hammam (density +4) | |
| `roman-grid` | dyer (water +24, nearness +19, distance +7, downstream +4), tanner (downstream +11), smith (traffic +9) | church: unclear |
| dull river town, 7 towns (seed 5 has too few houses) | none | dyer, smith, church: no. Tanner: unclear (downstream +2.6) |

*Strong needs that do not clearly beat chance.* `Chance` is how often luck does as well. The reasons are readings of the numbers, not tests, unless one is given.

| Agent and need | Where | Pull | Score | Chance | Likely reason |
| --- | --- | --- | --- | --- | --- |
| dyer, away from nuisance | all five | 0.17 to 0.48 | -4 to -19 | 1.0 | Overridden by water: tanners want it too. In the medina dyers sit in five times the nuisance of a free place |
| merchant, away from nuisance | medina-harbour | 0.33 | -8.0 | 1.0 | Overridden by the landing |
| tanner, cheap land | river town, harbour, Roman | 0.47 to 0.48 | -3.6 to +0.2 | 0.42 to 1.0 | Overridden by nearness and distance: land near the heart is dear |
| dyer, cheap land | harbour | 0.19 | -8.7 | 1.0 | The same |
| church, apart from churches | river town, harbour, Roman | 1.5 to 1.9 | -0.2 to +0.7 | 0.25 to 0.62 | Overridden by nearness and density. Free places taken at random lie far apart anyway |
| mosque, apart from holy places | both medinas | 1.7, 1.8 | -2.6, -1.8 | 0.96 to 0.99 | The same |
| hammam, apart from bathhouses | both medinas | 1.2 | -3.1, -1.9 | 0.96 to 0.99 | The same. Two in one town stand 90 to 230 m apart, mostly closer than two plots taken at random |
| foreign funduq, funduq, apart from inns | medina-harbour | 0.5, 0.6 | -1.2, +1.5 | 0.89, 0.06 | Overridden by the landing, and by nearness |
| great mosque, off flood land | medina | 1.5 | -0.5 | 0.73 | Goes to the heart, wet or dry: on flood land in 4 of 8 towns |
| church, mosque, funduq, smith, off flood land | the river scenarios | 0.7 to 1.3 | 0 to +2.6 | 0.001 to 0.54 | Leans the right way, or is lost to traffic (smith in the river town) |
| perfumer, near the great mosque | medina | 0.44 | +2.2 | 0.014 | Booksellers and cloth sellers bid for the same shops |
| coppersmith, traffic | medina-harbour | 0.16 | -10.6 | 1.0 | Overridden by keeping away from the great mosque |
| shipwright, arsenal, away from houses | the harbours | 0.3 to 0.7 | -0.2 to +1.5 | 0.06 to 0.57 | Overridden by water and distance |
| customs house, no dead ends | medina-harbour | 0.44 | -1.8 | 0.94 | Overridden by the landing |
| dyer, level ground; fisher, few houses; great mosque, no dead ends | harbour; medina-harbour twice | 0.2 to 0.4 | +1.2 to +2.9 | 0.0004 to 0.003 | Leans the right way. Not clear after counting how many were asked |

*Differs from the design.*

- **Chance is not other plots of the town.** Against those, dull trades passed: tanners on cheap land (+7.8), and weaker needs of smiths for few houses (+8.6). Other plots are nearly all households, who want to be near the heart, so an agent that takes any free place looks as if it sought the cheap, empty edge. Plots of about the same date did not help (+9.9 and +10.0), and plots as far from the heart helped only in part. Chance is now the places that were free when the agent chose, for real and dull towns alike. There the same two needs score +0.6 and -0.2.
- To know what was free, `sense.watch()` wraps methods of `Town` while it grows. It draws nothing.
- An agent's own nuisance, holiness and households are taken out of what it is judged by.
- Verdicts are `yes`, `no` or `unclear`, and only `no` goes on the list.
- Households are left out: they are nearly the whole town.

*The next tasks need to know.*

- **What it does not show.** That an agent does no better than chance does not mean that its need does nothing. The need to stand apart may well keep churches from standing closer still. To know, grow the towns without it.
- **It is an easy test for a wish to be near the heart**, because most free places lie far out.
- **The dull control is not perfectly random.** It has some odd scores (tanners: steepness -4.0, downstream +2.6; dyers: traffic -3.7). With a new `taste` for every place each turn they were gone: nothing beyond 2.2 for any trade in 20 towns. The likely reason is that the taste of a place is fixed, so the best go early, and later choices fall more often on new lanes.
- **`tests/sense.py` wraps** `Town.claim`, `resettle`, `offers`, `buy_out` and `found`. A new way to take a place needs a line there, or its places are left out without a word.
- **Task 11.** After nature stops choosing, run seeds 1 to 8 of both harbours and compare with the tables above. The harbour's `SENSELESS` may change. Fields are read at the end, so a landing that moves late lowers the merchants' score.
- **Sprint 1b.** The dyers beside the tanners, and the bathhouses close together, are worth a look when livelihoods are built.

### 11. The site moves its own ground

Harbour towns will change in this task, on purpose. The sea is the test case; `parts-and-interfaces.md` has the design.

- A site gets a `turn`, called for every kind; most do nothing. It replaces the check for a sea in `Town.run`.
- A site reports ground lost, ground gained and access changed. The town handles each in one place, taken out of `drown` and `tide` in `shore.py`: closing what stood there, cutting the wall, rejoining streets, rehousing people.
- Access is a number per way in, and replaces `T.port`. `port_below` becomes a condition on access, usable on any site.
- A quay asks the site for new ground, and the site may refuse.
- **Nature stops choosing** (`cause-and-effect.md`). `bites` takes the most exposed stretch, whatever stands there; storms, floods and earthquakes no longer wait for a number of houses.
- A market, hall, wall or heart can now be lost. The least that has to work here: the town carries on, the heart moves to the best place left, and a market may be founded again. Whether the town shrinks comes in sprint 1b.
- `Reject` is kept for failures of the generator. A town that ends small is kept and labelled; `--at-least` asks for a size.
- Do it in steps, with the harbour towns compared after each. Losing ground is the hard one; do it last.

*Done when* `town.py` and `events.py` no longer ask whether there is a sea, the harbour towns are the same or the difference is explained, a small test town on a site **without** a sea can lose a strip of ground, and one that loses its market and heart keeps running.

**Handover, task 11, step 1.**

*Built.* All 17 viewer towns are the same, byte for byte. Decisions 298 to 307.

- `land.py`: the reports `Gained` and `Access`, and the exception `Refused`. Every kind has `ways`, `reach(way, at)` and `turn(t)`. The harbour's `silt` notes that silting begins, `turn` does it, and `make_ground` gives a `Gained` or refuses.
- `town.py`: `nature` calls `turn` and hands each report on, to `gained` or `reached`. `soak` looks again at which places flood. `marsh` holds the years in which new ground will be dry. `arrives` is `passing` less what cannot get here.
- `shore.py`: `begin`, `chart`, `access`, `strand`, `name_gate` and `gate_at` answer for every town, and do little or nothing without a sea. `tide` is gone.
- `T.access` replaces `T.port`, and `access_below` replaces `port_below`.
- A place in `T.dests` has a `way`. A road has `by`, such as `{'sea': 2.1}`, in place of `sea`. Neither is in the saved file, which has `sea` on a place as before.
- `tests/scenarios/test_ground.py`: a coast that silts up; `Fen`, a river valley made up in the test, with a pool that runs dry and a road that gets worse; a refused quay; the loader. `tests/test_structure.py` keeps `town.py` and `events.py` from asking about water.

*Differs from the design.*

- The parameter `sea_gate` of `enclose` keeps its name. `events.py` reads it from its own event and hands it to `T.name_gate`.
- The land has hardly a reason to refuse a quay yet: only where there is no water to fill in. The test for a refused quay makes the land refuse.
- Access counts at both ends of a journey (row 302).

*Step 2 needs to know.*

- **What still asks about the sea.**
  - `bites`: everything about where: `L.shoreline`, `L.inland`, `L.shelter`. It also reads the town: houses, the heart, what is `enclosed`, the wall. That is what step 3 takes away.
  - `drown`, for the sea: `L.sink`, which only the harbour has; `chart`; `T.landing`, before and after; quays, which get `lost = 'taken'`; `by_sea`, the sea trade near the landing; a new landing with a street to it, and `reroute`; `metres`, measured from the old `water_poly`.
  - `drown`, on any site: compounds lost, `T.clear`, `streets`, the wall and its gates, `T.slumps`. This is what the town should do with a report. It stands between the parts for the sea, and the order counts for the record ids.
  - `streets`: only `by_sea` and `flow`, for the trade that goes over a street that joins a loose part again. The rest would work on any site. `link` asks for `water_poly`, which every site has.
- **The way to do it.** `sink` can give its report straight to the verb, as `make_ground` does, and the verb hands it to the town. The note of the event needs `lost`, `metres` and `also` in the same turn, so the method of the town has to give them back. A report from `turn` goes to the same method, by way of `Town.nature`.
- **Words.** The report has to carry what `drown` reads from its event: `title`, `why`, `left`, `way`, and the maker. The share `leave` is about people, not land. The record `lost` has its maker and cause in the code: "accident", "Dry land when the first people came".
- **Maps of the land.** `Town.check` and `export.py` read `L.gone` and `L.lost`, which only `sink` sets. Another kind of site that loses ground must set them too.
- **Landmarks are not closed** by `drown`: it counts on `bites` to spare them. A report from another site may hit one.
- **A likely fault, from before this task, left alone.** `sink` does not clear `born`. If the sea takes marsh, `drain` later gives those cells the walking cost and height of dry ground, though they lie under water. Found by reading, not seen in a town. Clearing it may change towns.
- **`strand`** acts only on a report about `sea`, and reads its words. An `Access` for the sea without words would close a quay without a reason.

**Handover, task 11, step 2.**

*Built.* Decisions 308 to 323.

- `land.py`: the report `Lost`, made by `Land.sink(area, year, metres, **words)` on any kind of site. `gone`, `lost`, `before` and `crossing` belong to every land. The harbour keeps the bed, the marsh and what was filled in. The river widens its ford.
- `losses.py`: `take`, called by `Town.lost_ground(report, leave)`. It closes, cuts and joins, and gives back `lost` and `also` for the note. The order of its steps is the order of the record ids.
- `shore.py`: `trade` before the loss and `landfall` after it. `drown` is now only where (`bites`), `L.sink`, and `T.lost_ground`.
- A wall may stand in pieces: `T.wall` is a dict with `parts`. The heart moves (`Town.move_heart`, `T.moved`). A market is founded again (`events.again`).
- The rules `ground_gone` and `heart_stands`. The viewers draw lost ground as water where there is no sea.
- `tests/scenarios/test_losses.py`: `Slip`, a river valley that loses a piece in the year 1200, in seven cases. The marsh fault of step 1 is mended (`test_ground.py`), and no town changed by it.

*Differs from the design.*

- A wall in pieces is one wall, but not one record: each piece is a record that replaces the whole. The saved file and the rules need no new shape.
- The height map is not lowered where ground went. The file has one for all years.
- Only water takes ground so far. A landslide that leaves dry ground needs another word in the report, and a look of its own.
- A river that takes its own bank makes the ford wider. This was not asked for, but the two sides could not be joined without it.

*Step 3 needs to know.*

- **`bites` and `what_stands` in `shore.py`** still spare the heart, what is `enclosed`, and a wall that would fall into pieces, and still want five houses. The town can live through all of it now, so these can go. The harbour towns will change then.
- **Whose doing.** A report from `Land.turn` needs `part` and `note` to be told in the log. When a verb gives it, the event tells it, and `note` stays empty.
- **`leave`** is an argument of `lost_ground`. With a report from `turn` it is 0, so everybody looks for a new home in the town.
- **Shelter** (`L.shelter`) is worked out once, at the start. A coast that has been bitten does not change what is open to the sea. That counts once the most exposed stretch is what goes, for it might go again and again.
- **Known limits.** A bridge that is lost is not built again, and the trade it drew is not taken back. If the whole map goes under, the rule `heart_stands` complains, as there is nowhere to go. If a planned wall goes up after its street was lost, travellers may be led through the water to its gate. Stretches of wall near an old crossing without a gate carry the known fault of `gates_in_walls` on.
- **A fault found, left alone.** `export.countryside` looks for the year a field was laid out with `searchsorted`, which wants a reach that only grows. That of a people who were followed by another may shrink, so some fields and trees get a wrong year. The line that is right stands above it in `when`. Using it for all changes the fields and trees of Stancester, Aldcaster and Millcaster, and nothing else.
- **Guesses**: `STUB`, `HOLDS`, `GRAZED` and `REACH` in `losses.py`, `AGAIN` in `events.py`, the weight of the homes in `move_heart`.

**Handover, task 11, step 3.**

*Built.* Decisions 324 to 336. The task is done.

- `land.py`: `Harbour.weak_shore(length, width, rng)`. The coast is cut into candidates 20 m apart. One is drawn, with a chance that goes by how open the water is, divided by the height of the ground. The town is not asked. `bites`, `what_stands` and `least` are gone.
- Shelter is worked out again each time the shore moves (`_waters`). 0.1 to 0.2 s each time.
- Storm, drowning and earthquake have no `houses`. The verbs say what is true: the facts `lost`, `none` and `cut`, the texts `title_none`, `note_none`, `cut` and `gone`. An event that cost the town nothing does not get its closing question.
- `Reject` is for failures of the generator. `[checks]` is gone. `generate.py --at-least N` asks for a size, and prints how many households there are.
- Fields and trees of the three Roman viewer towns have the right years (`export.when`).
- `tests/scenarios/test_nature.py`, `tests/test_generate.py`, and hamlets of eight houses in `tests/test_towns.py`.
- `planning/reports/after-1a/`: seeds 1 to 8 of all five scenarios, to lay beside `before-task-3/`.

*What the sea takes now*, seeds 1 to 16. Nothing was tuned.

| | Harbour, before | after | North African harbour, before | after |
| --- | --- | --- | --- | --- |
| Towns with a drowning | 1 | 1 | 1 | 1 |
| that lost houses | 1 | 1 | 1 | 1 |
| a quay | 1 | 0 | 0 | 0 |
| a market or a hall | 0 | 0 | 0 | 0 |
| part of a wall | 0 | 1 | 0 | 0 |

One town in 16 is too few to judge by. So 100 bites were drawn on each finished map as well, without taking them. In the harbour 60 in 100 hit a house, 18 a quay, 1 the market, none the hall. In the North African harbour 55 hit a house, 28 a quay, 18 the suq, 8 the wall, and fewer than 1 the kasbah. Of seeds 1 to 60, 10 have a drowning in either scenario. Harbour 40 loses the market and the quay in 1315.

*Before and after the sprint.* The towns are neither duller nor livelier. The number of events is the same in 39 of the 40 towns of the two reports, and one fewer in harbour 4, whose quay is not lost any more. The river towns, the medinas and the Roman towns look as they did. In the harbours other houses stand by the shore, and the size differs by some percent. The columns "that followed" and "that asked" cannot be compared, for some events that followed another now ask about the town.

*Differs from the design.*

- The land draws by weight, and does not always take the most open and lowest stretch. Else the draw would have nothing to do.
- Capes are open but high, bays are sheltered but low. So the sea takes both, and often the bay where the town is.
- `also` went into `lost`: one list reads right without houses too.
- A drowning still comes once in a town, as events do.

*Task 12 needs to know.*

- New keys to explain: `title_none` and `note_none` on an event, `gone` on `depopulate`, `cut` on `drown`, and the facts `lost`, `metres`, `none` and `cut`. Gone: `least` on `drown`, the fact `also`, the section `[checks]`.
- `houses` is for what people do or suffer because they are many. An event of nature should not have it.

*Sprint 1b needs to know.*

- **Small towns are kept, but have no word of their own.** The closing question of the scenario may speak of what a hamlet never had: the harbour's says "Click the quay".
- **`houses` is left** on `decline`, `fire` and `plague`.
- **A lost market comes back** whether trade passes or not. It may take long: 45 years in harbour 40, 215 in the North African harbour 40. What it drew stays. A lost hall stays lost.
- **Guess**: the weight in `weak_shore`. That a high shore goes more slowly is known; that it goes by the height, and not some other way, is a guess.

### 12. A guide to the format

`docs/scenario-format.md`: the five parts, what each may hold, how they combine, and every key. Today this is in comments in `northwest-europe.toml` and `rivertown.toml`. Keep comments in files for what is particular to them. Update `docs/how-it-works.md`, `README.md` and `CLAUDE.md`.

*Done when* someone could write a new culture from the guide and an existing file without reading Python.

**Handover, task 12.**

*Built.* Decisions 337 to 344. All 17 viewer towns are the same, and every scenario loads to the same tables as before. `pytest --full`: 636 passed.

- `docs/scenario-format.md`, about 1230 lines: how the parts combine, a small culture that grows, every table and key, words and settings by mechanism, fields, events with their conditions and 17 verbs, roles, forms of plot, and what the messages of the loader mean.
- The comments that explained the format are gone from the scenario files. `northwest-europe.toml` went from 740 lines to 592, `rivertown.toml` from 32 to 13, all files together from 2478 to 2289 (a third fewer bytes). Each has one line that points to the guide. What is left is particular to the file.
- `tests/test_guide.py`, 5 seconds: every table of the guide against the lists the loader uses, in both directions, with what is needed, the kinds of the verbs' parameters, their facts, and the neutral settings. The messages it quotes must stand in the code, and its links must lead somewhere. The example is read out of the guide, put on the river and grown.
- `docs/how-it-works.md` points to the guide where it repeated it, and is about 100 lines shorter.

*Tried as a reader.* A second culture was written from the guide and `maghreb.toml`: courtyards, dead ends, two trades of the shops, an inn with shops, a round granary, a wall with a sea gate, a quay. It loaded at the first try and grew on the coast. Then it was made to follow the culture of the guide on a river. The loader stopped it twice with a message that was enough: no `yard_material`, and a `sea_gate` without a sea. Two things went wrong that no message explained:

- With five names of places the town stopped with a Python error on one of two seeds. The guide says that a river needs six. It now stands with `[names]` that a short list stops the town.
- A town that was told to dwindle to about ten households still had 39. Growth that was still to come by `[growth]` had come all the same. This was found in the code, and is now in the guide with `dwindle`.

It was no fair trial: whoever wrote the guide had read the code. The first real test is somebody else's culture.

*Differs from the design.*

- **The loader's lists got names.** Some stood in the middle of a check, where a test could not read them (`events.NEEDED`, `layers.NEEDED`, `scenario.TIME`, `BUYS`, `EMITS` and others, `fields.VALUE`, `land.TRAFFIC`). The checks do the same as before.
- **For tables the loader does not check** there is no list. There the test compares the guide with the keys that the scenario files use. This finds a key that is new in a file, but not one that only the code knows.
- The settings that belong to no single mechanism, the pulls of materials and the weights of routes, stand in the table of settings and not in that of mechanisms.

*Whoever comes next needs to know.*

- **A new key, verb, field, word or role** makes `test_guide.py` fail until it is in the guide. A new table in the guide has to be claimed by a check too.
- **Not checked by the loader:** the tables of a scenario's top (a misspelt table is passed over), `[map]`, `[growth]` but for `max_houses`, `[rock]` and its layers, the values of `[materials.*]`, extra lists in `[names]`, the inside of `when`, `yard`, `buys` and `buildings` of a public building, its `facing`, `sway`, `scale` and `names`, and `along` and `centre_ground` of `lay_grid`. Marked in the guide, and in `ideas/backlog.md`.
- **The guide's meanings are not tested**, only its names. Whoever changes what a key does has to read its row.

## Structure tests, and when each arrives

| Test | With task |
| --- | --- |
| Only the loader and `people.py` read scenario data | 3 |
| Every word and setting read was declared by a mechanism | 4 |
| No code asks for a feature by name where a role would do | 5 |
| A context, tradition or site that holds what belongs elsewhere is refused | 6, 8 |
| Moving one layer or event leaves the dates of others alone | 7 |
| No event names an event or layer of another part | 6 |
| Only sites and their own verbs ask what kind of water there is | 11 |

## Open decisions

Both were settled as suggested.

1. Should a scenario name one context for all its peoples, or each people its own? *Suggested: one, unless a `[[then]]` names another. The Roman grid needs two.*
2. How long may a scenario's own changes be, once cultures have forms? *Suggested: whatever depends only on the land goes into a form; the rest stays.*

Settled since the first version: events ask about the town; `[time]` is in the context, and a scenario may change it (`DECISIONS.md`, rows 190 to 193).

## Left out

- A context that asks a culture to build something
- Size that follows from what a town lives on (`sprint-1b-livelihoods.md`)
- What people do to the land without meaning to, such as cut woods that silt a bay
- Two centres of walking, several standing walls, plot forms that vary across the map (`ideas/backlog.md`)
- Timing and speed (`sprint-testing-and-speed.md`, tasks 8 and 9)
- Fixing the five lanes that cross walls, unless it turns out to be simple

## Risks

- **The refactor touches nearly everything.** Small commits, the rules, and the comparison are the protection. Rules catch broken towns, not dull ones, so look at the report too.
- **Accepting changed towns becomes a habit.** The comparison must say what changed, and someone must say why.
- **Traditions become a second family tree.** One level only.
- **The line between culture and context is blurry.** Record the call and move on.

## Sprint 1a, as it ended

Dec 28, 2026. All twelve tasks are done.

**What there is now.** A scenario is put together from a site, a culture and a context, which never name each other, so any culture can be tried on any site in any period. Cultures share traditions, and have forms for a river or a coast. Code asks one object about a people, and asks for roles, not for a market. Trade routes can open and close, but no context has any yet. The land moves its own ground, and a town may lose its market, its quay, part of its wall or its heart and go on. Nature no longer looks for the houses, and a town that ends small is kept. Tests hold the rules, and measure whether agents stand where they want to. The format has a guide.

**What was left out.** The tradition `courtyard-house`: the two cultures that would share it agree on one setting. The streets that cross walls without a gate: not simple to mend. Two small tasks on speed. The known faults are in `ideas/backlog.md`.

**What to look at.**

- The four viewer towns with another history than before the sprint: **Marlhaven** (since swapped for Thornmouth), **Ellerwick**, **Marsa as-Sarw** and **Ras al-Qasab**, all harbours. In Stancester, Aldcaster and Millcaster only fields and trees changed. The other ten are as they were.
- `planning/reports/after-1a/` beside `planning/reports/before-task-3/`: the same eight towns of every scenario. The coordinator found them neither duller nor livelier. That is for you to judge.

**What waits for you.**

1. *Answered on Dec 28: yes, harbour 22, which is Thornmouth.* **Should Marlhaven make way for another town?** Its label says that it lost land to the sea. It now loses three houses there, not 18, and keeps its quay. All three below lose more:
   - *Harbour, seed 22:* 534 households. In 1675 the sea takes 15 houses. Its closing question asks about the lost shore. The nearest to what Marlhaven was.
   - *Harbour, seed 40:* 322 households. In 1315 the sea takes 18 houses, the market place and the quay. The quay is built again in 1330 and the market in 1360, and then the harbour silts up. The richest story, but its last question asks about the wall.
   - *North African harbour, seed 22:* 506 households. In 1535 the sea takes 13 houses, a funduq and the quay, which is built again in 1605. It asks about the lost shore.

   *Suggested: harbour 22, or 40 if the next answer is no.* If the viewer towns are chosen again after sprint 1b, this can wait.
2. **Should the closing question come from the last event to happen?** That is the rule today. So Marlhaven asks about its wall, though the sea is its story, and Ellerwick asks about its new quay, not about the shore that silted up. The other way is to give some events' questions more weight, or to write a question for each viewer town by hand.
3. **Is sprint 1b next?** It would change nearly every town's size and end, so it should start after you have looked at these. 1c needs it for a city that shrinks when its road closes, but the oasis itself (1c, tasks 1 and 2) could go first.
