# How the town generator works

A guide for a programmer who is new to the code. It explains the new generator, in `townkit/` and `packs/`: how
it is built, why, and how to change it. Read it before you change code. For a first look, read the [three-page overview](overview.md).

The old generator, in `rivertown/`, has [a guide of its own](how-the-old-generator-works.md), and one short
section here ([section 14](#14-the-old-generator)). What a pack may write, word by word, is printed by
`python -m townkit describe`. The plan of work, and the history of every task, is
[`planning/redesign-plan.md`](../planning/redesign-plan.md). Why the design is as it is, at more length, is in
[`docs/redesign/`](redesign/README.md).

Dec 30, 2026. Phases 1 to 5b of the plan are done.

## Contents

1. [Start here](#1-start-here)
2. [The big picture](#2-the-big-picture)
3. [Data structures: the kernel](#3-data-structures-the-kernel)
4. [One turn, step by step](#4-one-turn-step-by-step)
5. [The ground and the site contract](#5-the-ground-and-the-site-contract)
6. [The model of actors](#6-the-model-of-actors)
7. [What every town shares: `common/`](#7-what-every-town-shares-common)
8. [Core algorithms in depth](#8-core-algorithms-in-depth)
9. [Packs](#9-packs)
10. [What comes out](#10-what-comes-out)
11. [Testing and tools](#11-testing-and-tools)
12. [How to change it](#12-how-to-change-it)
13. [Where it is weak](#13-where-it-is-weak)
14. [The old generator](#14-the-old-generator)

---

## 1. Start here

### What it makes

The generator grows one invented town over centuries: from a ford in a valley in the year 1000, say, to a walled
market town in 1750. The result is **a stack of dated maps**. Every road, plot, house, wall and quay is a
*record* with a start year and, once it is gone, an end year. The town in any year is the records that stood in
that year.

Nothing is ever erased. Every record says:

- **when** it began and ended (`start`, `end`);
- **who or what made it** (`by`: an actor, a process of nature, or the times);
- **why** (`cause`), and why it ended (`why`);
- **what it replaced** (`replaces`), and the shapes it had before (`was`).

So any house can answer "why are you here?", and the answer is the decision that put it there.

### How to run it

```
pip install -r requirements.txt -r requirements-dev.txt     # Python 3.12 or later

python -m townkit check tests/author/hamlet.py               # all that is wrong with a scenario, by file and line
python -m townkit describe                                   # the vocabulary a pack may use, as text
python -m townkit describe --guesses rivertown               # every number of a scenario that is a guess
python -m townkit try rivertown --seeds 1-3                  # what came of a few towns, as text, with the town rules
python -m townkit look rivertown --seed 1 --close            # a picture, to looks/. Also --field near.heart, --year 1300
python -m townkit explain rivertown --seed 1 --id 51         # why this thing stands here. Also --at east,south
python -m townkit grow rivertown --seed 1                    # to web/grown/, for the viewers
python -m http.server -d web                                 # then http://localhost:8000/grown/
```

A scenario is named by its module in `packs/scenarios/` (`rivertown`, `harbour`, `medina`, `medina_harbour`)
or by a path. The same scenario and seed always give the same town. So `try`, `look`, `explain` and `grow`
each grow it anew, and nothing is cached on disk. A river town takes some 20 to 30 seconds; a harbour medina
up to 110.

### A town in one paragraph

A *site* makes a land for the seed: heights, water, rock, wood, and features such as a ford. Travellers from
places outside wear tracks across it, and stop where their tracks meet near the ford. That is the *heart*. Then,
turn after turn (five years each, by default): nature does what it does (silt, the sea, an earthquake); fire and
wear bring houses down; the *times* bring newcomers or a plague. Then people look round. Each kind of actor
(the households, the commune, the ruler, the parish) sees what it lacks: a home, a lane, a market, a wall. Each
want draws how long it waits, by how urgent it is. What falls within the turn is done: the actor lists its
options, weighs each by *fields* (how near the heart, how steep, how busy the street in front), takes the best,
and carries it out in one *act*. The act leaves records, each with the reason that set the choice apart.

### Glossary

The project uses everyday words in fixed senses. These are the ones you will meet in the code.

| Word | Meaning | Where |
| --- | --- | --- |
| **record** | A thing on the map: road, plot, building, wall. Typed, dated, never deleted | `kernel/records.py`, kinds in `common/kinds.py` |
| **group** | People who act as one, not on the map: an actor, a household | `kernel/people.py` |
| **world** | The clock, the ground, the records and groups, and the history | `kernel/world.py` |
| **ask** | The only way to read the world | `kernel/ask.py` |
| **act** | The only way to change it: a transaction, done whole or not at all | `kernel/change.py` |
| **history** | The list of acts: year, source, reason, ids touched | `kernel/change.py` |
| **view** | Something worked out from the world and kept until what it reads changes | `kernel/views.py` |
| **outlook** | The town as people find it when they look round. Views it holds for the turn are *overlays* | `model/outlook.py` |
| **field** | A number for each place, such as `steepness` or `near.trade` | `ground/field.py`, `common/fields.py` |
| **weights**, **needs** | How much someone cares for each field. Below 0, they keep away | `model/fields.py` |
| **parameter** | A named number with a unit and a meaning, part of a class | `kernel/params.py` |
| **guess**, **source** | Marks on a number: no source, or where it is from | `kernel/params.py` |
| **reason** | Why something is so: a key and some facts. Words come from a pack | `kernel/reasons.py` |
| **capability** | What one part provides and another requires, such as `feature.flow` | `kernel/capabilities.py` |
| **actor** | People who change the town: a cohort of households, a body, travellers | `model/actors.py` |
| **sort** | What a pack writes about a kind of actor (`Body`, `Households`, `Wayfarers`) | `model/actors.py` |
| **aim** | What a sort is after: a project, a cause, a patience, maybe a given date | `model/actors.py` |
| **cause** | What makes an aim a want this turn: a lack in the town, or a call of the times | `model/causes.py` |
| **want** | An aim whose cause holds now, with its urgency | `model/wants.py` |
| **patience** | The years people would go on without something only just lacking | `model/actors.py` |
| **urgency** | Lack divided by patience: one over the years they would still wait | `model/wants.py` |
| **given** | A date for a want, where its cause is not known or is history's | `model/actors.py` |
| **standing want** | A want every people has, which no pack can leave out, such as a way out | `common/way_out.py` |
| **project** | How someone goes about a want: options, years, carry out | `model/projects.py` |
| **option** | One thing a project could do now. Options are a table, with fields and *columns* (taste, price) | `model/projects.py` |
| **works** | What takes longer than a turn: founded once, then built part by part | `model/works.py` |
| **process** | What nature does (handed the ground), or fire and wear (handed the *fabric*, what is built) | `ground/process.py` |
| **shock** | What the times bring at a moment: newcomers, a toll, a shift of a condition | `model/times.py` |
| **condition** | A named number of the times over the years, such as `trade` or `army`. With shocks, *the times* | `model/times.py` |
| **telling** | How the log tells of an act: title, note, words for when nothing was hit | `ground/process.py` |
| **site** | A kind of land: makes the ground for a seed, and lists its processes | `ground/site.py`, `packs/sites/` |
| **feature** | Something at a place on the ground: a crossing, a flow, a shore, a landing | `ground/features.py` |
| **culture** | A people: materials, actors and their aims, how they walk | `author/culture.py`, `packs/cultures/` |
| **tradition** | A function that several cultures call to add shared crafts or forms | `packs/traditions/` |
| **context** | The times and the world outside: conditions, routes, shocks | `packs/contexts/` |
| **scenario** | A site, a culture, a context, a map size and the years | `author/scenario.py`, `packs/scenarios/` |
| **heart** | The one place everybody walks to. Found by travellers before any house | `common/find_heart.py` |
| **centre** | Something people go to, by kind: heart, trade, faith, power, water | `common/centres.py` |
| **compound** | A body's large plot with its buildings, such as a church in its yard | `common/found_compound.py` |
| **lot** | An offer of a plot along a street, worked out from the streets. Not a record | `common/plot_form.py` |
| **plot** | A record: a piece of ground a household holds | `common/kinds.py` |
| **free place** | A free lot, or an empty plot, from which one can walk out of town | `common/take_plot.py` |

---

## 2. The big picture

### The layers, and who may import whom

```mermaid
flowchart TD
    packs["packs/<br/>sites, cultures, traditions, contexts, scenarios"]
    author["townkit/author/<br/>the vocabulary, and the commands"]
    common["townkit/common/<br/>what every town has: kinds, households, lanes, walls..."]
    model["townkit/model/<br/>actors, causes, wants, projects, works, the times, the turn"]
    ground["townkit/ground/<br/>maps, features, fields, processes, the site contract"]
    kernel["townkit/kernel/<br/>records, world, ask, acts, views, chance, clock, params"]
    packs --> author
    author --> common
    common --> model
    model --> ground
    ground --> kernel
    common --> ground
    common --> kernel
    model --> kernel
```

Each layer imports only those below it. Three rules are held by `tests/kernel/test_structure.py`, which reads
the syntax tree of every module:

1. **The kernel and the ground know nothing of towns.** They import nothing above them, and no name or text in
   them may hold a word such as *house*, *street* or *wall*. The kernel holds state, time, chance, questions
   and changes, and no rule about towns.
2. **A pack imports `townkit.author` and other packs, and nothing else.** A site may also import numpy, shapely
   and dataclasses, for it makes a land out of maps and shapes. Cultures, traditions and contexts may not import
   a site. Logic that a pack writes for itself uses `townkit.author.making` (section 9).
3. **A process or a shock is never handed the world**, nor any object that holds it.

`townkit/model` does not import `townkit/common` either, though no test holds it. The model knows nothing of
plots: what becomes of a town when something happens is handed to it, as an object (`Consequences` in
`model/turn.py`, built in `common/consequences.py`).

### Three kinds of change

There are three movers, and they are kept apart on purpose (`kernel/records.py`, `Mover`):

| | **Actors** (people) | **Processes** (nature, fire, wear) | **The times** (context) |
| --- | --- | --- | --- |
| Written in | A culture | A site; fire and wear in the culture | A context |
| Has | Aims, members, means | A state of its own, and rates | Conditions, routes, shocks |
| Decides | By weighing options | Nothing: state and chance | Nothing: its dates are history's |
| Is handed | `Eyes`: `ask` and the outlook | The ground; or the fabric | A few measures and its conditions |
| Changes | Records, through projects | Gives back effects: a move of the ground, a harm, pieces that fall | People and conditions, never a thing |

**Nature and the times change what is so; people respond to what is left.** That sentence is the turn
(section 4). Nature cannot spare the market or seek out the rich, for it is never handed them. A storm takes
the shore; then households without a home want one, travellers want a way round, and the commune wants the
street back. Nobody wrote code "after a storm". The wants arise from the state that is left.

A part may read what it needs, as long as each cause is a logical one: the plague reads crowding, a fire what
is built and how close, the times how many a town draws (row 395 of `DECISIONS.md`).

An example of the split: in the Maghreb, a conqueror tears down the walls of a town that held out. The context
says only that an army is about (the condition `army`, in `packs/contexts/medieval_maghreb.py`). The
conqueror is an actor of the culture, with the aim to tear down walls while `army` is above 0.5 and a wall has
stood for 25 years (`packs/cultures/maghreb/__init__.py`, `conqueror`). Which file an actor is written in says
only which part it belongs to, and which part the log says the act came from.

### Parts talk through the town

A site, a culture and a context never name each other's contents. They meet only in the world:

- A site says where one can come onto the map (`WayIn`). A context says which routes lead here (`Route`).
  `common/comers.py` matches them, and is the only place where the two meet.
- A culture asks `site.has(FLOW)`, never "is this the river site". A field that needs a flow says so
  (`requires`), and a scenario whose site has none is refused by name before a town is grown.
- A fire names a weakness in a word (`burns`); a material says it has it. Neither knows the other.

### Chance by name

Every random draw comes from a stream that belongs to an owner and a purpose:
`world.rng(owner, "material")`. The stream is made from the seed and those names (`kernel/chance.py`). So one
more house, actor or event changes no draw elsewhere. Two versions of the code can be compared house by house.

The other side: **a name is part of the chances.** Rename an actor, an aim or a pack, and the same seed grows
another town.

### Nothing erased, and one way in and out

All reads go through `ask`; all changes go through an act. That one rule is what makes the rest possible:

- The history is complete, because there is no other way to change anything.
- Views can be cached safely, because the kernel sees every change and knows what it touched.
- A project may find out halfway that it cannot be done, and give up. Everything it did is undone.
- A debug run can check every act (`World(..., checks=[...])`).

### Why it is built this way

The old generator drew the line between data and code by file type: TOML said what, Python said how. Data was
modular, but the code was one `Town` that every culture shared. So logic that differed by culture either went
into the shared code, as an assumption about all towns, or the TOML grew switches. The redesign draws the line
by **who owns a thing** instead. A pack is Python that describes, and a culture's own logic is a class in its
own pack ([`docs/redesign/README.md`](redesign/README.md)).

Packs are written by a language model (row 354). So the format is typed constructors that refuse mistakes at
once, with the file and line, and tools that answer in text: `check`, `describe`, `try`, `look`, `explain`.

And one model replaces three kinds of behaviour (a growth curve, agents, dated events): somebody wants
something, weighs the options, and acts. That is the same idea the records already stated, with a maker and a
cause on each.

---

## 3. Data structures: the kernel

### Records and kinds

A kind of record is a dataclass under `@record` (`kernel/records.py`). Every attribute is marked as `Saved[...]`
(in the file) or `Working[...]` (only in memory). An unmarked one is refused when the class is defined, so a new
attribute can never be dropped from the file by mistake.

```python
@record("plot", detail=OUTLINE)
class Plot(Record[Polygon]):
    road: Saved[Link]              # an id of another record
    frame: Working[Frame]          # what lots are measured by; not saved
    ...
```

The base `Record` has `id`, `start`, `end`, `by` (a `Source`: mover and name), `cause` and `why` (each a
`Reason`), `replaces`, `was` and `geom`. A record is whole when it is made: the act supplies id, year, source
and cause. Shapes are shapely geometries, flat, never empty.

The kernel has no kinds of its own. They are in `common/kinds.py`: `Road`, `Plot`, `Building`, `Heart`,
`Compound`, `Hall`, `Market`, `Wall`, `Gate`, `Postern`, `Bridge`, `Quay`, `Sea`, `NewGround`, `LostGround`,
`Damage`, `Trace`, `Ruin`, `OldWall`. A works is a record too (`model/works.py`).

**Groups** are people (`kernel/people.py`): an `Actor` (`model/actors.py`) or a `Household`
(`common/households.py`). They live in the world, are dated, and belong to actors through `belongs_to`. They are
not saved in the file yet.

**Where someone lives is written on the household, and nowhere else.** A household has a home as long as the
plot it names stands. So whatever ends a plot leaves people who want a home, and nobody has to tell them.

### The world, `ask` and acts

```python
world = World(ground, clock, seed)
world.ask.standing(Plot)                     # what stands now
world.ask.near(Plot, shape, 75)              # by a spatial index
world.ask.condition("trade")                 # a condition of the times
world.ask.ground(Ground).slope               # the ground, asked for by its class

with world.act(by=Source(Mover.ACTOR, "household"), why=Reason("home")) as tx:
    plot = tx.add(Plot, geom=outline, frame=frame, road=street.id)
    tx.end(old_house)                        # with the act's reason, or one of its own
    tx.reshape(neighbour, smaller)           # a new outline; the old one goes into `was`
    tx.change(plot).road = other.id          # any other attribute
    if blocked:
        tx.give_up("somebody has built there since")   # all of it is undone
if not tx.done: ...                          # tx.given_up says why
```

The rules (`kernel/change.py`):

- **A change is made at once**, so the code inside an act sees its own work. If the act gives up or raises, all
  of it is undone.
- **One act is one decision of one mover.** There is no act inside an act. Its reason serves for all it does.
- **The history keeps** the year, the source, the reason and the ids added, ended, reshaped and changed. It keeps
  no old values and no acts that gave up.
- **An act may be told** (`tx.tell(title, note)`). The told acts are the town's log, which the viewer shows.
- `world.advance()` is the only way to the next turn.

### Views

A view is a function of `ask`, declared with what it reads (`kernel/views.py`):

```python
@view(depends=(Plot,))
def homes(ask: Ask) -> Numbers: ...          # common/fields.py

ask.view(homes)                              # worked out once, then kept
```

It is worked out again only when a kind it depends on changes, or the year, the ground or a condition it
names. An `ask` handed to a view refuses anything it did not declare, so a dependency cannot be forgotten. Its
answer is shared, so arrays are locked.

**Overlays are held for a turn.** Walking distance, traffic and land value are views marked `overlay=True`.
`ask.view` refuses them. They are read through the outlook, which works them out once when people look round
(row 377). So everybody who chooses in a turn sees the same town, whoever asks first. A field marked `live`
(`neighbours`, `density`) sees what stands at the moment, so newcomers in one turn do not all crowd onto one
good spot.

Why per kind and not per place: walking distance changes all over the town when one bridge is built. Tracking
changes by place would be more code for little gain (row 376).

### Fields and weights

A field gives a number for each of many places at once (`ground/field.py`):

```python
class Field(Parameters, ABC):
    name: str            # what weights call it: "flow.below"
    meaning: str         # what it measures, and what low and high stand for
    low: str; high: str  # for the key of a map
    measures: str        # as a reader sees it, claiming nothing: "Length of walk to the middle"
    def at(self, sight: Sight, places: Places) -> Numbers: ...
```

`Places` holds, for each place, its middle (where one lives), its front (where one steps onto the street) and
what it faces. A field reads the views it names in `reads`, through a `Sight`. `Weights` (`model/fields.py`)
maps field names to numbers; `Fields` is the set in one town, and checks that every weighed name exists.

### Parameters, guesses and sources

Every number that is a judgement is a named parameter of a class (`kernel/params.py`):

```python
class Fire(OnFabric):
    scar: float = param(guess(25.0), "years", "how long the burnt ground shows it", least=0)

Fire(scar=source(40, "ideas/research/a-note.md, fires"))   # a pack sets it, and says where it is from
```

A `Parameters` class is a frozen, keyword-only dataclass. Its constructor checks types and ranges, and refuses
with the file and line of the pack that called it. In code, `fire.scar` is a plain float. `guess(...)` and
`source(...)` wrap a number in a `Marked` value that keeps its origin; sums of marked numbers keep the mark.
`describe --guesses` lists every guess a scenario is grown from, by its line.

### Reasons and sentences

No sentence that reaches a record is in `townkit/`, but for defaults a pack may replace. An act gives a
`Reason`: a key and some facts, and for a choice between places, `decided`, a `Measured` with the field, its
value here and its average over all options (`kernel/reasons.py`). The record saves those numbers as they are.

The words come from the packs. `Sentences` gathers them, and refuses a key two packs give unless one says it
changes the other. The default sentence for a choice is `"{measure}: {here}, average {average}"`, so every
project gets a true reason for nothing: *"Length of walk to the middle of the town: 0.7 min, average 11"*.
A pack may word it otherwise (`because_of`), but the numbers stay (row 389).

### Capabilities

A capability is a constant: `FLOW = Capability("feature.flow", "water that runs one way")`
(`kernel/capabilities.py`). Parts say what they `provide` and `require`, and `check_contracts` tells all that is
missing at once, before a town is grown. The ones in use:

| Capability | Provided by | Required by |
| --- | --- | --- |
| `feature.crossing`, `feature.flow` | A river (its ford and its water) | The bridge; the field `flow.below` |
| `feature.shore`, `feature.landing`, `way.water` | A coast | Quays, the field `landing`, sea trade |
| `feature.channel` (`packs/lands.py`) | The oasis | The oasis's fields `upstream` and `garden` |
| `centre.heart`, `centre.trade`, `centre.faith`, `centre.power`, `centre.water` | Whatever project can make one | The fields `near.*` and `walk.*` |

What every site has (height, slope, wet, rock, climate) is no capability. Code may read it freely. A centre kind
is "provided" if some project could make one; whether one stands now is a question for `ask`.

---

## 4. One turn, step by step

### How a run is put together

`townkit/author/scenario.py` turns a scenario into a `Run`:

```
begin_town(scenario, seed)
  put_together(scenario)        # the culture function is called with the site; the actor sorts, wear, fire,
                                # the context's shocks and the site's processes are named; the fields are
                                # gathered: of every town, of the site, of the culture, given off by crafts,
                                # and land value
  scenario.site.make(seed, size)  # a Land: the ground, a start, the ways in
  Parts.run(land, seed)         # World(ground, clock, seed) and Run(...)
  begin(run, land)              # common/beginning.py: places outside, travellers wear roads, the heart
  bring_people(run)             # every other actor of the culture: the households' cohort, the bodies
run.to_the_end()
```

What was there before the town (the travellers' tracks and the heart) is done before the first turn, by
`Run.before_the_town`. It took centuries, so nobody draws how long it waits. Otherwise some households would
come before the road.

### The turn

`Run.turn` in `townkit/model/turn.py` is the whole of it, and its order:

```
turn
 ├─ the times set this year's conditions
 ├─ nature:      each process of the site is handed the ground   → effects → one act each
 ├─ fire, wear:  each is handed the fabric                       → effects → one act each
 ├─ shocks:      each is handed the measures and its conditions  → blows   → one act each
 │
 ├─ look round:  one Outlook for all (the overlays are worked out and held), and Eyes
 ├─ gather:      every actor, every aim: does its cause hold? → wants, the most urgent first
 ├─ works:       works already begun go on, the most urgent first, and wait for nobody
 ├─ in time:     each other want draws its wait; those within the turn are pursued, the earliest first
 │
 └─ noted:       what only the file needs (traffic counts, maps of fields, the sea bed)
```

**Whatever nobody wants comes first** (row 384). Then people respond in the same turn. A house that fell to wear
is rebuilt in the same turn, not one turn late because of our clock.

**When somebody gets round to a want** (row 381). Urgency is the lack divided by the patience, in one over
years. Each turn, each want draws an exponential wait with that rate, from a stream of its own
(`in_time`). If the wait falls within the years of the turn, it is done. Such a wait has no memory, so two
turns of five years behave as one of ten. Chance is in *when* people act, not in *what* they choose.

**A want is not kept.** It is gathered anew each turn from its cause, and is gone when the cause is. Before each
want is pursued it is asked again (`Want.as_it_is`), for others may have met it meanwhile.

**A want of many draws once.** The households' cohort has one want "home" for all its members without one, and
in the turn it is met, each of them looks.

### Pursuing a want

`model/pursue.py` holds what is alike for every project:

1. **Options.** The project returns a table, `Options`: what could be done, where each is (`Places`), and its
   own columns. No options is a fine answer.
2. **Scores.** `Table` reads each field the project weighs from the outlook, and each column from the options.
   The score of an option is the sum of weight × value (`Scores` in `model/outlook.py`). `only_where` drops
   options below a least value of a field.
3. **Choice.** The best open option is taken (`Table.best`). For a cohort, members choose one after another, in
   the project's order (`TakePlot` lets the richest choose first), each with their own weights if they differ
   (`weights_for`, used by the lean of rich and poor).
4. **Reason.** The field with the strongest *lead* (weight × (value here − average)) decided. Its name, value
   and average go on the reason (`Table.reason_for`). Not the largest share: a field that is large everywhere
   decides nothing.
5. **Act.** The option is carried out in one act. If it gives up (the ground was taken meanwhile), all is
   undone, the option is closed, and the next best is tried.
6. **Live fields** are read again after each act, so the next member sees who settled where.

A `Watcher` may look on and change nothing. `try` and `explain` use one to learn what was wanted, scored and
spent.

### A worked example: one household's home

Run `python -m townkit explain tests/author/hamlet.py --seed 1 --id 51`:

```
Plot 50, since 1000, made by household: "Nearness on foot to the middle of the town: 49 of 100, average 6".
- Building 51, since 1000, made by household: "A house for a new household". Of timber.
- household 1000.3 (id 46), since 1000. Came because: "They came to find a living". No craft, means 0.97.

The choice of 1000: household 1000.3 wanted `household.home`, since a household has no home, and took the best
of 511 options.
                     weight       here  next best    average       lead
  near.heart           3.20       0.49       0.37       0.06       1.37
  walk.heart          -10.0       0.01       0.02       0.10       0.90
  flood               -1.10          0          0       0.29       0.32
  steepness           -9.00       0.01       0.01       0.02       0.11
  price               -1.00          0          0          0          0
  taste                0.50       0.46       0.94       0.49      -0.01
  score                           1.63       1.44      -1.06       2.68
```

What happened, step by step:

1. **Before the first turn**, travellers wore roads between the places outside and found the heart at the ford
   (`common/beginning.py`). `bring_people` brought in the households' cohort, with no members yet.
2. **The shock `Arrivals`** (`common/arrivals.py`) read the condition `arrivals`, the curve of `Growth` (5.9
   households in the year 1000), against `Measures.households` (0), and gave `Newcomers(6)`.
3. **`Run.strike`** opened an act by the times. `InATown.came` called `come_to_work`
   (`common/households.py`): crafts take their share, the rest have none. Each `Household` was added with its
   means drawn from its own stream, `world.rng("household 1000.3", "means")`. The reason is the shock's
   `because`: "They came to find a living".
4. **People looked round.** `Outlook` worked out the overlays the weighed fields read: the cost of walking, the
   ways to the heart, the streets.
5. **`gather`** asked every aim of every actor. `WithoutHome` (a cause made by `Households.every_aim`) found
   six members without a home: a lack of 1, patience 0.5 years, urgency 2.
6. **`in_time`** drew the wait: an exponential with a mean of half a year, well within the turn of five.
7. **`pursue`** asked `TakePlot.options` (`common/take_plot.py`) for the free places: every free lot along the
   streets (`Strips.free_lots`, a view) and every empty plot, if a street leads out of town from it. 511 of
   them, each with a `taste` drawn for that lot.
8. **The table** read `near.heart`, `walk.heart`, `flood` and `steepness` for all 511, and the richest member
   chose first. Household 1000.3 (means 0.97) took the best.
9. **The reason**: `near.heart` had the strongest lead, 1.37. So the plot's cause is that measure, with its
   value here and its average, worded by the default sentence.
10. **The act**, by the actor's source ("household"): `TakePlot.carry_out` checked that the lot is still free,
    added the `Plot`, had `BuildHouse.build_on` add the `Building` (its material drawn), and `move_in` wrote the
    plot on the household.
11. **The next member** chose from the same table, with that option closed and the live fields read again.

`explain` gets the table because it grows the town again with a `Watcher` that keeps three rows of each choice:
what was taken, the next best, and the average (`author/explain.py`). The saved file holds no scores.

---

## 5. The ground and the site contract

### The ground

`Ground` (`ground/ground.py`) holds the maps a site gives: `elevation`, `water`, `water_outline`, `wet`, `rock`,
`roughness`, `wood`, the rock `layers`, the `water_level`, and `features`. A map is a numpy array indexed
`[row, column]`, row 0 at the north. A *place* is the other way round: metres east, then metres south
(`ground/maps.py`). Mixing them up is the classic bug, and `Ground` refuses a water outline that disagrees with
its cells.

From these it works out, once and cached: `slope`, `distance_to_water`, `regions` (connected pieces of dry
ground: "the same side of the river"), `cost` (what a metre of going costs, by `Going`), and hauls from each
rock layer.

**A ground never changes.** `ground.sink(area, depth)` and `ground.raise_(area, to, wet=...)` return a
`GroundChange`: the ground before, another ground after, and the shapes lost and gained. Only an act puts the
new one in the world (`tx.move_ground(change)`). So a cached map is never old: it belongs to one ground. And
undoing an act puts back the very same ground (row 378).

### Features

A feature is a small typed class at a place on the ground (`ground/features.py`):

- `Crossing`: an easy way over water, with a width and a wait. A ford. A bridge is built at one.
- `Flow`: water that runs one way, as a line. `ground.metres_below(place, others)` measures along it.
- `Shore` and `Landing`: the edge of a sea, and where boats come in.
- `Bluff`: high ground by the water.

Each says which capabilities it provides, and what becomes of it when the ground moves. A site may bring its
own class, as the oasis's channel builds on `Flow`. What people build at a feature is a record, and never
changes the feature: a crossing *has* a bridge if a bridge stands in its area.

### Processes

A process is a description, the same for every run (`ground/process.py`):

```python
class Process[Sees](Parameters, ABC):
    name: str; title: str; because: str
    told: Telling | None = None
    def begin(self, sees, rng): ...                       # its state for one run
    def step(self, state, sees, clock, rng) -> Iterable[Effect]: ...
```

`Sees` is `Ground` for nature and `Fabric` for fire and wear. An effect is a `GroundChange`, a `Harm` (a map of
the chance that the blow reaches what stands in each cell, as an earthquake), or `Falls` (pieces of the fabric
that fall, each with a chance). A process carries nothing out. `Run.carry_out` opens one act per effect, and
`common/consequences.py` decides what that ends (section 7).

`happens(rng, clock, each_year)` turns a yearly rate into a chance for the years since the last turn, so a rate
means the same with any length of turn.

### Ways and the cost of going

`ground/raster.py` holds all work over whole maps: `ways_from(cost, starts, cell)` gives the cheapest way from
every cell to the nearest start (`Ways.distance`, and `Ways.back(cell)` for the path), by scikit-image's
`MCP_Geometric`. A cost map says what a metre through each cell costs; 1 is level going. Infinite blocks; very
high (4000) is dear but no barrier. A barrier's cells must meet side by side, or a way slips through a corner.
All calls to scipy and scikit-image are in this one file.

### What a site must give

A `Site` (`ground/site.py`) holds what is the same for every seed. `site.make(seed, size)` gives a `Land`.

| Must give | May give |
| --- | --- |
| `name`, `climate` (`"green"` or `"dry"`) | `provides`: the capabilities of its features |
| `make_ground(seed, size)` | `water_name`, if it has open water |
| `start(ground)`: what draws people, such as a ford | `ways_in`: if some come by water (by land is found for it) |
| | `own_fields()`: fields only this land has (`exposed` on a coast, `upstream` on the oasis) |
| | `processes`: what nature does there |

`make` holds the ground to `provides` both ways: what is promised must be there, and what is there must be said.
A site never says who comes, how many, or what they build. It draws from `site.rng(seed, purpose)`, before there
is a world.

The three sites are in `packs/sites/`: `river.py` (the green valley and the dry valley, the pattern for a new
site), `harbour.py` (a coast, with silt and the sea taking land, and a storm), and `oasis.py` (a dry plain with
qanat outlets, channels, gardens, water that weakens and sand that comes).

---

## 6. The model of actors

### Sorts, actors and aims

A pack writes **sorts**; the world holds **actors** (`model/actors.py`). There are three sorts:

- `Body`: does things as one, such as a commune, a parish, a ruler, merchants. One crew, one thing at a time.
- `Households` (`common/households.py`): a cohort that stands for many who each want something for themselves.
- `Wayfarers` (`common/wear_road.py`), a `Travellers`: they pass through, from each place outside.

Each sort has aims:

```python
Aim(
    name="market",
    project=MARKET,                                            # how
    when=at_least(households, guess(28)) & none_stands(Market),  # the cause
    given=Given(because=DATES, earliest=1120, spread=70, odds=guess(0.92)),
    patience=guess(50.0),                                      # years they would wait, if only just lacking
)
```

(from `packs/cultures/northwest_europe.py`, the ruler). An actor's key for reasons is its name and the aim's:
`ruler.market`, with the culture's name before it.

### Causes

A cause looks at the world as people see it (`Eyes`: `ask` and the outlook) and says how much is lacking
(`model/causes.py`). **0 is nothing, 1 is one whole lack**, 2 is twice that. It remembers nothing, so a want
lasts exactly as long as its cause. Every cause must say when it ends: a wall is wanted while the threat lasts
*and none stands*.

The vocabulary:

| Cause | Holds when |
| --- | --- |
| `above("trade", 0.5)`, `below(...)` | A condition of the times is above or below a limit (origin: the times) |
| `at_least(households, 90)` | A measure, a view, is at least a limit |
| `none_stands(Wall)`, `stands(Wall)` | No finished record of a kind stands, or one does |
| `stood_for(Wall, 25)`, `gone_for(...)`, `never_gone(...)` | How long one has stood, or been gone, or that none ever ended |
| `a & b` | Both; it calls as loudly as the weaker (the smaller size) |

`common/` adds causes about the town: `few_free_places` (lanes), `unserved` (compounds), `busy_streets`,
`nobody_uses`, `ungated_streets`, `empty_shops`, `no_quay_serves`. A cause about members (`WithoutHome`) returns
which members lack it in `Lack.members`.

A want has one of three origins (`Origin`): **the town**, **the times**, or **given**. A *given* date is the
exception (row 352). It says from when (`earliest` ± `spread`) and in what share of towns at all (`odds`), drawn
per actor (`drawn_date`). Never until when: the cause says that.

### Patience and urgency

Urgency = lack ÷ patience. A pack judges each aim alone: *if this were only just lacking, how many years would
these people go on without it?* The order between aims follows; nobody sets it. Some guesses to hold on to, from
`Aim`'s docstring: a roof half a year, a way out of one's house 1, a wall when raids are common 3, a place to
trade 10, a church for one's own quarter 30.

`gather` sorts wants by urgency, then by how many they are for (fewer first: a tanner has few places that will
do), then by name. The name is an arbitrary but stable tie-break.

### Projects and options

A project is "who, among which options, and how" (`model/projects.py`):

```python
class Project[Option](Parameters, ABC):
    name: str
    because: str                          # the sentence where nothing set the choice apart
    needs: Mapping[str, float] = {}       # weights of fields and columns
    because_of: Mapping[str, str] = {}    # other words for a measure that decided
    only_where: Mapping[str, float] = {}  # least values: what it cannot do without
    least: float | None = None            # a score below this is not worth it

    def options(self, case: Case) -> Options[Option]: ...
    def years(self, option: Option) -> float: ...
    def carry_out(self, tx: Transaction, chosen: Chosen[Option]) -> None: ...
```

A project does not weigh, choose, open the act or name the reason; `pursue.py` does that for all. It may declare
`own` columns (numbers only it knows, such as `taste` and `price` in `TakePlot`), `reads` (overlay views it asks
the outlook for), `provides` and `requires` (capabilities), `in_order` and `weights_for` (for cohorts).

`only_where` exists because a sum of wishes lets much of one make up for none of another: tanners once settled
on a hill 600 m from the river (row 390).

### Works over years

A project that may take longer than a turn builds on `LongProject` (`model/works.py`). The rule is by duration
alone: what fits in a turn is one act; what does not is a works (row 374).

- **The founding act** (`begin`) takes the ground and sets a `Plan` of `Part`s. It adds a `Works` record.
  Others leave that ground alone while somebody builds, and for `keeps` years after.
- **Each step** is a small project of its own (`Step`): its options are the parts that can be built next. Each is
  an act. A closed plan needs only `build`; an open one finds the next part from what it finds.
- **Each step leaves a town that holds together.** A street still passes where the wall has not closed.
- **What is half built is not the thing.** A stretch of wall is a `Wall` and stands in walkers' way, but
  `none_stands(Wall)` still holds and `finished(ask, Wall)` does not give it.
- **Going on is the same want as starting**, weighed every turn. A works can stop, and its ground is freed after
  `keeps` years.
- **One crew.** Whoever wants two works goes on with the one with the higher urgency per year of work left
  (`comes_first` in `pursue.py`). That order makes them wait least in all, and finishes what is nearly done
  first. It is no bonus.

### Standing wants

Some wants hold whenever the world is in a certain state, whoever left it so. `Households.every_aim` adds them
to every people, so no pack can forget them:

- **A way out** (`common/way_out.py`): a house with no street in reach that leads out of town.
- **A way to a yard** (`WayToYard`): the same for a compound or a hall.
- A home, a house on a plot whose house fell, building again after a blow (`WithoutHome`, `WithoutHouse`,
  `AfterBlow` in `common/households.py`).

So the old faults "a lane was given up and a house behind it had no way out" became one missing want, not four
bugs. Where a people's own act would cut a house off, the actor should not do it: the commune does not give a
street back to field if it is a house's only way out.

### The times

A `Context` (`model/times.py`) has conditions, routes and shocks.

- **A condition** is a named number over the years. `Dated` runs through `Era`s (each with a start, a full year,
  a value and a spread drawn per town). It is a fact of the times ("cannon are about"), not a setting of the
  town ("walls are worth nothing"). Read with `ask.condition(name)`.
- **A route** gives a way in a name and a weight, which may follow a condition.
- **A shock** is handed `Measures` (how many households live there, how many more what stands draws) and the
  conditions it names. It gives `Blow`s: `Newcomers`, a `Toll` (a share of households lost, chosen by exposure),
  or a `Shift` of a condition for some years.

`Times` holds the run: what was drawn for each condition and shock, and the shifts since.

---

## 7. What every town shares: `common/`

`townkit/common/` is the shared pack: the kinds, and every project, cause and field that more than one people
uses. Most are ports of the old generator's algorithms, with its numbers (marked as guesses). Each module's
docstring says *who wants what, among which options, and how*. Read that first.

### Beginning, and the travellers' roads

`beginning.py` runs before the first turn. `comers.py` gives each route of the context the way in that lies
furthest to its side; other ways in are places nearby. Each place outside is a `Comers` group, with a weight
that follows the times and how well its way in serves (`quay.access`).

`wear_road.py`: travellers want a way between each two places outside. The pair by which most go is worn
first; the others follow and use what is there, since a worn track is easier going. So tracks come together
where that costs less than going straight. `find_heart.py`: they stop where their ways meet near the start, on
a road, dry and level. If the heart is later lost, they find it again and the log tells it. `road_net.py`
joins a new line to the roads as pieces.

### Households and crafts

`households.py`. One actor, the cohort, holds the wants of all households: one want for a home for those without
a craft, and one for each craft. So places are scored once for many. Each `Household` has its own name, means
(drawn, `few_rich` makes the rich rarer), craft, and history.

A `Craft` has a share of households, a `TakePlot` with its own needs, and what its work gives off
(`Emission`). Newcomers take up crafts while fewer than their share have them (`come_to_work`). Emissions become
fields (`emitted_fields`), such as `nuisance` near tanners.

### Plots, lots and courtyards

A **plot form** says how the ground along a street is divided into lots (`plot_form.py`). A lot is no record.
It is an offer worked out from the streets and drawn once, so one more lane changes no lot on another street.
Which lots are free is asked anew when what they depend on changes (`PlotForm.free_lots`).

- `Strips` (`strips.py`): long plots hanging from the street, house on the front. North-west Europe.
- `Courtyards` (`courtyards.py`): short wide plots wall to wall, each built round a court. They take in scraps
  beside them and close the end of a dead end. The Maghreb.

`take_plot.py`: a household takes the best free place and builds in the same act. `build_house.py`: the house,
its material (one draw over the culture's materials, by pull, supply and means) and its floors.
`split_join.py`: heirs split a wide plot near the heart or buy the one next door; a neighbour buys an empty
plot. `frame.py` gives places on a plot as shares of its width and depth.

### Lanes, ways out, and `LaysWay`

Every way laid over the ground to a street shares one base, `LaysWay` (`lay_way.py`): the cost of a metre over
the ground and round what stands, the cheapest end, the line back, and laying it with the plots in its way cut
back (by `InATown.cut_through`). Section 8 explains the algorithm.

- `cut_lane.py`: whoever holds `frontage` (the commune, the ruler) cuts a lane while free places run short of
  those who seek a home (`few_free_places`). The lane is judged by the lots it would have, with the walk down it,
  against the free places (row 393). A craft may cut its own lane (`Craft.way`).
- `way_out.py`: the standing want above.
- `widen_street.py`: a busy street is widened and paved, one grade at a time.
- The Maghreb's dead ends are a `CutLane` in its own pack (section 9).

### Walking, centres and traffic

`walking.py` is the most used module: the cost of walking, the ways to each kind of centre, and the traffic
(section 8). **The unit is a metre along a street**; anything else costs more. A culture's `Walking` says how
its people walk and their errands (`Errand`: to the heart daily, to trade every second day). `traffic` adds the
travellers, swollen by the context's `trade`.

A centre kind is a capability (`centres.py`). A record says what it is a centre of (`centre_of`). The heart is a
kind of its own, there from the start. There may be none of a kind, one or several; a kind with none costs
nothing and is near nobody.

The fields of every town (`fields.py`): `steepness`, `flood`, `water` (open water and every flow), `flow.below`,
`landing`, `near.<kind>` (fades with the walk, more slowly in a larger town) and `walk.<kind>` (hours) for each
centre kind, `centrality`, `traffic`, `neighbours` and `density` (both live).

### Land value and change of hands

`land_value.py`: what a place is worth beside the homes of the town. The culture's `LandValue` weighs other
fields (`centrality`, `traffic`, `nuisance`) on a grid, each read as if on the nearest street; the map is
smoothed and measured against the plots people live on. It is an overlay. `TakePlot.lean` lets the rich add the
weights and the poor subtract them.

`change_hands.py`: when a house is worn out, heirs bid against newcomers by what the place is worth to their
means. Over the years the rich come to hold dear streets.

### Materials and outbuildings

`materials.py`: a `Material` has a pull (a condition may change it), a rock it is dug from and how far it is
carried, how long it lasts kept up and left, and weaknesses (`burns`, `weak`). `wear.py` is the process that
brings houses down by age and neglect, each between two bounds, drawing nothing. `outbuildings.py`: workshops in
the yard (`FillYard`), rooms over a lane (`SpanLane`), a craft's work yard (`WorkYard`). Each house has a chance
each year, drawn by the cause from a stream of the house.

### Compounds and shops

`found_compound.py`: a body founds a compound (a church in its yard, a mosque) when households are unserved:
more than those that stand can serve, or too far from the nearest. Every lot along the streets is an option,
built on or not; plots in the way are bought, up to `most`. `shops.py`: rows of small shops along a busy
street (`ShopStreet`) or round a yard (`Booths`), and trades that bid for each empty one (`LetShops`).

### Great works

Each is held by a body, at a date the pack gives, and draws more households once finished (`Draws`, read by
`arrivals.drawn`). All but the market place are a `LongProject`, built a part at a time:

- `stronghold.py`: a ring on high ground near the heart, its buildings, and a way up.
- `market_place.py`: the street at the heart widened into a square, with frontage round it.
- `bridge.py`: arches over a crossing, one at a time. Only the whole bridge takes the wait away.
- `quay.py`: the merchants' quay, a stretch at a time, at the best landing near the one in use. The landing in
  use moves to it; access by water follows depth near it. A waterfront may move out over an old quay.

### The wall and barriers

`wall.py`: `Enclose` raises a wall a stretch at a time (section 8 has its line). Every street that crosses a
stretch gets a gate (on a main road) or a postern. A street laid later through a wall wants a gate
(`OpenGate`). `TakeDown` lays a ring street on the line; `TearDown` (the conqueror) leaves nothing. A wall by
the sea runs along the shore and closes, with a sea gate. The fields `wall.inside`, `wall.outside` and `ring`
count only a closed wall. `barriers.py`: where a wall stands in the way of walkers and of ways that are laid.
A stretch half built stands in the way too.

### Harms, plague, and the wants after a loss

`consequences.py` is the one place that says what becomes of a town when something happens, by rules that ask
no cause:

- What stands goes on with what is left of it, if enough: a plot keeps its largest piece, a street each long
  piece. What makes sense only whole falls when touched: a house, a bridge.
- An address follows the street to its nearest piece.
- Ground gained or lost is recorded, and the sea anew each time the shore moves.
- A blow reaches what stands by chance. What is built of a material with the named weakness falls; the rest by
  the blow's chance. Burnt ground is marked as `Damage` for some years.
- Who loses their plot to the ground looks for another home, but a share leave for good.

**Nothing is mended there.** Streets cut in two stay so. People want, and see to it. The blows themselves:
`harms.py` has the fire (the culture's) and the earthquake (a site's); the storm is the harbour's own
(`packs/sites/harbour.py`, `Harm.takes` for those who live lowest). `depopulation.py` is the plague, a shock of
the context: who is hit goes by exposure, their plots stand empty for the culture to fill, and fewer come for
decades (a `Shift` of `arrivals`). Who builds again after a blow, in their own time, is `AfterBlow`.

### Going back to field

`back_to_field.py`: the commune gives back a street that nobody lives on, walks or travels, after so many years,
unless it is somebody's only way out; and a plot long empty. `countryside.py` draws the fields and woods round
the town for the saved file only; nobody in the town weighs them.

---

## 8. Core algorithms in depth

### Walking and cost surfaces

**What.** For each kind of centre, the cheapest walk from every cell to the nearest one; then the errands of
every home along those walks, counted per street.

**How.** `Walking.cost` builds one cost map from the ground, the streets, the walls and the crossings.
`Walking.ways_to(kind)` seeds every cell of every centre of that kind and runs `ways_from` (a geometric
minimum-cost path over eight neighbours). `walkers` traces each home's front back along `Ways.count_back` and
weighs it by how often the errand is made. A street's flow is the median over its cells, so a junction does not
make a whole street busy.

**Why.** One map per kind, not one walk per house, makes walking cost the same for 10 houses or 1000.
Walking does not depend on plots (row 376), so only a new street, centre, wall or bridge makes it old.

**Cost.** This is the costliest view in a turn: some 18 ms per kind of centre whenever a street is added. A
`ways_to` view keeps its last answer, and returns it when the cost map and the starts have not changed (a street
made wider changes neither).

### Field scoring and choice

**What.** Choose the best of many options, and say why.

**How.** One table per want and turn (`Table` in `pursue.py`): a row per option, a column per weighed name.
Fields read all places at once, as arrays. The score is a dot product. `leads = shares − mean(shares)` per
column; the largest positive lead is the reason. With a cohort the table is reused for every member; only live
columns are read again after each act.

**Why.** A choice between places is the heart of the generator, and a weighted sum is easy to explain: every
record's reason is a field, its value here and the average. A taste drawn per lot is a column like any other, so
when chance decided, the reason says so ("Personal liking for the place, drawn by chance").

**Cost.** A thousand households over 30 turns took 0.2 s in the trial of the model. Most of the time goes to
working out the overlays, not to the sums.

### Laying a way

**What.** A lane, a way out, a ring street: the cheapest line over the ground from a place to a street.

**How** (`LaysWay`). A cost map over a window of the map: the ground's cost, `plots` more through plots people
live on, `gone_round` (300) through yards, halls and walls but at gates. `ways_from` from the starts; the end is
the street cell that costs least to reach (`nearest`), refused if it costs more than `most` metres of level
going. The path is traced back (`path`), its end near the street trimmed, its bends spread out, and laid as
streets of about `piece` metres (`road_net.lay`). The plots under it, within `cut` metres, are cut back or end
(`InATown.cut_through`); whoever lost a home or a house wants another, by the usual causes.

**Why.** The lane cut is ported from the old generator, where it was the tested part. Cutting through plots at
a price, not refusing them, lets a way through a full town exist when nothing else will do, as when the sea
cut the road.

**Cost.** Lanes and dead ends are among the dearest wants: each plans the lane it would cut to see whether it is
wanted (`CutLane.goes_to`, `offers`).

### The line of a wall

**What.** A closed line round the town's core, with at least two gates.

**How** (`Enclose.circuit`, `round_houses`, `wall_round` in `wall.py`). Take the plots on the heart's side of
every flow. Order them by walk to the heart, and take the nearest `takes_in` share. Union them with a disc
round the heart and what is to be taken in near them (a market, a church), with ground towards the heart.
Buffer out and back in to round it, take the exterior, and resample it to corners every `corner` metres. Cut
it back from the water and the map's edge. If it cuts a yard, grow the area round the yard and try again, up
to five times. If no line will do, lower the share by a tenth, down to `at_least`. Gates go where main roads
cross.

**Why.** A wall round the houses nearest on foot follows the town's real shape, and bends round yards rather
than through them. Ported from the old generator.

**Cost.** Small: once per wall.

### Fire spread

**What.** A fire that begins in one house and runs with the wind until it has taken its share.

**How** (`Fire.spread` in `harms.py`). Draw a share of houses (15 to 35 %) and a wind. The fire begins at one of
the `among` likeliest houses: by the fields the culture weighs (`density`, `fire_risk`), or else by crowding.
Distances from it are stretched downwind and shrunk upwind; houses in another region (across water) or on the
other side of a closed wall are out of reach. The nearest by that distance burn. What `burns` falls; the rest by
`others`.

**Why.** It needs what is built and how close, and nothing of who lives there. Ported (`events.downwind`).

**Cost.** One sort, once per fire.

### The times and arrivals

**What.** How many households come.

**How.** For now this is steering, kept in one file (`common/arrivals.py`). The condition `arrivals` is a
logistic curve (`Growth`: `first`, a drawn `most`, `middle`, `width`). Each finished great work adds what it
draws (`Draws`: households, per year, from the year it was finished). Each turn `Arrivals` brings as many as are
missing: `round(curve + drawn) − households`. A plague shifts the curve down and lets it recover over decades.

**Why.** The town's size should follow from what it lives on. That is phase 7 of the plan; until then a context
says it by a curve, as the old generator did, and the code says plainly that it is steering.

---

## 9. Packs

### How the parts fit

```python
scenario = Scenario(
    name="River town",
    site=river.green_valley(),                    # a Site: the land
    size=MapSize(width=1500, height=1100, cell=5),
    context=medieval_europe.context,              # a Context: the times
    peoples=(northwest_europe.culture,),          # a function Site -> Culture, not the culture itself
    first=1000, last=1750, turn=5,
)
```

(`packs/scenarios/rivertown.py`). A module of a scenario has one object named `scenario`.

- **A site** is a module in `packs/sites/` with functions that make a `Site`.
- **A culture** is a function handed the site, returning a `Culture`. What fits only some lands stands under
  `if site.has(FLOW):`. That is the old `[on.river]`.
- **A tradition** is a function several cultures call, such as `waterside.crafts(...)` for merchants, fishers
  and shipwrights. The culture gives titles, words and numbers by keyword.
- **A context** is a `Context` object in `packs/contexts/`.
- **Changes on top** name the thing itself: `c.change(northwest_europe.TIMBER, lasts=(60, 140))` in a culture,
  or `changed(medieval_europe.context, medieval_europe.TRADE, ...)` for any other whole. Nothing is replaced
  silently: `Culture.add` refuses a name that is there (row 365).

Only one people per town so far (`Scenario.peoples` must have one). Several peoples are phase 6.

### The pattern pack

`tests/author/hamlet.py` is a whole culture, context and scenario in 150 lines, with every number a guess. Copy
it. In short:

```python
from packs.sites import river
from townkit.author import (Arrivals, BuildHouse, Context, Culture, Dated, Era, FindHeart, FrontHouse, Growth,
                            Households, MapSize, Material, Route, Scenario, Site, Strips, TakePlot, Wayfarers,
                            WearRoad, guess)

TIMBER = Material(name="timber", lasts=guess((45, 130)), left=guess((10, 60)))
STRIPS = Strips(width=guess((7, 12)), depth=guess((28, 44)))
HOME = TakePlot(
    form=STRIPS,
    house=BuildHouse(form=FrontHouse(), materials=(TIMBER,), because="Built again on the same plot"),
    needs={
        "near.heart": guess(3.2),
        "walk.heart": guess(-10.0),
        "steepness": guess(-9.0),
        "flood": guess(-1.1),
    },
    because="Room for one more house",
)

def culture(site: Site) -> Culture:
    c = Culture(name="ford_people", materials=(TIMBER,), worn="Worn out and pulled down")
    c.add(Wayfarers(name="travellers", title="travellers", nearby=("Ashby", "Birling", "Corran"),
                    way=WearRoad(because="The easiest way from {one} to {other}"),
                    halt=FindHeart(because="Travellers rest here, near the ford")))
    c.add(Households(name="household", title="household", home=HOME))
    return c

context = Context(
    name="quiet_times",
    conditions=(Dated(name="trade", meaning="how much passes, next to the first year",
                      eras=(Era(title="Trade picks up", start=1040, full=1090, to=guess(2.0)),)),
                Growth(most=guess((40, 40)), middle=guess(1030), width=guess(8))),
    routes=(Route(name="the coast road", side="west", weight=guess(2.0), condition="trade"),),
    shocks=(Arrivals(title="people looking for a living", because="They came to find a living"),),
)

scenario = Scenario(name="Hamlet", site=river.green_valley(), size=MapSize(width=1100, height=800, cell=5),
                    context=context, peoples=(culture,), first=1000, last=1100, turn=5)
```

The full packs are larger: `packs/cultures/northwest_europe.py` (some 800 lines: crafts, the commune, the
parish, the ruler with its great works and wall, the merchants by the sea) and `packs/cultures/maghreb/` (some
1100 lines). The Maghreb pack was written twice from one brief, by an author who saw only the tools and one who
knew the code, to test the format; the second is kept.

### What a pack may import

A culture, tradition, context or scenario imports `townkit.author` and other packs. A site may also import
numpy, shapely and dataclasses. A capability more than one pack reads and none owns lives in `packs/lands.py`.
`tests/kernel/test_structure.py` holds this, and so does `check` (`author/imports.py`).

### Writing logic in a pack

A pack describes with `townkit.author`. What only one people does is a class in its own pack, written with
`townkit.author.making` and nothing else of `townkit` (not numpy, not shapely). `making` gives the base classes
(`Project`, `Cause`, `Condition`, `Field`, `View`), what they are handed (`Case`, `Chosen`, `Eyes`, `Lack`,
`Options`, `Places`, `Transaction`), the kinds (`Plot`, `Road`, `Building`), and a few helpers.

The first is the dead end of the Maghreb (`packs/cultures/maghreb/dead_ends.py`): a `DeadEnd(CutLane)` that lays
lanes ending blind, owned by the households on them, and a field `privacy` (how far down a dead end a place
lies). It writes only how its lane differs, through hooks of `CutLane` that say in their docstrings that a
subclass may write them. It is tried in `tests/packs/dead_end_town.py`.

### The author tools

| Command | What it does | Code |
| --- | --- | --- |
| `check` | Reads the files (syntax, imports), runs the packs gathering every refusal with its line, then holds the parts against each other: needs the site cannot answer, routes with no way in, coarse lands of three seeds. All mistakes at once | `author/check.py`, `fit.py` |
| `describe` | The vocabulary, printed from the classes themselves: every class, its numbers with units and meanings, the fields, the capabilities, the packs. `--guesses` lists a scenario's guesses | `author/describe.py`, `guesses.py` |
| `try` | Grows a few seeds; tells who came, what each want did, what came to nothing and why, which measure decided how often, which sentences were never given, the town rules, and what cost time. Facts, no marks | `author/trial.py` |
| `look` | A PNG of the town, or of a field, with metres on the edges. `--close` shows plot ids | `author/look.py`, `picture.py` |
| `explain` | Why a thing stands here: its life, the want, and the choice beside the next best and the average | `author/explain.py` |
| `grow` | The saved file, and viewer pages in `web/grown/` | `author/grown.py`, `saving.py` |

`try`, `look`, `explain` and `--as tanner` (where a craft would live, if all newcomers had it) all run `check`
first. Exit codes: 0 well, 1 something wrong with the scenario or a seed, 2 a bad request.

---

## 10. What comes out

### The saved file

A town is saved as a JSON array, one row to a line (`kernel/export.py`, `author/saving.py`):

1. **`meta`**, the first row: `version`, `seed`, size, `start`, `end`, `step`, and `log` (the told acts, each
   with year, id, title, note, and which part it came from). `saving.meta_of` adds the town's name, the heart,
   places outside, eras of the context, rock layers, currents, the country, trades and street widths, and the
   closing question.
2. **Rows the kernel knows nothing of**: the land (`ground/land_rows.py`: grid, contours, river), the
   countryside, maps of fields drawn now and then (`common/charts.py`), the sea bed.
3. **A row per record**, of every kind, standing or not:

```json
{"id":67,"kind":"plot","start":1000,"maker":"household","cause":"Nearness on foot to the middle of the town: 58 of 100, average 1.9","road":13,"g":[834.8,608.4,...],"by":"actor","decided":["near.heart",0.582,0.0193]}
```

The keys come from the classes: each `Saved` attribute, under its key (`by` the name is `maker`, `geom` is `g`).
Shapes are rounded to the kind's `detail`. Reasons are written as sentences, and `decided` keeps the numbers.
`kernel/schema.py` makes the JSON schema from the same classes, so it cannot fall behind. `VERSION` goes up only
when an old reader would go wrong.

People are not in the file yet. Traffic counts are written onto streets every 50 years while the town grows
(`walking.count_traffic`), since nobody could work them out later.

### The viewer

The saved file is the boundary between the generators. The viewers in `web/` (`index.html` for the plan,
`3d.html` in three dimensions) read it and know nothing of either generator. `townkit grow` writes to
`web/grown/`, with copies of both pages that list the towns there; git leaves that folder out.
`tests/rules.py` reads the same file, so it judges both generators alike.

---

## 11. Testing and tools

Tests run by hand, never on GitHub.

| What | Command | What it holds |
| --- | --- | --- |
| The quick set | `pytest` | Small tests of each part (`tests/kernel`, `ground`, `model`, `common`, `author`, `packs`), the structure, and the kept towns. Some two minutes |
| The full set | `pytest --full` | Also whole towns of every scenario, and the river valleys of all seeds |
| Layout, faults, types | `ruff format && ruff check && pyright` | Clean, for `townkit/`, `packs/` and their tests |
| Town rules | `python tests/rules.py file.json`, and inside `try` | Plots apart, dry ground, gates in walls, a way out for every house, dates and makers, links. Read from saved files only |
| Kept towns | `python tools/compare.py --new` | Three small river towns to 1200 in `tests/packs/grown/`. `tests/packs/test_grown_as_saved.py` fails while they differ. `--write` saves them once the change is explained |
| Sense | `python tests/sense.py medina 1-8 --new` | Do actors stand where their needs say, better than chance? Each placed thing against the free places of its day |
| A batch | `python tools/report.py rivertown 1-8 --new` | Maps, timelines and chains of eight towns on one page, in `planning/reports/now/` |

Some habits that matter:

- **Small tests first.** `tests/model/small_world.py` and `tests/common/hand_made_world.py` show how to make a
  world by hand. A project can be tested alone, on a world with no town, in milliseconds.
- **`describe` has a word limit** (`tests/author/test_describe.py`): the vocabulary must stay readable in one
  go. Numbers no pack sets go on one line (`seldom_set`). A new word means room must be found.
- **After changing the generator, look at the maps**, not only at whether it ran. Then run `compare.py --new`.
  If the kept towns changed on purpose, say why and save them in the same commit.
- **A town that cannot grow is a failure**, not a skip (row 333).
- **No number is tuned for a story or a rate.** Sense is tested against chance; story goes in a report a person
  reads (row 185). A pack may state targets of the town's form, from research, which tools report on and nobody
  tunes by machine (row 398). They are decided, and not built yet.

---

## 12. How to change it

### Add a field

Where it goes depends on who owns it: one every town has goes in `common/fields.py` and `fields_of_every_town`;
one only a land has goes in the site, listed by `own_fields`; one a culture weighs goes in its pack, as
`Privacy` in `packs/cultures/maghreb/dead_ends.py`. This example reads a map with numpy, so it fits a site or
`common/`. A culture's field may not import numpy, and uses the helpers of `townkit.author.making` instead.

```python
class Shade(Field):
    name: str = "shade"
    meaning: str = "how much shade there is: 1 in deep wood, 0 in the open"
    low: str = "Sun"
    high: str = "Shade"
    measures: str = "Shade"
    unit: ClassVar[Unit] = PER_HUNDRED

    deep: float = param(guess(1.0), "share", "wood as thick as this gives full shade", least=0.1)

    def at(self, sight: Sight, places: Places) -> Numbers:
        ground = sight.ground
        return np.clip(ground.wood[ground.cells_at(places.middles)] / self.deep, 0, 1)
```

Then list it (in a culture: `Culture(..., fields=(Shade(),))`) and weigh it in `needs`. If it reads a view,
name it in `reads`. If it must see what was built a moment ago, set `live = True`, but that costs a read after
every act. If it needs a feature, return the capability from `requires`.

### Add a project or a cause

1. Write the project: `options` (a table, with `Places` if it is a choice between places), `years`, and
   `carry_out` (ask whether the ground is still free; `tx.give_up` if not). Build on an existing one where you
   can (`CutLane`, `LaysWay`, `LongProject`).
2. Write the cause if none fits: a `Condition` with `size` and `__str__`, or a `Cause` with `look` if it is about
   members.
3. Give an actor an `Aim` with the project, the cause and a patience.
4. Test the project alone on a small world, then `try` and `look`.

If it may take longer than a turn, build on `LongProject` with a `Step`, and let each step leave the town whole.
If it is for every town, put it in `common/` and export it from `author/__init__.py`.

### Add a craft

In the culture: a `Craft` with a name, title, `share`, a `TakePlot` with its own `needs` (and `only_where` for
what it cannot do without), and any `emits`. Put it in `Households(crafts=...)`. If it needs a work yard, give
its `BuildHouse` a `WorkYard`. Check with `try --as <craft>` where such households would live.

### Add a process to a site

Write a `Process[Ground]` in the site's module: `begin` for its state, `step` returning effects (a
`ground.sink(...)` or `raise_(...)`, or a `Harm`). Use `happens(rng, clock, each_year)` for a rate. Give it a
`Telling` if the log should tell it. Add it to the site's `processes`. Nature never sees what is built: what
falls is decided by `common/consequences.py`. Remember that each move of the ground works out the cost of going
anew, so a process should not move it often.

### Add a shock to a context

Use what is there if you can: `Depopulation` for a plague or hard times, a `Dated` condition for something that
rises and falls (an army, cannon). A new one builds on `Shock`, declares the conditions it reads or shifts, and
gives `Newcomers`, a `Toll` or a `Shift`. A shock changes people and conditions, never a thing. If something
should be built or torn down, that is an actor of the culture responding to a condition.

### Add a site or a culture

**A site:** copy the shape of `packs/sites/river.py`. Give `make_ground`, `start`, `climate`, `provides` and
features. Then put an existing culture on it, as `tests/packs/oasis_town.py` does, and see what breaks. The
oasis taught that the contract's gaps lie at its edges (section 13).

**A culture:** research first, in `ideas/research/`, and mark guesses as guesses. Start from
`tests/author/hamlet.py`. Run `check` until it is clean, then `try`, `look` and `explain`. Write a log of what
was clear and what was not (row 391).

### Change a number

Find it with `describe` or `describe --guesses`. Set it in the pack where it is used, not in `townkit/`. Mark
it: `guess(...)` if it has no source, `source(value, "ideas/research/note.md, section")` if it has one. Then
run `compare.py --new` and look at the maps. Do not change a number to get more or fewer of some event (row
335).

---

## 13. Where it is weak

An honest list, from the review of phases 4 to 5b (`planning/reviews/phases-4-5/README.md`) and
[`docs/redesign/1-foundation.md`, section
1.9](redesign/1-foundation.md#19-what-the-oasis-taught-the-site-contract).

**Speed.** A river town takes 20 to 30 s, a medina 41 to 75 s, a harbour medina 54 to 107 s. Three speed passes
that changed no town gained little; no one place costs much. The most goes to looking round, to lanes and dead
ends that plan the lane they would cut to see whether it is wanted, and to the walks to each centre kind. There
is no limit on time (row 394); clear code comes first.

**Size of the town is steered.** Arrivals follow a curve of the context (`common/arrivals.py`). Great works and
most events have dates given by the pack. Causes in place of these are phase 7.

**River towns have fewer lanes than the old ones**, and grow long arms along the roads; the market comes late
and does not pull the town together; a wall leaves ground inside empty while houses string out beyond the
gates (why is not known). They stand as they are (row 397). Behaviours found in the research are not built:
building in the market place, plots near it split as they rise in worth, streets laid out by a lord.

**One people per town.** Several peoples, and one after another, are phase 6.

**Gaps in the site contract**, found by the oasis:

- `describe` lists only the fields of every town, not a site's own. A pack may not import `collections.abc`.
- What a site keeps watered is not land people own. The saved file and the viewer show no channel or garden.
- The ground rises by one level over an area, not by a map of heights. Each move of the ground works out the cost
  of going anew, so a process may not move it often. Nothing chokes or digs a channel.
- Common code takes every flow to be a barrier (the stronghold keeps to the heart's side of every flow, even a
  dry channel). A capability or property should say which flows are barriers.
- No culture weighs what only the oasis has (`upstream`, `garden`).

**Smaller things.** The plot form is handed again to each `TakePlot` and compound. Fewer homes on dead ends than
in the old medinas (36 to 46 %, against 67 to 72 %). `try` lists every project's `because` as never given,
though it is the fallback. People are not saved in the file.

---

## 14. The old generator

`rivertown/` is the first generator: one `Town` class, driven by TOML scenarios in `scenarios/`, run with
`python generate.py 3`. Its 17 chosen towns are in `web/`, listed in `tools/viewer-towns.toml`. Its guide is
[how-the-old-generator-works.md](how-the-old-generator-works.md).

**Why it is kept.** It is the measure. The new generator ports its algorithms (the land, the tracks, the plot
forms, the lane cut, the line of a wall, the fire) and must grow its scenarios at least as well. It is not
changed meanwhile, and goes in phase 9 with `scenarios/`, `generate.py` and `docs/scenario-format.md`.

**How the two are compared:**

- `tests/packs/test_river_as_before.py` and `test_harbour_as_before.py` hold the river valleys and the coasts to
  the old ones, bit for bit. They are the only new tests that may import `rivertown`, and go with it.
- `tools/report.py <scenario> 1-8 --new` writes a batch page beside the old one in `planning/reports/now/`, to be
  laid side by side. `--quiet` grows the old towns without events.
- `tests/rules.py` reads saved files only, so it judges both alike. `tests/sense.py` tests actors against chance
  in either (`--new`).
- `tools/compare.py` regrows the old viewer towns; `--new` the new kept towns.

At the end of phase 5, over seeds 1 to 8 of the four scenarios, the new towns were alike in kind to the old ones
with events: a little smaller (median households 352 against 428 in the river town), with shorter streets
(fewer lanes), the same events in about as many towns, and no fault found by the town rules in any.
