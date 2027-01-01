# River town generator

An idea for a generator that grows towns over centuries, as a stack of dated maps, from research on how real towns grew.

## State and direction (Jan 1, 2027)

**There is no code.** The user threw out both generators, the viewer, the tests, the data files and every document about them, to design the project again from nothing (`DECISIONS.md`, row 399). No architecture, language, data format or plan of work is decided, and neither is how a town is modelled (its parts, actors, turns or records). Do not bring the old ones back by habit: the old design is not a starting point unless the user says so.

Everything removed is in git, at commit `7c23839`. Look there only when asked, or to recover a fact about a culture that was written into a data file and not into a research note.

## Where things are

| Path | What |
| --- | --- |
| `DECISIONS.md` | Decisions about what the project is and what towns should be like. Read them all. Rows on code and architecture were removed |
| `discussion/` | Points about the new design that the user has raised but not decided. They bind nobody yet. When the user thinks aloud about the new architecture, it goes here, not in `DECISIONS.md` |
| `ideas/` | The concept (`settlement-generator.md`, `dungeon-generator.md`), where it could go, and `backlog.md` |
| `ideas/research/` | Research notes on cultures and sites, with sources marked by how good they are |
| `planning/` | Notes on the concept: what makes a good town, and cause and effect |

The notes in `ideas/` and `planning/` were written beside the old code and have been reworded to stand without it.

## Principles

- **It is interesting when a map makes sense and tells a story, or several, and when its history can be read in it.** That is emergent behaviour; never tune for it. Turn no measure of story into a target.
- **Cause and effect, not steering.** Nature and trade do not care what they hit; people respond to what is left. A failed town is a valid history. See `planning/cause-and-effect.md`.
- **Research first.** A culture gets a note in `ideas/research/` before anything is built for it. Mark guesses as guesses.
- **Clear code before speed.**

## Working habits

- Tests run by hand, never on GitHub.
- After changing a generator, look at the maps, not only at whether it ran.
- `DECISIONS.md` is for decisions about the nature and direction of the project. Add a row for such a decision (who: `user` or `coordinator`); do not rewrite old rows. It is not a log of the work.
- Write notes and comments in short, plain sentences.
- Update this file when the state or the direction changes.
