import numpy as np
import pytest

from dtd import core
from dtd.calibration import calibrate
from dtd.config import ENGINE, default_params
from dtd.mis import greedy_mis_fast, greedy_mis_reference
from dtd.simulation import carry_forward, make_volatility_schedule, run_engine, run_simulation, sub_conflict_fast, sub_conflict_reference


@pytest.fixture(scope="module")
def params():
    return calibrate(default_params())


def random_inputs(case):
    rng = np.random.default_rng(500 + case)
    n = int(rng.integers(5, 61))
    reports = rng.normal(2000.0, 1.0, size=n)
    weights = rng.uniform(0.0, 0.2, size=(n, n))
    weights = (weights + weights.T) / 2.0
    np.fill_diagonal(weights, 0.0)
    density = rng.uniform(0.0, 1.0)
    upper = np.triu(rng.uniform(0.0, 1.0, size=(n, n)) < density, 1)
    conflict = np.logical_or(upper, upper.T)
    active_count = int(rng.integers(0, n + 1))
    active_nodes = []
    for node in sorted(rng.choice(n, size=active_count, replace=False)):
        active_nodes.append(int(node))
    result = {}
    result["n"] = n
    result["reports"] = reports
    result["weights"] = weights
    result["alpha"] = float(rng.uniform(0.0, 1.0))
    result["conflict"] = conflict
    result["active_nodes"] = active_nodes
    return result


def test_fast_and_reference_weights_identical_on_50_inputs():
    for case in range(50):
        data = random_inputs(case)
        fast = core.update_aewma_weights(data["weights"], data["reports"], data["alpha"])
        reference = core.update_aewma_weights_reference(data["weights"], data["reports"], data["alpha"])
        assert np.array_equal(fast, reference)
        fast_sums = core.update_static_sums(data["weights"], data["reports"])
        reference_sums = core.update_static_sums_reference(data["weights"], data["reports"])
        assert np.array_equal(fast_sums, reference_sums)


def test_fast_and_reference_mis_identical_on_50_inputs():
    sizes = []
    for case in range(50):
        data = random_inputs(case)
        assert greedy_mis_fast(data["conflict"]) == greedy_mis_reference(data["conflict"])
        fast_sub = sub_conflict_fast(data["conflict"], data["active_nodes"])
        reference_sub = sub_conflict_reference(data["conflict"], data["active_nodes"])
        assert np.array_equal(fast_sub, reference_sub)
        assert greedy_mis_fast(fast_sub) == greedy_mis_reference(reference_sub)
        one_way = np.triu(data["conflict"], 1)
        assert greedy_mis_fast(one_way) == greedy_mis_reference(one_way)
        sizes.append(data["n"])
    assert min(sizes) >= 5
    assert max(sizes) <= 60


def test_fast_and_reference_trust_averages_identical_on_50_inputs():
    for case in range(50):
        data = random_inputs(case)
        for node_set in [data["active_nodes"], [], [0]]:
            fast = core.average_weights_fast(data["weights"], node_set)
            reference = core.average_weights_reference(data["weights"], node_set)
            assert np.array_equal(fast, reference)


def compare_results(first, second):
    keys = ["trust", "flagged", "stake", "alpha", "sigma", "mis_size", "reports"]
    for key in keys:
        assert np.array_equal(first[key], second[key]), key
    assert np.array_equal(first["consensus"], second["consensus"], equal_nan=True)
    assert first["consensus_sets"] == second["consensus_sets"]


@pytest.mark.parametrize("method", ["aewma", "static"])
def test_run_engine_matches_reference_simulation_seeds_0_to_4(params, method):
    schedule = make_volatility_schedule(params["T"], params["T_switch"], params["T"] - 1, 5.0)
    for seed in range(5):
        for setting in [{"schedule": {}, "attack": True}, {"schedule": schedule, "attack": False}]:
            ENGINE["fast"] = False
            try:
                reference = run_simulation(params, method, seed, setting["schedule"], setting["attack"])
            finally:
                ENGINE["fast"] = True
            available = np.ones(reference["reports"].shape, dtype=bool)
            engine = run_engine(reference["reports"], available, params, method)
            compare_results(engine, reference)
            assert not engine["absent"].any()


def test_run_engine_matches_with_remove_slashed(params):
    settings = dict(params)
    settings["remove_slashed"] = True
    schedule = make_volatility_schedule(120, 75, 85, 50.0)
    settings["T"] = 120
    for seed in range(2):
        ENGINE["fast"] = False
        try:
            reference = run_simulation(settings, "aewma", seed, schedule, False)
        finally:
            ENGINE["fast"] = True
        available = np.ones(reference["reports"].shape, dtype=bool)
        compare_results(run_engine(reference["reports"], available, settings, "aewma"), reference)


def test_carry_forward_three_rounds_then_absent():
    reports = np.arange(16, dtype=float).reshape(8, 2)
    available = np.ones((8, 2), dtype=bool)
    for t in range(2, 7):
        available[t, 1] = False
    observed = carry_forward(reports, available, 3)
    assert list(observed["present"][:, 1]) == [True, True, True, True, True, False, False, True]
    assert observed["values"][4, 1] == reports[1, 1]
    assert observed["values"][7, 1] == reports[7, 1]
    assert observed["present"][:, 0].all()


def test_carry_forward_node_missing_from_start_is_absent():
    reports = np.zeros((3, 2))
    available = np.ones((3, 2), dtype=bool)
    available[0, 0] = False
    observed = carry_forward(reports, available, 3)
    assert not observed["present"][0, 0]
    assert observed["present"][1, 0]


def absent_case(params, method):
    rng = np.random.default_rng(3)
    T = 30
    n = 6
    reports = 2000.0 + 0.02 * rng.normal(size=(T, n))
    reports[15:, 5] = reports[15:, 5] + 3.0
    available = np.ones((T, n), dtype=bool)
    for t in range(10, 30):
        available[t, 5] = False
    for t in range(16, 30):
        available[t, 5] = True
    return {"reports": reports, "available": available, "result": run_engine(reports, available, params, method)}


@pytest.mark.parametrize("method", ["aewma", "static"])
def test_absent_node_is_frozen_and_never_flagged(params, method):
    case = absent_case(params, method)
    result = case["result"]
    absent_rounds = []
    for t in range(30):
        if result["absent"][t, 5]:
            absent_rounds.append(t)
    assert absent_rounds == [13, 14, 15]
    for t in absent_rounds:
        assert result["trust"][t, 5] == result["trust"][12, 5]
        assert not result["flagged"][t, 5]
        assert 5 not in result["consensus_sets"][t]
        assert result["stake"][t, 5] == result["stake"][12, 5]
    assert result["flagged"][16:, 5].any()


def test_absent_pairs_keep_their_weights(params):
    reports = 2000.0 + np.zeros((3, 3))
    reports[1, 2] = 2005.0
    reports[2, 0] = 2001.0
    available = np.ones((3, 3), dtype=bool)
    weights = np.zeros((3, 3))
    present = np.array([True, True, False])
    updated = core.update_aewma_weights(weights, reports[2], 0.5)
    kept = core.keep_present_pairs(weights, updated, present)
    assert kept[0, 2] == 0.0
    assert kept[2, 1] == 0.0
    assert kept[0, 1] == updated[0, 1]
    assert np.array_equal(core.keep_present_pairs(weights, updated, np.ones(3, dtype=bool)), updated)
    assert run_engine(reports, available, params, "aewma")["mis_size"][0] == 3


def test_static_mean_counts_only_shared_rounds():
    sums = np.array([[0.0, 6.0], [6.0, 0.0]])
    pair_rounds = np.array([[3.0, 3.0], [3.0, 3.0]])
    assert np.array_equal(core.static_pair_weights(sums, pair_rounds, "mean"), np.array([[0.0, 2.0], [2.0, 0.0]]))
    assert core.static_pair_weights(sums, np.zeros((2, 2)), "mean")[0, 1] == 0.0
