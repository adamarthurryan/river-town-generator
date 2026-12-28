# R1.b: change

For the design review after task 1.4 of `planning/redesign-plan.md`. Work stops here until you have looked.
The code is `townkit/kernel/change.py`. The three acts below are `examples.py`, and the measurements are `trials.py`.

## For you to decide

**Held on Dec 28, 2026: the user agreed to all six recommendations** (rows 371 to 373 of `DECISIONS.md`).

| # | Question | Recommended |
| --- | --- | --- |
| 1 | How is a thing made? | `tx.add(Wall, title=..., geom=line)`: the class, then its attributes. The act supplies id, year, source and cause. Pyright checks the rest |
| 2 | **A change to the plan.** Is the world changed at once, and put back if the act gives up? Or are changes held back until the end, as the plan and task 1.3 had it? | **At once.** Then a changed plot is one object, and not two that disagree |
| 3 | What is one act? | One decision of one mover: whatever must be done whole or not at all. So a whole wall with its gates and what it clears, not each gate. A house built later beside the new lane is an act of its own |
| 4 | Does the `why` of an act serve for all it does? | Yes: as the cause of what it adds and the reason why things end. A call may give its own: `tx.add(..., cause=...)`, `tx.end(plot, reason)` |
| 5 | Are acts that gave up kept? | No. They changed nothing, and there will be many. The caller gets the reason in `tx.given_up` |
| 6 | Is the history enough? | Yes: year, source, reason, the ids touched, and what is told. It does not keep old values, such as the street a plot faced before |

## The three acts

**One that adds.** A lane, and plots along it. `nearest_street` finds the lane, which is not committed yet.

```python
def cut_lane(world: World, line: LineString) -> None:
    with world.act(by=TOGETHER, why=Reason("lane.cut")) as tx:
        lane = tx.add(Road, geom=line, grade=[GradeChange(world.year, 0)])
        for side in (-1, 1):
            for start in (30.0, 42.0):
                mark_out(tx, lane, side, start)


def mark_out(tx: Transaction, lane: Road, side: int, start: float) -> Plot:
    front_start = beside(lane, start, side * SETBACK)
    front_end = beside(lane, start + WIDTH, side * SETBACK)
    back_start = beside(lane, start, side * (SETBACK + DEPTH))
    back_end = beside(lane, start + WIDTH, side * (SETBACK + DEPTH))
    street = nearest_street(tx.ask, front_start)  # finds the lane, which this act has only just made
    return tx.add(
        Plot,
        cause=Reason("plot.beside_lane"),
        geom=Polygon([front_start, front_end, back_end, back_start]),
        frame=Frame(front_start, front_end, back_start, back_end),
        road=street.id,
    )
```

**One that ends and replaces.** The lane is carried through to the next street. What stands in the way goes, for a reason of its own. The plots along the lane get the new street as their address.

```python
def carry_through(world: World, lane: Road, line: LineString) -> None:
    with world.act(by=TOGETHER, why=Reason("lane.carried_through")) as tx:
        clear(tx, line.buffer(SETBACK), Reason("plot.in_the_way"))
        longer = tx.replace([lane], Road, geom=line, grade=[*lane.grade])
        for plot in tx.ask.standing(Plot):
            if plot.road == lane.id:
                tx.change(plot).road = longer.id
```

**One that gives up halfway.** The first line for the wall crosses one street only. That is found after the wall is up and the plots are cleared. The second line crosses two.

```python
def build_wall(world: World, lines: list[LineString]) -> None:
    for line in lines:
        with world.act(by=RULER, why=Reason("wall.raised")) as tx:
            raise_wall(tx, line)
        if tx.done:
            return
        print(f"  given up: {tx.given_up}")


def raise_wall(tx: Transaction, line: LineString) -> None:
    tx.add(Wall, title="Town wall", material="stone", geom=line)
    clear(tx, line.buffer(CLEAR), Reason("plot.in_the_way"))
    gates = [
        tx.add(Gate, title="Gate", cause=Reason("gate.on_street"), geom=crossing)
        for street in tx.ask.standing(Road)
        if isinstance(crossing := street.geom.intersection(line), Point) and not crossing.is_empty
    ]
    if len(gates) < 2:
        tx.give_up(f"a wall with {len(gates)} gate")
    tx.tell(Reason("wall.title"), Reason("wall.note", {"gates": len(gates)}))
```

`give_up` leaves the act at once, from however deep. The code goes on after the `with`, and `tx.done` says how it went.

<details><summary>clear(), which cuts back plots or ends them</summary>

```python
def clear(tx: Transaction, area: Polygon, why: Reason) -> None:
    """Cuts back the plots that reach into an area, or ends them where too little is left."""
    for plot in tx.ask.standing(Plot):
        if plot.geom.intersection(area).area < SLIVER:
            continue
        rest = largest(plot.geom.difference(area))
        houses = [house for house in tx.ask.standing(Building) if house.plot == plot.id]
        if rest is None or rest.area < LEAST:
            tx.end(plot, why)
            for house in houses:
                tx.end(house, why)
            continue
        tx.reshape(plot, rest)
        for house in houses:
            if house.geom.intersection(area).area >= SLIVER:
                tx.end(house, why)
```

</details>

## The history they leave

It is printed with sentences from a stand-in for a pack. The acts of 1200, which set up two streets and three houses, are left out here.

```
1250  households together: A way in to unbuilt land behind the streets
      added     road 8, plot 9, plot 10, plot 11, plot 12
1280  households together: The lane is carried through to the next street
      added     road 13
      ended     plot 2, building 3, road 8
      changed   plot 9, plot 10, plot 11, plot 12
1300  ruler: Raids are common, and the town is worth robbing
      added     wall 14, gate 15, gate 16
      ended     plot 6, building 7
      reshaped  plot 4
```

The first try at the wall had added a wall and a gate, ended plot 6 and its house, and cut back plot 4. Nothing of it is left, and its ids were used again.

"Why is this here, and what ended it?" is one lookup, `world.history.of(id)`:

```
plot 2: A place on the way through
  1200  added by household: A place on the way through
  1280  ended by households together: The lane is carried through to the next street
  why it ended: Bought up and cleared, for it was in the way
plot 4: A place on the way through
  1200  added by household: A place on the way through
  1300  reshaped by ruler: Raids are common, and the town is worth robbing
```

**The act that is told,** as a line of the town's log, with the keys of today's file:

```
{'year': 1300, 'title': 'The town is walled', 'note': 'It has 2 gates.'}
```

Today's lines also have `id`, `short` (the label on the time line), `minor` and `part`. The viewer shows a line without them, but puts no label on the time line. Where they come from is for tasks 1.9 and 3.3.

## The questions of the review

### Can code inside an act see its own changes?

Yes, all of them, at once, through the same `ask` as everybody. The lane above needs it.

The plan had it otherwise: an act would change copies, and the world would take them in at the end. I built the other way. The same few lines were run both ways: half of a plot is taken, and a house is laid out on what is left.

```
at once
  the house, laid out from the plot in hand:  0 m2 off the plot
  the plot, for a helper that asks the world: 200 m2, and 200 are left
  given up: an index made meanwhile has 200 m2, the plot 400
  given up: a title set without tx.change is Forgotten
drafts
  the house, laid out from the plot in hand:  162 m2 off the plot
  the plot, for a helper that asks the world: 400 m2, and 200 are left
  given up: an index made meanwhile has 400 m2, the plot 400
  given up: a title set without tx.change is Forgotten
```

| | At once, and undone | Copies, taken in at the end |
| --- | --- | --- |
| A project that holds a plot from before | Sees the new shape | **Sees the old one, and builds on ground that is gone.** It must remember to use the copy |
| A helper that asks the world | Sees the act's work | Sees the world before the act, unless it is handed the act's own `ask` |
| Something worked out inside the act and kept | **Is wrong if the act gives up** | Is right if it came from the world |
| A change made without `tx` | Is not in the history, and not undone unless the act had touched that thing | Is not in the history, and not undone |
| Giving up | Puts back what was touched | Drops the copies |

The first row is a mistake that any project can make, and nothing would report it. The third concerns views (task 1.5) and I know of nothing else in the design. One rule answers it: what a view works out while an act is open is not kept.

### What does giving up cost?

Less than one millisecond. The act here is a large one, a wall right through a town of 3,500 standing records. On this machine, the best of several rounds:

```
3500 records stand
the act adds 51, ends 166 and reshapes 50
  the work of the act itself             32.17 ms
  its end, when it is carried out         1.27 ms
  its end, when it is given up            0.82 ms
  for scale, a copy of every record      34.10 ms
  for scale, a spatial index of all       1.16 ms
3500 stand after that. Acts in the history: 1
```

The one act in the history built the town. The tries that were given up left nothing.

An act also copies each record it touches, before the first change. That is part of the work of the act: about 0.01 ms a record, so some 2 ms of the 32 here.

### Is the history enough, and no more?

- **It answers** what made a thing, what touched it since, what ended it, who did that, and what else went with it. The record itself has only its maker, its cause and why it ended.
- **It does not answer** what an attribute was before. "Changed" says that plot 9 got something new in 1280, and the reason says why. It does not say that this was its street. Former shapes are on the record, in `was`.
- **It is not flooded.** Working data, such as the traffic of a street this year, goes through `tx.change` too but leaves no trace. An act that changed nothing, or only that, is not kept. An act that is told is always kept: a plague that spared the town is worth a line.

### Is one act the right unit?

A whole wall, not each gate. The wall above is the evidence: with an act for each part, the first try would have left a wall with one gate, and a plot and a house gone for nothing.

The other way too: an act has one source. Whatever another mover does, or could have done otherwise, is another act. So an act inside an act is refused, and the parts of a large act are functions that are handed `tx`, as `raise_wall` and `clear` are. A wall that takes thirty years is an act for each stretch that is built.

## How a thing is made: four forms

Pyright was run on the same mistakes in each form (`forms.py`).

| Mistake | `tx.add(Wall, title=...)` | `tx.put(Wall(**tx.new(), title=...))` | `tx.put(Wall(stamp=tx.new(), title=...))` | `tx.add(Wall, title=...)`, names not typed |
| --- | --- | --- | --- | --- |
| A misspelt name | Found | Found | Found | When run |
| A missing name | Found | Found | Found | When run |
| A wrong type | Found | Found | Found | **Never** |
| A wrong shape | Found | Found | Found | When run |
| Made without the act | When run | Found | Found | Found |
| Made, and never put in the world | Cannot happen | **Never** | **Never** | Cannot happen |

The first is the shortest, and the only typed one in which a thing cannot be made and then forgotten. What it says:

```
tx.add(Wall, title=...)
  no mistake            pyright: -
                        run:     taken
  a misspelt name       pyright: No parameter named "tilte"
                        run:     TypeError: Wall.__init__() got an unexpected keyword argument 'tilte'. Did you mean 'title'?
  a missing name        pyright: Argument missing for parameter "material"
                        run:     TypeError: Wall.__init__() missing 1 required keyword-only argument: 'material'
  a wrong type          pyright: Argument of type "Literal[3]" cannot be assigned to parameter "material" of type "Saved[str]"
                        run:     taken
  a wrong shape         pyright: Argument of type "Polygon" cannot be assigned to parameter "geom" of type "LineString"
                        run:     TypeError: wall 2 needs a LineString, not a Polygon
  made without the act  pyright: -
                        run:     TypeError: Wall.__init__() missing 4 required keyword-only arguments: 'id', 'start', 'by', and 'cause'
```

**What it costs.** For pyright to accept it, the four attributes that an act supplies count as optional. So it no longer finds a record that is made by hand without them. That is still refused when run, and only tests make records by hand. **A wrong type that pyright was not shown is still taken when run**, in every form. That was accepted at R1.a; only shapes are checked.

The other ways in are typed as well. `tx.reshape` takes outlines only, so pyright refuses a road. `tx.change(plot).road = lane.id` is an ordinary assignment, which pyright checks. What has its own way (`end`, `geom`, `replaces`...) is refused there when the act ends.

## What else was settled

- **An error inside an act** undoes it, and goes on to the caller. Only giving up is caught.
- **What an act made is best used inside it, or returned from inside it.** After the `with`, pyright calls such a name "possibly unbound", rightly, for the act may have been given up.
- **After its `with` an act is of no use.** Each call is refused, by the name of the act. The world cannot go on to another year while one is open.
- **`tx.replace([old], Road, ...)`** ends the old ones and sets `replaces`. One that the act ended already, for a reason of its own, is left so. One thing can be replaced by several.
- **People** come, change and go in the same way: `tx.add(Group, name=...)`.

## Run it

    PYTHONPATH=. python planning/reviews/r1b-change/examples.py
    PYTHONPATH=. python planning/reviews/r1b-change/trials.py      # some 5 seconds

What the first try at the wall had done was looked up with a throwaway script, and so was what pyright says of a road that is reshaped and of a wrong value after `tx.change`. How the code behaves is held by `tests/kernel/test_change.py`.
