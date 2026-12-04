import math

import numpy as np
import pytest

from dtd import core
from dtd.config import default_params


def test_volatility_is_population_std():
    assert core.compute_volatility([1, 2, 3, 4]) == pytest.approx(math.sqrt(1.25))
    assert core.compute_volatility([1, 2, 3, 4]) == pytest.approx(1.118034, abs=1e-6)


def test_alpha():
    assert core.compute_alpha(0.0, 0.8, 1.0) == pytest.approx(0.8)
    assert core.compute_alpha(1.0, 0.8, 1.0) == pytest.approx(0.4)


def test_effective_sigma_modes():
    params = default_params()
    assert core.effective_sigma(0.5, params) == pytest.approx(0.5)
    params["sigma_mode"] = "normalized"
    params["sigma_calm"] = 0.25
    assert core.effective_sigma(0.5, params) == pytest.approx(2.0)


def test_aewma_two_nodes():
    weights = np.zeros((2, 2))
    weights = core.update_aewma_weights(weights, np.array([100.0, 105.0]), 0.8)
    assert weights[0, 1] == pytest.approx(4.0)
    weights = core.update_aewma_weights(weights, np.array([100.0, 103.0]), 0.8)
    assert weights[0, 1] == pytest.approx(0.2 * 4.0 + 0.8 * 3.0)
    assert weights[0, 1] == pytest.approx(3.2)


def test_static_sums_and_modes():
    sums = np.zeros((2, 2))
    sums = core.update_static_sums(sums, np.array([100.0, 105.0]))
    sums = core.update_static_sums(sums, np.array([100.0, 103.0]))
    assert sums[0, 1] == pytest.approx(8.0)
    mean_weights = core.static_effective_weights(sums, 2, "mean")
    raw_weights = core.static_effective_weights(sums, 2, "raw")
    assert mean_weights[0, 1] == pytest.approx(4.0)
    assert raw_weights[0, 1] == pytest.approx(8.0)


def test_weights_symmetric_zero_diagonal():
    rng = np.random.default_rng(7)
    weights = np.zeros((6, 6))
    sums = np.zeros((6, 6))
    for t in range(5):
        reports = rng.normal(10.0, 1.0, size=6)
        weights = core.update_aewma_weights(weights, reports, 0.5)
        sums = core.update_static_sums(sums, reports)
    assert np.allclose(weights, weights.T)
    assert np.allclose(sums, sums.T)
    assert np.all(np.diag(weights) == 0.0)
    assert np.all(np.diag(sums) == 0.0)


def test_conflict_matrix():
    weights = np.array([[0.0, 0.5, 0.1], [0.5, 0.0, 0.2], [0.1, 0.2, 0.0]])
    conflict = core.build_conflict_matrix(weights, 0.2)
    expected = np.array([[False, True, False], [True, False, True], [False, True, False]])
    assert np.array_equal(conflict, expected)


def test_trust_values():
    K = 0.5
    zero_weights = np.zeros((3, 3))
    trust = core.compute_trust_scores(zero_weights, [0, 1, 2], K)
    assert np.allclose(trust, 1.0)
    k_weights = np.full((3, 3), K)
    np.fill_diagonal(k_weights, 0.0)
    trust = core.compute_trust_scores(k_weights, [0, 1, 2], K)
    assert np.allclose(trust, math.exp(-1.0))
    assert trust[0] == pytest.approx(0.367879, abs=1e-6)


def test_average_weight_to_set():
    weights = np.array([
        [0.0, 1.0, 2.0, 3.0],
        [1.0, 0.0, 4.0, 5.0],
        [2.0, 4.0, 0.0, 6.0],
        [3.0, 5.0, 6.0, 0.0],
    ])
    assert core.average_weight_to_set(weights, 0, [0, 1, 2]) == pytest.approx(1.5)
    assert core.average_weight_to_set(weights, 3, [0, 1, 2]) == pytest.approx(14.0 / 3.0)
    assert core.average_weight_to_set(weights, 0, [0]) == pytest.approx(2.0)
    assert core.average_weight_to_set(weights, 2, []) == pytest.approx(4.0)


def test_penalty():
    assert core.compute_penalty(1.0, 0.0, 5.0) == pytest.approx(0.0)
    K = 0.2
    stake = 0.7
    avg_weight = 0.3
    trust = math.exp(-avg_weight / K)
    assert core.compute_penalty(stake, avg_weight, 1.0 / K) == pytest.approx(stake * (1.0 - trust))


def test_consensus_median():
    reports = np.array([10.0, 50.0, 12.0, 11.0, 999.0])
    assert core.consensus_value(reports, [0, 2, 3]) == pytest.approx(11.0)
    assert core.consensus_value(reports, [0, 2]) == pytest.approx(11.0)
