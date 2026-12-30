"""A scenario: a site, a people and the times, put together with the years. And how a town is begun from one.

scenario = Scenario(
    name="River town",
    site=river.green_valley(),
    context=medieval_europe.context,
    peoples=(northwest_europe.culture,),
)

run = begin_town(scenario, seed=3)          # not for packs: for the commands and the tests
run.to_the_end()
"""

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from functools import partial

from townkit.common.beginning import SENTENCES, begin, bring_people
from townkit.common.charts import Charts, SeaBed
from townkit.common.consequences import IN_A_TOWN
from townkit.common.fields import fields_of_every_town
from townkit.common.households import emitted_fields
from townkit.common.land_value import land_value_field
from townkit.common.walking import count_traffic
from townkit.common.wear import Wear
from townkit.ground.site import Land, MapSize, Site
from townkit.kernel.clock import Clock
from townkit.kernel.hints import is_of, shown
from townkit.kernel.params import Parameters, made_anew, param, spot_of
from townkit.kernel.reasons import Sentences
from townkit.kernel.refusals import Spot
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts
from townkit.model.fabric import OnFabric
from townkit.model.fields import Fields
from townkit.model.pursue import NOBODY, Watcher
from townkit.model.times import Context
from townkit.model.turn import Run

from .culture import Culture, named_after


class Scenario(Parameters):
    """What a town is grown from. A module of a scenario has one, with the name `scenario`."""

    name: str
    """As a reader sees it: `River town`."""
    site: Site
    size: MapSize = MapSize()
    context: Context
    peoples: tuple[Callable[[Site], Culture], ...]
    """The function that makes the culture, and not what it makes: `(northwest_europe.culture,)`. There can be
    only one so far."""
    closing: str = ""
    """What a reader is asked at the end of this town, in place of the culture's, if nothing that happened has
    a question."""
    first: int = param(1000, "year", "when the town begins")
    last: int = param(1750, "year", "when its story ends")
    turn: int = param(5, "years", "from one look at the town to the next", least=1)

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.name.strip():
            raise ValueError("a scenario needs a name")
        if self.first >= self.last:
            raise ValueError(f"{self} cannot run from {self.first} to {self.last}")
        if len(self.peoples) != 1:
            raise ValueError(
                f"{self} has {len(self.peoples)} peoples. So far there must be one: `(culture,)`"
            )

    def __str__(self) -> str:
        return f"the scenario '{self.name}'"

    @property
    def clock(self) -> Clock:
        return Clock(first=self.first, last=self.last, step=self.turn)


# ---- Put together


@dataclass(frozen=True, eq=False)
class Parts:
    """All that a town of one scenario is grown from. It is the same for every seed."""

    scenario: Scenario
    culture: Culture
    sorts: ActorSorts
    wear: Wear
    harms: tuple[OnFabric, ...]
    """The culture's, such as a fire, named after it."""
    context: Context
    site: Site
    """With the names of its processes after its own, as those of the shocks are after the context."""
    fields: Fields

    def words(self) -> Sentences:
        """The sentence for every reason that can be given in such a town."""
        words = Sentences()
        words.add_defaults(SENTENCES)
        for pack, sentences in self.sentences():
            words.add(pack, sentences)
        return words

    def sentences(self) -> Iterator[tuple[str, Mapping[str, str]]]:
        """All that the packs have written, by the key of the reason, with whose it is."""
        for sentences in (self.culture.words, self.sorts.sentences(), self.wear.sentences()):
            yield str(self.culture), sentences
        for harm in self.harms:
            yield str(self.culture), harm.sentences()
        for shock in self.context.shocks:
            yield str(self.context), shock.sentences()
        for process in self.site.processes:
            yield str(self.site), process.sentences()

    def run(self, land: Land, seed: int, watcher: Watcher = NOBODY) -> Run:
        """A run on a land of the site, in which nothing has happened yet."""
        return Run(
            World(land.ground, self.scenario.clock, seed),
            nature=self.site.processes,
            on_fabric=(*self.harms, self.wear),
            context=self.context,
            sorts=self.sorts,
            fields=self.fields,
            consequences=made_anew(IN_A_TOWN, {"materials": self.culture.materials}, spot_of(IN_A_TOWN)),
            noted=(
                partial(count_traffic, walking=self.culture.walking),
                Charts(self.fields, self.culture.maps),
                SeaBed(),
            ),
            watcher=watcher,
        )


def culture_of(scenario: Scenario) -> Culture:
    [people] = scenario.peoples
    made = people(scenario.site)
    if not is_of(made, Culture):
        raise TypeError(
            f"this function must give a Culture, and gave {shown(made)}. Does it end with `return`?"
        )
    return made


def spot_of_function(function: object) -> Spot | None:
    code = getattr(function, "__code__", None)
    return Spot(code.co_filename, code.co_firstlineno) if code else None


def put_together(scenario: Scenario) -> Parts:
    culture, context, site = culture_of(scenario), scenario.context, scenario.site
    shocks = tuple(named_after(context.name, shock) for shock in context.shocks)
    processes = tuple(named_after(site.name, process) for process in site.processes)
    sorts = culture.actors()
    fields = [*fields_of_every_town(walking=culture.walking), *site.own_fields(), *culture.fields]
    fields += emitted_fields(sorts, [field.name for field in fields])
    if culture.land_value:
        fields.append(land_value_field(culture.land_value, fields))
    return Parts(
        scenario=scenario,
        culture=culture,
        sorts=sorts,
        wear=culture.wear(),
        harms=culture.blows(),
        context=made_anew(context, {"shocks": shocks}, spot_of(context)),
        site=made_anew(site, {"processes": processes}, spot_of(site)),
        fields=Fields(fields),
    )


def begin_town(scenario: Scenario, seed: int, watcher: Watcher = NOBODY) -> Run:
    """The roads and the heart are there, and nobody lives here yet."""
    parts = put_together(scenario)
    land = scenario.site.make(seed, scenario.size)
    run = parts.run(land, seed, watcher)
    begin(run, land)
    bring_people(run)
    return run
