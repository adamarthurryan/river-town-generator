# River town

Grows a town at a river crossing from the year 1000 to 1750, as a stack of dated maps.

    pip install -r requirements.txt
    python generate.py 3                 # one town, written to web/town-3.json
    python generate.py 3 --river 150     # the same seed with the river moved 150 m
    python generate.py 7 --reroll        # skip histories that fail the checks, and say why
    python generate.py 3 --scenario scenarios/rivertown.toml   # read the town's settings from a scenario file
    python -m http.server -d web         # then open http://localhost:8000

To show a new town in the viewer, add its file name to `TOWNS` near the top of the script in `web/index.html`.

| File | What it does |
| --- | --- |
| `generate.py` | The command line: grows one town from a seed and a scenario, and writes it to `web/` |
| `rivertown/land.py` | Map size, height, river, rock, flood land, the best crossing. Agents ask it questions (`slope`, `wet`, `bank`, `route`) |
| `rivertown/roads.py` | Places on the map edge, and the tracks worn between them |
| `rivertown/town.py` | Households, the ruler, events, traffic, and the checks that reject a dull history |
| `rivertown/export.py` | Woods and fields, and the plain data file: one JSON record per line |
| `scenarios/rivertown.toml` | The scenario: map size, dates, growth, plot sizes, materials, names and events. Change it without touching code |
| `rivertown/scenario.py` | Reads a scenario file |

Every record has a start, an end, a maker and a cause, and `replaces` lists what it took over from.
Nothing is deleted: a year on the slider is just a filter on those dates.

## Ideas

The thinking behind this demo, and where it could go:

- [Settlement generator: a world made of maps](ideas/settlement-generator.md), which this demo starts to build
- [Generalizing the river town](ideas/generalizing-the-generator.md): more agents, other cultures and periods, other terrain and resources
- [Procedural dungeon generator: vision and MVP](ideas/dungeon-generator.md), the underground idea it grew from
