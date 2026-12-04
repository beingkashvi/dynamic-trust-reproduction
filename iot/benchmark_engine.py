import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dtd.calibration import calibrate
from dtd.config import ENGINE, default_params
from dtd.simulation import run_simulation

SIZES = [{"N": 20, "attackers": 3}, {"N": 50, "attackers": 8}, {"N": 100, "attackers": 15}]
SEEDS = 3


def time_per_run(params, method):
    total = 0.0
    for seed in range(SEEDS):
        start = time.perf_counter()
        run_simulation(params, method, seed, {}, True)
        total = total + time.perf_counter() - start
    return total / SEEDS


def main():
    base = calibrate(default_params())
    for size in SIZES:
        params = dict(base)
        params["N"] = size["N"]
        params["n_attackers"] = size["attackers"]
        for method in ["aewma", "static"]:
            ENGINE["fast"] = False
            reference = time_per_run(params, method)
            ENGINE["fast"] = True
            fast = time_per_run(params, method)
            print("N", size["N"], method, "reference s/run", round(reference, 3), "fast s/run", round(fast, 3), "speed-up", round(reference / fast, 1))


if __name__ == "__main__":
    main()
