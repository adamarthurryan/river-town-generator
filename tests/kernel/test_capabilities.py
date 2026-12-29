"""What a part needs and no part provides is refused by name, before anything is grown."""

from typing import Any

import pytest

from townkit.kernel.capabilities import Capability, Contract, check_contracts

FLOW = Capability("feature.flow", "water that runs one way")
SHORE = Capability("feature.shore", "the edge of a sea")
SALT = Capability("salt", "a place where salt is made")

COAST = Contract("the site 'coast'", provides=[SHORE])
DELTA = Contract("the site 'delta'", provides=[FLOW, SHORE])
DOWNSTREAM = Contract("the field 'downstream'", requires=[FLOW])
PANS = Contract("the project 'salt pans'", provides=[SALT], requires=[SHORE])
FISH = Contract("the project 'salted fish'", requires=[SALT, SHORE])


def refusal_of(*contracts: Contract) -> list[str]:
    with pytest.raises(LookupError) as refused:
        check_contracts(contracts)
    return str(refused.value).splitlines()


# ---- Matching


def test_parts_that_fit_together_pass_in_any_order() -> None:
    check_contracts([DOWNSTREAM, FISH, PANS, DELTA])
    check_contracts([])


def test_what_is_missing_is_named_with_who_needs_it_and_what_there_is() -> None:
    assert refusal_of(COAST, PANS, DOWNSTREAM) == [
        "the field 'downstream' needs 'feature.flow' (water that runs one way), which no part here provides. "
        "The nearest by name is 'feature.shore' (the edge of a sea).",
        "Provided: 'feature.shore' by the site 'coast', 'salt' by the project 'salt pans'.",
    ]


def test_all_that_is_missing_is_told_at_once() -> None:
    assert refusal_of(FISH, DOWNSTREAM) == [
        "the project 'salted fish' needs 'salt' (a place where salt is made), which no part here provides.",
        "the project 'salted fish' needs 'feature.shore' (the edge of a sea), which no part here provides.",
        "the field 'downstream' needs 'feature.flow' (water that runs one way), which no part here provides.",
        "Provided: nothing.",
    ]


def test_several_parts_may_provide_the_same_and_one_part_may_have_two_of_it() -> None:
    two_rivers = Contract("the site 'two rivers'", provides=[FLOW, FLOW])
    canal = Contract("the project 'canal'", provides=[FLOW])
    check_contracts([two_rivers, canal, DOWNSTREAM])
    assert refusal_of(two_rivers, canal, PANS)[-1] == (
        "Provided: 'feature.flow' by the site 'two rivers' and the project 'canal', "
        "'salt' by the project 'salt pans'."
    )


# ---- Asking one part


def test_a_part_says_whether_it_has_something() -> None:
    assert DELTA.has(FLOW)
    assert not COAST.has(FLOW)
    assert not PANS.has(SHORE), "what is required is not provided"


# ---- What is not a capability at all


@pytest.mark.parametrize("name", ["feature.shroe", "feature.shore"])
def test_a_name_in_quotes_is_refused_and_is_never_a_silent_no(name: str) -> None:
    text: Any = name
    refusal = rf"^the site 'coast': '{name}' is not a capability\. Import the constant that declares it"
    with pytest.raises(TypeError, match=refusal):
        COAST.has(text)
    with pytest.raises(TypeError, match=refusal):
        Contract("the site 'coast'", requires=[text])
    with pytest.raises(TypeError, match=refusal):
        Contract("the site 'coast'", provides=[text])


def test_two_of_one_name_are_the_same() -> None:
    assert Capability("salt", "in other words") == SALT


@pytest.mark.parametrize(("name", "meaning"), [("", "something"), ("salt", " ")])
def test_a_capability_without_a_name_or_a_meaning_is_refused(name: str, meaning: str) -> None:
    with pytest.raises(ValueError, match="a capability needs a name and a meaning"):
        Capability(name, meaning)
