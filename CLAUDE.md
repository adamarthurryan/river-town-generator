# River town generator

An idea for a generator of maps with a history: places that are grown over time, so that what happened to them can be read in them. A town is one kind of map, and was the first one tried.

## State and direction (Jan 1, 2027)

**There is no code.** The user threw out both generators, the viewer, the tests, the data files and every document about them, to design the project again from nothing (`DECISIONS.md`, row 399). No architecture, language, data format or plan of work is decided, and neither is how a map or a town is modelled (its parts, actors, turns or records). Do not bring the old ones back by habit: the old design is not a starting point unless the user says so.

Everything removed is in git, at commit `7c23839`. Look there only when asked, or to recover a fact about a culture that was written into a data file and not into a research note.

## Where things are

| Path | What |
| --- | --- |
| `DECISIONS.md` | Decisions about what the project is and what its maps should be like. Eight rows: read them all. The user went through the file row by row on Jan 1, 2027 |
| `discussion/` | Points about the new design that the user has raised but not decided. They bind nobody yet. When the user thinks aloud about the new architecture, it goes here, not in `DECISIONS.md` |
| `ideas/` | The concept (`settlement-generator.md`, `dungeon-generator.md`), where it could go, and `backlog.md` |
| `ideas/research/` | Research notes on cultures and sites, with sources marked by how good they are |
| `planning/` | Notes on the concept: what makes a good town, and cause and effect. They speak of towns |

The notes in `ideas/` and `planning/` were written beside the old code and have been reworded to stand without it.

## Principles

- **It is interesting when a map makes sense and tells a story, or several, and when its history can be read in it.** That is emergent behaviour; never tune for it. Turn no measure of story into a target.
- **Nothing in particular has to happen to a map.** No feature and no happening is guaranteed; variety within maps is what is looked for. The kind of map, such as a town, is a layer on top.
- **Model cause and effect, rather than steering a map's history to fit a narrative.** A place may fail; a small or deserted end is a valid history.
- **The model and architecture are at an early stage.** The goal is interesting and varied maps, not locking in today's results.
- **Clear, flexible code before speed.**
- **Unit tests of specific, testable behaviour are desirable.** How the generating of maps as a whole is tested is left open.

## Working habits

- Tests run by hand, never on GitHub.
- After changing a generator, look at the maps, not only at whether it ran.
- `DECISIONS.md` is for decisions about the nature and direction of the project. Add a row for such a decision (who: `user` or `coordinator`); do not rewrite old rows unless the user asks. It is not a log of the work. What the user raises but has not decided goes in `discussion/`.
- What is said about real places comes from a note in `ideas/research/`, with its source. Mark guesses as guesses.
- Write notes and comments in short, plain sentences.
- Update this file when the state or the direction changes.
