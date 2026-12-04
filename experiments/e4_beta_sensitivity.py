import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dtd.simulation import make_volatility_schedule, run_simulation
from experiments import common

RUNS = 50
GAMMAS = [1, 2, 3, 4, 5]


def beta_values():
    values = []
    for k in range(1, 21):
        values.append(k / 10)
    return values


def run_one(job, base):
    config = job["config"]
    params = common.params_with(base, {"beta": config["beta"]})
    start = params["T_switch"]
    end = params["T"] - 1
    attack_on = config["sweep"] == "detection"
    schedule = make_volatility_schedule(params["T"], start, end, config["gamma"])
    result = run_simulation(params, job["method"], job["seed"], schedule, attack_on)
    metrics = {}
    metrics["fpr_ever"] = common.honest_fpr_ever(result, params, start, end)
    metrics["fpr_end"] = common.honest_fpr_end(result, params, end)
    metrics["alpha_mean"] = common.mean_over(result["alpha"], start, end)
    metrics["mis_mean"] = common.mean_over(result["mis_size"], start, end)
    if attack_on:
        ttd = common.ttd_stats(result, params)
        metrics["ttd_mean"] = ttd["mean"]
        metrics["ttd_max"] = ttd["max"]
        metrics["ttd_bound"] = common.theorem2_bound(result, params, job["method"])
    extra = common.window_metrics(result, params, start, end)
    for name in extra:
        metrics[name] = extra[name]
    output = {}
    output["metrics"] = metrics
    output["curve"] = None
    return output


def detection_configs():
    configs = []
    for beta in beta_values():
        configs.append({"sweep": "detection", "beta": beta, "gamma": 1})
    return configs


def run(overrides, label, runs, output_dir, base_params=None):
    base = common.base_or_default(base_params, "E4 detection sweep")
    params = common.params_with(base, overrides)
    jobs = common.make_jobs(detection_configs(), ["aewma"], runs)
    return common.run_labelled("e4", jobs, params, run_one, label, output_dir)


def main():
    base = common.calibrated_params("E4 beta sensitivity")
    configs = []
    for beta in beta_values():
        for gamma in GAMMAS:
            configs.append({"sweep": "fpr", "beta": beta, "gamma": gamma})
    for config in detection_configs():
        configs.append(config)
    jobs = common.make_jobs(configs, ["aewma"], RUNS)
    return common.run_jobs("e4", jobs, base, run_one)


if __name__ == "__main__":
    main()
