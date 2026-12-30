# 1. The foundation

What any of the three directions stands on. It holds no rule about towns. It holds state, time, chance, questions and changes, and it says how parts are put together.

The code here is a sketch in Python, to show shapes, not to be copied.

```mermaid
flowchart TD
    subgraph Packs
        S[Site pack]
        C[Culture pack]
        X[Context pack]
    end
    subgraph Kernel
        W[World<br/>ground, things, people]
        V[Views<br/>walking distance, land value, unions]
        Q[Ask<br/>fields, near, standing]
        TX[Change<br/>one transaction for each act]
        H[History<br/>every change, who and why]
        CL[Clock and chance]
        LD[Loader<br/>composes packs, checks contracts]
    end
    S & C & X -->|ask| Q
    S & C & X -->|change| TX
    Q --> W & V
    TX --> W
    TX --> H
    W -.->|invalidates| V
    LD --> S & C & X
    H --> OUT[(the saved file)]
```

The one rule: **a pack reads the world only through `ask`, and changes it only through a transaction.** Today's "parts talk through the town" becomes something a test can hold.

## 1.1 The world

Three things, kept apart.

**Ground.** The slow maps, as today: elevation, slope, water, wetness, rock, the cost of crossing. Made by the site. It also holds *features* (1.6). The code is `townkit/ground/ground.py` and `features.py`.

- **The site gives some maps, and the rest follow from them**: slope, distance to water, regions, cost and haul.
- **Regions** are the connected pieces of ground. "The same side of the river" is "the same region", on any site.
- **A ground never changes.** `ground.sink(area, depth=...)` and `ground.raise_(area, to=..., wet=...)` give a change: the ground before, another ground after, and the shapes of what was lost and gained. Only an act puts the new one in the world. So no map can be old, and undoing an act puts back the very same ground.
- **The kernel knows only that there is a ground.** Whoever needs its maps asks with the class: `ask.ground(Ground).slope`.

**Things.** Everything that stands: roads, plots, buildings, compounds, walls, gates, quays, remains. Each kind is a class with typed attributes, not a dict.

```python
@record('plot')
class Plot:
    id: int; start: int; end: int | None
    by: Source; cause: Reason; replaces: list[int]          # an actor, a process of nature, or the times
    geom: Polygon; was: list[Outline]
    road: int; frame: Frame; form: str                      # who lives here is written on the household
```

The base class is the kernel's. The kinds, such as this one, are in `townkit/common/`, for the kernel has no word for anything in a town. Records are plain dataclasses, and one is whole when it is made: id, year, source and cause (review R1.a; the code is `townkit/kernel/records.py`).

What is saved and what is only worked with are told apart **in the class**, not by a list in the exporter. From the same classes come the saved file, its version, and the types the viewer reads. A field that is added is saved, or is marked as working data; it cannot be dropped by mistake. An id of another record is marked too, as a `Link`.

The saved file is written by `townkit/kernel/export.py`, and `schema.py` makes its JSON schema from the classes. What the kernel does not know, such as the land and the places outside, is given by whoever saves: `townkit/author/saving.py`. The rows of the land are general (`townkit/ground/land_rows.py`). Those of the country round the town, its trees and fields, need the town too (`townkit/common/countryside.py`). Most of this is worked out when a town is saved. The counts of traffic cannot be, so they are written down as the town grows, by what is given to `Run` as `noted`.

**People.** Households and the bodies they form (a parish, a commune, a ruler's house). Today a household is three keys on a plot (`means`, `trade`, `empty`). As a thing of its own it can move, be without a home, belong to a people and to a quarter, and leave. The kernel has only `Group`, people who act as one; a household is a subclass outside it. It is written on the household where it lives, and nowhere else (`townkit/common/households.py`).

## 1.2 Change

Nothing writes to the world directly. An act opens a transaction, makes its changes, and commits or gives up.

```python
with world.act(by=ruler, why=Reason('wall.raised')) as tx:
    wall = tx.add(Wall, title='Town wall', material='stone', geom=line)      # tx supplies id, year, source and cause
    for plot in in_the_way:
        tx.end(plot, Reason('plot.in_the_way'))                              # without a reason: that of the act
    if len(gates) < 2:
        tx.give_up('fewer than two gates')                                   # nothing happened
    tx.tell(Reason('wall.title'), Reason('wall.note', {'gates': len(gates)}))
if not tx.done:
    ...                                                                      # the next option; tx.given_up says why
```

The code is `townkit/kernel/change.py`. Its form was agreed at review R1.b (`planning/reviews/r1b-change/`).

- **Changes are made at once**, so the code inside an act sees its own work. They are undone if the act gives up, or fails with an error.
- **The ground moves in an act too**: `change = tx.move_ground(ground.sink(area, depth=1.6))`. What stood on `change.lost` is ended by code outside the kernel, in the same act.
- **The other changes** are `tx.replace([lane], Road, ...)`, `tx.reshape(plot, outline)` for outlines only, and `tx.change(plot).road = lane.id` for any other attribute.
- **One act is one decision of one mover**: what must be done whole or not at all. There is no act inside an act.

What this buys:

- **"Before it changes anything" is no longer a promise.** A project may find out halfway that it cannot be done. Today every verb must check first, by convention.
- **The history is the list of acts.** Each has a year, a source, a reason, and the ids of what it added, ended, reshaped and changed. Working data leaves no trace, and neither does an act that gave up. The records are what the acts left. The town's log is the acts that are marked as worth telling. "Why is this house here" is one lookup.
- **Checks can run after every act**, in a debug run: `World(ground, clock, seed, checks=[no_plot_in_water])`. A check is a function of `ask` and the act. If it finds a fault, the act is refused by the name of the check, and undone. Today such rules run only in the tests, on finished towns.
- **A run can be stopped, saved and looked at** in any year, because the state is in one place.

## 1.3 Views

Whatever is worked out from the world is a **view**: walking distance, distance to the nearest street, land value, the union of all streets, the homes as an array. A view says what it depends on: kinds of record or of people, other views, and the year. A change to those things makes it old, and it is worked out again when next asked for.

```python
@view(depends=(Plot,))
def homes(ask: Ask) -> Numbers: ...                 # the middle of each plot that people live on

ask.view(homes)
```

The code is `townkit/kernel/views.py`.

- **A view is handed an `ask` that refuses what it did not declare**, so nothing it reads can be forgotten. A circle of views is refused in the same way.
- **Inside an act a view sees the work done so far**, and is worked out again only if something it reads has changed since. When the act ends, done or undone, every view of a kind it touched is old.
- **The year** makes a view old if it reads the year, or if an end that was set beforehand has come.
- **An answer is shared**, so it must be something that cannot be changed. Its arrays are locked.
- **The ground** is read by a view that says so: `@view(depends=(Road,), ground=True)`. It is old when the ground moves.

**Overlays are held for a turn** (row 377). When nature and the times have done their part, and before anybody chooses, the turn takes an *outlook*: whatever the fields of places read is worked out then and held. So all who choose in a turn see the same, whoever asks first. A field that is `live`, such as who lives next door or how crowded it is, sees what stands now. This is not in the kernel: the answer of a view cannot be changed, so it is enough to keep it. The code is `townkit/model/outlook.py`.

The kernel helps in one way. A view can say that it is an overlay, as the cost of walking and the traffic do, and then `ask.view` refuses it: who wants it asks the outlook. So nobody works it out again in the middle of a turn by mistake. Walking (`townkit/common/walking.py`) does not depend on plots.

There is no `stale` flag, no `find_centres()` to remember, no `survey(); traffic()` in five places. A spatial index is a view too: `ask.near(Plot, shape, 75)` in place of a loop over every plot. That loop is a quarter of the running time today.

## 1.4 Chance

A stream belongs to an owner and a purpose: `world.rng(plot, 'material')`, `world.rng('flood', 'date')`. It is made from the seed and those names. The code is `townkit/kernel/chance.py`.

Then every house draws for itself. One more slot on a street changes that street, and whatever responds to it, but no draw elsewhere. Two versions of the generator can be compared house by house, which today is not possible: one extra draw moves every draw after it.

- **A thing is named by how it was born**: its kind, its year and its place. Its id will not do, for an id counts all that was made before. A group has no place, and is named by its class, its year and its own name.
- **A stream goes on where it was left** when it is asked for again. So a chance that is taken every turn is a new one every turn. An act that is given up does not give its draws back.
- **What does not exist yet has no stream.** What is drawn before a plot is made is drawn from the street it will lie on.

## 1.5 Time

A clock with a first and a last date and a step. Whatever recurs says so in years: `if clock.every(50):`, not `if since % 50 == 0`. The step can then be 5 or 10 or 1, and the loader refuses nothing because the code assumes nothing.

The code is `townkit/kernel/clock.py`. `world.clock` is how the time stands in this turn, and cannot be changed by whoever is handed it. Only `world.advance()` goes on to the next turn. A date is a whole number, and the clock knows how many make a year: `clock.dates(2.5)` is how many dates it takes until two and a half years are over.

Settings and layers stay as they are: a named number, changed by dated layers, asked for at the present. They are the right way for history to reach a town. They are called **conditions** below, to keep them apart from a pack's own parameters. `world.set_conditions(...)` says how the times are from now on, once a turn, and `ask.condition('trade')` reads one.

## 1.6 Contracts between parts

Today four things do the same job in four ways: a site `offers` river or sea, a field or verb is `only=` for one of them, a record has `roles`, and a mechanism is "on". All four say: *this is here, and that needs it*.

One idea replaces them: a **capability**. A part says what it provides and what it requires. They are matched before a town is grown, and a scenario that lacks something is refused by name, as today.

```python
FLOW = Capability('feature.flow', 'water that runs one way')       # declared once, and imported by whoever needs it

river = Contract("the site 'river'", provides=[FLOW, CROSSING])
if river.has(FLOW): ...                                            # a form for the land, in a pack
check_contracts([river, culture, *fields])                         # all that is missing is told at once
```

The code is `townkit/kernel/capabilities.py`. The capabilities of a town are declared outside the kernel.

| Capability | Provided by | Required by |
| --- | --- | --- |
| `feature.crossing` | A river site (its ford); any site with a stream | The project `bridge` |
| `feature.flow` (water that runs one way) | A river, a channel | The field `flow.below` |
| `feature.shore`, `way.water` (one can come by boat) | A coast | Quays, the field `landing`, sea trade |
| `feature.channel` (in `packs/lands.py`) | An oasis | The fields `upstream` and `garden` |
| `centre.trade` and the like, one for each kind of centre | Whatever can make one, such as a market | Shops, the field `near.trade` |
| `condition.trade.volume` | A context | Traffic |

- **What every site has is no capability**: height, slope, wet, cost, rock. Code may ask for it without a word. The climate is one of these: `if site.climate == 'dry'`.
- **Provided means that one of the parts has it, or could make it.** A site has its river from the start. A market comes and goes. So `centre.trade` is provided by the project that founds a market, and the check says that there could be one. Whether one stands now is a question for `ask`, and whoever needs it must cope with none.
- **A capability is a constant, not a text.** A misspelt one is found by the type checker, and refused at the import with the nearest match. A name in quotes is refused too, so `has` never says a silent no. One that is declared, but that no part here provides, is refused with other words.
- **Several parts may provide the same**, and a site may have two rivers. A capability says that there is one, not which or how many.

**Features** are the important new part. Today the bridge reads `L.ford`, `L.ford_n` and `L.ford_w`, so it works on a river and nowhere else. If the ground instead holds a list of crossings, each with a place, a width and a wait, then a bridge can be built at any of them, on any site that has one, and a second bridge is no special case. The oasis brings channels and outlets in the same way, and tanners ask for "the tail of running water", which a river and a channel both have. (They do so by two fields of every town: `water`, which reads open water and every flow, and `flow.below`. See 1.9.)

```python
for crossing in ground.features_of(Crossing): ...                  # none, one or several
ground.metres_below(centre, places)                                # along the nearest flow of each place
ground.shoreline(shore)
```

- **A feature is a small typed class, and says which capabilities it provides.** A site may have a class of its own, such as a `Channel` that builds on `Flow`. The ground holds it without knowing it.
- **Each says what becomes of it when the ground moves.** A ford grows as wide as the water, or is gone. A shore names only its sea, and its line is found from the water there is.
- **What people build at a feature is a record, and does not change the feature.** A crossing has a bridge if a bridge stands in its area.

A site is then: the ground, its features, its ways in, and what nature does there. The base class lists all of it. That is the contract which the review found missing. The code is `townkit/ground/site.py`.

```python
river.has(FLOW)                                                    # a Site: the same for every seed, known before there is a ground
land = river.make(seed=3, size=MapSize(width=1500, height=1100, cell=5))
land.ground, land.start, land.ways_in                              # a Land: what it made for this seed
```

- **A site says what it provides, and `make` holds the ground to it**, both ways. What is promised must be there, and what is there must be said.
- **A site says where people can come in, and by what: land or water.** Who comes, from which place and how many, is for the context, and what the places are called for the culture.
- **It gives one place to start**, which is what draws people: a crossing, a landing, an outlet. Where near it the first centre comes is for the model.
- **A site draws before there is a world**, from the seed and a purpose: `self.rng(seed, 'hills')`.
- **It lists the fields that only its kind of land has** (`own_fields`), such as how near a landing is, and **what nature does there** (`processes`).
- **A site is put together from parts**, such as the river, the hills, the rock and the ford. Each is a class of parameters with the one thing it makes. The pattern is `packs/sites/river.py`.

## 1.7 Words and numbers

**No sentence in code.** An act gives a *reason*: a key and some facts, `Reason('plot.busy_street')`, `Reason('lost.to_sea', {'lost': '12 houses and the quay'})`. The pack that owns the key owns the sentence. A town in another language, or with other words for the same act, is a change of data only.

The sentences of all packs are put together in one `Sentences` (`townkit/kernel/reasons.py`). A sentence that another pack has given is refused, unless the pack says that it changes it. The defaults that come with `townkit` are kept apart: a pack's own sentence goes before a default without a word about it. A sentence holds facts by name, `'It has {gates} gates'`. A fact that is missing is refused by name, and a fact that is not used is allowed.

**No number without a name.** Whatever reads a number declares it, with a default, a unit, a line of explanation, and whether it is a guess:

```python
class Slots(Parameters):
    rest: float = param(guess(40), 'years', 'how long a place that could not be built on is left alone', least=0)

Slots(rest=source(25, 'ideas/a-note.md, leases'))        # a pack sets it, and says where it is from
```

In code `slots.rest` is a plain number. One that may be left open has the type `float | None`, and its line says what happens then. A parameter always belongs to a class, such as a project, and never stands alone in a module: a pack could not set that for one people and not for another. The code is `townkit/kernel/params.py`. `parameters_of` lists all that a class has, with unit, meaning, and whether each number is a guess or has a source. The guide to the format is generated from these, so it cannot fall behind. This is what `mechanisms.py` does today for settings, widened to every number.

## 1.8 What the foundation mends

Against the flaws in the review:

| Flaw | Mended by |
| --- | --- |
| 1. The town as a blackboard | `ask` and transactions |
| 2. Records as dicts | Typed records |
| 3. Staleness by hand | Views |
| 4. No contract for a site | Capabilities and features |
| 6. A verb's promise | Transactions |
| 9. The step of five years | The clock |
| 10, 11. Numbers and texts in code | Parameters and reasons |
| 12. Shared random stream | Streams by owner |
| 13. Checks by hand | Typed tables for the data, from which the checks follow |
| 15, 16. No version, few checks | One schema; checks after acts |
| 19. Tests are whole towns | Views, projects and loaders can each be tested alone |

Left over are the flaws of the **model**: steered growth, one heart, one people, and one slot for events in a turn. Those are what the three directions differ on.

## 1.9 What the oasis taught the site contract

Phase 5b put a site that nobody had foreseen under a culture written for a river: the oasis (`packs/sites/oasis.py`), and the Maghreb pack on it (`tests/packs/oasis_town.py`). Nothing in `townkit/kernel`, `townkit/ground` or `townkit/model` had to change. What the contract lacked was smaller, and lay round the edges: in what a pack may import, in what the common code took a word to mean, and in what nobody sees.

**Mended:**

- **A field of every town took "water" to mean the open water of the map** (4). The ground has one map of water, and a channel 1 m wide is not on it: a `Flow` "may be too narrow for the map of water". So the tanners and dyers of the Maghreb, who want `water`, found no home on the oasis, and a site could not give its own `water`, for two fields of one name are refused. Now the field `water` (`townkit/common/fields.py`) reads open water and the line of every flow on the map, whichever is nearer. On a river the line lies in the open water, so river towns are the same; on the oasis a channel is water. With `flow.below`, which measures along the nearest flow, tanners go down the channels from the heart as they go down a river. The ground still means open water by `distance_to_water`: a bank, a flood, where a stronghold or a lane may go. The lesson: a word that the common code reads must mean what a culture means by it, not what one map holds. The oasis's own `water.drawn` was taken out.
- **A site's feature needed `dataclasses`** (1), which a pack could not import. Now a site may.
- **A capability that one site owns had no home a culture could import** (3), for a culture may not import a site. Such capabilities stand in `packs/lands.py` (`CHANNEL`).
- **`GroundChange` was not in `townkit.author`** (10), and a process that changes a feature builds one. It is exported.
- **Nothing brought travellers to the start on a plain** (2). On a river the ford does. `WearRoad.by_the_draw` lets a culture say that every way goes by what draws people, as caravans go by water. It is the culture's word, not the site's, so the site does not steer the travellers.

**Still lacking** (each is in the handovers of 5b.1 to 5b.5 in `planning/build-log/phase-5.md`, numbered as there):

- `describe` lists only the fields of every town, not a site's own (5). A pack may not import `collections.abc` (6).
- What a site keeps watered is not land that people own or use (7). The saved file and the viewer show no channel or garden (8). Dead gardens leave no record (9).
- The ground rises by one level over an area, not by a map of heights (11), and every move works out the costs of going anew, so a process may not move the ground often (12). Nothing chokes or digs a channel (13).
- **The common code also takes a flow to be a barrier** (14). The stronghold keeps to the heart's side of every flow, "also where it runs dry", so on the oasis a kasbah may only stand between two channels, and it keeps its distance from open water only, not from a channel. A river is both water and a barrier; a channel is water and not a barrier. A capability or a property of the feature should say which. Not mended: no rule broke, and a kasbah was built in six towns of eight.
- **Nobody weighs what only the oasis has** (15). The Maghreb pack knows no `upstream` and no `garden`. Its households build over the gardens at the outlet, and do not notice when the water weakens. A culture that lives by an oasis is phase 8's.

