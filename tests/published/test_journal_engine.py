import math

import numpy as np
import pytest

from dtd import core
from dtd.journal_calibration import calibrate
from dtd.journal_config import journal_params
from dtd.journal_engine import apply_slashing, require_consensus, run_journal
from dtd.journal_reports import generate_reports

RAW = "journal_raw_beta__variance_gamma"
NORMALIZED = "journal_normalized_beta__variance_gamma"


def small_params(profile, overrides):
    base = {"N": 4, "T": 3, "first_malicious_round": 3, "attacker_state": "none", "sigma_normal": 0.2, "mu_d": 0.1, "theta": 0.3, "calibration": {"source": "set in test"}}
    for key in overrides:
        base[key] = overrides[key]
    return journal_params(profile, base)


def test_population_volatility_uses_mean_and_denominator_n():
    assert core.compute_volatility([0.0, 0.0, 0.0, 0.0, 1.0]) == pytest.approx(0.4, abs=1e-15)
    assert core.compute_volatility([1.0, 3.0]) == pytest.approx(1.0, abs=1e-15)
    assert core.compute_volatility([2.0, 2.0, 2.0]) == 0.0


def test_alpha_raw_vs_normalized_without_mixing():
    raw = small_params(RAW, {})
    normalized = small_params(NORMALIZED, {})
    reports = [[0.0, 0.0, 0.0, 0.4], [0.0, 0.0, 0.0, 0.4], [0.0, 0.0, 0.0, 0.4]]
    sigma = core.compute_volatility(reports[0])
    raw_log = run_journal(reports, raw, "aewma", None)
    normalized_log = run_journal(reports, normalized, "aewma", None)
    assert raw_log["alpha"][0] == pytest.approx(0.8 / (1.0 + sigma))
    assert raw_log["beta_effective"][0] == 1.0
    assert normalized_log["alpha"][0] == pytest.approx(0.8 / (1.0 + sigma / 0.2))
    assert normalized_log["beta_effective"][0] == pytest.approx(5.0)
    assert normalized_log["beta_star"][0] == pytest.approx(1.0)
    raw_changed = small_params(RAW, {"sigma_normal": 9.0})
    assert run_journal(reports, raw_changed, "aewma", None)["alpha"][0] == raw_log["alpha"][0]


def test_normalized_alpha_is_halved_at_baseline_volatility():
    params = small_params(NORMALIZED, {"sigma_normal": core.compute_volatility([0.0, 0.0, 0.0, 0.4])})
    log = run_journal([[0.0, 0.0, 0.0, 0.4], [0.0, 0.0, 0.0, 0.4], [0.0, 0.0, 0.0, 0.4]], params, "aewma", None)
    for t in range(3):
        assert log["alpha"][t] == pytest.approx(0.4)


def test_alpha_decreases_as_volatility_rises_and_equals_alpha_base_at_zero():
    previous = 1.0
    for sigma in [0.0, 0.01, 0.1, 1.0, 10.0]:
        alpha = core.compute_alpha(sigma, 0.8, 1.0)
        assert alpha <= previous
        previous = alpha
    assert core.compute_alpha(0.0, 0.8, 1.0) == 0.8
    assert core.compute_alpha(0.0, 0.8, 1.0 / 0.05) == 0.8


def test_constant_alpha_ewma_closed_form():
    params = small_params(RAW, {"beta_value": 0.0, "T": 5, "first_malicious_round": 5, "theta": 100.0, "mu_d": 30.0})
    differences = [0.1, 0.5, 0.2, 0.9, 0.3]
    reports = []
    for value in differences:
        reports.append([0.0, value, 0.0, 0.0])
    log = run_journal(reports, params, "aewma", {"keep_weights": True, "audit_exact": False})
    expected = 0.0
    for t in range(5):
        expected = 0.2 * expected + 0.8 * differences[t]
        assert log["alpha"][t] == 0.8
        assert log["weights"][t][0, 1] == pytest.approx(expected, rel=1e-12)


def test_conflict_boundary_is_inclusive():
    weights = np.array([[0.0, 0.3, 0.2999999], [0.3, 0.0, 0.0], [0.2999999, 0.0, 0.0]])
    conflict = core.build_conflict_matrix(weights, 0.3)
    assert conflict[0, 1]
    assert not conflict[0, 2]
    assert not conflict[0, 0]


def test_trust_consensus_average_is_literal():
    weights = np.array([[0.0, 0.2, 0.4], [0.2, 0.0, 0.6], [0.4, 0.6, 0.0]])
    averages = core.trust_averages(weights, [0, 1], "literal")
    assert averages[0] == pytest.approx(0.2 / 2.0)
    assert averages[1] == pytest.approx(0.2 / 2.0)
    assert averages[2] == pytest.approx((0.4 + 0.6) / 2.0)
    scores = np.exp(-averages / 1.19)
    assert np.all(scores > 0.0)
    assert np.all(scores <= 1.0)


def test_slashing_boundary_is_strict_and_stake_stays_nonnegative():
    scores = np.array([0.4, 0.3999999, 0.9])
    averages = np.array([1.0, 50.0, 0.1])
    result = apply_slashing(scores, averages, np.array([1.0, 1.0, 1.0]), 0.4, 1.0 / 1.19, "repeat", np.zeros(3, dtype=bool))
    assert list(result["flagged"]) == [False, True, False]
    assert result["penalty"][0] == 0.0
    assert result["stake"][1] == pytest.approx(math.exp(-50.0 / 1.19))
    assert np.all(result["stake"] >= 0.0)


def test_engine_does_not_slash_at_exactly_tau():
    params = small_params(RAW, {"K_aewma": 0.5})
    reports = [[0.0, 0.05, 0.1, 0.9], [0.02, 0.0, 0.07, 1.1], [0.01, 0.03, 0.0, 1.0]]
    first = run_journal(reports, params, "aewma", None)
    boundary = float(first["trust"][2][3])
    at_tau = run_journal(reports, small_params(RAW, {"K_aewma": 0.5, "tau": boundary}), "aewma", None)
    above = run_journal(reports, small_params(RAW, {"K_aewma": 0.5, "tau": float(np.nextafter(boundary, 1.0))}), "aewma", None)
    assert at_tau["trust"][2][3] == boundary
    assert not at_tau["flagged"][2][3]
    assert at_tau["penalty"][2][3] == 0.0
    assert above["flagged"][2][3]
    assert above["penalty"][2][3] > 0.0


def test_repeat_and_once_slashing():
    scores = np.array([0.1])
    averages = np.array([1.19])
    stake = np.array([1.0])
    first = apply_slashing(scores, averages, stake, 0.4, 1.0 / 1.19, "repeat", np.zeros(1, dtype=bool))
    second = apply_slashing(scores, averages, first["stake"], 0.4, 1.0 / 1.19, "repeat", first["slashed"])
    assert first["stake"][0] == pytest.approx(math.exp(-1.0))
    assert second["stake"][0] == pytest.approx(math.exp(-2.0))
    once = apply_slashing(scores, averages, first["stake"], 0.4, 1.0 / 1.19, "once", first["slashed"])
    assert once["flagged"][0]
    assert once["penalty"][0] == 0.0
    assert once["stake"][0] == first["stake"][0]


def test_static_is_cumulative_and_time_average_is_a_separate_diagnostic():
    params = small_params(RAW, {"T": 3, "theta": 100.0, "mu_d": 30.0})
    reports = [[0.0, 1.0, 0.0, 0.0], [0.0, 2.0, 0.0, 0.0], [0.0, 3.0, 0.0, 0.0]]
    static = run_journal(reports, params, "static", {"keep_weights": True, "audit_exact": False})
    averaged = run_journal(reports, params, "static_time_averaged", {"keep_weights": True, "audit_exact": False})
    assert static["weights"][2][0, 1] == pytest.approx(6.0)
    assert averaged["weights"][2][0, 1] == pytest.approx(2.0)
    assert static["K"] == 31.5
    assert averaged["K"] == 1.19


def test_all_equal_reports():
    params = small_params(RAW, {})
    log = run_journal([[5.0, 5.0, 5.0, 5.0]] * 3, params, "aewma", None)
    assert log["sigma"][0] == 0.0
    assert log["alpha"][0] == 0.8
    assert log["edges"][0] == 0
    assert log["mis_members"][0] == [0, 1, 2, 3]
    assert np.all(log["trust"] == 1.0)
    assert log["consensus"][0] == 5.0


def test_all_disagree_reports_keep_one_node():
    params = small_params(RAW, {"theta": 0.01, "mu_d": 0.004})
    log = run_journal([[0.0, 1.0, 2.0, 3.0]] * 3, params, "static", None)
    assert log["density"][0] == 1.0
    assert log["mis_members"][0] == [0]
    assert log["consensus"][0] == 0.0
    assert log["trust"][0][0] == 1.0


def test_even_and_odd_consensus_median():
    assert core.consensus_value([1.0, 2.0, 3.0, 10.0], [0, 1, 2]) == 2.0
    assert core.consensus_value([1.0, 2.0, 3.0, 10.0], [0, 1, 2, 3]) == 2.5


def test_empty_consensus_set_is_an_error():
    with pytest.raises(ValueError):
        require_consensus([])


def test_reports_with_wrong_width_are_rejected():
    params = small_params(RAW, {})
    with pytest.raises(ValueError):
        run_journal([[0.0, 0.0, 0.0]], params, "aewma", None)


def test_scale_change_is_invariant_only_under_normalized_beta():
    scale = 10.0
    reports = [[0.0, 0.05, 0.1, 0.9], [0.02, 0.0, 0.07, 1.1], [0.01, 0.03, 0.0, 1.0]]
    scaled = []
    for row in reports:
        new_row = []
        for value in row:
            new_row.append(value * scale)
        scaled.append(new_row)
    base_norm = small_params(NORMALIZED, {"K_aewma": 0.5})
    scaled_norm = small_params(NORMALIZED, {"K_aewma": 0.5 * scale, "sigma_normal": 0.2 * scale, "theta": 0.3 * scale, "mu_d": 0.1 * scale})
    first = run_journal(reports, base_norm, "aewma", None)
    second = run_journal(scaled, scaled_norm, "aewma", None)
    assert np.allclose(first["alpha"], second["alpha"], rtol=1e-12)
    assert np.allclose(first["trust"], second["trust"], rtol=1e-12)
    assert first["mis_order"] == second["mis_order"]
    base_raw = small_params(RAW, {"K_aewma": 0.5})
    scaled_raw = small_params(RAW, {"K_aewma": 0.5 * scale, "theta": 0.3 * scale, "mu_d": 0.1 * scale})
    raw_first = run_journal(reports, base_raw, "aewma", None)
    raw_second = run_journal(scaled, scaled_raw, "aewma", None)
    assert not np.allclose(raw_first["alpha"], raw_second["alpha"])


def test_exact_audit_does_not_change_the_greedy_selection():
    params = calibrate(journal_params(RAW, {"T": 15, "first_malicious_round": 10}))
    reports = generate_reports(params, 0, None)["reports"]
    plain = run_journal(reports, params, "static", None)
    audited = run_journal(reports, params, "static", {"keep_weights": False, "audit_exact": True})
    assert plain["mis_order"] == audited["mis_order"]
    for t in range(15):
        assert audited["exact_size"][t] >= audited["mis_size"][t]
        assert audited["exact_certified"][t]
