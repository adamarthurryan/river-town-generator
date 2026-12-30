# Packs written as intent

Dec 30, 2026. A proposal, in two versions. Nothing here is decided or built.

- **A. Intent on top.** A layer in `townkit/author/` that turns statements of intent into today's weights. Small footprint.
- **B. Blue sky.** How packs would best be written, if the engine were shaped to fit them. The cost to the architecture is left for later.

## Why

Today a pack says **what to weigh**, not **what people meant**. Here is the tanner of north-west Europe, from
`packs/cultures/northwest_europe.py`, trimmed:

```python
needs = {
    "water": guess(2.4), "near.heart": guess(1.5), "walk.heart": guess(-8.0),
    "steepness": guess(-9.0), "flood": guess(-0.2), "land_value": guess(-0.5), "taste": guess(0.3),
}
if site.has(FLOW):
    needs["flow.below"] = guess(1.2)
only_where = {"water": guess(0.2)}   # with 2.4 for water alone, some went 600 m from the river
```

The intent is one sentence: *tanners need running water, and are kept downstream because they foul it.*
Seven weights stand in for it. Nobody, human or model, can read from them how far downstream a tanner will
go, or whether being downstream beats ten minutes more walk. So every pack is tuned after the towns are
grown. That is the work a language model does worst, and research does not help with it, because no
source gives a weight.

What sources do give:

- **Requirements**: tanners needed running water.
- **Trade-offs in plain units**: they would go to the edge of town to be at the river.
- **Rules**: the commune forbade tanning above the wells.
- **Who decides**: the lord let the stalls in the market place.
- **Typical outcomes**: most tanneries stood downstream.

A good format lets a pack say these things directly.

### What else the user hopes for

The generator should not be only about towns. The common thread is this: groups of people, acting as one,
with interests that sometimes compete and sometimes coincide, build and unbuild a space over time. That space
could be a town, a city, one great building, or a cavern. Within that, the hope is for as much freedom as
possible in rules, peoples, forms and scenarios.

Version A serves the first need, and only towns on a map. Version B is written for both.

---

## A. Intent on top

Keep the model as it is: actors, aims, causes, projects, fields, weights. Add a way to write a home's or a
project's wishes as intent, and compile it to `needs` and `only_where`.

### 1. Requirements, trade-offs and nuisances

```python
TANNER = Wishes(
    must=[Near(WATER, within=m(60), because="hides are soaked and rinsed in running water")],
    prefer=[
        Downstream(of=HEART, worth=minutes(6), because="nobody upstream wants the smell or the waste"),
        Near(TRADE, worth=per_minute(1), because="they sell to the market"),
    ],
    avoid=[Steep(worth=minutes(4)), Floods(worth=minutes(1))],
    source="ideas/research/medieval-crafts.md, tanners",
)
```

- **`must`** is a requirement. It compiles to `only_where`, with the threshold worked out from the distance.
  The 0.2 in today's pack is that 60 m.
- **`prefer` and `avoid` are worth something in one unit: the walk.** "Downstream is worth six minutes"
  means a tanner would walk six minutes more to the heart to be downstream rather than upstream. This is
  the key idea. Every weight is a price in the same currency, so two wishes can be compared by reading them.
  A source that says "they went to the edge of town for the river" can be written down as it is.
- **The compiler** reads each field's range over the land, and sets each weight so that its full range is
  worth what the pack said, against the cost of the walk. Today's `walk.heart` weight becomes the unit, and
  the rest follow.
- **Means and `lean`** stay as they are. The rich pay for land, and the unit for them may be money.

The compiled weights are shown by `describe --guesses` and `explain`, so nothing is hidden. A pack may still
give raw `needs` where a wish has no plain unit.

### 2. When something is wanted

Today a pack gives `patience`, `odds` and a date with a spread, often worked back from the old chances per
turn. As intent:

```python
Aim(BUILD_WALL, when=Once(at_least(households, 90), soon=generation()), in_most=towns(0.8),
    because="a town of that size could be raided")
```

- `soon=generation()` means "they would wait about a generation". It compiles to patience.
- `in_most=towns(0.8)` compiles to the odds.

The words are few: `at_once`, `within(years)`, `generation`, `long`.

### 3. What is expected, reported but not steered

Each wish may carry what the source says came of it:

```python
Downstream(of=HEART, worth=minutes(6), expect=most(0.7), because=...)
```

`try` and `report` grow a batch of seeds and show, for each expectation, whether it was met, nearly met or
missed. No tool changes a number on its own (row 398). So the author learns whether the intent was carried
out, and if not, which wishes pulled against it ("the walk to the heart, 8 minutes, outweighed being
downstream, 6"). Whether expectations should exist at all is still the user's to weigh.

### 4. What it costs

- A module `townkit/author/intent.py`: wishes, units and the compiler. Some 600 lines.
- A library of measures for expectations, gathered from `report.py`, `sense.py` and the phase scripts.
  Some 400 lines.
- `try`, `explain` and `describe` learn to show intent next to the weights.
- The packs written again in the new words. This can be done one wish at a time.
- Nothing in the kernel, ground, model or `common/` changes.

### 5. What it does not solve

- **It covers where, and when.** It does not cover how. A culture whose logic differs, such as who cuts a
  lane or what the conqueror does, still writes a class with `making.py`.
- **Actors do not compete.** Each actor weighs its own options. That the ruler and the households want
  different things for the same ground is settled only by who acts first, and by the land market.
- **It is still a town on a 2D map of plots and streets.**

---

## B. Blue sky

Free of today's shape, this is how I would let a pack say what it means.

### The idea in one paragraph

A scenario is **groups with interests**, acting on **a space**, under **rules**, through **the time of a
history**. A group (a household, a guild, a chapter, a clan, a ruler, the sea) has interests: what it values
in the state of the space, from where it stands. It has means and a repertoire of acts. Rules say who may do
what, and who decides when two groups want the same thing. The engine keeps the space, runs time, lets each
group propose acts, settles conflicts by the rules, and records everything with its cause, as today. **A pack
is code that states interests, acts and rules, each with its reason and source.** No pack writes a weight.

### 1. Space as places at any scale

Today the space is a 2D map of 5 m cells, with plots along streets. In B the space is **places and their
connections**, and a site chooses the kind:

- a map of ground with plots and ways (a town, a city);
- the rooms, bays and floors of one building (a cathedral built over three centuries, a palace extended by
  each ruler);
- chambers and passages in rock (a cavern dug by clans, a mine);
- a mix, such as a town whose great house has rooms.

The engine knows only places, what they hold, how one gets from one to another, and at what cost. The verbs
are the same at every scale: **claim, build, connect, divide, join, change, abandon, destroy.** A plot split
by heirs and a hall divided into chambers are the same act on different spaces.

### 2. Groups with interests, written as code

An interest is a small function that says how much a group values something, in a currency it understands,
with a reason. The engine sums them, never the author.

```python
class Tanners(Craft):
    """Hides are soaked in running water. The stench and the waste foul it, so the town keeps them below."""
    source = "ideas/research/medieval-crafts.md#tanners"

    def can_live(self, place):
        return place.distance_to(RUNNING_WATER) < m(60)

    def interests(self, place, town):
        yield Worth(town.walk(place, TRADE), per=minute, value=-1, why="they sell at the market")
        yield Worth(town.downstream(place, of=town.heart), value=minutes(6), why="nobody upstream wants it")

    def gives_off(self):
        return Nuisance(STENCH, reach=m(120))
```

And their neighbours:

```python
class Households(People):
    def interests(self, place, town):
        yield Worth(town.walk(place, HEART), per=minute, value=-1, why="to market and church")
        yield Worth(town.felt(place, STENCH), value=minutes(-4), why="the smell of the tan yards")
```

- **One currency for each group.** Usually it is time, labour or money. A group's interests are comparable
  among themselves, and a group's budget limits what it can do.
- **Interests are read, not tuned.** "Stench is worth four minutes of walk" is a claim one can check
  against a source, and change with a reason.
- **The engine makes it fast.** `town.walk` and `town.felt` work over all places at once, as views do today.
  The author writes per place, and the engine evaluates over whole maps.

### 3. Competing and coinciding interests

This is what B adds most. When two groups want the same place, or one group's act harms another, the
engine does not let whoever acts first win. It asks the rules:

```python
RULES = [
    Market(land, by=price),                                    # plots go to the highest bidder
    Custom(heirs_divide_plots, unless=too_small(m2(60))),       # partible inheritance
    Authority(LORD, over=MARKET_PLACE, permits=[stall], fee=rent),   # building in the market place needs leave
    Forbid(tanning, upstream_of(WELLS), by=COMMUNE, why="the drinking water"),
    Force(CONQUEROR, over=WALL),                               # an army settles it its own way
]
```

- **A rule belongs to a group** (the lord, the commune, custom itself), so rules can change when power does.
  A conquest replaces the lord's rules with the conqueror's.
- **Coinciding interests become joint acts.** Households on a lane share the cost of paving it. A guild and
  the town both want a hall, and build it together.
- **Competing interests leave a trace** in the record: who lost, and to whom. That is where the stories come
  from, without writing any story.

### 4. Time: needs that grow, and history from outside

- A group acts when an interest is worth more than its cost and its means allow. There is no patience
  number. "They would wait a generation" falls out of the cost, the means, and how much the lack hurts.
- **The times** stay as today: conditions and shocks of history, which nobody in the town chooses.
- **Nature** stays a process that sees the space only.

### 5. Every claim carries its source and its expectation

Each class, interest and rule has a `why` and a `source`, and may say what the source expects
(`expect=most(downstream)`). The tools report claims against outcomes over a batch. A pack is then a
readable argument: *this is what these people wanted, and why, and this is what came of it.*

### 6. What a pack looks like, from far off

```python
scenario = Scenario(
    space=river_valley(size=km(1.2)),          # or cathedral_site(), or cavern(rock=limestone)
    history=medieval_europe(1000, 1750),
    groups=[Households(), Tanners(), Parish(), Lord(), Commune(), Travellers()],
    rules=RULES,
)
```

Other scenarios would follow the same pattern:

- **A cathedral:** a chapter, masons, donors, and a bishop over one building. Bays are claimed and built as
  money comes. A tower falls. A new style replaces the choir.
- **A cavern:** clans dig chambers. Water and collapse are nature. Custom says who may dig toward whom.

### 7. What it would cost, roughly

The kernel (records, acts, chance by name, nothing erased) carries over as it is. The rest changes:

- **The ground generalises to a space of places.** This is the largest change.
- The model of actors becomes groups with interests, a repertoire and rules, with conflicts settled.
- Much of `common/` turns into libraries of acts and interests that packs use.
- Speed is the main risk. Interests written per place must be evaluated over whole maps.

---

## A and B side by side

| | A. Intent on top | B. Blue sky |
| --- | --- | --- |
| A pack says | Requirements, trade-offs in minutes, when, and what is expected | Interests, acts and rules, each with a reason and source |
| Weights | Compiled from intent; still there underneath | None in a pack; the engine sums interests |
| Logic that differs by culture | A class through `making.py`, as now | The normal way to write a pack |
| Groups that compete | No: first to act, and the land market | Yes, by rules that belong to groups |
| Space | A town on a 2D map | Places at any scale: a town, a building, a cavern |
| Cost | About one task. No change below `author/` | A new model and a general space. Several phases |
| Risk | Low. It may reveal that minutes are the wrong unit for some wishes | Speed; and an engine general enough not to know what a street is |

## A way to go

**A first, and as a probe for B.** Writing the packs as intent will show which kinds of wish and rule
packs actually need. That list is the vocabulary B would be built on. A's units (worth in minutes) and its
expectations carry over to B unchanged. B can then begin where A runs out: rules that belong to groups,
and space beyond the town.
