# River town generator

Grows towns over centuries from TOML data, as a stack of dated maps, and shows them in a web viewer. Every record has a start, an end, a maker, a cause and what it replaced; nothing is erased.

## Run it

    pip install -r requirements.txt                              # Python 3.12 or later
    python generate.py 3                                         # river town, seed 3, to web/town-3.json
    python generate.py 9 --scenario scenarios/medina.toml        # another scenario
    python generate.py 7 --at-least 200 --reroll                 # the next seeds, until a town ends with 200 households or more
    python -m http.server -d web                                 # viewer at http://localhost:8000
    python -m townkit check tests/author/hamlet.py               # new generator: all that is wrong with a scenario, with its line
    python -m townkit describe                                   # new generator: the vocabulary of a pack, as text
    python -m townkit describe --guesses rivertown               # every number a scenario is grown from that is a guess, by its line
    python -m townkit try tests/author/hamlet.py --seeds 1-3     # new generator: what came of a few towns, as text, with the town rules
    python -m townkit look tests/author/hamlet.py --seed 1 --close   # a picture, to looks/. Also --field near.heart, --year 1050
    python -m townkit explain tests/author/hamlet.py --seed 1 --id 51   # why it stands there. Also --at east,south

A town takes from half a minute to two minutes.

    pip install -r requirements-dev.txt
    pytest                                                       # quick set: small towns, the loader, one whole town, the saved towns
    pytest --full                                                # three towns of every scenario as well
    ruff format && ruff check && pyright                         # layout, faults and types, of the new generator only (townkit/, packs/ and their tests)
    python tests/rules.py web/town-3.json                        # the town rules on one saved town
    python tests/sense.py harbour 1-8                            # do agents stand where they want to, better than chance? --dull for the control
    python tests/sense.py medina 1-8 --new                       # the same for a scenario of the new generator, in packs/scenarios/
    python tools/compare.py                                      # regrow the viewer towns, say how they differ from web/ (under 3 min)
    python tools/compare.py medina millford --write              # only these, and save them once the change is explained
    python tools/compare.py --new                                # the small new towns in tests/packs/grown/: how they differ (--write saves)
    python tools/report.py harbour 1-8                           # one page about eight towns, to planning/reports/now/
    python tools/report.py rivertown 1-8 --new                   # the same of the new generator, to rivertown-new.html beside it
    python tools/report.py rivertown 1-8 --quiet                 # the old generator with no events, to lay beside the new

The new generator, for a scenario in `packs/scenarios/` or a file of one's own:

    python -m townkit grow tests/author/hamlet.py --seed 1       # to web/grown/, with viewer pages at http://localhost:8000/grown/

## Where things are

| Path | What |
| --- | --- |
| `docs/scenario-format.md` | The guide to the data: how the parts of a scenario combine, a small culture that grows, every key, word, field and verb. Read before writing a scenario file. `tests/test_guide.py` holds it to the code: a new key, verb or word goes in here too |
| `docs/how-it-works.md` | How the generator works, in full: "Start here" for a new developer, the algorithms, how to change it (section 12), and a critical review of the design (section 13). Read before changing code |
| `docs/redesign/` | The architecture designed again from a blank page: a foundation, three directions, the language, and the format of a pack when a language model writes it. Start with its `README.md`. The plan of work is `planning/redesign-plan.md` |
| `rivertown/` | The code. `town.py` runs the loop, `scenario.py` loads and checks the data, `events.py` holds the verbs. `docs/how-it-works.md` lists every file, in "Modules" |
| `townkit/` | The new generator, being built: the kernel, the ground, the model, what is common to every town, and the vocabulary for packs. Built so far, in `ground/`: the maps, the questions and how ground sinks and rises (`ground.py`), crossings, flows and shores (`features.py`), what every site must give (`site.py`), and ways, their cost and the nearest cells over whole maps (`raster.py`). All of `kernel/`: records (`records.py`), the world and its questions (`world.py`, `ask.py`, `views.py`), change by acts and their history (`change.py`), chance and time, parameters, reasons and capabilities, the saved file and its schema (`export.py`, `schema.py`). The kinds (road, plot, building...) are in `common/kinds.py`. A field (what places are weighed by) is defined in `ground/field.py`; kinds of centre are in `common/centres.py`, and walks, the errands households go on and the traffic in `common/walking.py`; weights, scores and what is held for a turn are in `model/`, and the fields of every town in `common/fields.py`. Who wants what, and how badly, is in `model/actors.py`, `causes.py` and `wants.py`; how they go about it in `projects.py` and `pursue.py`, and what takes longer than a turn in `works.py`; households, and the crafts that newcomers take up by their share and what these give off, are in `common/households.py`; a craft that buys out a household is `Buys` in `common/take_plot.py`. Plots split by heirs, and joined by heirs or by a neighbour of an empty plot, are in `common/split_join.py`; streets nobody uses and plots long empty go back to field by `common/back_to_field.py`. A project's `only_where` (a least value of a field) is in `model/projects.py`. What nature does is a process (`ground/process.py`), what comes from outside is in `model/times.py`, the turn that runs it all is `model/turn.py`, and what becomes of a town when it is hit is in `common/consequences.py`. What a pack imports is `author/`, with the commands `check`, `describe`, `try` (`trial.py`), `look` (drawn by `picture.py`) and `explain`; `tests/author/hamlet.py` is the pattern for a culture, a context and a scenario. Houses age and fall in by `common/wear.py`. How a town begins, with travellers who wear roads and stop where these meet, is in `common/beginning.py`. Lanes cut behind the streets, for the want `frontage` or a craft's own `way`, are in `common/cut_lane.py`; busy streets widened by their traffic in `common/widen_street.py`. What houses are made of is in `common/materials.py`; what a household builds beside its house, in the yard or over the lane, and what a craft builds in its yard with its house (`WorkYard`), in `common/outbuildings.py`. Trade that swells the traffic on the roads is `Context.trade`, read in `common/comers.py`; how a people name a town (`TownName`) is in `author/culture.py`, and what they grow round it (`Farmland`) in `common/countryside.py`. A body founds a compound, such as a church in its yard, when households are unserved, in `common/found_compound.py`. A house with no street in reach that leads out of town wants a way out, which every people's households lay, in `common/way_out.py`: the first of the wants that are always there. Small shops, a row of them along a busy street (a market) or round a yard, and the trades that bid for them, are in `common/shops.py`. What land is worth (`land_value`, weighed from other fields, `centrality` among them) is in `common/land_value.py`; a plot whose house is worn out goes to who outbids the heirs, by their means and `lean`, in `common/change_hands.py`; maps of fields for the viewer, in `common/charts.py`. Courtyard plots, and the house round a court with its door, are in `common/courtyards.py`. What a pack imports to write a project, a cause, a field or a view of its own is `author/making.py`; the first to use it is the dead end of the Maghreb, `packs/cultures/maghreb/dead_ends.py`, tried in `tests/packs/dead_end_town.py`. A town made by hand, `tests/common/hand_made_world.py`, shows how they are used. `planning/reviews/r1c-kernel/README.md` lists every public name. `tests/kernel/test_structure.py` holds who may import what |
| `packs/` | The new generator's sites, cultures, traditions, contexts and scenarios, in Python. So far: `sites/river.py`, the green and the dry river valley, which is the pattern for a new site; and `cultures/northwest_europe.py`, `contexts/medieval_europe.py` and `scenarios/rivertown.py`, the first people that settle there, whole but for great works; and `cultures/maghreb/dead_ends.py`, the first logic of one culture (the rest of the Maghreb comes in 4.9b). A pack imports only `townkit.author` and other packs, and a site also numpy and shapely |
| `scenarios/` | A scenario is a site, a culture and a context (the years, and what comes from outside), with changes on top. A culture has forms for different lands (`[on.sea]`) and may use `traditions/`. The files hold comments only on what is particular to them |
| `tests/` | `rules.py` (what every town must obey), `known.py` (faults in today's towns, and agents that do no better than chance, by name), `sense.py` (agents against chance, of either generator: `--new`), `towns.py` (grows whole and small towns), `test_guide.py` (the guide against the loader), `scenarios/` (small towns, one file for each new behaviour; `test_wall.py` is the pattern). For the new generator: `kernel/`, `ground/`, `model/`, `common/`, and `packs/`, where `test_river_as_before.py` holds the river valleys to those of `rivertown/` until phase 9 (all seeds with `--full`), and `grown/` keeps three small new towns as the measure of what a change did (`test_grown_as_saved.py`) |
| `tools/` | `compare.py` (what a change did to the viewer towns), `viewer-towns.toml` (what made each of them), `report.py` (maps, timelines and chains of a batch of towns on one page) |
| `web/` | The viewers and 17 chosen towns |
| `DECISIONS.md` | Decisions about what the project is and where it goes, with who made each and why. Some 80 rows: read them all |
| `planning/` | Sprint plans, and `what-makes-a-good-town.md` |
| `ideas/` | Later ideas; start with `ideas/backlog.md`. Research notes, with sources marked by how good they are, are in `ideas/research/` |

## State and direction (Dec 29, 2026)

Working: three cultures (north-west Europe, the Maghreb, Rome), three contexts (medieval Europe, medieval Maghreb, the Roman west), three sites (river, dry valley, harbour), two traditions (Islamic town, waterside), five scenarios, one people after another.

**A redesign is under way** (`planning/redesign-plan.md`; start with its section "For whoever starts"). A new generator is built beside this one, in `townkit/` and `packs/`: a kernel, a model of actors, processes and the times, and packs written in Python by a language model. Done so far: phase 1, the kernel (tasks 1.1 to 1.9), with its three reviews held; phase 2, the ground and the river site (tasks 2.1 to 2.5), with pictures in `planning/reviews/phase-2/`. phase 3, the model and a first village (tasks 3.1 to 3.11), with its four reviews held. Phase 4 is done: tasks 4.0 (tools), 4.1 (lanes), 4.2 (crafts, and "only where") 4.3 (walks to each kind of centre, and one field for ground that floods) 4.3b (compounds: a parish founds churches), 4.4 (materials, floors, yards built over, rooms over lanes), 4.5 (land value, the lean of rich and poor, plots that change hands, maps of fields), 4.6 (plots split and joined, empty plots, streets and plots that go back to field) 4.7 (small shops, markets, and the trades that bid for them) 4.8 (courtyard plots, and dead ends with the field `privacy` in `packs/cultures/maghreb/dead_ends.py`, the first logic of one culture, with `townkit.author.making`) 4.9a (north-west Europe in full but for great works: the dyer, the smith and their work yards; trade that swells the traffic on the roads; the name of a town and what is grown round it) 4.9b (the Maghreb pack, its context, the tradition `islamic_town` and the medina, written by two authors; the second is kept), 4.11 (the first want that is always there: a house cut off from the streets that lead out of town wants a way out) and 4.10 (`tests/sense.py --new`: actors against chance in the new towns) are done, and the review of the towns with lanes, R4.a, is held; lanes were mended after it, judged by the lots they would have (row 393). After 4.9b the format was mended (marked numbers in sums, `unserved` and kinds of centre in `describe`, what costs time in `try`) and the towns grow some 20% faster, unchanged. At the end of phase 4 batches of eight river towns and medinas were laid beside the old towns grown without events (`tools/report.py --quiet`): alike in kind but for fewer lanes in the river towns; every agent beats chance, now that a compound is judged against every lot, as in the old tool; and the code is 2.2 times what it replaced, with the packs, so the plan's stop to simplify is for the lead to hold. **Next is 5.1, and phases 5 and 5b without stopping; notes for the user gather in `planning/reviews/phases-4-5/README.md`.** Tasks are done one by one, and work stops at the reviews marked in the plan. `rivertown/` is not changed meanwhile; it is the measure until the last phase. The principles below hold for the new generator too, but "data says what, code says how" now reads: a pack describes, and logic is a class in the pack that owns it.

Sprint 1a is done. Its towns will be replaced, so the user's review of them is skipped. Sprints 1b and 1c are not done as planned: they are phases 7 and 8 of the redesign, and the oasis site of 1c is phase 5b. Their plans stay as the source for those phases.

1. `planning/sprint-1a-cultures-as-parts.md` (done; handover notes stand under each task): tests, compare and report; a people as one object, so that only the loader and `people.py` read scenario data (`tests/test_structure.py`); words and settings declared by what reads them (`rivertown/mechanisms.py`); roles in place of the market and the hall by name (`rivertown/roles.py`); what comes from outside (**context**) split from who builds (**culture**), with events that ask about the town (`rivertown/outside.py`); traditions, and forms for different lands (`scenario.read_people`); trade routes whose weight changes (`roads.lead`, `Town.passing`; no context has any yet); sense against chance (`tests/sense.py`); sites that move their own ground, and nature that does not know the town (`Land.turn`, `Town.nature`, `rivertown/losses.py`); a town that ends small is kept; the guide to the format.
2. `planning/sprint-1b-livelihoods.md`: a town's size follows from what it lives on, losses are rebuilt only for a reason, and towns may fail.
3. `planning/sprint-1c-caravan-city.md`: an oasis, the Silk Road, a Central Asian culture, a caravan city. The research for it is done.

## Principles

- **The model is young.** Change the data format and classes freely. No test holds the old format, or today's towns, in place.
- **Towns should make sense, tell stories and differ from each other.** That history can be read in the plan is welcome but emergent; never tune for it. Turn no measure of story into a target.
- **Cause and effect, not steering.** Nature and trade do not care what they hit; people respond to what is left. A failed town is a valid history. See `planning/cause-and-effect.md` (nature that does not choose is built; the rest is sprint 1b).
- **Clear code before speed.**
- **Data says what, code says how.** No culture's word, material or date in Python. Each verb, field or project declares what it needs, and the loader refuses the rest by name.
- **Parts talk through the town.** Site, context and culture never name each other's contents; they ask about its state. See `planning/parts-and-interfaces.md` (built, but for what an oasis needs).
- **Random draws belong to a named thing** (the seed and its id), so adding one event or layer leaves the dates of the others alone.
- **Research first.** A culture gets a note in `ideas/research/` before its file. Mark guesses as guesses.
- Out of scope: maps of a whole region.

## Working habits

- Tests run by hand, never on GitHub.
- After changing the generator, look at the maps, not only at whether it ran.
- After changing the generator, run `tools/compare.py`. If towns changed on purpose, say why, and refresh `web/` and `tests/known.py` in the same commit.
- `DECISIONS.md` is for decisions about the nature and direction of the project: its aims and principles, the shape of the architecture, what towns should be like, what is in and out of scope. It is short on purpose, and binds whoever works here. Add a row for such a decision (who: `user` or `coordinator`); do not rewrite old rows.
- It is not a log of the work. How a task was done goes in its handover note in the plan. A number or a fact about a culture goes in its pack, with its source or marked as a guess. A rule for the code goes in this file or in the plan's standards. If in doubt whether something is a decision of direction, it is not.
- Write notes and comments in short, plain sentences.
- Update this file when the state or the direction changes.
