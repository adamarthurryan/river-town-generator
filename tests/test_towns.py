"""The rules, on whole towns, on small ones and on the towns saved for the viewer."""
import pytest
import known, rules, towns

SEEDS = 1, 2, 3
QUICK = 'rivertown', 1                       # the one whole town of the quick set


def one(*town, marks=()): return pytest.param(*town, marks=[pytest.mark.xdist_group(' '.join(map(str, town))), *marks], id=' '.join(map(str, town)))


@pytest.mark.parametrize('rule', rules.RULES)
@pytest.mark.parametrize('name, seed', [one(n, s, marks=[pytest.mark.full] * ((n, s) != QUICK)) for n in towns.SCENARIOS for s in SEEDS])
def test_whole_town(name, seed, rule):
    T = towns.whole(name, seed); assert not known.differences(f'{name} {seed}', rule, rules.RULES[rule](rules.from_town(T)))


@pytest.mark.parametrize('name, seed', [one(n, s, marks=[pytest.mark.full] * ((n, s) != QUICK)) for n in towns.SCENARIOS for s in SEEDS])
def test_whole_town_reads_only_what_is_declared(name, seed):
    assert not towns.undeclared(towns.whole(name, seed))


@pytest.mark.parametrize('name', [pytest.param(n, marks=pytest.mark.xdist_group(f'small {n}')) for n in towns.SCENARIOS])
def test_small_town(name):
    """Every scenario grows a small town with no events."""
    T = towns.small(name); assert 55 <= T.households <= 65 and not rules.problems(rules.from_town(T))


@pytest.mark.parametrize('name', [pytest.param(n, marks=pytest.mark.xdist_group(f'small {n}')) for n in towns.SCENARIOS])
def test_hamlet(name):
    """A town that stays a handful of houses is kept, and obeys the rules like any other."""
    T = towns.small(name, houses=8, years=200); assert 0 < T.households <= 14 and not rules.problems(rules.from_town(T))


@pytest.mark.parametrize('name', towns.VIEWER)
def test_viewer_town(name):
    R = rules.from_file(towns.saved(name)); assert not [d for rule in rules.RULES for d in known.differences(name, rule, rules.RULES[rule](R))]
