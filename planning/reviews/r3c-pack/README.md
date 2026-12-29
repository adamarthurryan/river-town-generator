# R3.c: the pack, as a model writes it

**Held Dec 29, 2026.** Question 1 was answered in another way: what decided is always recorded, as data, and named by what was measured, so no test of truth is needed (row 389). So what this page says of the general sentence is how it was then. Questions 2 and 3: yes (rows 390, 391).

For the design review after task 3.11 of `planning/redesign-plan.md`. A pack is the description of a site, a culture or a context. The first real ones were written by a fresh agent that saw only the printed vocabulary, the small example and the old data, and none of the code. Its own log is [author-log.md](author-log.md). Every number here comes from [trials.py](trials.py) or from that log.

In one paragraph: **it worked.** Three files were written before anything was checked, and the first check found nothing wrong. What went wrong later was not the writing but the meaning: two words were understood otherwise than they work. The commands that show a town brought both to light. The gaps the author named are mended, but for two that are choices for you.

## For you to decide

| # | Question | Recommended |
| --- | --- | --- |
| 1 | **How is the reason for a house worded?** At R3.a you agreed to this rule: take what set the place apart most, and say it only if it is true of the place; else give a general sentence. In six real towns 31% of the homes then say only "Room for one more house along the street". Shall the next strongest true reason speak instead? | **Yes, if it weighed at least half as much as the strongest.** The general sentence falls from 31% to 9%, and the reasons that hardly counted stay out. It changes what was agreed (row 383), so it is not built. [More](#1-how-the-reason-is-worded) |
| 2 | **May a pack say "only where"?** A tanner must be by the water, and would then rather be downstream. Now all wishes are added up, so enough of one makes up for the lack of another. | **Yes: a least value for a wish, such as "within some 50 m of the water".** To be built with the crafts, task 4.2. The other way is to raise a number until it seldom goes wrong, as was done here. [More](#2-only-where) |
| 3 | **Is this the format for all packs to come?** | **Yes, as it stands.** Nothing the author met asks for another one. Much cannot be said yet, such as lanes, churches or the plague, but that is what phases 4 and 5 add |

### 1. How the reason is worded

Six towns, 1,488 homes. How many get the general sentence:

| Rule | Seed 1 | 2 | 3 | 4 | 5 | 6 | All |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **As built:** the strongest reason, if true | 247 | 10 | 38 | 44 | 81 | 34 | 454 (31%) |
| **The strongest that is true**, however weak | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **The middle way:** the same, if at least half as strong as the strongest | 105 | 0 | 22 | 0 | 9 | 0 | 136 (9%) |

The strength of a reason is how much it lifted this place above the average free place. In most of the 454 homes the strongest was the walk to the middle: shorter than from other free places, and still long. So "a short walk" would be false.

**Where another reason tells something useful:**

| Home | Strongest, but not true | Next that is true | Its sentence |
| --- | --- | --- | --- |
| Seed 1, plot 933, 1345 | Walk, 0.66 (10 minutes) | Neighbours, 0.65 | "Next to other houses" |
| Seed 2, plot 254, 1175 | Walk, 0.72 (5 minutes) | Dry ground, 0.71 | "A spot that stays dry" |
| Seed 4, plot 116, 1090 | Nearness, 1.24 | Walk, 1.16 (1 minute) | "A short walk from where travellers stop" |

**Where it misleads:**

| Home | Strongest, but not true | Next that is true | Why it misleads |
| --- | --- | --- | --- |
| Seed 1, plot 271, 1180 | Walk, 1.20 | Dry ground, 0.27 (22%) | Most free places there are dry. It played almost no part |
| Seed 1, plot 325, 1200 | Walk, 0.94 | Dry ground, 0.27 (29%) | The same |
| Seed 1, plot 253, 1170 | Walk, 1.19 | Neighbours, 0.44 (37%) | It has neighbours, but came for the walk |

If the strongest true reason always spoke, 136 homes would be given one that weighed less than half of what decided. The middle way leaves out just those. The half is a guess: a round number between the two groups above.

A fourth rule was tried: to measure a place against the best tenth of all places, and not against all. It makes "Next to other houses" the reason of 877 homes in 1,488, for among good places only small things differ. Not recommended.

**What it costs:** a few lines where the sentence is chosen, and the text of `explain`. Records and towns stay the same, but for their sentences.

### 2. Only where

The author gave the tanner the old numbers. In seeds 1 and 2 tanners then settled on a hill 600 m from the river, with the sentence "Downstream". The wish to be downstream made up for the lack of water. The author then raised the wish for water from 2.4 to 5.0. That works in the towns that were looked at, and nothing promises it for the next land.

A least value would read like this (the form is a sketch):

```python
needs={"water": guess(2.4), "flow.below": guess(1.2)},
only_where={"water": at_least(0.3)},
```

If no place is good enough, the tanner finds none and does not come, which is a fair history. `explain` can say it. The danger is that it becomes a way to steer: a list of conditions until only one place is left. So it should be for what a thing cannot do without, and `try` should say how often nobody found a place.

## The questions of this review

**Could the pack be written from `describe` and the example alone?** Yes. `check` and pyright were clean at the first try; only four lines were too long, and `describe` now names the limit. But a pack that passes is not yet a pack that makes sense. Three numbers and several sentences were changed after `try`, `look` and `explain` had shown what came of them.

**Does each message say what to do next?** Yes, in all seven cases [below](#six-mistakes-one-at-a-time). Two are not perfect. If a misspelt word also has a sentence, one slip gives two messages; the second now says where to mend it. And number 4 speaks the language of code (`tuple[float, float]`), which suits a model.

**Is anything said twice?** Yes, a little. Material, house form and the wish for flat, dry ground stand in the home of the household and again in the tanner's. A shared constant in the pack would do for the numbers. With three or four crafts (task 4.2) it is worth another look, and not before.

**Is anything about one thing in two places?** One: ground that floods. Homes know it as `flood` (0 to 2), the heart as `wet` (0 or 1). When the author mended it for the homes, the heart stayed behind in a wet meadow. One name for both would have saved a round. Left for task 4.3, which looks at centres again.

**What did the author get wrong, and would better words have stopped it?**

| What | Would better words have stopped it? | Now |
| --- | --- | --- |
| Took `near.heart` for the main pull. It fades within a few minutes' walk, and `walk.heart` does the rest | Yes | **Mended:** `describe` gives the reach of each field in metres |
| Took `flow.below` for a place on the bank. It holds far from the water too | Yes | **Mended** in words. The lack behind it is question 2 |
| Left out the sentence for the walk, as the example did, so 329 of 343 homes had the general one | Yes | **Mended:** the example has it, and `try` names a field that decided and has no sentence |
| Wrote conditions that nothing reads, and heard of it only after growing a town | Yes | **Mended:** `check` says so in a note, which is no mistake |
| Copied "There was room here", which is no fact | In part: the example said it | **Mended** in the example. No tool can tell whether a sentence is true |
| Gave a path outside the project, and was told that the file is not known | Yes | **Mended:** the message says which paths will do, and what to do |
| Had to write a special scenario to see where a tanner would live | Yes | **Mended:** `--as tanner` for `try`, `look` and `explain` |

**Left as it is:** the general sentence (question 1), "only where" (question 2), and `flood` beside `wet`.

## The culture, whole

`packs/cultures/northwest_europe.py`. `guess` marks a number without a source.

```python
"""The people of north-west Europe in a small town, made for the years 1000 to 1750.

They build in timber, on long strips of land with the short side on the street.

The numbers come from the old generator, `scenarios/cultures/northwest-europe.toml`. That file names no source
for any of them, so all are guesses here too.
"""

from townkit.author import (
    CROSSING,
    FLOW,
    BuildHouse,
    Craft,
    Culture,
    FindHeart,
    FrontHouse,
    Households,
    Material,
    Site,
    Strips,
    TakePlot,
    Wayfarers,
    WearRoad,
    guess,
)

TIMBER = Material(name="timber", lasts=guess((45, 130)), left=guess((10, 60)))

STRIPS = Strips(width=guess((7, 12.5)), depth=guess((28, 44)))

HOME = TakePlot(
    form=STRIPS,
    house=BuildHouse(form=FrontHouse(), material="timber", because="Built again on the same plot"),
    needs={
        "near.heart": guess(3.2),
        "walk.heart": guess(-10.0),
        "traffic": guess(0.4),
        "steepness": guess(-9.0),
        # The old number is -1.1. With it whole hamlets stood on land that floods, with dry land 100 m on.
        "flood": guess(-2.0),
        "neighbours": guess(0.22),
        "taste": guess(0.5),
    },
    because="Room for one more house along the street",
    because_of={
        "near.heart": "Close to where travellers stop",
        "walk.heart": "A short walk from where travellers stop",
        "flood": "A spot that stays dry",
        "neighbours": "Next to other houses",
    },
)


def tanner(site: Site) -> Craft:
    """Where water runs, the tanners keep below the town, for they foul it."""
    needs = {
        # The old number is 2.4. With it some went far from the river, only to be downstream.
        "water": guess(5.0),
        "near.heart": guess(1.5),
        "walk.heart": guess(-8.0),
        "steepness": guess(-9.0),
        "flood": guess(-0.2),
        "taste": guess(0.3),
    }
    because_of = {
        "water": "By the water that hides need",
        "near.heart": "Close to where travellers stop",
        "walk.heart": "A short walk from where travellers stop",
    }
    if site.has(FLOW):
        needs["flow.below"] = guess(1.2)
        because_of["flow.below"] = "Downstream, where they foul the water for fewer people"
    return Craft(
        name="tanner",
        title="Tanner",
        home=TakePlot(
            form=STRIPS,
            house=BuildHouse(
                form=FrontHouse(),
                material="timber",
                use="tannery",
                because="Built again on the same plot, for the same work",
                when_new="A tannery for a new tanner",
                when_changed="Turned into a tannery by who moved in",
            ),
            needs=needs,
            because="Room for a tan yard",
            because_of=because_of,
        ),
    )


def culture(site: Site) -> Culture:
    c = Culture(name="northwest_europe", materials=(TIMBER,), worn="Worn out and pulled down")
    halt = "Travellers rest here, near the crossing" if site.has(CROSSING) else "Travellers rest here"
    c.add(
        Wayfarers(
            name="travellers",
            title="travellers",
            nearby=(
                "Saltmere",
                "Highfold",
                "Corran",
                "Westerby",
                "Dunmoor",
                "Ashwick",
                "Tolland",
                "Fenmarch",
                "Grayholt",
                "Pellow",
                "Ironside",
                "Larkham",
                "Oxley",
                "Skarn",
                "Netherby",
            ),
            way=WearRoad(because="The easiest way from {one} to {other}"),
            # The usual -2.2 left some hearts in a wet meadow, with the houses on dry land beyond.
            halt=FindHeart(
                because=halt,
                needs={"wet": guess(-4.0)},
                because_of={"wet": "Travellers rest here, on dry ground"},
            ),
        ),
        Households(
            name="household",
            title="household",
            home=HOME,
            crafts=(tanner(site),),
            few_rich=guess(2.2),
        ),
    )
    return c
```

## The scenario, whole

`packs/scenarios/rivertown.py`. The context is `packs/contexts/medieval_europe.py`, 31 lines.

```python
"""The river town: people of north-west Europe at a ford in a green, wooded valley, from 1000 to 1750."""

from packs.contexts import medieval_europe
from packs.cultures import northwest_europe
from packs.sites import river
from townkit.author import MapSize, Scenario

scenario = Scenario(
    name="River town",
    site=river.green_valley(),
    size=MapSize(width=1500, height=1100, cell=5),
    context=medieval_europe.context,
    peoples=(northwest_europe.culture,),
    first=1000,
    last=1750,
    turn=5,
)
```

`check` says of it, with exit code 0:

```
Nothing is wrong.

Only a note: packs/contexts/medieval_europe.py:10: nobody reads the condition 'trade': no route, shock, aim, project or field. So it does nothing. Leave it if something will read it later. If not, name it where it should count, such as `Route(..., condition="trade")`, or take it out.

Only a note: packs/contexts/medieval_europe.py:17: nobody reads the condition 'wall.worth': no route, shock, aim, project or field. So it does nothing. Leave it if something will read it later. If not, name it where it should count, such as `Route(..., condition="wall.worth")`, or take it out.
```

## Six mistakes, one at a time

Each was planted in a copy of the real packs, and `check` was run on it. The second has two forms: a need that nobody answers, and one that the land cannot answer. In 2b the first message is there only because the island is borrowed from the tests. Told literally:

```
1. A misspelt field
packs/cultures/northwest_europe.py:31: the actor 'northwest_europe.household', the aim 'home': the field 'steepnes' is not known. Did you mean 'steepness'? Fields here: density, flood, flow.below, near.heart, neighbours, steepness, taste, traffic, walk.heart, water

1 mistake. Mend and check again.

2a. A need that nobody here can answer
packs/cultures/northwest_europe.py:75: the actor 'northwest_europe.household', the aim 'home.tanner': the field 'near.trade' needs 'centre.trade' (a place to trade), and nobody here makes one. Leave it out. Fields here: density, flood, flow.below, near.heart, neighbours, steepness, taste, traffic, walk.heart, water

1 mistake. Mend and check again.

2b. A need that the site cannot answer (on the island of the tests)
packs/scenarios/rivertown.py:5: a pack may not import 'tests.ground.hand_made_sites.island'. It may import townkit.author, other packs, typing, and nothing else. Take it out. For all that there is instead: python -m townkit describe

packs/cultures/northwest_europe.py:76: the actor 'northwest_europe.household', the aim 'home.tanner': the field 'flow.below' needs 'feature.flow' (water that runs one way), which the site 'island' does not have. Leave it out, or weigh it only `if site.has(FLOW):`. Fields here: density, flood, near.heart, neighbours, steepness, taste, traffic, walk.heart, water

2 mistakes. Mend and check again.

3. A name used twice
packs/cultures/northwest_europe.py:73: there are two crafts of the actor 'household' with the name 'tanner', the first at packs/cultures/northwest_europe.py:73. Give one of them another

1 mistake. Mend and check again.

4. A number of the wrong kind
packs/cultures/northwest_europe.py:29: Strips.width must be of type tuple[float, float], not 7. Write `(one, two)`

1 mistake. Mend and check again.

5. A missing word
packs/cultures/northwest_europe.py:76: TakePlot needs more than it was given. Missing: because (text)

1 mistake. Mend and check again.

6. An import from outside the vocabulary
packs/contexts/medieval_europe.py:8: a pack may not import 'numpy'. It may import townkit.author, other packs, typing, and nothing else. Take it out. For all that there is instead: python -m townkit describe

1 mistake. Mend and check again.
```

## The vocabulary

[describe.txt](describe.txt) is all that `python -m townkit describe` prints: 304 lines, 3,867 words. That is what an author reads before the first line of a pack, beside the example `tests/author/hamlet.py`. It will grow with each phase. If it doubles, it should be printed by part.
