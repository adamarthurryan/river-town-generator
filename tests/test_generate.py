"""The command line. The towns are stood in for, so nothing is grown."""
import runpy, sys
from types import SimpleNamespace
import pytest
import towns
from rivertown import export, town

pytestmark = pytest.mark.xdist_group('tools')
SIZES = {1: 40, 2: None, 3: 300}                       # households by seed; for 2 the generator fails


@pytest.fixture
def run(monkeypatch, tmp_path, capsys):
    """Runs generate.py in an empty folder: how it stopped, the files it wrote, and what it said."""
    class Grown:
        def __init__(self, seed, *_): self.seed = seed
        def run(self):
            if SIZES[self.seed] is None: raise town.Reject('a lane crosses open water')
            return SimpleNamespace(name='Testham', households=SIZES[self.seed], log=[])
    monkeypatch.setattr(town, 'Town', Grown); monkeypatch.setattr(export, 'export', lambda T, out, *_: open(out, 'w').write('x')); monkeypatch.chdir(tmp_path)
    def go(*args):
        monkeypatch.setattr(sys, 'argv', ['generate.py', *args]); code = 0
        try: runpy.run_path(f'{towns.ROOT}/generate.py', run_name='__main__')
        except SystemExit as stop: code = stop.code
        return code, [p.name for p in tmp_path.glob('web/*')], capsys.readouterr().out
    return go


def test_a_small_town_is_kept(run): code, files, said = run('1'); assert (code, files) == (0, ['town-1.json']) and '40 households at the end' in said


def test_at_least(run): code, files, said = run('1', '--at-least', '100'); assert (code, files) == (1, []) and 'Testham has 40 households at the end, fewer than 100' in said


def test_at_least_with_reroll(run): code, files, said = run('1', '--at-least', '100', '--reroll'); assert (code, files) == (0, ['town-3.json']) and 'seed 2: the generator failed: a lane crosses open water' in said


def test_reroll_alone_is_for_failures(run): assert run('1', '--reroll')[1] == ['town-1.json'] and run('2')[0] == 1
