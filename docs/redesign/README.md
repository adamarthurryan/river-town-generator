# A redesign from a blank page

Dec 28, 2026. Status: a sketch, for discussion. Nothing here is built, measured or decided. It follows the review in [how-it-works.md, section 13](../how-it-works.md#13-flaws-and-limits).

The question: if the generator were designed again, knowing what the first one taught, what would it look like? The aims, in order:

1. **Coherence.** One underlying logic that shows through everywhere, in the code and in the towns.
2. **Extensibility.** A new culture, site or kind of scenario can bring its own logic, not only its own numbers.
3. **Flexibility.** The logic does not assume one kind of town: one heart, one ruler, one people, one river.

## The problem in one paragraph

Today the rule is "data says what, code says how". Data is modular: a culture is a file, and files combine. Code is not: there is one `Town`, and every culture runs the same code with other numbers. So whenever a culture differs in *logic*, there are two bad choices. Either the logic goes into the shared code, where it sits as an assumption about all towns (the ruler who cuts a quarter of the lanes). Or the data grows a switch for it, and the TOML slowly becomes a poor programming language (`[lanes.closed]`, `only_with`, `title_none`, `[on.sea]`). The line between data and code is in the wrong place: it is drawn by *file type*, when it should be drawn by *who owns the thing*.

## How to read this

| File | What |
| --- | --- |
| [1-foundation.md](1-foundation.md) | The kernel: what any of the directions would stand on. It answers most of the flaws of the review by itself |
| [2-direction-a-packs.md](2-direction-a-packs.md) | **A. Kernel and packs.** Keep today's model. Let a culture or a site bring code as well as data |
| [3-direction-b-actors.md](3-direction-b-actors.md) | **B. Actors and projects.** One model for everything: somebody wants something, weighs the options, and acts |
| [4-direction-c-programs.md](4-direction-c-programs.md) | **C. Cultures as programs.** No data files. A culture is a module written in a small vocabulary |
| [5-language.md](5-language.md) | Python or TypeScript |
| [6-getting-there.md](6-getting-there.md) | How to reach the recommended design from today's code, in steps, and how the planned sprints fit |

Each direction is shown on the same five cases, so they can be laid side by side:

1. **The tanner**: a trade that wants water below the town. Pure numbers.
2. **Who cuts a lane**: households, or a ruler, or the neighbours who close it. Logic that differs by culture.
3. **The town wall**: a large act with a date, a maker and many steps.
4. **A storm takes the shore**: nature, which does not know the town.
5. **An oasis with channels** (sprint 1c): a third kind of site, with water of another kind.

## The three directions at a glance

They are not three answers to one question. They answer two questions:

- **What is the model of behaviour?** A keeps today's (a growth curve, agents, events with verbs). B replaces it with one idea.
- **How is behaviour written down?** A and B use data that names code. C uses code alone.

| | A. Kernel and packs | B. Actors and projects | C. Cultures as programs |
| --- | --- | --- | --- |
| The idea | A small kernel, and packs that plug into fixed places | Every change is somebody's act, chosen among options, for a reason | A culture is a program in a small vocabulary |
| Model of behaviour | As today | New, and uniform | Either; shown on B's |
| A culture is | A folder: TOML, and Python for what differs | A folder: TOML for numbers and words, Python for its projects | A module |
| Culture logic lives | In named strategies, at the places the kernel offers | In projects, which any actor of any culture may hold | In the culture's own code |
| The underlying logic | Parts with contracts | Who, why, where: the same in the engine as on every record | The vocabulary |
| Coherence | Fair. Still three kinds of behaviour, side by side | Strong | As strong as the vocabulary is kept |
| Extensibility | Good where there is a place to plug in; none elsewhere | Good: a new project is a new file | Greatest |
| Flexibility of the model | As today: one heart, steered growth | Several centres, several peoples and growth by cause come out of the model | As B |
| Who can write a culture | Anyone, until logic is needed | Anyone, until a new project is needed | A programmer |
| Risk | Low. The towns stay as they are | Medium. Balance has to be found again | High for the format, and for checking |
| Distance from today | Short | Middle. Sprint 1b goes half the way anyway | Long |

## Recommendation

**The foundation, then B, written down as in A, in Python.**

- The **foundation** is worth doing whatever else is decided. It changes no behaviour, and it turns the blackboard into an interface.
- **B's model** is the one with an underlying logic. And it is already there, half hidden: every record has a *maker* and a *cause*, and the makers of today (`household`, `ruler`, `the parish`, `travellers`, `accident`, `time`) are B's actors. The redesign makes the engine say what the records already say. Sprint 1b (people come for a living and leave when it ends) and sprint 1c (quarters, two peoples in one town) both pull this way, and would otherwise be built against the grain of the growth curve and the single heart.
- **Data for quantities and words, code for decisions**, with the code owned by the pack it belongs to. That is A's way of writing things down, and it keeps what is good today: a scenario can still be read and changed by someone who does not write Python.
- **C** is kept as a way out, not a way in. If the TOML starts to grow conditions again, that table should become code in its pack. The foundation makes this cheap to do one table at a time.
- **Python stays.** The limits found in the review are limits of structure, not of the language, and the geometry library is the dependency that would cost most to replace ([5-language.md](5-language.md)).

## What must survive any redesign

From the review, the things that work:

- Dated records, never deleted, each with a maker and a cause.
- Fields and weights as the way anybody chooses a place.
- A loader that composes parts and refuses what is wrong, by name, before a town is grown.
- Parts that declare what they need.
- The land reports; the town responds.
- Faults of the towns written down, by name.

## Looked at and left

- **A rules engine** ("when this pattern holds, do that"). It makes conditions uniform, but the heart of this generator is *choosing the best place among candidates*, and rules do not say that well. B's "want" is the useful part of a rule; the rest is not needed.
- **An entity-component system**, as in games. Good for many small things that move every frame. A town has few kinds of thing, changes slowly, and lives on geometry, which components do not help with.
- **Grammars and tilings** (shape grammars, wave function collapse). They make plausible plans fast, with no history and no cause. That is the opposite of the aim.
- **Pure event sourcing**, where state is only ever a fold over a log. The foundation takes the useful half (every change is logged, and the log is the history) without the cost of rebuilding state from it.

## Questions, and the user's answers (Dec 28, 2026)

1. **Is losing today's towns acceptable?** Under B the same seed gives another town. *Yes.*
2. **How much may a date come from history, and how much from the town?** Not answered yet: the question was not clear. It is put again below.
3. **Should a non-programmer be able to write a whole culture?** *No.* So C is not ruled out, and the strongest point against it falls away. What still speaks against it stands: parts that overlap are no longer refused, and a function cannot be shown in a report or the viewer. The recommendation holds, but the line moves: where it is in doubt whether something is a table or code, it is code, in the pack that owns it.
4. **Is growing a town in the browser a goal?** *No.* So there is no reason left for TypeScript, and Python stays.

### Question 2, put again

Take the town wall. Today its date is **history's**: the file says "between 1220 and 1450, give or take 80 years, in 78% of towns". The town has little say, beyond having 90 households.

Under B the date could be **the town's**: the ruler builds a wall when raids are common (a condition of the times) and the town is rich enough to pay for one. No year is written anywhere. A poor town never gets a wall; a rich one gets it early.

- History's dates are safe: towns look right for their period. But they are steering, which the project's own principle is against, and every town of a culture does the same things at about the same time.
- The town's dates are cause and effect, and towns differ more. But they have to be balanced, and some will come out wrong for a while: a wall in every town, or in none.

B allows both, event by event. The question is which is the **rule** and which the exception:

- **(a) History by default.** Every event keeps its date. One is moved to a cause only when there is research for the cause.
- **(b) The town by default.** Every event is given a cause, and a date is kept only for what truly comes from outside, such as the plague.
