import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dtd.calibration import calibrate
from dtd.config import profile_params
from dtd.metrics import recovery_rounds
from experiments import common
from experiments.summarize import describe
from experiments.v2 import common_v2 as v2
from experiments.v2 import paper_experiments as pe
from experiments.v2.summarize_v2 import number, paired, select, stats_for

RUNS = 50
RUNS_E3 = 30
BASE_PROFILE = "paper_literal"


def entry(name, decision, overrides, recalibrate, after):
    return {"name": name, "decision": decision, "overrides": overrides, "recalibrate": recalibrate, "after": after}


def sensitivity_list():
    entries = []
    entries.append(entry("base", "-", {}, False, {}))
    entries.append(entry("mis_greedy", "D3", {"mis_solver": "greedy"}, False, {}))
    entries.append(entry("average_self_excluded", "D5", {"trust_average": "self_excluded"}, False, {}))
    entries.append(entry("gamma_std", "D7", {"gamma_mode": "std"}, False, {}))
    entries.append(entry("sigma_normalized", "D6", {"sigma_mode": "normalized"}, False, {}))
    for multiplier in [2.0, 5.0, 10.0]:
        entries.append(entry("theta_x" + str(int(multiplier)), "D4", {"theta_multiplier": multiplier}, True, {}))
    for target in [0.8, 0.95]:
        entries.append(entry("target_" + str(target), "D1", {"trust_target": target}, True, {}))
    for delta in [0.1, 0.3, 1.0]:
        entries.append(entry("delta_" + str(delta), "D8", {"delta": delta}, False, {}))
    for noise in [0.01, 0.05]:
        entries.append(entry("noise_" + str(noise), "D8", {"sigma_noise": noise}, True, {}))
    entries.append(entry("heterogeneous_noise", "D14", {"heterogeneous_noise": True}, True, {}))
    entries.append(entry("remove_slashed", "D11", {"remove_slashed": True}, False, {}))
    entries.append(entry("lambda_half", "D10", {}, False, {"lambda_scale": 0.5}))
    entries.append(entry("lambda_double", "D10", {}, False, {"lambda_scale": 2.0}))
    return entries


def params_for(item, base):
    if item["recalibrate"]:
        raw = profile_params(BASE_PROFILE)
        for key in item["overrides"]:
            raw[key] = item["overrides"][key]
        params = calibrate(raw)
    else:
        params = dict(base)
        for key in item["overrides"]:
            params[key] = item["overrides"][key]
    if "lambda_scale" in item["after"]:
        params["lambda_penalty"] = params["lambda_penalty"] * item["after"]["lambda_scale"]
    return params


def label(item):
    return "sensitivity/" + item["name"]


def run_entry(item, base):
    params = params_for(item, base)
    jobs = {}
    jobs["e1"] = v2.make_jobs([{}], v2.ALL_METHODS, RUNS)
    jobs["e2"] = v2.make_jobs([{"gamma": 3}, {"gamma": 5}], v2.ALL_METHODS, RUNS)
    jobs["e3"] = v2.make_jobs([{}], v2.ALL_METHODS, RUNS_E3)
    for key in ["e1", "e2", "e3"]:
        spec = pe.EXPERIMENTS[key]
        settings = {}
        settings["profile"] = label(item)
        settings["key"] = key
        settings["params"] = params
        settings["config_columns"] = spec["config_columns"]
        settings["metric_columns"] = spec["metrics"]
        settings["run_one"] = spec["run_one"]
        settings["jobs"] = jobs[key]
        v2.run_set(settings)


def load(item, key):
    return common.read_rows(v2.raw_file(label(item), key))


def signed(pair):
    if pair["mean"] is None:
        return "n/a"
    if pair["ci_low"] > 0:
        return "same direction"
    if pair["ci_high"] < 0:
        return "opposite direction"
    return "no clear difference"


def averaged_recovery(item, method):
    rows = []
    for row in common.read_rows(v2.curves_file(label(item), "e3")):
        if row["method"] == method:
            rows.append(row)
    if len(rows) == 0:
        return None
    length = 0
    while ("t" + str(length)) in rows[0]:
        length = length + 1
    averaged = []
    for t in range(length):
        total = 0.0
        for row in rows:
            total = total + float(row["t" + str(t)])
        averaged.append(total / len(rows))
    return recovery_rounds(averaged, pe.CRASH_START, pe.CRASH_END, pe.EPSILON)


def mean_text(stats):
    if stats["mean"] is None:
        return ""
    return round(stats["mean"], 4)


def influence_rows():
    output = []
    for item in sensitivity_list():
        if not os.path.exists(v2.raw_file(label(item), "e1")):
            continue
        e1 = load(item, "e1")
        e2 = load(item, "e2")
        e3 = load(item, "e3")
        row = {}
        row["config"] = item["name"]
        row["decision"] = item["decision"]
        row["K"] = select(e1, {"method": "aewma"})[0]["K"]
        row["theta"] = select(e1, {"method": "aewma"})[0]["theta"]
        row["aewma_detect_rate"] = mean_text(stats_for(e1, {"method": "aewma"}, "detect_rate"))
        row["aewma_delay"] = mean_text(stats_for(e1, {"method": "aewma"}, "detect_delay_mean"))
        row["static_mean_detect_rate"] = mean_text(stats_for(e1, {"method": "static_mean"}, "detect_rate"))
        row["static_mean_delay"] = mean_text(stats_for(e1, {"method": "static_mean"}, "detect_delay_mean"))
        row["static_raw_fpr_d12c_calm"] = mean_text(stats_for(e1, {"method": "static_raw"}, "fpr_d12c_pre"))
        row["aewma_mis_mean"] = mean_text(stats_for(e1, {"method": "aewma"}, "mis_mean"))
        row["aewma_seconds"] = mean_text(stats_for(e1, {"method": "aewma"}, "seconds"))
        row["aewma_consensus_error"] = mean_text(stats_for(e1, {"method": "aewma"}, "consensus_error"))
        for gamma in [3, 5]:
            for metric in ["fpr_d12a", "fpr_d12c"]:
                row["aewma_" + metric + "_g" + str(gamma)] = mean_text(stats_for(e2, {"method": "aewma", "gamma": gamma}, metric))
                row["static_mean_" + metric + "_g" + str(gamma)] = mean_text(stats_for(e2, {"method": "static_mean", "gamma": gamma}, metric))
        row["aewma_stake_lost_g5"] = mean_text(stats_for(e2, {"method": "aewma", "gamma": 5}, "stake_lost_honest"))
        row["aewma_recovery_averaged"] = averaged_recovery(item, "aewma")
        row["static_mean_recovery_averaged"] = averaged_recovery(item, "static_mean")
        row["aewma_stake_lost_crash"] = mean_text(stats_for(e3, {"method": "aewma"}, "stake_lost_honest"))
        row["aewma_node_within_bound"] = mean_text(stats_for(e3, {"method": "aewma"}, "node_within_bound_share"))
        row["claim1_faster_detection"] = signed(paired(e1, {"method": "static_mean"}, e1, {"method": "aewma"}, "ttd_v1_convention"))
        row["claim2_lower_fpr_at_5x"] = signed(paired(e2, {"method": "static_mean", "gamma": 5}, e2, {"method": "aewma", "gamma": 5}, "fpr_d12a"))
        recovery = row["aewma_recovery_averaged"]
        static_recovery = row["static_mean_recovery_averaged"]
        if recovery is not None and 3 <= recovery <= 5 and static_recovery is None:
            row["claim3_recovery"] = "holds"
        elif recovery is not None and recovery <= 5 and static_recovery is None:
            row["claim3_recovery"] = "holds (faster than 3)"
        else:
            row["claim3_recovery"] = "does not hold"
        output.append(row)
    base = None
    for row in output:
        if row["config"] == "base":
            base = row
    for row in output:
        flips = []
        for claim in ["claim1_faster_detection", "claim2_lower_fpr_at_5x", "claim3_recovery"]:
            if base is not None and row[claim] != base[claim]:
                flips.append(claim)
        row["flips_vs_base"] = ";".join(flips)
    return output


def main():
    names = None
    for argument in sys.argv[1:]:
        if argument.startswith("--only="):
            names = argument[len("--only="):].split(",")
    start = time.time()
    base = calibrate(profile_params(BASE_PROFILE))
    if "--summarize" not in sys.argv:
        for item in sensitivity_list():
            if names is None or item["name"] in names:
                run_entry(item, base)
    rows = influence_rows()
    columns = []
    for row in rows:
        for column in row:
            if column not in columns:
                columns.append(column)
    path = os.path.join(v2.V2_DIR, "sensitivity_influence.csv")
    common.write_rows(path, columns, rows)
    print("wrote", path)
    for row in rows:
        print(" ", row["config"], "|", row["claim1_faster_detection"], "|", row["claim2_lower_fpr_at_5x"], "|", row["claim3_recovery"], "| flips:", row["flips_vs_base"])
    print("sensitivity total time (s):", round(time.time() - start, 1))


if __name__ == "__main__":
    main()
