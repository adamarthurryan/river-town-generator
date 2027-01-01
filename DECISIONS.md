# Decisions

Decisions about what the project is and what towns should be like. One row each, oldest first. Who: **user**, **coordinator**, or the agent of an early build step (**step N**).

On Jan 1, 2027 the user threw out all code and began a clean redesign (row 399). Rows about the code, its architecture, the data format, tools and the old plan of work were removed, and so were rows about how a town is modelled: its parts, its actors, its turns and its records. The rows that stay keep their numbers. On the same day the user asked for the words of the old code to be taken out of them, so some rows are shortened; none is changed in what it decides. The file before this is in git, at commit `7c23839`.

| # | Date | Who | Decision | Why |
| --- | --- | --- | --- | --- |
| 49 | 2026-12-26 | user | Nothing in particular has to happen to a map: no feature and no happening is guaranteed. The kind of map, such as a town, is a layer on top of this; in a town, that means not a hall, a market, a bridge, a wall or a fire. Reworded by the user on 2027-01-01, from towns to maps | Variety within maps is what is looked for |
| 176 | 2026-12-27 | user | Clear, flexible code comes before speed. Shortened by the user on 2027-01-01 | The generator will keep growing and changing |
| 180 | 2026-12-27 | user | Unit tests of specific, testable behaviour are desirable. How the generating of maps as a whole is tested is left open. None run on GitHub. Reworded by the user on 2027-01-01 | Small behaviour can be tested surely; how to test generation is not yet known |
| 183 | 2026-12-27 | user | The model and architecture are at an early stage. The goal is interesting and varied maps, not locking in today's results. Reworded by the user on 2027-01-01, from towns to maps | Abstractions are still being found, and maps should go on gaining features |
| 184 | 2026-12-27 | user | It is interesting when a map makes sense and tells a story, or several. It is interesting when its history can be read in it. But that is emergent behaviour, not tuned for. Reworded by the user on 2027-01-01 | What matters most is sense and story |
| 194 | 2026-12-27 | user | Model cause and effect, rather than steering a map's history to fit a narrative. Reworded by the user on 2027-01-01 | What is done about what happens is the story |
| 195 | 2026-12-27 | user | A place may fail; a small or deserted end is a valid history. Reworded by the user on 2027-01-01, from towns to places | There is no reason in advance to rule it out |
| 198 | 2026-12-27 | user | Whether a town grows or fails depends on the world outside as well: pressure of people outside, trade, and politics. A plague lowers the pressure; a capital keeps it high; the end of Rome lowers all three | What a town can support says nothing about whether anyone will come |
| 350 | 2026-12-28 | user | Today's towns may be lost. A non-programmer need not be able to write a whole culture. Growing a town in the browser is not a goal | Answers to questions put to the user |
| 352 | 2026-12-28 | user | In the redesign, what nature does is chance (a storm), and what people do comes out of the town, though pressures from outside may count (a new market). A date given for something people do is the exception | Answer to a question put to the user. It is "cause and effect, not steering" applied to dates |
| 354 | 2026-12-28 | user | Cultures and the towns made from them will be written by an LLM. That non-programmers can write them is not a goal. The format should be what is clearest and most efficient for an LLM to work with | The user, on asking for the plan |
| 399 | 2027-01-01 | user | A clean redesign. All code, front end and back end, is thrown out, with every decision about code, implementation and architecture. The research on cultures and building, the notes on the concept, and decisions that are not about code are kept | The ideas are worth pursuing, but the architecture was not right from the ground up |
