import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dtd.calibration import calibrate
from dtd.config import default_params
from dtd.metrics import time_to_detection
from dtd.simulation import run_engine, run_simulation
from iot import attacks
from iot import experiments as iot_experiments
from iot.calibrate_real import calibrate_real, iot_params, load_dataset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FROZEN_PATH = os.path.join(ROOT, "baseline", "FROZEN.json")

VARIANTS = [
    {"name": "dtd_aewma_raw", "label": "aewma_raw", "method": "aewma", "sigma_mode": "raw", "static_mode": "mean"},
    {"name": "dtd_aewma_norm", "label": "aewma_norm", "method": "aewma", "sigma_mode": "normalized", "static_mode": "mean"},
    {"name": "dtd_static_mean", "label": "static", "method": "static", "sigma_mode": "raw", "static_mode": "mean"},
]


def load_frozen():
    with open(FROZEN_PATH) as handle:
        return json.load(handle)


def nan_free_mean(values):
    total = 0.0
    count = 0
    for value in values:
        if not math.isnan(value):
            total = total + float(value)
            count = count + 1
    if count == 0:
        return None
    return total / count


def fingerprint(result):
    summary = {}
    summary["trust_sum"] = float(np.sum(result["trust"]))
    summary["trust_min"] = float(np.min(result["trust"]))
    summary["flag_count"] = int(np.sum(result["flagged"]))
    summary["stake_sum_end"] = float(np.sum(result["stake"][-1]))
    summary["alpha_sum"] = float(np.sum(result["alpha"]))
    summary["sigma_sum"] = float(np.sum(result["sigma"]))
    summary["mis_size_sum"] = int(np.sum(result["mis_size"]))
    summary["consensus_mean"] = nan_free_mean(result["consensus"])
    return summary


def synthetic_check_runs():
    params = calibrate(default_params())
    checks = {}
    for method in ["aewma", "static"]:
        result = run_simulation(params, method, 42, {}, True)
        summary = fingerprint(result)
        ttds = []
        for node in result["attackers"]:
            ttds.append(time_to_detection(result["trust"], node, params["T_switch"], params["tau"]))
        summary["ttds"] = ttds
        checks["phase1_seed42_" + method] = summary
    return checks


def iot_check_runs():
    dataset = load_dataset("temperature", "A")
    calibration = calibrate_real(dataset)
    checks = {}
    for variant in VARIANTS:
        params = iot_params(calibration, dataset, variant["sigma_mode"])
        result = run_engine(dataset["reports"], dataset["available"], params, variant["method"])
        checks["phase4_i0_temperature_" + variant["label"]] = fingerprint(result)
    config = iot_experiments.make_config("i1", "temperature", "bias", 20.0, 3, {"label": "bias_20s"})
    spec = iot_experiments.attack_spec(config, calibration["s"])
    for seed in range(3):
        setup = iot_experiments.attack_setup(seed, dataset, 3)
        attacked = attacks.apply_attack(dataset["reports"], dataset["available"], setup["attackers"], setup["start"], spec)
        for variant in VARIANTS:
            params = iot_params(calibration, dataset, variant["sigma_mode"])
            result = run_engine(attacked, dataset["available"], params, variant["method"])
            summary = fingerprint(result)
            summary["attackers"] = setup["attackers"]
            summary["start"] = setup["start"]
            first_flags = []
            for node in setup["attackers"]:
                first = iot_experiments.first_flag(result, node, setup["start"])
                if first is None:
                    first_flags.append(-1)
                else:
                    first_flags.append(first)
            summary["first_flag_rounds"] = first_flags
            checks["phase4_i1_bias20s_seed" + str(seed) + "_" + variant["label"]] = summary
    return checks


def all_check_runs():
    checks = synthetic_check_runs()
    iot_checks = iot_check_runs()
    for name in iot_checks:
        checks[name] = iot_checks[name]
    return checks
