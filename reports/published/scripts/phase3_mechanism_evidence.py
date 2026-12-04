import csv
import glob
import gzip
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import numpy as np

from dtd.journal_engine import run_journal
from dtd.journal_reports import generate_reports
from experiments.published import runner

RUN_ROOT = os.path.join(runner.RESULTS_ROOT, "journal_R2")
OUT = os.path.join(ROOT, "reports", "published", "phase3_evidence", "mechanism")


def read_cell(cell):
    records = []
    for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
        with gzip.open(runner.seed_path(RUN_ROOT, cell, seed), "rt", encoding="utf-8") as handle:
            records.append(json.load(handle))
    return records


def override(cell, key, default):
    return cell["overrides"].get(key, default)


def plain_factors(cell):
    if override(cell, "theta_policy", "shared") != "shared":
        return False
    if override(cell, "trust_average", "literal") != "literal":
        return False
    return override(cell, "calibration_source", "independent") == "independent"


def find_cell(experiment, method, beta_mode, gamma_mode, gamma, multiplier, identity):
    for cell in runner.select_cells(experiment, None, None):
        if cell["method"] != method or not plain_factors(cell):
            continue
        if cell["beta_applicable"] and cell["beta_mode"] != beta_mode:
            continue
        if override(cell, "theta_multiplier", 3.0) != multiplier or override(cell, "identity_policy", "highest") != identity:
            continue
        if override(cell, "attacker_state", "active") != "active" or override(cell, "first_malicious_round", 100) != 100:
            continue
        if override(cell, "attack_noise", "none") != "none":
            continue
        if override(cell, "beta_value", 1.0) != 1.0:
            continue
        if experiment == "E1":
            return cell
        if cell["schedule"]["start"] != 100 or cell["schedule"]["end"] != 139:
            continue
        if cell["gamma_mode"] == gamma_mode and cell["schedule"]["gamma"] == gamma:
            return cell
    raise ValueError("no such cell")


def write_csv(name, rows):
    columns = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    with open(os.path.join(OUT, name), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def run_level_rows():
    rows = []
    for cell in runner.select_cells("E2", None, None):
        window = cell["primary_window"]
        honest_total = 0
        none_flagged = 0
        all_flagged = 0
        partly_flagged = 0
        capture = 0
        flagged_with_capture = 0
        flagged_without_capture = 0
        capture_without_flag = 0
        first_flags = []
        for record in read_cell(cell):
            block = record["fpr"][window]
            honest_total = block["denominator"]
            count = block["ever_count"]
            captured = record["graph"]["attacker_in_mis_rounds_post_switch"] is not None and record["graph"]["attacker_in_mis_rounds_post_switch"] > 0
            if count == 0:
                none_flagged = none_flagged + 1
            elif count == honest_total:
                all_flagged = all_flagged + 1
            else:
                partly_flagged = partly_flagged + 1
            if captured:
                capture = capture + 1
            if count > 0 and captured:
                flagged_with_capture = flagged_with_capture + 1
            if count > 0 and not captured:
                flagged_without_capture = flagged_without_capture + 1
            if count == 0 and captured:
                capture_without_flag = capture_without_flag + 1
            if count > 0:
                start = record["scoring_windows"][window][0]
                series = record["trace"]["honest_flagged_count"]
                for t in range(start, len(series)):
                    if series[t] > 0:
                        first_flags.append(t)
                        break
        row = {}
        row["cell_id"] = cell["cell_id"]
        row["run_label"] = ";".join(cell["labels"])
        row["method"] = cell["method"]
        row["beta_mode"] = cell["beta_mode"]
        row["gamma_mode"] = cell["gamma_mode"]
        row["gamma"] = cell["schedule"]["gamma"]
        row["event_start"] = cell["schedule"]["start"]
        row["event_end"] = cell["schedule"]["end"]
        row["attacker_state"] = override(cell, "attacker_state", "active")
        row["identity_policy"] = override(cell, "identity_policy", "highest")
        row["theta_policy"] = override(cell, "theta_policy", "shared")
        row["theta_multiplier"] = override(cell, "theta_multiplier", 3.0)
        row["trust_average"] = override(cell, "trust_average", "literal")
        row["honest_denominator"] = honest_total
        row["runs_none_flagged"] = none_flagged
        row["runs_all_flagged"] = all_flagged
        row["runs_partly_flagged"] = partly_flagged
        row["runs_attacker_in_consensus_after_switch"] = capture
        row["runs_flagged_with_attacker_in_consensus"] = flagged_with_capture
        row["runs_flagged_without_attacker_in_consensus"] = flagged_without_capture
        row["runs_attacker_in_consensus_without_flag"] = capture_without_flag
        row["first_honest_flag_min"] = None
        row["first_honest_flag_median"] = None
        row["first_honest_flag_max"] = None
        if len(first_flags) > 0:
            row["first_honest_flag_min"] = min(first_flags)
            row["first_honest_flag_median"] = float(np.median(first_flags))
            row["first_honest_flag_max"] = max(first_flags)
        rows.append(row)
    return rows


def replay(cell, seed):
    params = runner.cell_params(cell)
    generated = generate_reports(params, seed, cell["schedule"])
    log = run_journal(generated["reports"], params, cell["method"], {"audit_exact": False, "keep_weights": True})
    stored = None
    with gzip.open(runner.seed_path(RUN_ROOT, cell, seed), "rt", encoding="utf-8") as handle:
        stored = json.load(handle)
    if stored["provenance"]["report_hash"] != generated["report_hash"]:
        raise ValueError("replay does not match the stored report hash")
    honest_flags = []
    for t in range(params["T"]):
        honest_flags.append(int(np.sum(log["flagged"][t, generated["honest"]])))
    if honest_flags != stored["trace"]["honest_flagged_count"]:
        raise ValueError("replay does not match the stored honest flags")
    return {"params": params, "generated": generated, "log": log}


def round_rows(label, cell, seed, first, last):
    played = replay(cell, seed)
    log = played["log"]
    honest = played["generated"]["honest"]
    designated = played["generated"]["designated"]
    truth = played["generated"].get("truth")
    theta = played["params"]["theta"]
    rows = []
    for t in range(first, last + 1):
        weights = log["weights"][t]
        conflict = weights >= theta
        degrees = np.sum(conflict, axis=1) - np.diag(conflict).astype(int)
        members = log["mis_members"][t]
        attackers_in = 0
        for node in members:
            if node in designated:
                attackers_in = attackers_in + 1
        pairs = []
        for a in range(len(honest)):
            for b in range(a + 1, len(honest)):
                pairs.append(weights[honest[a], honest[b]])
        row = {}
        row["scenario"] = label
        row["cell_id"] = cell["cell_id"]
        row["seed"] = seed
        row["round"] = t
        row["sigma"] = float(log["sigma"][t])
        row["alpha"] = float(log["alpha"][t])
        row["density"] = float(log["density"][t])
        row["consensus_set_size"] = len(members)
        row["attackers_in_consensus_set"] = attackers_in
        row["honest_mean_pair_weight"] = float(np.mean(pairs))
        row["theta"] = theta
        row["honest_degree_min"] = int(np.min(degrees[honest]))
        row["attacker_degree_max"] = int(np.max(degrees[designated]))
        row["honest_flagged"] = int(np.sum(log["flagged"][t, honest]))
        row["attackers_flagged"] = int(np.sum(log["flagged"][t, designated]))
        row["honest_mean_trust"] = float(np.mean(log["trust"][t, honest]))
        row["attacker_mean_trust"] = float(np.mean(log["trust"][t, designated]))
        if truth is not None:
            row["consensus_error"] = float(log["consensus"][t] - truth[t])
        rows.append(row)
    return rows


def first_run_of(cell, wanted):
    for record in read_cell(cell):
        window = cell["primary_window"]
        flagged = record["fpr"][window]["ever_count"] > 0
        captured = record["graph"]["attacker_in_mis_rounds_post_switch"] > 0
        if wanted == "flagged" and flagged and captured:
            return record["provenance"]["seed"]
        if wanted == "captured_not_flagged" and captured and not flagged:
            return record["provenance"]["seed"]
    return None


def e1_margin_rows():
    rows = []
    specs = [["AEWMA raw beta", "aewma", "raw"], ["AEWMA normalized beta", "aewma", "normalized"], ["Static", "static", "raw"]]
    for spec in specs:
        cell = find_cell("E1", spec[1], spec[2], None, None, 3.0, "highest")
        params = runner.cell_params(cell)
        K = 1.19
        if spec[1] == "static":
            K = 31.5
        threshold = K * float(np.log(1.0 / params["tau"]))
        at_first = []
        before = []
        alphas = []
        sigmas = []
        last_before_cross = []
        at_cross = []
        honest_trust = []
        for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
            played = replay(cell, seed)
            log = played["log"]
            designated = played["generated"]["designated"]
            honest = played["generated"]["honest"]
            at_first.append(float(np.mean(log["averages"][100, designated])))
            before.append(float(np.mean(log["averages"][99, designated])))
            alphas.append(float(log["alpha"][100]))
            sigmas.append(float(log["sigma"][100]))
            honest_trust.append(float(np.mean(log["trust"][99, honest])))
            for node in designated:
                for t in range(100, 140):
                    if log["flagged"][t, node]:
                        at_cross.append(float(log["averages"][t, node]))
                        last_before_cross.append(float(log["averages"][t - 1, node]))
                        break
        row = {}
        row["method"] = spec[0]
        row["cell_id"] = cell["cell_id"]
        row["K"] = K
        row["flag_threshold_on_average_weight"] = threshold
        row["attacker_average_weight_round_99_mean"] = float(np.mean(before))
        row["attacker_average_weight_round_100_mean"] = float(np.mean(at_first))
        row["attacker_average_weight_round_100_min"] = float(np.min(at_first))
        row["attacker_average_weight_round_100_max"] = float(np.max(at_first))
        row["alpha_round_100_mean"] = float(np.mean(alphas))
        row["sigma_round_100_mean"] = float(np.mean(sigmas))
        row["honest_mean_trust_round_99"] = float(np.mean(honest_trust))
        row["average_weight_at_detection_mean"] = float(np.mean(at_cross))
        row["average_weight_one_round_before_detection_mean"] = float(np.mean(last_before_cross))
        rows.append(row)
    return rows


def self_excluded_rows():
    rows = []
    for gamma_mode in ["std", "variance"]:
        for cell in runner.select_cells("E2", "SENSITIVITY", None):
            if cell["method"] != "static" or override(cell, "trust_average", "literal") != "self_excluded":
                continue
            if cell["schedule"]["gamma"] != 5 or cell["gamma_mode"] != gamma_mode:
                continue
            nodes = {}
            flagged_runs = 0
            for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
                played = replay(cell, seed)
                log = played["log"]
                honest = played["generated"]["honest"]
                any_flag = False
                for node in honest:
                    if bool(log["flagged"][100:140, node].any()):
                        nodes[node] = nodes.get(node, 0) + 1
                        any_flag = True
                if any_flag:
                    flagged_runs = flagged_runs + 1
            row = {"cell_id": cell["cell_id"], "gamma_mode": gamma_mode, "runs_with_an_honest_flag": flagged_runs, "flagged_nodes_with_run_counts": json.dumps(nodes, sort_keys=True)}
            rows.append(row)
    return rows


def end_state_rows():
    rows = []
    for cell in runner.select_cells("E2", "PRIMARY-BY-PROVENANCE", None):
        records = read_cell(cell)
        at_end = []
        flagged_rounds = []
        honest_trust = []
        for record in records:
            series = record["trace"]["attacker_flagged_count"]
            at_end.append(series[139])
            total = 0
            for t in range(100, 140):
                total = total + series[t]
            flagged_rounds.append(total / 3.0)
            honest_trust.append(record["trust"]["honest_mean_trust_at_horizon"])
        row = {}
        row["cell_id"] = cell["cell_id"]
        row["method"] = cell["method"]
        row["beta_mode"] = cell["beta_mode"]
        row["gamma_mode"] = cell["gamma_mode"]
        row["gamma"] = cell["schedule"]["gamma"]
        row["attackers_flagged_at_round_139_mean"] = float(np.mean(at_end))
        row["attacker_flagged_rounds_of_40_mean"] = float(np.mean(flagged_rounds))
        row["honest_mean_trust_at_round_139_mean"] = float(np.mean(honest_trust))
        rows.append(row)
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    write_csv("E2_primary_end_state.csv", end_state_rows())
    level = run_level_rows()
    write_csv("E2_run_level_flagging_by_cell.csv", level)
    trace_rows = []
    scenarios = [["AEWMA raw, SD x5, flagged run", "raw", "flagged", 5], ["AEWMA normalized, SD x5, flagged run", "normalized", "flagged", 5], ["AEWMA normalized, SD x4, attacker in set, no flag", "normalized", "captured_not_flagged", 4]]
    for scenario in scenarios:
        cell = find_cell("E2", "aewma", scenario[1], "std", scenario[3], 3.0, "highest")
        seed = first_run_of(cell, scenario[2])
        if seed is None:
            continue
        for row in round_rows(scenario[0], cell, seed, 96, 139):
            trace_rows.append(row)
    static_cell = find_cell("E2", "static", "raw", "std", 5, 3.0, "highest")
    for row in round_rows("Static, SD x5, seed 0", static_cell, 0, 96, 139):
        trace_rows.append(row)
    write_csv("E2_replayed_round_traces.csv", trace_rows)
    write_csv("E1_detection_margins.csv", e1_margin_rows())
    write_csv("E2_static_self_excluded_flagged_nodes.csv", self_excluded_rows())
    print("wrote", OUT)


if __name__ == "__main__":
    main()
