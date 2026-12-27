# How the river town generator works

## Overview

The generator grows one invented town at a river crossing. It runs from the year 1000 to 1750 in 5-year steps, then writes everything it ever built to one JSON file. Each record in that file has a start and an end date. The browser viewer shows any year by filtering the records on those dates.

The code has two layers that change at very different speeds:

- **Slow maps** (`land.py`): height, river, rock, flood land and the ford. They are made once from the seed and never change during the run.
- **Fast maps** (`town.py`, `roads.py`): roads, plots, buildings, the hall, market, wall and gates. Households, a ruler and accidents add and remove these every step.

Three rules hold the design together:

1. **Nothing is deleted.** Removing a feature sets its `end` year and a `why`. A successor lists what it took over from in `replaces`. The full history is always in the record.
2. **Agents ask questions; they don't read arrays.** Town code calls `land.slope(x, y)`, `land.wet(x, y)`, `land.bank(x, y)` and `land.route(a, b, cost)` rather than poking the grids.
3. **Every feature carries a maker and a cause.** The maker is one of `travellers`, `household`, `households together`, `ruler` or `accident`. The cause is a plain-English reason that the viewer shows when you click.

**Seeds and determinism.** Each part draws from its own random stream, `default_rng([seed, k])`: k = 1 for hills, 2 for the river, 3 for names and outside places, 5 for the town, 9 for woods and fields. Because the hills and river use separate streams, `--river 150` moves the river while keeping the same hill noise.

**Rejection.** Some histories make a dull or broken town. At the end of a run, `Town.check()` raises `Reject` with a reason. `generate.py --reroll` then tries the next seed until one passes.

## Architecture

`Town` in `town.py` owns the run: it calls `roads.py` once for the first roads, asks `Land` questions throughout, and holds every feature in one list. `export.py` turns that list into a file, and the viewer reads only the file.

![Module architecture: generate.py drives Town; Town uses roads.py, Land and the data files; export.py writes the JSON that the viewer reads](architecture.svg)

The Python side and the browser side share nothing but the JSON format, so either can be replaced on its own.

**The data model.** `Town.f` is a single append-only list of feature dicts. `add()` stamps each new feature with `id` (its index), `kind`, `start = current year`, `end = None`, `maker`, `cause` and its Shapely geometry. `close()` sets `end` and `why`. Working state sits beside the list: `plots` (live plots by id), `roads` (live roads), `slots` (candidate plots along every road), and grids rebuilt by `survey()`: `far` (walking distance to the heart), `road_d` (distance to a road) and `roadmask`.

| Module | Main pieces | Role |
| --- | --- | --- |
| [`generate.py`](../generate.py) | argument parsing, reroll loop | Entry point: build a `Town`, run it, export it, print the event log |
| [`rivertown/land.py`](../rivertown/land.py) | `Land`, `noise`, `cell`, `xy` | Static terrain and the question methods agents use |
| [`rivertown/roads.py`](../rivertown/roads.py) | `destinations`, `tracks`, `smooth` | Outside places and the first road network; shared line smoothing |
| [`rivertown/town.py`](../rivertown/town.py) | `Town`, `Frame`, `Reject`, `big` | The time loop, households, events, traffic, lanes and checks |
| [`rivertown/export.py`](../rivertown/export.py) | `countryside`, `export` | Woods and fields, then the JSON file |
| [`web/index.html`](../web/index.html) | `prepare`, `draw`, `look` | Loads a town file and draws any year |

## Simulation pipeline

A run has three phases: set up the land and the first roads, loop over 151 time steps, then check the result.

### Setup (`Town.__init__`)

1. **Land.** `Land(seed, river_shift)` builds the river, height, slope, rock, flood land, woodland and a travel-cost grid. It then picks the best place to ford the river.
2. **Name.** A first part (Harrow, Mill, Stan…) plus a second part (ford, wade, bridge, hythe), from `data/names.json`.
3. **Outside places.** `roads.destinations` puts up to six named places on the map edge. They alternate between the two banks, sit at least 420 m apart and at least 70 m from the river, and favour low ground. Each gets a traffic weight between 0.5 and 1.6.
4. **Through roads.** `roads.tracks` wears tracks between every pair of places (see [Key algorithms](#through-roads-as-desire-lines-roadstracks)). These become roads made by `travellers`, each with a `through` traffic value.
5. **The heart.** `pick_heart` samples points along the roads within 260 m of the ford and at least 45 m from the water. It picks the one with the most through traffic, least slope, dry ground and a bonus for being near the bluff. The heart is where households walk to, and where the market will go.

### The time loop (`Town.run`, every 5 years)

1. **Set a growth goal.** The target number of plots follows a logistic curve: `5 + 430 / (1 + exp(-(t - 1300) / 78))`. After the wall comes down the goal rises by up to 95 more.
2. **Age the town.** Rebuild burnt plots, wear out old houses, fill back yards, split and merge plots.
3. **Maybe fire one event.** Each eligible event has a 40% chance per step; at most one fires per step.
4. **Abandon empty lanes** every 15 years.
5. **Re-survey** walking distances if any road changed.
6. **Settle households.** `want = goal - plots ± 1`. Settle up to 22 on the best free slots. If that fills less than 75% of the need, cut up to three new lanes, re-survey, and settle up to 14 more each time. Anything still unmet settles on poorer ground with a lower score threshold.
7. **Re-survey and count traffic.** A full survey every 10 years, or whenever roads changed; traffic every step.

### Events

Events live in `data/events.json`. Each needs a minimum year and a minimum number of houses. Some need another event to have happened at least 60 years earlier. The code for each is a method `do_<id>` on `Town`.

| Event | Earliest | Houses | After | What the code does |
| --- | --- | --- | --- | --- |
| hall | 1060 | 10 | | Ruler builds a ten-sided enclosure with a keep, great hall and stables on high ground 85–220 m from the heart, plus a road up to it |
| market | 1120 | 28 | | Clears a lens-shaped market place along the heart road and lays new plot slots around its edge |
| bridge | 1170 | 55 | | Adds a bridge at the ford; through traffic on roads within 60 m rises 35% |
| wall | 1230 | 120 | | Wraps the core plots, market and hall in a wall; gates where busy roads cross it, posterns on lanes |
| fire | 1410 | 200 | wall | Burns a wind-stretched patch of the walled town; timber always burns, stone 55% of the time |
| unwall | 1590 | 280 | fire | Closes the wall and gates; the wall line becomes a ring street with fresh frontage |

### Checks (`Town.check`)

A finished history is rejected if any of these fail:

- All six events happened.
- At least 260 plots stand at the end.
- Between 12% and 80% of houses were outside the wall when it came down.
- No lane crosses open water.
- The fire burnt at least 25 houses.

## Key algorithms

Most of the behaviour comes from a few ideas used over and over: least-cost paths on a grid, scored greedy choices, and geometry clipping with Shapely.

### Terrain and river (`land.py`)

The map is 1500 × 1100 m, sampled on 5 m cells (300 × 220).

- **River.** A centre line made from three sine waves of different frequency, running across the map either horizontally or vertically (40% chance). Its width wobbles around 24 m. Distance to the river, `river_d`, is computed for every cell.
- **Height.** Smoothed random noise at 190, 85 and 35 m scales, multiplied by a factor that grows with distance from the river. The valley floor is flat and the hills rise away from the water. A Gaussian bump 150–210 m from the river adds one bluff, a spot a ruler would want.
- **Rock.** Two tilted planes at about 13 m and 29 m cut the height into three layers. The viewer calls them clay, limestone and sandstone.
- **Flood land.** Cells below 4.6 m and within 200 m of the river.
- **Travel cost.** `1 + min((13 · slope)², 60) + 1.6 · flood`. Water costs 500, map edges cost more, and the whole grid is multiplied by noise so the going is never uniform.
- **The ford.** Candidate points along the middle of the river are scored on river width, slope and wetness 40, 80 and 130 m out on both banks, distance from the map centre, and distance from the bluff (best near 190 m). The winner's cells get cost 4 instead of 500, so routes cross there.

### Through roads as desire lines (`roads.tracks`)

Tracks form the way paths do across a field: later travellers follow worn ground.

1. Rank every pair of outside places by `weight_a × weight_b`, times 1.6 if they are on opposite banks and 0.5 if not.
2. For each pair, busiest first, find the least-cost route over the cost grid. Cells used by an earlier route cost only 30%, so routes merge into shared trunks.
3. Build a graph of cell-to-cell steps, summing traffic on each edge. Remove the long side of tiny triangles.
4. Walk the graph between junctions and ends to get polylines. Each polyline's `through` value is the median traffic along it.
5. Smooth each line: resample to 5 m spacing, Gaussian-filter it, and pin the ends by reflection.

### Roads and plot slots

`add_road` cuts each line into segments of about 110 m. Each segment becomes one road record, so traffic and paving can differ along a street.

`make_slots` lines both sides of the segment with candidate plots. Each has a frontage of 7–12.5 m, a depth of 28–44 m and a 4.2 m setback. A slot is a `Frame`: a quadrilateral with front corners and back corners, addressed by (u, v) where u runs along the street and v runs back from it. Houses, yards and splits are all boxes in (u, v), so they bend with curving streets.

### Walking distance (`survey`)

The town keeps a walking-cost grid: base cost × 5 + 4, plus 25 on plots, 1 on road cells and 4000 on a standing wall. A minimum-cost-path search (`MCP_Geometric`) from the heart gives `far`, the walking distance from every cell to the heart. A distance transform gives `road_d`, the distance to the nearest road. The survey reruns whenever roads change.

### Where households settle (`score`, `settle`, `claim`)

Every free slot gets a score:

```math
v = 3.2\,e^{-far/reach} - \frac{far}{480} + 0.4\ln(1 + flow) - 9\max(0, slope - 0.06) - 1.1\,wet + 0.5\,j
```

Here reach = 80 + 6√(number of plots), so the town's pull spreads as it grows, and j is a random jitter. Bonuses: +1.6 on the ring street, +0.22 per neighbour within 26 m (up to 3), +0.45 inside a standing wall and −0.25 outside it.

`settle` takes slots in score order above a threshold (0.95 normally, −0.2 as a last resort). `claim` subtracts everything in the way from the slot: other plots, the river, roads, the market, the hall and the wall's no-build strip. It accepts the slot only if the largest remaining piece keeps at least half its area (and 90 m²) and still touches the street. A failed slot is skipped for 40 years.

### Houses and ageing (`build`, `age`)

- **Material.** The chance of stone rises from 0 in 1180 to at most 75% by 1880, more near the heart, with a bonus when rebuilding after the fire.
- **Shape.** A house fills the front 8–13.5 m of the plot. Central houses sit on the street line with no side gaps; outer ones are set back.
- **Floors.** 1 to 3, more likely near the heart and after 1250.
- **Life.** Timber lasts 45–130 years, stone 140–320.
- **When a house wears out**, it is pulled down. A wide central plot may then split in two (more likely as the town fills). After 1330 there is a 22% chance it merges with a neighbour on the same street if their frontages touch. Otherwise it is rebuilt on the same plot.
- **Back yards** fill with a workshop or store once a plot is 50 years old, more often near the heart.

### Traffic and paving (`traffic`)

Every plot traces its walking route to the heart. Each road's flow is 0.22 × the median walkers on its cells, plus its through traffic scaled up over time (`1 + (t - 1000) / 350`). Flow above 5, 14 and 30 raises the road's grade to 1, 2 and 3. Grade only goes up, and the viewer draws higher grades wider.

### New lanes (`lane`)

When good frontage runs out, households cut a lane into the deepest unreached land:

1. Score every cell: far from any road (more than 44 m, capped at 80), but with a short walk from its nearest road to the heart. It must be dry, flat and at least 55 m from the river, and not by the hall. Inside a standing wall counts for more.
2. From the best cell, run a least-cost search that avoids existing plots. Join to the nearest road and, if one is close in the opposite direction, to that one too, making a through lane.
3. Smooth the line, clear plots in its way, and add it as a road. Its maker is `household` early on, later `households together` or sometimes `ruler`.
4. Mark a 28 m radius around the start so the next lane goes elsewhere.

Lanes that nobody builds on and nobody walks are abandoned after 55 years.

### Clearing ground (`clear`)

When the ruler or a new lane needs land, `clear` trims each plot it touches. A plot that loses its house or too much area is closed. One that survives keeps a history of its earlier shapes in `was`, so the viewer can draw the old outline for earlier years.

### The wall, the fire and the ring street

- **Wall.** Take the plots on the heart's bank whose walking distance is within the 84th percentile, plus the market, a 70 m circle round the heart, and the hall if within 130 m. Buffer out by 125 m and back in by 103 m to get a smooth hull. Simplify it to points every 46 m and cut it at the river. Each road crossing becomes a gate, at least 45 m apart. The busiest are named after the outside place in that direction ("Oxley Gate"); the rest are posterns.
- **Fire.** Pick a wind direction and a start among the densest 25 houses inside the wall. The burn zone is an ellipse stretched 2.4× downwind and covers about 30% of the walled houses. The scar stays visible for 25 years, and each burnt plot has a 35% chance per step of being rebuilt.
- **Ring street.** When the wall comes down, its line is smoothed into a `ring` road. Plots along it score +1.6, which fills the old wall line with new houses.

## Output and browser viewer

The finished town is a plain JSON array with one record per line, so any front end can read it without Python. The viewer is a single HTML file that draws those records on a canvas for whatever year the slider shows.

### The export (`export.py`)

`export` also works out the countryside, which the simulation never touches:

- **Woods.** Trees are sampled every 13 m where the `wood` noise is high. The town's farming reach is `150 + 21√(most plots so far)` metres from the heart, growing each decade. A tree is cleared in the decade that reach passes it (steep ground counts as 1.7× farther), or when a plot, road, hall, market or wall covers it.
- **Fields.** Voronoi cells on a jittered 118 m grid, shrunk and cut away from the river and through roads. A field appears when the farming reach passes it. It ends when buildings cover more than 22% of it, or when the wall encloses it. Ploughed strips run down the slope.

Records in the file, in order:

| Kind | What it holds |
| --- | --- |
| `meta` | Town name, seed, map size, years, the heart, the event log, the outside places |
| `grid` | Height (×10, integers), rock layer and flood flag, downsampled to 10 m cells |
| `contour` | Contour lines every 4 m |
| `river` | River outline polygons |
| `trees` | One flat list of x, y, year-cleared triples |
| `field` | Field polygons with start, end, wet flag and strip angle |
| everything else | Each road, plot, building, hall, market, bridge, wall, gate, postern and fire record from the simulation |

Each simulation record keeps `id`, `kind`, `start`, `end`, `maker`, `cause`, `why`, `replaces` and kind-specific fields such as `material`, `floors`, `grade`, `through` and `hist` (traffic every 50 years). Features made and unmade in the same step are dropped, and any `replaces` that pointed at them is rewired to what they replaced.

### The viewer (`web/index.html`)

The viewer is one file with no build step. It fetches a town file, indexes the records by kind and id, and redraws the canvas whenever the year, view or layers change.

- **Time.** A record is drawn when `start <= year < end`. Roads draw at the width of their grade for that year. Plots trimmed by `clear` draw their older `was` outline for earlier years.
- **Layers.** Hills, rock, flood land, woods and fields, plots, houses, walls and gates, names, traffic, colour by age, and what is gone. Colour by age follows each plot's `replaces` chain back to its first ancestor.
- **History of a spot.** Clicking hit-tests every record ever made at that point and lists them in date order, with cause, maker and why it ended. Clicking an entry jumps to its year.
- **Playback.** Play steps 5 years every 110 ms; the arrow buttons jump between events. Event names are marked under the slider.
- **Towns.** The list of files is the `TOWNS` constant near the top of the script. A new town file from `generate.py` (named `town-<seed>.json`) only shows up once it is added there.

## Extension points, tunable parameters and caveats

The three files in `rivertown/data/` change a town without code changes. Most other numbers are constants in the Python.

### `rules.json`

| Key | Value | Effect |
| --- | --- | --- |
| `start`, `end`, `step` | 1000, 1750, 5 | Years simulated and the step size |
| `max_houses` | 430 | Height of the logistic growth curve |
| `growth_mid` | 1300 | Year of fastest growth |
| `growth_width` | 78 | How spread out growth is, in years |
| `plot_width` | 7–12.5 m | Frontage of a new plot slot |
| `plot_depth` | 28–44 m | Depth of a new plot slot |
| `through_weight` | 1.0 | How much outside traffic counts toward a road's flow |
| `timber_life` | 45–130 years | Lifespan of a timber house |
| `stone_life` | 140–320 years | Lifespan of a stone house |

### `events.json` and `names.json`

- **Events.** You can change an event's `earliest`, `needs.houses`, `after`, `title` and `cause` freely. A new event needs a matching `do_<id>` method on `Town` that returns a one-line note for the log.
- **Names.** `town_a` and `town_b` combine into the town's name; `place` supplies the outside places.

### Caveats

- **The checks assume all six events.** `check()` reads values set by `do_unwall` and `do_fire`. Removing either event from `events.json` will fail with an error rather than a clean rejection.
- **Some logic matches on text.** `abandon` keeps any road whose cause contains "hall", so rewording that cause changes behaviour.
- **Map size is fixed.** `W`, `H` and the 5 m cell size are module constants in `land.py`. Many distances in the code (260 m to the heart, 420 m between places, the wall buffers) assume this scale.
- **Rejection is common.** A seed can fail on a small fire, too few plots, or a wall in the wrong place. Use `--reroll` rather than expecting every seed to work.
- **Cost.** Each survey runs a full-grid least-cost search and a distance transform on 66,000 cells, and traffic traces one path per plot every step. This is the slow part of a run.
- **The viewer's town list is manual.** New output files must be added to `TOWNS` in `web/index.html`.
