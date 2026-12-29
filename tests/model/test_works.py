"""Works: what takes longer than a turn goes up step by step, waits, changes hands, or stays unfinished."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from shapely import LineString, Polygon, box

from tests.model.small_world import act, add_plot, crossroads, land, make_street
from tests.model.stand_ins import arrive, eyes_of, founded, respond
from tests.model.toy_projects import BuildChapel, BuildRoom, DigOn, DigStone, Room, TakePlace
from townkit.common.centres import FAITH
from townkit.common.households import Households, homes_agree
from townkit.common.kinds import Building, Compound, Plot, Wall
from townkit.ground.maps import Place
from townkit.kernel.change import CheckFailed, Transaction
from townkit.kernel.clock import Clock
from townkit.kernel.reasons import Reason, Sentences
from townkit.kernel.records import Record, to_saved
from townkit.kernel.schema import schema_of
from townkit.kernel.world import World
from townkit.model.actors import ActorSorts, Aim, Body
from townkit.model.causes import above, none_stands
from townkit.model.projects import Case, Chosen, Options
from townkit.model.pursue import pursue
from townkit.model.wants import gather
from townkit.model.works import (
    LongProject,
    Part,
    Plan,
    Step,
    Works,
    finished,
    kept_ground_is_left_alone,
    works_that_keep,
)

PIOUS = above("piety", 0.5) & none_stands(Compound)
CHAPEL = BuildChapel(needs={"near.heart": 1.0})


def parish(project: LongProject[Any] = CHAPEL, name: str = "parish") -> Body:
    chapel = Aim(name="chapel", project=project, when=PIOUS, patience=10)
    return Body(name=name, title="the parish", aims=(chapel,))


def sorts_of(*bodies: Body) -> ActorSorts:
    return ActorSorts("a test", bodies)


def grow(world: World, sorts: ActorSorts, until: int, *, pious_until: int = 9999, threat: float = 0) -> None:
    """Turns in which people act, and nothing else happens. The first is the present one."""
    while True:
        piety = 1 if world.year < pious_until else 0
        respond(world, sorts, {"piety": piety, "threat": threat})
        if world.year >= until:
            return
        world.advance()


def started(step: int = 10, project: LongProject[Any] = CHAPEL) -> tuple[World, ActorSorts]:
    world = crossroads(step, checks=[kept_ground_is_left_alone])
    founded(world, parish(project))
    return world, sorts_of(parish(project))


def only_works(world: World) -> Works:
    [works] = world.ask.ever(Works)
    return works


def rooms(world: World) -> list[tuple[str, int]]:
    return [(one.use, one.start) for one in world.ask.ever(Building)]


# ---- Finished, and stopped


def test_a_works_is_founded_and_goes_up_in_steps() -> None:
    world, sorts = started()
    grow(world, sorts, 1000)
    works = only_works(world)
    assert (works.title, works.end, rooms(world)) == ("Chapel", None, [])
    grow(world, sorts, 1040)
    # 8, 14 and 6 years: over in 1008, 1022 and 1028, and seen on the next date of the run.
    assert rooms(world) == [("choir", 1010), ("nave", 1030), ("tower", 1030)]
    assert (works.end, works.finished) == (1030, True)
    assert works.why == Reason("parish.chapel.done")
    keys = [entry.why.key for entry in world.history.of(works.id)]
    assert keys == ["parish.chapel.near.heart", *["parish.chapel.step"] * 3]
    words = Sentences()
    words.add("a test", sorts.sentences())
    row = to_saved(works, words)
    assert row["why"] == "It is finished"
    assert row["finished"] is True
    assert str(row["decided"]).startswith("['near.heart', ")
    assert len(works.parts) == 4
    schema: Any = schema_of([Works])
    Draft202012Validator(schema["$defs"]["works"]).validate(row)


def test_it_stops_when_its_cause_is_gone_and_goes_on_when_it_is_back() -> None:
    world, sorts = started()
    grow(world, sorts, 1070, pious_until=1025)
    works = only_works(world)
    assert (works.end, works.finished) == (None, False)
    assert rooms(world) == [("choir", 1010)]
    assert works.in_hand == 12
    world.advance()
    # Two years are left of the nave, and six of the tower.
    grow(world, sorts, 1080)
    assert rooms(world) == [("choir", 1010), ("nave", 1080), ("tower", 1080)]
    assert works.finished


def test_what_is_half_built_does_not_count_as_the_thing() -> None:
    world, sorts = started()
    grow(world, sorts, 1010)
    [yard] = world.ask.standing(Compound)
    # It stands, and is seen, and one can pray in the choir. But it is no finished chapel.
    assert yard.centre_of == (FAITH,)
    assert finished(world.ask, Compound) == []
    assert finished(world.ask, Building) == []
    grow(world, sorts, 1030)
    assert finished(world.ask, Compound) == [yard]
    # Once it stands, nobody wants another.
    grow(world, sorts, 1100)
    assert len(world.ask.ever(Works)) == 1


def test_what_was_given_up_for_good_is_still_not_the_thing() -> None:
    world, sorts = started()
    grow(world, sorts, 1010)
    with act(world) as tx:
        tx.end(only_works(world))
    assert finished(world.ask, Compound) == []


# ---- Years, and not turns


@pytest.mark.parametrize("step", [1, 2, 5, 7, 10])
def test_shorter_turns_give_the_same_works(step: int) -> None:
    world, sorts = started(step)
    grow(world, sorts, 1050)
    works = only_works(world)
    assert works.finished
    assert [use for use, _ in rooms(world)] == ["choir", "nave", "tower"]
    for (_, year), over in zip(rooms(world), (1008, 1022, 1028), strict=True):
        assert over <= year < over + step


def test_what_fits_in_a_turn_is_one_act_whatever_it_is() -> None:
    world, sorts = started(30)
    before = len(world.history.acts)
    grow(world, sorts, 1000)
    assert len(world.history.acts) == before + 1
    works = only_works(world)
    assert (works.start, works.end, works.finished) == (1000, 1000, True)
    assert [use for use, _ in rooms(world)] == ["choir", "nave", "tower"]


@dataclass(frozen=True, eq=False)
class Storey(Part):
    outline: Polygon


class RaiseStorey(Step[Storey]):
    because: str = "The {part} is built"

    def build(self, tx: Transaction, works: Works, part: Storey) -> list[Any]:
        return [tx.add(Building, geom=part.outline, plot=0, material="timber", use=part.name, floors=1)]


class BuildHut(LongProject[None]):
    """A hut of 26 weeks, in three parts."""

    name: str = "hut"
    because: str = "A roof is wanted"
    title: str = "Hut"
    step: Step[Any] = RaiseStorey()

    def options(self, case: Case) -> Options[None]:
        return Options([None])

    def years(self, option: None) -> float:
        return 0.5

    def begin(self, tx: Transaction, chosen: Chosen[None]) -> Plan:
        ground = box(100, 200, 110, 210)
        names = ("frame", "walls", "roof")
        return Plan(ground, tuple(Storey(name=name, years=0.5 / 3, outline=ground) for name in names))


@pytest.mark.parametrize(("clock", "acts"), [(Clock(first=0, last=90, step=1), 1), (None, 4)])
def test_a_hut_is_a_works_too_if_a_turn_is_a_week(clock: Clock | None, acts: int) -> None:
    weekly = clock or Clock(first=0, last=90, step=1, dates_per_year=52)
    world = World(land().ground, weekly, seed=1)
    roof = Aim(name="roof", project=BuildHut(), when=none_stands(Building))
    commune = Body(name="commune", title="the commune", aims=(roof,))
    founded(world, commune)
    grow(world, sorts_of(commune), 40)
    assert only_works(world).finished
    # The first act of all brought the commune.
    assert len(world.history.acts) == 1 + acts
    # It is done in the 26th week, or at once.
    assert only_works(world).end == (0 if clock else 26)


# ---- The ground that is kept


def test_others_may_build_there_once_nobody_has_worked_on_it_for_long() -> None:
    world, sorts = started()
    grow(world, sorts, 1010)
    works = only_works(world)
    corner = works.geom.representative_point().buffer(3)
    # Worked on in 1010, and its holder had until 1020 to go on. After that it is kept for 20 years.
    grow(world, sorts, 1040, pious_until=1015)
    assert works_that_keep(world.ask, corner) == [works]
    with pytest.raises(
        CheckFailed, match=r"plot \d+ stands on the ground of works \d+, which is kept until 1040"
    ):
        with act(world) as tx:
            add_plot(tx, (corner.centroid.x, corner.centroid.y))
    # A street may cross it.
    make_street(world, (140, 60), (160, 200))
    world.advance()
    assert works_that_keep(world.ask, corner) == []
    with act(world) as tx:
        add_plot(tx, (corner.centroid.x, corner.centroid.y))
    assert len(world.ask.standing(Plot)) == 1


class CarefulRoom(BuildRoom):
    """It sees when somebody lives in the yard, and then there is nothing that can be built."""

    def next_parts(self, case: Case, works: Works) -> Options[Room]:
        return Options([]) if case.ask.near(Plot, works.geom, 0) else super().next_parts(case, works)


def test_a_works_that_others_have_built_over_is_given_up_and_begun_elsewhere() -> None:
    project = BuildChapel(needs={"near.heart": 1.0}, step=CarefulRoom())
    world, sorts = started(project=project)
    grow(world, sorts, 1050, pious_until=1015)
    old = only_works(world)
    middle = old.geom.centroid
    with act(world) as tx:
        add_plot(tx, (middle.x, middle.y))
    grow(world, sorts, 1050)
    _, new = world.ask.ever(Works)
    assert (old.end, old.finished, old.why) == (1050, False, Reason("parish.chapel.given_up"))
    assert (new.start, new.end) == (1050, None)
    assert new.geom.disjoint(old.geom)


def test_as_long_as_its_ground_is_kept_a_works_in_trouble_waits() -> None:
    project = BuildChapel(needs={"near.heart": 1.0}, step=CarefulRoom())
    world, sorts = started(project=project)
    grow(world, sorts, 1010)
    blocked = only_works(world)
    middle = blocked.geom.centroid
    with act(world) as tx:
        # The check would refuse it if it were not a part.
        tx.change(blocked).parts.append(add_plot(tx, (middle.x, middle.y)).id)
    grow(world, sorts, 1030)
    assert len(world.ask.ever(Works)) == 1
    assert blocked.end is None


# ---- Whose it is, and what comes first


def test_another_takes_it_over_when_its_holder_is_gone() -> None:
    world = crossroads()
    first, second = parish(), parish(name="canons")
    holder = founded(world, first)
    grow(world, sorts_of(first, second), 1010)
    canons = founded(world, second)
    # As long as the parish builds, the canons do not touch it: they begin one of their own.
    with act(world) as tx:
        tx.end(holder, Reason("dissolved"))
    grow(world, sorts_of(first, second), 1040)
    works = only_works(world)
    assert works.finished
    assert works.holder == canons.id
    steps = world.history.of(works.id)
    assert [one.why.key for one in steps] == [
        "parish.chapel.near.heart",
        "parish.chapel.step",
        *["canons.chapel.step"] * 2,
    ]


def test_another_takes_it_over_when_it_has_stood_still_too_long() -> None:
    world = crossroads()
    weary, canons = parish(), parish(name="canons")
    founded(world, weary)
    grow(world, sorts_of(weary, canons), 1070, pious_until=1015)
    works = only_works(world)
    second = founded(world, canons)
    alone = eyes_of(world, sorts_of(weary, canons), {"piety": 1})
    [want] = [one for one in gather(alone) if one.actor is second]
    pursue(world, alone, want)
    assert (works.holder, works.worked_on, works.in_hand) == (second.id, 1070, 12)
    assert only_works(world) is works


def two_wants(patience: float) -> Body:
    """A ruler who wants a wall while there is a threat, besides a chapel."""
    chapel = Aim(name="chapel", project=CHAPEL, when=PIOUS, patience=10)
    raids = above("threat", 0.5) & none_stands(Wall)
    wall = Aim(name="wall", project=BuildWall(), when=raids, patience=patience)
    return Body(name="ruler", title="the ruler", aims=(chapel, wall))


class RaiseStretch(Step[Part]):
    because: str = "The {part} is raised"

    def build(self, tx: Transaction, works: Works, part: Part) -> list[Any]:
        number = len(works.parts)
        line = LineString([(20 + 20 * number, 270), (40 + 20 * number, 270)])
        return [tx.add(Wall, geom=line, title="Wall", material="stone")]


class BuildWall(LongProject[None]):
    name: str = "wall"
    because: str = "Raids are common"
    title: str = "Town wall"
    step: Step[Any] = RaiseStretch()

    def options(self, case: Case) -> Options[None]:
        return Options([None])

    def years(self, option: None) -> float:
        return 30

    def begin(self, tx: Transaction, chosen: Chosen[None]) -> Plan:
        return Plan(box(18, 266, 90, 274), tuple(Part(f"stretch {one}", 10) for one in (1, 2, 3)))


def test_one_crew_goes_on_with_what_has_most_urgency_for_each_year_that_is_left() -> None:
    ruler = two_wants(patience=5)
    sorts = sorts_of(ruler)
    world = crossroads()
    founded(world, ruler)
    grow(world, sorts, 1010)
    chapel = only_works(world)
    assert len(chapel.parts) == 2
    # 0.1 a year over the 18 years left of the chapel is 0.0056. The wall has 0.2 over 30, which is 0.0067.
    world.advance()
    grow(world, sorts, 1040, threat=0.51)
    wall = world.ask.ever(Works)[1]
    assert (wall.title, wall.start, len(wall.parts)) == ("Town wall", 1020, 2)
    assert (len(chapel.parts), chapel.in_hand) == (2, 2)
    world.advance()
    grow(world, sorts, 1070, threat=0.51)
    assert (wall.end, wall.finished) == (1050, True)
    assert (chapel.end, chapel.finished) == (1070, True)


def test_a_nearly_finished_works_is_finished_before_another_is_begun() -> None:
    ruler = two_wants(patience=8)
    world = crossroads()
    founded(world, ruler)
    grow(world, sorts_of(ruler), 1020)
    chapel = only_works(world)
    world.advance()
    grow(world, sorts_of(ruler), 1030, threat=0.51)
    # 0.125 over 30 years, against 0.1 over the 8 that are left.
    assert chapel.finished
    assert [one.start for one in world.ask.ever(Works)] == [1000]
    world.advance()
    grow(world, sorts_of(ruler), 1040, threat=0.51)
    assert [one.start for one in world.ask.ever(Works)] == [1000, 1040]


# ---- Whole or not at all


class NoTower(BuildRoom):
    def build(self, tx: Transaction, works: Works, part: Room) -> Sequence[Record[Any]]:
        if part.name == "tower":
            tx.give_up("no stone is left")
        return super().build(tx, works, part)


def test_in_one_act_it_is_whole_or_not_at_all_and_in_steps_it_stands_still() -> None:
    project = BuildChapel(needs={"near.heart": 1.0}, step=NoTower())
    world, sorts = started(30, project)
    before = len(world.history.acts)
    grow(world, sorts, 1000)
    assert len(world.history.acts) == before
    assert world.ask.ever(Compound) == []
    world, sorts = started(10, project)
    grow(world, sorts, 1040)
    assert [use for use, _ in rooms(world)] == ["choir", "nave"]
    assert only_works(world).end is None


class Hasty(BuildChapel):
    def years(self, option: Place) -> float:
        return 5


def test_a_project_that_says_less_than_its_plan_is_refused() -> None:
    world, sorts = started(project=Hasty())
    with pytest.raises(
        ValueError, match="'build_chapel' says that it fits in a turn, and its plan is longer"
    ):
        grow(world, sorts, 1000)


# ---- An open plan


@pytest.mark.parametrize("step", [2, 5, 10])
def test_with_an_open_plan_each_step_picks_the_next(step: int) -> None:
    dig = DigStone(step=DigOn(needs={"water": 5.0}, because_of={"water": "{here} near the water"}))
    aim = Aim(name="stone", project=dig, when=above("piety", 0.5) & none_stands(Compound))
    masons = Body(name="masons", title="masons", aims=(aim,))
    world = crossroads(step)
    founded(world, masons)
    grow(world, sorts_of(masons), 1000)
    works = only_works(world)
    first = works.geom
    grow(world, sorts_of(masons), 1030)
    assert works.finished
    pits = [pit.geom.centroid for pit in world.ask.standing(Compound)]
    # It goes towards the water, whatever the turns are, and the ground it takes grows with it.
    assert [(round(pit.x), round(pit.y)) for pit in pits] == [
        (100, 220),
        (100, 196),
        (83, 179),
        (83, 155),
        (66, 138),
    ]
    assert works.geom.area > 3 * first.area
    assert works.plan == ()


# ---- A house and a works live by the same turn


def test_homes_keep_off_the_ground_of_a_works() -> None:
    home = TakePlace(needs={"near.heart": 4.0})
    people = Households(name="household", title="household", home=home)
    body = parish()
    world = crossroads(checks=[kept_ground_is_left_alone, homes_agree])
    founded(world, body)
    cohort = founded(world, people)
    sorts = sorts_of(body)
    everybody = ActorSorts("a test", [people, body])
    grow(world, sorts, 1000)
    arrive(world, cohort, 40)
    grow(world, everybody, 1030)
    assert len(world.ask.standing(Plot)) == 40
    assert only_works(world).finished
