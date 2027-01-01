# Decisions

Decisions about what the project is and what towns should be like. One row each, oldest first. Who: **user**, **coordinator**, or the agent of an early build step (**step N**).

On Jan 1, 2027 the user threw out all code and began a clean redesign (row 399). Rows about the code, its architecture, the data format, tools and the old plan of work were removed, and so were rows about how a town is modelled: its parts, its actors, its turns and its records. The rows that stay keep their numbers and their words, so some still name files, verbs or phases of the old code; read those as history. The file before this is in git, at commit `7c23839`.

| # | Date | Who | Decision | Why |
| --- | --- | --- | --- | --- |
| 1 | 2026-12-26 | user | Regional-level maps are out of scope for this project | Keep the project to one town at a time |
| 15 | 2026-12-26 | user | Rock effect is "clear but shared": rock, haul distance, date and wealth all count; every town stays mixed | Visible geology without uniform towns |
| 47 | 2026-12-26 | user | Each era reaches a town earlier or later depending on the seed | Variety between towns |
| 49 | 2026-12-26 | user | All events are optional, including hall, market, bridge, wall, fire and wall removal; `check()` no longer requires any | Variety in generated towns is desirable |
| 76 | 2026-12-26 | user | River town event rates are "mostly familiar": hall, market, bridge about 9 in 10, wall 3 in 4, fire 2 in 3, plague half | Most towns still read as river towns |
| 77 | 2026-12-26 | user | Final size varies by seed and by history: market, bridge and hall draw people, a plague can leave a town smaller for good; roughly 200 to 600 houses | Different histories should end differently |
| 79 | 2026-12-26 | user | The step 8 courtyard culture is modelled on a real one, researched and cited | More instructive than an invented one |
| 176 | 2026-12-27 | user | Clear, flexible code comes before speed: only clean-ups that keep it as simple are taken, and larger speed-ups are not planned | The generator will keep growing and changing, and no big gain is in sight |
| 178 | 2026-12-27 | user | The caravan city gets a Central Asian culture of its own, researched first, not the Maghreb culture with changes | A people should be modelled on its own sources |
| 180 | 2026-12-27 | user | Tests put first: small scenarios for new behaviour, tests that enforce the structure, and rules every town obeys. None run on GitHub | The highest value for the work ahead; changes rows 174 and 175 |
| 183 | 2026-12-27 | user | The data model and architecture are at an early stage. The goal is to keep towns interesting and varied, not to lock in today's results | Abstractions are still being found, and towns should go on gaining features |
| 184 | 2026-12-27 | user | A good town has a plan that makes sense and tells a story, or several. That its history can be read in the plan is welcome but emergent, never tuned for | What matters most is sense and story |
| 185 | 2026-12-27 | coordinator | Sense is tested against chance; story and variety go in a report that a person looks at, without thresholds; each measure is first tried on dull towns. See `planning/what-makes-a-good-town.md` | A threshold would become the goal, and several likely measures could not tell dull towns from real ones |
| 194 | 2026-12-27 | user | Model cause and effect: nature does not choose what it destroys or spares, not even the market or the hall. This replaces the idea that an event picks among the pieces of shore a site offers | What the town does about a loss is the story |
| 195 | 2026-12-27 | user | Towns may fail; a small or deserted end is a valid history | There is no reason in advance to rule it out |
| 196 | 2026-12-27 | coordinator | Proposed: a town's size follows from what it lives on, and a lost building is rebuilt if its reason and the means are still there. A step of its own between sprints 1a and 1b. See `planning/cause-and-effect.md` | Today a market's households stay when the market goes, so a loss would have no effect |
| 198 | 2026-12-27 | user | Whether a town grows or fails depends on its context as well: pressure of people outside, trade, and politics. A plague lowers the pressure; a capital keeps it high; the end of Rome lowers all three | What a town can support says nothing about whether anyone will come |
| 335 | 2026-12-28 | coordinator | No odds, chances, lengths or widths were changed to get more or fewer losses in towns | How often the sea hits a town is a result, not a target |
| 350 | 2026-12-28 | user | For the redesign: today's towns may be lost (the same seed may grow another town). A non-programmer need not be able to write a whole culture. Growing a town in the browser is not a goal | Answers to the questions in `docs/redesign/README.md` |
| 352 | 2026-12-28 | user | In the redesign, what nature does is chance (a storm), and what people do comes out of the town, though pressures from outside may count (a new market). A date given for something people do is the exception | Answer to question 2 of `docs/redesign/README.md`. It is "cause and effect, not steering" applied to dates |
| 354 | 2026-12-28 | user | Cultures and scenarios will be written by an LLM. That non-programmers can write them is not a goal. The format should be what is clearest and most efficient for an LLM to work with | The user, on asking for the plan |
| 366 | 2026-12-28 | coordinator | Open, for the user, before phase 7 of the redesign: rows 76 and 77 set how often towns get a hall, a market, a wall, a fire and a plague, and how large they end. Once such things have causes, these are results. Keeping them would mean tuning causes to a rate | Row 335, and the principle of cause and effect |
| 399 | 2027-01-01 | user | A clean redesign. All code, front end and back end, is thrown out, with every decision about code, implementation and architecture. The research on cultures and building, the notes on the concept, and decisions that are not about code are kept | The ideas are worth pursuing, but the architecture was not right from the ground up |
