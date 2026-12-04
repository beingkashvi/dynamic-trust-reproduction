import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dtd.simulation import run_simulation
from experiments import common

RUNS = 100
ATTACKER_COUNTS = [3, 5, 7]


def run_one(job, base):
    params = common.params_with(base, {"n_attackers": job["config"]["n_attackers"]})
    start = params["T_switch"]
    end = params["T"] - 1
    result = run_simulation(params, job["method"], job["seed"], {}, True)
    ttd = common.ttd_stats(result, params)
    metrics = {}
    metrics["ttd_mean"] = ttd["mean"]
    metrics["ttd_max"] = ttd["max"]
    metrics["sigma_100"] = result["sigma"][start]
    metrics["alpha_100"] = result["alpha"][start]
    metrics["mis_mean_attack"] = common.mean_over(result["mis_size"], start, end)
    metrics["mis_attacker_rounds"] = common.mis_attacker_rounds(result, start, end)
    metrics["fpr_attack"] = common.honest_fpr_ever(result, params, start, end)
    metrics["consensus_error_attack"] = common.consensus_error_mean(result, start, end)
    extra = common.window_metrics(result, params, start, end)
    for name in extra:
        metrics[name] = extra[name]
    metrics["ttd_bound"] = common.theorem2_bound(result, params, job["method"])
    output = {}
    output["metrics"] = metrics
    output["curve"] = None
    return output


def attacker_configs():
    configs = []
    for count in ATTACKER_COUNTS:
        configs.append({"n_attackers": count})
    return configs


def run(overrides, label, runs, output_dir, base_params=None):
    base = common.base_or_default(base_params, "E6 coordinated attack")
    params = common.params_with(base, overrides)
    jobs = common.make_jobs(attacker_configs(), common.METHODS, runs)
    return common.run_labelled("e6", jobs, params, run_one, label, output_dir)


def main():
    base = common.calibrated_params("E6 coordinated attack")
    jobs = common.make_jobs(attacker_configs(), common.METHODS, RUNS)
    return common.run_jobs("e6", jobs, base, run_one)


if __name__ == "__main__":
    main()
