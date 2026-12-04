import hashlib
import json
import os
import platform
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
import numpy as np
import pytest

from dtd.calibration import calibrate
from dtd.config import ENGINE, PROFILE_ASSUMPTIONS, PROFILES, profile_params
from experiments.v2 import common_v2 as v2
from experiments.v2 import paper_experiments as pe
from iot.calibrate_real import calibrate_real, load_dataset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST_PATH = os.path.join(ROOT, "results", "audit", "AUDIT_MANIFEST.json")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1 << 20)
            if len(block) == 0:
                break
            digest.update(block)
    return digest.hexdigest()


def git_value(arguments):
    try:
        output = subprocess.run(["git"] + arguments, cwd=ROOT, capture_output=True, text=True, check=True)
        return output.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def files_under(folder, suffixes):
    found = []
    for entry in os.walk(os.path.join(ROOT, folder)):
        entry[1].sort()
        for name in sorted(entry[2]):
            for suffix in suffixes:
                if name.endswith(suffix):
                    found.append(os.path.join(entry[0], name))
    return found


def hashes_of(paths):
    hashes = {}
    for path in paths:
        hashes[os.path.relpath(path, ROOT)] = sha256_file(path)
    return hashes


def calibrations():
    values = {}
    for name in PROFILES:
        params = calibrate(profile_params(name))
        values[name] = {"K": params["K"], "theta": params["theta"], "lambda_penalty": params["lambda_penalty"], "mu": params["mu"], "sigma_calm": params["sigma_calm"], "config_hash": v2.params_hash(params)}
    windows = {}
    for window in ["A", "B"]:
        for variable in ["temperature", "humidity"]:
            calibration = calibrate_real(load_dataset(variable, window))
            entry = {}
            for key in ["mu", "K", "theta", "lambda_penalty", "sigma_calm", "s"]:
                entry[key] = calibration[key]
            windows[window + "_" + variable] = entry
    return {"synthetic": values, "iot": windows}


def seed_lists():
    seeds = {}
    for key in pe.RUNS:
        seeds[key] = "0.." + str(pe.RUNS[key] - 1) + " (one seed per run; the same seeds for every method and configuration)"
    seeds["calibration"] = profile_params("paper_literal")["calibration_seed"]
    seeds["sensitivity"] = "0..49 (E1, E2), 0..29 (E3)"
    seeds["theory"] = "see theory/run_theory.py (0..99 for per-attacker checks, 0..29 for recovery, 0..49 for Theorem 1)"
    seeds["benchmark"] = "R = 30 per scenario; P4-11 seed rule"
    return seeds


def main():
    manifest = {}
    manifest["git_commit"] = git_value(["rev-parse", "HEAD"])
    manifest["git_tags"] = git_value(["tag", "--points-at", "HEAD"])
    manifest["git_dirty_files"] = git_value(["status", "--short"])
    manifest["environment"] = {"python": platform.python_version(), "platform": platform.platform(), "numpy": np.__version__, "matplotlib": matplotlib.__version__, "pytest": pytest.__version__, "engine_fast": ENGINE["fast"]}
    manifest["paper_source"] = "Research Square preprint v1, DOI 10.21203/rs.3.rs-9152119/v1 (the only source used for numeric targets)"
    manifest["profiles"] = {}
    for name in PROFILES:
        manifest["profiles"][name] = {"description": PROFILES[name]["description"], "overrides": PROFILES[name]["overrides"]}
    manifest["assumptions_not_from_paper"] = PROFILE_ASSUMPTIONS
    manifest["calibrations"] = calibrations()
    manifest["seeds"] = seed_lists()
    manifest["input_hashes"] = hashes_of(files_under(os.path.join("data", "prepared"), [".npz"]))
    raw = files_under(os.path.join("data", "raw"), [".gz", ".txt"])
    manifest["raw_input_hashes"] = hashes_of(raw)
    manifest["result_csv_hashes"] = hashes_of(files_under("results", [".csv"]))
    manifest["frozen_records"] = hashes_of([os.path.join(ROOT, "baseline", "FROZEN.json"), os.path.join(ROOT, "baseline", "FROZEN_V2.json")])
    os.makedirs(os.path.dirname(MANIFEST_PATH), exist_ok=True)
    with open(MANIFEST_PATH, "w") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")
    print("wrote", MANIFEST_PATH, ":", len(manifest["result_csv_hashes"]), "result CSVs hashed")


if __name__ == "__main__":
    main()
