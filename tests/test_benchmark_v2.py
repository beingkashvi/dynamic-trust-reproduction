import numpy as np
import pytest

from benchmark import harness
from benchmark.methods import BASELINE_METHODS, BASELINE_METHODS_V2, BASELINE_SETS, METHODS
from benchmark.methods.dtd_methods import V2_KEYS, VARIANTS
from dtd.simulation import run_engine
from iot import attacks
from iot import experiments as iot_experiments
from iot.calibrate_real import calibrate_real, iot_params, load_dataset


@pytest.fixture(scope="module")
def window_a():
    dataset = load_dataset("temperature", "A")
    return {"dataset": dataset, "calibration": calibrate_real(dataset)}


def engine_result(window_a, name, reports):
    dataset = window_a["dataset"]
    params = iot_params(window_a["calibration"], dataset, VARIANTS[name]["sigma_mode"])
    for key in V2_KEYS:
        if key in VARIANTS[name]:
            params[key] = VARIANTS[name][key]
    return run_engine(reports, dataset["available"], params, VARIANTS[name]["method"])


def test_v1_comparator_set_is_unchanged():
    assert BASELINE_METHODS == ["dtd_aewma_raw", "dtd_aewma_norm", "dtd_static_mean"]
    assert BASELINE_SETS["v1"] == BASELINE_METHODS
    for name in BASELINE_METHODS:
        for key in ["mis_solver", "trust_average", "static_mode"]:
            assert key not in VARIANTS[name]
    for name in BASELINE_METHODS_V2:
        assert name in METHODS
        assert VARIANTS[name]["mis_solver"] == "exact"
        assert VARIANTS[name]["trust_average"] == "literal"


@pytest.mark.parametrize("name", ["dtd_v2_aewma_raw", "dtd_v2_aewma_norm", "dtd_v2_static_mean", "dtd_v2_static_raw"])
def test_v2_wrappers_equal_run_engine(window_a, name):
    dataset = window_a["dataset"]
    training = dataset["training_rounds"]
    record = harness.run_full(name, {}, dataset["reports"], dataset["available"], training)
    result = engine_result(window_a, name, dataset["reports"])
    assert np.array_equal(record["trust"], result["trust"])
    assert np.array_equal(record["flagged"], result["flagged"])
    assert record["consensus_sets"] == result["consensus_sets"]
    assert result["mis_certified"].all()
    config = iot_experiments.make_config("i1", "temperature", "bias", 20.0, 3, {"label": "bias_20s"})
    spec = iot_experiments.attack_spec(config, window_a["calibration"]["s"])
    setup = iot_experiments.attack_setup(1, dataset, 3)
    attacked = attacks.apply_attack(dataset["reports"], dataset["available"], setup["attackers"], setup["start"], spec)
    record = harness.run_full(name, {}, attacked, dataset["available"], training)
    result = engine_result(window_a, name, attacked)
    assert np.array_equal(record["trust"], result["trust"])
    assert np.array_equal(record["stake"], result["stake"])
