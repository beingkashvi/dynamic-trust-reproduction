import math

import numpy as np
import pytest

from dtd import core
from dtd.journal_calibration import calibrate, calibration_params
from dtd.journal_config import PROFILES, journal_params
from dtd.journal_engine import run_journal
from dtd.journal_reports import generate_reports, report_hash

RAW_VARIANCE = "journal_raw_beta__variance_gamma"
RAW_STD = "journal_raw_beta__std_gamma"


def test_attack_reports_are_exact_from_the_first_malicious_round():
    params = journal_params(RAW_VARIANCE, None)
    generated = generate_reports(params, 0, None)
    reports = generated["reports"]
    truth = generated["truth"]
    assert generated["designated"] == [17, 18, 19]
    assert generated["honest"] == list(range(17))
    for node in generated["designated"]:
        for t in [100, 101, 139]:
            assert reports[t, node] == truth[t] + 3.0
            assert generated["malicious"][t, node]
        for t in [0, 50, 99]:
            assert reports[t, node] != truth[t] + 3.0
            assert not generated["malicious"][t, node]
    assert int(generated["malicious"].sum()) == 3 * 40


def test_first_malicious_round_101_sensitivity():
    params = journal_params(RAW_VARIANCE, {"first_malicious_round": 101})
    generated = generate_reports(params, 0, None)
    assert not generated["malicious"][100, 17]
    assert generated["malicious"][101, 17]
    assert int(generated["malicious"].sum()) == 3 * 39


def test_attack_noise_sensitivity_adds_noise_to_malicious_reports():
    params = journal_params(RAW_VARIANCE, {"attack_noise": "honest_noise"})
    generated = generate_reports(params, 0, None)
    residuals = []
    for node in generated["designated"]:
        for t in range(100, 140):
            residuals.append(generated["reports"][t, node] - generated["truth"][t] - 3.0)
    assert np.std(residuals) > 0.03
    assert abs(np.mean(residuals)) < 0.03


@pytest.mark.parametrize("state", ["active", "dormant", "none"])
def test_attacker_states_and_denominators(state):
    params = journal_params(RAW_VARIANCE, {"attacker_state": state})
    generated = generate_reports(params, 3, {"start": 100, "end": 139, "gamma": 5})
    if state == "none":
        assert generated["designated"] == []
        assert len(generated["honest"]) == 20
        assert int(generated["malicious"].sum()) == 0
    if state == "dormant":
        assert generated["designated"] == [17, 18, 19]
        assert len(generated["honest"]) == 17
        assert int(generated["malicious"].sum()) == 0
    if state == "active":
        assert generated["designated"] == [17, 18, 19]
        assert len(generated["honest"]) == 17
        assert int(generated["malicious"].sum()) == 120


def test_identity_policies():
    highest = generate_reports(journal_params(RAW_VARIANCE, {"identity_policy": "highest"}), 0, None)
    lowest = generate_reports(journal_params(RAW_VARIANCE, {"identity_policy": "lowest"}), 0, None)
    assert highest["designated"] == [17, 18, 19]
    assert lowest["designated"] == [0, 1, 2]
    random_params = journal_params(RAW_VARIANCE, {"identity_policy": "random"})
    first = generate_reports(random_params, 4, None)["designated"]
    again = generate_reports(random_params, 4, None)["designated"]
    assert first == again
    assert len(first) == 3
    seen = []
    for seed in range(10):
        chosen = generate_reports(random_params, seed, None)["designated"]
        assert chosen == sorted(chosen)
        for node in chosen:
            assert 0 <= node < 20
        if chosen not in seen:
            seen.append(chosen)
    assert len(seen) > 1


def test_gamma_variance_vs_std_use_the_same_draws():
    schedule = {"start": 100, "end": 139, "gamma": 5}
    calm = generate_reports(journal_params(RAW_VARIANCE, {"attacker_state": "none"}), 7, None)
    variance = generate_reports(journal_params(RAW_VARIANCE, {"attacker_state": "none"}), 7, schedule)
    std = generate_reports(journal_params(RAW_STD, {"attacker_state": "none"}), 7, schedule)
    calm_dev = calm["reports"] - calm["truth"][:, None]
    variance_dev = variance["reports"] - variance["truth"][:, None]
    std_dev = std["reports"] - std["truth"][:, None]
    assert np.allclose(variance_dev[100:140], math.sqrt(5.0) * calm_dev[100:140], rtol=1e-10, atol=1e-12)
    assert np.allclose(std_dev[100:140], 5.0 * calm_dev[100:140], rtol=1e-10, atol=1e-12)
    assert np.array_equal(variance["reports"][:100], calm["reports"][:100])
    assert np.array_equal(std["reports"][:100], calm["reports"][:100])


def test_gamma_empirical_variance_within_sampling_error():
    schedule = {"start": 100, "end": 139, "gamma": 5}
    pooled_variance = []
    pooled_std = []
    for seed in range(5):
        variance = generate_reports(journal_params(RAW_VARIANCE, {"attacker_state": "none"}), seed, schedule)
        std = generate_reports(journal_params(RAW_STD, {"attacker_state": "none"}), seed, schedule)
        for t in range(100, 140):
            for node in range(20):
                pooled_variance.append(variance["reports"][t, node] - variance["truth"][t])
                pooled_std.append(std["reports"][t, node] - std["truth"][t])
    nominal = 0.052 * 0.052
    assert np.var(pooled_variance) / nominal == pytest.approx(5.0, rel=0.1)
    assert np.var(pooled_std) / nominal == pytest.approx(25.0, rel=0.1)


def test_volatility_applies_to_honest_reports_only():
    schedule = {"start": 100, "end": 139, "gamma": 5}
    variance = generate_reports(journal_params(RAW_VARIANCE, None), 2, schedule)
    std = generate_reports(journal_params(RAW_STD, None), 2, schedule)
    for node in [17, 18, 19]:
        for t in range(100, 140):
            assert variance["reports"][t, node] == variance["truth"][t] + 3.0
            assert std["reports"][t, node] == variance["reports"][t, node]


def test_identical_inputs_across_profiles_and_methods():
    hashes = []
    for name in PROFILES:
        hashes.append(generate_reports(journal_params(name, None), 11, None)["report_hash"])
    for value in hashes:
        assert value == hashes[0]
    params = calibrate(journal_params(RAW_VARIANCE, {"T": 30, "first_malicious_round": 20}))
    generated = generate_reports(params, 11, None)
    before = report_hash(generated["reports"])
    for method in ["aewma", "static", "static_time_averaged"]:
        run_journal(generated["reports"], params, method, None)
        assert report_hash(generated["reports"]) == before


def test_reproducibility_of_reports_and_engine():
    params = calibrate(journal_params("journal_normalized_beta__std_gamma", {"T": 40, "first_malicious_round": 30}))
    first = generate_reports(params, 5, {"start": 10, "end": 15, "gamma": 4})
    second = generate_reports(params, 5, {"start": 10, "end": 15, "gamma": 4})
    other = generate_reports(params, 6, {"start": 10, "end": 15, "gamma": 4})
    assert first["report_hash"] == second["report_hash"]
    assert first["report_hash"] != other["report_hash"]
    run_one = run_journal(first["reports"], params, "aewma", None)
    run_two = run_journal(second["reports"], params, "aewma", None)
    for key in ["trust", "flagged", "stake", "alpha", "density"]:
        assert np.array_equal(run_one[key], run_two[key])
    assert run_one["mis_order"] == run_two["mis_order"]


def test_calibration_ignores_trial_attack_and_volatility_settings():
    reference = calibrate(journal_params(RAW_VARIANCE, None))
    variants = [
        {"attacker_state": "dormant"},
        {"attacker_state": "none"},
        {"identity_policy": "random"},
        {"attack_noise": "honest_noise"},
        {"first_malicious_round": 101},
        {"gamma_mode": "std"},
        {"beta_mode": "normalized"},
        {"delta": 0.1},
    ]
    for override in variants:
        other = calibrate(journal_params(RAW_VARIANCE, override))
        assert other["sigma_normal"] == reference["sigma_normal"]
        assert other["mu_d"] == reference["mu_d"]
        assert other["theta"] == reference["theta"]
    assert reference["calibration_seed"] >= 10000
    assert reference["calibration"]["rounds"] == 30


def test_calibration_median_recomputed_independently():
    params = journal_params(RAW_VARIANCE, None)
    calibrated = calibrate(params)
    calm = generate_reports(calibration_params(params), params["calibration_seed"], None)["reports"]
    sigmas = []
    total = 0.0
    count = 0
    for t in range(calm.shape[0]):
        values = []
        for node in range(calm.shape[1]):
            values.append(float(calm[t, node]))
        mean = sum(values) / len(values)
        squares = 0.0
        for value in values:
            squares = squares + (value - mean) ** 2
        sigmas.append(math.sqrt(squares / len(values)))
        for i in range(len(values)):
            for j in range(i + 1, len(values)):
                total = total + abs(values[i] - values[j])
                count = count + 1
    sigmas.sort()
    middle = len(sigmas) // 2
    median = (sigmas[middle - 1] + sigmas[middle]) / 2.0
    assert calibrated["sigma_normal"] == pytest.approx(median, rel=1e-12)
    assert calibrated["mu_d"] == pytest.approx(total / count, rel=1e-12)
    assert calibrated["theta"] == pytest.approx(3.0 * total / count, rel=1e-12)
    assert 0.040 < calibrated["sigma_normal"] < 0.060


def test_trial_prefix_calibration_is_causal_and_frozen_after_window():
    params = calibrate(journal_params("journal_normalized_beta__variance_gamma", {"calibration_source": "trial_prefix", "T": 60, "first_malicious_round": 60}))
    generated = generate_reports(params, 1, None)
    log = run_journal(generated["reports"], params, "aewma", None)
    for t in range(60):
        window = []
        for position in range(min(t, 29) + 1):
            window.append(core.compute_volatility(generated["reports"][position]))
        assert log["sigma_normal"][t] == pytest.approx(float(np.median(window)), rel=1e-12)
    for t in range(29, 60):
        assert log["sigma_normal"][t] == log["sigma_normal"][29]
    changed = np.array(generated["reports"])
    changed[10:] = changed[10:] * 3.0
    other = run_journal(changed, params, "aewma", None)
    assert np.array_equal(other["sigma_normal"][:10], log["sigma_normal"][:10])
    assert not np.array_equal(other["sigma_normal"][10:30], log["sigma_normal"][10:30])


def test_translation_invariance_of_the_common_truth():
    params = calibrate(journal_params(RAW_VARIANCE, {"T": 40, "first_malicious_round": 30}))
    generated = generate_reports(params, 9, {"start": 5, "end": 10, "gamma": 3})
    shifted = generated["reports"] + 1000.0
    for method in ["aewma", "static"]:
        base = run_journal(generated["reports"], params, method, None)
        moved = run_journal(shifted, params, method, None)
        assert np.allclose(base["trust"], moved["trust"], rtol=0.0, atol=1e-9)
        assert np.array_equal(base["flagged"], moved["flagged"])
        assert base["mis_order"] == moved["mis_order"]
        assert np.allclose(moved["consensus"] - base["consensus"], 1000.0, atol=1e-9)
