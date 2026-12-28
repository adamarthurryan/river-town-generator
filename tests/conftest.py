"""`pytest` runs the quick set, `pytest --full` everything."""
import pytest


def pytest_addoption(parser): parser.addoption('--full', action='store_true', help='also grow a few whole towns of every scenario (some minutes)')


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    if not config.getoption('--full'):
        slow = [i for i in items if i.get_closest_marker('full')]; config.hook.pytest_deselected(items=slow); items[:] = [i for i in items if i not in slow]
