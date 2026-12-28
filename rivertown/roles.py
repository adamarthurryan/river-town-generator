"""Roles: what a feature that stands is to the rest of the town. A scenario gives them, to an event that puts something up or to a compound, and code asks for the
role (`Town.with_role`), never for a market or a hall. A role is written on the record, so it outlives the people who gave it."""

ROLES = dict(
    apart='Lanes keep their distance from it',
    enclosed='A new wall takes it in, unless it is far from the houses',
    shops='It holds small shops, which trades rent',
    trade='People come there to trade, and it is closed when nobody does')


def check(at, roles, can=tuple(ROLES), must=()):
    """Stop on roles that are not in the table, or not among those that `at` can have, or on one it must have that is missing."""
    listed = lambda s: ', '.join(sorted(s))
    if not isinstance(roles, list): raise ValueError(f'{at} needs a list for "roles", not {roles!r}')
    for r in roles:
        if r not in ROLES: raise ValueError(f'{at} has an unknown role "{r}"; the roles are: {listed(ROLES)}')
        if r not in can: raise ValueError(f'{at} cannot have the role "{r}"; it can have: {listed(can)}')
    for r in must:
        if r not in roles: raise ValueError(f'{at} must have the role "{r}"')


def given(sc):
    """Every role that something in a scenario may have."""
    return {r for a in [*sc['agents'].values(), *(v for e in sc['events'] for v in e['do'])] for r in a.get('roles', ())}
