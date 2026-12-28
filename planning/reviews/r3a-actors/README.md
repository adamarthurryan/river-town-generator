# R3.a: actors, wants and projects

For the design review after tasks 3.3 and 3.4 of `planning/redesign-plan.md`. It was held on Dec 28, 2026.
The code is `townkit/model/`: `actors.py`, `causes.py`, `wants.py` (task 3.3), and `projects.py`, `pursue.py`, `works.py` (task 3.4). The numbers come from `trials.py` in this folder, but for three about today's generator, which are read from its code and its saved towns.

In one paragraph: an **actor** (the households, a parish, a ruler) **wants** something while its cause lasts. How badly is one number, its **urgency**. A **project** is how the actor goes about it: it lists the options, each gets a score, the best is carried out, and what made it the best is the reason on the record. What takes longer than a turn is a **works**, and goes up in steps.

## For you to decide

**Held on Dec 28, 2026: the user agreed to all six recommendations** (rows 381 to 383 of `DECISIONS.md`).

| # | Question | Recommended |
| --- | --- | --- |
| 1 | **How badly something is wanted is measured in years they would still wait.** A roof half a year, a lane 3, a church 30. Is that the right scale? | **Yes.** It can be asked of one want at a time, without thinking of the others, and it can be looked up in history. [More](#are-urgencies-on-one-scale) |
| 2 | **Should the same number also say how often it is done?** Now it only says who goes first, and every want is tried in every turn. So a church that could wait 30 years is founded in the turn in which it is first lacking, and the ruler never cuts a lane, for the commune is always first | **Yes, from task 3.5 on.** Each want draws how many years pass until somebody gets round to it. What falls within the turn is done, the earliest first. The commune then cuts three lanes in four, and the ruler one. It brings chance into what people do: into *when*, not into *what*. [More](#order-only-or-also-how-often) |
| 3 | **Homes are now taken before great works in a turn.** Today it is the other way round | **Leave it so.** It follows from the numbers, and a rule against it would be one more list. It matters for the newcomers of one turn only. Look again in task 4.3, when a church can buy out houses. [More](#homes-before-great-works) |
| 4 | **How is a reason worded?** "Close to the market" is false if all free places are far from it, and this one is only the nearest | **As a plain fact, said only where it is true.** Else the record has the general sentence, "A place to live". The other way is to word all of them as comparisons, "closer than most". [Real sentences](#is-the-reason-a-true-sentence) |
| 5 | **Everybody walks to the heart**, also if the market stands elsewhere. In a trial with 48 homes the high street has a traffic of 21, and the street of that market none. Does the heart stay special? | **For now, yes.** A town needs a middle before it has a market. Let people walk to each kind of centre in task 4.3, when there is more than one to walk to |
| 6 | **Ground that a works has taken stays free for 20 years** after the last work on it. Then others may build there. Agreed? | **Yes.** Else a works that stopped would leave a hole in the town for ever. The 20 years are a guess, and each project can set its own |

Number 2 is the one that changes the towns most.

## The contracts, on one page

**What a pack writes of an actor.** An aim is a name, a project, a cause and a patience.

```python
ruler = Body(name="ruler", title="the ruler", aims=(
    Aim(name="safety", project=Enclose(...), when=above("threat", 0.5) & none_stands(Wall), patience=3),
))
```

**What a project writes.**

| | What | Must it? |
| --- | --- | --- |
| `name`, `because` | What it is called, and the sentence for why, if no more can be said | Yes |
| `options(case)` | What could be done now, as a table: the options, where each is, and a number for each in the project's own columns, such as a price | Yes |
| `years(option)` | How long it takes, in years. A wall answers by its length | Yes |
| `carry_out(tx, chosen)` | Does it, in an act. `tx.give_up(...)` if it cannot be done after all | Yes |
| `needs`, `because_of` | A weight and a sentence for each field and column. A pack sets both | |
| `own` | Its columns, each with a weight and a meaning | |
| `least` | What scores less is not worth it | |
| `in_order(members)`, `weights_for(who)` | Who of the households chooses first, and what each cares for | |
| `reads`, `provides`, `requires` | Maps it asks for itself; what it can make; what it cannot do without | |

**What the common code does** (`pursue`): it scores the options, takes the best, opens the act, and puts the reason on it. If the act gives up, all of it is undone and the next best is tried. It stops when all who wanted something have it, or nothing is left. If there is no option, nothing is recorded. After each act it reads again who lives where, and nothing else.

**What a longer project writes** (`LongProject`): in place of `carry_out` it has `begin`, which takes the ground and gives the plan, and a `step`, which is a small project for one part. A closed plan needs one method for its steps, `build`.

## One small project, whole

This is the pattern (`tests/model/toy_projects.py`). It is 26 lines. There is no geometry in it but a square for each plot.

```python
class TakePlace(Project[Lot]):
    """A household takes the free lot that suits it best, and lives there. The richest choose first."""

    name: str = "take_place"
    because: str = "A place to live"

    takes: float = param(guess(0.5), "years", "from choosing a lot to living there", least=0)

    def options(self, case: Case) -> Options[Lot]:
        free = [lot for lot in case.ask.view(lots) if is_free(case.ask, lot)]
        places = Places(
            [lot.middle for lot in free], [lot.front for lot in free], [lot.street for lot in free]
        )
        return Options(free, places)

    def in_order(self, members: Sequence[Group]) -> Sequence[Group]:
        return sorted(members, key=lambda one: -one.means if isinstance(one, Household) else 0)

    def years(self, option: Lot) -> float:
        return self.takes

    def carry_out(self, tx: Transaction, chosen: Chosen[Lot]) -> None:
        if not is_free(tx.ask, chosen.option):
            tx.give_up("somebody has built there since")
        plot = add_plot(tx, chosen.option.middle, road=chosen.option.street)
        move_in(tx, tx.ask.find(Household, chosen.who.id), plot)
```

And what a pack says of it:

```python
TakePlace(
    needs={"near.heart": 4.0, "traffic": 0.4, "neighbours": 0.5, "density": -1.2, "steepness": -9.0},
    because_of={"near.heart": "Close to the middle of the town", "traffic": "Frontage on a busy street", ...},
)
```

**One turn of it.** A crossroads on which six households live, and a seventh comes: "household wants home for 1, by take_place (urgency 2.00, the town: a household has no home)". It has 77 free lots. Each cell is weight times value, and in brackets the **lead**: how much better that is than the average lot.

| Lot (m east, south) | `near.heart` | `traffic` | `neighbours` | `density` | `steepness` | Score |
| --- | --- | --- | --- | --- | --- | --- |
| **104, 159** | 2.36 (**+1.40**) | 1.22 (+0.28) | 1.00 (+0.82) | -0.14 (-0.07) | -0.36 (0) | **4.07**, taken |
| 200, 159 | 2.36 (+1.40) | 1.22 (+0.28) | 1.00 (+0.82) | -0.14 (-0.07) | -0.36 (0) | 4.07 |
| 159, 177 | 3.24 (+2.28) | 0 (-0.93) | 1.00 (+0.82) | -0.14 (-0.07) | -0.36 (0) | 3.73 |
| 176, 141 | 1.19 (+0.23) | 1.22 (+0.28) | 1.50 (+1.32) | -0.14 (-0.07) | -0.36 (0) | 3.40 |
| 141, 249 | 0.16 (-0.79) | 0 (-0.93) | 0 (-0.18) | -0.12 (-0.04) | -0.36 (0) | -0.32 |
| The average of all 77 | 0.96 | 0.93 | 0.18 | -0.08 | -0.36 | 1.64 |

On the record: `plot 17, by household: Close to the middle of the town`. The first two lots are alike, on either side of the crossing, and the first in the list wins. Where that should be chance, the project draws a taste for each lot, as a column, as today's generator does.

## A works, finished and stopped

A chapel in three parts: a choir of 8 years, a nave of 14, a tower of 6. The parish wants it while a condition of the times, `piety`, is high and no chapel stands. The first run has turns of 10 years, the second of 5.

```
works 5 'Chapel', 1000 to 1030, finished
  1000  the parish: A place to pray is wanted. Added: compound, works
  1010  the parish: The choir is built, for it is wanted still. Added: choir
  1030  the parish: The nave is built, for it is wanted still. Added: nave
  1030  the parish: The tower is built, for it is wanted still. Added: tower

works 5 'Chapel', 1000 to None, not finished, 1 part(s) to go
  1000  the parish: A place to pray is wanted. Added: compound, works
  1010  the parish: The choir is built, for it is wanted still. Added: choir
  1025  the parish: The nave is built, for it is wanted still. Added: nave
  its ground is kept until 1050; years in hand 3
  yards that stand: 1; that count as a chapel: 0
```

In the second, piety falls after 1025. Nobody drops the works: the want is gone, so nobody goes on. The choir and the nave stand, but do not count as a chapel. When piety is back, so is the want, and they go on where they stopped.

**In the file** a works is one row: title, ground, start, end, maker, cause, the ids of its parts, and `finished`. The rules find nothing wrong in such a town. Today's viewer does not draw the row, but names it on a click. Here the left one was stopped after the choir:

![A finished chapel and an unfinished one, in today's viewer](priory.png)

## The questions of the review

### Does a project read as "who wants what, among which options, and why this one"?

I think so, for the small one: the four parts are four short pieces, and nothing in it is about scoring, acts or reasons. Who wants it stands in the aim, not in the project, so one project can serve a tanner and a parish.

I also went through three of today's in thought:

| Today | As a project | What to watch |
| --- | --- | --- |
| `claim` | As above, with the real plot forms. The bid of a tanner for a house that is lived in is one more option, with its price in a column. Who is bought out wants a home again, and no code says so | A lot that could not be built on is tried again next turn. Today it rests for 40 years. The list of free lots must leave it out (3.7) |
| `cut_lane` | One option for each stretch of ground out of reach. It gives up if the way crosses water | It needs the map of streets, and names it in `reads` |
| `enclose` | One option for each size of ring, its years by its length. `begin` checks that there are two gates, and clears the line. A step is one stretch with its gates | A works has one piece of ground. A wall that the river cuts in two needs two, or a plan that joins them (5.2) |

Finding a place for a church costs much for each site. There the project scores the sites roughly first, and works out the price for the best few only.

### Does the cohort hide anything a single household would need?

No. Each household is somebody of its own, with its means, its craft, its home and a history. The cohort only lets the lots be listed once for all. Each then chooses by itself, the richest first, and may weigh things differently (`weights_for`).

### Are urgencies on one scale?

As far as they can be. Urgency is one over the years they would still wait, so 0.1 can wait ten years. The pack says for each want alone how long people would go on without it, and a larger lack shortens that.

What is not on one scale by nature is the *size* of a lack. A threat at twice its limit, and twice as many people without a church, are both "2" because we say so. No code can tell whether an author chose a patience for its meaning or to get an order.

### Order only, or also how often?

Suppose one more lane is always wanted, and one a turn is enough. The commune would wait 3 years and the ruler 9. Lanes in 100 years:

| | Turns of 5 years: commune, ruler | Turns of 10 years | The ruler's share |
| --- | --- | --- | --- |
| As it is: order only | 20.0, 0 | 10.0, 0 | 0% |
| The same order, and each acts by chance | 16.1, 1.7 | 9.6, 0.3 | 9%, 3% |
| **Each draws his years, and the earliest acts** | 13.2, 4.7 | 7.3, 2.6 | **26%, 26%** |

Today's generator gives the ruler one lane in four, by a number of its own. The last form gives the same from the two patiences, whatever the turn is.

In a turn of 5 years, by that rule, a roof is found in all cases, a lane by the commune in 81%, a market in 39% and a church in 15%. Half of all churches would be founded within 21 years of being wanted.

- **For it:** then the number means what it says. Towns with the same growth do not all found their church in the same year.
- **Against it:** a chance enters what people do. A works that has been begun should not depend on it: once begun, it goes on in every turn in which it is wanted.

### Homes before great works

Twenty households and a chapel want ground in one turn, near the heart:

| | The chapel is from the heart | A home is, on average |
| --- | --- | --- |
| Homes first, as it is | 54 m | 44 m |
| The chapel first | 34 m | 56 m |

So it can be seen, if many come at once. This chapel cannot buy a house. A real one can, and then the difference is what it pays.

### Is the reason a true sentence?

It is taken from the field with the strongest lead. That says "better than elsewhere", and not "good". In a run of 84 households on 85 lots, the leading number was not good in **17 cases**. As built, a sentence is only used if the number lies in the better half of what the field can give. No weaker field takes its place, for it was not that which decided.

| Case, from the run | Leads | As built | Always the plain sentence | Always a comparison |
| --- | --- | --- | --- | --- |
| The first of all, 85 lots | `near.heart` 2.56, `traffic` 0.29 | Close to the middle of the town | The same | Closer to the middle of the town than most free places |
| Two close together | `neighbours` 0.61, `near.heart` 0.59 | Next to others who live here | The same | With more neighbours than most free places |
| The leading field is still bad: 0.27 of 1 | `near.heart` 0.25, `neighbours` 0.07 | A place to live | Close to the middle of the town. **False** | Closer to the middle of the town than most free places |
| One lot left | None | A place to live | The same | The same |

- **Two close together** happened in 7 of 84 cases (the second at more than 0.8 of the first). The sentence is then true, but not the whole truth. I would leave it: two reasons in one sentence is more words for each plot, and `explain` (3.10) can show both.
- **Comparisons are always true** and need no threshold. But every plot then tells of other places that the reader cannot see.
- **"The better half" is only as good as the range of the field.** For the heart it is a walk of some 70 m among ten homes, and 105 m among 150. For traffic it is six who pass. For steepness it is still a slope of 21%, which nobody calls level, so that range must be set better in 3.7.

### Can a project be tested with no town?

Yes. The tests plant numbers for three options on bare land, and look at the table, the choice and the key of the reason. The 41 tests of projects and works take less than two seconds.

### Does one rule by duration serve both a house and a wall?

Yes. What takes no longer than a turn is one act, whole or not at all. What takes longer is a works. A hut of 26 weeks is one act if a turn is a year, and three steps if a turn is a week, with no change to it.

Years count, and never turns. The chapel, by the length of the turn:

| Turn | Wanted for good | Wanted until 1025 |
| --- | --- | --- |
| 1 year | choir 1008, nave 1022, tower 1028 | choir, nave |
| 5 years | 1010, 1025, 1030 | choir, nave |
| 10 years | 1010, 1030, 1030 | choir |
| 30 years | All in 1000, in one act | All |

So a finished works is the same with any turn, and is dated on the next turn. **One that stops is not always the same**: with long turns people look up less often, and a part that was nearly done is not. That cannot be mended without looking more often.

### Is going on weighed fairly against other wants?

Whoever builds has **one crew**. If he wants two works at once, he goes on with the one that has the higher urgency for each year of work left. That order makes him wait the least in all. It is also why what is nearly done is finished first, and it needs no bonus and no number.

An example from the tests: a ruler with 8 years left of a chapel begins to want a wall of 30 years, a little more urgently. He finishes the chapel, and then begins the wall. With 18 years left of the chapel and a more pressing wall, he leaves the chapel, builds the wall, and comes back.

There is no money yet. In phase 7 what is left to *pay* takes the place of the years left, in the same rule. A works is not weighed against homes: they need other hands.

### What may others do with ground that a works has taken?

Nobody builds on it while it is worked on, and for 20 years after. A street may cross it. After that it is free to all, but the works is not gone: it may be taken up again, by its builder or by another. If by then nothing more can be built, it is given up, and begun anew elsewhere. All of this is tested. Each project must ask `works_that_keep`; a check for debug runs finds one that forgot.

Another actor takes a works over when its holder is gone, or has let it stand so long.

### Can a works with an open plan be written in the same contract?

Yes. The toy is stone that is followed from pit to pit: each step weighs the eight places round the last pit, and the works takes only the ground it has reached. With turns of 1, 5 and 10 years it digs the same five pits. It writes three more methods: which parts could be next, when it is done, and how much it thinks is left.

## Where the sketch was wrong

- **A step is not a method but a small project.** So it is weighed and given a reason by the same code.
- **A stretch of wall is a wall.** So "no wall stands" was false after the first stretch, and its builders would have stopped there. `none_stands` now leaves out what belongs to an unfinished works.
- **"What is left to pay" could not go into the urgency** without an invented number. It goes into the choice between two works of one crew.

## Speed

A choice among 500 free places by eight fields takes 1.6 ms in a town of up to 500 homes. The largest town in the viewer has 982 plots over its whole history, so I expect some 2 to 3 s for all its choices. The real plots will cost more, for these are squares on a stand-in. Most of it is reading `neighbours` and `density` again after each claim; without these two it is 0.3 ms. It grows with the town: 4.5 ms on average up to 3,000 homes.
