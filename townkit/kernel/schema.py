"""The JSON schema of the saved file, made from the classes of the records. So it cannot fall behind them.

    schema_of([Spring, Brook])

Nothing keeps a copy of it on disk. Whoever wants one writes `json.dumps(schema_of(kinds))` to a file.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import MISSING
from types import NoneType, UnionType
from typing import Any, TypeAliasType, TypeVar, get_args, get_origin

from shapely import LineString, Point, Polygon
from shapely.geometry.base import BaseGeometry

from .export import VERSION, Json, Row
from .reasons import Measured, Reason
from .records import Link, Mover, Record, Source, hints_of


def schema_of(kinds: Iterable[type[Record[Any]]]) -> dict[str, Json]:
    """The schema of a file with these kinds of record.

    A row of a kind that is not among them passes if it has no id. Nothing more is known of it.
    """
    known = {kind.kind: kind_schema(kind) for kind in kinds}
    chosen: list[Json] = [
        {"if": {"properties": {"kind": {"const": name}}}, "then": {"$ref": f"#/$defs/{name}"}}
        for name in known
    ]
    other: Row = {"if": {"properties": {"kind": {"enum": [*known]}}}, "else": {"$ref": "#/$defs/other"}}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "array",
        "minItems": 1,
        "prefixItems": [{"$ref": "#/$defs/meta"}],
        "items": {"type": "object", "required": ["kind"], "allOf": [*chosen, other]},
        "$defs": {"meta": META_SCHEMA, "other": OTHER_ROW, **known},
    }


def closed(properties: Row, required: Sequence[str]) -> dict[str, Json]:
    """An object with these keys and no others."""
    return {
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }


WHOLE: Row = {"type": "integer"}
NUMBER: Row = {"type": "number"}
TEXT: Row = {"type": "string"}

OTHER_ROW: Row = {"properties": {"kind": {"type": "string", "not": {"const": "meta"}}, "id": False}}

LOG_LINE = closed(
    {
        "year": WHOLE,
        "id": TEXT,
        "title": TEXT,
        "note": TEXT,
        "short": TEXT,
        "minor": {"const": True},
        "part": TEXT,
    },
    required=["year", "id", "title", "note"],
)

# It may have more keys, which come from outside.
META_SCHEMA: Row = {
    "type": "object",
    "properties": {
        "kind": {"const": "meta"},
        "version": {"const": VERSION},
        "seed": WHOLE,
        "w": NUMBER,
        "h": NUMBER,
        "start": WHOLE,
        "end": WHOLE,
        "step": WHOLE,
        "log": {"type": "array", "items": LOG_LINE},
    },
    "required": ["kind", "version", "seed", "w", "h", "start", "end", "step", "log"],
}


def kind_schema(kind: type[Record[Any]]) -> dict[str, Json]:
    """The rows of one kind. What has no default is always there."""
    properties: dict[str, Json] = {
        "kind": {"const": kind.kind},
        "by": {"enum": [mover.value for mover in Mover]},
        "decided": {
            **value_schema(Measured, kind.shape),
            "description": "what set its place apart: the measure, its value here, and the average",
        },
    }
    required = ["kind", "by"]
    for column in kind.columns:
        # A default is never written. So where it is None, the file has no null.
        hints = [part for part in get_args(column.hint) if part is not NoneType]
        try:
            properties[column.key] = one_of(hints if column.default is None else [column.hint], kind.shape)
        except TypeError as error:
            raise TypeError(f"{kind.__name__}.{column.name}: {error}") from error
        if column.default is MISSING:
            required.append(column.key)
    if kind.shape is Polygon:
        properties["holes"] = {"type": "array", "items": shape_schema(kind.shape)}
    return closed(properties, required)


def one_of(hints: Iterable[Any], shape: type[BaseGeometry]) -> Row:
    forms = [value_schema(hint, shape) for hint in hints]
    return forms[0] if len(forms) == 1 else {"anyOf": forms}


def value_schema(hint: Any, shape: type[BaseGeometry]) -> Row:  # noqa: ANN401  A type hint can be anything.
    """How `to_plain` writes a value of this type. `shape` is that of the kind."""
    if hint is Link:
        return {**WHOLE, "description": "the id of another record"}
    if isinstance(hint, TypeAliasType):
        return value_schema(hint.__value__, shape)
    if isinstance(hint, UnionType):
        return one_of(get_args(hint), shape)
    if hint in SIMPLE:
        return SIMPLE[hint]
    if isinstance(hint, TypeVar):
        return shape_schema(shape)
    made_of = get_origin(hint) or hint
    if made_of is list:
        [part] = get_args(hint)
        return {"type": "array", "items": value_schema(part, shape)}
    if made_of is tuple:
        return tuple_schema(get_args(hint), shape)
    if isinstance(made_of, type) and issubclass(made_of, tuple):
        return tuple_schema(hints_of(made_of).values(), shape)
    raise TypeError(f"the schema has no form for {hint}")


SIMPLE: Mapping[object, Row] = {
    str: TEXT,
    int: WHOLE,
    float: NUMBER,
    bool: {"type": "boolean"},
    NoneType: {"type": "null"},
    Source: TEXT,
    Reason: TEXT,
}


def tuple_schema(parts: Iterable[Any], shape: type[BaseGeometry]) -> Row:
    forms = [value_schema(part, shape) for part in parts]
    return {"type": "array", "prefixItems": forms, "items": False, "minItems": len(forms)}


def shape_schema(shape: type[BaseGeometry]) -> Row:
    """One flat list, x and y in turn."""
    numbers: Row = {"type": "array", "items": NUMBER}
    if shape is Point:
        return {**numbers, "minItems": 2, "maxItems": 2}
    return {**numbers, "minItems": 4 if shape is LineString else 6}
