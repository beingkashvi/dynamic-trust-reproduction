import math

import numpy as np
import pytest

from dtd.calibration import calibrate
from dtd.config import default_params
from dtd.metrics import fpr_rate, stake_lost
from dtd.simulation import (
    generate_reports,
    make_volatility_schedule,
    penalty_rate,
    run_simulation,
    trust_reference_set,
    trust_scale,
)


@pytest.fixture(scope="module")
def params():
    return calibrate(default_params())


def deviations(mode, gamma):
    settings = default_params()
    settings["gamma_mode"] = mode
    rng = np.random.default_rng(3)
    reports = generate_reports(rng, settings, 0, 100.0, gamma, False, np.ones(settings["N"]))
    return reports - 100.0


def test_gamma_variance_mode_scales_std_by_sqrt_gamma():
    std_mode = deviations("std", 4.0)
    variance_mode = deviations("variance", 4.0)
    assert np.allclose(variance_mode * 2.0, std_mode)
    assert np.allclose(deviations("variance", 9.0), deviations("std", 3.0))
    assert np.array_equal(deviations("variance", 1.0), deviations("std", 1.0))


def test_gamma_variance_mode_does_not_scale_attackers():
    settings = default_params()
    settings["gamma_mode"] = "variance"
    first = generate_reports(np.random.default_rng(5), settings, 120, 100.0, 4.0, True, np.ones(20))
    settings["gamma_mode"] = "std"
    second = generate_reports(np.random.default_rng(5), settings, 120, 100.0, 4.0, True, np.ones(20))
    assert np.allclose(first[17:], second[17:])


def test_trust_reference_set():
    settings = default_params()
    assert trust_reference_set(settings, [1, 3], 5) == [1, 3]
    settings["trust_reference"] = "all"
    assert trust_reference_set(settings, [1, 3], 5) == [0, 1, 2, 3, 4]


def test_trust_reference_all_changes_only_trust(params):
    settings = dict(params)
    settings["trust_reference"] = "all"
    consensus = run_simulation(params, "aewma", 4, {}, True)
    everyone = run_simulation(settings, "aewma", 4, {}, True)
    assert np.array_equal(consensus["reports"], everyone["reports"])
    assert np.array_equal(consensus["mis_size"], everyone["mis_size"])
    assert not np.array_equal(consensus["trust"], everyone["trust"])


def test_K_by_method_is_used_and_kept_by_calibration():
    settings = default_params()
    settings["K_by_method"] = {"aewma": 0.47, "static": 30.0}
    calibrated = calibrate(settings)
    assert calibrated["K_by_method"] == {"aewma": 0.47, "static": 30.0}
    assert trust_scale(calibrated, "aewma") == 0.47
    assert trust_scale(calibrated, "static") == 30.0
    assert penalty_rate(calibrated, "static") == pytest.approx(1.0 / 30.0)
    assert trust_scale(calibrate(default_params()), "aewma") == pytest.approx(0.2089, abs=1e-4)


def test_fpr_rate_hand_example():
    trust = np.array([
        [0.9, 0.3, 0.9],
        [0.2, 0.9, 0.9],
        [0.9, 0.9, 0.1],
    ])
    assert fpr_rate(trust, [0, 1], 0.4, 0, 2) == pytest.approx(100.0 * 2.0 / 6.0)
    assert fpr_rate(trust, [0, 1, 2], 0.4, 1, 2) == pytest.approx(100.0 * 2.0 / 6.0)
    assert fpr_rate(trust, [], 0.4, 0, 2) == 0.0


def test_stake_lost_hand_example():
    stake = np.array([
        [2.0, 2.0, 2.0],
        [1.0, 2.0, 0.5],
    ])
    assert stake_lost(stake, [0, 1], 2.0, 1) == pytest.approx(25.0)
    assert stake_lost(stake, [0, 1, 2], 2.0, 0) == pytest.approx(0.0)
    assert stake_lost(stake, [2], 2.0, 1) == pytest.approx(75.0)


def test_remove_slashed_survives_an_empty_network(params):
    settings = dict(params)
    settings["remove_slashed"] = True
    settings["n_attackers"] = 0
    settings["T"] = 120
    schedule = make_volatility_schedule(120, 75, 85, 50.0)
    result = run_simulation(settings, "aewma", 0, schedule, False)
    assert result["mis_size"][-1] == 0
    assert math.isnan(result["consensus"][-1])
