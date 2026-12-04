import json
import os
import platform
import subprocess
import sys

import matplotlib
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from baseline.frozen import ROOT
from baseline.frozen_v2 import FROZEN_V2_PATH, VARIANT_NAMES, all_check_runs
from baseline.make_frozen import DECISIONS, window_record
from benchmark.methods.dtd_methods import VARIANTS as METHOD_VARIANTS
from dtd.calibration import calibrate
from dtd.config import ENGINE, PROFILE_ASSUMPTIONS, PROFILES, profile_params
from dtd.mis import EXACT_BUDGET

DECISIONS_V2 = {
    "P6-1": "spec_profile selects one interpretation; historical_v1 = baseline-v1, paper_literal = equations as written, paper_prose_gamma = paper_literal with gamma on the std",
    "P6-2": "Definition 2: exact maximum independent set (branch and bound, clique-cover bound), ties to the lexicographically smallest node list; greedy kept as an approximation for historical_v1",
    "P6-3": "Eq. 1 literal: average over C_t with denominator |C_t| and w_ii = 0; empty C_t leaves trust undefined (held, never flagged)",
    "P6-4": "Eq. 2 literal: raw cumulative sums for both the conflict graph and trust (track A); time-averaged sums kept as track B, labelled not literal",
    "P6-5": "Eq. 5 literal: gamma multiplies the variance in paper_literal; the std reading is the paper_prose_gamma profile",
    "P6-6": "metrics: detection recorded with censoring (never-detected is not a delay); D12c primary; FPR denominators use present node-rounds; per-node recovery against the node's own pre-event trust",
    "P6-7": "verdicts: numeric level, direction (paired by seed) and trend are separate; differing FPR estimands are 'not directly comparable'",
    "P6-8": "baseline-v2 is a new versioned baseline; baseline-v1 and FROZEN.json are not modified",
}


def git_commit():
    try:
        output = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True)
        return output.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def synthetic_calibration(profile):
    params = calibrate(profile_params(profile))
    values = {}
    for key in ["mu", "K", "theta", "lambda_penalty", "sigma_calm"]:
        values[key] = params[key]
    return values


def main():
    frozen = {}
    frozen["name"] = "baseline-v2"
    frozen["description"] = "Dynamic Trust Decay with the paper_literal profile: exact MIS, literal Eq. 1 and Eq. 2; baseline-v1 is unchanged and remains citable"
    variants = []
    for name in VARIANT_NAMES:
        entry = dict(METHOD_VARIANTS[name])
        entry["name"] = name
        variants.append(entry)
    frozen["variants"] = variants
    profiles = {}
    for name in PROFILES:
        profiles[name] = {"description": PROFILES[name]["description"], "params": profile_params(name)}
    frozen["profiles"] = profiles
    frozen["assumptions_not_from_paper"] = PROFILE_ASSUMPTIONS
    frozen["decisions_v1"] = DECISIONS
    frozen["decisions_v2"] = DECISIONS_V2
    frozen["exact_mis_budget_calls"] = EXACT_BUDGET["calls"]
    frozen["synthetic_calibration"] = {"paper_literal": synthetic_calibration("paper_literal"), "paper_prose_gamma": synthetic_calibration("paper_prose_gamma")}
    frozen["windows"] = {"A": window_record("A"), "B": window_record("B")}
    frozen["environment"] = {
        "engine_fast": ENGINE["fast"],
        "python": platform.python_version(),
        "numpy": np.__version__,
        "matplotlib": matplotlib.__version__,
        "pytest": pytest.__version__,
        "git_commit_when_written": git_commit(),
    }
    frozen["regression_checks"] = all_check_runs()
    with open(FROZEN_V2_PATH, "w") as handle:
        json.dump(frozen, handle, indent=2)
        handle.write("\n")
    print("wrote", FROZEN_V2_PATH, "with", len(frozen["regression_checks"]), "regression checks")


if __name__ == "__main__":
    main()
