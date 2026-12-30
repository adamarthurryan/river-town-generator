# 3. Direction B: actors and projects

**One model for what people do: somebody wants something, weighs the options, and acts. Nature and the times are not actors: they are what people respond to.**

## The idea

Every record already says who made it and why. The makers in today's files are `household`, `households together`, `ruler`, `the parish`, `travellers`, `accident`, `the sea`, `time`. B takes that literally for the people among them. Those are the **actors**, and what a town becomes is what they do.

```
actor  →  want  →  options  →  choice  →  act  →  records, with the reason
```

| Word | Meaning | Today |
| --- | --- | --- |
| **Actor** | People who can change the town: all households of a people as one, a body of people (parish, commune, ruler), travellers. A craft is no actor, but something a household has | `maker`, a text on the record |
| **Want** | What an actor is short of, with how badly: a home, a place to pray, frontage, safety, a way out | Split over the growth goal, `short()`, `when.serves`, and the `when` of events |
| **Project** | One way to answer a want. Code: it lists the options, and carries one out | Split over `settle`, `found`, `lane`, `nook`, `way`, and the verbs |
| **Option** | One place and form the project could take, with its score and what it costs | The free places; the candidate sites |
| **Means** | What an actor can pay, or force | `means` of a household; a ruler takes "without paying" |
| **Reason** | Why this option won. It goes on the record | `cause`, picked by an `if` chain |

A culture is then a list of **who there is, what they want, and how they go about it**. The first two are data. The third is a project, which is code, and which any pack may bring.

## Three kinds of mover, not one

A first draft of this note made nature and the outside world actors too, so that one loop could run everything. The user pushed back (Dec 28, 2026), and rightly. An actor has wants and means, and chooses among options. The sea has none of these, and neither has the plague. Making them fit bought only a tidy loop, and that tidiness comes from the foundation anyway: every change goes through a transaction and carries who or what made it and why. It does not need them to share a class.

Kept apart, each can have what is its own:

| | **Actors** (people) | **Processes** (nature) | **The times** (context) |
| --- | --- | --- | --- |
| Owned by | A culture | A site | A context |
| Has | Wants, means, things it holds, a people it belongs to | A state of its own that moves on every turn (silt, shelter, the flow of a spring), and rates | Conditions: named numbers over the years (trade, threat, people looking for a living). Routes. Shocks |
| Has not | | Wants, options, means. Nature has no knowledge of the town | Wants, options, any knowledge of places |
| Decides | By weighing options | Nothing. It follows from its state, and chance | Nothing. Its dates are history's |
| May see | The world, through `ask` | Nature: **the ground only**. Fire and wear: **the fabric**, which is what stands, of what, how old, and since when nobody keeps it up | **One measure of the town**: how many live there. No places |
| Changes | Things, through projects | The ground, or what stands by a force over the land. Code in `common/` works out what that ends | Conditions; and by a shock, people: some die, some arrive. Never a thing |
| Can be refused | Yes: no room, no money | No | No |
| When | When the town calls for it | By chance, at its own rate | As the context says |

Two gains come from the split that the single abstraction did not give:

- **"Nature does not know the town" becomes a fact of the code.** A process is handed the ground and nothing else. The ground cannot be changed: a process gives back the change it would make, and an act carries it out. It cannot pick the shore with the most houses, because it cannot see houses. Today that rule is kept by care (`Harbour.weak_shore`), and as an actor it would have been kept by care again.
- **Each can grow in its own direction.** Processes want things actors never will: states that move slowly, rates that depend on each other (a bay that fills grows more sheltered, and silts faster), and time scales of their own. The times want series, routes and flows. Neither is bent to fit "want, options, choice".

**Fire and wear are processes too** (review R1.a). They work on what is built, so the ground alone cannot do for them. They are handed the fabric: a copy of the outline, material and age of each building. It has no people in it, no trades and no values (row 385). Wear says how likely each house is to fall, from its material and its age, and draws nothing. So no house has a life that is fixed beforehand. It ends the house, and whoever lives there wants another (`townkit/common/wear.py`).

What ties the three together is only this: **nature and the times change what is so, and people respond to what is left.** That is the project's principle of cause and effect, and the turn below is that sentence in code.

```python
class Process[Sees](Parameters):                                     # Sees is Ground for nature, Fabric for fire and wear
    def begin(self, sees, rng) -> state: ...                         # what it has to remember, made anew for each run
    def step(self, state, sees, clock, rng) -> Iterable[Effect]: ... # a move of the ground, a harm over the land, or pieces that fall

class Context(Parameters):                                           # the times
    conditions: tuple[Course, ...]                                   # each a number with a name, and its course over the years
    routes: tuple[Route, ...]
    shocks: tuple[Shock, ...]

class Shock(Parameters):                                             # the plague: who is hit goes by exposure, fields with weights, not by choice
    def strike(self, state, measures, conditions, clock, rng) -> Iterable[Blow]: ...   # a toll, newcomers, or a shift of a condition
```

The code is `townkit/ground/process.py`, and `townkit/model/fabric.py` and `times.py`. What building it showed:

- **A process is a description, and its memory is apart.** The first sketch made processes anew for each run, since they have a state. Now a site lists them once, as all else that a pack writes, and the run holds what `begin` gave.
- **A harm needs no sight of houses.** An earthquake says how strong the force is in every cell. Common code asks each building at its place whether it falls.
- **Conditions are part of the world**, read with `ask.condition(name)`. A view names those that it reads, and is worked out again when they change.
- **What becomes of the town is one object, in `common/`** (`consequences.py`), which the run is handed. The model does not know what a plot is.

## The turn

```python
def turn(self):
    world.set_conditions(times.conditions(world.year))               # the times: what is so this year
    for process in nature: ...                                       # nature is handed the ground
    for process in on_fabric: ...                                    # fire and wear are handed what stands
    for shock in context.shocks: ...                                 # and what comes from outside
    eyes = Eyes(world.ask, Outlook(world, fields))                   # people look round, once for all of them
    wants = gather(eyes)
    for want in wants: go_on_with_works(world, eyes, want)           # what is begun goes on, and waits for nobody
    for want in in_time(world, wants): pursue(world, eyes, want)     # and what somebody gets round to, the earliest first
```

The code is `townkit/model/turn.py`. The order is one rule: **all that nobody wants comes first, and then people respond, in the same turn.** The first sketch had wear at the end. Then a house that fell in would have stood empty for a whole turn, for no reason but our clock.

**Each want draws how many years pass until somebody gets round to it**, by its urgency. What falls within the turn is done. So it does not matter how long a turn is, and of two who want the same, the one who would wait three times as long is first in one case of four.

**What was there before the town is done before the first turn**, by `run.before_the_town(travellers)`: tracks, and the place where they stop. Urgency cannot put the road first, since each want draws its years, and nobody sees what others did in the same turn. (`townkit/common/beginning.py`)

There is no "one event in a turn". Nature does not queue behind a market charter. What limits a body of people is that it does one large thing at a time, which is true of rulers.

## A project

```python
class CutLane(Project[Line]):
    name: str = 'cut_lane'
    because: str = 'A lane into the backland'                       # the sentence, if nothing set the place apart
    gap: float = param(guess(44), 'm', 'ground further than this from any street is unreached')

    def options(self, case) -> Options[Line]: ...                   # what could be done now: a table, so a thousand cost no more than one
    def years(self, line) -> float: ...                             # how long it takes
    def carry_out(self, tx, chosen) -> None: ...                    # do it. `tx.give_up` if the path crosses water: the next is tried
```

The code is `townkit/model/projects.py`, and `pursue.py` for what is alike for all: score, choose, open the act, take the reason, try the next. A whole small one is in `planning/reviews/r3a-actors/README.md`. A project knows nothing of which culture holds it. It can be tested alone, on a world with no town, in milliseconds.

**A score is made of fields and columns.** A field gives a number for a place. A column is a number that only this project knows, such as a price or a taste that was drawn. Both are weighed in one table, and both can be the reason.

Projects that every town needs ship with the kernel's own pack: take a plot, build a house, cut a lane, found a compound, wear a road. A culture's pack adds what is its own: `dead_end`, `lay_grid`, `kasbah`.

## Where a want comes from

This is the question B has to answer well, because it replaces the dates in today's events. There are three sources, and all three are allowed.

| Source | Example | How it is written |
| --- | --- | --- |
| **The town** | 420 households have no church within reach. Free places have run out. A house has no street | A measure on the world. No date at all |
| **The times** | Raids are common and the town is rich, so the ruler wants a wall. Cannon come, and the wall is worth nothing | A condition from the context, which the want reads. The condition has a date and a spread, as layers have today |
| **Given** | A scenario wants its hall built about 1065 | A date, a spread, odds and a chance. This is today's event, unchanged |

The code is `townkit/model/`: `causes.py`, `actors.py`, `wants.py`. What building it showed:

- **A want is not kept.** It follows anew each turn from its cause, so every cause must say when it ends: a wall is wanted while the threat is high *and none stands*. A given date says from when, and never until when.
- **A lack may be of many things.** A cohort lacks one for each member. A body has one crew, and lacks one thing at a time. Travellers have no crew: each two places outside with no way between them are one more lack, and all are met at once.
- **One scale, in years.** Urgency is one over the years they would still wait: 1 can wait a year, 0.1 ten. A pack gives each aim its `patience`, the years they would go on without it if it were only just lacking, and the size of the lack does the rest. This takes the place of `standing` below.

**The rule (the user, Dec 28, 2026):** what people do comes out of the town, with the times as pressures on it; what nature does is chance. A given date is the exception.

Nothing is lost on the way: every event of today can be written as a *given* want with its verb as the project. One at a time, those with a cause in the town or the times can be moved to it, and each move is a small step towards "cause and effect, not steering". Where the cause is not known, or is history's, the date stays, and says so.

## Wants that are always there

Some wants are not anybody's plan. They hold whenever the world is in a certain state:

- a house with no street in reach **wants a way out**
- a street that people use and that meets a wall **wants a gate**
- a household without a home **wants one**, or leaves
- trade by sea **wants a landing**

Today each of these is handled where the trouble was caused. `losses.py` is 180 lines that mend streets, walls, homes and landings after ground is lost. The known faults of today's towns are places where one cause forgot one repair: a lane is given up and a house behind it has no way out (`abandoned`, `emptied`, `rerouted` in `tests/known.py`); a wall goes up and a used street gets no gate (`gate`).

In B the land takes the ground and that is all it does. The wants arise from the state that is left, whoever left it so, and the same projects answer them every time. The four known faults are then not four bugs but one missing want each. Rebuilding "only if there is still a reason, and someone to pay" (sprint 1b, task 4) is the same thing seen from the other side: a want lasts while its cause lasts.

The first is built (task 4.11): `townkit/common/way_out.py`. Its cause measures the town every turn, its project answers it, and `Households.every_aim` gives it to every people, so no pack can forget it. What building it showed: such a want is met in the same turn only if what cut the house off came before people looked round (nature, fire, the times). Where a people's own act would cut a house off, the actor should not do it: the commune does not give a street back to field if it is a house's only way out.

## What comes out of the model, not out of extra code

**Growth by cause.** Newcomers are actors who want a living. Things in the town offer livings (a market, a port, a court, a craft's share of custom). The context says how many people are looking. The town's size follows. This is sprint 1b, and in B it needs no special place: it is a want and a project like any other.

**Several centres.** Today everybody walks to the heart. In B an actor's needs name what it wants to be near: `near.trade`, `near.faith`, `near.landing`, `near.gate`. Anything that stands can be a centre of some kind, or of several, and says so itself (today's `roles`, widened). The heart stays, as a kind of its own, `near.heart`: it is there before the first market, and does not stand in for a kind of which there is none. The code is `townkit/common/centres.py`. Walking distance is worked out for each kind of centre, one pass each. Traffic follows the errands that a people declares (`Walking.errands`): each home walks to the nearest centre of each kind, as often as it goes there, and a kind of which none stands costs nothing (task 4.3). A quarter round its own mosque, which sprint 1c asks for, is then only a weight.

**Several peoples at once.** An actor belongs to a people, and brings its own projects and plot forms. Two peoples in one town are two sets of actors. One people after another is the first leaving while the second arrives. There is no `Town.people` to swap, and no question of who answers for an old plot: its holder does.

**Works that take time.** A wall can stand half built for thirty years, and stop when the money does. See the next section.

**The reason is the decision.** A score is a sum of weighted fields. The field that set the winning option apart from the average one *is* the reason, and not the one with the largest share, which may be as large everywhere. Today the reason is chosen by an `if` chain in `Town.claim()` that guesses at what the score saw.

**It is recorded as numbers, and the sentence is made from them.** The record holds the field, its value here and the average of all places that were free: `"decided": ["walk.heart", 0.171, 0.216]`. Each field and each column has a name for readers that says what is measured and claims nothing, and a unit. So every pack gets a sentence for nothing: "Length of walk to the middle of the town: 10 min, average 13". It is true whether the walk is short or only shorter than others. A pack may word it otherwise in `because_of`, on top of the numbers. The general sentence of the project, `because`, is left for where nothing set the place apart, and for acts that are no choice between places, such as which road is worn first. A taste is a measure like any other: if it decided, the reason says "Personal liking for the place, drawn by chance". (Agreed by the user on Dec 29, 2026. It takes the place of the rule of review R3.a, by which a sentence was only used where it was true.)

## Long works

From the user, Dec 28, 2026: a cathedral may take a century. Each step is an act, and at each step the reasons are weighed again. So a town can hold a half-built cathedral, or half a wall.

**Every project has a realistic duration, in years.** A house takes less than one, a cathedral a hundred. The duration is set against the turn:

| Duration | What happens |
| --- | --- |
| No longer than a turn | One act, done whole. This is most things: houses, plots, lanes |
| Longer than a turn | A **works**: a founding act, and then an act for each step |

So there is one rule, and not a list of great works. A project that may take longer than a turn is a `LongProject`: it says how it begins and what its steps are. If it happens to fit in a turn, all of it is done in one act. So a shorter turn cuts more projects into steps, with no change to them. A plain project that takes longer than a turn is refused by name. The code is `townkit/model/works.py`.

**The founding act** commits the land and the plan. It makes a record, the works: the ground that is taken, the parts that are planned, and who builds it. Others leave that ground alone while somebody works on it, and for some years after. Then they may build there.

**The plan may be open.** Then the founding act says what is wanted and where it begins, and each step picks the next from what it finds. A miner follows the seam. The builders of a cathedral change its plan halfway, when taste or money has changed. A works with a full plan can become an open one. In both, a step is a small project of its own: options, scored, and the reason on the record. An open works takes only the ground it has reached, or asks for more with each step.

**Each step is an act of its own**, and builds one or more parts: a choir, a nave, a stretch of wall with its gates. It also brings the works up to date, so the history of the works is the list of its steps.

**Each step leaves a town that holds together.** "Whole or not at all" is the rule for the step, not for the works. A street still passes where the wall has not closed. What can be known before the start, such as whether a line has two gates, is checked before any ground is taken.

**What is half built is not the thing.** A stretch of a wall is a `Wall`, and is seen. But it belongs to a works that is not finished, and so "no wall stands" still holds.

**Going on is a want like any other.** It is the same want as at the start, which lasts because the wall is not there yet. Every turn it is weighed against what else its holders want, at the cost of what is left. They can go on, wait, make the plan smaller, or give it up. Another body can take it over.

**What drives them to finish is mostly real.** The ground is cleared already, less is left to pay with every step, and a wall protects little until it closes. A vow, or a founder's pride, can be a named number that fades. There is no general bonus for going on.

**One crew.** Whoever wants two works at once goes on with the one that has the higher urgency for each year of work left. With one crew, that order makes him wait the least in all. So what is left to do counts in the choice between works, and not in the urgency itself, where it would need a number that nobody can give. When there is money (phase 7), what is left to pay takes its place.

**Years, and not turns.** In each turn the years since the last one are worked, and as many parts are built as fit in them. So a finished works is the same with any turn. One that stops may have a part more or less, for with long turns people look up less often.

**What is left of a works that stops is in the town**, and wants and wear act on it as on all else. The choir serves as a church, the stone is carried off, houses creep over the ground that was kept. How often works stay unfinished is a result to look at, and never a rate to aim for.

**Nothing in the kernel is for this.** An act stays one instant step. The works is a record of its own kind. It is saved, and ends when it is finished, or when somebody who wants to go on can build nothing more and its ground is no longer kept.

**A door kept open: other scales of time.** The same engine could later follow the building of one house, week by week. The turn is then a week, a house is a works, and its project says what its parts are. Two things keep this possible, and nothing more is built for it now: durations are in real units and never in turns, and the kernel takes a date to be a whole number without asking what it counts.

## The five cases

**1. The tanner.**

```toml
[actors.tanner]
kind = "craft"
share = 0.035
emits = { nuisance = { strength = 0.6, reach = 45 } }

[actors.tanner.wants.workplace]
project = "take_plot"
needs = { water = 2.4, "flow.below" = 1.2, "near.trade" = 1.5, steepness = -9.0 }
```

`flow.below` requires the capability `feature.flow`, so it works on a river and on a channel, and is refused on a coast.

**2. Who cuts a lane.** Free places running short is a want, `frontage`. Who answers it is data:

```toml
[actors.commune.wants.frontage]             # "households together"
project = "cut_lane"

[actors.ruler.wants.frontage]
project = "cut_lane"
patience = 9                                 # against the commune's 3: he can wait longer

# in the Maghreb pack
[actors.neighbours.wants.frontage]
project = "dead_end"                         # this culture's own code
longest = 60
```

A people with no ruler has no such actor. Nothing in the kernel knows what a ruler is.

**3. The wall.**

```toml
[actors.ruler.wants.safety]
project = "enclose"
when = { threat = 0.5, households = 90, none = "wall" }     # from the context's conditions, and the town
takes_in = 0.9
material = "stone"

# or, as today, simply given:
# given = { earliest = 1220, latest = 1450, spread = 80, odds = 0.78, chance = 0.08 }
```

Taking it down is the same want turned round: upkeep costs, and `wall.worth` has fallen.

**4. A storm takes the shore.** The sea is a process of the site's pack. It sees the ground only, and from its own state and chance it sinks a piece of coast. What stood there is ended. Then: households without a home want one, the commune wants a way round, trade wants a landing. No code is written for "after a storm".

**5. The oasis.** A site pack: the ground, channels and outlets as features, and its processes (water that weakens, sand). A culture pack brings a project to dig a channel, held by whoever has a share in the water. Gardens are things with holders. Pools are centres. The kernel is not opened.

## For and against

**For**

- **One logic, and it shows.** In the code: nature and the times change what is so, and every other file is an actor or a project that responds. In the towns: every record of something people made carries the decision that made it.
- **Culture logic has a home.** A project is code, owned by a pack, held by whoever the data says.
- **The model's limits go**: one heart, one people, one event in a turn, steered growth.
- **Faults turn into missing wants**, which is a list to work through, not a hunt.
- **The planned sprints fit.** 1b is growth as a want; 1c is centres, features and two peoples.

**Against**

- **Balance has to be found again.** Dates that come from the town can bunch up, or never come. A wall that waits on `threat × wealth` may be built in every town, or in none. The *given* want is the way out, but each use of it is a cause not found.
- **Order between actors is a new arbitrary thing.** "Most pressing first" needs wants of different kinds on one scale. That scale is made of numbers that someone has to set.
- **Some things sit on the line.** A fire starts by chance but spreads through what people built. The wear of a house is nature's, and its rebuilding is people's. Such things are split in two: a process that does the harm, and wants that answer it. Where to cut is a judgement each time.
- **Today's towns are gone.** The same seed grows another town. `known.py` and the viewer towns start again.
- **More to read before the first house appears.** A new developer must hold four ideas before any code makes sense. Today they can follow `Town.run` line by line.
- **Speed must be kept in mind.** A want for each household each turn would be slow. Households act as a cohort, and options are tables, as scores are today. Measured: a thousand households over 30 turns take 0.2 s.
