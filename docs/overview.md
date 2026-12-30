# The code base in three pages

A first step for someone new to the code. It gives the shape of the whole, so the rest makes sense. The
full guide is [how-it-works.md](how-it-works.md). Why the design is as it is: [`docs/redesign/`](redesign/README.md).

## What it does

The generator grows one invented town over centuries. It might begin at a ford in the year 1000 and become a
walled market town by 1750. The result is **a stack of dated maps**. Every road, plot, house, wall and quay
is a *record* with a start year and, once it is gone, an end year. Nothing is ever erased. Every record also
says who made it, why, and what it replaced. So any house can answer "why are you here?".

A town is grown from a **scenario**, made of three parts:

- a **site**: the land, such as a river valley, a coast or an oasis;
- a **culture**: the people who build, with their materials, trades, wants and ways;
- a **context**: the times and the world outside, such as trade that rises, a plague, an army about.

The parts are Python modules in `packs/`, written by a language model. The engine that grows any town is
`townkit/`. A town is saved as one JSON file, which the viewers in `web/` draw.

```
python -m townkit try rivertown --seeds 1-3      # grow three towns, and say what came of them
python -m townkit look rivertown --seed 1        # a picture, to looks/
python -m townkit explain rivertown --seed 1 --id 51   # why this thing stands here
```

There is also an older generator in `rivertown/`, driven by TOML. It is kept only as a measure, to compare the
new towns against, and goes away at the end of the plan. Leave it alone.

## The one idea

The whole engine runs on one idea: **somebody wants something, weighs the options, and acts.**

- Households want a home. The parish wants a church when people live far from one. The ruler wants a wall
  once the town is large enough. Travellers want a way round when the sea takes the road.
- Each want has a **cause** (what is lacking in the town now) and a **patience** (how long they would put up
  with it). From these comes how soon they get round to it.
- When they do, a **project** lists the options, such as every free plot. It scores each option by
  **fields**: numbers for each place, such as how near the heart, how steep, how busy the street. Each field
  has a **weight**. The best option is carried out in one **act**, which leaves records and a reason.

Two other movers act on the town, and they do not choose:

- **Nature** (silt, the sea, an earthquake) sees only the ground.
- **The times** (newcomers, the plague, trade) bring people and change conditions.

People then respond to whatever is left. Nobody writes code for "after a storm". The storm takes the shore.
Then households without a home want one, and the commune wants its street back.

## The layers

```
packs/            sites, cultures, traditions, contexts, scenarios   (what a town is made of)
  │  imports only ↓
townkit/author/   the vocabulary a pack may use, and the commands try, look, explain, check, describe
townkit/common/   what every town has: households, plots, lanes, walls, quays, fires, plague...
townkit/model/    actors, causes, wants, projects, works over years, the times, the turn
townkit/ground/   maps of the land, features (fords, shores), fields, processes of nature
townkit/kernel/   records, the world, acts, history, views, chance, parameters, the saved file
```

Each layer imports only those below it, and `tests/kernel/test_structure.py` holds that. The kernel and the
ground know nothing of towns: no word such as *house* or *street* may appear in them. A pack imports only
`townkit.author` and other packs.

| Layer | Size | What to read first |
| --- | --- | --- |
| `kernel/` | ~2,500 lines | `records.py`, `world.py`, `change.py` |
| `ground/` | ~2,000 | `ground.py`, `site.py`, `field.py` |
| `model/` | ~2,700 | `turn.py` (the whole turn), `actors.py`, `pursue.py` |
| `common/` | ~10,900 | `kinds.py` (the kinds of record), `households.py`, `take_plot.py` |
| `author/` | ~3,700 | `__init__.py` (the vocabulary), `trial.py` (`try`) |
| `packs/` | ~4,700 | `tests/author/hamlet.py` first: a whole small pack, made to be copied |

`common/` is half the engine. It is a flat set of behaviours that meet through shared fields. That is where
most of the faults so far have come from: two behaviours that each made sense, and did not suit each other.

## Five rules the code keeps

1. **One way in, one way out.** All reads go through `world.ask`; all changes go through an act
   (`with world.act(...) as tx:`). An act is done whole or undone whole. So the history is complete,
   cached views stay correct, and a project can give up halfway.
2. **Nothing is erased.** Ending a thing sets its end year. A changed shape keeps the old one in `was`.
3. **Chance belongs to a name.** Every random draw comes from `world.rng(owner, purpose)`. Adding one house
   or event moves no other draw. So two versions of the code can be compared house by house, and a refactor
   is checked by showing the towns come out byte for byte the same. The other side: renaming an actor
   changes the town.
4. **Parts talk through the town.** A site, a culture and a context never name each other's contents. A
   culture asks `site.has(FLOW)`, never "is this the river site". What one part provides and another
   requires is a *capability*, checked before a town is grown.
5. **Every judgement is a named number.** Numbers are parameters with a unit and a meaning, marked
   `guess(...)` or `source(...)`. `describe --guesses` lists every guess a town is grown from.

## One turn

A turn is five years. `Run.turn` in `townkit/model/turn.py`:

```
the times set this year's conditions
nature acts on the ground; fire and wear act on what is built; the times bring their shocks
people look round: one view of the town for everyone this turn
every actor's aims are checked: which causes hold now? Those are this turn's wants
works begun earlier go on (a wall, a bridge, a keep, built in parts over years)
each other want draws how long it waits, by its urgency; those that fall in this turn are pursued
```

To pursue a want: list options, score them by fields × weights, take the best, act. If the act finds it
cannot be done, all of it is undone and the next best is tried. The field that set the choice apart becomes
the reason on the record: *"Nearness on foot to the middle of the town: 58 of 100, average 1.9"*.

## What a pack looks like

```python
HOME = TakePlot(
    form=Strips(width=guess((7, 12)), depth=guess((28, 44))),
    house=BuildHouse(form=FrontHouse(), materials=(TIMBER,), because="Built again on the same plot"),
    needs={"near.heart": guess(3.2), "walk.heart": guess(-10.0), "steepness": guess(-9.0)},
    because="Room for one more house",
)

def culture(site: Site) -> Culture:
    c = Culture(name="ford_people", materials=(TIMBER,), worn="Worn out and pulled down")
    c.add(Households(name="household", title="household", home=HOME, crafts=(fisher(site),)))
    return c

scenario = Scenario(name="Hamlet", site=river.green_valley(), context=context, peoples=(culture,),
                    size=MapSize(width=1100, height=800, cell=5), first=1000, last=1100, turn=5)
```

A culture is a function handed the site, so what fits only some lands stands under `if site.has(...)`. A
culture whose logic differs, not only its numbers, writes a class of its own with `townkit.author.making`.
The Maghreb's dead-end alleys, in `packs/cultures/maghreb/dead_ends.py`, are the example.

## How you know it works

- `pytest`: the quick set, a few minutes. `pytest --full` grows whole towns as well.
- `ruff format && ruff check && pyright`: clean, for `townkit/`, `packs/` and their tests.
- **The town rules** (`tests/rules.py`, also run by `try`): plots do not overlap, nothing stands in water,
  every house has a way out, every wall has gates. They read the saved file, so they judge both generators.
- **The kept towns** (`python tools/compare.py --new`): three small towns that must not change unless you
  meant them to.
- **Look at the maps.** A town can pass every test and still look wrong.

## Where to go next

- [how-it-works.md](how-it-works.md): the full guide, with the data structures, the algorithms and recipes
  for common changes.
- `tests/author/hamlet.py`: the pattern pack. Then `packs/cultures/northwest_europe.py`, a whole culture.
- `DECISIONS.md`: what the project is and is not, with who decided and why. Short, and binding.
- `planning/redesign-plan.md`: the plan of work, and the handoff notes for whoever takes the next phase.
