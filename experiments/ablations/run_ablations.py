import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dtd.calibration import calibrate
from dtd.config import default_params
from experiments import common
from experiments import e1_whitewashing
from experiments import e2_fpr_volatility
from experiments import e3_flash_crash
from experiments import e4_beta_sensitivity
from experiments import e6_coordinated
from experiments.ablations import configs

PHASE3_DIR = os.path.join(common.ROOT, "results", "phase3")
RAW_DIR = os.path.join(PHASE3_DIR, "raw")
SUMMARY_DIR = os.path.join(PHASE3_DIR, "summary")
FIGURES_DIR = os.path.join(PHASE3_DIR, "figures")

MODULES = {
    "e1": e1_whitewashing,
    "e2": e2_fpr_volatility,
    "e3": e3_flash_crash,
    "e4d": e4_beta_sensitivity,
    "e6": e6_coordinated,
}


def params_for(entry, default_calibrated):
    if entry["recalibrate"]:
        base = calibrate(common.params_with(default_params(), entry["overrides"]))
    else:
        base = default_calibrated
    params = common.params_with(base, entry["overrides"])
    params["theta"] = params["theta_multiplier"] * params["mu"]
    return params


def describe_params(entry, params):
    print("")
    print("==", entry["ablation"], "/", entry["config"], "==", entry["description"])
    if params["K_by_method"] is None:
        print("   K:", round(params["K"], 4), " theta:", round(params["theta"], 4), " mu:", round(params["mu"], 5))
    else:
        print("   K by method:", params["K_by_method"], " theta:", round(params["theta"], 4), " mu:", round(params["mu"], 5))


def run_entry(entry, default_calibrated):
    params = params_for(entry, default_calibrated)
    describe_params(entry, params)
    label = {"ablation": entry["ablation"], "config": entry["config"]}
    elapsed = 0.0
    for experiment in entry["experiments"]:
        runs = configs.RUNS
        if experiment == "e3":
            runs = configs.RUNS_E3
        elapsed = elapsed + MODULES[experiment].run({}, label, runs, RAW_DIR, params)
    return elapsed


def main(selected):
    os.makedirs(RAW_DIR, exist_ok=True)
    start = time.time()
    default_calibrated = calibrate(default_params())
    for entry in configs.ablation_list():
        if len(selected) == 0 or entry["ablation"] in selected:
            run_entry(entry, default_calibrated)
    print("")
    print("run_ablations total time (s):", round(time.time() - start, 1))


if __name__ == "__main__":
    chosen = []
    for argument in sys.argv[1:]:
        chosen.append(argument)
    main(chosen)
