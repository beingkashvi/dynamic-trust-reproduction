import os

import pytest

from baseline.frozen_v2 import FROZEN_V2_PATH, all_check_runs, load_frozen_v2
from dtd.calibration import calibrate
from dtd.config import PROFILES, profile_params


def same_value(expected, actual):
    if isinstance(expected, float):
        return actual == pytest.approx(expected, rel=1e-9, abs=1e-12)
    return expected == actual


@pytest.fixture(scope="module")
def frozen_v2():
    if not os.path.exists(FROZEN_V2_PATH):
        pytest.skip("baseline/FROZEN_V2.json is missing")
    return load_frozen_v2()


def test_profiles_are_frozen(frozen_v2):
    for name in frozen_v2["profiles"]:
        assert name in PROFILES
        params = profile_params(name)
        for key in frozen_v2["profiles"][name]["params"]:
            assert params[key] == frozen_v2["profiles"][name]["params"][key], name + " " + key


def test_profile_calibrations_are_frozen(frozen_v2):
    for profile in frozen_v2["synthetic_calibration"]:
        params = calibrate(profile_params(profile))
        for key in frozen_v2["synthetic_calibration"][profile]:
            assert same_value(frozen_v2["synthetic_calibration"][profile][key], params[key]), profile + " " + key


def test_v2_regression_runs_are_frozen(frozen_v2):
    actual = all_check_runs()
    expected = frozen_v2["regression_checks"]
    assert sorted(actual.keys()) == sorted(expected.keys())
    for name in expected:
        for key in expected[name]:
            assert same_value(expected[name][key], actual[name][key]), name + " " + key
