import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dtd.simulation import make_volatility_schedule, run_simulation
from experiments import common

RUNS = 100
GAMMAS = [1, 2, 3, 4, 5]


def run_one(job, params):
    start = params["T_switch"]
    end = params["T"] - 1
    schedule = make_volatility_schedule(params["T"], start, end, job["config"]["gamma"])
    result = run_simulation(params, job["method"], job["seed"], schedule, False)
    curve = common.honest_mean_curve(result)
    metrics = {}
    metrics["fpr_ever"] = common.honest_fpr_ever(result, params, start, end)
    metrics["fpr_end"] = common.honest_fpr_end(result, params, end)
    metrics["honest_trust_139"] = curve[end]
    metrics["mis_mean"] = common.mean_over(result["mis_size"], start, end)
    metrics["mis_min"] = common.min_over(result["mis_size"], start, end)
    metrics["alpha_mean"] = common.mean_over(result["alpha"], start, end)
    metrics["consensus_error"] = common.consensus_error_mean(result, start, end)
    extra = common.window_metrics(result, params, start, end)
    for name in extra:
        metrics[name] = extra[name]
    output = {}
    output["metrics"] = metrics
    output["curve"] = None
    return output


def gamma_configs():
    configs = []
    for gamma in GAMMAS:
        configs.append({"gamma": gamma})
    return configs


def run(overrides, label, runs, output_dir, base_params=None):
    base = common.base_or_default(base_params, "E2 FPR vs volatility")
    params = common.params_with(base, overrides)
    jobs = common.make_jobs(gamma_configs(), common.METHODS, runs)
    return common.run_labelled("e2", jobs, params, run_one, label, output_dir)


def main():
    base = common.calibrated_params("E2 FPR vs volatility")
    jobs = common.make_jobs(gamma_configs(), common.METHODS, RUNS)
    return common.run_jobs("e2", jobs, base, run_one)


if __name__ == "__main__":
    main()
