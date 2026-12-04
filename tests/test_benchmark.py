import math

import numpy as np
import pytest

from benchmark import harness
from benchmark.methods import METHODS
from benchmark.methods.dtd_methods import VARIANTS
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
    return run_engine(reports, dataset["available"], params, VARIANTS[name]["method"])


def assert_same(record, result):
    assert np.array_equal(record["trust"], result["trust"])
    assert np.array_equal(record["flagged"], result["flagged"])
    assert np.array_equal(record["consensus"], result["consensus"], equal_nan=True)
    assert record["consensus_sets"] == result["consensus_sets"]
    assert np.array_equal(record["stake"], result["stake"])


@pytest.mark.parametrize("name", ["dtd_aewma_raw", "dtd_aewma_norm", "dtd_static_mean"])
def test_wrappers_equal_run_engine_for_i0_and_i1_seeds_0_to_2(window_a, name):
    dataset = window_a["dataset"]
    training = dataset["training_rounds"]
    record = harness.run_full(name, {}, dataset["reports"], dataset["available"], training)
    assert_same(record, engine_result(window_a, name, dataset["reports"]))
    config = iot_experiments.make_config("i1", "temperature", "bias", 20.0, 3, {"label": "bias_20s"})
    spec = iot_experiments.attack_spec(config, window_a["calibration"]["s"])
    for seed in range(3):
        setup = iot_experiments.attack_setup(seed, dataset, 3)
        attacked = attacks.apply_attack(dataset["reports"], dataset["available"], setup["attackers"], setup["start"], spec)
        record = harness.run_full(name, {}, attacked, dataset["available"], training)
        assert_same(record, engine_result(window_a, name, attacked))


def test_prefix_cached_run_equals_full_run():
    dataset = harness.window_data("temperature", "A")
    config = harness.make_config("B1", "temperature", "bias", 5.0, -1.0, 3, {})
    setup = iot_experiments.attack_setup(4, dataset, 3)
    spec = harness.attack_spec(config, dataset["s"])
    attacked = attacks.apply_attack(dataset["reports"], dataset["available"], setup["attackers"], setup["start"], spec)
    context = harness.method_context("dtd_aewma_raw", {"trust_target": 0.9}, dataset)
    cached = harness.continue_run(context, attacked, dataset)
    full = harness.run_full("dtd_aewma_raw", {"trust_target": 0.9}, attacked, dataset["available"], dataset["training_rounds"])
    assert np.array_equal(cached["trust"], full["trust"])
    assert np.array_equal(cached["flagged"], full["flagged"])
    assert cached["consensus_sets"] == full["consensus_sets"]


def test_prefix_guard_rejects_early_changes():
    dataset = harness.window_data("temperature", "A")
    context = harness.method_context("median_only", {}, dataset)
    changed = dataset["reports"].copy()
    changed[10, 0] = changed[10, 0] + 1.0
    with pytest.raises(ValueError):
        harness.continue_run(context, changed, dataset)


class SpyMethod:
    def __init__(self, name, options):
        self.calls = []

    def calibrate(self, train_reports, train_available):
        self.train_shape = train_reports.shape
        self.n = train_reports.shape[1]

    def step(self, reports_t, available_t):
        self.calls.append({"reports_shape": reports_t.shape, "available_shape": available_t.shape})
        reports_t[:] = -1.0
        return {"trust": np.ones(self.n), "flagged": np.zeros(self.n, dtype=bool), "consensus_set": [], "consensus": float("nan")}


def test_methods_only_receive_one_round_at_a_time(monkeypatch):
    spies = []

    def make_spy(name, options):
        spy = SpyMethod(name, options)
        spies.append(spy)
        return spy

    monkeypatch.setattr(harness, "make_method", make_spy)
    reports = np.arange(40, dtype=float).reshape(10, 4)
    available = np.ones((10, 4), dtype=bool)
    original = reports.copy()
    harness.run_full("spy", {}, reports, available, 3)
    spy = spies[0]
    assert spy.train_shape == (3, 4)
    assert len(spy.calls) == 10
    for call in spy.calls:
        assert call["reports_shape"] == (4,)
        assert call["available_shape"] == (4,)
    assert np.array_equal(reports, original)


def test_invalid_consensus_set_is_rejected():
    with pytest.raises(ValueError):
        harness.validate_output({"trust": np.ones(3), "flagged": np.zeros(3, dtype=bool), "consensus_set": [2, 1], "consensus": 0.0}, 3)


def hand_dataset():
    T = 10
    n = 4
    dataset = {}
    dataset["reports"] = np.zeros((T, n))
    dataset["available"] = np.ones((T, n), dtype=bool)
    dataset["present"] = np.ones((T, n), dtype=bool)
    dataset["present"][6, 1] = False
    dataset["training_rounds"] = 4
    dataset["round_minutes"] = 5
    dataset["s"] = 2.0
    return dataset


def hand_record(T, n):
    record = harness.new_record(T, n)
    record["consensus"][:] = 10.0
    for t in range(T):
        record["consensus_sets"][t] = [0, 1, 2]
    return record


def test_attack_scorecard_metrics_on_hand_made_example():
    dataset = hand_dataset()
    record = hand_record(10, 4)
    clean = hand_record(10, 4)
    record["flagged"][7, 3] = True
    record["flagged"][5, 0] = True
    record["flagged"][6, 1] = True
    record["consensus"][6] = 11.0
    record["consensus"][8] = 12.0
    for t in range(6, 8):
        record["consensus_sets"][t] = [0, 1, 2, 3]
    setup = {"start": 6, "attackers": [2, 3]}
    spec = {"kind": "drift", "rate": 1.0}
    metrics = harness.attack_metrics(record, clean, dataset, setup, spec)
    assert metrics["detection_rate"] == 50.0
    assert metrics["ttd_hours"] == pytest.approx((2 + 5) / 2.0 * 5.0 / 60.0)
    assert metrics["bias_at_detection_s"] == pytest.approx(1.0 * (7 - 6) / 2.0)
    assert metrics["honest_fpr_round"] == pytest.approx(100.0 * 1 / 11)
    assert metrics["honest_flag_share"] == pytest.approx((100.0 / 6 + 0.0) / 2.0)
    assert metrics["attacker_in_consensus"] == pytest.approx(100.0)
    assert metrics["consensus_shift"] == pytest.approx((1.0 + 0.0 + 2.0 + 0.0) / 4.0)
    assert metrics["honest_stake_lost_eq12"] is None


def test_event_scorecard_metrics_on_hand_made_example():
    dataset = hand_dataset()
    record = hand_record(10, 4)
    clean = hand_record(10, 4)
    record["trust"][:] = 1.0
    clean["trust"][:] = 1.0
    record["trust"][6:9, 0] = 0.5
    record["flagged"][6, 0] = True
    offsets = np.zeros((2, 4))
    offsets[:, 0] = 5.0
    offsets[:, 1] = 1.0
    metrics = harness.event_metrics(record, clean, dataset, 5, 2, offsets)
    assert metrics["honest_fpr_round"] == pytest.approx(100.0 / 7)
    assert metrics["event_flag_share_strict"] == pytest.approx(25.0)
    assert metrics["event_flag_share_unaffected"] == pytest.approx(0.0)
    assert metrics["recovery_rounds"] == 3


def test_negative_sign_mirrors_the_attack():
    reports = np.zeros((6, 2))
    available = np.ones((6, 2), dtype=bool)
    available[4, 1] = False
    plus = attacks.apply_attack(reports, available, [1], 2, {"kind": "drift", "rate": 0.5})
    minus = attacks.apply_attack(reports, available, [1], 2, {"kind": "drift", "rate": 0.5, "sign": -1.0})
    assert np.array_equal(minus, -plus)
    assert plus[5, 1] == 1.5
    assert plus[4, 1] == 0.0


def test_median_only_is_registered_and_never_flags():
    method = METHODS["median_only"]("median_only", {})
    method.calibrate(np.zeros((3, 3)), np.ones((3, 3), dtype=bool))
    output = method.step(np.array([1.0, 5.0, 2.0]), np.array([True, True, False]))
    assert output["consensus"] == 3.0
    assert not output["flagged"].any()
    assert output["consensus_set"] == [0, 1]
    assert math.isnan(method.step(np.zeros(3), np.zeros(3, dtype=bool))["consensus"])
