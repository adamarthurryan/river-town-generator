# Agents, actions and time

Jan 2, 2027. Raised by the user on a voice call. **Not decided.** Written from the record of the call, which was machine-heard and not checked. Points marked *suggested* came from the voice assistant, with what the user said back.

## Agents act one at a time

- **Each agent on its own timeline.** An agent takes an action. The action lasts some time. When the time is up the action is done, and another can begin. An agent need not begin its next action at once; it can sleep on it.
- **Not everyone on the same step.** The first generator had all agents act together on fixed steps of five years. A house took exactly one step; longer works took more steps. The user would like to try agents acting singly instead.
- *Suggested, not answered:* this is a discrete-event simulation. Keep a queue of wake-up times and always take the earliest.

## Actions are atomic

An action is an atomic change to the map. It cannot be half done.

What if the actions of two agents conflict? Three ways were raised.

1. **The change happens at the start.** The map changes when the action begins. The duration only puts the agent to sleep. Once begun, an action has already succeeded. (User.)
2. **The change waits.** The action is pending for its duration. At the end it is checked: it completes, or it is cancelled. (User.)
3. **Two changes.** *Suggested:* the start writes a claim, such as a plot marked as being built on. The end turns the claim into the finished thing. Nothing needs cancelling, and other agents can see work under way. The user liked this.

## Long works that may not be finished

Examples: a city wall that takes twenty years, a cathedral that takes a hundred.

- The reason for the work may pass, or something may happen that stops it. Then a half-finished thing is left on the map.
- If a work is given up after forty years, that should be settled when it happens, not after a hundred.
- It may be a series of actions, or one action of a hundred years. Not settled.
- **Project.** *Suggested:* the cathedral is a project, a lasting thing on the map with a measure of progress. Actions stay short, such as a year's work on it. Each time an agent wakes it chooses again whether to go on. Giving up is nobody choosing to. The user: there is something to this, but it is not thought through.
- **Intention or plan.** The user's other framing: there is an intention or plan, made of actions that an agent may or may not take up. *Suggested:* then the plan lives with whoever holds it, and the half-built thing lives on the map, and the two can come apart.

Later on the same call the user placed the concept of a project, if there is one, in the simulation layer. See [the simulation layer](simulation-layer.md).

## What an agent is

- **Not single people.** The user does not want to model the individual people of a town. That is too fine.
- **Forces and groups.** Agents should model social, political and economic forces, or interest groups.
- **An institution can be an agent.** The church could itself be the agent that holds the plan for a cathedral.

## Labour

How the pool of labour is managed is open. The user placed the pool of labour, and the way competing priorities are settled, in the town simulation, not in the general machinery.

*Suggested, not taken up:* labour is a resource, not agents. Population is a map layer, and labour to hand is worked out from it. Groups compete for shares. The user called how shares are settled an interesting question, and did not answer it.

Later on the same call the user agreed that the abstract concept of a resource belongs in the simulation layer. Which resources there are, labour among them, stays with the town model. See [the simulation layer](simulation-layer.md).

## Open

- Which of the three ways of handling conflict.
- Project, plan, or both, and where each lives.
- How labour is shared out.
- Whether the church does the work itself or must draw on others.
- What sets how long an action lasts.
