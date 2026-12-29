"""Where a thing was written, and how the next mistake is found after the first."""

import sys
from pathlib import Path
from types import ModuleType

import pytest

from townkit.kernel.params import Parameters, guess, made_anew, param, parameters_of, spot_of
from townkit.kernel.refusals import Spot, gathering, refuse


class Kiln(Parameters):
    name: str
    title: str
    heat: float = param(guess(900.0), "degrees", "how hot it gets", least=0)
    takes: tuple[int, int] = param((1, 3), "days", "for one load")


def line_of(text: str) -> int:
    """The first line of this file that begins so."""
    lines = Path(__file__).read_text(encoding="utf-8").splitlines()
    return next(number for number, line in enumerate(lines, start=1) if line.strip().startswith(text))


def test_a_thing_knows_the_line_on_which_its_call_begins() -> None:
    kiln = Kiln(
        name="first",
        title="First kiln",
    )
    assert spot_of(kiln) == Spot(__file__, line_of("kiln = Kiln("))


def test_a_spot_is_told_from_where_one_is(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    assert str(Spot(str(tmp_path / "packs" / "kiln.py"), 3)) == "packs/kiln.py:3"
    assert str(Spot("/elsewhere/kiln.py", 3)) == "/elsewhere/kiln.py:3"


def test_a_function_elsewhere_names_who_called_it(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    file = tmp_path / "kilns.py"
    module = ModuleType("kilns")
    monkeypatch.setitem(sys.modules, "kilns", module)
    code = "def make(Kiln):\n    return Kiln(name='a', title='b')\n"
    exec(compile(code, str(file), "exec"), vars(module))
    spot = spot_of(vars(module)["make"](Kiln))
    assert spot == Spot(str(file), 2)
    assert spot is not None
    assert spot.by == Spot(__file__, line_of('spot = spot_of(vars(module)["make"]'))
    assert "(called from " in str(spot)


def test_a_refusal_is_raised_unless_they_are_gathered() -> None:
    with pytest.raises(ValueError, match="no clay"):
        refuse(ValueError("no clay"), None)
    with gathering() as found:
        refuse(ValueError("no clay"), None)
        refuse(ValueError("no clay"), None)
        refuse(ValueError("no wood"), Spot("/kiln.py", 1))
    assert [str(one) for one in found] == ["no clay", "/kiln.py:1: no wood"]


def test_each_fault_of_one_call_is_found() -> None:
    with gathering() as found:
        kiln = Kiln(name="a", tittle="b", heat=-5, takes=4)  # pyright: ignore[reportCallIssue, reportArgumentType]
    texts = [one.text for one in found]
    assert len(texts) == 3
    assert "Did you mean 'title'?" in texts[0]
    assert any("Kiln.heat must be 0 or more" in text for text in texts)
    assert any("Kiln.takes must be of type tuple[int, int], not 4" in text for text in texts)
    # The object is there all the same, and sound enough to look for more.
    assert (kiln.title, kiln.heat, kiln.takes) == ("b", 900.0, (1, 3))


def test_a_missing_text_has_another_in_its_place() -> None:
    with gathering() as found:
        kiln = Kiln(name="a")  # pyright: ignore[reportCallIssue]
    assert [one.text for one in found] == ["Kiln needs more than it was given. Missing: title (text)"]
    assert kiln.title == "<title>"


def test_what_is_made_anew_keeps_its_guesses() -> None:
    kiln = Kiln(name="a", title="b", takes=guess((2, 4)))
    other = made_anew(kiln, {"heat": 700}, spot_of(kiln))
    assert {one.name: (one.value, one.guess) for one in parameters_of(other)} == {
        "heat": (700, False),
        "takes": ((2, 4), True),
    }
    assert kiln.heat == 900
