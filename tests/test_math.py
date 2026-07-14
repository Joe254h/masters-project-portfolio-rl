from __future__ import annotations

import numpy as np

from portfolio_rl.utils import project_to_simplex, softmax


def test_softmax_returns_simplex_weights() -> None:
    weights = softmax(np.array([1.0, 2.0, 3.0]))
    assert np.all(weights >= 0.0)
    assert np.isclose(weights.sum(), 1.0)
    assert weights[2] > weights[1] > weights[0]


def test_project_to_simplex_repairs_infeasible_vector() -> None:
    weights = project_to_simplex(np.array([-1.0, 0.5, 4.0]))
    assert np.all(weights >= 0.0)
    assert np.isclose(weights.sum(), 1.0)

