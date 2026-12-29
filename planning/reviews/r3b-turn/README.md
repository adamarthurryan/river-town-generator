# R3.b: nature, the times and the turn

For the design review after task 3.5 of `planning/redesign-plan.md`. The code is `townkit/ground/process.py` (nature), `townkit/model/times.py` (the times), `fabric.py` (what fire may see), `turn.py` (the turn), and `townkit/common/consequences.py` (what becomes of the town). Every number comes from `trials.py` in this folder.

In one paragraph: things happen to a town, and then its people respond. **Nature** sees the land and never the town. **Fire and wear** see the buildings and never the people. **The times**, such as trade or the plague, know one number: how many households there are. Each only says what it does. Common code works out what that means for streets, houses and households. Then people look round, and each want is answered when somebody gets round to it.

## For you to decide

**Held on Dec 28, 2026: the user agreed to all four recommendations** (rows 384 to 386 of `DECISIONS.md`).

| # | Question | Recommended |
| --- | --- | --- |
| 1 | **Do people respond in the same turn, or the next?** A turn is 5 years. If the stream takes a house in 1030, does its household have another by 1030, or by 1035? | **The same turn.** All that nobody wants comes first: nature, fire, wear, plague. Then people act. How soon they do is a matter of how badly they want it: a home at once, a church perhaps in 30 years. So wear moves from the end of the turn, where the plan had it, to the start. [More](#is-the-order-right) |
| 2 | **What may fire and wear see?** They work on houses, so "the land only" cannot hold for them | **What stands: where, of what material, how old, and since when nobody keeps it up.** Not who lives there, what they do, or what a place is worth. So a fire can leap from house to house, and still cannot seek out the rich. [More](#what-exactly-is-fire-handed) |
| 3 | **What may the times know of a town?** The plan had two things: how many live there, and whether it is walled | **Only how many live there.** The plague needs it, for it reaches large towns sooner. No shock that is planned needs the walls, if you agree with number 4 |
| 4 | **Who tears down the walls of a conquered town?** Today the conquest does it, as an event from outside. In the new design a shock changes people and the times, and never a thing | **The conqueror, as an actor.** The context says that an army is about. The conqueror wants no walls that others could hold, and takes them down. It is then somebody's act, with a reason. The other way is to let shocks destroy things, and then each shock needs to know what is in a town |

Number 1 changes the towns most. Number 4 is only a direction for now. The conquest has no task in the plan yet. It would fit in phase 5, with walls and strongholds.

## The three contracts, side by side

| | **Nature** | **Fire and wear** | **The times** |
| --- | --- | --- | --- |
| Class | `Process[Ground]` | `Process[Fabric]` | `Context`, with conditions, routes and shocks |
| Belongs to | A site | Every town | A context |
| Is handed | The ground, the clock, its own chance, its own memory | The ground and what is built, the clock, its own chance, its own memory | A shock: the number of households, the conditions that it names, the clock, its own chance, its own memory. A condition: the year |
| Cannot see | That there is a town | Who lives there, trades, values | Any place |
| Gives back | A move of the ground, or a force over the land | Which pieces fall, or how likely each is to | A share of the households who die or leave; newcomers; a condition that is higher or lower for some years |
| Carried out by | Common code, in an act with the stream as its source | The same, with the fire as its source | The same, with the plague as its source |

People are the fourth, and see everything: that was review R3.a.

**This is held by code and not by care.** A test reads every class in `townkit/` and `packs/` that builds on one of these, also at second hand, and refuses one that is handed the world, or an object that holds it.

**A condition** is a number with a name, such as how much trade passes. It is written with its dates:

```python
Dated(name="trade", meaning="how much passes, next to the first year",
      eras=(Era(title="Trade picks up", start=1000, full=1100, to=3.0, spread=10),))
```

A culture that asks for `traed` is refused before a town is grown, with "Did you mean 'trade'?".

## The turn

This is the whole of it, as it stands in `townkit/model/turn.py`.

```python
def turn(self) -> None:
    """All that happens at one date. This is the whole of it, and its order."""
    world = self.world
    world.set_conditions(self.times.conditions(world.year))  # how the times are this year

    for process in self.nature:  # nature is handed the ground, and nothing else
        for effect in self.step(process, world.ask.ground(Ground)):
            self.carry_out(process, effect)
    for process in self.on_fabric:  # fire and wear are handed what is built, and not who lives there
        for effect in self.step(process, self.fabric()):
            self.carry_out(process, effect)
    for shock in self.context.shocks:  # the times are handed a few numbers, and no place
        for blow in self.times.strikes(world, shock, world.ask.view(self.consequences.measures)):
            self.strike(shock, blow)

    eyes = Eyes(world.ask, Outlook(world, self.weighed, also=self.sorts.reads()))  # people look round
    wants = gather(eyes)
    for want in wants:  # what they have begun goes on, the most pressing first
        if now := want.as_it_is(eyes):
            go_on_with_works(world, eyes, now)
    for want in in_time(world, wants):  # and what somebody gets round to, the earliest first
        if now := want.as_it_is(eyes):
            pursue(world, eyes, now)
```

## A stream and a plague, and what the town did

A toy town by a stream: a street along the bank and two lanes up the hill. The stream takes a piece of its bank now and then. The plague goes about from 1040 to 1080, and hits crowded homes most. Both are guesses, made to try the contracts. `tests/model/toy_times.py` has them whole; the stream is some 30 lines.

![The town in 1025, 1030, 1070 and 1100](town.png)

| Year | What came | What the town did |
| --- | --- | --- |
| 1025 | | 36 households, most of them along the street by the water |
| 1030 | The stream takes 6 plots, 7 houses and a piece of the street | All who lost their home have another in the same turn, further west. 12 new plots in all, six of them for newcomers |
| 1070 | The plague: 16 of 59 households die | Their houses stand empty. Nobody new comes for 25 years, for fewer look for a place in a town |
| 1080 | The stream takes 2 more plots, and an end of each of two streets | Whoever lost a home moves into an empty house. No new plot is laid out |
| 1100 | | 45 households, and 12 plots still empty |

Nobody wrote that the empty houses would be used again after the second loss. It follows.

**What the town did not do:** it did not mend its street. Common code cuts what is lost, and mends nothing, for mending is what people want. Those wants come in tasks 4.11 and 5.8. Until then a town by such a stream keeps a street in two pieces.

## The questions of this review

### Is "the ground only" enough?

For all of nature that is planned, yes. This is every process and shock that is planned or that today's generator has. Those in **bold** were run as toys.

| What | Contract | Is handed | Gives back | Enough? |
| --- | --- | --- | --- | --- |
| **A stream takes its bank** | Nature | Ground | Sinks a piece | Yes |
| The sea takes land | Nature | Ground (height, how open the shore lies) | Sinks a piece | Yes |
| Silting | Nature | Ground. How high the bed is, it remembers itself | Raises a piece when it comes up | Yes. That a sheltered bay silts faster needs only the ground |
| Flood | Nature | Ground | A force on low land, or sinks a piece | Yes |
| Storm | Nature | Ground | A force on open, low shore | Yes. Those who leave afterwards do so of their own will |
| **Earthquake** | Nature | Ground | A force everywhere, more on slopes | Yes, but see below on materials |
| **Water that weakens** | Nature | Ground | The same ground with a weaker spring | Yes. No house is touched; people notice, and leave or dig |
| Sand that comes | Nature | Ground | Raises a piece | Not tried. Sand over a street buries it without water, and today only lost ground ends things. For 5b.4 |
| **Fire** | On the fabric | What stands | Which houses burn | Yes. Wind comes from its own chance, water from the ground. A town wall as a firebreak would have to be added |
| **Wear** | On the fabric | What stands | How likely each house is to fall, by its age | Yes |
| **Plague** | Shock | Number of households | A share who die, and fewer newcomers for 60 years | Yes |
| Famine | Shock | The same | The same | Yes |
| War, raids | Condition | The year | A threat, higher for some years | Yes. The ruler wants a wall |
| Conquest | Condition | The year | An army is about | Only with question 4 |
| Decline of trade | Condition | The year | Trade falls | Yes |
| **People looking for a living** | Condition | The year | How many would live here | Yes, until livelihoods come in phase 7 |
| Routes | Part of the context | A side of the map, a weight, a condition | | Written down and checked, and not used yet. Task 3.6 does that |

**Materials.** An earthquake says how hard it shakes each place. That mud brick falls sooner than stone is not known to it, and common code does not ask yet: every house at a place has the same chance. Task 5.4 needs a number for each material, from the culture. The contract has room for it, for common code knows the house and which process it was.

### What exactly is fire handed?

For each building its outline, its material, the year it was built, and the year since when nobody keeps it up. That is a copy, not the record, so nothing can be reached through it. The toy fire starts in any house, and leaps gaps of up to 12 m.

Turned down: fire as a spark on the land, with common code that spreads it. Then the rules of fire would be split over two places.

### Which measures of the town may the context see?

One: `households`. A test fails if somebody adds another, with the words that this is a matter of the design. *Where* the plague strikes is not the context's to say. It names what makes a home exposed, such as crowding, and common code looks up who that is.

### Is the order right?

**Same turn or next.** In 24 towns the stream took 238 homes, and none of those households was without a home at the end of the turn. With people first and nature last, every one of them would be, for 5 years, on the map and in the file. That wait would come from our clock and not from history.

**Wear** comes first too, for the same reason: a house that falls in can be answered at once.

**Nature before people** also means that the ground does not move while they choose. Nature acts in no other place in the turn.

**Two things that people do to each other** within a turn are answered at once if that want has not had its go yet, and else in the next turn.

### How often is something done?

You settled at R3.a that each want draws how many years pass until somebody gets round to it. It does what was hoped. The commune would wait 3 years for a lane and the ruler 9:

| Turn | The ruler's share of the lanes | Turns in which a lane was cut |
| --- | --- | --- |
| 2 years | 25% | 60% |
| 5 years | 25% | 90% |
| 10 years | 25% | 99% |
| 20 years | 24% | 100% |

The share does not hang on the length of the turn. The number of lanes does here, but only since this trial allows one a turn. What is begun, such as a church, goes on without waiting.

### Does one thing disturb another?

Not by chance. Each condition, process, shock, actor and house draws from a stream of its own, and one more in the pack moves none of them. With fire in the town, the stream comes in 1030 and 1080, as it does without. What remains is cause: after a fire there are fewer households, and so the plague comes later.

## Speed

Milliseconds in a turn, the middle one and the longest of ten:

| | Small valley (1,260 cells) | River valley (87,500 cells) |
| --- | --- | --- |
| Nobody there | 0.1 and 4 | 0.1 and 58 |
| 100 households, nothing new | 3 and 31 | 1 and 59 |
| Ten more households in each turn | 6 and 15 | 82 and 121 |

A town of 700 years in turns of 5 is 140 turns. The turn itself costs next to nothing. The maps of walking and traffic do, when something was built or the ground moved.

## What is not settled yet

- Bridges, gates and a town's middle that are lost are not replaced, and streets are not joined again (4.11, 5.6 to 5.8).
- A house that falls is not built again on its plot: the household lives on there. That want comes with 3.8.
- Nothing that nature or the times do is told in the story line of the viewer yet.
