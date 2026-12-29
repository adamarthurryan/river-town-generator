# Phase 2: the ground and the river site

No review is held here. The next stop is R3.a, in phase 3. This page shows what the phase built.

![Four lands, a row for each: height, flood land, rock, wood, regions, cost of going](lands.png)

Two green valleys (1500 by 1100 m) and two dry ones (1100 by 800 m). White arrows show which way the river runs, a red line with a loop is the ford, where the town starts, a triangle is the bluff, and yellow dots are the ways in.

**What is built**

- `townkit/ground/`: the maps of a land and what follows from them, the questions one can ask, features (crossing, flow, shore, bluff), how the ground moves, ways and what they cost, and what every site must give.
- `packs/sites/river.py`: the first real pack. One class, `RiverValley`, and two sets of numbers, `green_valley()` and `dry_valley()`. It is the pattern for the next site.

**Beside the old land**

Every map is the same to the last bit, for seeds 1 to 8 of `rivertown` and `medina`, as it is and with five settings of `--river` and `--tilt`. So are the ford, the river, its direction, the start and the bluff. `tests/packs/test_river_as_before.py` holds this. The ways in are found by a new rule (task 2.4), and are other places than before on most seeds.

**What the pictures show, and the old land has too**

- The map of water and the outline of the river differ by up to 4 m on a bank, 8.4 m in all.
- Flood land ends 200 m from the river, and the wood thickens at 260 m. Both show as lines that follow the river (dry 5).
- Inside a bend the slopes meet in a crease, for height goes by the distance to the river.
- A dry valley has as much wood as a green one. The climate changes no map.

**Not there yet**: what nature does (3.5), fields that belong to one land (3.1), tracks (3.6), the land rows of the saved file (3.11), the harbour (5.6), the earthquake of the dry valley (5.4).

**To draw them again**

    python planning/reviews/phase-2/draw_lands.py
    python planning/reviews/phase-2/draw_lands.py out.png green 3 --wide 2      # one land, larger
