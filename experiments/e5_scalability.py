import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dtd.simulation import make_volatility_schedule, run_simulation
from experiments import common

RUNS = 50
ATTACKERS_BY_N = {10: 2, 20: 3, 50: 8, 100: 15}
VOLATILE_GAMMA = 5


def run_one(job, base):
    config = job["config"]
    params = common.params_with(base, {"N": config["N"], "n_attackers": config["n_attackers"]})
    start = params["T_switch"]
    end = params["T"] - 1
    metrics = {}

    clock = time.time()
    attack = run_simulation(params, job["method"], job["seed"], {}, True)
    metrics["seconds_attack_run"] = time.time() - clock
    ttd = common.ttd_stats(attack, params)
    metrics["ttd_mean"] = ttd["mean"]
    metrics["ttd_max"] = ttd["max"]
    metrics["fpr_attack"] = common.honest_fpr_ever(attack, params, start, end)
    metrics["mis_attacker_rounds"] = common.mis_attacker_rounds(attack, start, end)

    schedule = make_volatility_schedule(params["T"], start, end, VOLATILE_GAMMA)
    clock = time.time()
    volatile = run_simulation(params, job["method"], job["seed"], schedule, False)
    metrics["seconds_5x_run"] = time.time() - clock
    metrics["fpr_ever_5x"] = common.honest_fpr_ever(volatile, params, start, end)
    metrics["fpr_end_5x"] = common.honest_fpr_end(volatile, params, end)
    metrics["mis_mean_5x"] = common.mean_over(volatile["mis_size"], start, end)

    output = {}
    output["metrics"] = metrics
    output["curve"] = None
    return output


def main():
    base = common.calibrated_params("E5 scalability")
    configs = []
    for n in [10, 20, 50, 100]:
        configs.append({"N": n, "n_attackers": ATTACKERS_BY_N[n]})
    jobs = common.make_jobs(configs, common.METHODS, RUNS)
    return common.run_jobs("e5", jobs, base, run_one)


if __name__ == "__main__":
    main()
