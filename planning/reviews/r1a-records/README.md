# R1.a: records

For the design review after task 1.2 of `planning/redesign-plan.md`. Work stops here until you have looked.
The code is `townkit/kernel/records.py` (the base), `townkit/common/kinds.py` (the 18 kinds) and `townkit/common/frame.py`.

## For you to decide

**Held on Dec 28, 2026: the user agreed to all four recommendations** (rows 367 to 370 of `DECISIONS.md`).

| # | Question | Recommended |
| --- | --- | --- |
| 1 | Plain dataclasses or a library, for records (the last open decision) | **Plain dataclasses.** For the vocabulary of packs, try both again at task 3.9: there a model writes the calls, and refusal at run time counts for more |
| 2 | Where do the kinds live? The kernel may hold no word of a town, so they cannot be there | The base class in `townkit/kernel/`, the kinds in `townkit/common/` |
| 3 | What is `time`, the maker of traces, ruins and old walls? | A process, "wear". It has to see what is built, and the plan says a process sees the ground only. Accept it here, and settle what it is handed at R3.b |
| 4 | Must a record be whole when it is made, with its id, year, source and cause? The sketch in `1-foundation.md` writes `tx.add(Wall(geom=line, material='stone'))`, which makes half a record | Yes, whole. How a transaction fills these in without repeating them is for R1.b |

## The three classes

Every kind has this from the base:

```python
@record("")
class Record[Shape: BaseGeometry]:
    """What every kind has. Two records are the same only if they are one object."""

    kind: ClassVar[str]
    detail: ClassVar[float]
    columns: ClassVar[tuple[Column, ...]]
    shape: ClassVar[type[BaseGeometry]] = BaseGeometry

    id: Saved[int]
    start: Saved[int]
    end: Saved[int | None] = None
    by: Saved[Source] = field(metadata={"key": "maker"})
    cause: Saved[Reason]
    why: Saved[Reason | None] = None
    """Why it ended."""
    replaces: Saved[list[int]] = field(default_factory=list[int])
    was: Saved[list[Earlier[Shape]]] = field(default_factory=list[Earlier[Shape]])
    """The shapes it had before this one, oldest first."""
    geom: Saved[Shape] = field(metadata={"key": "g"})
```

```python
@record("plot", detail=OUTLINE)
class Plot(Record[Polygon]):
    road: Saved[int]
    """The street it faces. This is an address, and changes when that street is replaced."""
    trade: Saved[str | None] = None
    empty: Saved[list[Vacancy]] = field(default_factory=list[Vacancy])
    people: Saved[int] = 0
    """Which people laid it out. 0 is the first."""

    frame: Working[Frame]
    cells: Working[Cells | None] = None
    """The cells of the maps under it."""
```

As it is saved, plot 916 of web/millford.json:

```
key       today                                                          new
id        916                                                            same
kind      "plot"                                                         same
start     1275                                                           same
end       1565                                                           same
maker     "household"                                                    same
cause     "Hides need running water, and nobody upstream wants the smell" same
why       "Left empty by the plague, and went back to open ground"       same
road      12                                                             same
trade     "tanner"                                                       same
empty     [[1475, null]]                                                 same
was       [[1310, [136.3, 680.9, 125.2, 677.8, 116.6, 712.5, 125.1, 714.9]]] same
g         [125.2, 677.8, 116.6, 712.5, ... 10 numbers]                   same
by        -                                                              "actor"
```

```python
@record("road", detail=LINE)
class Road(Record[LineString]):
    title: Saved[str | None] = None
    grade: Saved[list[GradeChange]] = field(default_factory=list[GradeChange])
    traffic: Saved[list[TrafficCount]] = field(default_factory=list[TrafficCount], metadata={"key": "hist"})
    through: Saved[float] = 0.0
    """Travellers between places outside who come this way. 0 for a street of the town only."""
    closed: Saved[int] = 0
    """How many dead ends deep. 0 for a street that is open at both ends."""
    ring: Saved[bool] = False
    """On the line of a wall that is gone."""
    planned: Saved[bool] = False
    """Laid out as part of a plan."""
    old: Saved[bool] = False
    """On the line of a street of an earlier people."""

    cells: Working[Cells | None] = None
    """The cells of the maps along it."""
    flow: Working[float] = 0.0
    """Its traffic this year. `traffic` keeps some of the years."""
```

As it is saved, road 994 of web/millford.json:

```
key       today                                                          new
id        994                                                            same
kind      "road"                                                         same
start     1285                                                           same
end       1350                                                           same
maker     "households together"                                          same
cause     "A way in to unbuilt land behind the streets"                  same
why       "Nobody built here, and it went back to field"                 same
grade     [[1285, 0]]                                                    same
hist      [[1300, 0.0], [1300, 0.0], ... 3 in all]                       same
g         [536.1, 1006.2, 547.4, 1016.2, ... 8 numbers]                  same
by        -                                                              "actor"
```

```python
@record("building", detail=OUTLINE)
class Building(Record[Polygon]):
    plot: Saved[int]
    """What it stands on: a plot, a compound or a landmark."""
    material: Saved[str]
    use: Saved[str]
    floors: Saved[int]
    trade: Saved[str | None] = None
    shop: Saved[str | None] = None
    """What it sells, if it is a small shop."""
    door: Saved[Place | None] = None
    spans: Saved[bool] = False
    """A room over a lane."""
    empty: Saved[list[Vacancy]] = field(default_factory=list[Vacancy])
    people: Saved[int] = 0
    """Which people built it. 0 is the first."""

    life: Working[float | None] = None
    """Years from its start until it is worn out."""
```

As it is saved, building 1026 of web/ayn-al-qasab.json:

```
key       today                                                          new
id        1026                                                           same
kind      "building"                                                     same
start     1255                                                           same
end       1415                                                           same
maker     "household"                                                    same
cause     "Rebuilt on the same plot"                                     same
why       "Stood empty after the plague, and was pulled down"            same
plot      368                                                            same
material  "brick"                                                        same
use       "dye house"                                                    same
trade     "dyer"                                                         same
floors    1                                                              same
replaces  [369]                                                          same
door      [456.7, 350.2]                                                 same
empty     [[1360, null]]                                                 same
g         [446.5, 350.4, 451.7, 359.5, ... 8 numbers]                    same
holes     [[450.0, 351.5, 452.7, 356.2, ... 8 numbers]]                  same
by        -                                                              "actor"
```

Both columns are real output. The right one is today's record, rebuilt as the new class and saved. Today's file has no frame, so the plot was given one made up from its corners.

**The file.** One key is new: `by`, which is `actor`, `process` or `times`. No key of today is left out. All 59,927 records of the 17 towns in `web/` were rebuilt and saved. Every key came back the same but for the shapes of 1,501, which were simplified a second time here. `tests/rules.py` finds the same problems in the old and the new files of all 17. The 2D viewer opens the one that was tried, the Roman town, and draws the same map (861 of 1.26 million pixels differ, from those shapes). The files are about 3% larger, from `by`.

## The questions of the review

**Is it plain what is saved and what is working data?** Yes, at each attribute. One without a mark is refused when the class is defined:

```
TypeError: Forgetful.grid must be marked as Saved[...] or as Working[...]
```

One gap: a class without `@record` is not checked when it is defined, but only when it is saved.

**Does a record read well where it is used?** A line of today's `Town.age`, and the same with the new class:

```python
if near and p['fr'].width > most and not p['trade']: ...
if near and plot.frame.width > most and not plot.trade: ...
```

The type checker knows that `plot.frame` is a `Frame` and `plot.geom` a `Polygon`. What still reads less well: `plot.road` is an id, not a road, so its grade takes a question to the world (task 1.3). `traffic` is called `hist` in the file, because the viewer reads that.

**Does `by` hold an actor, a process or the times without strain?** For nearly all records, yes. These are all the makers in `web/`, sorted by me:

| Sort | Makers of today, with their records |
| --- | --- |
| Actor | household 55,748; the endowment of the great mosque 863; travellers 787; households together 741; ruler 425; the households on it 257; the surveyors 177; the parish 78; the ruler 49; the merchants 40; an endowment 32; the people of the quarter 26; the governor 25; the town council 23; the ruler and the townspeople 8; the customs 6; the army 3 |
| Process | **time 521**; accident 68; the sea 50 |
| The times | None |

Where it strains:

- **`time`** makes what is left when people go: 311 ruins, 143 stretches of old wall, 67 traces. Nobody wanted them, so it is no actor. It is not the times either, though the names are close enough to be mixed up. It is wear, a process. But wear works on buildings, and the rule is that a process sees the ground only. `3-direction-b-actors.md` already hands `wear` the fabric in its sketch of the turn, against its own table.
- **The times make no record.** They change conditions, and people answer. The sort will be used on acts (a plague), and perhaps never on a record.
- **`accident`** hides which process it was. The new code should name it: the fire, the earthquake, the storm. The viewer leaves out "By accident", but would write "By the fire".
- **`by` is about the start only.** The one record of lost ground says `accident`, but its cause is "Dry land when the first people came". The sea ended it, and did not make it. Who ended a thing is known from the act that ended it (task 1.4), and `why` says it in words. I would not add a second source to the record.
- **`household`** does not say which. It names all of them as one, which is how task 3.3 plans it. Which household held a plot is for the plot to say.
- **`the ruler and the townspeople`** are two. `by` holds one, so they are a body with a name of its own.

**Which way of writing them?** Below.

## Dataclasses against pydantic 2.14.4

The same three kinds with the library. Both ways save the three records above alike.

```python
class ModelPlot(Model[Outline]):
    kind = "plot"

    road: int
    trade: str | None = None
    empty: list[Vacancy] = Field(default_factory=list)
    people: int = 0

    frame: Frame = Field(exclude=True)
    cells: np.ndarray | None = Field(default=None, exclude=True)
```

<details><summary>Its base, the road and the building</summary>

```python
class Model[Shape](BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, extra="forbid", strict=True)
    kind: ClassVar[str]

    id: int
    start: int
    end: int | None = None
    by: Maker = Field(serialization_alias="maker")
    cause: Sentence
    why: Sentence | None = None
    replaces: list[int] = Field(default_factory=list)
    was: list[tuple[int, Shape]] = Field(default_factory=list)
    geom: Shape = Field(serialization_alias="g")

    @computed_field(alias="by")
    @property
    def mover(self) -> str:
        return self.by.mover.value

    def saved(self, words: Callable[[Reason], str]) -> dict[str, Any]:
        row = self.model_dump(by_alias=True, exclude_defaults=True, context=words)
        return {"kind": self.kind, **row}
```

```python
class ModelRoad(Model[Line]):
    kind = "road"

    title: str | None = None
    grade: list[GradeChange] = Field(default_factory=list)
    traffic: list[tuple[int, Tenth]] = Field(default_factory=list, serialization_alias="hist")
    through: Tenth = 0.0
    closed: int = 0
    ring: bool = False
    planned: bool = False
    old: bool = False

    cells: np.ndarray | None = Field(default=None, exclude=True)
    flow: float = Field(default=0.0, exclude=True)
```

```python
class ModelBuilding(Model[Outline]):
    kind = "building"

    plot: int
    material: str
    use: str
    floors: int
    trade: str | None = None
    shop: str | None = None
    door: Spot | None = None
    spans: bool = False
    empty: list[Vacancy] = Field(default_factory=list)
    people: int = 0

    life: float | None = Field(default=None, exclude=True)

    def saved(self, words: Callable[[Reason], str]) -> dict[str, Any]:
        row = super().saved(words)
        if self.geom.interiors:
            row["holes"] = [coordinates(Polygon(hole), kinds.OUTLINE) for hole in self.geom.interiors]
        return row
```

</details>

| | Dataclasses | pydantic, strict |
| --- | --- | --- |
| Lines for the three kinds | 33 | 38 |
| Lines they stand on | 141, all of `records.py`. The models use some of it too (`Source`, `coordinates`) | 31 |
| Pyright, on six planted mistakes | Finds all six | Finds the same six |
| Refused when made | A missing or unknown name; a shape of the wrong type; an empty shape | A missing or unknown name; **any value of the wrong type**. An empty shape is taken |
| A forgotten mark | Refused when the class is defined | Saved. A check of ours could be added |
| Shapely | Checked in the base class, by a few lines of ours | Works with `arbitrary_types_allowed`, and a serializer for each type |
| Working data | `Working[...]` | `Field(exclude=True)` |
| Two records with map cells | Each is itself, and can be in a set | `==` fails on the arrays, and a set refuses them, until we write both methods |
| A schema of the file (task 1.9) | We must write it | Comes with it |

The six mistakes for pyright: no cause, a misspelt name, a year as text, `a.intersection(b)` as the shape, setting an unknown attribute, setting `end` to a text.

What each says when run:

```
no cause
  dataclass  TypeError: Plot.__init__() missing 1 required keyword-only argument: 'cause'
  pydantic   ValidationError: 1 validation error for ModelPlot
             cause
               Field required [type=missing, input_value={'id': 12, 'start': 1200,... 30), back_end=(8, 30))}, input_type=dict]
a misspelt name
  dataclass  TypeError: Plot.__init__() got an unexpected keyword argument 'tarde'. Did you mean 'trade'?
  pydantic   ValidationError: 1 validation error for ModelPlot
             tarde
               Extra inputs are not permitted [type=extra_forbidden, input_value='tanner', input_type=str]
a year as text
  dataclass  taken, with start='1200'
  pydantic   ValidationError: 1 validation error for ModelPlot
             start
               Input should be a valid integer [type=int_type, input_value='1200', input_type=str]
two pieces as shape
  dataclass  TypeError: plot 12 needs a Polygon, not a MultiPolygon
  pydantic   ValidationError: 1 validation error for ModelPlot
             geom
               Input should be an instance of Polygon [type=is_instance_of, input_value=<MULTIPOLYGON (((8 0, 8 3... 30, 20 30, 20 0, 28...>, input_type=MultiPolygon]
```

Without `strict`, pydantic turns the text '1200' into 1200 and says nothing.

50,000 plots, in milliseconds, the best of 7 rounds, on this machine (Xeon at 2.1 GHz, Python 3.13):

```
                                            build  set end     save  bytes each
a dict, as today                               17                           281
dataclass                                      90      0.7      781         329
pydantic, strict                              140     11.6      715        1441
pydantic, strict, and on assignment           140     51.0      709        1441
```

**Speed does not decide it.** The plan supposed that it would. Checking costs about one microsecond a plot, and a town has some 3,500 records.

**Why dataclasses, then.** Records are made by our own code, which pyright reads, and it finds the same mistakes either way. A record is a thing with an identity, that changes and carries arrays; a model is made for values that come from outside. The errors are shorter, and nothing is added to the requirements. **What we give up:** a wrong type that pyright was not shown is found late or never, and the schema of 1.9 is ours to write.

## Run it

    pip install pydantic==2.14.4
    PYTHONPATH=. python planning/reviews/r1a-records/pydantic_trial.py

It prints the records, the makers, the refusals, the costs and the lines. The check of all 17 towns, the viewer and pyright on the six mistakes were run once, with throwaway scripts. `tests/common/test_kinds.py` keeps a smaller form of the first: one record for each kind and set of keys in `web/`.
