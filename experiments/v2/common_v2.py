import hashlib
import json
import math
import os
import time

import numpy as np

from dtd.calibration import calibrate
from dtd.config import PROFILES, profile_params
from dtd.metrics import detection_record, fpr_end_flagged, fpr_ever_flagged, fpr_node_rounds, present_mask
from dtd.simulation import run_simulation
from experiments import common

CODE_VERSION = "v2.0"
V2_DIR = os.path.join(common.ROOT, "results", "v2")

METHODS = {}
METHODS["aewma"] = {"method": "aewma", "static_mode": None, "label": "AEWMA (Eq. 9)"}
METHODS["static_raw"] = {"method": "static", "static_mode": "raw", "label": "Static, literal Eq. 2 sums (track A)"}
METHODS["static_mean"] = {"method": "static", "static_mode": "mean", "label": "Static, time-averaged Eq. 2 (track B, not literal)"}
ALL_METHODS = ["aewma", "static_raw", "static_mean"]

HASH_KEYS = [
    "spec_profile", "N", "n_attackers", "alpha_base", "beta", "tau", "T_switch", "T", "sigma_noise", "delta",
    "ground_truth_mean", "ground_truth_std", "trust_target", "theta_multiplier", "sigma_mode", "gamma_mode",
    "remove_slashed", "heterogeneous_noise", "initial_stake", "K", "theta", "lambda_penalty", "calibration_seed",
    "trust_reference", "mis_solver", "trust_average", "carry_forward_rounds",
]


def profile_dir(profile):
    return os.path.join(V2_DIR, profile)


def folder(profile, name):
    path = os.path.join(profile_dir(profile), name)
    os.makedirs(path, exist_ok=True)
    return path


def calibrated_profile(profile):
    params = calibrate(profile_params(profile))
    print(profile, "K:", round(params["K"], 6), "theta:", round(params["theta"], 6), "lambda:", round(params["lambda_penalty"], 6))
    return params


def params_hash(params):
    subset = {}
    for key in HASH_KEYS:
        value = params.get(key)
        if isinstance(value, float):
            value = repr(value)
        subset[key] = value
    subset["code_version"] = CODE_VERSION
    text = json.dumps(subset, sort_keys=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def method_params(params, method_name):
    spec = METHODS[method_name]
    adjusted = dict(params)
    if spec["static_mode"] is not None:
        adjusted["static_mode"] = spec["static_mode"]
    return adjusted


def simulate(params, method_name, seed, schedule, attack_on):
    adjusted = method_params(params, method_name)
    clock = time.time()
    result = run_simulation(adjusted, METHODS[method_name]["method"], seed, schedule, attack_on)
    result["seconds"] = time.time() - clock
    return result


def raw_file(profile, key):
    return os.path.join(folder(profile, "raw"), key + ".csv")


def curves_file(profile, key):
    return os.path.join(folder(profile, "raw"), key + "_curves.csv")


def identity(values, columns):
    parts = []
    for column in columns:
        parts.append(str(values[column]))
    return "|".join(parts)


def existing_rows(path, expected_hash):
    rows = common.read_rows(path)
    for row in rows:
        if row["profile_hash"] != expected_hash:
            raise ValueError(path + " holds rows from a different configuration (hash " + row["profile_hash"] + " vs " + expected_hash + "); move or delete it before rerunning")
    return rows


def run_set(settings):
    profile = settings["profile"]
    key = settings["key"]
    params = settings["params"]
    config_columns = settings["config_columns"]
    metric_columns = settings["metric_columns"]
    expected_hash = params_hash(params)
    path = raw_file(profile, key)
    columns = ["profile", "profile_hash", "experiment", "method"]
    for column in config_columns:
        columns.append(column)
    columns.append("seed")
    columns.append("K")
    columns.append("theta")
    for column in metric_columns:
        columns.append(column)
    identity_columns = ["method"]
    for column in config_columns:
        identity_columns.append(column)
    identity_columns.append("seed")
    done = set()
    for row in existing_rows(path, expected_hash):
        key_text = identity(row, identity_columns)
        if key_text in done:
            raise ValueError(path + " has a duplicate row for " + key_text)
        done.add(key_text)
    jobs = settings["jobs"]
    start = time.time()
    print(profile, key, ":", len(jobs), "runs,", len(done), "already done")
    written = 0
    for job in jobs:
        values = {}
        values["method"] = job["method"]
        values["seed"] = job["seed"]
        for column in config_columns:
            values[column] = job["config"][column]
        if identity(values, identity_columns) in done:
            continue
        output = settings["run_one"](job, params)
        row = dict(values)
        row["profile"] = profile
        row["profile_hash"] = expected_hash
        row["experiment"] = key
        row["K"] = common.clean_value(params["K"])
        row["theta"] = common.clean_value(params["theta"])
        for column in metric_columns:
            row[column] = clean(output["metrics"].get(column))
        common.append_row(path, columns, row)
        if output.get("curve") is not None:
            curve_columns = list_copy(identity_columns)
            curve_row = dict(values)
            curve = output["curve"]
            for t in range(len(curve)):
                curve_columns.append("t" + str(t))
                curve_row["t" + str(t)] = common.clean_value(curve[t])
            common.append_row(curves_file(profile, key), curve_columns, curve_row)
        if output.get("trace") is not None:
            save_trace(profile, key, values, identity_columns, output["trace"])
        written = written + 1
    print(profile, key, "finished:", written, "new runs in", round(time.time() - start, 1), "s")


def list_copy(values):
    copied = []
    for value in values:
        copied.append(value)
    return copied


def clean(value):
    if isinstance(value, str):
        return value
    return common.clean_value(value)


def trace_folder(profile, key, values, identity_columns):
    name = key + "__" + identity(values, identity_columns).replace("|", "__")
    return os.path.join(folder(profile, "traces"), name)


def save_trace(profile, key, values, identity_columns, trace):
    target = trace_folder(profile, key, values, identity_columns)
    os.makedirs(target, exist_ok=True)
    for field in trace:
        np.save(os.path.join(target, field + ".npy"), np.asarray(trace[field]))


def load_trace(profile, key, values, identity_columns):
    target = trace_folder(profile, key, values, identity_columns)
    trace = {}
    for name in sorted(os.listdir(target)):
        if name.endswith(".npy"):
            trace[name[:-4]] = np.load(os.path.join(target, name))
    return trace


def make_jobs(configs, methods, runs):
    return common.make_jobs(configs, methods, runs)


def detection_fields(result, params, start, end):
    records = []
    for node in result["attackers"]:
        records.append(detection_record(result["flagged"], node, start, end))
    fields = {}
    delays = []
    censored = 0
    v1_style = []
    for record in records:
        if record["detected"]:
            delays.append(record["delay"])
            v1_style.append(record["delay"])
        else:
            censored = censored + 1
            v1_style.append(record["at_risk_rounds"] + 1)
    fields["attackers"] = len(records)
    fields["detected"] = len(delays)
    fields["censored"] = censored
    fields["at_risk_rounds"] = end - start + 1
    if len(records) > 0:
        fields["detect_rate"] = 100.0 * len(delays) / len(records)
        fields["ttd_v1_convention"] = float(np.mean(v1_style))
    else:
        fields["detect_rate"] = None
        fields["ttd_v1_convention"] = None
    if len(delays) > 0:
        fields["detect_delay_mean"] = float(np.mean(delays))
    else:
        fields["detect_delay_mean"] = None
    texts = []
    for record in records:
        if record["detected"]:
            texts.append(str(record["delay"]))
        else:
            texts.append("c" + str(record["censor_time"]))
    fields["delays"] = ";".join(texts)
    return fields


def fpr_fields(result, start, end, suffix):
    present = present_mask(result)
    fields = {}
    fields["fpr_d12a" + suffix] = fpr_ever_flagged(result["flagged"], present, result["honest"], start, end)
    fields["fpr_d12b" + suffix] = fpr_end_flagged(result["flagged"], present, result["honest"], end)
    fields["fpr_d12c" + suffix] = fpr_node_rounds(result["flagged"], present, result["honest"], start, end)
    return fields


def stake_lost_honest(result, params, round_index):
    honest = result["honest"]
    if len(honest) == 0:
        return None
    total = 0.0
    for node in honest:
        total = total + (params["initial_stake"] - result["stake"][round_index, node]) / params["initial_stake"]
    return 100.0 * total / len(honest)


def uncertified_rounds(result):
    count = 0
    if result["spec_profile"] == "historical_v1" or result["mis_solver"] != "exact":
        return None
    for value in result["mis_certified"]:
        if not value:
            count = count + 1
    return count


def merge(target, source):
    for name in source:
        target[name] = source[name]


def within_group_disagreement(reports, group, start, end):
    total = 0.0
    count = 0
    for t in range(start, end + 1):
        for a in range(len(group)):
            for b in range(a + 1, len(group)):
                total = total + abs(reports[t, group[a]] - reports[t, group[b]])
                count = count + 1
    if count == 0:
        return None
    return total / count


def between_group_disagreement(reports, first_group, second_group, start, end):
    total = 0.0
    count = 0
    for t in range(start, end + 1):
        for a in first_group:
            for b in second_group:
                total = total + abs(reports[t, a] - reports[t, b])
                count = count + 1
    if count == 0:
        return None
    return total / count


def profile_description(profile):
    return PROFILES[profile]["description"]


def finite_or_none(value):
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    return value
