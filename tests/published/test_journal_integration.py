import numpy as np
import pytest

from journal_reference import reference_run

from dtd.journal_calibration import calibrate
from dtd.journal_config import PROFILES, journal_params
from dtd.journal_engine import run_journal
from dtd.journal_reports import generate_reports, volatility_factors
from experiments.published import registry

PINNED_REPORT_HASHES = [
    ["journal_raw_beta__variance_gamma", {}, None, "b1539e094b38662432918589214474c118f518de0da8132181bb0f35f0ef1363"],
    ["journal_raw_beta__std_gamma", {"attacker_state": "active"}, {"start": 100, "end": 139, "gamma": 5}, "ab594c1525f425539509018155f02348538f6206fef65ab6d89d64ede6d9deb1"],
    ["journal_raw_beta__variance_gamma", {"attacker_state": "active"}, {"start": 100, "end": 139, "gamma": 5}, "4478f69af75769d0be00a802869c3dc14c0eed109fb777e2bdd47dcaccd6f628"],
    ["journal_raw_beta__std_gamma", {"attacker_state": "none"}, {"start": 0, "end": 139, "gamma": 3}, "01533174705c173a693047125813a8f3bf7134d684389c84db8502021f096866"],
    ["journal_raw_beta__variance_gamma", {"attacker_state": "none"}, {"start": 75, "end": 85, "gamma": 50}, "5e2c3102d13fc00c664cae588c51a69c8d6a801e7e6e54a4538b1675c59a066d"],
    ["journal_raw_beta__variance_gamma", {"N": 100, "n_attackers": 15}, None, "5891df1715475a349f98acc3c1e3001870ba4de4783ad36acf9030c5a0c5f1f4"],
    ["journal_raw_beta__variance_gamma", {"n_attackers": 7, "identity_policy": "lowest"}, None, "9a7aa714142df91abb353dd188d9fa6afdeb2b802bcbea89c45b17fe7ffc0696"],
]
PINNED_CALIBRATION_N20 = {"sigma_normal": 0.05027744969074446, "mu_d": 0.05808581680810787, "theta": 0.1742574504243236}


@pytest.mark.parametrize("case", PINNED_REPORT_HASHES)
def test_frozen_report_streams(case):
    generated = generate_reports(journal_params(case[0], case[1]), 0, case[2])
    assert generated["report_hash"] == case[3]


def test_frozen_calibration_values_at_n20():
    params = calibrate(journal_params("journal_normalized_beta__std_gamma", None))
    for key in PINNED_CALIBRATION_N20:
        assert params[key] == pytest.approx(PINNED_CALIBRATION_N20[key], rel=1e-14)


def test_every_registered_schedule_hits_exactly_its_rounds():
    seen = []
    for cell in registry.all_cells():
        schedule = cell["schedule"]
        if schedule is None or str(schedule) in seen:
            continue
        seen.append(str(schedule))
        for mode in ["variance", "std"]:
            params = journal_params("journal_raw_beta__" + mode + "_gamma", cell["overrides"])
            factors = volatility_factors(params, schedule)
            inside = 0
            for t in range(params["T"]):
                if schedule["start"] <= t <= schedule["end"]:
                    inside = inside + 1
                    if schedule["gamma"] > 1:
                        assert factors[t] > 1.0
                else:
                    assert factors[t] == 1.0
            assert inside == schedule["end"] - schedule["start"] + 1
    assert len(seen) >= 17


def setting_from(params, method):
    setting = {}
    for key in ["beta_mode", "beta_value", "sigma_normal", "calibration_source", "sigma_normal_rounds", "sigma_normal_statistic", "alpha_base", "theta", "theta_policy", "K_aewma", "K_static", "tau", "lambda_rule", "slash_policy", "initial_stake", "trust_average"]:
        setting[key] = params[key]
    setting["method"] = method
    return setting


@pytest.mark.parametrize("profile", sorted(PROFILES.keys()))
@pytest.mark.parametrize("design", ["e1", "e2_primary"])
def test_published_constants_engine_matches_reference_over_the_full_horizon(profile, design):
    overrides = {}
    schedule = None
    if design == "e2_primary":
        overrides = {"attacker_state": "active"}
        schedule = {"start": 100, "end": 139, "gamma": 5}
    params = calibrate(journal_params(profile, overrides))
    assert params["K_aewma"] == 1.19 and params["K_static"] == 31.5 and params["sigma_normal"] > 0
    generated = generate_reports(params, 0, schedule)
    rows = []
    for t in range(params["T"]):
        row = []
        for value in generated["reports"][t]:
            row.append(float(value))
        rows.append(row)
    for method in ["aewma", "static"]:
        log = run_journal(generated["reports"], params, method, None)
        expected = reference_run(rows, setting_from(params, method))
        for t in range(params["T"]):
            assert log["alpha"][t] == pytest.approx(expected[t]["alpha"], rel=1e-9)
            assert list(log["mis_order"][t]) == expected[t]["mis_order"], method + " round " + str(t)
            assert np.allclose(log["trust"][t], np.asarray(expected[t]["trust"]), rtol=1e-9, atol=1e-12)
            assert list(log["flagged"][t]) == expected[t]["flagged"]
            assert np.allclose(log["stake"][t], np.asarray(expected[t]["stake"]), rtol=1e-9, atol=1e-12)
