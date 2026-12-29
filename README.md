# River town

Grows a town over centuries, as a stack of dated maps. The scenario decides which kind, by naming a site, a culture and a context:

| | At a river crossing | On a coast |
| --- | --- | --- |
| **North-west Europe, 1000 to 1750** | `rivertown` | `harbour` |
| **North Africa, 800 to 1900** | `medina` | `medina-harbour` |
| **A Roman town, then north-west Europe, 50 to 1750** | `roman-grid` | |

    pip install -r requirements.txt
    python generate.py 3                 # one town, written to web/town-3.json
    python generate.py 3 --river 150     # the same seed with the river moved 150 m
    python generate.py 3 --tilt 90       # the same land, with its rock layers rising towards the east (compass bearing)
    python generate.py 7 --at-least 200 --reroll   # the first town from seed 7 on with 200 households or more at the end
    python generate.py 3 --scenario scenarios/rivertown.toml   # read the town's settings from a scenario file
    python generate.py 9 --scenario scenarios/medina.toml      # another culture: a North African medina, 800 to 1900
    python generate.py 3 --scenario scenarios/harbour.toml     # another site: the river-town people on a coast
    python generate.py 47 --scenario scenarios/roman-grid.toml # one people after another: a Roman grid, given up and settled again
    python -m http.server -d web         # then open http://localhost:8000

`web/3d.html` shows the same towns as a 3D model you can zoom, pan and turn (it loads three.js from a CDN). Pick a building style: pitched roofs, the map's colours, a white clay model, or colour by age. Open a town directly with `3d.html?town=harrowbridge`.

To show a new town in the viewers, add its file name to `TOWNS` near the top of the script in `web/index.html` and `web/3d.html`.

| File | What it does |
| --- | --- |
| `generate.py` | The command line: grows one town from a seed and a scenario, and writes it to `web/` |
| `rivertown/land.py` | The recipe for each kind of site: height, water, rock, flood land, where a town would start, and what nature does to the ground, such as the shore the sea takes. Agents ask every kind the same questions (`slope`, `wet`, `side`, `route`) |
| `rivertown/roads.py` | Places on the map edge, and the tracks worn between them |
| `rivertown/town.py` | Households, trades, compounds, lanes, traffic, the turn by turn loop, and the check on a finished map |
| `rivertown/plots.py` | The plot forms, long strips or courtyard plots, and how a house stands on each; the checks on plots, streets and lanes |
| `rivertown/events.py` | The verbs events are made of (`stronghold`, `enclose`, `market_street`...), when an event may happen, and the checks on the scenario's events |
| `rivertown/roles.py` | What a feature can be to the rest of the town (`apart`, `enclosed`, `shops`, `trade`) |
| `rivertown/shore.py` | The town on a changing coast: quays, the landing in use, and how well each way in serves the town |
| `rivertown/losses.py` | What becomes of a town when ground goes from under it: streets, houses, the wall, the market, the heart |
| `rivertown/plan.py` | Towns laid out in one act: a grid of streets (`lay_grid`) and a wall round it (`wall_grid`) |
| `rivertown/past.py` | What one people leaves to the next: a town that empties (`dwindle`), ruins, old streets and walls, and the change of hands (`succeed`) |
| `rivertown/shapes.py` | Small helpers for shapes, shared by the town and its events |
| `rivertown/fields.py` | The named quantities agents read about a place (`nearness`, `traffic`, `flood`...), the weighted score, and land value |
| `rivertown/people.py` | A people: all their tables, what is drawn for them in this town, and when they held the place |
| `rivertown/layers.py` | Eras: what each layer sets, when it reaches this town, and the value of a setting at a date |
| `rivertown/outside.py` | The events and layers of the site and of a context, which stay when one people follows another |
| `rivertown/mechanisms.py` | Which words and settings each part of the generator needs, and when it is on |
| `rivertown/export.py` | Woods and fields, and the plain data file: one JSON record per line |
| `scenarios/*.toml` | The five scenarios. Each names a site, a culture and a context, and holds what is about that town alone: map size, name, the years of storms and earthquakes |
| `scenarios/sites/` | `river`, `dry-valley` and `harbour`: the land, its climate and rock, and what water and earthquakes do to a town |
| `scenarios/contexts/` | `medieval-europe`, `medieval-maghreb` and `roman-west`: the first and last year, and what comes from outside: trade, conquest, plague, the end of an empire |
| `scenarios/cultures/` | `northwest-europe`, `maghreb` and `roman`: growth, plots, what each agent looks for, eras, materials, names and events, and at the end what these people do at a river or on a coast. Change them without touching code |
| `scenarios/traditions/` | What several cultures share: `islamic-town` (mosques, bathhouses, funduqs) and `waterside` (merchants, fishers, shipwrights) |
| `tests/` | Rules every town must obey, small towns that take seconds, tests of the loader and of the guide to the format, a check on which code may read the scenario, and a measure of whether agents stand where they want to (`tests/sense.py`). `pip install -r requirements-dev.txt`, then `pytest`, or `pytest --full` |
| `rivertown/scenario.py` | Puts a scenario together from its parts, and stops on names it does not know |

A scenario's own lines go on top of its parts, a site, a culture and a context (the years, and what comes from outside); no two parts may set the same thing. A culture can be tried on any site.
**To write a culture, a context, a site or a scenario of your own, read [the scenario format](docs/scenario-format.md)**: how the parts combine, a small culture to start from, and every key, word, field and verb. How the generator works is in [docs/how-it-works.md](docs/how-it-works.md).
Its forms, `[on.river]` or `[on.sea]`, apply where the land offers that. On land it was not written for, you get a warning and a town. What a site does not have is refused by name: `downstream` in a scenario on a coast stops the run and says that it needs a river.

Houses are timber, stone or brick, in shares set by the rock nearby and how far it must be carted, the date, and what the household can pay.
To try other mixes, change `[rock]` in the site or `[materials.*]` in the culture; `--tilt` moves the outcrops without touching the land.

Households take the places that score best. What they look for is a list of weights in `[agents.household.needs]`: make `flood` more negative, say, and fewer houses stand on flood land.
How large a town gets depends on its seed (`max_houses`) and its story: a market or a bridge draws people, and a plague may leave it smaller for good.

Each household has means, from poor to rich. The rich take dear land in clean air and the poor what is left (`lean`), so the town sorts itself.
What makes land dear is in `[land_value]`; the viewer can colour the town by it, and by any other field listed under `[[maps]]`.

An agent with `project = "plot"` is a trade: a `share` of the households, with needs of their own. Tanners want water below the town, dyers water near the centre,
smiths a busy road with room around it. What a trade gives off (`emits`), such as `nuisance`, lowers the value of the land around it. Copy a table under a new name to add another.

An agent with `project = "compound"` takes one large plot, puts its buildings on it and keeps the rest open. The church is one, described wholly in `[agents.church]`:
when it comes, how big its yard and buildings are, how many plots it may buy to make room, and the field it gives off (`sanctity`) that keeps the next church in another part of town.
Copy that table under a new name to add another kind, such as a hospital.

The same code grows a different kind of town from `scenarios/cultures/maghreb.toml`. Its `[plots]` have `form = "courtyards"`: compact plots, wall to wall, with the house round an open court.
In `[lanes.closed]`, households lay out dead-end lanes behind the streets, because they weigh `privacy`; `share` sets how many lanes are closed, and leaving the table out gives none.
An agent with `project = "shop"` is a trade that rents small shops along the market street, or in the yard of a compound with the role `shops`, each going to the trade it suits best.
What is known about the real towns, from which sources, and what the scenario leaves out is in the [research note](ideas/research/medina-research.md).

On a coast the town starts at the best place to land: sheltered, near deep water, with dry level ground behind. Nothing else is placed; the hall, the market and the trades find their own spots.
The coast changes too. In about half the histories the harbour silts up: the shore moves out, the quay may be left dry, and trade falls or a new quay is built. Storms wreck the lowest houses. In a few towns the sea takes a strip of shore for good, with its streets and houses; “What is gone” shows it under the water.
Merchants who find the waterfront full buy plots there from poorer households, who move elsewhere or leave: any trade can do so, with `buys` in its table.
In the north-west the merchants may also push the waterfront out themselves. What is known about real harbours is in the [harbour note](ideas/research/harbour-research.md).

Eras are `[[layers]]` in the scenario: masonry, brick, higher houses, a market in plots, growing trade, cannon. Each has a start and changes some of the `[settings]`,
and reaches a town up to `spread` years early or late, depending on the seed. Years are written only in the scenario and its parts: add 300 to all of them and the same town grows 300 years later.

Events are `[[events]]` in the scenario: conditions under `when`, and under `do` the verbs that carry it out, such as `enclose` or `damage`.
None has to happen, so one town keeps its wall, another never had one, and some lose a third of their people to plague. `odds` is the share of towns an event can reach at all,
`chance` how likely it is each turn, and `spread` how far its years move from town to town. To add a flood or a raid, add a table; the verbs and their parameters are in [the guide](docs/scenario-format.md#verbs).

One people can follow another in the same place. A scenario lists those who come later under `[[then]]`, each a scenario or culture of its own with `changes` on top, and an event with the verb `succeed` hands the town over.
Land, streets, plots and ruins stay; everything about how people live changes. In `roman-grid`, a planned town empties after 400 and is settled again about 950 by the people of the river town.
They follow old paving because it is easy going, take stone from ruins, and may mend the old wall. How much of the grid comes back differs from town to town, from about a quarter to 60% of its streets.
In the viewer, “People” colours the town by who made what, and “What is gone” draws the lost streets. What is known about real towns with this history is in the [Roman note](ideas/research/roman-research.md).

Every record has a start, an end, a maker and a cause, and `replaces` lists what it took over from.
Nothing is deleted: a year on the slider is just a filter on those dates.

## Ideas

The thinking behind this demo, and where it could go:

- [Settlement generator: a world made of maps](ideas/settlement-generator.md), which this demo starts to build
- [Generalizing the river town](ideas/generalizing-the-generator.md): more agents, other cultures and periods, other terrain and resources
- [A North African medina](ideas/research/medina-research.md): the research behind the second scenario
- [Two harbours](ideas/research/harbour-research.md): the research behind the two coastal scenarios
- [A Roman grid and the town after it](ideas/research/roman-research.md): the research behind the scenario in which one people follows another
- [Procedural dungeon generator: vision and MVP](ideas/dungeon-generator.md), the underground idea it grew from
