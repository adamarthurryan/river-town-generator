"""A name that is not known is refused with the nearest one."""

import sys
from types import ModuleType

import pytest

from townkit.kernel.names import not_declared, not_known


def test_the_nearest_name_and_all_names_are_given() -> None:
    text = not_known("the field", "flow.bellow", ["wet", "flow.below"])
    assert text == "the field 'flow.bellow' is not known. Did you mean 'flow.below'? Known: flow.below, wet."


def test_no_guess_is_made_if_nothing_is_near() -> None:
    assert not_known("the field", "salt", ["wet"]) == "the field 'salt' is not known. Known: wet."
    assert not_known("the field", "salt", []) == "the field 'salt' is not known. Known: none."


def refused_import(code: str) -> str:
    with pytest.raises(ImportError) as refused:
        exec(code)
    return not_declared(refused.value)


def test_a_misspelt_import_is_refused_with_the_nearest(monkeypatch: pytest.MonkeyPatch) -> None:
    words = ModuleType("land.words")
    vars(words).update(FLOW=1, SHORE=2, _hidden=3)
    monkeypatch.setitem(sys.modules, "land", ModuleType("land"))
    monkeypatch.setitem(sys.modules, "land.words", words)
    assert refused_import("from land.words import FLWO") == (
        "land.words: the name 'FLWO' is not known. Did you mean 'FLOW'? Known: FLOW, SHORE."
    )


def test_another_fault_of_an_import_keeps_its_own_text() -> None:
    assert refused_import("import no_such_module") == "No module named 'no_such_module'"
