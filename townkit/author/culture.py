"""A culture: who builds, of what, and what they look for. And how a pack changes what another has written.

    def culture(site: Site) -> Culture:
        c = Culture(name="northwest_europe", materials=(TIMBER,))
        c.add(TRAVELLERS)
        waterside.add_to(c)                                     # a tradition is a function that adds
        c.add(Households(name="household", ...))
        return c

    c.change(northwest_europe.TIMBER, lasts=(60, 140))          # in a scenario, on top of a culture
    context = changed(medieval_europe.context, medieval_europe.TRADE, before=0.5)

**A change names the thing itself**, imported from the pack that made it, and the numbers that are to be
others. So whatever the thing is part of changes with it, and nothing has to be written twice. The new numbers
are checked as the first ones were.
"""

from collections.abc import Mapping, Sequence
from dataclasses import field, fields

from townkit.common.beginning import SENTENCES
from townkit.common.countryside import Farmland
from townkit.common.land_value import LandValue
from townkit.common.walking import ON_FOOT, Walking
from townkit.common.wear import Material, Wear
from townkit.ground.field import Field
from townkit.kernel.chance import Chance
from townkit.kernel.hints import is_of, shown
from townkit.kernel.names import not_known
from townkit.kernel.params import Parameters, made_anew, spot_of
from townkit.kernel.reasons import check_facts
from townkit.kernel.refusals import called_from, gathering, refuse
from townkit.model.actors import ActorSort, ActorSorts
from townkit.model.fabric import OnFabric
from townkit.model.times import refuse_twice


class TownName(Parameters):
    """How these people name a town: one piece from each list, drawn by the seed, and joined as they are
    written. Put a space at the end of a piece where one belongs.

    TownName(parts=(("Harrow", "Ald", "Mill"), ("ton", "ham", "stead")))         # Millham
    TownName(parts=(("Ayn ",), ("ar-Rumman", "al-Luz")))                          # Ayn al-Luz
    """

    parts: tuple[tuple[str, ...], ...]

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.parts or not all(self.parts):
            text = "TownName: give one list of pieces or more, and one piece in each or more"
            refuse(ValueError(text), spot_of(self))

    def draw(self, seed: int) -> str:
        """The same seed gives the same name, whatever else the town does."""
        rng = Chance(seed).rng("the name of the town", "pieces")
        return "".join(pieces[int(rng.integers(len(pieces)))] for pieces in self.parts)


class Culture(Parameters):
    """A people: what they build of, and who among them wants what. It is the one thing in a pack that grows
    after it is made: `add` puts in an actor, and `change` sets a number of what is there."""

    name: str
    """What a refusal calls it. The keys of all reasons that its people give begin with it."""
    materials: tuple[Material, ...]
    """All that they build with. Whatever has a `material` gives the name of one of these."""
    worn: str = "Worn out"
    """The sentence for a house that fell because it was old, or because nobody kept it up."""
    words: Mapping[str, str] = field(default_factory=dict[str, str])
    """Other sentences in place of those that the vocabulary brings: `comers.came`, `people.came`."""
    walking: Walking = ON_FOOT
    """How they walk, and where they go each day. Their fields are given it, and each project that has a
    `walking` must be given the same object."""
    land_value: LandValue | None = None
    """What makes land dear to them. Without it there is no field `land_value`."""
    maps: Mapping[str, str] = field(default_factory=dict[str, str])
    """The fields a reader may colour the town by in the viewer, each with its title: `{"land_value": "Land
    value"}`."""
    fields: tuple[Field, ...] = ()
    """Fields of its own, which every town does not have, such as one its pack writes: for its people, and
    any other part, to weigh. Each has a name of its own."""
    town_name: TownName | None = None
    """Without it, a town is called after its scenario and seed."""
    farmland: Farmland | None = None
    """Without it, the viewer has the words of north-west Europe."""
    closing: str = ""
    """What a reader is asked at the end of any town of theirs, if nothing that happened has a question."""
    harms: tuple[OnFabric, ...] = ()
    """What befalls what they build, besides wear, and spreads through it: a `Fire`. How well their houses
    burn is their own (row 263 of `DECISIONS.md`)."""

    def __post_init__(self) -> None:
        super().__post_init__()
        object.__setattr__(self, "_sorts", [])
        if not self.name.strip():
            raise ValueError("a culture needs a name")
        refuse_twice(f"materials of {self}", self.materials)
        refuse_twice(f"harms of {self}", self.harms)
        for key, sentence in self.words.items():
            if key in SENTENCES:
                check_facts(key, sentence, ())
            else:
                refuse(LookupError(not_known(f"{self}: the sentence", key, SENTENCES)), spot_of(self))

    def __str__(self) -> str:
        return f"the culture '{self.name}'"

    @property
    def sorts(self) -> Sequence[ActorSort]:
        """The actors, as they were added."""
        return tuple(vars(self)["_sorts"])

    # ---- What a pack does with it

    def add(self, *sorts: ActorSort) -> None:
        """One more sort of actor, or several. A name that is there already is refused."""
        for one in sorts:
            if not is_of(one, ActorSort):
                what = f"{self}: only actors can be added, such as `Households(...)`, and not"
                refuse(TypeError(f"{what} {shown(one)}"), called_from())
                continue
            before = next((other for other in self.sorts if other.name == one.name), None)
            if before is None:
                vars(self)["_sorts"].append(one)
                continue
            error = ValueError(
                f"{self} has an actor with the name '{one.name}' already, the one at {spot_of(before)}. "
                "Give this one another name. Or, to set a number of the one that is there, use `change`"
            )
            refuse(error, spot_of(one))

    def find[Part: Parameters](self, kind: type[Part], name: str) -> Part:
        """Something of this culture by its class and its name, for `change`: `c.find(Craft, "tanner")`."""
        found = {getattr(one, "name", ""): one for one in parts_of(self._all()) if isinstance(one, kind)}
        if name not in found:
            raise LookupError(not_known(f"{self}: the {kind.__name__}", name, found))
        return found[name]

    def change(self, part: Parameters, **given: object) -> None:
        """Sets numbers, or anything else, of something in this culture. `part` is the thing itself."""
        walking, *now = with_change(self._all(), str(self), part, given)
        number = len(self.materials)
        assert isinstance(walking, Walking)
        object.__setattr__(self, "walking", walking)
        if self.land_value:
            value, *now = now
            assert isinstance(value, LandValue)
            object.__setattr__(self, "land_value", value)
        object.__setattr__(self, "materials", tuple(now[:number]))
        vars(self)["_sorts"][:] = now[number:]

    # ---- What is made of it

    def _all(self) -> tuple[Parameters, ...]:
        value = (self.land_value,) if self.land_value else ()
        return (self.walking, *value, *self.materials, *self.sorts)

    def actors(self) -> ActorSorts:
        """The actors of one run."""
        return ActorSorts(str(self), [named_after(self.name, sort) for sort in self.sorts])

    def wear(self) -> Wear:
        """What time does to what they build. It follows from the materials."""
        wear = Wear(materials=self.materials, because=self.worn)
        return named_after(self.name, wear)

    def blows(self) -> tuple[OnFabric, ...]:
        """Its harms in one run, each named after the culture as its actors are."""
        return tuple(named_after(self.name, harm) for harm in self.harms)


def named_after[Kind: Parameters](pack: str, thing: Kind) -> Kind:
    """The same, with the name of its pack in front of its own. The keys of its reasons begin with that, and
    so two packs can word one reason differently (row 375 of `DECISIONS.md`)."""
    with gathering():  # What is wrong with it was refused when it was made.
        return made_anew(thing, {"name": f"{pack}.{vars(thing)['name']}"}, spot_of(thing))


# ---- Changes


def changed[Whole: Parameters](whole: Whole, part: Parameters, **given: object) -> Whole:
    """Another like it, in which some part has other numbers: a context, or whatever else has parts."""
    return with_change((whole,), f"this {type(whole).__name__}", part, given)[0]


def with_change[Kind: Parameters](
    wholes: tuple[Kind, ...], whose: str, part: Parameters, given: Mapping[str, object]
) -> tuple[Kind, ...]:
    spot = called_from()
    if not any(one is part for one in parts_of(wholes)):
        text = (
            f"{whose} does not have the {type(part).__name__} that was made at {spot_of(part)}. Give the "
            "thing itself, imported from its pack or found by `find`. If it was changed before, set all in "
            "one change"
        )
        refuse(LookupError(text), spot)
        return wholes
    done: dict[int, object] = {id(part): made_anew(part, given, spot)}

    def anew(value: object) -> object:
        """The value itself, if the part is not in it. What is in two places stays one thing."""
        if id(value) in done:
            return done[id(value)]
        if type(value) is tuple:
            before: tuple[object, ...] = value
            after = tuple(map(anew, before))
            return after if any(new is not old for new, old in zip(after, before, strict=True)) else before
        if not isinstance(value, Parameters):
            return value
        inside = {one.name: getattr(value, one.name) for one in fields(value)}
        others = {name: new for name, old in inside.items() if (new := anew(old)) is not old}
        done[id(value)] = made_anew(value, others, spot_of(value)) if others else value
        return done[id(value)]

    after: tuple[Kind, ...] = tuple(map(anew, wholes))  # pyright: ignore[reportAssignmentType]
    return after


def parts_of(whole: object) -> list[Parameters]:
    """An object of the vocabulary and all that is in it, each once."""
    found: dict[int, Parameters] = {}
    left = [whole]
    while left:
        one = left.pop()
        if type(one) is tuple:
            left.extend(one)
        elif isinstance(one, Parameters) and id(one) not in found:
            found[id(one)] = one
            left.extend(getattr(one, part.name) for part in fields(one))
    return list(found.values())
