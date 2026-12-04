import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dtd.simulation import run_simulation
from experiments import common

RUNS = 100
TRACKED_ATTACKER = 17


def run_one(job, params):
    result = run_simulation(params, job["method"], job["seed"], {}, True)
    start = params["T_switch"]
    end = params["T"] - 1
    ttd = common.ttd_stats(result, params)
    trust = result["trust"]
    metrics = {}
    metrics["ttd_mean"] = ttd["mean"]
    metrics["ttd_max"] = ttd["max"]
    metrics["fpr_attack"] = common.honest_fpr_ever(result, params, start, end)
    metrics["mis_size_99"] = result["mis_size"][start - 1]
    metrics["mis_mean_attack"] = common.mean_over(result["mis_size"], start, end)
    metrics["mis_attacker_rounds"] = common.mis_attacker_rounds(result, start, end)
    metrics["consensus_error_attack"] = common.consensus_error_mean(result, start, end)
    for t in [99, 100, 101, 105, 110]:
        metrics["a17_trust_" + str(t)] = trust[t, TRACKED_ATTACKER]
    extra = common.window_metrics(result, params, start, end)
    for name in extra:
        metrics[name] = extra[name]
    metrics["ttd_bound"] = common.theorem2_bound(result, params, job["method"])
    output = {}
    output["metrics"] = metrics
    output["curve"] = trust[:, TRACKED_ATTACKER]
    return output


def run(overrides, label, runs, output_dir, base_params=None):
    base = common.base_or_default(base_params, "E1 whitewashing")
    params = common.params_with(base, overrides)
    jobs = common.make_jobs([{}], common.METHODS, runs)
    return common.run_labelled("e1", jobs, params, run_one, label, output_dir)


def main():
    base = common.calibrated_params("E1 whitewashing")
    jobs = common.make_jobs([{}], common.METHODS, RUNS)
    return common.run_jobs("e1", jobs, base, run_one)


if __name__ == "__main__":
    main()
