import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from baseline.frozen import ROOT, fingerprint
from benchmark.methods.dtd_methods import V2_KEYS
from benchmark.methods.dtd_methods import VARIANTS as METHOD_VARIANTS
from dtd.calibration import calibrate
from dtd.config import profile_params
from dtd.metrics import detection_record
from dtd.simulation import run_engine, run_simulation
from iot import attacks
from iot import experiments as iot_experiments
from iot.calibrate_real import calibrate_real, iot_params, load_dataset

FROZEN_V2_PATH = os.path.join(ROOT, "baseline", "FROZEN_V2.json")
VARIANT_NAMES = ["dtd_v2_aewma_raw", "dtd_v2_aewma_norm", "dtd_v2_static_mean", "dtd_v2_static_raw"]
SYNTHETIC_METHODS = [["aewma", "aewma", None], ["static_raw", "static", "raw"], ["static_mean", "static", "mean"]]


def load_frozen_v2():
    with open(FROZEN_V2_PATH) as handle:
        return json.load(handle)


def variant_params(calibration, dataset, name):
    variant = METHOD_VARIANTS[name]
    params = iot_params(calibration, dataset, variant["sigma_mode"])
    for key in V2_KEYS:
        if key in variant:
            params[key] = variant[key]
    return params


def with_detection(summary, result, start, end):
    delays = []
    for node in result["attackers"]:
        record = detection_record(result["flagged"], node, start, end)
        if record["detected"]:
            delays.append(record["delay"])
        else:
            delays.append(-record["censor_time"])
    summary["delays_negative_if_censored"] = delays
    summary["mis_certified_all"] = bool(result["mis_certified"].all())
    return summary


def synthetic_check_runs():
    checks = {}
    for profile in ["paper_literal", "paper_prose_gamma"]:
        params = calibrate(profile_params(profile))
        for entry in SYNTHETIC_METHODS:
            adjusted = dict(params)
            if entry[2] is not None:
                adjusted["static_mode"] = entry[2]
            result = run_simulation(adjusted, entry[1], 42, {}, True)
            summary = with_detection(fingerprint(result), result, params["T_switch"], params["T"] - 1)
            checks[profile + "_seed42_" + entry[0]] = summary
    return checks


def iot_check_runs():
    dataset = load_dataset("temperature", "A")
    calibration = calibrate_real(dataset)
    checks = {}
    for name in VARIANT_NAMES:
        params = variant_params(calibration, dataset, name)
        result = run_engine(dataset["reports"], dataset["available"], params, METHOD_VARIANTS[name]["method"])
        summary = fingerprint(result)
        summary["mis_certified_all"] = bool(result["mis_certified"].all())
        checks["i0_temperature_" + name] = summary
    config = iot_experiments.make_config("i1", "temperature", "bias", 20.0, 3, {"label": "bias_20s"})
    spec = iot_experiments.attack_spec(config, calibration["s"])
    for seed in range(3):
        setup = iot_experiments.attack_setup(seed, dataset, 3)
        attacked = attacks.apply_attack(dataset["reports"], dataset["available"], setup["attackers"], setup["start"], spec)
        for name in ["dtd_v2_aewma_raw", "dtd_v2_static_mean"]:
            params = variant_params(calibration, dataset, name)
            result = run_engine(attacked, dataset["available"], params, METHOD_VARIANTS[name]["method"])
            summary = fingerprint(result)
            first_flags = []
            for node in setup["attackers"]:
                first = iot_experiments.first_flag(result, node, setup["start"])
                if first is None:
                    first_flags.append(-1)
                else:
                    first_flags.append(first)
            summary["first_flag_rounds"] = first_flags
            checks["i1_bias20s_seed" + str(seed) + "_" + name] = summary
    return checks


def all_check_runs():
    checks = synthetic_check_runs()
    iot_checks = iot_check_runs()
    for name in iot_checks:
        checks[name] = iot_checks[name]
    return checks
