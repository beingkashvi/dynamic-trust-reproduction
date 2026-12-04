import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dtd.simulation import run_engine
from experiments import common
from iot import attacks
from iot.calibrate_real import PHASE4_DIR, calibrate_real, iot_params, load_dataset

RAW_DIR = os.path.join(PHASE4_DIR, "raw")
RUNS = 30
METHODS = [
    {"label": "aewma_raw", "method": "aewma", "sigma_mode": "raw"},
    {"label": "aewma_norm", "method": "aewma", "sigma_mode": "normalized"},
    {"label": "static", "method": "static", "sigma_mode": "raw"},
]
EXPERIMENT_NAMES = {"i1": "i1_bias", "i2": "i2_drift", "i3": "i3_on_off", "i4": "i4_collusion", "i5": "i5_events"}
ROUNDS_PER_HOUR = 12
EVENT_ROUNDS = {"common_mode": 24, "gradient": 24, "noise_burst": 12}
EVENT_SIZE_S = {"common_mode": 3.0, "gradient": 20.0, "noise_burst": 5.0}
EVENT_AFTER_ROUNDS = 144
RECOVERY_TOLERANCE = 0.01

LABEL_COLUMNS = ["experiment", "variable", "config", "kind", "size_s", "size_units", "ramp_hours", "k", "m", "n_attackers", "method", "seed"]
SETUP_COLUMNS = ["attackers", "start", "start_time", "event_point"]
COMMON_METRICS = [
    "fpr_d12c", "fpr_d12a", "honest_stake_lost", "consensus_error", "alpha_mean", "sigma_mean", "mis_mean", "absent_share",
]
ATTACK_METRICS = [
    "detection_rate", "ttd_mean", "ttd_minutes", "ttd_detected_mean", "ttd_list",
    "attacker_in_mis_share", "consensus_error_attack", "alpha_attack", "sigma_attack",
    "on_caught_share", "on_in_mis_share", "off_caught_share", "consensus_error_on", "consensus_error_off",
    "attacker_stake_lost", "bias_at_detection_s", "bias_at_detection_units", "attacker_absent_share",
]
EVENT_METRICS = [
    "fpr_d12c_event", "fpr_d12c_after", "fpr_d12c_event_base", "fpr_d12c_after_base", "fpr_d12a_event_after", "fpr_d12a_event_after_base",
    "stake_lost_event", "stake_lost_event_base", "min_trust_event", "min_trust_event_base", "max_trust_gap",
    "recovery_rounds", "recovered", "alpha_event", "sigma_event", "mis_event", "consensus_error_event", "consensus_error_event_base",
]

CACHE = {}


def raw_columns():
    columns = []
    for group in [LABEL_COLUMNS, SETUP_COLUMNS, COMMON_METRICS, ATTACK_METRICS, EVENT_METRICS]:
        for column in group:
            columns.append(column)
    columns.append("seconds")
    return columns


def raw_file(experiment):
    return os.path.join(RAW_DIR, EXPERIMENT_NAMES[experiment] + ".csv")


def method_entry(label):
    for entry in METHODS:
        if entry["label"] == label:
            return entry
    raise ValueError("unknown method label: " + str(label))


def make_config(experiment, variable, kind, size_s, n_attackers, extra):
    config = {}
    config["experiment"] = experiment
    config["variable"] = variable
    config["kind"] = kind
    config["size_s"] = size_s
    config["n_attackers"] = n_attackers
    config["ramp_hours"] = extra.get("ramp_hours", "")
    config["k"] = extra.get("k", "")
    config["m"] = extra.get("m", "")
    config["label"] = extra["label"]
    return config


def experiment_configs(experiment, n_sensors):
    configs = []
    if experiment == "i1":
        for size in [2.0, 5.0, 10.0, 20.0, 50.0]:
            configs.append(make_config("i1", "temperature", "bias", size, 3, {"label": "bias_" + str(int(size)) + "s"}))
        for size in [5.0, 20.0]:
            configs.append(make_config("i1", "humidity", "bias", size, 3, {"label": "bias_" + str(int(size)) + "s"}))
    elif experiment == "i2":
        for hours in [12, 48]:
            configs.append(make_config("i2", "temperature", "drift", 20.0, 3, {"label": "drift_20s_in_" + str(hours) + "h", "ramp_hours": hours}))
    elif experiment == "i3":
        for pattern in [[1, 1], [1, 3], [3, 3], [1, 10]]:
            label = "on_off_k" + str(pattern[0]) + "_m" + str(pattern[1])
            configs.append(make_config("i3", "temperature", "on_off", 10.0, 3, {"label": label, "k": pattern[0], "m": pattern[1]}))
    elif experiment == "i4":
        for count in [3, 5, 8, n_sensors // 3]:
            configs.append(make_config("i4", "temperature", "collusion", 10.0, count, {"label": "collusion_A" + str(count)}))
    elif experiment == "i5":
        for event in attacks.EVENTS:
            configs.append(make_config("i5", "temperature", event, EVENT_SIZE_S[event], 0, {"label": "event_" + event}))
    else:
        raise ValueError("unknown experiment: " + str(experiment))
    return configs


def reference_values(dataset):
    T = dataset["reports"].shape[0]
    reference = np.full(T, np.nan)
    for t in range(T):
        row = dataset["reports"][t][dataset["available"][t]]
        if len(row) > 0:
            reference[t] = float(np.median(row))
    return reference


def context(variable):
    if variable in CACHE:
        return CACHE[variable]
    dataset = load_dataset(variable)
    calibration = calibrate_real(dataset)
    params = {}
    for entry in METHODS:
        params[entry["label"]] = iot_params(calibration, dataset, entry["sigma_mode"])
    result = {}
    result["dataset"] = dataset
    result["calibration"] = calibration
    result["params"] = params
    result["reference"] = reference_values(dataset)
    result["baselines"] = {}
    CACHE[variable] = result
    return result


def baseline_run(ctx, label):
    if label not in ctx["baselines"]:
        dataset = ctx["dataset"]
        ctx["baselines"][label] = run_engine(dataset["reports"], dataset["available"], ctx["params"][label], method_entry(label)["method"])
    return ctx["baselines"][label]


def start_range(dataset):
    day = dataset["rounds_per_day"]
    first = dataset["training_rounds"] + day
    last = dataset["training_rounds"] + 4 * day - 1
    return {"first": first, "last": last}


def attack_setup(seed, dataset, n_attackers):
    rng = np.random.default_rng(seed)
    n = dataset["reports"].shape[1]
    chosen = rng.choice(n, size=n_attackers, replace=False)
    attackers = []
    for node in sorted(chosen):
        attackers.append(int(node))
    bounds = start_range(dataset)
    start = int(rng.integers(bounds["first"], bounds["last"] + 1))
    return {"attackers": attackers, "start": start, "rng": rng}


def attack_spec(config, s):
    spec = {"kind": config["kind"]}
    if config["kind"] == "drift":
        spec["rate"] = config["size_s"] * s / (config["ramp_hours"] * ROUNDS_PER_HOUR)
    else:
        spec["delta"] = config["size_s"] * s
    if config["kind"] == "on_off":
        spec["k"] = config["k"]
        spec["m"] = config["m"]
    return spec


def other_nodes(n, excluded):
    nodes = []
    for node in range(n):
        if node not in excluded:
            nodes.append(node)
    return nodes


def flag_rate(result, nodes, start, end):
    if len(nodes) == 0 or end < start:
        return None
    flagged = result["flagged"][start:end + 1][:, nodes]
    present = np.logical_not(result["absent"][start:end + 1][:, nodes])
    total = int(np.sum(present))
    if total == 0:
        return None
    return 100.0 * float(np.sum(np.logical_and(flagged, present))) / total


def ever_flagged_share(result, nodes, start, end):
    if len(nodes) == 0:
        return None
    count = 0
    for node in nodes:
        if result["flagged"][start:end + 1, node].any():
            count = count + 1
    return 100.0 * count / len(nodes)


def stake_lost_between(result, nodes, before, end):
    if len(nodes) == 0:
        return None
    total = 0.0
    for node in nodes:
        held = result["stake"][before, node]
        if held <= 0.0:
            total = total + 1.0
        else:
            total = total + 1.0 - result["stake"][end, node] / held
    return 100.0 * total / len(nodes)


def mean_between(values, start, end):
    if end < start:
        return None
    return float(np.mean(values[start:end + 1]))


def consensus_error_between(result, reference, rounds):
    total = 0.0
    count = 0
    for t in rounds:
        if not math.isnan(result["consensus"][t]) and not math.isnan(reference[t]):
            total = total + abs(result["consensus"][t] - reference[t])
            count = count + 1
    if count == 0:
        return None
    return total / count


def round_list(start, end):
    rounds = []
    for t in range(start, end + 1):
        rounds.append(t)
    return rounds


def common_metrics(result, ctx, honest):
    dataset = ctx["dataset"]
    start = dataset["training_rounds"]
    end = dataset["reports"].shape[0] - 1
    metrics = {}
    metrics["fpr_d12c"] = flag_rate(result, honest, start, end)
    metrics["fpr_d12a"] = ever_flagged_share(result, honest, start, end)
    metrics["honest_stake_lost"] = stake_lost_between(result, honest, start - 1, end)
    metrics["consensus_error"] = consensus_error_between(result, ctx["reference"], round_list(start, end))
    metrics["alpha_mean"] = mean_between(result["alpha"], start, end)
    metrics["sigma_mean"] = mean_between(result["sigma"], start, end)
    metrics["mis_mean"] = mean_between(result["mis_size"], start, end)
    metrics["absent_share"] = 100.0 * float(np.mean(result["absent"][start:end + 1]))
    return metrics


def first_flag(result, node, start):
    T = result["flagged"].shape[0]
    for t in range(start, T):
        if result["flagged"][t, node]:
            return t
    return None


def attacker_round_shares(result, attackers, rounds):
    caught = 0
    inside = 0
    total = 0
    for t in rounds:
        for node in attackers:
            if result["absent"][t, node]:
                continue
            total = total + 1
            if result["flagged"][t, node]:
                caught = caught + 1
            if node in result["consensus_sets"][t]:
                inside = inside + 1
    if total == 0:
        return {"caught": None, "inside": None}
    return {"caught": 100.0 * caught / total, "inside": 100.0 * inside / total}


def attack_metrics(result, ctx, setup, spec, config):
    dataset = ctx["dataset"]
    T = dataset["reports"].shape[0]
    s = ctx["calibration"]["s"]
    start = setup["start"]
    attackers = setup["attackers"]
    metrics = {}
    ttds = []
    detected = []
    biases = []
    for node in attackers:
        flagged_at = first_flag(result, node, start)
        if flagged_at is None:
            ttds.append(T - start + 1)
        else:
            ttds.append(flagged_at - start + 1)
            detected.append(flagged_at - start + 1)
            if spec["kind"] == "drift":
                biases.append(spec["rate"] * (flagged_at - start))
    metrics["detection_rate"] = 100.0 * len(detected) / len(attackers)
    metrics["ttd_mean"] = float(np.mean(ttds))
    metrics["ttd_minutes"] = metrics["ttd_mean"] * dataset["round_minutes"]
    if len(detected) > 0:
        metrics["ttd_detected_mean"] = float(np.mean(detected))
    else:
        metrics["ttd_detected_mean"] = None
    ttd_text = []
    for value in ttds:
        ttd_text.append(str(value))
    metrics["ttd_list"] = ";".join(ttd_text)

    inside_rounds = 0
    for t in range(start, T):
        for node in attackers:
            if node in result["consensus_sets"][t]:
                inside_rounds = inside_rounds + 1
                break
    metrics["attacker_in_mis_share"] = 100.0 * inside_rounds / (T - start)
    metrics["consensus_error_attack"] = consensus_error_between(result, ctx["reference"], round_list(start, T - 1))
    metrics["alpha_attack"] = mean_between(result["alpha"], start, T - 1)
    metrics["sigma_attack"] = mean_between(result["sigma"], start, T - 1)

    on_rounds = []
    off_rounds = []
    for t in range(start, T):
        if attacks.is_on(spec, t - start):
            on_rounds.append(t)
        else:
            off_rounds.append(t)
    on_shares = attacker_round_shares(result, attackers, on_rounds)
    metrics["on_caught_share"] = on_shares["caught"]
    metrics["on_in_mis_share"] = on_shares["inside"]
    metrics["off_caught_share"] = attacker_round_shares(result, attackers, off_rounds)["caught"]
    metrics["consensus_error_on"] = consensus_error_between(result, ctx["reference"], on_rounds)
    metrics["consensus_error_off"] = consensus_error_between(result, ctx["reference"], off_rounds)
    metrics["attacker_stake_lost"] = stake_lost_between(result, attackers, start - 1, T - 1)
    if len(biases) > 0:
        metrics["bias_at_detection_units"] = float(np.mean(biases))
        metrics["bias_at_detection_s"] = metrics["bias_at_detection_units"] / s
    else:
        metrics["bias_at_detection_units"] = None
        metrics["bias_at_detection_s"] = None
    metrics["attacker_absent_share"] = 100.0 * float(np.mean(result["absent"][start:T][:, attackers]))
    return metrics


def mean_trust_curve(result, nodes):
    return np.mean(result["trust"][:, nodes], axis=1)


def event_metrics(result, baseline, ctx, start, rounds):
    dataset = ctx["dataset"]
    T = dataset["reports"].shape[0]
    n = dataset["reports"].shape[1]
    honest = other_nodes(n, [])
    event_end = start + rounds - 1
    after_end = min(T - 1, event_end + EVENT_AFTER_ROUNDS)
    metrics = {}
    metrics["fpr_d12c_event"] = flag_rate(result, honest, start, event_end)
    metrics["fpr_d12c_after"] = flag_rate(result, honest, event_end + 1, after_end)
    metrics["fpr_d12c_event_base"] = flag_rate(baseline, honest, start, event_end)
    metrics["fpr_d12c_after_base"] = flag_rate(baseline, honest, event_end + 1, after_end)
    metrics["fpr_d12a_event_after"] = ever_flagged_share(result, honest, start, after_end)
    metrics["fpr_d12a_event_after_base"] = ever_flagged_share(baseline, honest, start, after_end)
    metrics["stake_lost_event"] = stake_lost_between(result, honest, start - 1, after_end)
    metrics["stake_lost_event_base"] = stake_lost_between(baseline, honest, start - 1, after_end)
    curve = mean_trust_curve(result, honest)
    base_curve = mean_trust_curve(baseline, honest)
    metrics["min_trust_event"] = float(np.min(curve[start:after_end + 1]))
    metrics["min_trust_event_base"] = float(np.min(base_curve[start:after_end + 1]))
    gaps = np.abs(curve - base_curve)
    metrics["max_trust_gap"] = float(np.max(gaps[start:after_end + 1]))
    recovery = None
    for t in range(event_end + 1, T):
        if gaps[t] <= RECOVERY_TOLERANCE:
            recovery = t - event_end
            break
    metrics["recovery_rounds"] = recovery
    metrics["recovered"] = recovery is not None
    metrics["alpha_event"] = mean_between(result["alpha"], start, event_end)
    metrics["sigma_event"] = mean_between(result["sigma"], start, event_end)
    metrics["mis_event"] = mean_between(result["mis_size"], start, event_end)
    metrics["consensus_error_event"] = consensus_error_between(result, ctx["reference"], round_list(start, event_end))
    metrics["consensus_error_event_base"] = consensus_error_between(baseline, ctx["reference"], round_list(start, event_end))
    return metrics


def label_values(config, method, seed, s):
    values = {}
    values["experiment"] = config["experiment"]
    values["variable"] = config["variable"]
    values["config"] = config["label"]
    values["kind"] = config["kind"]
    values["size_s"] = config["size_s"]
    values["size_units"] = config["size_s"] * s
    values["ramp_hours"] = config["ramp_hours"]
    values["k"] = config["k"]
    values["m"] = config["m"]
    values["n_attackers"] = config["n_attackers"]
    values["method"] = method
    values["seed"] = seed
    return values


def run_attack_job(config, method, seed):
    ctx = context(config["variable"])
    dataset = ctx["dataset"]
    s = ctx["calibration"]["s"]
    setup = attack_setup(seed, dataset, config["n_attackers"])
    spec = attack_spec(config, s)
    attacked = attacks.apply_attack(dataset["reports"], dataset["available"], setup["attackers"], setup["start"], spec)
    result = run_engine(attacked, dataset["available"], ctx["params"][method], method_entry(method)["method"])
    n = dataset["reports"].shape[1]
    row = label_values(config, method, seed, s)
    sensor_text = []
    for node in setup["attackers"]:
        sensor_text.append(str(int(dataset["sensor_ids"][node])))
    row["attackers"] = ";".join(sensor_text)
    row["start"] = setup["start"]
    row["start_time"] = str(dataset["timestamps"][setup["start"]])
    row["event_point"] = ""
    metrics = common_metrics(result, ctx, other_nodes(n, setup["attackers"]))
    for column in metrics:
        row[column] = metrics[column]
    metrics = attack_metrics(result, ctx, setup, spec, config)
    for column in metrics:
        row[column] = metrics[column]
    return row


def run_event_job(config, method, seed):
    ctx = context(config["variable"])
    dataset = ctx["dataset"]
    s = ctx["calibration"]["s"]
    rng = np.random.default_rng(seed)
    bounds = start_range(dataset)
    start = int(rng.integers(bounds["first"], bounds["last"] + 1))
    spec = {"kind": config["kind"], "rounds": EVENT_ROUNDS[config["kind"]], "size": config["size_s"] * s}
    event = attacks.event_offsets(spec, dataset["positions"], rng)
    changed = attacks.apply_event(dataset["reports"], dataset["available"], start, event["offsets"])
    result = run_engine(changed, dataset["available"], ctx["params"][method], method_entry(method)["method"])
    baseline = baseline_run(ctx, method)
    n = dataset["reports"].shape[1]
    row = label_values(config, method, seed, s)
    row["attackers"] = ""
    row["start"] = start
    row["start_time"] = str(dataset["timestamps"][start])
    if event["point"] is None:
        row["event_point"] = ""
    else:
        row["event_point"] = str(round(event["point"][0], 2)) + ";" + str(round(event["point"][1], 2))
    metrics = common_metrics(result, ctx, other_nodes(n, []))
    for column in metrics:
        row[column] = metrics[column]
    metrics = event_metrics(result, baseline, ctx, start, spec["rounds"])
    for column in metrics:
        row[column] = metrics[column]
    return row


def row_key(values):
    return values["config"] + "|" + values["variable"] + "|" + values["method"] + "|" + str(values["seed"])


def finished_keys(path):
    keys = []
    for row in common.read_rows(path):
        keys.append(row_key(row))
    return set(keys)


def clean_row(row, columns):
    cleaned = {}
    for column in columns:
        value = row.get(column, None)
        if isinstance(value, str):
            cleaned[column] = value
        else:
            cleaned[column] = common.clean_value(value)
    return cleaned


def run_experiment(experiment, runs):
    os.makedirs(RAW_DIR, exist_ok=True)
    path = raw_file(experiment)
    columns = raw_columns()
    done = finished_keys(path)
    n_sensors = context("temperature")["dataset"]["reports"].shape[1]
    configs = experiment_configs(experiment, n_sensors)
    total = len(configs) * len(METHODS) * runs
    print(experiment, ":", total, "runs,", len(done), "already in", path)
    started = time.time()
    count = 0
    skipped = 0
    for config in configs:
        for entry in METHODS:
            for seed in range(runs):
                count = count + 1
                key = config["label"] + "|" + config["variable"] + "|" + entry["label"] + "|" + str(seed)
                if key in done:
                    skipped = skipped + 1
                    continue
                run_start = time.time()
                if config["experiment"] == "i5":
                    row = run_event_job(config, entry["label"], seed)
                else:
                    row = run_attack_job(config, entry["label"], seed)
                row["seconds"] = time.time() - run_start
                common.append_row(path, columns, clean_row(row, columns))
                if count % 30 == 0:
                    print("  progress", count, "of", total, "skipped", skipped, "elapsed s", round(time.time() - started, 1))
    print(experiment, "finished in", round(time.time() - started, 1), "s")
    return time.time() - started


I0_COLUMNS = ["experiment", "variable", "config", "method", "fpr_d12c_training", "sensors_flag_rate_over_10", "sensors_ever_flagged"]
I0_SENSOR_COLUMNS = [
    "variable", "method", "sensor", "x", "y", "flag_rate_eval", "flag_rate_training", "ever_flagged_eval", "mean_trust_eval", "min_trust_eval",
    "stake_lost_eval", "mean_abs_difference_to_others", "mean_abs_difference_to_others_s", "signed_offset_from_median", "absent_share_eval",
]
I0_CURVE_COLUMNS = ["variable", "method", "round", "timestamp", "sigma", "alpha", "mean_trust", "min_trust", "mis_size", "flagged_count", "reference", "consensus"]


def signed_offsets(dataset, reference, start, end):
    n = dataset["reports"].shape[1]
    offsets = []
    for node in range(n):
        total = 0.0
        count = 0
        for t in range(start, end + 1):
            if dataset["available"][t, node] and not math.isnan(reference[t]):
                total = total + dataset["reports"][t, node] - reference[t]
                count = count + 1
        offsets.append(total / count)
    return offsets


def run_i0():
    os.makedirs(RAW_DIR, exist_ok=True)
    summary_rows = []
    sensor_rows = []
    curve_rows = []
    summary_columns = []
    for column in I0_COLUMNS:
        summary_columns.append(column)
    for column in COMMON_METRICS:
        summary_columns.append(column)
    summary_columns.append("seconds")
    for variable in ["temperature", "humidity"]:
        ctx = context(variable)
        dataset = ctx["dataset"]
        n = dataset["reports"].shape[1]
        T = dataset["reports"].shape[0]
        training = dataset["training_rounds"]
        everyone = other_nodes(n, [])
        pair_means = ctx["calibration"]["pair_means"]
        s = ctx["calibration"]["s"]
        offsets = signed_offsets(dataset, ctx["reference"], 0, training - 1)
        for entry in METHODS:
            started = time.time()
            result = baseline_run(ctx, entry["label"])
            row = {"experiment": "i0", "variable": variable, "config": "no_attack", "method": entry["label"]}
            metrics = common_metrics(result, ctx, everyone)
            for column in metrics:
                row[column] = metrics[column]
            row["fpr_d12c_training"] = flag_rate(result, everyone, 0, training - 1)
            over_10 = 0
            ever = 0
            for node in range(n):
                rate = flag_rate(result, [node], training, T - 1)
                if rate is not None and rate > 10.0:
                    over_10 = over_10 + 1
                if result["flagged"][training:, node].any():
                    ever = ever + 1
                difference = (float(np.sum(pair_means[node])) - pair_means[node, node]) / (n - 1)
                sensor = {}
                sensor["variable"] = variable
                sensor["method"] = entry["label"]
                sensor["sensor"] = int(dataset["sensor_ids"][node])
                sensor["x"] = dataset["positions"][node][0]
                sensor["y"] = dataset["positions"][node][1]
                sensor["flag_rate_eval"] = rate
                sensor["flag_rate_training"] = flag_rate(result, [node], 0, training - 1)
                sensor["ever_flagged_eval"] = result["flagged"][training:, node].any()
                sensor["mean_trust_eval"] = float(np.mean(result["trust"][training:, node]))
                sensor["min_trust_eval"] = float(np.min(result["trust"][training:, node]))
                sensor["stake_lost_eval"] = stake_lost_between(result, [node], training - 1, T - 1)
                sensor["mean_abs_difference_to_others"] = difference
                sensor["mean_abs_difference_to_others_s"] = difference / s
                sensor["signed_offset_from_median"] = offsets[node]
                sensor["absent_share_eval"] = 100.0 * float(np.mean(result["absent"][training:, node]))
                sensor_rows.append(clean_row(sensor, I0_SENSOR_COLUMNS))
            row["sensors_flag_rate_over_10"] = over_10
            row["sensors_ever_flagged"] = ever
            row["seconds"] = time.time() - started
            summary_rows.append(clean_row(row, summary_columns))
            curve = mean_trust_curve(result, everyone)
            for t in range(T):
                point = {}
                point["variable"] = variable
                point["method"] = entry["label"]
                point["round"] = t
                point["timestamp"] = str(dataset["timestamps"][t])
                point["sigma"] = result["sigma"][t]
                point["alpha"] = result["alpha"][t]
                point["mean_trust"] = curve[t]
                point["min_trust"] = float(np.min(result["trust"][t]))
                point["mis_size"] = int(result["mis_size"][t])
                point["flagged_count"] = int(np.sum(result["flagged"][t]))
                point["reference"] = ctx["reference"][t]
                point["consensus"] = result["consensus"][t]
                curve_rows.append(clean_row(point, I0_CURVE_COLUMNS))
            print("i0", variable, entry["label"], "fpr_d12c", round(row["fpr_d12c"], 3), "fpr_d12a", round(row["fpr_d12a"], 1), "training fpr_d12c", round(row["fpr_d12c_training"], 3))
    common.write_rows(os.path.join(RAW_DIR, "i0_no_attack.csv"), summary_columns, summary_rows)
    common.write_rows(os.path.join(RAW_DIR, "i0_sensors.csv"), I0_SENSOR_COLUMNS, sensor_rows)
    common.write_rows(os.path.join(RAW_DIR, "i0_curves.csv"), I0_CURVE_COLUMNS, curve_rows)
    print("wrote i0_no_attack.csv, i0_sensors.csv and i0_curves.csv in", RAW_DIR)


def main(selected, runs):
    chosen = selected
    if len(chosen) == 0:
        chosen = ["i0", "i1", "i2", "i3", "i4", "i5"]
    for experiment in chosen:
        if experiment == "i0":
            run_i0()
        else:
            run_experiment(experiment, runs)


if __name__ == "__main__":
    arguments = []
    runs = RUNS
    for argument in sys.argv[1:]:
        if argument.startswith("--runs="):
            runs = int(argument[len("--runs="):])
        else:
            arguments.append(argument)
    main(arguments, runs)
