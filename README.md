# River town

Grows a town at a river crossing over centuries, as a stack of dated maps. The scenario decides which kind: a river town from 1000 to 1750, or a North African medina from 800 to 1900.

    pip install -r requirements.txt
    python generate.py 3                 # one town, written to web/town-3.json
    python generate.py 3 --river 150     # the same seed with the river moved 150 m
    python generate.py 3 --tilt 90       # the same land, with its rock layers rising towards the east (compass bearing)
    python generate.py 7 --reroll        # skip histories that fail the checks, and say why
    python generate.py 3 --scenario scenarios/rivertown.toml   # read the town's settings from a scenario file
    python generate.py 9 --scenario scenarios/medina.toml      # another culture: a North African medina, 800 to 1900
    python -m http.server -d web         # then open http://localhost:8000

To show a new town in the viewer, add its file name to `TOWNS` near the top of the script in `web/index.html`.

| File | What it does |
| --- | --- |
| `generate.py` | The command line: grows one town from a seed and a scenario, and writes it to `web/` |
| `rivertown/land.py` | Map size, height, river, rock, flood land, the best crossing, which way the river runs. Agents ask it questions (`slope`, `wet`, `bank`, `sources`, `route`) |
| `rivertown/roads.py` | Places on the map edge, and the tracks worn between them |
| `rivertown/town.py` | Households, trades, compounds, lanes, traffic, the turn by turn loop, and the checks on a finished history |
| `rivertown/plots.py` | The plot forms, long strips or courtyard plots, and how a house stands on each; the checks on plots, streets and lanes |
| `rivertown/events.py` | The verbs events are made of (`stronghold`, `enclose`, `market_street`...), when an event may happen, and the checks on the scenario's events |
| `rivertown/shapes.py` | Small helpers for shapes, shared by the town and its events |
| `rivertown/fields.py` | The named quantities agents read about a place (`nearness`, `traffic`, `flood`...), the weighted score, and land value |
| `rivertown/layers.py` | Eras: what each layer sets, when it reaches this town, and the value of a setting at a date |
| `rivertown/export.py` | Woods and fields, and the plain data file: one JSON record per line |
| `scenarios/rivertown.toml` | The scenario: map size, dates, growth, plot sizes, what each agent looks for, eras, rock layers, building materials, names and events. Change it without touching code |
| `scenarios/medina.toml` | A second scenario: courtyard houses, dead-end lanes and a street of small shops, modelled on Fez and Tunis |
| `rivertown/scenario.py` | Reads a scenario file, and stops on names it does not know |

Houses are timber, stone or brick, in shares set by the rock nearby and how far it must be carted, the date, and what the household can pay.
To try other mixes, change `[rock]` and `[materials.*]` in the scenario; `--tilt` moves the outcrops without touching the land.

Households take the places that score best. What they look for is a list of weights in `[agents.household.needs]`: make `flood` more negative, say, and fewer houses stand on flood land.
How large a town gets depends on its seed (`max_houses`) and its story: a market or a bridge draws people, and a plague may leave it smaller for good.

Each household has means, from poor to rich. The rich take dear land in clean air and the poor what is left (`lean`), so the town sorts itself.
What makes land dear is in `[land_value]`; the viewer can colour the town by it, and by any other field listed under `[[maps]]`.

An agent with `project = "plot"` is a trade: a `share` of the households, with needs of their own. Tanners want water below the town, dyers water near the centre,
smiths a busy road with room around it. What a trade gives off (`emits`), such as `nuisance`, lowers the value of the land around it. Copy a table under a new name to add another.

An agent with `project = "compound"` takes one large plot, puts its buildings on it and keeps the rest open. The church is one, described wholly in `[agents.church]`:
when it comes, how big its yard and buildings are, how many plots it may buy to make room, and the field it gives off (`sanctity`) that keeps the next church in another part of town.
Copy that table under a new name to add another kind, such as a hospital.

The same code grows a different kind of town from `scenarios/medina.toml`. Its `[plots]` have `form = "courtyards"`: compact plots, wall to wall, with the house round an open court.
In `[lanes.closed]`, households lay out dead-end lanes behind the streets, because they weigh `privacy`; `share` sets how many lanes are closed, and leaving the table out gives none.
An agent with `project = "shop"` is a trade that rents small shops along the market street, each going to the trade it suits best.
What is known about the real towns, from which sources, and what the scenario leaves out is in the [research note](ideas/medina-research.md).

Eras are `[[layers]]` in the scenario: masonry, brick, higher houses, a market in plots, growing trade, cannon. Each has a start and changes some of the `[settings]`,
and reaches a town up to `spread` years early or late, depending on the seed. Years are written only in the scenario: add 300 to all of them and the same town grows 300 years later.

Events are `[[events]]` in the scenario: conditions under `when`, and under `do` the verbs that carry it out, such as `enclose` or `damage`.
None has to happen, so one town keeps its wall, another never had one, and some lose a third of their people to plague. `odds` is the share of towns an event can reach at all,
`chance` how likely it is each turn, and `spread` how far its years move from town to town. To add a flood or a raid, add a table; the verbs and their parameters are listed above the first event.

Every record has a start, an end, a maker and a cause, and `replaces` lists what it took over from.
Nothing is deleted: a year on the slider is just a filter on those dates.

## Ideas

The thinking behind this demo, and where it could go:

- [Settlement generator: a world made of maps](ideas/settlement-generator.md), which this demo starts to build
- [Generalizing the river town](ideas/generalizing-the-generator.md): more agents, other cultures and periods, other terrain and resources
- [A North African medina](ideas/medina-research.md): the research behind the second scenario
- [Procedural dungeon generator: vision and MVP](ideas/dungeon-generator.md), the underground idea it grew from
