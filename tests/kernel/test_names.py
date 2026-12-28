"""A name that is not known is refused with the nearest one."""

from townkit.kernel.names import not_known


def test_the_nearest_name_and_all_names_are_given() -> None:
    text = not_known("the field", "flow.bellow", ["wet", "flow.below"])
    assert text == "the field 'flow.bellow' is not known. Did you mean 'flow.below'? Known: flow.below, wet."


def test_no_guess_is_made_if_nothing_is_near() -> None:
    assert not_known("the field", "salt", ["wet"]) == "the field 'salt' is not known. Known: wet."
    assert not_known("the field", "salt", []) == "the field 'salt' is not known. Known: none."
