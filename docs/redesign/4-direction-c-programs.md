# 4. Direction C: cultures as programs

**No data files. A culture is a module, written in a small vocabulary.**

## The idea

A and B both keep two languages: TOML for numbers, Python for logic, and a loader between them that lays tables over each other. C asks whether the second language earns its keep.

Look at what the loader does today. `lay()` merges tables. `apart()` refuses overlaps. `read_people()` picks the forms for this land. `followers()` and `carry_on()` work out what a later people inherits. `before = "wall"` puts one event ahead of another. That is 275 lines that do, by hand and for dicts, what a programming language does already: compose, override, choose by condition, put in order.

In C a culture is code that *builds a description*, using a vocabulary the kernel gives. The model underneath can be A's or B's. It is shown on B's, since that is the one recommended.

```python
# packs/northwest_europe.py
from townkit import Culture, Households, Craft, Body, Strips, needs
from townkit.projects import take_plot, cut_lane, found_compound, enclose
from . import waterside

def culture(site) -> Culture:
    c = Culture('North-west Europe', plots=Strips(width=(7, 12.5), depth=(28, 44)))

    c.add(Households(wants=[take_plot(needs(near_market=4.0, steepness=-9, flood=-3, traffic=0.4))]))

    tanner = Craft('Tanner', share=0.035, emits={'nuisance': (0.6, 45)},
                   wants=[take_plot(needs(water=2.4, near_market=1.5, steepness=-9))])
    if site.has('flow'): tanner.needs(flow_below=1.2)          # a form for the land is an `if`
    if site.has('shore'): tanner.needs(landing=-1.2); waterside.add_to(c)          # a tradition is a function
    c.add(tanner)

    ruler = Body('ruler', one=True)
    ruler.wants(cut_lane(gap=44), standing=0.33)
    ruler.wants(enclose(takes_in=0.9, material='stone'), when=lambda town: town.now('threat') > 0.5 and town.households >= 90)
    c.add(ruler)
    return c
```

The same in TypeScript reads much alike, and the compiler checks every name and every kind of value before anything runs:

```ts
const tanner = craft({ title: 'Tanner', share: 0.035, emits: { nuisance: { strength: 0.6, reach: 45 } },
                       wants: [takePlot({ needs: { water: 2.4, nearMarket: 1.5, steepness: -9 } })] })
if (site.has('flow')) tanner.needs({ flowBelow: 1.2 })      // flowBelow is refused here without the `if`
```

## What changes

| Today, in data and the loader | In C |
| --- | --- |
| `[parts] culture = ...` | `import` |
| A tradition, `uses = [...]` | A function that adds to a culture |
| A form, `[on.sea]` | `if site.has('shore')` |
| `[[then]]` with `changes` | A list of cultures; a change is a line of code after the call |
| `before = "wall"` | The order of the lines |
| `when = { below = { wall.worth = 0.5 } }` | A function of the town |
| A check for every table, with its message | The constructor's own types |
| The guide, held to the loader by a test | Generated from the vocabulary |
| A new kind of logic | Written where it is needed |

## The five cases

**1. The tanner.** Above. About as long as the TOML.

**2. Who cuts a lane.** `ruler.wants(cut_lane(...), standing=0.33)`. A culture with other ideas writes its own project in the same file and hands it over. There is no step between "this needs logic" and writing it.

**3. The wall.** Above. The condition is a function, so it can ask anything the town can answer, with no new condition to register.

**4. The storm.** The site module defines the sea as an actor, in plain code.

**5. The oasis.** One module: the ground, the channels, what nature does. It is what `land.py` is today, without a TOML file beside it that holds six of its numbers.

## For and against

**For**

- **The data and code question is gone.** There is one place for a thing, and its owner decides how much of it is numbers.
- **The loader nearly disappears**, and with it the hardest code to follow in the project.
- **Nothing is ever missing.** Any logic a culture needs can be written on the spot.
- **In TypeScript, the checking is free and exact.** A misspelt field or a need the site cannot answer is an error in the editor.

**Against**

- **Only a programmer can write or change a culture.** Today a scenario file can be read by someone who knows towns and not Python. The research notes and the files are close to each other; in C they drift apart.
- **A program can do anything.** A culture can read the clock, name another culture, or reach past the vocabulary into the kernel. "Parts never name each other's contents" becomes a matter of review, not of a loader that refuses. `tests/test_structure.py` shows how much work it is to hold such a rule on code.
- **Composition loses its guard.** Today two parts that set the same thing are refused, by name (`apart()`). In code the second line silently wins, unless the vocabulary is built to refuse, which is the loader again under another name.
- **A function cannot be shown.** `when = { threat = 0.5 }` can be printed in the viewer, listed in a report, compared between cultures and counted across batches (`tools/report.py` does this now). A `lambda` cannot.
- **In Python the checking is weaker than today's.** The loader's messages ("the fields are: ...") are better than a `TypeError`. Types help only as far as a type checker is run.
- **It invites what the project forbids.** With code at hand, the quickest way to make a town do something is to write it in, for that town. "Never tune for it" is easier to keep when tuning means changing a number that everyone can see.

## Where it fits

C is the right answer to one part of the question and the wrong answer to the whole. The right part: **when a table starts to need conditions, it should become code**, in the pack that owns it, and not grow keys. The foundation and B make that a small step: a want's `when` can be a table or a function; a project is code already.

The wrong part is taking it as the rule. What a culture *is* (who there is, what they want, in what measure) is a description, and descriptions are better as data: they can be read, compared, checked and shown. What a culture *does differently* is logic, and belongs in code. B with packs draws the line there.
