import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from experiments.v2 import common_v2 as v2
from experiments.v2 import paper_experiments as pe


def option(name, default):
    prefix = "--" + name + "="
    for argument in sys.argv[1:]:
        if argument.startswith(prefix):
            return argument[len(prefix):]
    return default


def main():
    profile = option("profile", "paper_literal")
    keys = option("experiments", "e1,e2,e3,e4,e5,e6").split(",")
    runs_override = option("runs", "")
    v2.V2_DIR = option("output", v2.V2_DIR)
    start = time.time()
    params = v2.calibrated_profile(profile)
    print("profile:", profile, "-", v2.profile_description(profile))
    print("config hash:", v2.params_hash(params))
    for key in keys:
        if runs_override == "":
            runs = pe.RUNS[key]
        else:
            runs = int(runs_override)
        pe.run_experiment(profile, key, params, runs)
    print("run_v2 total time (s):", round(time.time() - start, 1))


if __name__ == "__main__":
    main()
