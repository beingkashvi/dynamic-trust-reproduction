import csv
import hashlib
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RUN_ROOT = os.path.join(ROOT, "results", "published", "journal_R2")
EVIDENCE = os.path.join(ROOT, "reports", "published", "phase3_evidence")
FOLDER = "analysis_A1__ba3f93a4a343"
FAILURES = []


def read_csv(path):
    rows = []
    with open(path, newline="") as handle:
        for row in csv.DictReader(handle):
            rows.append(row)
    return rows


def table(experiment, name):
    return read_csv(os.path.join(RUN_ROOT, "official", experiment, FOLDER, experiment + "_" + name + ".csv"))


def check(name, expected, observed):
    status = "OK  "
    if expected != observed:
        status = "FAIL"
        FAILURES.append(name)
    print(status, name, "| review:", expected, "| project data:", observed)


def binomial_cdf(k, n, p):
    total = 0.0
    for i in range(k + 1):
        total = total + math.comb(n, i) * (p ** i) * ((1.0 - p) ** (n - i))
    return total


def bisect(function, low, high):
    for step in range(200):
        middle = (low + high) / 2.0
        if function(middle) > 0.0:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def clopper_pearson(k, n):
    lower = 0.0
    if k > 0:
        lower = bisect(lower_gap(k, n), 0.0, k / n)
    upper = 1.0
    if k < n:
        upper = bisect(upper_gap(k, n), k / n, 1.0)
    return [round(100.0 * lower, 2), round(100.0 * upper, 2)]


def lower_gap(k, n):
    def gap(p):
        return 0.025 - (1.0 - binomial_cdf(k - 1, n, p))
    return gap


def upper_gap(k, n):
    def gap(p):
        return binomial_cdf(k, n, p) - 0.025
    return gap


def count_status(rows):
    counts = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    return counts


def find_primary(rows, method, beta, reading, gamma):
    for row in rows:
        if row["run_label"].startswith("PRIMARY") and row["method"] == method and row["beta_mode"] == beta and row["gamma_mode"] == reading and float(row["gamma"]) == gamma:
            return row
    raise ValueError("no such cell")


def main():
    print("Project cross-check of independent reviews R3 and R3-M. Uses the project's copies of the official tables and mechanism CSVs.")
    tables = 0
    for experiment in ["E1", "E2", "A29"]:
        folder = os.path.join(RUN_ROOT, "official", experiment, FOLDER)
        with open(os.path.join(folder, "summary_manifest.json")) as handle:
            manifest = json.load(handle)
        for name in manifest["tables"]:
            with open(os.path.join(folder, name), "rb") as handle:
                digest = hashlib.sha256(handle.read()).hexdigest()
            if digest != manifest["tables"][name]:
                FAILURES.append(name)
            tables = tables + 1
    check("R3 2: official CSV tables matching manifests", 13, tables)
    e1 = table("E1", "cells")
    e2 = table("E2", "cells")
    a29 = table("A29", "cells")
    check("R3 2: cells and trials", [31, 3100, 490, 49000, 3, 90], [len(e1), sum_int(e1, "trials_found"), len(e2), sum_int(e2, "trials_found"), len(a29), sum_int(a29, "trials_found")])
    check("R3 2: E1 paired-FPR rows", 72, len(table("E1", "paired_fpr")))
    check("R3 2: E2 paired-FPR rows", 1200, len(table("E2", "paired_fpr")))
    for experiment in [["E1", 31, 93], ["E2", 490, 2090], ["A29", 3, 9]]:
        rows = table(experiment[0], "scoring_windows")
        primary = 0
        secondary = 0
        for row in rows:
            if row["scoring_role"] == "PRIMARY":
                primary = primary + 1
            else:
                secondary = secondary + 1
        check("R3 2: " + experiment[0] + " scoring-window rows primary/secondary", [experiment[1], experiment[2]], [primary, secondary])
    check("R3 2: E1 paired TtD statuses", {"COMPLETE_COMPARABLE": 28, "CONDITIONAL_NON_COMPARABLE": 4, "NOT_COMPARABLE": 4}, count_status(table("E1", "paired_ttd")))
    check("R3 2: E2 paired TtD statuses", {"COMPLETE_COMPARABLE": 272, "CONDITIONAL_NON_COMPARABLE": 48, "NOT_COMPARABLE": 40}, count_status(table("E2", "paired_ttd")))
    raw = find_primary(e2, "aewma", "raw", "std", 5)
    normalized = find_primary(e2, "aewma", "normalized", "std", 5)
    static = find_primary(e2, "static", "not_applicable", "std", 5)
    check("R3 2.2: SD x 5 pooled flags raw / normalized / static", ["102", "1258", "0"], [raw["fpr_event_total_ever_count"], normalized["fpr_event_total_ever_count"], static["fpr_event_total_ever_count"]])
    check("R3 2.2: exact interval, 6 of 100", [2.23, 12.6], clopper_pearson(6, 100))
    check("R3 2.2: exact interval, 74 of 100", [64.27, 82.26], clopper_pearson(74, 100))
    check("R3 2.2: two-sided sign test, 6 discordant", 0.03125, 2.0 * 0.5 ** 6)
    check("R3 2.3: static singleton fraction of rounds, rounded", "0.948", format(float(static["frac_rounds_singleton_mis_mean"]), ".3f"))
    check("R3 2.3: self-excluded static SD x 5 FPR", "5.88235", format(find_self_excluded(e2), ".5f"))
    audits = {}
    for row in a29:
        audits[row["run_label"] + ":" + row["beta_mode"]] = [row["audit_total_certified_rounds"], row["audit_total_size_equal_rounds"], row["audit_total_size_mismatch_rounds"], row["audit_total_membership_differs_rounds"]]
    check("R3 3: A29 named raw beta", ["4200", "4200", "0", "23"], audits["AUDIT-A29-NAMED:raw"])
    check("R3 3: A29 normalized beta", ["4200", "4200", "0", "0"], audits["AUDIT-EXTRA:normalized"])
    check("R3 3: A29 static", ["4200", "4197", "3", "45"], audits["AUDIT-EXTRA:not_applicable"])
    level = read_csv(os.path.join(EVIDENCE, "mechanism", "E2_run_level_flagging_by_cell.csv"))
    all_flagged = 0
    partly = 0
    cells = 0
    disagreements = 0
    official = {}
    for row in e2:
        official[row["cell_id"]] = row
    for row in level:
        if row["method"] == "aewma":
            cells = cells + 1
            all_flagged = all_flagged + int(row["runs_all_flagged"])
            partly = partly + int(row["runs_partly_flagged"])
            pooled = int(official[row["cell_id"]]["fpr_event_total_ever_count"])
            if int(row["runs_all_flagged"]) * int(row["honest_denominator"]) != pooled:
                disagreements = disagreements + 1
    check("R3 4 and R3-M 2: AEWMA cells, all-flagged runs, partial runs", [310, 1148, 0], [cells, all_flagged, partly])
    check("R3-M 2: AEWMA cells whose pooled count differs from all-flagged x denominator", 0, disagreements)
    primary_normalized = None
    for row in level:
        if row["cell_id"] == normalized["cell_id"]:
            primary_normalized = row
    check("R3-M 3: normalized SD x 5, all flagged / present / present without flag", ["74", "80", "6"], [primary_normalized["runs_all_flagged"], primary_normalized["runs_attacker_in_consensus_after_switch"], primary_normalized["runs_attacker_in_consensus_without_flag"]])
    margins = read_csv(os.path.join(EVIDENCE, "mechanism", "E1_detection_margins.csv"))
    check("R3-M 6: E1 attacker average weight at round 100", ["1.1955", "0.1638", "8.7939"], [format(float(margins[0]["attacker_average_weight_round_100_mean"]), ".4f"), format(float(margins[1]["attacker_average_weight_round_100_mean"]), ".4f"), format(float(margins[2]["attacker_average_weight_round_100_mean"]), ".4f")])
    print("failures:", len(FAILURES))
    for failure in FAILURES:
        print(" ", failure)


def sum_int(rows, field):
    total = 0
    for row in rows:
        total = total + int(row[field])
    return total


def find_self_excluded(rows):
    for row in rows:
        if row["method"] == "static" and row["trust_average"] == "self_excluded" and row["gamma_mode"] == "std" and float(row["gamma"]) == 5:
            return float(row["fpr_event_ever_pct_mean"])
    raise ValueError("no such cell")


if __name__ == "__main__":
    main()
