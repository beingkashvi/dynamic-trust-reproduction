import hashlib
import json
import os
import platform
import sys

import matplotlib
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from baseline.frozen import FROZEN_PATH, ROOT, VARIANTS, all_check_runs
from dtd.calibration import calibrate
from dtd.config import ENGINE, default_params
from iot.calibrate_real import PREPARED_DIR, calibrate_real, load_dataset, window_suffix
from iot.prepare_data import RAW_DIR, sha256_of

DECISIONS = {
    "D1": "one shared K = mu / (-ln trust_target), mu = mean honest AEWMA weight in a calm (training) window",
    "D2": "static baseline uses time-averaged weights (mean mode)",
    "D3": "greedy minimum-degree MIS, ties to lowest id",
    "D4": "theta = 3 mu, fixed",
    "D5": "trust average over C_t without self; fallback all other nodes",
    "D6": "sigma raw by default; normalized = sigma / sigma_calm",
    "D7": "volatility gamma scales the honest std (synthetic only)",
    "D8": "synthetic delta 3.0, sigma_noise 0.02, ground truth 2000 + N(0, 5)",
    "D9": "TtD = first flagged round - start + 1; never = T - start + 1",
    "D10": "lambda = 1 / K",
    "D11": "slashed nodes keep reporting (remove_slashed False)",
    "D12": "FPR definitions a/b/c; IoT headline D12c",
    "D13": "synthetic ground truth for Phases 1-3",
    "D14": "homogeneous synthetic noise",
    "D15": "explicit per-run seeds, numpy Generator",
    "P1-1": "initial weights 0",
    "P1-3": "synthetic draw order: noise scales, then per round y_t then N normals",
    "P1-5": "calibration computes alpha from raw sigma",
    "P1-6": "stake slashed every flagged round",
    "P1-7": "remove_slashed: excluded from sigma, MIS, consensus from next round; trust still computed",
    "P3-3": "empty network: sigma 0, empty C_t, consensus NaN",
    "P4-1": "missing data: carry forward 3 rounds, then absent (frozen weights, trust, stake; never flagged)",
    "P4-2": "real-data calibration on training days 1-2; sigma_calm = median sigma_t; s = mu",
    "P4-3": "reference r_t = median of clean reported readings",
    "P4-4": "static mean over co-present rounds",
    "P4-5": "run_simulation draws reports then calls run_engine",
    "P4-6": "fast engine (bit-identical to the loop reference)",
    "P4-7": "humidity cleaning [0, 100] %, same window and sensors as temperature",
    "P4-8": "5-minute clock-aligned rounds; window tie-breaks",
    "P4-10": "IoT metric windows and denominators",
    "P4-11": "seed rule: attackers then start in evaluation days 2-4",
    "P5-3": "Window B: same rule at 80% presence, starting at least 1 day after Window A",
}


def array_hashes(path):
    data = np.load(path)
    hashes = {}
    for key in sorted(data.files):
        hashes[key] = hashlib.sha256(np.ascontiguousarray(data[key]).tobytes()).hexdigest()
    return hashes


def window_record(window):
    record = {"variables": {}}
    for name in ["temperature", "humidity"]:
        dataset = load_dataset(name, window)
        calibration = calibrate_real(dataset)
        path = os.path.join(PREPARED_DIR, name + window_suffix(window) + ".npz")
        sensors = []
        for sensor in dataset["sensor_ids"]:
            sensors.append(int(sensor))
        record["start"] = str(dataset["timestamps"][0])
        record["end_last_round"] = str(dataset["timestamps"][-1])
        record["sensors"] = sensors
        record["rounds"] = int(dataset["reports"].shape[0])
        record["training_rounds"] = dataset["training_rounds"]
        entry = {}
        entry["file"] = os.path.relpath(path, ROOT)
        entry["file_sha256"] = sha256_of(path)
        entry["array_sha256"] = array_hashes(path)
        entry["missing_share_percent"] = 100.0 * (1.0 - float(np.mean(dataset["available"])))
        entry["calibration"] = {}
        for key in ["mu", "K", "theta", "lambda_penalty", "sigma_calm", "s"]:
            entry["calibration"][key] = calibration[key]
        record["variables"][name] = entry
    return record


def synthetic_calibration():
    params = calibrate(default_params())
    values = {}
    for key in ["mu", "K", "theta", "lambda_penalty", "sigma_calm"]:
        values[key] = params[key]
    return values


def main():
    frozen = {}
    frozen["name"] = "baseline-v1"
    frozen["description"] = "Dynamic Trust Decay (Ababneh et al., 2026) reimplemented from the equations; three frozen variants"
    frozen["variants"] = VARIANTS
    frozen["default_params"] = default_params()
    frozen["decisions"] = DECISIONS
    frozen["synthetic_calibration"] = synthetic_calibration()
    frozen["windows"] = {"A": window_record("A"), "B": window_record("B")}
    raw = {}
    for name in ["data.txt.gz", "mote_locs.txt"]:
        path = os.path.join(RAW_DIR, name)
        if os.path.exists(path):
            raw[name] = sha256_of(path)
    frozen["raw_data_sha256"] = raw
    frozen["environment"] = {
        "engine_fast": ENGINE["fast"],
        "python": platform.python_version(),
        "numpy": np.__version__,
        "matplotlib": matplotlib.__version__,
        "pytest": pytest.__version__,
    }
    frozen["regression_checks"] = all_check_runs()
    with open(FROZEN_PATH, "w") as handle:
        json.dump(frozen, handle, indent=2)
        handle.write("\n")
    print("wrote", FROZEN_PATH, "with", len(frozen["regression_checks"]), "regression checks")


if __name__ == "__main__":
    main()
