import math

import numpy as np
import pytest

from dtd.calibration import calibrate
from dtd.config import default_params
from dtd.simulation import make_volatility_schedule, run_simulation


@pytest.fixture(scope="module")
def params():
    return calibrate(default_params())


def test_volatility_schedule():
    schedule = make_volatility_schedule(120, 75, 85, 50.0)
    assert len(schedule) == 11
    assert schedule[75] == 50.0
    assert schedule[85] == 50.0
    assert 74 not in schedule
    assert 86 not in schedule


def test_same_seed_identical_different_seed_differs(params):
    first = run_simulation(params, "aewma", 5, {}, True)
    second = run_simulation(params, "aewma", 5, {}, True)
    other = run_simulation(params, "aewma", 6, {}, True)
    assert np.array_equal(first["trust"], second["trust"])
    assert np.array_equal(first["reports"], second["reports"])
    assert np.array_equal(first["mis_size"], second["mis_size"])
    assert not np.array_equal(first["ground_truth"], other["ground_truth"])
    assert not np.array_equal(first["trust"], other["trust"])


def test_methods_see_identical_reports(params):
    schedule = make_volatility_schedule(params["T"], params["T_switch"], params["T"] - 1, 5.0)
    aewma = run_simulation(params, "aewma", 11, schedule, True)
    static = run_simulation(params, "static", 11, schedule, True)
    assert np.array_equal(aewma["ground_truth"], static["ground_truth"])
    assert np.array_equal(aewma["sigma"], static["sigma"])
    assert np.array_equal(aewma["reports"], static["reports"])


def test_calibration_mu(params):
    expected = 2.0 * params["sigma_noise"] / math.sqrt(math.pi)
    assert abs(params["mu"] - expected) / expected < 0.10
    assert params["K"] == pytest.approx(params["mu"] / (-math.log(0.9)))
    assert params["theta"] == pytest.approx(3.0 * params["mu"])
    assert params["lambda_penalty"] == pytest.approx(1.0 / params["K"])


def test_calibration_does_not_change_input():
    original = default_params()
    calibrate(original)
    assert original["K"] is None
    assert original["theta"] is None


@pytest.mark.parametrize("method", ["aewma", "static"])
def test_calm_run_flags_no_honest_node(params, method):
    result = run_simulation(params, method, 42, {}, False)
    for node in result["honest"]:
        assert not np.any(result["flagged"][:, node])


@pytest.mark.parametrize("method", ["aewma", "static"])
@pytest.mark.parametrize("seed", [42, 43, 44])
def test_whitewashing_detected_without_false_flags(params, method, seed):
    result = run_simulation(params, method, seed, {}, True)
    T_switch = params["T_switch"]
    for node in result["attackers"]:
        assert np.any(result["flagged"][T_switch:, node])
    for node in result["honest"]:
        assert not np.any(result["flagged"][T_switch:, node])
