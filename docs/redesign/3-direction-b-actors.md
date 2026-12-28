# 3. Direction B: actors and projects

**One model for everything: somebody wants something, weighs the options, and acts.**

## The idea

Every record already says who made it and why. The makers in today's files are `household`, `households together`, `ruler`, `the parish`, `travellers`, `accident`, `the sea`, `time`. B takes that literally. Those are the **actors**, and the engine does nothing but let them act.

```
actor  →  want  →  options  →  choice  →  act  →  records, with the reason
```

| Word | Meaning | Today |
| --- | --- | --- |
| **Actor** | Whoever can change the town: a household, a craft, a body of people (parish, commune, ruler), travellers, a force of nature, a force from outside | `maker`, a text on the record |
| **Want** | What an actor is short of, with how badly: a home, a place to pray, frontage, safety, a way out | Split over the growth goal, `short()`, `when.serves`, and the `when` of events |
| **Project** | One way to answer a want. Code: it lists the options, and carries one out | Split over `settle`, `found`, `lane`, `nook`, `way`, and the verbs |
| **Option** | One place and form the project could take, with its score and what it costs | The free places; the candidate sites |
| **Means** | What an actor can pay, or force | `means` of a household; a ruler takes "without paying" |
| **Reason** | Why this option won. It goes on the record | `cause`, picked by an `if` chain |

A culture is then a list of **who there is, what they want, and how they go about it**. The first two are data. The third is a project, which is code, and which any pack may bring.

## The turn

```python
def turn(world):
    world.clock.advance()
    for actor in world.actors(kind='outside'): actor.act(world)      # trade, plague, an army: they ask nobody
    for actor in world.actors(kind='nature'):  actor.act(world)      # nor do the river, the sea, fire
    for want in sorted(world.wants(), key=urgency, reverse=True):    # then people, the most pressing first
        want.actor.pursue(world, want)
    world.actor('time').act(world)                                   # wear, decay, what falls in
```

There is no "one event in a turn". Nature does not queue behind a market charter. What limits a body is that it does one large thing at a time, which is true of rulers.

## A project

```python
@project('cut_lane', answers='frontage', requires=['ground'])
class CutLane:
    gap = param(44, 'm', 'ground further than this from any street is unreached')

    def options(self, world, actor, want):
        """Places a lane could lead to, each with a score. A table, so a thousand cost no more than one."""
        ...
    def carry_out(self, tx, actor, option):
        """Cut it. Buy or clear what is in the way. Give up if the path crosses water."""
        ...
```

The contract is small: read through `ask`, change through `tx`, draw from the stream you are given. A project knows nothing of which culture holds it. It can be tested alone, on a world of twenty plots, in milliseconds.

Projects that every town needs ship with the kernel's own pack: take a plot, build a house, cut a lane, found a compound, wear a road. A culture's pack adds what is its own: `dead_end`, `lay_grid`, `kasbah`.

## Where a want comes from

This is the question B has to answer well, because it replaces the dates in today's events. There are three sources, and all three are allowed.

| Source | Example | How it is written |
| --- | --- | --- |
| **The town** | 420 households have no church within reach. Free places have run out. A house has no street | A measure on the world. No date at all |
| **The times** | Raids are common and the town is rich, so the ruler wants a wall. Cannon come, and the wall is worth nothing | A condition from the context, which has a date and a spread, as layers have today |
| **Given** | The plague comes about 1348. A scenario wants a great fire | A date, a spread, odds and a chance. This is today's event, unchanged |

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

## What comes out of the model, not out of extra code

**Growth by cause.** Newcomers are actors who want a living. Things in the town offer livings (a market, a port, a court, a craft's share of custom). The context says how many people are looking. The town's size follows. This is sprint 1b, and in B it needs no special place: it is a want and a project like any other.

**Several centres.** Today everybody walks to the heart. In B an actor's needs name what it wants to be near: `near.market`, `near.mosque`, `near.landing`, `near.gate`. Anything that stands can be a centre of some kind (today's `roles`, widened). Walking distance is worked out for each kind of centre, one pass each. A quarter round its own mosque, which sprint 1c asks for, is then only a weight.

**Several peoples at once.** An actor belongs to a people, and brings its own projects and plot forms. Two peoples in one town are two sets of actors. One people after another is the first leaving while the second arrives. There is no `Town.people` to swap, and no question of who answers for an old plot: its holder does.

**Works that take time.** A project may run over several turns. A wall can stand half built for thirty years, and stop when the money does.

**The reason is the decision.** A score is a sum of weighted fields. The field that did most for the winning option *is* the reason: `because.traffic = "Frontage on a busy street"`, `because.near.market = "Close to the market"`. Today that sentence is chosen by an `if` chain in `Town.claim()` that guesses at what the score saw.

## The five cases

**1. The tanner.**

```toml
[actors.tanner]
kind = "craft"
share = 0.035
emits = { nuisance = { strength = 0.6, reach = 45 } }

[actors.tanner.wants.workplace]
project = "take_plot"
needs = { water = 2.4, "flow.below" = 1.2, "near.market" = 1.5, steepness = -9.0 }
```

`flow.below` requires the capability `feature.flow`, so it works on a river and on a channel, and is refused on a coast.

**2. Who cuts a lane.** Free places running short is a want, `frontage`. Who answers it is data:

```toml
[actors.commune.wants.frontage]             # "households together"
project = "cut_lane"

[actors.ruler.wants.frontage]
project = "cut_lane"
standing = 0.33                              # against the commune's 1: one lane in four is the ruler's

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
when = { threat = 0.5, households = 90 }     # from the context's conditions, and the town
takes_in = 0.9
material = "stone"

# or, as today, simply given:
# given = { earliest = 1220, latest = 1450, spread = 80, odds = 0.78, chance = 0.08 }
```

Taking it down is the same want turned round: upkeep costs, and `wall.worth` has fallen.

**4. A storm takes the shore.** The sea is an actor of the site's pack. It acts in nature's part of the turn, from its own state, and sinks a piece of coast. The kernel ends what stood there. Then: households without a home want one, the commune wants a way round, trade wants a landing. No code is written for "after a storm".

**5. The oasis.** A site pack: the ground, channels and outlets as features, nature's actors (water that weakens, sand). A culture pack brings a project to dig a channel, held by whoever has a share in the water. Gardens are things with holders. Pools are centres. The kernel is not opened.

## For and against

**For**

- **One logic, and it shows.** In the code: every file is an actor or a project. In the towns: every record carries the decision that made it.
- **Culture logic has a home.** A project is code, owned by a pack, held by whoever the data says.
- **The model's limits go**: one heart, one people, one event in a turn, steered growth.
- **Faults turn into missing wants**, which is a list to work through, not a hunt.
- **The planned sprints fit.** 1b is growth as a want; 1c is centres, features and two peoples.

**Against**

- **Balance has to be found again.** Dates that come from the town can bunch up, or never come. A wall that waits on `threat × wealth` may be built in every town, or in none. The *given* want is the way out, but each use of it is a cause not found.
- **Order between actors is a new arbitrary thing.** "Most pressing first" needs wants of different kinds on one scale. That scale is made of numbers that someone has to set.
- **Nature's "want" is a stretch.** The sea wants nothing. The shape fits (state, pressure, an act), and that is why it is used; the word should not be taken further than that.
- **Today's towns are gone.** The same seed grows another town. `known.py` and the viewer towns start again.
- **More to read before the first house appears.** A new developer must hold four ideas before any code makes sense. Today they can follow `Town.run` line by line.
- **Speed must be kept in mind.** A want for each household each turn would be slow. Households act as a cohort, and options are tables, as scores are today.
