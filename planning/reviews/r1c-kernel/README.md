# R1.c: the kernel's face

For the design review after task 1.9 of `planning/redesign-plan.md`, the end of phase 1. It was held on Dec 28, 2026.
The code is `townkit/kernel/`. Phase 2 and all after it use what is listed here, and nothing behind it.

## For you to decide

**Held on Dec 28, 2026: the user agreed to all seven recommendations** (rows 375 and 376 of `DECISIONS.md`). The check of number 7 is built since.

| # | Question | Recommended |
| --- | --- | --- |
| 1 | Is the kernel good enough to build phase 2 on? | **Yes.** Four things are missing for phase 3. Each is built by the task that needs it first, not now: see [below](#is-anything-missing-that-phase-3-will-have-to-reach-behind-for) |
| 2 | Two peoples word one reason differently. Whose words go on the records? | **A pack's own sentence gets a key that begins with the name of the pack.** The vocabulary puts the name there, not the author. The record then says all, and the kernel stays as it is |
| 3 | A thing's chances are named by its kind, year and place, and a stream goes on where it was left. Agreed? | **Yes.** Then one more house leaves the draws of the others alone, and a chance taken each turn is a new one |
| 4 | Do views stay old "by kind of record"? | **Yes.** Task 3.2 works the walking distance out once in a turn, and does not let it depend on plots |
| 5 | Does a pack import a constant for each capability, `if site.has(FLOW)`? | **Yes.** A misspelt one is found before anything runs |
| 6 | Is nothing about people in the saved file for now? | **Yes, nothing.** `tests/rules.py`, and a click on the map, fail on a row that has an id and no shape. Task 3.3 may add a row of another form |
| 7 | A shape with heights is taken in silence today, and then saved so that every reader gets it wrong. Refuse it? | **Yes**, one check in `Record.check_shape`. It keeps the door open and shuts it on accidents. Built after the review |

## The hand-made world

`tests/common/hand_made_world.py` writes out 27 acts on three streets and twenty plots. A test holds the file to `tests/rules.py`, which finds nothing, and to the schema.

| Year | What | Acts |
| --- | --- | --- |
| 1000 | Travellers tread two streets. It is told | 1 |
| 1000 to 1080 | Eighteen households take a plot and build | 18 |
| 1100 | A lane is cut, with two plots and houses. Told, with a mark on the time line | 1 |
| 1150 | A fire ends three houses. Told | 1 |
| 1160 | They are built again in brick | 3 |
| 1200 | A market place. The first site is **given up halfway**, for it would cost too many homes. The second ends a plot and cuts back another. Told | 1 |
| 1230 | A household buys the plot next door, and in the same turn the one after it | 2 |

The history has these 27 acts, and not the one that was given up. The plot between the two purchases of 1230 is not in the file, and the last plot says that it replaced the three first ones.

A second test gives an act up halfway on the finished town, and compares every value, what stands, what a view says and the history. Nothing has changed.

![1150, after the fire](1150.png)

![1300, the end](1300.png)

This is today's `web/index.html`, unchanged, in a copy. The picker says Millford because the file stands in for that town. The browser's console had no errors, in the years 1000, 1140, 1150 and 1300.

**`web/3d.html` opens it too**, with houses, streets, river and labels, and no errors. It loads three.js from the web, which this machine does not allow, so I gave it the same version from npm. Its time line runs from 1000 to 1750 whatever the file says, and it has no marks for new events: it knows them by a list of today's names.

**What the viewer wants, and the kernel does not know:** `heart`, `places`, `layers`, `rock` and `closing` in `meta`; rows `grid`, `trees` and at least one `contour`; for 3D also `river`; and an event told in the first year. I took them away one at a time: the page then says "This town could not be loaded", stops with an error, or prints "undefined". The hand-made world gives them by hand. The site and the model must do so later.

## The saved file

`save(world, path, words, meta, rows)`. One row to a line: `meta`, the rows from outside, the records.

- **The kernel writes** version, seed, size, dates, step, the log and the records. **The caller gives** the rest, as more keys of `meta` and as rows with a kind and no id. It cannot give what the kernel writes.
- **`version` is 1.** A file without one is from the old generator. It goes up when a reader made for the old number would go wrong, and not when something is added.
- **A record made and unmade in one turn is not written**, unless something that is written names it, as a house names what it stands on. For that an id is now marked in the class: `road: Saved[Link]`.
- **A line of the log** has `year`, `id`, `title`, `note`, and `short` if it has a mark on the time line. The `id` is the key of the title.

**The schema** is made from the classes when it is asked for: `schema_of(kinds)`. No copy is kept, so none can fall behind. This is what it gives for a wall, a little folded:

```
{"type": "object", "additionalProperties": false,
 "required": ["kind", "by", "id", "start", "maker", "cause", "title", "material", "g"],
 "properties": {
   "kind": {"const": "wall"},
   "by": {"enum": ["actor", "process", "times"]},
   "id": {"type": "integer"}, "start": {"type": "integer"}, "end": {"type": "integer"},
   "maker": {"type": "string"}, "cause": {"type": "string"}, "why": {"type": "string"},
   "replaces": {"type": "array", "items": {"type": "integer", "description": "the id of another record"}},
   "title": {"type": "string"}, "material": {"type": "string"},
   "was": {"type": "array", "items": {"type": "array", "minItems": 2, "items": false, "prefixItems": [
     {"type": "integer"}, {"type": "array", "items": {"type": "number"}, "minItems": 4}]}},
   "g": {"type": "array", "items": {"type": "number"}, "minItems": 4}}}
```

**Checks in a debug run.** `World(ground, clock, seed, checks=[...])` takes functions that look after each act. One that finds a fault refuses the act by name, and all of it is undone: `CheckFailed: no_more_than_two, after the act dug in 1000: 3 plots stand`.

## The questions of the review

### Is anything there that knows what a town is?

No. The structure test finds no town word in names or texts. I also searched comments and docstrings, which it does not read: one hit, "Nothing here knows what a town is". Of the words that the test leaves out on purpose, only `people`, `path` and `trace` occur, and none in the sense of a town.

Three things lean on what was there before, without being about towns:

- **`Mover`** (actor, process, times) is the idea of the model. A dungeon would have it too.
- **Keys of the file** (`maker`, `g`, `short`) are those of today's viewer.
- **People are not on the map.** `Group` has no place. That holds for a town and may not for a wandering band.

### Is anything missing that phase 3 will have to reach behind for?

Four things, in bold. The rest fits, or is a choice for the task.

| Task | What it finds in the kernel | What it lacks |
| --- | --- | --- |
| 3.1 Fields | Views, `near`, capabilities, `not_known` | **The ground.** A view and an act cannot read it, nothing says when it changed, and giving an act up cannot put it back. In the plan for 2.1 |
| 3.2 Walking | Views that depend on views; a view made for each kind of centre, as `index_of` is | Working data counts as a change. If the year's traffic is set on a street, every view of streets is old. Keep traffic in a view, or set it once in a turn |
| 3.3 Actors | `Group`, `belongs_to`, ids shared with things | **No `Saved` and `Working` on people.** A cohort whose number changes in each of 30 turns leaves 31 acts in the history, and an array on it fails with a text about arrays. A record that names its holder is refused when it is saved. Households need names of their own, for chance |
| 3.4 Projects and long works | One act for each step; `clock.dates(years)`; a works as a record, reshaped as it grows; its steps are `history.of(works.id)` | A record is one piece. A works on ground in two pieces needs two records. A wall that grows is a record for each stretch, since lines are not reshaped |
| 3.5 Processes and the times | `clock` and `rng`, which can be handed over alone | **No place for the conditions of the times.** `ask` does not give them, and a view that reads them would not know that they changed. Also: "the kernel ends what stood there" is not so. What happens to a street that loses a stretch is knowledge of towns, so it belongs in `common`. `3-direction-b-actors.md` said so, and is changed |
| 3.6 `wear_road` | `tx.replace`, `tx.change` for traffic, which leaves no trace in the history | Nothing |
| 3.7 `take_plot` | `near`, frames, a stream for each street | Nothing. An act that adds a plot takes 0.06 ms |
| 3.8 `wear` | `life` and `lasts_until`; an end that is set beforehand | What wear is handed is open (R3.b). A view of what is built could be handed over, so nothing need be added |
| 3.9 `check` | `not_declared`, `parameters_of`, `check_contracts` | Line numbers of the pack, as planned. A missing sentence is found only when the town is saved, at the end of a run. `check` must find it before |
| 3.10 `explain` | Records, their reasons, the acts in memory | **The file has no history but the log, and no scores.** `explain <file> <record>` can say who, why and what it replaced. For the options it must grow the town again, which gives the same one. I would do that, and not make the file larger |

### Are views by kind of record fine enough?

Yes, if 3.2 chooses well. The old generator, river town of seed 3, measured again: one survey takes 36 ms, it runs 166 times, and plots are claimed 2,847 times. A walking view that depends on plots, asked before each claim, would take 2,847 times 36 ms: **102 s**, where a whole town may take 60.

With forty plots taken in one turn, and two views asked before each, the view of the streets was worked out once, and the view of streets and plots 40 times. So 3.2 has to choose:

1. **Walking does not depend on plots** (recommended). They change little for somebody on foot.
2. **Ask once in a turn**, and hold the answer while the households choose. Needed as well, if anything it reads changes with each act.

The index is no worry: with 3,000 plots, `ask.near` takes 0.1 ms, and a loop over all takes 0.7.

### Does a refusal by capability read well?

Two real ones. A tanner on a coast, and a name in quotes:

```
the field 'flow.below', for the craft 'tanner' needs 'feature.flow' (water that runs one way), which no part here provides. The nearest by name is 'feature.shore' (the edge of a sea).
Provided: 'centre.trade' by the project 'charter_market', 'feature.crossing' by the site 'harbour', 'feature.shore' by the site 'harbour'.

the site 'harbour': 'feature.flow' is not a capability. Import the constant that declares it, and give that in place of its name
```

I think so: who, what, what it means, and what there is. It does not say what to do, such as to put the need under `if site.has(FLOW)`. That advice belongs in `check` (3.9), which knows it is reading a pack.

### Could a record hold a void in rock, and a link between two levels?

**Yes, as a plan with a level.** I tried it. A void is an outline with saved attributes for its level and height, and a stair is a point that names the void above and the void below, with two `Link`s. It is made, found and saved like anything else. **No, as a solid**: a cave under an overhang is not one outline.

These places take a shape to be flat:

| File | Function | What it assumes |
| --- | --- | --- |
| `records.py` | `coordinates` | "x and y in turn". It would write a third number if there were one, and a reader would take 4 corners for 6. `check_shape` now refuses such a shape |
| `records.py` | `Record.check_shape`, `to_saved` | A point, a line or an outline, with holes in the plan |
| `views.py` | `index_of`, `Index.near` (so `ask.near`) | Distance in the plan. The void above and the void below are 0 metres apart |
| `change.py` | `Transaction.reshape` | Only an outline has earlier shapes |
| `chance.py` | `birth_of` | The box in the plan. Two voids above one another are told apart only by which asks first |
| `world.py`, `export.py` | `Ground`, `meta_row` | A width and a height, the size of a map |
| `schema.py` | `shape_schema` | A flat list with a least length |

The store, acts, the history, the clock, reasons, parameters and capabilities do not look at shapes.

### From the handovers

- **One sentence to a key in a whole run.** Decision 2. The other way is that the maker of a record chooses the words. Then `words` must know peoples, and one reason reads differently by who asks. With the name in the key, a project that a pack gave no words to uses the common key and its default.
- **How things are named for chance.** Decision 3. What it does not do: a thing that ends up elsewhere, or in another year, draws anew. And one question more to the same stream shifts the later ones of that owner.

**Known not to be caught:**

- An attribute that is set without `tx`. It works, and no act says so.
- A wrong type that pyright was not shown, but for shapes. The schema finds it in the file.
- A view that reads something other than its `ask`.
- A record that is changed through the answer of a view or a check.
- A project that needs what only it provides.
- `"feature.flow" in contract.provides`, which is silently false.
- Two names in a pack that are the same text, which then share a stream of chance.
- A plot that still faces a street that is gone. That is for the town's own checks.

## Every public name

**P** is for packs, by way of `townkit.author`. **M** is for the model, `common` and the ground. **K** is for the kernel itself, and nothing outside should need it. `check_names.py` holds this list to the code.

**The world, and asking**

| Name | For | What it is |
| --- | --- | --- |
| `world.World` | M | All there is: `ask`, `act`, `history`, `clock`, `year`, `rng`, `ground`, `seed`, `in_act`, `advance` |
| `world.Ground` | M | What the kernel needs of the ground: a width and a height |
| `ask.Ask` | P | Questions: `standing`, `stood_in`, `ever`, `find`, `near`, `view`, `year` |
| `ask.Kept` | K | An answer of a view, with how things were when it was worked out |
| `views.view` | P | Makes a function a view, with what it depends on |
| `views.View` | M | A view. `ask.view(it)` gives its answer |
| `views.Index` | K | Where the things of a kind are |
| `views.index_of` | K | The view that holds the index of a kind |
| `views.protect` | K | Locks an answer, or refuses one that could be spoilt |
| `views.is_open_dataclass` | K | Whether a dataclass could be changed |
| `views.parts_of` | K | What is inside a tuple or a dataclass |
| `store.Entry` | M | A record or a group: whatever has an id, a start and an end |
| `store.stands_in` | M | Whether an entry stands in a year |
| `store.Store` | K | Where all entries are kept, and what makes a view old |
| `store.copy_of` | K | A copy of an entry, to go back to |
| `store.is_as` | K | Whether an entry is still as its copy |

**Change, and its history**

| Name | For | What it is |
| --- | --- | --- |
| `change.Transaction` | P | One act: `add`, `end`, `replace`, `reshape`, `change`, `tell`, `give_up`; then `done`, `given_up` |
| `change.Act` | M | An act that was done: year, source, reason, and the ids it touched |
| `change.Told` | M | What the log says of an act: title, note, and a short name for the time line |
| `change.History` | M | All acts: `acts`, `log`, `of(id)` |
| `change.Check` | M | What a check of a debug run looks like |
| `change.CheckFailed` | M | A check refused an act |
| `change.GivenUp` | K | Leaves an act that is given up |
| `change.NOT_BY_HAND` | K | The attributes that `tx.change` does not take |
| `change.names_changed` | K | The attributes that differ from a copy |

**Records and people**

| Name | For | What it is |
| --- | --- | --- |
| `records.Record` | P | The base of every kind: id, start, end, source, reasons, what it replaced, shape, earlier shapes |
| `records.record` | P | Makes a class a kind, with its name and how exact its saved shape is |
| `records.Saved` | P | Marks an attribute that the file holds |
| `records.Working` | P | Marks one that is only worked with |
| `records.Link` | P | Says that a saved number is the id of another record |
| `records.Source` | M | Who or what made something |
| `records.Mover` | M | Actor, process or the times |
| `records.Earlier` | M | A shape that something had until a year |
| `records.SUPPLIED` | M | Marks an attribute that the act gives |
| `records.Column` | K | A saved attribute: name, key, type and default |
| `records.Plain` | K | What a value in a record's row can be |
| `records.to_saved` | K | A record as a row |
| `records.saved_keys` | K | Every key that a row of a kind can have |
| `records.to_plain` | K | A value as the file holds it |
| `records.coordinates` | K | A shape as a flat list of numbers |
| `records.hints_of` | K | The types that a class declares |
| `records.columns_of` | K | The saved attributes of a class |
| `records.default_of` | K | The default of an attribute |
| `records.refuse_unmarked` | K | Refuses an attribute that is neither saved nor working data |
| `people.Group` | M | People who act as one: a name, and the groups they belong to |

**Chance and time**

| Name | For | What it is |
| --- | --- | --- |
| `clock.Clock` | P | The time in one turn: `now`, `passed`, `every(years)`, `dates(years)` |
| `chance.Chance` | K | All streams of a run. `world.rng` gives one |
| `chance.Names` | K | What names a stream |
| `chance.birth_of` | K | What, when and where: how a thing is named |
| `chance.number_from` | K | A number from the seed and the names |

**Numbers, words and names**

| Name | For | What it is |
| --- | --- | --- |
| `params.Parameters` | P | The base of whatever has numbers that a pack may set |
| `params.param` | P | Declares a number: default, unit, meaning, range |
| `params.guess` | P | Marks a number that has no source |
| `params.source` | P | Marks a number with where it is from |
| `params.parameters_of` | M | All numbers of a class or an object, with what is known of each |
| `params.Parameter` | M | One number, and what is known of it |
| `params.Marked` | K | A number on its way, with its mark |
| `params.declare` | K | Reads the numbers of a new class |
| `params.named` | K | Gives a number its name and type |
| `params.is_numeric` | K | Whether a type is a number, or a tuple of them |
| `params.fits` | K | Whether a value is of a type |
| `reasons.Reason` | P | A key and some facts: why something is so |
| `reasons.Fact` | P | What a fact can be |
| `reasons.Sentences` | M | The words of all packs. Called with a reason, it gives the sentence |
| `reasons.Words` | M | Whatever finds the sentence for a reason |
| `reasons.facts_in` | K | The facts that a sentence wants |
| `reasons.as_text` | K | A fact as it is read |
| `names.not_known` | M | The refusal of a name that is not known, with the nearest |
| `names.not_declared` | M | The same, for an import that failed |
| `names.nearest` | K | The name that is most like another |

**Capabilities**

| Name | For | What it is |
| --- | --- | --- |
| `capabilities.Capability` | P | Something that one part can rely on another for |
| `capabilities.Contract` | P | What a part provides and requires; `has` |
| `capabilities.check_contracts` | M | Refuses parts that do not fit together, all at once |
| `capabilities.nearest_of` | K | The nearest capability by name, with its meaning |

**The file**

| Name | For | What it is |
| --- | --- | --- |
| `export.save` | M | Writes the file |
| `export.Row` | M | One line of the file, as the caller gives it |
| `export.Json` | M | What a file of JSON can hold |
| `export.VERSION` | M | How the file is laid out, as a number |
| `export.meta_row` | K | The first row |
| `export.log_line` | K | An act that is told, as a line of the log |
| `export.checked` | K | Refuses a row from outside that looks like a record |
| `export.as_line` | K | A row as text. Refuses what is not JSON, by the name of the row |
| `export.record_rows` | K | The rows of the records, without what was made and unmade in a turn |
| `export.names_in` | K | The ids of others that a record holds |
| `export.replaced` | K | What a record replaced, as far as it is written |
| `schema.schema_of` | M | The schema of a file with these kinds |
| `schema.kind_schema` | K | The rows of one kind |
| `schema.value_schema` | K | The form of a type |
| `schema.one_of` | K | The form of a choice of types |
| `schema.tuple_schema` | K | The form of a tuple |
| `schema.shape_schema` | K | The form of a shape |
| `schema.closed` | K | An object with these keys and no others |
| `schema.SIMPLE` | K | The forms of the plain types |
| `schema.WHOLE` | K | A whole number |
| `schema.NUMBER` | K | Any number |
| `schema.TEXT` | K | A text |
| `schema.LOG_LINE` | K | A line of the log |
| `schema.META_SCHEMA` | K | The first row |
| `schema.OTHER_ROW` | K | A row that the kernel knows nothing of |

## Run it

    PYTHONPATH=. python planning/reviews/r1c-kernel/build_world.py /tmp/r1c --pictures      # the town, its history, and pictures
    python tests/rules.py /tmp/r1c/town.json
    PYTHONPATH=. python planning/reviews/r1c-kernel/trials.py                               # refusals, voids, views, speeds
    python planning/reviews/r1c-kernel/check_names.py

The numbers of the old generator were taken with a throwaway script that timed `survey` and `claim` in one run. Pictures need node, and Playwright with its Chromium.
