"""Places, and how a field fades. What is done with fields is tried in tests/model."""

import numpy as np
import pytest

from tests.ground.hand_made_ground import make_ground
from townkit.ground.field import Places, fading


def test_places_without_fronts_are_their_own() -> None:
    places = Places([(1, 2), (3, 4)])
    assert len(places) == 2
    assert np.array_equal(places.fronts, places.middles)
    assert Places([]).middles.shape == (0, 2)


def test_places_cannot_be_spoilt() -> None:
    given = np.array([[1.0, 2.0]])
    places = Places(given)
    given[0] = 9
    assert places.middles.tolist() == [[1, 2]]
    with pytest.raises(ValueError, match="read-only"):
        places.middles[0] = 9


def test_places_that_make_no_sense_are_refused() -> None:
    with pytest.raises(ValueError, match="2 places cannot have 1 fronts"):
        Places([(1, 2), (3, 4)], fronts=[(1, 2)])
    with pytest.raises(ValueError, match="a coordinate that is no number"):
        Places([(1, np.nan)])


def test_places_over_a_map_run_row_by_row() -> None:
    ground = make_ground()
    assert len(Places.over(ground, 1)) == ground.rows * ground.columns
    assert Places.over(ground, 4).middles[:2].tolist() == [[12.5, 12.5], [32.5, 12.5]]


def test_a_third_is_left_at_the_reach_and_nothing_at_no_end() -> None:
    assert fading(np.array([0, 40, np.inf]), 40) == pytest.approx([1, 0.368, 0], abs=1e-3)
