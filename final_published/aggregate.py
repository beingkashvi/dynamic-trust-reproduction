import csv
import glob
import gzip
import hashlib
import json
import math
import os

from final_published import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results", "published")
REGISTRY = os.path.join(ROOT, "reports", "published", "EXPERIMENT_REGISTRY.json")
ANALYSIS = "analysis_A1__ba3f93a4a343"
RAW_SOURCE_HASH = "563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839"
ANALYSIS_HASH = "ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254"
PDF_SHA256 = "7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de"
REGISTRY_SHA256 = "0dfd6adb50289575f564ce35b2a8b46ecac998144e6261735ef9a1b36da21d0c"
RUNS = [
    {"run": "journal_R2", "phase": "phase3", "experiments": ["E1", "E2", "A29"], "commit": "211f483db5e6f3915e4ffbcd56726306fd7b7c54"},
    {"run": "journal_R2_phase4", "phase": "phase4", "experiments": ["E3", "E4"], "commit": "1d91c8f8dc8991e6a83b67ea5a3cbeeffdc94450"},
    {"run": "journal_R2_phase5", "phase": "phase5", "experiments": ["E5", "E6"], "commit": "e5e63b24ae3e83a84b75b7bc7e5522835c3ac1ae"},
]
FPR_METRICS = ["ever_pct", "end_pct", "node_round_pct"]
TOLERANCE = 1e-9


class Log:
    def __init__(self):
        self.lines = []
        self.passed = 0
        self.failed = 0
        self.failures = []

    def check(self, name, ok, detail):
        if ok:
            self.passed = self.passed + 1
        else:
            self.failed = self.failed + 1
            self.failures.append(name + " | " + str(detail))

    def line(self, text):
        self.lines.append(text)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        block = handle.read(1048576)
        while block != b"":
            digest.update(block)
            block = handle.read(1048576)
    return digest.hexdigest()


def as_float(text):
    if text is None or text == "":
        return None
    return float(text)


def close(a, b):
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    return abs(a - b) <= TOLERANCE * max(1.0, abs(a), abs(b))


def read_csv(path):
    rows = []
    with open(path, newline="") as handle:
        for row in csv.DictReader(handle):
            rows.append(row)
    return rows


def registry_cells():
    with open(REGISTRY) as handle:
        data = json.load(handle)
    by_experiment = {}
    for cell in data["cells"]:
        if cell["experiment"] not in by_experiment:
            by_experiment[cell["experiment"]] = []
        by_experiment[cell["experiment"]].append(cell)
    return by_experiment


def load_records(cell_dir):
    records = []
    paths = sorted(glob.glob(os.path.join(cell_dir, "seed_*.json.gz")))
    for path in paths:
        with gzip.open(path) as handle:
            record = json.load(handle)
        name = os.path.basename(path)
        record["_file_seed"] = int(name[len("seed_"):name.index(".")])
        records.append(record)
    return records


def primary_fpr(record):
    return record["fpr"][record["primary_window"]]


def compare_summary(log, label, official, prefix, computed):
    for key in ["n", "n_undefined", "mean", "sd", "ci_low", "ci_high"]:
        column = prefix + "_" + key
        if column not in official:
            log.check(label + " column present " + column, False, "missing")
            continue
        expected = as_float(official[column])
        found = computed[key]
        if found is not None:
            found = float(found)
        if key in ["sd", "ci_low", "ci_high"] and expected is None and found is not None and computed["sd"] == 0.0:
            log.check(label + " " + column, False, "official empty, recomputed " + str(found))
            continue
        log.check(label + " " + column, close(expected, found), "official " + str(expected) + " recomputed " + str(found))


def mean_trajectory_recovery(records, start, end, epsilon):
    curves = []
    for record in records:
        if record["trace"] is None:
            return None
        curves.append(record["trace"]["honest_mean_trust"])
    length = len(curves[0])
    average = []
    for t in range(length):
        total = 0.0
        for curve in curves:
            total = total + curve[t]
        average.append(total / len(curves))
    reference = average[start - 1]
    for t in range(end + 1, length):
        if abs(average[t] - reference) < epsilon:
            return t - end
    return None


def cell_summary(cell, records):
    row = {}
    row["experiment"] = cell["experiment"]
    row["cell_id"] = cell["cell_id"]
    row["labels"] = ";".join(cell["labels"])
    row["method"] = cell["method"]
    row["profile"] = cell["profile"]
    row["beta_mode"] = cell["beta_mode"]
    row["gamma_mode"] = cell["gamma_mode"]
    params = records[0]["parameters"]
    first = records[0]
    row["N"] = len(first["groups"]["honest_counted"]) + first["groups"]["designated_count"]
    row["designated_attackers"] = first["groups"]["designated_count"]
    row["malicious_attackers"] = first["groups"]["truly_malicious_count"]
    row["attacker_state"] = first["groups"]["attacker_state"]
    row["primary_window"] = first["primary_window"]
    row["window"] = json.dumps(first["scoring_windows"][first["primary_window"]])
    row["schedule"] = json.dumps(cell.get("schedule"))
    with open(os.path.join(cell["_dir"], "cell.json")) as handle:
        configured = json.load(handle)["params"]
    row["identity_policy"] = configured["identity_policy"]
    row["theta_multiplier"] = configured["theta_multiplier"]
    row["theta_policy"] = configured["theta_policy"]
    row["first_malicious_round"] = configured["first_malicious_round"]
    row["attack_noise"] = configured["attack_noise"]
    row["trust_average"] = configured["trust_average"]
    row["calibration_source"] = configured["calibration_source"]
    row["slash_policy"] = configured["slash_policy"]
    row["lambda_rule"] = configured["lambda_rule"]
    row["mis_solver"] = configured["mis_solver"]
    row["gamma"] = None
    if cell.get("schedule") is not None:
        row["gamma"] = cell["schedule"]["gamma"]
    row["beta_value_configured"] = params["beta_value_configured"]
    row["beta_effective"] = params["beta_effective_first"]
    row["trials"] = len(records)
    statuses = {"complete": 0, "partial_censored": 0, "none_eligible": 0, "no_attackers": 0}
    run_ttd = []
    per_attacker = []
    preflag = 0
    censored = 0
    within_two = 0
    for record in records:
        detection = record["detection"]
        if detection is None:
            statuses["no_attackers"] = statuses["no_attackers"] + 1
            run_ttd.append(None)
            continue
        status = detection["run_ttd_status"]
        statuses[status] = statuses.get(status, 0) + 1
        if status == "complete":
            run_ttd.append(detection["run_ttd_mean"])
            largest = 0
            for value in detection["fresh_ttd_values"]:
                if value > largest:
                    largest = value
            if largest <= 2 and detection["censored_count"] == 0 and detection["preflag_any_count"] == 0:
                within_two = within_two + 1
        else:
            run_ttd.append(None)
        for value in detection["fresh_ttd_values"]:
            per_attacker.append(value)
        preflag = preflag + detection["preflag_any_count"]
        censored = censored + detection["censored_count"]
    row["runs_complete"] = statuses["complete"]
    row["runs_partial_censored"] = statuses["partial_censored"]
    row["runs_none_eligible"] = statuses["none_eligible"]
    row["runs_no_attackers"] = statuses["no_attackers"]
    row["runs_all_detected_within_2_pct"] = None
    if row["malicious_attackers"] > 0:
        row["runs_all_detected_within_2_pct"] = 100.0 * within_two / len(records)
    row["attackers_preflagged"] = preflag
    row["attackers_censored"] = censored
    ttd = stats.summary(run_ttd)
    row["_ttd"] = ttd
    row["_ttd_attacker"] = stats.summary(per_attacker)
    for key in ["n", "mean", "sd", "ci_low", "ci_high"]:
        row["ttd_run_" + key] = ttd[key]
    fpr_values = {}
    for metric in FPR_METRICS:
        values = []
        for record in records:
            values.append(primary_fpr(record)[metric])
        fpr_values[metric] = stats.summary(values)
    row["_fpr"] = fpr_values
    for key in ["mean", "sd", "ci_low", "ci_high"]:
        row["fpr_ever_" + key] = fpr_values["ever_pct"][key]
    row["fpr_end_mean"] = fpr_values["end_pct"]["mean"]
    row["fpr_node_round_mean"] = fpr_values["node_round_pct"]["mean"]
    ever_total = 0
    denominator_total = 0
    end_total = 0
    node_round_total = 0
    node_round_denominator = 0
    affected = 0
    all_flagged = 0
    pooled_consistent = True
    stake = []
    for record in records:
        window = primary_fpr(record)
        ever_total = ever_total + window["ever_count"]
        denominator_total = denominator_total + window["denominator"]
        end_total = end_total + window["end_count"]
        node_round_total = node_round_total + window["node_round_count"]
        node_round_denominator = node_round_denominator + window["node_round_total"]
        if window["ever_count"] > 0:
            affected = affected + 1
        if window["denominator"] > 0 and window["ever_count"] == window["denominator"]:
            all_flagged = all_flagged + 1
        if window["denominator"] > 0 and not close(window["ever_pct"], 100.0 * window["ever_count"] / window["denominator"]):
            pooled_consistent = False
        stake.append(record["stake"]["honest_stake_lost_at_horizon_pct"])
    row["fpr_ever_flagged_pooled"] = ever_total
    row["fpr_denominator_pooled"] = denominator_total
    row["fpr_end_flagged_pooled"] = end_total
    row["fpr_node_rounds_flagged"] = node_round_total
    row["fpr_node_rounds_total"] = node_round_denominator
    row["runs_with_any_honest_flag"] = affected
    row["runs_with_all_honest_flagged"] = all_flagged
    interval = stats.clopper_pearson(affected, len(records))
    row["affected_runs_exact_ci_low_pct"] = 100.0 * interval[0]
    row["affected_runs_exact_ci_high_pct"] = 100.0 * interval[1]
    row["_pooled_consistent"] = pooled_consistent
    row["honest_stake_lost_horizon_mean"] = stats.summary(stake)["mean"]
    row["recovery_run_n"] = None
    row["recovery_run_mean"] = None
    row["recovery_run_sd"] = None
    row["recovery_run_ci_low"] = None
    row["recovery_run_ci_high"] = None
    row["recovery_runs_never"] = None
    row["recovery_mean_trajectory"] = None
    row["node_never_recovered_total"] = None
    row["_recovery"] = None
    if first["recovery"] is not None:
        runs = []
        sustained = []
        within = {"within_3": [], "within_4": [], "within_5": [], "within_10": []}
        never_nodes = 0
        never_runs = 0
        flagged_nodes = []
        for record in records:
            recovery = record["recovery"]
            runs.append(recovery["run_recovery"])
            sustained.append(recovery["run_recovery_sustained3"])
            if recovery["run_recovery"] is None:
                never_runs = never_runs + 1
            for key in within:
                within[key].append(recovery["node_recovered_share_pct"][key])
            never_nodes = never_nodes + recovery["node_never_recovered"]
            flagged_nodes.append(recovery["harm"]["honest_nodes_flagged_during_event"])
        run_summary = stats.summary(runs)
        row["_recovery"] = {"run": run_summary, "sustained": stats.summary(sustained), "within": {}, "never_nodes": never_nodes}
        for key in within:
            row["_recovery"]["within"][key] = stats.summary(within[key])
        row["recovery_run_n"] = run_summary["n"]
        row["recovery_run_mean"] = run_summary["mean"]
        row["recovery_run_sd"] = run_summary["sd"]
        row["recovery_run_ci_low"] = run_summary["ci_low"]
        row["recovery_run_ci_high"] = run_summary["ci_high"]
        row["recovery_runs_never"] = never_runs
        row["node_never_recovered_total"] = never_nodes
        schedule = cell["recovery"]
        row["recovery_mean_trajectory"] = mean_trajectory_recovery(records, schedule["start"], schedule["end"], schedule["epsilon"])
    row["_audit"] = None
    if first["audit"] is not None:
        totals = {"rounds": 0, "certified_rounds": 0, "uncertified_rounds": 0, "size_equal_rounds": 0, "size_mismatch_rounds": 0, "membership_differs_rounds": 0}
        for record in records:
            for key in totals:
                totals[key] = totals[key] + record["audit"][key]
        row["_audit"] = totals
    for key in ["rounds", "certified_rounds", "uncertified_rounds", "size_equal_rounds", "size_mismatch_rounds", "membership_differs_rounds"]:
        row["audit_" + key] = None
        if row["_audit"] is not None:
            row["audit_" + key] = row["_audit"][key]
    for name in ["trust_r74", "trust_trough_75_85", "trust_r86", "trust_r119", "trust_r139", "trust_r99"]:
        row[name + "_mean"] = None
        row[name + "_sd"] = None
    traced = True
    for record in records:
        if record["trace"] is None or "honest_mean_trust" not in record["trace"]:
            traced = False
    if traced:
        levels = {"trust_r74": [], "trust_trough_75_85": [], "trust_r86": [], "trust_r119": [], "trust_r139": [], "trust_r99": []}
        for record in records:
            curve = record["trace"]["honest_mean_trust"]
            levels["trust_r74"].append(curve[74])
            low = curve[75]
            for t in range(75, 86):
                if curve[t] < low:
                    low = curve[t]
            levels["trust_trough_75_85"].append(low)
            levels["trust_r86"].append(curve[86])
            levels["trust_r119"].append(curve[119])
            levels["trust_r139"].append(curve[139])
            levels["trust_r99"].append(curve[99])
        for name in levels:
            summary = stats.summary(levels[name])
            row[name + "_mean"] = summary["mean"]
            row[name + "_sd"] = summary["sd"]
    graph_singleton = []
    for record in records:
        graph_singleton.append(record["graph"]["frac_singleton"])
    row["frac_rounds_singleton_mean"] = stats.summary(graph_singleton)["mean"]
    return row


def check_provenance(log, run, cell, records):
    label = cell["cell_id"]
    expected = []
    for offset in range(cell["trials"]):
        expected.append(cell["seed_start"] + offset)
    seeds = []
    for record in records:
        provenance = record["provenance"]
        seeds.append(provenance["seed"])
        if provenance["seed"] != record["_file_seed"]:
            log.check(label + " seed matches file name", False, str(provenance["seed"]) + " vs " + str(record["_file_seed"]))
        key = provenance["key"]
        good = key["source_hash"] == RAW_SOURCE_HASH and key["pdf_sha256"] == PDF_SHA256 and key["cell_id"] == cell["cell_id"] and key["registry_version"] == 2
        good = good and provenance["git_commit_at_run"] == run["commit"] and provenance["git_dirty_at_run"] is False
        if not good:
            log.check(label + " record provenance", False, "seed " + str(provenance["seed"]))
    seeds.sort()
    log.check(label + " seeds are exactly the registered range", seeds == expected, str(len(seeds)) + " seeds")
    return len(records)


def count_matches(official, column, value, row):
    text = official.get(column)
    if text is None or text == "":
        return row["malicious_attackers"] == 0 or value is None
    return int(text) == value


def check_cell_against_official(log, row, official):
    label = row["cell_id"]
    log.check(label + " official status", official["validation_status"] == "OFFICIAL — VALIDATED COMPLETE", official["validation_status"])
    log.check(label + " trials_found", count_matches(official, "trials_found", row["trials"], row), official.get("trials_found"))
    log.check(label + " source and pdf hash", official["source_hash"] == RAW_SOURCE_HASH and official["pdf_sha256"] == PDF_SHA256 and official["analysis_hash"] == ANALYSIS_HASH, "")
    for key in ["complete", "partial_censored", "none_eligible", "no_attackers"]:
        log.check(label + " runs_status_" + key, count_matches(official, "runs_status_" + key, row["runs_" + key], row), official.get("runs_status_" + key))
    log.check(label + " total_preflag_any_count", count_matches(official, "total_preflag_any_count", row["attackers_preflagged"], row), official.get("total_preflag_any_count"))
    log.check(label + " total_censored_count", count_matches(official, "total_censored_count", row["attackers_censored"], row), official.get("total_censored_count"))
    if row["malicious_attackers"] > 0:
        compare_summary(log, label, official, "fresh_ttd_run_mean", row["_ttd"])
        compare_summary(log, label, official, "fresh_ttd_per_attacker", row["_ttd_attacker"])
    else:
        log.check(label + " no attacker records have no detection", row["runs_no_attackers"] == row["trials"], row["runs_no_attackers"])
    prefix = "fpr_" + row["primary_window"]
    for metric in FPR_METRICS:
        compare_summary(log, label, official, prefix + "_" + metric, row["_fpr"][metric])
    log.check(label + " pooled ever count", count_matches(official, prefix + "_total_ever_count", row["fpr_ever_flagged_pooled"], row), official.get(prefix + "_total_ever_count"))
    log.check(label + " pooled denominator", count_matches(official, prefix + "_total_denominator", row["fpr_denominator_pooled"], row), official.get(prefix + "_total_denominator"))
    log.check(label + " pooled end count", count_matches(official, prefix + "_total_end_count", row["fpr_end_flagged_pooled"], row), official.get(prefix + "_total_end_count"))
    log.check(label + " pooled node-round count", count_matches(official, prefix + "_total_node_round_count", row["fpr_node_rounds_flagged"], row), official.get(prefix + "_total_node_round_count"))
    log.check(label + " pooled node-round total", count_matches(official, prefix + "_total_node_round_total", row["fpr_node_rounds_total"], row), official.get(prefix + "_total_node_round_total"))
    log.check(label + " run-level ever_pct equals count over denominator", row["_pooled_consistent"], "")
    if row["_recovery"] is not None:
        compare_summary(log, label, official, "run_recovery", row["_recovery"]["run"])
        compare_summary(log, label, official, "run_recovery_sustained3", row["_recovery"]["sustained"])
        for key in ["within_3", "within_4", "within_5", "within_10"]:
            compare_summary(log, label, official, "node_recovered_" + key + "_pct", row["_recovery"]["within"][key])
        log.check(label + " node_never_recovered_total", count_matches(official, "node_never_recovered_total", row["_recovery"]["never_nodes"], row), official.get("node_never_recovered_total"))
        expected = as_float(official["mean_trajectory_recovery"])
        found = row["recovery_mean_trajectory"]
        if found is not None:
            found = float(found)
        log.check(label + " mean_trajectory_recovery", close(expected, found), "official " + str(expected) + " recomputed " + str(found))
    if row["_audit"] is not None:
        for key in row["_audit"]:
            column = "audit_total_" + key
            log.check(label + " " + column, count_matches(official, column, row["_audit"][key], row), official.get(column))


def per_seed(records, getter):
    values = {}
    for record in records:
        values[record["provenance"]["seed"]] = getter(record)
    return values


def run_ttd_value(record):
    if record["detection"] is not None and record["detection"]["run_ttd_status"] == "complete":
        return record["detection"]["run_ttd_mean"]
    return None


def eligible_set(record):
    nodes = []
    if record["detection"] is None:
        return nodes
    for attacker in record["detection"]["attackers"]:
        if attacker["eligible"]:
            nodes.append(attacker["node"])
    nodes.sort()
    return nodes


def check_paired_ttd(log, rows, records_by_cell):
    count = 0
    for row in rows:
        if row["metric"] != "ttd" or row["eligibility_rule"] != "primary":
            continue
        aewma = per_seed(records_by_cell[row["aewma_cell"]], run_ttd_value)
        static = per_seed(records_by_cell[row["static_cell"]], run_ttd_value)
        aewma_sets = per_seed(records_by_cell[row["aewma_cell"]], eligible_set)
        static_sets = per_seed(records_by_cell[row["static_cell"]], eligible_set)
        differences = []
        aewma_values = []
        static_values = []
        for seed in sorted(aewma.keys()):
            if seed in static and aewma[seed] is not None and static[seed] is not None and aewma_sets[seed] == static_sets[seed]:
                differences.append(aewma[seed] - static[seed])
                aewma_values.append(aewma[seed])
                static_values.append(static[seed])
        label = "paired ttd " + row["aewma_cell"] + " vs " + row["static_cell"]
        log.check(label + " seeds comparable", int(row["seeds_comparable_complete"]) == len(differences), row["seeds_comparable_complete"] + " vs " + str(len(differences)))
        if row["status"] == "COMPLETE_COMPARABLE":
            log.check(label + " complete status means every seed comparable", len(differences) == int(row["seeds"]), row["seeds"])
        if len(differences) > 0 and row["complete_paired_difference"] != "":
            summary = stats.summary(differences)
            log.check(label + " difference", close(as_float(row["complete_paired_difference"]), summary["mean"]), row["complete_paired_difference"])
            if summary["ci_low"] is not None:
                log.check(label + " ci", close(as_float(row["complete_paired_ci_low"]), summary["ci_low"]) and close(as_float(row["complete_paired_ci_high"]), summary["ci_high"]), "")
            mean_static = stats.summary(static_values)["mean"]
            mean_aewma = stats.summary(aewma_values)["mean"]
            if row["paper_style_reduction_pct"] != "" and mean_static != 0:
                log.check(label + " reduction", close(as_float(row["paper_style_reduction_pct"]), 100.0 * (mean_static - mean_aewma) / mean_static), row["paper_style_reduction_pct"])
        count = count + 1
    return count


def check_paired_fpr(log, rows, records_by_cell):
    count = 0
    for row in rows:
        metric = row["metric"].split(":")[1]
        window = row["scoring_window"]
        aewma = per_seed(records_by_cell[row["aewma_cell"]], FprGetter(window, metric))
        static = per_seed(records_by_cell[row["static_cell"]], FprGetter(window, metric))
        differences = []
        aewma_values = []
        static_values = []
        for seed in sorted(aewma.keys()):
            if seed in static and aewma[seed] is not None and static[seed] is not None:
                differences.append(aewma[seed] - static[seed])
                aewma_values.append(aewma[seed])
                static_values.append(static[seed])
        label = "paired fpr " + row["metric"] + " " + window + " " + row["aewma_cell"] + " vs " + row["static_cell"]
        summary = stats.summary(differences)
        mean_aewma = stats.summary(aewma_values)["mean"]
        mean_static = stats.summary(static_values)["mean"]
        log.check(label + " seeds", int(row["seeds_defined"]) == len(differences), row["seeds_defined"])
        log.check(label + " means", close(as_float(row["mean_aewma"]), mean_aewma) and close(as_float(row["mean_static"]), mean_static), "")
        log.check(label + " difference", close(as_float(row["paired_mean_difference"]), summary["mean"]), row["paired_mean_difference"])
        log.check(label + " ci", close(as_float(row["paired_ci_low"]), summary["ci_low"]) and close(as_float(row["paired_ci_high"]), summary["ci_high"]), "")
        zero = mean_static is not None and mean_static == 0.0
        log.check(label + " undefined status iff zero comparator", (row["improvement_status"] == "UNDEFINED_ZERO_COMPARATOR") == zero, row["improvement_status"])
        count = count + 1
    return count


class FprGetter:
    def __init__(self, window, metric):
        self.window = window
        self.metric = metric

    def __call__(self, record):
        windows = record["fpr"]
        if self.window not in windows:
            return None
        return windows[self.window][self.metric]


def check_scoring_windows(log, rows, records_by_cell, trials_by_cell):
    count = 0
    for row in rows:
        cell = row["cell_id"]
        label = "window " + cell + " " + row["window"]
        log.check(label + " not extra trials", int(row["n_independent_runs"]) == trials_by_cell[cell] and row["same_report_streams_as_primary_window"] == "True", row["n_independent_runs"])
        values = []
        for record in records_by_cell[cell]:
            values.append(record["fpr"][row["window"]]["ever_pct"])
        summary = stats.summary(values)
        log.check(label + " ever_pct mean", close(as_float(row["ever_pct_mean"]), summary["mean"]), row["ever_pct_mean"])
        count = count + 1
    return count


def overlap_key(cell):
    return json.dumps({"method": cell["method"], "params": cell_params(cell), "schedule": cell.get("schedule"), "recovery": cell.get("recovery"), "primary_window": cell["primary_window"]}, sort_keys=True)


def cell_params(cell):
    path = cell["_dir"]
    with open(os.path.join(path, "cell.json")) as handle:
        return json.load(handle)["params"]


def fingerprint(record):
    return json.dumps({"report_hash": record["provenance"]["report_hash"], "detection": record["detection"], "fpr": record["fpr"], "stake": record["stake"], "trust": record["trust"]}, sort_keys=True)


def check_overlaps(log, cells, records_by_cell):
    groups = {}
    for cell in cells:
        key = overlap_key(cell)
        if key not in groups:
            groups[key] = []
        groups[key].append(cell)
    pairs = 0
    seeds_equal = 0
    seeds_different = 0
    details = []
    for key in groups:
        members = groups[key]
        experiments = []
        for cell in members:
            if cell["experiment"] not in experiments:
                experiments.append(cell["experiment"])
        if len(experiments) < 2:
            continue
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                if members[i]["experiment"] == members[j]["experiment"]:
                    continue
                left = per_seed(records_by_cell[members[i]["cell_id"]], fingerprint)
                right = per_seed(records_by_cell[members[j]["cell_id"]], fingerprint)
                shared = 0
                for seed in left:
                    if seed in right:
                        shared = shared + 1
                        if left[seed] == right[seed]:
                            seeds_equal = seeds_equal + 1
                        else:
                            seeds_different = seeds_different + 1
                if shared > 0:
                    pairs = pairs + 1
                    details.append(members[i]["experiment"] + ":" + members[i]["cell_id"] + " = " + members[j]["experiment"] + ":" + members[j]["cell_id"] + " on " + str(shared) + " seeds")
    log.check("cross-experiment repeated configurations agree on every shared seed", seeds_different == 0, str(seeds_different) + " differing")
    return {"pairs": pairs, "seeds_equal": seeds_equal, "seeds_different": seeds_different, "details": details}


def verify_manifest(log, run, experiment):
    folder = os.path.join(RESULTS, run["run"], "official", experiment, ANALYSIS)
    with open(os.path.join(folder, "summary_manifest.json")) as handle:
        manifest = json.load(handle)
    label = run["run"] + "/" + experiment + " manifest"
    log.check(label + " raw source hash", manifest["raw_source_hash"] == RAW_SOURCE_HASH, manifest["raw_source_hash"])
    log.check(label + " analysis hash", manifest["analysis_hash"] == ANALYSIS_HASH, manifest["analysis_hash"])
    log.check(label + " pdf hash and verified", manifest["pdf_sha256"] == PDF_SHA256 and manifest["pdf_file_verified"] is True, manifest["pdf_sha256"])
    log.check(label + " registry hash", manifest["registry_sha256"] == REGISTRY_SHA256, manifest["registry_sha256"])
    log.check(label + " validation PASS", manifest["validation"]["outcome"] == "PASS", manifest["validation"])
    files = []
    for name in sorted(manifest["tables"].keys()):
        found = sha256_file(os.path.join(folder, name))
        log.check(label + " " + name + " sha256", found == manifest["tables"][name], found)
        files.append({"run": run["run"], "experiment": experiment, "file": name, "sha256": found, "manifest_sha256": manifest["tables"][name]})
    return {"manifest": manifest, "files": files}


def public_row(row):
    result = {}
    for key in row:
        if not key.startswith("_"):
            result[key] = row[key]
    return result


def run(out_dir):
    log = Log()
    registry = registry_cells()
    os.makedirs(out_dir, exist_ok=True)
    summaries = []
    all_cells = []
    records_by_cell = {}
    manifest_files = []
    coverage = []
    for run_info in RUNS:
        for experiment in run_info["experiments"]:
            manifest = verify_manifest(log, run_info, experiment)
            for item in manifest["files"]:
                manifest_files.append(item)
            official_rows = read_csv(os.path.join(RESULTS, run_info["run"], "official", experiment, ANALYSIS, experiment + "_cells.csv"))
            official_by_cell = {}
            for row in official_rows:
                official_by_cell[row["cell_id"]] = row
            registered = registry[experiment]
            raw_dirs = sorted(glob.glob(os.path.join(RESULTS, run_info["run"], "raw_trials", experiment, "*")))
            log.check(experiment + " raw cell folders equal registered cells", len(raw_dirs) == len(registered), str(len(raw_dirs)) + " vs " + str(len(registered)))
            log.check(experiment + " official rows equal registered cells", len(official_rows) == len(registered), str(len(official_rows)))
            records_total = 0
            trials_by_cell = {}
            for cell in registered:
                cell = dict(cell)
                cell["_dir"] = os.path.join(RESULTS, run_info["run"], "raw_trials", experiment, cell["cell_id"])
                log.check(cell["cell_id"] + " registered stage", cell["stage"] == run_info["phase"], cell["stage"])
                records = load_records(cell["_dir"])
                records_total = records_total + check_provenance(log, run_info, cell, records)
                trials_by_cell[cell["cell_id"]] = len(records)
                row = cell_summary(cell, records)
                row["run"] = run_info["run"]
                row["official_file"] = "results/published/" + run_info["run"] + "/official/" + experiment + "/" + ANALYSIS + "/" + experiment + "_cells.csv"
                check_cell_against_official(log, row, official_by_cell[cell["cell_id"]])
                summaries.append(row)
                all_cells.append(cell)
                records_by_cell[cell["cell_id"]] = records
            log.check(experiment + " records equal manifest input_records", records_total == manifest["manifest"]["input_records"], str(records_total))
            paired_ttd = 0
            paired_fpr = 0
            folder = os.path.join(RESULTS, run_info["run"], "official", experiment, ANALYSIS)
            if os.path.exists(os.path.join(folder, experiment + "_paired_ttd.csv")):
                paired_ttd = check_paired_ttd(log, read_csv(os.path.join(folder, experiment + "_paired_ttd.csv")), records_by_cell)
            if os.path.exists(os.path.join(folder, experiment + "_paired_fpr.csv")):
                paired_fpr = check_paired_fpr(log, read_csv(os.path.join(folder, experiment + "_paired_fpr.csv")), records_by_cell)
            windows = check_scoring_windows(log, read_csv(os.path.join(folder, experiment + "_scoring_windows.csv")), records_by_cell, trials_by_cell)
            coverage.append({"run": run_info["run"], "experiment": experiment, "cells": len(registered), "records": records_total, "paired_ttd_rows_checked": paired_ttd, "paired_fpr_rows_checked": paired_fpr, "scoring_window_rows_checked": windows})
    overlaps = check_overlaps(log, all_cells, records_by_cell)
    columns = []
    for key in public_row(summaries[0]):
        columns.append(key)
    with open(os.path.join(out_dir, "recomputed_cells.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in summaries:
            writer.writerow(public_row(row))
    with open(os.path.join(out_dir, "official_file_hashes.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["run", "experiment", "file", "sha256", "manifest_sha256"])
        writer.writeheader()
        for item in manifest_files:
            writer.writerow(item)
    lines = []
    lines.append("Independent aggregation of the official journal reproduction records (Phase 8)")
    lines.append("Reads raw seed records directly; statistics from final_published/stats.py; does not import the project's summarizer.")
    for item in coverage:
        lines.append(item["run"] + " " + item["experiment"] + ": cells " + str(item["cells"]) + ", records " + str(item["records"]) + ", paired TtD rows " + str(item["paired_ttd_rows_checked"]) + ", paired FPR rows " + str(item["paired_fpr_rows_checked"]) + ", scoring-window rows " + str(item["scoring_window_rows_checked"]))
    total_cells = 0
    total_records = 0
    for item in coverage:
        total_cells = total_cells + item["cells"]
        total_records = total_records + item["records"]
    lines.append("total cells " + str(total_cells) + ", total records " + str(total_records))
    lines.append("official files hash-checked against manifests: " + str(len(manifest_files)))
    lines.append("cross-experiment repeated configurations: " + str(overlaps["pairs"]) + " cell pairs, seeds equal " + str(overlaps["seeds_equal"]) + ", seeds different " + str(overlaps["seeds_different"]))
    for detail in overlaps["details"]:
        lines.append("  " + detail)
    lines.append("checks passed " + str(log.passed) + ", failed " + str(log.failed))
    for failure in log.failures:
        lines.append("FAIL " + failure)
    with open(os.path.join(out_dir, "independent_aggregation.txt"), "w") as handle:
        handle.write("\n".join(lines) + "\n")
    return {"passed": log.passed, "failed": log.failed, "lines": lines}
