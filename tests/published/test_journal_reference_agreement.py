import json
import os

import numpy as np
import pytest

from journal_reference import reference_run

from dtd.journal_calibration import calibrate
from dtd.journal_config import PROFILES, journal_params
from dtd.journal_engine import run_journal
from dtd.journal_reports import generate_reports

GOLDEN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden")
GOLDEN_NAMES = ["A_raw", "A_normalized", "B_raw", "B_normalized", "S_static", "S_static_time_averaged"]
SCALAR_FIELDS = ["sigma", "sigma_normal", "beta_effective", "alpha", "theta", "consensus"]
VECTOR_FIELDS = ["averages", "trust", "penalty", "stake"]


def setting_from(params, method):
    setting = {}
    for key in ["beta_mode", "beta_value", "sigma_normal", "calibration_source", "sigma_normal_rounds", "sigma_normal_statistic", "alpha_base", "theta", "theta_policy", "K_aewma", "K_static", "tau", "lambda_rule", "slash_policy", "initial_stake", "trust_average"]:
        setting[key] = params[key]
    setting["method"] = method
    return setting


def rows_of(reports):
    rows = []
    for t in range(len(reports)):
        row = []
        for value in reports[t]:
            row.append(float(value))
        rows.append(row)
    return rows


def assert_round_matches(log, t, expected, label):
    for field in SCALAR_FIELDS:
        assert log[field][t] == pytest.approx(expected[field], rel=1e-12, abs=1e-14), label + " round " + str(t) + " " + field
    assert int(log["edges"][t]) == expected["edges"], label + " round " + str(t) + " edges"
    assert list(log["mis_order"][t]) == list(expected["mis_order"]), label + " round " + str(t) + " order"
    assert list(log["mis_members"][t]) == list(expected["mis_members"]), label + " round " + str(t) + " members"
    for field in VECTOR_FIELDS:
        assert np.allclose(log[field][t], np.asarray(expected[field]), rtol=1e-12, atol=1e-14), label + " round " + str(t) + " " + field
    assert list(log["flagged"][t]) == list(expected["flagged"]), label + " round " + str(t) + " flags"


def load_golden(name):
    with open(os.path.join(GOLDEN_DIR, "golden_" + name + ".json")) as handle:
        return json.load(handle)


@pytest.mark.parametrize("name", GOLDEN_NAMES)
def test_engine_reproduces_hand_derived_golden_trace(name):
    trace = load_golden(name)
    params = journal_params(trace["profile"], trace["overrides"])
    log = run_journal(trace["reports"], params, trace["method"], {"keep_weights": True, "audit_exact": False})
    for t in range(len(trace["rounds"])):
        expected = trace["rounds"][t]
        assert_round_matches(log, t, expected, name)
        assert log["beta_star"][t] == pytest.approx(expected["beta_star"], rel=1e-12)
        n = params["N"]
        for i in range(n):
            for j in range(i + 1, n):
                key = str(i) + "-" + str(j)
                if key in expected["weights_upper"]:
                    assert log["weights"][t][i, j] == pytest.approx(expected["weights_upper"][key], rel=1e-12)
                else:
                    assert log["weights"][t][i, j] == 0.0


@pytest.mark.parametrize("name", GOLDEN_NAMES)
def test_reference_reproduces_hand_derived_golden_trace(name):
    trace = load_golden(name)
    params = journal_params(trace["profile"], trace["overrides"])
    rounds = reference_run(trace["reports"], setting_from(params, trace["method"]))
    for t in range(len(trace["rounds"])):
        expected = trace["rounds"][t]
        got = rounds[t]
        for field in SCALAR_FIELDS:
            assert got[field] == pytest.approx(expected[field], rel=1e-12, abs=1e-14)
        assert got["edges"] == expected["edges"]
        assert got["mis_order"] == expected["mis_order"]
        assert got["mis_members"] == expected["mis_members"]
        for field in VECTOR_FIELDS:
            assert np.allclose(got[field], expected[field], rtol=1e-12, atol=1e-14)
        assert got["flagged"] == expected["flagged"]


def compare_engine_with_reference(params, method, seed, schedule, label):
    generated = generate_reports(params, seed, schedule)
    log = run_journal(generated["reports"], params, method, None)
    rounds = reference_run(rows_of(generated["reports"]), setting_from(params, method))
    for t in range(params["T"]):
        expected = rounds[t]
        for field in ["sigma", "sigma_normal", "beta_effective", "alpha", "theta", "consensus"]:
            assert log[field][t] == pytest.approx(expected[field], rel=1e-9, abs=1e-12), label + " round " + str(t) + " " + field
        assert int(log["edges"][t]) == expected["edges"], label + " round " + str(t) + " edges"
        assert list(log["mis_order"][t]) == expected["mis_order"], label + " round " + str(t) + " order"
        for field in VECTOR_FIELDS:
            assert np.allclose(log[field][t], np.asarray(expected[field]), rtol=1e-9, atol=1e-12), label + " round " + str(t) + " " + field
        assert list(log["flagged"][t]) == expected["flagged"], label + " round " + str(t) + " flags"


TOY = {"T": 16, "first_malicious_round": 10}
TOY_SCHEDULE = {"start": 4, "end": 7, "gamma": 5}


@pytest.mark.parametrize("profile", sorted(PROFILES.keys()))
@pytest.mark.parametrize("method", ["aewma", "static", "static_time_averaged"])
@pytest.mark.parametrize("seed", [0, 1])
def test_engine_matches_independent_reference(profile, method, seed):
    params = calibrate(journal_params(profile, TOY))
    compare_engine_with_reference(params, method, seed, TOY_SCHEDULE, profile + " " + method)


@pytest.mark.parametrize("profile", sorted(PROFILES.keys()))
@pytest.mark.parametrize("policy", ["k_scaled", "horizon_scaled"])
def test_engine_matches_reference_under_theta_diagnostics(profile, policy):
    overrides = {"theta_policy": policy}
    for key in TOY:
        overrides[key] = TOY[key]
    params = calibrate(journal_params(profile, overrides))
    compare_engine_with_reference(params, "static", 2, TOY_SCHEDULE, profile + " " + policy)


@pytest.mark.parametrize("variant", [
    {"calibration_source": "trial_prefix"},
    {"trust_average": "self_excluded"},
    {"attack_noise": "honest_noise"},
    {"identity_policy": "random"},
    {"identity_policy": "lowest"},
    {"slash_policy": "once"},
    {"lambda_rule": "unit"},
    {"theta_multiplier": 10.0},
    {"N": 7, "n_attackers": 2},
    {"first_malicious_round": 11},
])
def test_engine_matches_reference_for_declared_alternatives(variant):
    overrides = {}
    for key in TOY:
        overrides[key] = TOY[key]
    for key in variant:
        overrides[key] = variant[key]
    params = calibrate(journal_params("journal_normalized_beta__std_gamma", overrides))
    for method in ["aewma", "static"]:
        compare_engine_with_reference(params, method, 3, TOY_SCHEDULE, str(variant) + " " + method)
