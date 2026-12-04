import math

import numpy as np
import pytest

from dtd import core
from dtd.calibration import calibrate
from dtd.config import ENGINE, PROFILES, default_params, profile_params
from dtd.simulation import make_volatility_schedule, run_engine, run_simulation


def three_node_weights(K):
    weights = np.zeros((4, 4))
    weights[0, 1] = K
    weights[1, 0] = K
    weights[0, 2] = K
    weights[2, 0] = K
    weights[3, 0] = 2.0 * K
    weights[0, 3] = 2.0 * K
    weights[3, 1] = 4.0 * K
    weights[1, 3] = 4.0 * K
    return weights


def test_literal_eq1_member_uses_denominator_c():
    K = 0.25
    weights = three_node_weights(K)
    literal = core.trust_averages(weights, [0, 1, 2], "literal")
    excluded = core.trust_averages(weights, [0, 1, 2], "self_excluded")
    assert math.exp(-literal[0] / K) == pytest.approx(math.exp(-2.0 / 3.0))
    assert math.exp(-excluded[0] / K) == pytest.approx(math.exp(-1.0))
    assert literal[3] == pytest.approx((2.0 * K + 4.0 * K) / 3.0)
    assert excluded[3] == pytest.approx((2.0 * K + 4.0 * K) / 3.0)


def test_literal_singleton_and_empty_consensus_sets():
    K = 0.25
    weights = three_node_weights(K)
    literal = core.trust_averages(weights, [0], "literal")
    assert literal[0] == 0.0
    assert literal[3] == pytest.approx(2.0 * K)
    excluded = core.trust_averages(weights, [0], "self_excluded")
    assert excluded[0] == pytest.approx((K + K + 2.0 * K) / 3.0)
    empty = core.trust_averages(weights, [], "literal")
    assert np.isnan(empty).all()


def test_literal_all_node_set_and_fast_reference_agree():
    rng = np.random.default_rng(11)
    for trial in range(50):
        n = int(rng.integers(1, 15))
        reports = rng.normal(0.0, 1.0, size=n)
        weights = core.pairwise_differences(reports)
        members = []
        for node in range(n):
            if rng.random() < 0.6:
                members.append(node)
        fast = core.average_weights_literal_fast(weights, members)
        reference = core.average_weights_literal_reference(weights, members)
        if len(members) == 0:
            assert np.isnan(fast).all() and np.isnan(reference).all()
        else:
            assert np.array_equal(fast, reference)
    everyone = [0, 1, 2]
    weights = core.pairwise_differences([1.0, 2.0, 4.0])
    assert core.trust_averages(weights, everyone, "literal")[0] == pytest.approx((0.0 + 1.0 + 3.0) / 3.0)


def test_large_weights_underflow_to_zero_trust_without_nan():
    weights = np.full((3, 3), 1e6)
    np.fill_diagonal(weights, 0.0)
    trust = np.exp(-core.trust_averages(weights, [0, 1], "literal") / 0.01)
    assert not np.isnan(trust).any()
    assert np.all(trust == 0.0)


def test_engine_rejects_nonpositive_K():
    params = calibrate(profile_params("paper_literal"))
    params["K"] = 0.0
    with pytest.raises(ValueError):
        run_engine(np.zeros((3, 2)), np.ones((3, 2), dtype=bool), params, "aewma")


def test_profiles_are_explicit_and_v1_defaults_unchanged():
    params = default_params()
    assert params["spec_profile"] == "historical_v1"
    assert params["mis_solver"] == "greedy"
    assert params["trust_average"] == "self_excluded"
    assert params["static_mode"] == "mean"
    assert params["gamma_mode"] == "std"
    literal = profile_params("paper_literal")
    assert literal["mis_solver"] == "exact"
    assert literal["trust_average"] == "literal"
    assert literal["static_mode"] == "raw"
    assert literal["gamma_mode"] == "variance"
    assert literal["sigma_mode"] == "raw"
    assert literal["remove_slashed"] is False
    prose = profile_params("paper_prose_gamma")
    assert prose["gamma_mode"] == "std"
    for name in PROFILES:
        assert profile_params(name)["spec_profile"] == name
    with pytest.raises(ValueError):
        profile_params("exact_paper")


def test_table3_values_in_every_profile():
    for name in PROFILES:
        params = profile_params(name)
        assert params["N"] == 20
        assert params["n_attackers"] == 3
        assert params["alpha_base"] == 0.8
        assert params["beta"] == 1.0
        assert params["tau"] == 0.4
        assert params["T_switch"] == 100
        assert params["T"] == 140


def test_literal_static_uses_raw_sums_in_graph_and_trust():
    params = calibrate(profile_params("paper_literal"))
    result = run_simulation(params, "static", 0, {}, False)
    sums = np.zeros((params["N"], params["N"]))
    for t in range(params["T"]):
        sums = sums + core.pairwise_differences(result["reports"][t])
        np.fill_diagonal(sums, 0.0)
    expected_average = core.trust_averages(sums, result["consensus_sets"][-1], "literal")
    assert np.allclose(result["trust"][-1], np.exp(-expected_average / params["K"]))
    assert result["mis_size"][-1] == 1


def test_profile_runs_share_identical_exogenous_reports():
    params = calibrate(profile_params("paper_literal"))
    schedule = make_volatility_schedule(params["T"], 100, 139, 3)
    first = run_simulation(params, "aewma", 7, schedule, True)
    second = run_simulation(params, "static", 7, schedule, True)
    third = run_simulation(dict(params, static_mode="mean"), "static", 7, schedule, True)
    assert first["reports"].tobytes() == second["reports"].tobytes()
    assert first["reports"].tobytes() == third["reports"].tobytes()
    assert first["ground_truth"].tobytes() == second["ground_truth"].tobytes()


def test_attack_boundary_is_round_100():
    params = calibrate(profile_params("paper_literal"))
    result = run_simulation(params, "aewma", 0, {}, True)
    attackers = result["attackers"]
    truth = result["ground_truth"]
    for node in attackers:
        assert abs(result["reports"][99, node] - truth[99]) < 0.2
        assert abs(result["reports"][100, node] - truth[100] - params["delta"]) < 0.2


def test_fast_and_reference_engines_agree_on_literal_profile():
    base = calibrate(profile_params("paper_literal"))
    outputs = {}
    for fast in [True, False]:
        ENGINE["fast"] = fast
        try:
            runs = []
            for method in ["aewma", "static"]:
                for seed in [0, 1]:
                    runs.append(run_simulation(base, method, seed, make_volatility_schedule(base["T"], 100, 139, 4), seed == 1))
            outputs[fast] = runs
        finally:
            ENGINE["fast"] = True
    for index in range(len(outputs[True])):
        assert np.array_equal(outputs[True][index]["trust"], outputs[False][index]["trust"])
        assert outputs[True][index]["consensus_sets"] == outputs[False][index]["consensus_sets"]
