import math

import numpy as np
import pytest

from dtd.journal_calibration import calibrate
from dtd.journal_config import journal_params
from dtd.journal_engine import resolve_options, run_journal
from dtd.journal_reports import generate_reports, validate_schedule, volatility_factors

RAW_STD = "journal_raw_beta__std_gamma"


def calibrated(overrides):
    return calibrate(journal_params(RAW_STD, overrides))


def test_reports_must_match_the_horizon_exactly():
    params = calibrated({"T": 20, "first_malicious_round": 15})
    reports = generate_reports(params, 0, None)["reports"]
    with pytest.raises(ValueError):
        run_journal(reports[:19], params, "aewma", None)
    with pytest.raises(ValueError):
        run_journal(np.vstack([reports, reports[:1]]), params, "aewma", None)


def test_reports_must_be_two_dimensional_and_finite():
    params = calibrated({"T": 20, "first_malicious_round": 15})
    reports = generate_reports(params, 0, None)["reports"]
    with pytest.raises(ValueError):
        run_journal(reports[0], params, "aewma", None)
    with pytest.raises(ValueError):
        run_journal(reports[None, :, :], params, "aewma", None)
    for bad in [np.nan, np.inf, -np.inf]:
        broken = np.array(reports)
        broken[7, 3] = bad
        with pytest.raises(ValueError):
            run_journal(broken, params, "static", None)


@pytest.mark.parametrize("schedule", [
    {"start": 10, "end": 5, "gamma": 2},
    {"start": -1, "end": 5, "gamma": 2},
    {"start": 130, "end": 140, "gamma": 2},
    {"start": 0, "end": 5, "gamma": 0},
    {"start": 0, "end": 5, "gamma": -3},
    {"start": 0, "end": 5, "gamma": float("nan")},
    {"start": 0, "end": 5, "gamma": float("inf")},
    {"start": 0, "end": 5, "gamma": "5"},
    {"start": 0, "end": 5, "gamma": True},
    {"start": 0.0, "end": 5, "gamma": 2},
    {"start": 0, "end": 5},
    {"start": 0, "end": 5, "gamma": 2, "rounds": 3},
    [0, 5, 2],
])
def test_invalid_volatility_schedules_are_rejected(schedule):
    params = journal_params(RAW_STD, None)
    with pytest.raises(ValueError):
        validate_schedule(params, schedule)
    with pytest.raises(ValueError):
        generate_reports(params, 0, schedule)


def test_schedule_endpoints_are_both_included():
    params = journal_params(RAW_STD, None)
    factors = volatility_factors(params, {"start": 100, "end": 139, "gamma": 5})
    assert factors[99] == 1.0
    assert factors[100] == 5.0
    assert factors[139] == 5.0
    assert int(np.sum(factors == 5.0)) == 40
    single = volatility_factors(params, {"start": 0, "end": 0, "gamma": 4})
    assert single[0] == 4.0
    assert single[1] == 1.0
    variance = volatility_factors(journal_params("journal_raw_beta__variance_gamma", None), {"start": 75, "end": 85, "gamma": 50})
    assert int(np.sum(variance > 1.0)) == 11
    assert variance[75] == pytest.approx(math.sqrt(50.0))
    assert variance[85] == pytest.approx(math.sqrt(50.0))
    assert variance[74] == 1.0
    assert variance[86] == 1.0


def test_identity_stream_does_not_disturb_honest_noise_or_truth():
    highest = generate_reports(journal_params(RAW_STD, {"identity_policy": "highest"}), 12, None)
    lowest = generate_reports(journal_params(RAW_STD, {"identity_policy": "lowest"}), 12, None)
    shuffled = generate_reports(journal_params(RAW_STD, {"identity_policy": "random"}), 12, None)
    assert np.array_equal(highest["truth"], lowest["truth"])
    assert np.array_equal(highest["truth"], shuffled["truth"])
    for node in range(3, 17):
        assert np.array_equal(highest["reports"][:, node], lowest["reports"][:, node])
    for node in range(20):
        if node not in shuffled["designated"] and node not in highest["designated"]:
            assert np.array_equal(highest["reports"][:, node], shuffled["reports"][:, node])


def test_partial_options_are_merged_and_unknown_options_rejected():
    assert resolve_options(None) == {"keep_weights": False, "audit_exact": False}
    assert resolve_options({"audit_exact": True}) == {"keep_weights": False, "audit_exact": True}
    with pytest.raises(ValueError):
        resolve_options({"keep_weight": True})
    with pytest.raises(ValueError):
        resolve_options({"audit_exact": 1})
    params = calibrated({"T": 12, "first_malicious_round": 10})
    reports = generate_reports(params, 0, None)["reports"]
    log = run_journal(reports, params, "static", {"keep_weights": True})
    assert log["weights"].shape == (12, 20, 20)
    assert "exact_size" not in log


def test_static_alpha_is_labelled_diagnostic_not_applied():
    params = calibrated({"T": 12, "first_malicious_round": 10})
    reports = generate_reports(params, 0, None)["reports"]
    assert run_journal(reports, params, "aewma", None)["alpha_role"] == "applied"
    assert run_journal(reports, params, "static", None)["alpha_role"] == "diagnostic_not_applied"
    assert run_journal(reports, params, "static_time_averaged", None)["alpha_role"] == "diagnostic_not_applied"


@pytest.mark.parametrize("method", ["aewma", "static", "static_time_averaged"])
def test_no_future_data_every_logged_field_is_causal(method):
    params = calibrate(journal_params("journal_normalized_beta__std_gamma", {"T": 30, "first_malicious_round": 20, "calibration_source": "trial_prefix"}))
    reports = generate_reports(params, 4, {"start": 10, "end": 14, "gamma": 3})["reports"]
    changed = np.array(reports)
    changed[18:] = changed[18:] + np.linspace(0.0, 5.0, 20)
    first = run_journal(reports, params, method, {"keep_weights": True})
    second = run_journal(changed, params, method, {"keep_weights": True})
    for key in ["sigma", "sigma_normal", "beta_effective", "beta_star", "alpha", "theta", "edges", "density", "mis_size", "consensus", "averages", "trust", "flagged", "penalty", "stake", "weights"]:
        assert np.array_equal(first[key][:18], second[key][:18]), key
    assert first["mis_order"][:18] == second["mis_order"][:18]
    assert not np.array_equal(first["weights"][18:], second["weights"][18:])
