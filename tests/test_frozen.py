import os

import pytest

from baseline.frozen import FROZEN_PATH, all_check_runs, load_frozen
from dtd.calibration import calibrate
from dtd.config import ENGINE, default_params
from iot.calibrate_real import calibrate_real, load_dataset


def same_value(expected, actual):
    if isinstance(expected, float):
        return actual == pytest.approx(expected, rel=1e-9, abs=1e-12)
    return expected == actual


@pytest.fixture(scope="module")
def frozen():
    if not os.path.exists(FROZEN_PATH):
        pytest.skip("baseline/FROZEN.json is missing")
    return load_frozen()


def test_engine_mode_is_frozen(frozen):
    assert ENGINE["fast"] == frozen["environment"]["engine_fast"]


def test_default_params_are_frozen(frozen):
    params = default_params()
    for key in frozen["default_params"]:
        assert params[key] == frozen["default_params"][key], key


def test_synthetic_calibration_is_frozen(frozen):
    params = calibrate(default_params())
    for key in frozen["synthetic_calibration"]:
        assert same_value(frozen["synthetic_calibration"][key], params[key]), key


def test_window_calibrations_are_frozen(frozen):
    for window in ["A", "B"]:
        for name in ["temperature", "humidity"]:
            calibration = calibrate_real(load_dataset(name, window))
            expected = frozen["windows"][window]["variables"][name]["calibration"]
            for key in expected:
                assert same_value(expected[key], calibration[key]), window + " " + name + " " + key


def test_regression_runs_are_frozen(frozen):
    actual = all_check_runs()
    expected = frozen["regression_checks"]
    assert sorted(actual.keys()) == sorted(expected.keys())
    for name in expected:
        for key in expected[name]:
            assert same_value(expected[name][key], actual[name][key]), name + " " + key
