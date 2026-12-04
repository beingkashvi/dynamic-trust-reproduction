import pytest

from dtd.config import default_params
from dtd.journal_calibration import calibrate
from dtd.journal_config import (
    PROFILES,
    PUBLISHED,
    PUBLISHED_RUNS,
    TEXTUAL_ANCHORS,
    attackers_for_share,
    config_hash,
    edge_count,
    journal_params,
    penalty_rate,
    theta_for,
    trust_scale,
    validate,
)
from dtd.journal_engine import run_journal
from dtd.journal_reports import generate_reports

PROFILE = "journal_raw_beta__variance_gamma"


def test_published_table3_defaults():
    params = journal_params(PROFILE, None)
    assert params["N"] == 20
    assert params["n_attackers"] == 3
    assert params["alpha_base"] == 0.8
    assert params["beta_value"] == 1.0
    assert params["tau"] == 0.4
    assert params["sigma_noise"] == 0.052
    assert params["delta"] == 3.0
    assert params["K_aewma"] == 1.19
    assert params["K_static"] == 31.5
    assert params["first_malicious_round"] == 100
    assert params["T"] == 140
    assert PUBLISHED_RUNS["main"]["value"] == 100
    assert PUBLISHED_RUNS["e3"]["value"] == 100
    assert PUBLISHED_RUNS["e4_per_cell"]["value"] == 50
    assert PUBLISHED_RUNS["e5_per_size"]["value"] == 50
    for key in PUBLISHED:
        assert len(PUBLISHED[key]["source"]) > 0


def test_four_profiles_cross_beta_and_gamma():
    combinations = []
    for name in PROFILES:
        params = journal_params(name, None)
        combinations.append(params["beta_mode"] + "/" + params["gamma_mode"])
    combinations.sort()
    assert combinations == ["normalized/std", "normalized/variance", "raw/std", "raw/variance"]
    for name in PROFILES:
        params = journal_params(name, None)
        assert params["sigma_noise"] == 0.052
        assert params["K_aewma"] == 1.19
        assert params["K_static"] == 31.5


def test_textual_anchors_are_declared():
    assert TEXTUAL_ANCHORS == {"E2": "std", "E3": "variance", "E4": "std", "E5": "std"}


def test_method_specific_k_and_penalty_rate():
    params = calibrate(journal_params(PROFILE, None))
    assert trust_scale(params, "aewma") == 1.19
    assert trust_scale(params, "static") == 31.5
    assert trust_scale(params, "static_time_averaged") == 1.19
    assert penalty_rate(params, "aewma") == pytest.approx(1.0 / 1.19)
    assert penalty_rate(params, "static") == pytest.approx(1.0 / 31.5)
    unit = calibrate(journal_params(PROFILE, {"lambda_rule": "unit"}))
    assert penalty_rate(unit, "static") == 1.0


def test_theta_policies():
    shared = calibrate(journal_params(PROFILE, None))
    k_scaled = calibrate(journal_params(PROFILE, {"theta_policy": "k_scaled"}))
    horizon = calibrate(journal_params(PROFILE, {"theta_policy": "horizon_scaled"}))
    theta = shared["theta"]
    assert theta == pytest.approx(3.0 * shared["mu_d"])
    assert theta_for(shared, "static", 50) == theta
    assert theta_for(shared, "aewma", 50) == theta
    assert theta_for(k_scaled, "static", 50) == pytest.approx(theta * 31.5 / 1.19)
    assert theta_for(k_scaled, "aewma", 50) == theta
    assert theta_for(horizon, "static", 0) == pytest.approx(theta)
    assert theta_for(horizon, "static", 9) == pytest.approx(10.0 * theta)
    assert theta_for(horizon, "aewma", 9) == theta
    assert theta_for(horizon, "static_time_averaged", 9) == theta


@pytest.mark.parametrize("override", [
    {"sigma_nosie": 0.05},
    {"K_aewma": 0.0},
    {"K_static": -1.0},
    {"N": 1},
    {"N": 20.0},
    {"n_attackers": 10},
    {"sigma_noise": -0.1},
    {"alpha_base": 1.5},
    {"alpha_base": 0.0},
    {"beta_value": -1.0},
    {"tau": 1.0},
    {"first_malicious_round": 141},
    {"beta_mode": "both"},
    {"theta_multiplier": 0.0},
    {"attacker_state": "sleeping"},
])
def test_invalid_configurations_are_rejected(override):
    with pytest.raises(ValueError):
        journal_params(PROFILE, override)


def test_unknown_profile_is_rejected():
    with pytest.raises(ValueError):
        journal_params("paper_literal", None)


def test_missing_calibration_is_rejected():
    params = journal_params(PROFILE, {"T": 5, "first_malicious_round": 5})
    with pytest.raises(ValueError):
        validate(params, True)
    reports = generate_reports(params, 0, None)["reports"]
    with pytest.raises(ValueError):
        run_journal(reports, params, "aewma", None)


def test_unknown_method_is_rejected():
    params = calibrate(journal_params(PROFILE, {"T": 5, "first_malicious_round": 5}))
    reports = generate_reports(params, 0, None)["reports"]
    with pytest.raises(ValueError):
        run_journal(reports, params, "voting", None)


def test_attackers_for_share():
    expected_half_up = {10: 2, 20: 3, 50: 8, 100: 15}
    expected_floor = {10: 1, 20: 3, 50: 7, 100: 15}
    for n in expected_half_up:
        assert attackers_for_share(n, 0.15, "half_up") == expected_half_up[n]
        assert attackers_for_share(n, 0.15, "floor") == expected_floor[n]


def test_complexity_edges():
    assert edge_count(20) == 190
    assert edge_count(100) == 4950
    assert edge_count(2) == 1


def test_config_hash_is_stable_and_sensitive():
    first = calibrate(journal_params(PROFILE, None))
    second = calibrate(journal_params(PROFILE, None))
    other = calibrate(journal_params("journal_normalized_beta__variance_gamma", None))
    assert config_hash(first) == config_hash(second)
    assert config_hash(first) != config_hash(other)


def test_legacy_defaults_are_untouched():
    legacy = default_params()
    assert legacy["sigma_noise"] == 0.02
    assert legacy["K"] is None
    assert legacy["static_mode"] == "mean"
    assert legacy["spec_profile"] == "historical_v1"
