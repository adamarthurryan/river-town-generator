# Content as code, and who writes it

Jan 1, 2027. Raised by the user while going through `DECISIONS.md`. **Not decided.** It needs more thought before any of it becomes a decision or part of a plan.

## The points

- **Who writes content.** Content for the generator, such as a culture, is written by an LLM or by a programmer. That non-programmers can write it is not a goal.
- **Content is code, not data.** What a culture or a kind of map is should be written as code, not as a data file.
- **The architecture sets the limits.** If everything is code, the architecture may have to say what can happen: what relations there are between the layers of the software, and what the code in each place is for and answers for. See [layers](layers.md).

## Why: what went wrong before

The first generator described the culture of a town in a data file. Two things became a bottleneck.

- **Weights.** The file held many whole-number weights that had to be tuned. How they bore on each other was not obvious, and neither was the behaviour that came out of tuning them.
- **A language creeping in.** More and more of a programming language found its way into the data files, because they came to need such things as conditions.

## Agents in code

Jan 2, 2027. From a voice call; written from a machine-heard record that was not checked. **Not decided.**

- **Behaviour is programmed.** The user would like the behaviour of agents written as code, not described by tables of weights and values.
- **Why.** The first generator described cultural agents with tables of preferences and anti-preferences. The behaviour was very hard to foretell and needed much tuning. The LLM will be writing the cultures. It is good at writing bespoke code and less good at tuning tables of weights.
- **Limits on what agent code may do.** There must be some. The user's first thought was to enforce them at build time, maybe by metaprogramming.
- **The interface as the limit.** *Suggested by the voice assistant:* an agent is a function. It gets a read-only view of the map and gives back the actions it proposes. Only the engine applies them. A check on imports holds the layering rule. The user agreed.
- **Metaprogramming stays possible.** The user wants the door left open to it, if it helps hold the limits. *Suggested, not answered:* it could check what an interface cannot say, such as that agent code is deterministic, or keeps no hidden state between wake-ups.

The voice assistant first suggested that a culture be mostly data. The user turned that down, for the reasons above.

## Open

- What limits the architecture sets, and how it holds code to them.
- What the layers are, and what each may know of the others.
- Whether weights that must be tuned can be avoided, or only made easier to reason about.
- Whether the form of content should be the one that is clearest and most efficient for an LLM to work with. This was row 354 of `DECISIONS.md`, discarded on Jan 1, 2027 in favour of this note.
