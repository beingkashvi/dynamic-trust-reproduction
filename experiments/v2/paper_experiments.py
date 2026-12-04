import numpy as np

from dtd.metrics import node_recovery, recovery_rounds
from dtd.simulation import make_volatility_schedule
from experiments import common
from experiments.v2 import common_v2 as v2

TRACKED_ATTACKER = 17
CRASH_START = 75
CRASH_END = 85
CRASH_GAMMA = 50.0
T_FLASH = 120
PRE_START = 65
EPSILON = 0.01
THEOREM4_BOUND = 3
GAMMAS = [1, 2, 3, 4, 5]
ATTACKER_COUNTS = [3, 5, 7]
SCALE_GRID = [[10, 2], [20, 3], [40, 6], [50, 8], [60, 9], [100, 15]]

RUNS = {"e1": 100, "e2": 100, "e3": 30, "e4": 50, "e5": 50, "e6": 100}

DETECTION_COLUMNS = ["attackers", "detected", "censored", "at_risk_rounds", "detect_rate", "detect_delay_mean", "ttd_v1_convention", "delays"]


def beta_values():
    values = []
    for k in range(1, 21):
        values.append(k / 10)
    return values


def columns_with(first, second):
    columns = []
    for column in first:
        columns.append(column)
    for column in second:
        columns.append(column)
    return columns


def run_e1(job, params):
    start = params["T_switch"]
    end = params["T"] - 1
    result = v2.simulate(params, job["method"], job["seed"], {}, True)
    metrics = v2.detection_fields(result, params, start, end)
    v2.merge(metrics, v2.fpr_fields(result, start, end, ""))
    metrics["fpr_d12c_pre"] = v2.fpr_fields(result, 0, start - 1, "")["fpr_d12c"]
    metrics["stake_lost_honest"] = v2.stake_lost_honest(result, params, end)
    metrics["mis_mean"] = common.mean_over(result["mis_size"], start, end)
    metrics["mis_attacker_rounds"] = common.mis_attacker_rounds(result, start, end)
    metrics["consensus_error"] = common.consensus_error_mean(result, start, end)
    metrics["honest_trust_99"] = float(np.mean(result["trust"][start - 1, result["honest"]]))
    for t in [99, 100, 101, 105, 110]:
        metrics["a17_trust_" + str(t)] = result["trust"][t, TRACKED_ATTACKER]
    metrics["mis_uncertified"] = v2.uncertified_rounds(result)
    metrics["seconds"] = result["seconds"]
    output = {"metrics": metrics, "curve": result["trust"][:, TRACKED_ATTACKER]}
    if job["seed"] == 0:
        output["trace"] = trace_of(result)
    return output


E1_METRICS = columns_with(DETECTION_COLUMNS, [
    "fpr_d12a", "fpr_d12b", "fpr_d12c", "fpr_d12c_pre", "stake_lost_honest", "mis_mean", "mis_attacker_rounds",
    "consensus_error", "honest_trust_99", "a17_trust_99", "a17_trust_100", "a17_trust_101", "a17_trust_105", "a17_trust_110",
    "mis_uncertified", "seconds",
])


def trace_of(result):
    trace = {}
    trace["trust"] = result["trust"]
    trace["flagged"] = result["flagged"]
    trace["stake"] = result["stake"]
    trace["alpha"] = result["alpha"]
    trace["sigma_raw"] = result["sigma"]
    trace["sigma_effective"] = result["sigma_effective"]
    trace["mis_size"] = result["mis_size"]
    trace["consensus"] = result["consensus"]
    trace["ground_truth"] = result["ground_truth"]
    trace["reports"] = result["reports"]
    return trace


def run_e2(job, params):
    start = params["T_switch"]
    end = params["T"] - 1
    schedule = make_volatility_schedule(params["T"], start, end, job["config"]["gamma"])
    result = v2.simulate(params, job["method"], job["seed"], schedule, False)
    curve = common.honest_mean_curve(result)
    metrics = v2.fpr_fields(result, start, end, "")
    metrics["honest_trust_end"] = curve[end]
    metrics["mis_mean"] = common.mean_over(result["mis_size"], start, end)
    metrics["mis_min"] = common.min_over(result["mis_size"], start, end)
    metrics["alpha_mean"] = common.mean_over(result["alpha"], start, end)
    metrics["sigma_mean"] = common.mean_over(result["sigma"], start, end)
    metrics["consensus_error"] = common.consensus_error_mean(result, start, end)
    metrics["stake_lost_honest"] = v2.stake_lost_honest(result, params, end)
    metrics["mis_uncertified"] = v2.uncertified_rounds(result)
    return {"metrics": metrics, "curve": curve}


E2_METRICS = [
    "fpr_d12a", "fpr_d12b", "fpr_d12c", "honest_trust_end", "mis_mean", "mis_min", "alpha_mean", "sigma_mean",
    "consensus_error", "stake_lost_honest", "mis_uncertified",
]


def flash_params(base):
    changes = {"n_attackers": 0, "T": T_FLASH}
    return common.params_with(base, changes)


def node_recovery_fields(result, prefix):
    fields = {}
    honest = result["honest"]
    recovered = 0
    recovered_hold = 0
    within_bound = 0
    rounds = []
    for node in honest:
        record = node_recovery(result["trust"], node, CRASH_START, CRASH_END, EPSILON, 1)
        if record["recovered"]:
            recovered = recovered + 1
            rounds.append(record["rounds"])
            if record["rounds"] <= THEOREM4_BOUND:
                within_bound = within_bound + 1
        held = node_recovery(result["trust"], node, CRASH_START, CRASH_END, EPSILON, 3)
        if held["recovered"]:
            recovered_hold = recovered_hold + 1
    fields[prefix + "node_recovered_share"] = 100.0 * recovered / len(honest)
    fields[prefix + "node_recovered_hold3_share"] = 100.0 * recovered_hold / len(honest)
    fields[prefix + "node_within_bound_share"] = 100.0 * within_bound / len(honest)
    if len(rounds) > 0:
        fields[prefix + "node_recovery_mean"] = float(np.mean(rounds))
    else:
        fields[prefix + "node_recovery_mean"] = None
    return fields


def run_e3(job, base):
    params = flash_params(base)
    last = params["T"] - 1
    schedule = make_volatility_schedule(params["T"], CRASH_START, CRASH_END, CRASH_GAMMA)
    result = v2.simulate(params, job["method"], job["seed"], schedule, False)
    control = v2.simulate(params, job["method"], job["seed"], {}, False)
    curve = common.honest_mean_curve(result)
    recovery = recovery_rounds(curve, CRASH_START, CRASH_END, EPSILON)
    metrics = {}
    metrics["pre_trust"] = common.mean_over(curve, PRE_START, CRASH_START - 1)
    metrics["min_trust_crash"] = common.min_over(curve, CRASH_START, CRASH_END)
    metrics["trust_end"] = curve[last]
    metrics["curve_recovery_rounds"] = recovery
    metrics["curve_recovered"] = recovery is not None
    v2.merge(metrics, node_recovery_fields(result, ""))
    v2.merge(metrics, node_recovery_fields(control, "null_"))
    v2.merge(metrics, v2.fpr_fields(result, CRASH_START, CRASH_END, "_crash"))
    v2.merge(metrics, v2.fpr_fields(result, CRASH_END + 1, last, "_post"))
    metrics["stake_lost_honest"] = v2.stake_lost_honest(result, params, last)
    metrics["mis_mean_crash"] = common.mean_over(result["mis_size"], CRASH_START, CRASH_END)
    metrics["mis_mean_post"] = common.mean_over(result["mis_size"], CRASH_END + 1, last)
    metrics["alpha_min_crash"] = common.min_over(result["alpha"], CRASH_START, CRASH_END)
    metrics["alpha_mean_post"] = common.mean_over(result["alpha"], CRASH_END + 1, last)
    metrics["mis_uncertified"] = v2.uncertified_rounds(result)
    output = {"metrics": metrics, "curve": curve}
    if job["seed"] == 0:
        output["trace"] = trace_of(result)
    return output


E3_METRICS = [
    "pre_trust", "min_trust_crash", "trust_end", "curve_recovery_rounds", "curve_recovered",
    "node_recovered_share", "node_recovered_hold3_share", "node_within_bound_share", "node_recovery_mean",
    "null_node_recovered_share", "null_node_recovered_hold3_share", "null_node_within_bound_share", "null_node_recovery_mean",
    "fpr_d12a_crash", "fpr_d12b_crash", "fpr_d12c_crash", "fpr_d12a_post", "fpr_d12b_post", "fpr_d12c_post",
    "stake_lost_honest", "mis_mean_crash", "mis_mean_post", "alpha_min_crash", "alpha_mean_post", "mis_uncertified",
]


def run_e4(job, base):
    config = job["config"]
    params = common.params_with(base, {"beta": config["beta"]})
    start = params["T_switch"]
    end = params["T"] - 1
    attack_on = config["sweep"] == "detection"
    schedule = make_volatility_schedule(params["T"], start, end, config["gamma"])
    result = v2.simulate(params, job["method"], job["seed"], schedule, attack_on)
    metrics = v2.fpr_fields(result, start, end, "")
    metrics["alpha_mean"] = common.mean_over(result["alpha"], start, end)
    metrics["mis_mean"] = common.mean_over(result["mis_size"], start, end)
    if attack_on:
        v2.merge(metrics, v2.detection_fields(result, params, start, end))
    metrics["mis_uncertified"] = v2.uncertified_rounds(result)
    return {"metrics": metrics}


E4_METRICS = columns_with(["fpr_d12a", "fpr_d12b", "fpr_d12c", "alpha_mean", "mis_mean"], columns_with(DETECTION_COLUMNS, ["mis_uncertified"]))


def run_e5(job, base):
    config = job["config"]
    params = common.params_with(base, {"N": config["N"], "n_attackers": config["n_attackers"]})
    start = params["T_switch"]
    end = params["T"] - 1
    attack = v2.simulate(params, job["method"], job["seed"], {}, True)
    metrics = v2.detection_fields(attack, params, start, end)
    attack_fpr = v2.fpr_fields(attack, start, end, "_attack")
    metrics["fpr_d12a_attack"] = attack_fpr["fpr_d12a_attack"]
    metrics["fpr_d12c_attack"] = attack_fpr["fpr_d12c_attack"]
    metrics["seconds_attack_run"] = attack["seconds"]
    schedule = make_volatility_schedule(params["T"], start, end, 5)
    volatile = v2.simulate(params, job["method"], job["seed"], schedule, False)
    v2.merge(metrics, v2.fpr_fields(volatile, start, end, "_5x"))
    metrics["mis_mean_5x"] = common.mean_over(volatile["mis_size"], start, end)
    metrics["seconds_5x_run"] = volatile["seconds"]
    metrics["edges"] = params["N"] * (params["N"] - 1) // 2
    metrics["attacker_share"] = 100.0 * params["n_attackers"] / params["N"]
    first = v2.uncertified_rounds(attack)
    second = v2.uncertified_rounds(volatile)
    if first is None:
        metrics["mis_uncertified"] = None
    else:
        metrics["mis_uncertified"] = first + second
    return {"metrics": metrics}


E5_METRICS = columns_with(DETECTION_COLUMNS, [
    "fpr_d12a_attack", "fpr_d12c_attack", "seconds_attack_run", "fpr_d12a_5x", "fpr_d12b_5x", "fpr_d12c_5x", "mis_mean_5x",
    "seconds_5x_run", "edges", "attacker_share", "mis_uncertified",
])


def run_e6(job, base):
    params = common.params_with(base, {"n_attackers": job["config"]["n_attackers"]})
    start = params["T_switch"]
    end = params["T"] - 1
    result = v2.simulate(params, job["method"], job["seed"], {}, True)
    metrics = v2.detection_fields(result, params, start, end)
    metrics["sigma_100"] = result["sigma"][start]
    metrics["alpha_100"] = result["alpha"][start]
    metrics["alpha_min_attack"] = common.min_over(result["alpha"], start, end)
    metrics["mis_mean"] = common.mean_over(result["mis_size"], start, end)
    metrics["mis_attacker_rounds"] = common.mis_attacker_rounds(result, start, end)
    v2.merge(metrics, v2.fpr_fields(result, start, end, ""))
    metrics["consensus_error"] = common.consensus_error_mean(result, start, end)
    metrics["attacker_pair_disagreement"] = v2.within_group_disagreement(result["reports"], result["attackers"], start, end)
    metrics["honest_pair_disagreement"] = v2.within_group_disagreement(result["reports"], result["honest"], start, end)
    metrics["attacker_honest_disagreement"] = v2.between_group_disagreement(result["reports"], result["attackers"], result["honest"], start, end)
    metrics["mis_uncertified"] = v2.uncertified_rounds(result)
    return {"metrics": metrics}


E6_METRICS = columns_with(DETECTION_COLUMNS, [
    "sigma_100", "alpha_100", "alpha_min_attack", "mis_mean", "mis_attacker_rounds", "fpr_d12a", "fpr_d12b", "fpr_d12c",
    "consensus_error", "attacker_pair_disagreement", "honest_pair_disagreement", "attacker_honest_disagreement", "mis_uncertified",
])


def e2_configs():
    configs = []
    for gamma in GAMMAS:
        configs.append({"gamma": gamma})
    return configs


def e4_configs():
    configs = []
    for beta in beta_values():
        for gamma in GAMMAS:
            configs.append({"sweep": "fpr", "beta": beta, "gamma": gamma})
    for beta in beta_values():
        configs.append({"sweep": "detection", "beta": beta, "gamma": 1})
    return configs


def e5_configs():
    configs = []
    for entry in SCALE_GRID:
        configs.append({"N": entry[0], "n_attackers": entry[1]})
    return configs


def e6_configs():
    configs = []
    for count in ATTACKER_COUNTS:
        configs.append({"n_attackers": count})
    return configs


EXPERIMENTS = {}
EXPERIMENTS["e1"] = {"run_one": run_e1, "metrics": E1_METRICS, "config_columns": [], "configs": [{}], "methods": v2.ALL_METHODS}
EXPERIMENTS["e2"] = {"run_one": run_e2, "metrics": E2_METRICS, "config_columns": ["gamma"], "configs": e2_configs(), "methods": v2.ALL_METHODS}
EXPERIMENTS["e3"] = {"run_one": run_e3, "metrics": E3_METRICS, "config_columns": [], "configs": [{}], "methods": v2.ALL_METHODS}
EXPERIMENTS["e4"] = {"run_one": run_e4, "metrics": E4_METRICS, "config_columns": ["sweep", "beta", "gamma"], "configs": e4_configs(), "methods": ["aewma"]}
EXPERIMENTS["e5"] = {"run_one": run_e5, "metrics": E5_METRICS, "config_columns": ["N", "n_attackers"], "configs": e5_configs(), "methods": v2.ALL_METHODS}
EXPERIMENTS["e6"] = {"run_one": run_e6, "metrics": E6_METRICS, "config_columns": ["n_attackers"], "configs": e6_configs(), "methods": v2.ALL_METHODS}


def run_experiment(profile, key, params, runs):
    spec = EXPERIMENTS[key]
    settings = {}
    settings["profile"] = profile
    settings["key"] = key
    settings["params"] = params
    settings["config_columns"] = spec["config_columns"]
    settings["metric_columns"] = spec["metrics"]
    settings["run_one"] = spec["run_one"]
    settings["jobs"] = v2.make_jobs(spec["configs"], spec["methods"], runs)
    v2.run_set(settings)
