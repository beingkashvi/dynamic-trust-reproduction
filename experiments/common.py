import csv
import math
import os
import time

import numpy as np

from dtd.calibration import calibrate
from dtd.config import default_params
from dtd.metrics import fpr_end, fpr_ever, fpr_rate, mean_trust_over, stake_lost, time_to_detection
from dtd.simulation import trust_scale

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHASE2_DIR = os.path.join(ROOT, "results", "phase2")
RAW_DIR = os.path.join(PHASE2_DIR, "raw")
SUMMARY_DIR = os.path.join(PHASE2_DIR, "summary")
FIGURES_DIR = os.path.join(PHASE2_DIR, "figures")

METHODS = ["aewma", "static"]

PHASE3_COMMON_METRICS = [
    "fpr_d12a_w", "fpr_d12b_w", "fpr_d12c_w", "stake_lost_w",
    "alpha_mean_w", "sigma_mean_w", "mis_mean_w", "consensus_error_w", "ttd_bound",
]

EXPERIMENTS = {}
EXPERIMENTS["e1"] = {
    "name": "e1_whitewashing",
    "config_columns": [],
    "metric_columns": [
        "ttd_mean", "ttd_max", "fpr_attack", "mis_size_99", "mis_mean_attack",
        "mis_attacker_rounds", "consensus_error_attack",
        "a17_trust_99", "a17_trust_100", "a17_trust_101", "a17_trust_105", "a17_trust_110",
    ],
}
EXPERIMENTS["e2"] = {
    "name": "e2_fpr_volatility",
    "config_columns": ["gamma"],
    "metric_columns": [
        "fpr_ever", "fpr_end", "honest_trust_139", "mis_mean", "mis_min", "alpha_mean", "consensus_error",
    ],
}
EXPERIMENTS["e3"] = {
    "name": "e3_flash_crash",
    "config_columns": [],
    "metric_columns": [
        "pre_trust", "min_trust_crash", "trust_119", "recovery_rounds", "recovered",
        "fpr_crash", "fpr_post", "mis_mean_crash", "mis_mean_post", "mis_single_rounds_post",
        "consensus_error_pre", "consensus_error_crash", "consensus_error_post",
    ],
    "phase3_extra": ["fpr_d12c_crash", "fpr_d12c_post"],
}
EXPERIMENTS["e4"] = {
    "name": "e4_beta_sensitivity",
    "config_columns": ["sweep", "beta", "gamma"],
    "metric_columns": ["fpr_ever", "fpr_end", "alpha_mean", "mis_mean", "ttd_mean", "ttd_max"],
}
EXPERIMENTS["e5"] = {
    "name": "e5_scalability",
    "config_columns": ["N", "n_attackers"],
    "metric_columns": [
        "ttd_mean", "ttd_max", "fpr_attack", "mis_attacker_rounds",
        "fpr_ever_5x", "fpr_end_5x", "mis_mean_5x", "seconds_attack_run", "seconds_5x_run",
    ],
}
EXPERIMENTS["e6"] = {
    "name": "e6_coordinated",
    "config_columns": ["n_attackers"],
    "metric_columns": [
        "ttd_mean", "ttd_max", "sigma_100", "alpha_100", "mis_mean_attack",
        "mis_attacker_rounds", "fpr_attack", "consensus_error_attack",
    ],
}


def make_dirs():
    for folder in [RAW_DIR, SUMMARY_DIR, FIGURES_DIR]:
        os.makedirs(folder, exist_ok=True)


def raw_path(key):
    return os.path.join(RAW_DIR, EXPERIMENTS[key]["name"] + ".csv")


def curves_path(key):
    return os.path.join(RAW_DIR, EXPERIMENTS[key]["name"] + "_curves.csv")


def summary_path(key):
    return os.path.join(SUMMARY_DIR, EXPERIMENTS[key]["name"] + "_summary.csv")


def raw_columns(key):
    columns = ["experiment", "method"]
    for column in EXPERIMENTS[key]["config_columns"]:
        columns.append(column)
    columns.append("seed")
    columns.append("K")
    columns.append("theta")
    for column in EXPERIMENTS[key]["metric_columns"]:
        columns.append(column)
    return columns


def key_columns(key):
    columns = ["method"]
    for column in EXPERIMENTS[key]["config_columns"]:
        columns.append(column)
    columns.append("seed")
    return columns


def calibrated_params(label):
    params = calibrate(default_params())
    print(label, "K:", round(params["K"], 4), "theta:", round(params["theta"], 4))
    return params


def params_with(base, changes):
    params = dict(base)
    for name in changes:
        params[name] = changes[name]
    return params


def row_key(values_by_column, columns):
    parts = []
    for column in columns:
        parts.append(str(values_by_column[column]))
    return "|".join(parts)


def read_rows(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows.append(row)
    return rows


def done_keys(key):
    done = set()
    columns = key_columns(key)
    for row in read_rows(raw_path(key)):
        done.add(row_key(row, columns))
    return done


def append_row(path, columns, row):
    is_new = not os.path.exists(path)
    with open(path, "a", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        if is_new:
            writer.writeheader()
        writer.writerow(row)


def write_rows(path, columns, rows):
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def clean_value(value):
    if value is None:
        return ""
    if isinstance(value, (bool, np.bool_)):
        return int(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    return round(float(value), 6)


def curve_columns(key, length):
    columns = ["method"]
    for column in EXPERIMENTS[key]["config_columns"]:
        columns.append(column)
    columns.append("seed")
    for t in range(length):
        columns.append("t" + str(t))
    return columns


def labelled_columns(label_columns, base_columns):
    columns = []
    for column in label_columns:
        columns.append(column)
    for column in base_columns:
        columns.append(column)
    return columns


def phase3_metric_columns(key):
    columns = []
    for column in EXPERIMENTS[key]["metric_columns"]:
        columns.append(column)
    for column in PHASE3_COMMON_METRICS:
        columns.append(column)
    for column in EXPERIMENTS[key].get("phase3_extra", []):
        columns.append(column)
    return columns


def run_experiment(settings):
    key = settings["key"]
    jobs = settings["jobs"]
    params = settings["params"]
    run_one = settings["run_one"]
    label = settings["label"]
    label_columns = settings["label_columns"]
    metric_columns = settings["metric_columns"]
    raw_file = settings["raw_file"]
    curves_file = settings["curves_file"]

    base_columns = ["experiment", "method"]
    for column in EXPERIMENTS[key]["config_columns"]:
        base_columns.append(column)
    base_columns.append("seed")
    base_columns.append("K")
    base_columns.append("theta")
    for column in metric_columns:
        base_columns.append(column)
    columns = labelled_columns(label_columns, base_columns)
    identity_columns = labelled_columns(label_columns, key_columns(key))
    curve_prefix = labelled_columns(label_columns, key_columns(key))

    done = set()
    for row in read_rows(raw_file):
        done.add(row_key(row, identity_columns))

    total = len(jobs)
    next_report = 0.1
    skipped = 0
    start = time.time()
    print(settings["title"], ":", total, "runs,", len(done), "already in", os.path.basename(raw_file))
    for index in range(total):
        job = jobs[index]
        values = {}
        for column in label_columns:
            values[column] = label[column]
        values["method"] = job["method"]
        values["seed"] = job["seed"]
        for column in EXPERIMENTS[key]["config_columns"]:
            values[column] = job["config"][column]
        if row_key(values, identity_columns) in done:
            skipped = skipped + 1
        else:
            output = run_one(job, params)
            if output.get("curve") is not None and curves_file is not None:
                curve = output["curve"]
                curve_row = dict(values)
                curve_header = []
                for column in curve_prefix:
                    curve_header.append(column)
                for t in range(len(curve)):
                    curve_row["t" + str(t)] = clean_value(curve[t])
                    curve_header.append("t" + str(t))
                append_row(curves_file, curve_header, curve_row)
            row = dict(values)
            row["experiment"] = key
            row["K"] = clean_value(trust_scale(params, job["method"]))
            row["theta"] = clean_value(params["theta"])
            metrics = output["metrics"]
            for column in metric_columns:
                row[column] = clean_value(metrics.get(column))
            append_row(raw_file, columns, row)
        progress = (index + 1) / total
        if progress >= next_report - 1e-9:
            print("  progress", int(round(progress * 100)), "%  (", index + 1, "of", total, ", skipped", skipped, ", elapsed s", round(time.time() - start, 1), ")")
            while next_report <= progress + 1e-9:
                next_report = next_report + 0.1
    elapsed = time.time() - start
    print(settings["title"], "finished in", round(elapsed, 1), "s")
    return elapsed


def run_jobs(key, jobs, base_params, run_one):
    make_dirs()
    settings = {}
    settings["key"] = key
    settings["title"] = EXPERIMENTS[key]["name"]
    settings["jobs"] = jobs
    settings["params"] = base_params
    settings["run_one"] = run_one
    settings["label"] = {}
    settings["label_columns"] = []
    settings["metric_columns"] = EXPERIMENTS[key]["metric_columns"]
    settings["raw_file"] = raw_path(key)
    settings["curves_file"] = curves_path(key)
    return run_experiment(settings)


def run_labelled(key, jobs, params, run_one, label, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    file_stem = label["ablation"] + "_" + EXPERIMENTS[key]["name"]
    settings = {}
    settings["key"] = key
    settings["title"] = label["ablation"] + " / " + label["config"] + " / " + EXPERIMENTS[key]["name"]
    settings["jobs"] = jobs
    settings["params"] = params
    settings["run_one"] = run_one
    settings["label"] = label
    settings["label_columns"] = ["ablation", "config"]
    settings["metric_columns"] = phase3_metric_columns(key)
    settings["raw_file"] = os.path.join(output_dir, file_stem + ".csv")
    settings["curves_file"] = os.path.join(output_dir, file_stem + "_curves.csv")
    return run_experiment(settings)


def base_or_default(base_params, title):
    if base_params is None:
        return calibrated_params(title)
    return base_params


def make_jobs(configs, methods, runs):
    jobs = []
    for config in configs:
        for method in methods:
            for seed in range(runs):
                job = {}
                job["config"] = config
                job["method"] = method
                job["seed"] = seed
                jobs.append(job)
    return jobs


def mean_over(values, start, end):
    total = 0.0
    for t in range(start, end + 1):
        total = total + float(values[t])
    return total / (end - start + 1)


def min_over(values, start, end):
    smallest = float(values[start])
    for t in range(start, end + 1):
        if float(values[t]) < smallest:
            smallest = float(values[t])
    return smallest


def consensus_error_mean(result, start, end):
    total = 0.0
    count = 0
    for t in range(start, end + 1):
        if not math.isnan(result["consensus"][t]):
            total = total + abs(result["consensus"][t] - result["ground_truth"][t])
            count = count + 1
    if count == 0:
        return None
    return total / count


def window_metrics(result, params, start, end):
    metrics = {}
    metrics["fpr_d12a_w"] = fpr_ever(result["trust"], result["honest"], params["tau"], start, end)
    metrics["fpr_d12b_w"] = fpr_end(result["trust"], result["honest"], params["tau"], end)
    metrics["fpr_d12c_w"] = fpr_rate(result["trust"], result["honest"], params["tau"], start, end)
    metrics["stake_lost_w"] = stake_lost(result["stake"], result["honest"], params["initial_stake"], end)
    metrics["alpha_mean_w"] = mean_over(result["alpha"], start, end)
    metrics["sigma_mean_w"] = mean_over(result["sigma"], start, end)
    metrics["mis_mean_w"] = mean_over(result["mis_size"], start, end)
    metrics["consensus_error_w"] = consensus_error_mean(result, start, end)
    return metrics


def honest_disagreement(result, start, end):
    honest = result["honest"]
    total = 0.0
    count = 0
    for t in range(start, end + 1):
        for a in range(len(honest)):
            for b in range(a + 1, len(honest)):
                total = total + abs(result["reports"][t, honest[a]] - result["reports"][t, honest[b]])
                count = count + 1
    return total / count


def theorem2_bound(result, params, method):
    if method != "aewma" or len(result["attackers"]) == 0:
        return None
    K = trust_scale(params, method)
    T_switch = params["T_switch"]
    alpha_min = min_over(result["alpha"], T_switch, params["T"] - 1)
    epsilon = honest_disagreement(result, T_switch - 10, T_switch - 1)
    step = (params["delta"] - epsilon) * alpha_min / K
    if step <= 0:
        return None
    bounds = []
    for node in result["attackers"]:
        trust_pre = result["trust"][T_switch - 1, node]
        if trust_pre <= 0:
            return None
        w_pre = -K * math.log(trust_pre)
        needed = -math.log(params["tau"]) - w_pre / K
        bounds.append(max(1, math.ceil(needed / step)))
    return float(np.mean(bounds))


def mis_attacker_rounds(result, start, end):
    count = 0
    for t in range(start, end + 1):
        for node in result["consensus_sets"][t]:
            if node in result["attackers"]:
                count = count + 1
                break
    return count


def count_rounds_with_value(values, start, end, target):
    count = 0
    for t in range(start, end + 1):
        if values[t] == target:
            count = count + 1
    return count


def ttd_stats(result, params):
    ttds = []
    for node in result["attackers"]:
        ttds.append(time_to_detection(result["trust"], node, params["T_switch"], params["tau"]))
    stats = {}
    if len(ttds) == 0:
        stats["mean"] = None
        stats["max"] = None
    else:
        stats["mean"] = float(np.mean(ttds))
        stats["max"] = max(ttds)
    return stats


def honest_fpr_ever(result, params, start, end):
    return fpr_ever(result["trust"], result["honest"], params["tau"], start, end)


def honest_fpr_end(result, params, round_index):
    return fpr_end(result["trust"], result["honest"], params["tau"], round_index)


def honest_mean_curve(result):
    return mean_trust_over(result["trust"], result["honest"])
