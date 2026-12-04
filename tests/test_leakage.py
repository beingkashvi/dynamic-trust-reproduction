import numpy as np

from dtd.calibration import calibrate
from dtd.config import default_params, profile_params
from experiments.v2 import paper_experiments as pe
from iot.calibrate_real import calibrate_real, load_dataset


def test_synthetic_calibration_ignores_attack_and_volatility_settings():
    base = calibrate(profile_params("paper_literal"))
    for change in [{"delta": 50.0}, {"n_attackers": 7}, {"T_switch": 20}, {"gamma_mode": "std"}, {"static_mode": "mean"}, {"mis_solver": "greedy"}]:
        params = profile_params("paper_literal")
        for key in change:
            params[key] = change[key]
        other = calibrate(params)
        assert other["K"] == base["K"]
        assert other["theta"] == base["theta"]


def test_calibration_seed_is_outside_every_evaluation_seed_range():
    largest = max(pe.RUNS.values())
    assert default_params()["calibration_seed"] >= largest
    assert profile_params("paper_literal")["calibration_seed"] >= largest


def test_iot_calibration_reads_only_the_training_window():
    dataset = load_dataset("temperature", "A")
    original = calibrate_real(dataset)
    changed = dict(dataset)
    reports = dataset["reports"].copy()
    training = dataset["training_rounds"]
    reports[training:] = reports[training:] + 100.0
    changed["reports"] = reports
    available = dataset["available"].copy()
    available[training:] = False
    changed["available"] = available
    altered = calibrate_real(changed)
    assert altered["mu"] == original["mu"]
    assert altered["sigma_calm"] == original["sigma_calm"]
    assert np.array_equal(altered["pair_means"], original["pair_means"])
