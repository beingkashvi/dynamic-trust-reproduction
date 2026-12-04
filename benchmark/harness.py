import copy
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from benchmark.methods import make_method
from dtd.config import default_params
from dtd.simulation import carry_forward
from experiments import common
from iot import attacks
from iot import experiments as iot_experiments
from iot.calibrate_real import calibrate_real, load_dataset

BENCHMARK_DIR = os.path.join(common.ROOT, "results", "benchmark")
RAW_DIR = os.path.join(BENCHMARK_DIR, "raw")
RUNS = 30
DEFAULT_TARGET = 0.9
OPERATING_TARGETS = [0.80, 0.85, 0.90, 0.95, 0.97]
EVENT_ROUNDS = {"common_mode": 24, "gradient": 24, "noise_burst": 12}
EVENT_SIZE_S = {"common_mode": 3.0, "gradient": 20.0, "noise_burst": 5.0}
EVENT_AFTER_ROUNDS = 144
RECOVERY_TOLERANCE = 0.01
UNAFFECTED_LIMIT_S = 1.0

CONFIG_COLUMNS = ["scenario", "variable", "config", "kind", "sign", "size_s", "ramp_hours", "k", "m", "n_attackers"]
METRICS = [
    "detection_rate", "ttd_hours", "bias_at_detection_s", "honest_fpr_round", "honest_flag_share",
    "attacker_in_consensus", "consensus_shift", "event_flag_share_strict", "event_flag_share_unaffected",
    "recovery_rounds", "honest_stake_lost_eq12",
]
LOWER_IS_BETTER = {
    "detection_rate": False, "ttd_hours": True, "bias_at_detection_s": True, "honest_fpr_round": True,
    "honest_flag_share": True, "attacker_in_consensus": True, "consensus_shift": True,
    "event_flag_share_strict": True, "event_flag_share_unaffected": True, "recovery_rounds": True,
    "honest_stake_lost_eq12": True,
}
DATASETS = {}
CONTEXTS = {}


def raw_columns():
    columns = ["method", "trust_target", "window"]
    for column in CONFIG_COLUMNS:
        columns.append(column)
    columns.append("seed")
    columns.append("attackers")
    columns.append("start")
    for metric in METRICS:
        columns.append(metric)
    columns.append("seconds")
    return columns


def make_config(scenario, variable, kind, size_s, sign, n_attackers, extra):
    config = {}
    config["scenario"] = scenario
    config["variable"] = variable
    config["kind"] = kind
    config["size_s"] = size_s
    config["sign"] = sign
    config["n_attackers"] = n_attackers
    config["ramp_hours"] = extra.get("ramp_hours", "")
    config["k"] = extra.get("k", "")
    config["m"] = extra.get("m", "")
    if sign > 0:
        sign_text = "+"
    else:
        sign_text = "-"
    if kind == "none":
        config["config"] = "no_attack"
    elif kind == "bias":
        config["config"] = "bias_" + sign_text + str(int(size_s)) + "s"
    elif kind == "drift":
        config["config"] = "drift_" + sign_text + "20s_in_" + str(extra["ramp_hours"]) + "h"
    elif kind == "on_off":
        config["config"] = "on_off_k" + str(extra["k"]) + "_m" + str(extra["m"])
    elif kind == "collusion":
        config["config"] = "collusion_A" + str(n_attackers)
    else:
        config["config"] = "event_" + kind
    return config


def scenario_configs(n_sensors):
    configs = []
    for variable in ["temperature", "humidity"]:
        configs.append(make_config("B0", variable, "none", 0.0, 1.0, 0, {}))
    for sign in [1.0, -1.0]:
        for size in [2.0, 5.0, 10.0, 20.0]:
            configs.append(make_config("B1", "temperature", "bias", size, sign, 3, {}))
        for size in [5.0, 20.0]:
            configs.append(make_config("B1", "humidity", "bias", size, sign, 3, {}))
    for sign in [1.0, -1.0]:
        for hours in [12, 48]:
            configs.append(make_config("B2", "temperature", "drift", 20.0, sign, 3, {"ramp_hours": hours}))
    for hours in [12, 48]:
        configs.append(make_config("B2", "humidity", "drift", 20.0, 1.0, 3, {"ramp_hours": hours}))
    for pattern in [[1, 1], [1, 3], [1, 10]]:
        configs.append(make_config("B3", "temperature", "on_off", 10.0, 1.0, 3, {"k": pattern[0], "m": pattern[1]}))
    for count in [3, 8, n_sensors // 3]:
        configs.append(make_config("B4", "temperature", "collusion", 10.0, 1.0, count, {}))
    for event in attacks.EVENTS:
        configs.append(make_config("B5", "temperature", event, EVENT_SIZE_S[event], 1.0, 0, {}))
    return configs


def operating_configs():
    configs = []
    configs.append(make_config("B0", "temperature", "none", 0.0, 1.0, 0, {}))
    for size in [2.0, 5.0, 10.0]:
        configs.append(make_config("B1", "temperature", "bias", size, 1.0, 3, {}))
    configs.append(make_config("B2", "temperature", "drift", 20.0, 1.0, 3, {"ramp_hours": 12}))
    configs.append(make_config("B5", "temperature", "gradient", EVENT_SIZE_S["gradient"], 1.0, 0, {}))
    return configs


def window_data(variable, window):
    key = variable + "|" + window
    if key not in DATASETS:
        dataset = load_dataset(variable, window)
        calibration = calibrate_real(dataset)
        observed = carry_forward(dataset["reports"], dataset["available"], default_params()["carry_forward_rounds"])
        dataset["present"] = observed["present"]
        dataset["s"] = calibration["s"]
        dataset["prefix_end"] = dataset["training_rounds"] + dataset["rounds_per_day"]
        DATASETS[key] = dataset
    return DATASETS[key]


def validate_output(output, n):
    for key in ["trust", "flagged", "consensus_set", "consensus"]:
        if key not in output:
            raise ValueError("step() output is missing '" + key + "'")
    if len(output["trust"]) != n or len(output["flagged"]) != n:
        raise ValueError("trust and flagged must have one entry per node")
    previous = -1
    for node in output["consensus_set"]:
        if int(node) <= previous or int(node) < 0 or int(node) >= n:
            raise ValueError("consensus_set must be a sorted list of distinct node ids")
        previous = int(node)


def new_record(T, n):
    record = {}
    record["trust"] = np.zeros((T, n))
    record["flagged"] = np.zeros((T, n), dtype=bool)
    record["consensus"] = np.full(T, np.nan)
    record["consensus_sets"] = []
    for t in range(T):
        record["consensus_sets"].append([])
    record["stake"] = None
    return record


def copy_record(record):
    copied = {}
    copied["trust"] = record["trust"].copy()
    copied["flagged"] = record["flagged"].copy()
    copied["consensus"] = record["consensus"].copy()
    copied["consensus_sets"] = list(record["consensus_sets"])
    if record["stake"] is None:
        copied["stake"] = None
    else:
        copied["stake"] = record["stake"].copy()
    return copied


def feed(method, reports, available, first, last, record):
    n = reports.shape[1]
    for t in range(first, last + 1):
        output = method.step(np.array(reports[t], copy=True), np.array(available[t], copy=True))
        validate_output(output, n)
        record["trust"][t] = output["trust"]
        record["flagged"][t] = output["flagged"]
        record["consensus"][t] = output["consensus"]
        sorted_set = []
        for node in output["consensus_set"]:
            sorted_set.append(int(node))
        record["consensus_sets"][t] = sorted_set
        if "stake" in output:
            if record["stake"] is None:
                record["stake"] = np.zeros((reports.shape[0], n))
            record["stake"][t] = output["stake"]


def run_full(method_name, options, reports, available, training_rounds):
    method = make_method(method_name, options)
    method.calibrate(np.array(reports[:training_rounds], copy=True), np.array(available[:training_rounds], copy=True))
    record = new_record(reports.shape[0], reports.shape[1])
    feed(method, reports, available, 0, reports.shape[0] - 1, record)
    return record


def method_context(method_name, options, dataset):
    key = method_name + "|" + str(options.get("trust_target", DEFAULT_TARGET)) + "|" + dataset["name"] + "|" + dataset["window"]
    if key in CONTEXTS:
        return CONTEXTS[key]
    reports = dataset["reports"]
    available = dataset["available"]
    method = make_method(method_name, options)
    training = dataset["training_rounds"]
    method.calibrate(np.array(reports[:training], copy=True), np.array(available[:training], copy=True))
    prefix_record = new_record(reports.shape[0], reports.shape[1])
    feed(method, reports, available, 0, dataset["prefix_end"] - 1, prefix_record)
    context = {"method": method, "prefix_record": prefix_record}
    context["clean_record"] = continue_run(context, reports, dataset)
    CONTEXTS[key] = context
    return context


def same_prefix(changed, clean, prefix_end):
    return np.array_equal(changed[:prefix_end], clean[:prefix_end], equal_nan=True)


def continue_run(context, reports, dataset):
    if not same_prefix(reports, dataset["reports"], dataset["prefix_end"]):
        raise ValueError("scenario changes rounds before the shared prefix")
    method = copy.deepcopy(context["method"])
    record = copy_record(context["prefix_record"])
    feed(method, reports, dataset["available"], dataset["prefix_end"], reports.shape[0] - 1, record)
    return record


def masked_flags(record, dataset):
    return np.logical_and(record["flagged"], dataset["present"])


def flag_rate(flags, present, nodes, first, last):
    if len(nodes) == 0 or last < first:
        return None
    window_present = present[first:last + 1][:, nodes]
    total = int(np.sum(window_present))
    if total == 0:
        return None
    return 100.0 * float(np.sum(flags[first:last + 1][:, nodes])) / total


def mean_node_flag_share(flags, present, nodes, first, last):
    shares = []
    for node in nodes:
        rounds = int(np.sum(present[first:last + 1, node]))
        if rounds > 0:
            shares.append(100.0 * float(np.sum(flags[first:last + 1, node])) / rounds)
    if len(shares) == 0:
        return None
    return float(np.mean(shares))


def ever_flagged_share(flags, nodes, first, last):
    if len(nodes) == 0:
        return None
    count = 0
    for node in nodes:
        if flags[first:last + 1, node].any():
            count = count + 1
    return 100.0 * count / len(nodes)


def stake_lost(record, nodes, before, last):
    if record["stake"] is None or len(nodes) == 0:
        return None
    total = 0.0
    for node in nodes:
        held = record["stake"][before, node]
        if held <= 0.0:
            total = total + 1.0
        else:
            total = total + 1.0 - record["stake"][last, node] / held
    return 100.0 * total / len(nodes)


def consensus_shift(record, clean_record, first, last):
    total = 0.0
    count = 0
    for t in range(first, last + 1):
        attacked = record["consensus"][t]
        clean = clean_record["consensus"][t]
        if not math.isnan(attacked) and not math.isnan(clean):
            total = total + abs(attacked - clean)
            count = count + 1
    if count == 0:
        return None
    return total / count


def rounds_with_member(record, nodes, first, last):
    count = 0
    for t in range(first, last + 1):
        for node in nodes:
            if node in record["consensus_sets"][t]:
                count = count + 1
                break
    return count


def other_nodes(n, excluded):
    nodes = []
    for node in range(n):
        if node not in excluded:
            nodes.append(node)
    return nodes


def empty_metrics():
    metrics = {}
    for metric in METRICS:
        metrics[metric] = None
    return metrics


def common_metrics(metrics, record, dataset, honest):
    flags = masked_flags(record, dataset)
    T = dataset["reports"].shape[0]
    first = dataset["training_rounds"]
    metrics["honest_fpr_round"] = flag_rate(flags, dataset["present"], honest, first, T - 1)
    metrics["honest_flag_share"] = mean_node_flag_share(flags, dataset["present"], honest, first, T - 1)
    metrics["honest_stake_lost_eq12"] = stake_lost(record, honest, first - 1, T - 1)
    return flags


def attack_metrics(record, clean_record, dataset, setup, spec):
    T = dataset["reports"].shape[0]
    n = dataset["reports"].shape[1]
    start = setup["start"]
    attackers = setup["attackers"]
    metrics = empty_metrics()
    flags = common_metrics(metrics, record, dataset, other_nodes(n, attackers))
    detected = 0
    hours = []
    biases = []
    for node in attackers:
        first_flag = None
        for t in range(start, T):
            if flags[t, node]:
                first_flag = t
                break
        if first_flag is None:
            hours.append((T - start + 1) * dataset["round_minutes"] / 60.0)
        else:
            detected = detected + 1
            hours.append((first_flag - start + 1) * dataset["round_minutes"] / 60.0)
            if spec["kind"] == "drift":
                biases.append(spec["rate"] * (first_flag - start) / dataset["s"])
    metrics["detection_rate"] = 100.0 * detected / len(attackers)
    metrics["ttd_hours"] = float(np.mean(hours))
    if len(biases) > 0:
        metrics["bias_at_detection_s"] = float(np.mean(biases))
    metrics["attacker_in_consensus"] = 100.0 * rounds_with_member(record, attackers, start, T - 1) / (T - start)
    metrics["consensus_shift"] = consensus_shift(record, clean_record, start, T - 1)
    return metrics


def event_metrics(record, clean_record, dataset, start, rounds, offsets):
    T = dataset["reports"].shape[0]
    n = dataset["reports"].shape[1]
    everyone = other_nodes(n, [])
    metrics = empty_metrics()
    flags = common_metrics(metrics, record, dataset, everyone)
    event_end = min(T - 1, start + rounds - 1)
    after_end = min(T - 1, event_end + EVENT_AFTER_ROUNDS)
    metrics["honest_fpr_round"] = flag_rate(flags, dataset["present"], everyone, start, event_end)
    metrics["event_flag_share_strict"] = ever_flagged_share(flags, everyone, start, after_end)
    unaffected = []
    for node in range(n):
        if float(np.max(np.abs(offsets[:, node]))) < UNAFFECTED_LIMIT_S * dataset["s"]:
            unaffected.append(node)
    metrics["event_flag_share_unaffected"] = ever_flagged_share(flags, unaffected, start, after_end)
    metrics["consensus_shift"] = consensus_shift(record, clean_record, start, event_end)
    curve = np.mean(record["trust"], axis=1)
    clean_curve = np.mean(clean_record["trust"], axis=1)
    for t in range(event_end + 1, T):
        if abs(curve[t] - clean_curve[t]) <= RECOVERY_TOLERANCE:
            metrics["recovery_rounds"] = t - event_end
            break
    return metrics


def no_attack_metrics(record, dataset):
    n = dataset["reports"].shape[1]
    metrics = empty_metrics()
    common_metrics(metrics, record, dataset, other_nodes(n, []))
    return metrics


def attack_spec(config, s):
    spec = iot_experiments.attack_spec(config, s)
    spec["sign"] = config["sign"]
    return spec


def event_setup(seed, dataset, config):
    rng = np.random.default_rng(seed)
    bounds = iot_experiments.start_range(dataset)
    start = int(rng.integers(bounds["first"], bounds["last"] + 1))
    spec = {"kind": config["kind"], "rounds": EVENT_ROUNDS[config["kind"]], "size": config["size_s"] * dataset["s"]}
    event = attacks.event_offsets(spec, dataset["positions"], rng)
    return {"start": start, "spec": spec, "offsets": event["offsets"]}


def run_job(method_name, options, window, config, seed):
    dataset = window_data(config["variable"], window)
    context = method_context(method_name, options, dataset)
    row = {"method": method_name, "trust_target": options.get("trust_target", DEFAULT_TARGET), "window": window}
    for column in CONFIG_COLUMNS:
        row[column] = config[column]
    row["seed"] = seed
    row["attackers"] = ""
    row["start"] = ""
    if config["kind"] == "none":
        metrics = no_attack_metrics(context["clean_record"], dataset)
    elif config["scenario"] == "B5":
        setup = event_setup(seed, dataset, config)
        changed = attacks.apply_event(dataset["reports"], dataset["available"], setup["start"], setup["offsets"])
        record = continue_run(context, changed, dataset)
        row["start"] = setup["start"]
        metrics = event_metrics(record, context["clean_record"], dataset, setup["start"], setup["spec"]["rounds"], setup["offsets"])
    else:
        setup = iot_experiments.attack_setup(seed, dataset, config["n_attackers"])
        spec = attack_spec(config, dataset["s"])
        attacked = attacks.apply_attack(dataset["reports"], dataset["available"], setup["attackers"], setup["start"], spec)
        record = continue_run(context, attacked, dataset)
        sensors = []
        for node in setup["attackers"]:
            sensors.append(str(int(dataset["sensor_ids"][node])))
        row["attackers"] = ";".join(sensors)
        row["start"] = setup["start"]
        metrics = attack_metrics(record, context["clean_record"], dataset, setup, spec)
    for metric in METRICS:
        row[metric] = metrics[metric]
    return row


def seeds_for(config, runs):
    if config["kind"] == "none":
        return [""]
    seeds = []
    for seed in range(runs):
        seeds.append(seed)
    return seeds


def raw_path(method_name, window, target):
    return os.path.join(RAW_DIR, method_name + "__" + window + "__t" + str(target) + ".csv")


def row_key(row):
    return row["window"] + "|" + row["variable"] + "|" + row["config"] + "|" + str(row["seed"])


def clean_row(row, columns):
    cleaned = {}
    for column in columns:
        value = row.get(column, None)
        if isinstance(value, str):
            cleaned[column] = value
        else:
            cleaned[column] = common.clean_value(value)
    return cleaned


def run_set(method_name, window, target, configs, runs):
    os.makedirs(RAW_DIR, exist_ok=True)
    path = raw_path(method_name, window, target)
    done = set()
    for row in common.read_rows(path):
        done.add(row_key(row))
    columns = raw_columns()
    options = {"trust_target": target}
    total = 0
    for config in configs:
        total = total + len(seeds_for(config, runs))
    started = time.time()
    count = 0
    skipped = 0
    print(method_name, "window", window, "target", target, ":", total, "runs,", len(done), "already in", path)
    for config in configs:
        for seed in seeds_for(config, runs):
            count = count + 1
            key = window + "|" + config["variable"] + "|" + config["config"] + "|" + str(seed)
            if key in done:
                skipped = skipped + 1
                continue
            run_start = time.time()
            row = run_job(method_name, options, window, config, seed)
            row["seconds"] = time.time() - run_start
            common.append_row(path, columns, clean_row(row, columns))
            if count % 60 == 0:
                print("  progress", count, "of", total, "skipped", skipped, "elapsed s", round(time.time() - started, 1))
    print(method_name, window, target, "finished in", round(time.time() - started, 1), "s")
