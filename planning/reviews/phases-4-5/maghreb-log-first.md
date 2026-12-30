# The Maghreb pack: the log of the first author

Dec 29, 2026. Written by the first author, who read only what the brief names. Nothing was committed.

## The files

- `packs/cultures/maghreb/people.py`: the culture. It uses `dead_ends.py` beside it.
- `packs/traditions/islamic_town.py`: the great mosque, the mosques of the quarters, the bathhouses and the funduqs.
- `packs/contexts/medieval_maghreb.py`: 800 to 1900; trade, materials, floors, joined plots and growth.
- `packs/scenarios/medina.py`: the dry valley of `packs/sites/river.py`, 1100 by 800 m in cells of 4 m, 800 to 1900 in turns of 5 years.

Left out, as the brief says: the suq, the kasbah, the wall, the bridge, the conquest, the plague, the earthquake and the coast.

## What was unclear in `describe` or the example, and what I guessed

- **`unserved(compound, **numbers)`.** It says "the numbers are `serves` and `reach`", with no unit and no default. It does not say whether the want comes when any household is unserved, or only when `serves` of them are. I went by a comment in the north-west European pack ("160 unserved wait 5 / (0.001 x 160) years, and 320 half that"). So I took patience to be the wait of `serves` unserved households, and set it to 5 / (old chance x serves). For the great mosque that gives `serves=100000` and a patience of 0.0125 years. It worked: one great mosque in each town.
- **Which kind of centre a compound is.** `describe` lists five kinds and nothing about making another. A bathhouse is none of them. I tried `CentreKind(name=..., meaning=...)` in the tradition, because it is in `townkit.author` with that signature. `check` took it. I do not know whether that is allowed or an accident.
- **How a tradition gets what is regional.** `describe` says `add_to(c, site)`. The old tradition left the names, the bearing of mosques and the numbers served to the culture. I gave `add_to` keyword arguments for them. I first wrote a dataclass for them, but a pack may not import `dataclasses`.
- **`few_free_places(home, lane, enough=, margin=)`.** I copied `enough=1.0, margin=0.1` from `tests/packs/dead_end_town.py`. I did not see what `enough` does to how often dead ends are laid out. `margin=0` gave 3 more dead ends in one town.
- **The pull of a material.** "Without one, 1." So I made rammed earth have a pull too (1, then 0.6), as the old settings had, and gave stone and brick theirs next to it.
- **`SpanLane.condition`:** "the share of houses that could, given one in a year". I read it as the old `lane.cover_rate`, a share in a year.
- **`CutLane.bend`.** The old `bend = 1.3` is in cells, I think. I used 6.5 m, as `dead_end_town.py` does.
- **How to try a variant of a scenario.** To time one with a project left out, I wrote `changed(medina.scenario, medina.scenario, peoples=(culture,))` and `c.change(people.HOUSE, span_lane=None)`. Both worked; neither is shown anywhere.

## Which word meant something else than I took it for

- **`centre_of=(FAITH, CONGREGATIONAL)`.** I gave the great mosque both kinds, so that it would count as a place to pray too. In one town of three, no great mosque was ever founded, though four neighbourhood mosques were. So a compound of several kinds seems to be served by a centre of any of them. With its own kind alone, every town got one. What showed it: `try` gave `0  townspeople.friday_prayer, by found_compound` for seed 1, twice.
- **The `because` of a project.** "Sentences never given" lists the `because` of every home, every craft and every lane. They are only said where nothing set a place apart, and that is never. So they are not unused, but `try` makes them look so.
- **`Marked`.** `guess(115.0)` is not a number. `guess(a) * b` fails. I had read it as a label on a number.

## What could not be said, and what I did instead

| The old data | What I did |
| --- | --- |
| A bathhouse and the great mosque as centres of their own | `CentreKind` made in the tradition (see above) |
| `[lanes.closed] share = 0.82`, the share of lanes that end blind | Not said. Dead ends are the households' aim and through lanes the commune's. Here 41 to 47 dead ends were laid out to 10 to 22 lanes cut, some 75% |
| The ruler cuts lanes too | Left out: it made the first town take longer than 60 s |
| Rooms over the lanes (`lane.cover_rate`) | `SpanLane` says it, but it cost some 4 s of 60 in the largest town. Left out, with a comment |
| `inside_wall`, `outside_wall`, `weak`, `after_loss`, the suq and its trades, the kasbah, the bridge | Phase 5 |
| `[traffic] through_weight` | Nothing like it in the vocabulary. Left out |
| `stays`, `lane` of the crafts | `Craft(stays=...)` and `way` with `way_margin`. The old margin was 0.6. I set 0, as the river town did, for its reason |
| The old tanner had no weight for floods | I added `flood` -0.3 (and -0.3 for the dyer, -1.1 for the smith), as north-west Europe has. Some still stand where the river floods, by the ford, which Fez's Chouara tannery also does |
| A patience computed from the old chance | `guess(5 / (chance * serves))` in a helper of the tradition, given plain numbers |

## Which messages were enough to mend a fault at once, and which were not

Enough:

- `trial/v.py:1: a pack may not import 'os'. It may import townkit.author, other packs, typing, and nothing else. Take it out.`
- `packs/contexts/medieval_maghreb.py:52: nobody reads the condition 'lane.cover_rate': ... So it does nothing.` It told me what to take out once `SpanLane` was gone.

Not enough:

- `packs/traditions/islamic_town.py:66: TypeError: unsupported operand type(s) for *: 'float' and 'Marked'`. It names the line, but not why a number cannot be computed with, or what to do instead. I found `.value` by poking, and did not use it.
- `packs/traditions/islamic_town.py:230 (called from packs/cultures/maghreb/people.py:367): the project 'found_compound' is a centre of no kind, so nobody can be unserved by it`. It says what is wrong. It does not say what to do: give it a kind, which kinds there are, or that a pack may make one. It also names the project by its class and not by its title (the hammam).

## What I said twice

- `form=COURTYARDS` in every `TakePlot` and in each of the four `FoundCompound`s. `describe` says there is one object for all who settle, yet each must be handed it.
- The house of a craft repeats the house of a household (form, materials, floors).
- `near.heart` and `walk.heart` together in nearly every `needs`, as in the old data.
- `HOME` in each `few_free_places(HOME, ...)`, and again as `weighs_as=HOME`.
- In the culture, the numbers served (115, 260, 190) twice: once marked, as `serves`, and once plain, for the patience.

## How many rounds of `check` and of `try`, and what changed after each

`check`: 3 rounds to clean (the `Marked` arithmetic, then the bathhouse with no kind of centre). It was clean after every change since.

`try`: 4 rounds on the scenario, and some 10 runs of one seed with a part left out, to find the time.

1. Seeds 1 to 3. No great mosque in seed 1; 60 and 64 s. Crafts stood on ground that floods. I gave the great mosque a kind of its own beside `FAITH`, added the ruler's lanes (the old towns have them), and weights for floods.
2. Seeds 1 to 3. Still no great mosque in seed 1; 59 s. The ruler's lanes cost time, so I took them out.
3. Seed 1. With the great mosque's kind alone, it is founded. But 64.5 s.
4. Seeds 1 to 3, with `SpanLane` left out: 59.2, 54.8, 39.7 s. The town rules found nothing.

The trials measured, for seed 1: rooms over lanes some 10% of the time; the commune's lanes 11%; the crafts' own lanes and the bidders a few per cent each. Without the commune's lanes the town became a ribbon along the roads (23% of the ground within 150 m of the heart built over, against 35 to 44%), so they stayed.

## What I would change first

1. **Time.** The largest town takes 59 to 60 s, on the limit, even without rooms over the lanes. Lanes cost most. `try` should say which projects and causes took the time, so an author can choose what to leave out.
2. **Kinds of centre.** Let `describe` say how a compound that is no place to pray, to trade or to rule is still counted as serving people, and how a compound of two kinds is served.
3. **Marked numbers.** Either let them be computed with, or have `check` say "a guess cannot be multiplied; compute with plain numbers inside `guess(...)`".

## The towns

From `try medina --seeds 1-3`. The share on a dead end and the old towns are counted by a script of mine from the saved files: a home is on a dead end if its plot fronts on a road that is a dead end. The old towns are `python generate.py 1-3 --scenario scenarios/medina.toml`, which have the suq, the kasbah, the bridge and the events, and so more people. Their seconds are three grown at once.

| | Seed 1 | Seed 2 | Seed 3 | Old seed 1 | Old seed 2 | Old seed 3 |
| --- | --- | --- | --- | --- | --- | --- |
| Homes | 397 | 380 | 252 | 525 | 499 | 509 |
| On a dead end | 42% | 38% | 45% | 52% | 68% | 57% |
| Crafts (tanners, dyers, smiths) | 28 | 27 | 17 | 36 | 35 | 35 |
| Seconds | 59.2 | 54.8 | 39.7 | 126 | 123 | 121 |
| The rules | nothing | nothing | nothing | not run | not run | not run |
| Compounds (mosques, baths, funduqs) | 10 | 9 | 7 | | | |
| Plot, mean | 127 m2 | 124 m2 | 127 m2 | 135 m2 | 133 m2 | 137 m2 |
| Built within 150 m of the heart | 35% | 44% | 39% | 39% | 46% | 45% |

Fewer homes lie on dead ends than in the old towns. Some 90 to 210 dead ends a town are given up because "the dead end would cut into a plot".
