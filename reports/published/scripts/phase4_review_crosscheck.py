import csv
import gzip
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import phase3_review_crosscheck as tools

ROOT = tools.ROOT
RUN_ROOT = os.path.join(ROOT, "results", "published", "journal_R2_phase4")
OUT = os.path.join(ROOT, "reports", "published", "phase4_evidence", "review_response")
FOLDER = "analysis_A1__ba3f93a4a343"
FAILURES = []


def table(experiment, name):
    return tools.read_csv(os.path.join(RUN_ROOT, "official", experiment, FOLDER, experiment + "_" + name + ".csv"))


def check(name, expected, observed):
    status = "OK  "
    if expected != observed:
        status = "FAIL"
        FAILURES.append(name)
    print(status, name, "| review:", expected, "| project data:", observed)


def grid_cell(cells, reading, beta_mode, beta, gamma):
    for row in cells:
        if row["run_label"].startswith("E4-GRID") and row["gamma_mode"] == reading and row["beta_mode"] == beta_mode and row["beta_value"] == beta and float(row["gamma"]) == gamma:
            return row
    raise ValueError("no such grid cell")


def affected_runs(experiment, row):
    window = row["primary_window"]
    folder = os.path.join(RUN_ROOT, "raw_trials", experiment, row["cell_id"])
    affected = 0
    complete = 0
    total = 0
    for name in sorted(os.listdir(folder)):
        if not name.startswith("seed_"):
            continue
        with gzip.open(os.path.join(folder, name), "rt", encoding="utf-8") as handle:
            block = json.load(handle)["fpr"][window]
        total = total + 1
        if block["ever_count"] > 0:
            affected = affected + 1
        if block["ever_count"] == block["denominator"]:
            complete = complete + 1
    return {"affected": affected, "complete": complete, "total": total}


def bounded_rows(experiment, cells):
    rows = []
    for row in cells:
        prefix = "fpr_" + row["primary_window"] + "_ever_pct"
        if row[prefix + "_ci_low"] == "":
            continue
        low = float(row[prefix + "_ci_low"])
        high = float(row[prefix + "_ci_high"])
        if low >= 0.0 and high <= 100.0:
            continue
        seen = affected_runs(experiment, row)
        exact = tools.clopper_pearson(seen["affected"], seen["total"])
        entry = {}
        entry["experiment"] = experiment
        entry["cell_id"] = row["cell_id"]
        entry["run_label"] = row["run_label"]
        entry["method"] = row["method"]
        entry["beta_mode"] = row["beta_mode"]
        entry["beta_value"] = row["beta_value"]
        entry["gamma_mode"] = row["gamma_mode"]
        entry["gamma"] = row["gamma"]
        entry["theta_multiplier"] = row["theta_multiplier"]
        entry["fpr_ever_mean_pct"] = row[prefix + "_mean"]
        entry["frozen_t_ci_low"] = row[prefix + "_ci_low"]
        entry["frozen_t_ci_high"] = row[prefix + "_ci_high"]
        entry["runs_total"] = seen["total"]
        entry["runs_any_honest_flag"] = seen["affected"]
        entry["runs_all_honest_flagged"] = seen["complete"]
        entry["posthoc_exact_run_interval_low_pct"] = exact[0]
        entry["posthoc_exact_run_interval_high_pct"] = exact[1]
        rows.append(entry)
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    print("Project cross-check of independent review R4. Uses the project's copies of the official tables and raw records.")
    tables = 0
    for experiment in ["E3", "E4"]:
        folder = os.path.join(RUN_ROOT, "official", experiment, FOLDER)
        with open(os.path.join(folder, "summary_manifest.json")) as handle:
            manifest = json.load(handle)
        for name in manifest["tables"]:
            with open(os.path.join(folder, name), "rb") as handle:
                if hashlib.sha256(handle.read()).hexdigest() != manifest["tables"][name]:
                    FAILURES.append(name)
            tables = tables + 1
        check("R4 2: " + experiment + " manifest status and clean tree", ["A1", False, "1d91c8f8dc8991e6a83b67ea5a3cbeeffdc94450"], [manifest["analysis_version"], manifest["generation_context"]["git"]["dirty"], manifest["generation_context"]["git"]["commit"]])
    check("R4 2: official CSVs matching manifests", 9, tables)
    e3 = table("E3", "cells")
    e4 = table("E4", "cells")
    check("R4 2: E3 and E4 cells and records", [50, 5000, 450, 22500], [len(e3), tools.sum_int(e3, "trials_found"), len(e4), tools.sum_int(e4, "trials_found")])
    labels = {"PRIMARY": 0, "SENSITIVITY": 0, "DIAGNOSTIC": 0}
    for row in e3:
        for key in labels:
            if row["run_label"].startswith(key):
                labels[key] = labels[key] + 1
    check("R4 2: E3 labels", {"PRIMARY": 6, "SENSITIVITY": 20, "DIAGNOSTIC": 24}, labels)
    labels = {"E4-GRID": 0, "E4-DETECTION": 0, "E4-STATIC": 0}
    for row in e4:
        for key in labels:
            if row["run_label"].startswith(key):
                labels[key] = labels[key] + 1
    check("R4 2: E4 labels", {"E4-GRID": 400, "E4-DETECTION": 40, "E4-STATIC": 10}, labels)
    check("R4 2: E3 and E4 paired FPR rows", [112, 1600], [len(table("E3", "paired_fpr")), len(table("E4", "paired_fpr"))])
    paired_ttd = table("E4", "paired_ttd")
    complete = 0
    for row in paired_ttd:
        if row["status"] == "COMPLETE_COMPARABLE":
            complete = complete + 1
    check("R4 4: E4 paired TtD rows, complete", [800, 800], [len(paired_ttd), complete])
    undefined = 0
    for row in table("E4", "paired_fpr"):
        if row["improvement_status"] == "UNDEFINED_ZERO_COMPARATOR":
            undefined = undefined + 1
    check("R4 4: E4 paired FPR undefined", 1600, undefined)
    detection_empty = 0
    for row in e4:
        if row["run_label"].startswith("E4-DETECTION") and row["primary_window"] == "post_switch" and row.get("fpr_event_ever_pct_mean", "") == "":
            detection_empty = detection_empty + 1
    check("R4 2: detection cells use post_switch, event fields empty", 40, detection_empty)
    values = []
    for spec in [["raw", "0.2"], ["raw", "1.0"], ["raw", "1.2"], ["raw", "1.6"], ["raw", "2.0"], ["normalized", "0.2"], ["normalized", "1.0"], ["normalized", "1.6"], ["normalized", "2.0"]]:
        row = grid_cell(e4, "std", spec[0], spec[1], 5)
        values.append([format(float(row["fpr_event_ever_pct_mean"]), ".0f"), format(float(row["fresh_ttd_run_mean_mean"]), ".2f")])
    check("R4 4: 5x SD FPR and TtD table", [["0", "1.00"], ["2", "1.01"], ["12", "1.57"], ["38", "2.00"], ["68", "2.00"], ["100", "3.00"], ["76", "12.79"], ["0", "19.79"], ["0", "24.33"]], values)
    pooled = {"raw": 0, "normalized": 0}
    variance_total = 0
    for row in e4:
        if row["run_label"].startswith("E4-GRID"):
            if row["gamma_mode"] == "std":
                pooled[row["beta_mode"]] = pooled[row["beta_mode"]] + int(row["fpr_event_total_ever_count"])
            else:
                variance_total = variance_total + int(row["fpr_event_total_ever_count"])
    check("R4 4: pooled flags under SD raw / normalized, and run equivalents", [2975, 9146, 175, 538], [pooled["raw"], pooled["normalized"], pooled["raw"] / 17, pooled["normalized"] / 17])
    check("R4 4: variance grid pooled flags", 0, variance_total)
    singleton = []
    degenerate = []
    for row in e4:
        if row["run_label"].startswith("E4-STATIC"):
            singleton.append(float(row["frac_rounds_singleton_mis_mean"]))
            degenerate.append(row["baseline_graph_degenerate_runs"])
    check("R4 4: static reference degenerate runs, rounded singleton share", [["50"] * 10, 94.77], [degenerate, round(100.0 * sum(singleton) / len(singleton), 2)])
    rows = bounded_rows("E3", e3)
    e3_count = len(rows)
    e4_rows = bounded_rows("E4", e4)
    for row in e4_rows:
        rows.append(row)
    check("R4 5.1: cells with a frozen FPR t-interval outside 0-100, E3 / E4", [1, 9], [e3_count, len(e4_rows)])
    check("R4 5.1: exact interval, 1 of 50", [0.05, 10.65], tools.clopper_pearson(1, 50))
    check("R4 5.2: exact upper endpoint, 0 of 50", 7.11, tools.clopper_pearson(0, 50)[1])
    check("R4 5.2: exact upper endpoint, 0 of 100", 3.62, tools.clopper_pearson(0, 100)[1])
    columns = list(rows[0].keys())
    with open(os.path.join(OUT, "fpr_bounded_intervals_posthoc.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    print("failures:", len(FAILURES))
    for failure in FAILURES:
        print(" ", failure)


if __name__ == "__main__":
    tools.FAILURES = FAILURES
    main()
