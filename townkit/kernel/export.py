"""The saved file: a finished world as a JSON array, one row to a line. `schema.py` gives its schema.

    save(world, path, words, meta={"name": "The delta"}, rows=[{"kind": "reeds", "g": [3, 4]}])

The first row is `meta`, about the whole. Then come rows that the kernel knows nothing of, such as the land,
and then a row for each record. Whoever calls gives what the kernel cannot know, as `meta` and as `rows`.
Nothing of the people in a world is saved. A row with an id is a record, and has a shape.
"""

import json
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

from .change import Act
from .reasons import Words
from .records import Plain, Record, to_saved
from .world import World

VERSION = 1
"""How the file is laid out. A file without a version is from the generator before this one.

It goes up when a reader made for the old number would go wrong: a key or a kind of row is gone, or means
something else, or has another form. It stays when something is added that a reader may pass over.
"""

type Json = str | int | float | bool | None | Sequence[Json] | Mapping[str, Json]
"""Whatever a file of JSON can hold."""

type Row = Mapping[str, Json]
"""One line of the file."""


# ---- Saving


def save(
    world: World,
    path: Path,
    words: Words,
    meta: Row | None = None,
    rows: Iterable[Row] = (),
    part_of: Callable[[Act], str | None] = lambda act: None,
) -> None:
    """Writes the world as it is now. `words` finds the sentence for a reason. Nothing is written on an error.

    `meta` is added to the first row, and `rows` come after it. Each of `rows` needs a `kind`. `part_of` says
    which part of the scenario an act that is told came from, such as `site`, for whoever reads the log.
    """
    if world.in_act:
        raise RuntimeError(f"the world cannot be saved in {world.year} while an act is open")
    everything = [
        meta_row(world, words, meta or {}, part_of),
        *map(checked, rows),
        *record_rows(world, words),
    ]
    path.write_text("[\n" + ",\n".join(map(as_line, everything)) + "\n]\n", encoding="utf-8")


def meta_row(
    world: World, words: Words, more: Row, part_of: Callable[[Act], str | None] = lambda act: None
) -> Row:
    """What is known of the whole. Its end is the present date, which is the last one in a finished world."""
    known: Row = {
        "kind": "meta",
        "version": VERSION,
        "seed": world.seed,
        "w": world.ground.width,
        "h": world.ground.height,
        "start": world.clock.first,
        "end": world.year,
        "step": world.clock.step,
        "log": [log_line(act, words, part_of(act)) for act in world.history.log],
    }
    if taken := sorted(known.keys() & more.keys()):
        raise ValueError(f"the row 'meta' has these from the world, and they cannot be given: {taken}")
    return {**known, **more}


def log_line(act: Act, words: Words, part: str | None = None) -> Row:
    """An act that is told. The key of its title is the `id`, which says what sort of event it was."""
    if act.told is None:
        raise ValueError(f"the act {act.why.key} is not told")
    told = act.told
    line: dict[str, Json] = {
        "year": act.year,
        "id": told.title.key,
        "title": words(told.title),
        "note": words(told.note) if told.note else "",
    }
    if told.short:
        line["short"] = words(told.short)
    if told.minor:
        line["minor"] = True
    if part:
        line["part"] = part
    return line


def checked(row: Row) -> Row:
    """A row from outside, if it cannot be taken for one of the kernel's."""
    if row.get("kind") in (None, "", "meta") or "id" in row:
        raise ValueError(f"a row from outside needs a kind of its own, and no id: {sorted(row)}")
    return row


def as_line(row: Row) -> str:
    try:
        return json.dumps(row, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as error:
        raise ValueError(f"the row {row['kind']} {row.get('id', '')} cannot be written: {error}") from error


# ---- What is made and unmade in one turn


def record_rows(world: World, words: Words) -> Iterator[Row]:
    """A row for each record that ever stood. One that was made and unmade in one turn is left out.

    What replaced such a one is written as replacing what that one had replaced. But if a record that is
    written names it in some other way, as what it stands on, then it is written too.
    """
    things = {thing.id: thing for thing in world.ask.ever(Record)}
    written = {thing.id for thing in things.values() if thing.end is None or thing.start < thing.end}
    to_follow = sorted(written)
    while to_follow:
        for named in names_in(things[to_follow.pop()], things):
            if named not in written:
                written.add(named)
                to_follow.append(named)
    for thing in things.values():
        if thing.id not in written:
            continue
        row = to_saved(thing, words)
        older: list[Plain] = [*dict.fromkeys(replaced(thing, things, written))]
        if older:
            row["replaces"] = older
        else:  # Like any default, an empty list is left out.
            row.pop("replaces", None)
        yield row


def names_in(thing: Record[Any], things: Mapping[int, Record[Any]]) -> Iterator[int]:
    """The ids of other records that a record holds, but for those it replaces."""
    for column in thing.columns:
        if not column.is_link or column.name == "replaces":
            continue
        value = getattr(thing, column.name)
        for named in value if isinstance(value, list) else [value]:
            if named is None:
                continue
            if named not in things:
                raise LookupError(f"{thing!r}, {column.name}: no record has the id {named}")
            yield named


def replaced(thing: Record[Any], things: Mapping[int, Record[Any]], written: set[int]) -> Iterator[int]:
    """What a record replaced, as far as it is written."""
    for old in thing.replaces:
        if old in written:
            yield old
        else:
            yield from replaced(things[old], things, written)
