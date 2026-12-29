"""Capabilities: what one part has and another needs, matched before anything is grown.

    FLOW = Capability("feature.flow", "water that runs one way")

    delta = Contract("the site 'delta'", provides=[FLOW])
    delta.has(FLOW)                                             # for an `if` in a pack
    check_contracts([delta, Contract("the field 'downstream'", requires=[FLOW])])

A capability is declared once, as a constant, and imported by whoever provides or needs it. So a misspelt one
is found by the type checker, and refused at the import, which `names.not_declared` puts into words with the
nearest match. There is no list of all that are declared.

**Provided** means that one of the parts has it, or could make it. A site has its river from the start. What
people make comes and goes, and is provided by whatever can make it. Whether it is there now is a question for
`ask`, and the answer may be no.
"""

from collections.abc import Iterable
from dataclasses import dataclass, field

from .names import nearest


@dataclass(frozen=True, slots=True)
class Capability:
    """Something that one part can rely on another for. Two of one name are the same."""

    name: str
    meaning: str = field(compare=False)
    """What it is, in a few words. This is read in a refusal, and in the guide to the vocabulary."""

    def __post_init__(self) -> None:
        if not self.name.strip() or not self.meaning.strip():
            raise ValueError(f"a capability needs a name and a meaning: {self!r}")

    def __str__(self) -> str:
        return f"'{self.name}' ({self.meaning})"


class Contract:
    """What one part provides and requires. A part is a site, a context, a project, a field, and so on."""

    def __init__(
        self, whose: str, *, provides: Iterable[Capability] = (), requires: Iterable[Capability] = ()
    ) -> None:
        self.whose = whose
        """The part, as a refusal names it: "the site 'delta'"."""
        self.provides = tuple(provides)
        self.requires = tuple(requires)
        for capability in self.provides + self.requires:
            self._refuse_text(capability)

    def has(self, capability: Capability) -> bool:
        """Whether this part provides it."""
        self._refuse_text(capability)
        return capability in self.provides

    def _refuse_text(self, given: object) -> None:
        """A text equals no capability, so without this a name in quotes would be a silent no."""
        if not isinstance(given, Capability):
            raise TypeError(
                f"{self.whose}: {given!r} is not a capability. "
                "Import the constant that declares it, and give that in place of its name"
            )


def check_contracts(contracts: Iterable[Contract]) -> None:
    """Refuses parts that do not fit together, and says all that is missing at once.

    Several parts may provide the same. A part may provide what it requires itself.
    """
    contracts = list(contracts)
    providers: dict[Capability, list[str]] = {}
    for contract in contracts:
        for capability in dict.fromkeys(contract.provides):
            providers.setdefault(capability, []).append(contract.whose)
    missing = [
        f"{contract.whose} needs {capability}, which no part here provides."
        + nearest_of(capability, providers)
        for contract in contracts
        for capability in dict.fromkeys(contract.requires)
        if capability not in providers
    ]
    if missing:
        provided = [f"'{one.name}' by {' and '.join(whose)}" for one, whose in providers.items()]
        raise LookupError("\n".join([*missing, f"Provided: {', '.join(sorted(provided)) or 'nothing'}."]))


def nearest_of(missing: Capability, provided: Iterable[Capability]) -> str:
    """It is known, so this does not ask "did you mean". The meaning shows whether the other would do."""
    by_name = {one.name: one for one in provided}
    near = nearest(missing.name, by_name)
    return f" The nearest by name is {by_name[near]}." if near else ""
