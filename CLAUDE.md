# River town generator

Grows towns over centuries from TOML data, as a stack of dated maps, and shows them in a web viewer. Every record has a start, an end, a maker, a cause and what it replaced; nothing is erased.

## Run it

    pip install -r requirements.txt                              # Python 3.12 or later
    python generate.py 3                                         # river town, seed 3, to web/town-3.json
    python generate.py 9 --scenario scenarios/medina.toml        # another scenario
    python generate.py 7 --reroll                                # skip histories that fail the checks
    python -m http.server -d web                                 # viewer at http://localhost:8000

A town takes from half a minute to two minutes.

    pip install -r requirements-dev.txt
    pytest                                                       # quick set: small towns, the loader, one whole town, the saved towns
    pytest --full                                                # three towns of every scenario as well
    python tests/rules.py web/town-3.json                        # the town rules on one saved town

## Where things are

| Path | What |
| --- | --- |
| `docs/how-it-works.md` | How the generator works, in full. Read before changing code |
| `rivertown/` | The code. `town.py` runs the loop, `scenario.py` loads and checks the data, `events.py` holds the verbs. `README.md` lists every file |
| `scenarios/` | A scenario is a site plus a culture, with changes on top. The keys are explained in `cultures/northwest-europe.toml` |
| `tests/` | `rules.py` (what every town must obey), `known.py` (faults in today's towns, by name), `towns.py` (grows whole and small towns), `scenarios/` (small towns, one file for each new behaviour; `test_wall.py` is the pattern) |
| `web/` | The viewers and 17 chosen towns |
| `DECISIONS.md` | Every decision, with who made it and why. Read the last 20 rows first |
| `planning/` | Sprint plans, and `what-makes-a-good-town.md` |
| `ideas/` | Research notes (sources marked by how good they are) and later ideas; start with `ideas/backlog.md` |

## State and direction (Dec 27, 2026)

Working: three cultures (north-west Europe, the Maghreb, Rome), two sites (river, harbour), five scenarios, one people after another.

Under way: sprint 1a. Handover notes stand under each finished task. The later sprints are planned; ask before starting them:

1. `planning/sprint-1a-cultures-as-parts.md`: tests (done), then split what happens from outside (**context**) from who builds (**culture**), and stop code reading scenario data from everywhere. Sites also start to move their own ground, and cultures get forms for different lands.
2. `planning/sprint-1b-livelihoods.md`: a town's size follows from what it lives on, losses are rebuilt only for a reason, and towns may fail.
3. `planning/sprint-1c-caravan-city.md`: an oasis, the Silk Road, a Central Asian culture, a caravan city. The research for it is done.

## Principles

- **The model is young.** Change the data format and classes freely. No test holds the old format, or today's towns, in place.
- **Towns should make sense, tell stories and differ from each other.** That history can be read in the plan is welcome but emergent; never tune for it. Turn no measure of story into a target.
- **Cause and effect, not steering.** Nature and trade do not care what they hit; people respond to what is left. A failed town is a valid history. See `planning/cause-and-effect.md` (design, not built).
- **Clear code before speed.**
- **Data says what, code says how.** No culture's word, material or date in Python. Each verb, field or project declares what it needs, and the loader refuses the rest by name.
- **Parts talk through the town.** Site, context and culture never name each other's contents; they ask about its state. See `planning/parts-and-interfaces.md` (design, not built).
- **Random draws belong to a named thing** (the seed and its id), so adding one event or layer leaves the dates of the others alone.
- **Research first.** A culture gets a note in `ideas/` before its file. Mark guesses as guesses.
- Out of scope: maps of a whole region.

## Working habits

- Tests run by hand, never on GitHub.
- After changing the generator, look at the maps, not only at whether it ran.
- Record each decision as a row in `DECISIONS.md` (who: `user` or `coordinator`). Add rows; do not rewrite old ones.
- Write notes and comments in short, plain sentences.
- Update this file when the state or the direction changes.
