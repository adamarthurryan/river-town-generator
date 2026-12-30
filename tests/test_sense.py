"""Agents stand where their needs say they want to, better than chance (`sense.py`). The measure is tried on made-up plots, and in the full set on whole towns
and on dull ones, where no trade may pass."""
import os, pickle
import numpy as np
import pytest
import known, sense, towns
from test_towns import SEEDS, one


# ---- the measure itself
def made_up(seed, picks, emits=None):
    """Two towns of 300 plots with a field for `east` and one for `noise`, each at random. `picks` chooses 12 of the 200 plots that were free, from the
    random numbers, the plots and the fields."""
    out = []
    for n in range(2):
        rng = np.random.default_rng([seed, n]); xy = rng.uniform(0, 500, (300, 2)); f = np.array([xy[:, 0] / 500, rng.random(300)]); free = np.arange(200); mine = np.asarray(picks(rng, xy, f))
        out.append(sense.read({'baker': sense.View({'east': 2., 'noise': 1.5}, f, xy, mine, [free] * len(mine), np.arange(300), {'noise': emits} if emits else {})}, n))
    return {r.need: r for r in sense.judge(out)}

anywhere = lambda rng, xy, f: rng.choice(200, 12, replace=False)


def test_a_planted_pattern_is_found():
    got = made_up(1, lambda rng, xy, f: np.argsort(-f[0, :200] + rng.normal(0, .3, 200))[:12]); assert got['east'].clear and got['east'].score > 4 and not got['noise'].clear


def test_the_wrong_way_does_not_pass():
    got = made_up(1, lambda rng, xy, f: np.argsort(f[0, :200])[:12]); assert not got['east'].clear and got['east'].score < -4 and got['east'].chance > .99


def test_random_plots_show_no_pattern():
    """In 40 batches, none passes, and chance does as well about half the time."""
    got = [made_up(s, anywhere)['east'] for s in range(40)]; assert not any(r.clear for r in got) and .35 < np.mean([r.chance for r in got]) < .65


def test_kin():
    """An agent that gives a thing off is compared with others that would. At random it shows nothing; crowded together it does."""
    near = lambda rng, xy, f: np.argsort(np.hypot(*(xy[:200] - 250).T))[:12]
    assert not made_up(1, anywhere, (1., 60))['noise'].clear and made_up(1, near, (1., 60))['noise'].clear


def test_as_good_as_chance_is_not_better():
    """Most places have none of it, and so do the agent's. Half the draws and more are as good."""
    rng = np.random.default_rng(1); f = np.array([(np.arange(300) < 20) * 1.]); every = np.arange(300)
    v = sense.View({'flood': -1.}, f, rng.random((300, 2)), every[50:53], [every] * 3, every, {}); (r,) = sense.judge([sense.read({'baker': v}, n) for n in range(3)]); assert r.score > 0 and r.chance > .4 and not r.clear


def test_strong_needs_go_by_pull():
    """The weight times the spread, so a big weight on a field that hardly varies is not strong, and one with no spread is not judged."""
    rng = np.random.default_rng(1); f = np.array([rng.random(300), rng.random(300) / 100, np.ones(300)]); every = np.arange(300)
    v = sense.View({'wide': 1., 'narrow': 20., 'flat': 50.}, f, rng.random((300, 2)), every[:9], [every] * 9, every, {}); got = {r.need: r.strong for r in sense.judge([sense.read({'baker': v}, 1)])}; assert got == {'wide': True, 'narrow': False}


def test_a_grown_town_remembers_what_there_was_to_choose():
    T = towns.small('harbour'); got = sense.views(T); trades = [p for p in T.plots.values() if p['trade'] and not p['empty']]
    assert sum(len(got[a].mine) for a in T.people.trades if a in got) == len(trades) > 5 and all(len(m) > 50 for v in got.values() for m in v.among)


def test_a_new_town_tells_what_there_was_to_choose():
    """The new generator: each place that was taken is one of those that were left that day, and those are many."""
    got, why = sense.new_views(os.path.join(os.path.dirname(__file__), 'author', 'hamlet.py'), 1); assert not why and {'household', 'fisher'} <= set(got)
    for v in got.values(): assert len(v.mine) == len(v.among) and all(m[0] <= i <= m[-1] for i, m in zip(v.mine, v.among)) and min(map(len, v.among)) > 50 and v.fields.shape[1] == len(v.town)
    assert sense.read(got, 1)


# ---- whole towns
def together(tmp_path_factory, batch, seed, reading):
    """Puts a town's reading with the others of its batch. The towns are grown in several processes, so whichever is last gets them all, and the others None."""
    base = tmp_path_factory.getbasetemp(); base = (base.parent if 'PYTEST_XDIST_WORKER' in os.environ else base) / 'sense'; base.mkdir(exist_ok=True)
    (base / f'{batch} {seed}.new').write_bytes(pickle.dumps(reading)); os.replace(base / f'{batch} {seed}.new', base / f'{batch} {seed}'); files = [base / f'{batch} {s}' for s in SEEDS]
    return [r for f in files if (r := pickle.loads(f.read_bytes())) is not None] if all(f.exists() for f in files) else None


@pytest.mark.full
@pytest.mark.parametrize('name, seed', [one(n, s) for n in towns.SCENARIOS for s in SEEDS])
def test_agents_beat_chance(name, seed, tmp_path_factory):
    """Judged once for each scenario, in the test of the town that is ready last. It uses the towns that the rules are tried on."""
    reading = sense.read(sense.views(towns.whole(name, seed)), seed)
    if (all_ := together(tmp_path_factory, name, seed, reading)) is None: return
    rows = sense.judge(all_); assert not known.senseless(name, rows), '\n'.join(sense.table(rows))


@pytest.mark.full
@pytest.mark.parametrize('name, seed', [pytest.param(n, s, marks=pytest.mark.xdist_group(f'new {n} {s}'), id=f'new {n} {s}') for n in ('rivertown', 'medina') for s in SEEDS])
def test_new_agents_beat_chance(name, seed, tmp_path_factory):
    """The same, for the scenarios of the new generator. It grows its own towns."""
    reading, why = sense.one_new(name, seed); assert not why
    if (all_ := together(tmp_path_factory, f'new {name}', seed, reading)) is None: return
    rows = sense.judge(all_); assert not known.senseless(name, rows, new=True), '\n'.join(sense.table(rows))


@pytest.mark.full
@pytest.mark.parametrize('seed', [pytest.param(s, marks=pytest.mark.xdist_group(f'dull {s}')) for s in SEEDS])
def test_dull_trades_do_not(seed, tmp_path_factory):
    """No events, and trades that do not care where they are. If one passes, the measure is wrong."""
    reading, why = sense.one('rivertown', seed, True); assert not why
    if (all_ := together(tmp_path_factory, 'dull', seed, reading)) is None: return
    rows = sense.judge(all_); good = sense.verdicts(rows); assert set(good) == {'tanner', 'dyer', 'smith', 'church'} and all(good[a] != 'yes' for a in good if a != 'church'), '\n'.join(sense.table(rows))
