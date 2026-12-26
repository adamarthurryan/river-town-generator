# River town

Grows a town at a river crossing from the year 1000 to 1750, as a stack of dated maps.

    pip install -r requirements.txt
    python generate.py 3                 # one town, written to web/town-3.json
    python generate.py 3 --river 150     # the same seed with the river moved 150 m
    python generate.py 7 --reroll        # skip histories that fail the checks, and say why
    python -m http.server -d web         # then open http://localhost:8000

`web/3d.html` shows the same towns as a 3D model you can zoom, pan and turn (it loads three.js from a CDN). Pick a building style: pitched roofs, the map's colours, a white clay model, or colour by age. Open a town directly with `3d.html?town=harrowbridge`.

To show a new town in the viewers, add its file name to `TOWNS` near the top of the script in `web/index.html` and `web/3d.html`.

| File | What it does |
| --- | --- |
| `rivertown/land.py` | Height, river, rock, flood land, the best crossing. Agents ask it questions (`slope`, `wet`, `bank`, `route`) |
| `rivertown/roads.py` | Places on the map edge, and the tracks worn between them |
| `rivertown/town.py` | Households, the ruler, events, traffic, and the checks that reject a dull history |
| `rivertown/export.py` | Woods and fields, and the plain data file: one JSON record per line |
| `rivertown/data/` | Events, names and growth rules. Change these without touching code |

Every record has a start, an end, a maker and a cause, and `replaces` lists what it took over from.
Nothing is deleted: a year on the slider is just a filter on those dates.

## Ideas

The thinking behind this demo, and where it could go:

- [Settlement generator: a world made of maps](ideas/settlement-generator.md), which this demo starts to build
- [Procedural dungeon generator: vision and MVP](ideas/dungeon-generator.md), the underground idea it grew from
