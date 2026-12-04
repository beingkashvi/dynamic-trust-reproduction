import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dtd.metrics import fpr_rate, recovery_rounds
from dtd.simulation import make_volatility_schedule, run_simulation
from experiments import common

RUNS = 30
T_FLASH = 120
CRASH_START = 75
CRASH_END = 85
CRASH_GAMMA = 50.0
PRE_START = 65
RECOVERY_TOLERANCE = 0.01


def flash_params(base):
    changes = {}
    changes["n_attackers"] = 0
    changes["T"] = T_FLASH
    return common.params_with(base, changes)


def run_one(job, base):
    params = flash_params(base)
    last = params["T"] - 1
    schedule = make_volatility_schedule(params["T"], CRASH_START, CRASH_END, CRASH_GAMMA)
    result = run_simulation(params, job["method"], job["seed"], schedule, False)
    curve = common.honest_mean_curve(result)
    recovery = recovery_rounds(curve, CRASH_START, CRASH_END, RECOVERY_TOLERANCE)
    metrics = {}
    metrics["pre_trust"] = common.mean_over(curve, PRE_START, CRASH_START - 1)
    metrics["min_trust_crash"] = common.min_over(curve, CRASH_START, CRASH_END)
    metrics["trust_119"] = curve[last]
    metrics["recovery_rounds"] = recovery
    metrics["recovered"] = recovery is not None
    metrics["fpr_crash"] = common.honest_fpr_ever(result, params, CRASH_START, CRASH_END)
    metrics["fpr_post"] = common.honest_fpr_ever(result, params, CRASH_END + 1, last)
    metrics["mis_mean_crash"] = common.mean_over(result["mis_size"], CRASH_START, CRASH_END)
    metrics["mis_mean_post"] = common.mean_over(result["mis_size"], CRASH_END + 1, last)
    metrics["mis_single_rounds_post"] = common.count_rounds_with_value(result["mis_size"], CRASH_END + 1, last, 1)
    metrics["consensus_error_pre"] = common.consensus_error_mean(result, PRE_START, CRASH_START - 1)
    metrics["consensus_error_crash"] = common.consensus_error_mean(result, CRASH_START, CRASH_END)
    metrics["consensus_error_post"] = common.consensus_error_mean(result, CRASH_END + 1, last)
    extra = common.window_metrics(result, params, CRASH_START, last)
    for name in extra:
        metrics[name] = extra[name]
    metrics["fpr_d12c_crash"] = fpr_rate(result["trust"], result["honest"], params["tau"], CRASH_START, CRASH_END)
    metrics["fpr_d12c_post"] = fpr_rate(result["trust"], result["honest"], params["tau"], CRASH_END + 1, last)
    output = {}
    output["metrics"] = metrics
    output["curve"] = curve
    return output


def run(overrides, label, runs, output_dir, base_params=None):
    base = common.base_or_default(base_params, "E3 flash crash")
    params = common.params_with(base, overrides)
    jobs = common.make_jobs([{}], common.METHODS, runs)
    return common.run_labelled("e3", jobs, params, run_one, label, output_dir)


def main():
    base = common.calibrated_params("E3 flash crash")
    jobs = common.make_jobs([{}], common.METHODS, RUNS)
    return common.run_jobs("e3", jobs, base, run_one)


if __name__ == "__main__":
    main()
