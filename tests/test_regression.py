import pytest

from dtd.calibration import calibrate
from dtd.config import default_params
from dtd.metrics import time_to_detection
from dtd.simulation import run_simulation


@pytest.fixture(scope="module")
def params():
    return calibrate(default_params())


def ttds_for(params, method):
    result = run_simulation(params, method, 42, {}, True)
    ttds = []
    for node in result["attackers"]:
        ttds.append(time_to_detection(result["trust"], node, params["T_switch"], params["tau"]))
    return ttds


def test_calibrated_K(params):
    assert round(params["K"], 4) == 0.2089


def test_static_ttd_seed_42(params):
    assert ttds_for(params, "static") == [7, 7, 6]


def test_aewma_ttd_seed_42(params):
    assert ttds_for(params, "aewma") == [1, 1, 1]


def test_aewma_attacker_17_trust_at_round_100(params):
    result = run_simulation(params, "aewma", 42, {}, True)
    assert round(float(result["trust"][100, 17]), 4) == 0.0037
