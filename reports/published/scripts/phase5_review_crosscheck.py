import csv
import gzip
import hashlib
import json
import math
import os
import stat
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import phase3_review_crosscheck as tools

ROOT = tools.ROOT
RUN_ROOT = os.path.join(ROOT, "results", "published", "journal_R2_phase5")
EVIDENCE = os.path.join(ROOT, "reports", "published", "phase5_evidence")
OUT = os.path.join(EVIDENCE, "review_response")
REPORT = os.path.join(ROOT, "reports", "published", "PHASE5_RESULTS.md")
ARCHIVE = "/Users/kashvi/Desktop/dtd_snapshots/phase5_journal_R2_phase5_20261105"
FOLDER = "analysis_A1__ba3f93a4a343"
RAW_SOURCE = "563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839"
ANALYSIS = "ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254"
COMMIT = "e5e63b24ae3e83a84b75b7bc7e5522835c3ac1ae"
T_QUANTILE = {50: 2.009575234489209, 100: 1.984216951835775}
PERCENT_METRICS = ["ever_pct", "end_pct", "node_round_pct", "fresh_pct", "conditional_pct", "honest_stake_lost_window_pct", "honest_stake_lost_cumulative_pct"]
FAILURES = []
DIFFERENCES = []


def official(experiment, name):
    return tools.read_csv(os.path.join(RUN_ROOT, "official", experiment, FOLDER, experiment + "_" + name + ".csv"))


def check(name, expected, observed):
    status = "OK  "
    if expected != observed:
        status = "FAIL"
        FAILURES.append(name)
    print(status, name, "| review:", expected, "| project data:", observed)


def difference(name, review_value, project_value, note):
    DIFFERENCES.append(name)
    print("DIFF", name, "| review:", review_value, "| project data:", project_value, "|", note)


def info(name, value):
    print("INFO", name, "|", value)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(partial_reader(handle), b""):
            digest.update(block)
    return digest.hexdigest()


def partial_reader(handle):
    def reader():
        return handle.read(1048576)
    return reader


def find(cells, **fields):
    found = []
    for row in cells:
        keep = True
        for key in fields:
            if row[key] != str(fields[key]):
                keep = False
        if keep:
            found.append(row)
    return found


def primary_cell(cells, n, method, beta_mode, gamma_mode, gamma_empty):
    for row in cells:
        if not row["run_label"].startswith("PRIMARY-BY-PROVENANCE") or row["attacker_state"] != "active":
            continue
        if row["N"] != str(n) or row["method"] != method or row["beta_mode"] != beta_mode:
            continue
        if gamma_empty and row["gamma"] != "":
            continue
        if not gamma_empty and (row["gamma"] == "" or row["gamma_mode"] != gamma_mode):
            continue
        return row
    raise ValueError("no primary cell")


def load_records(experiment, cell_id):
    folder = os.path.join(RUN_ROOT, "raw_trials", experiment, cell_id)
    loaded = []
    for name in sorted(os.listdir(folder)):
        if name.startswith("seed_"):
            with gzip.open(os.path.join(folder, name), "rt", encoding="utf-8") as handle:
                loaded.append(json.load(handle))
    return loaded


def recompute_t(cells):
    checked = 0
    bad = []
    for row in cells:
        for column in row:
            if not column.endswith("_ci_low"):
                continue
            stem = column[:-len("_ci_low")]
            if row[column] == "" or row[stem + "_n"] == "":
                continue
            n = int(row[stem + "_n"])
            if n not in T_QUANTILE:
                continue
            half = T_QUANTILE[n] * float(row[stem + "_sd"]) / math.sqrt(n)
            mean = float(row[stem + "_mean"])
            checked = checked + 1
            if abs(mean - half - float(row[column])) > 1e-6 or abs(mean + half - float(row[stem + "_ci_high"])) > 1e-6:
                bad.append(row["cell_id"] + ":" + stem)
    return {"checked": checked, "bad": bad}


def out_of_range(cells):
    ever = []
    any_metric = {}
    for row in cells:
        prefix = "fpr_" + row["primary_window"] + "_"
        for metric in PERCENT_METRICS:
            low = row.get(prefix + metric + "_ci_low", "")
            if low == "":
                continue
            if float(low) < 0.0 or float(row[prefix + metric + "_ci_high"]) > 100.0:
                if row["cell_id"] not in any_metric:
                    any_metric[row["cell_id"]] = []
                any_metric[row["cell_id"]].append(metric)
                if metric == "ever_pct":
                    ever.append(row["cell_id"])
    return {"ever": ever, "any": any_metric}


def main():
    os.makedirs(OUT, exist_ok=True)
    cells = {}
    records_total = {}
    print("R5 cross-check. Project-generated; this is the project checking its own copies, not independent verification.")
    print("")
    print("== Sec. 2 integrity ==")
    manifests = {}
    for experiment in ["E5", "E6"]:
        cells[experiment] = official(experiment, "cells")
        folder = os.path.join(RUN_ROOT, "official", experiment, FOLDER)
        with open(os.path.join(folder, "summary_manifest.json")) as handle:
            manifests[experiment] = json.load(handle)
        matched = 0
        for name in sorted(os.listdir(folder)):
            if not name.endswith(".csv"):
                continue
            with open(os.path.join(folder, name), "rb") as live:
                live_hash = hashlib.sha256(live.read()).hexdigest()
            copy_hash = sha256_file(os.path.join(EVIDENCE, "official", experiment, name))
            if live_hash == copy_hash and manifest_hash(manifests[experiment], name) == live_hash:
                matched = matched + 1
        check(experiment + " CSV hashes, manifest = run folder = evidence copy", 5, matched)
        total = 0
        for row in cells[experiment]:
            total = total + int(row["trials_found"])
        records_total[experiment] = total
    check("E5 registered cells", 120, len(cells["E5"]))
    check("E5 records", 6000, records_total["E5"])
    check("E6 registered cells", 27, len(cells["E6"]))
    check("E6 records", 2700, records_total["E6"])
    for experiment in ["E5", "E6"]:
        hashes = set()
        status = set()
        for row in cells[experiment]:
            hashes.add((row["source_hash"], row["analysis_hash"], row["pdf_sha256"], row["registry_version"], row["analysis_version"]))
            status.add(row["validation_status"])
        check(experiment + " one code, analysis, PDF and registry identity", 1, len(hashes))
        check(experiment + " source hash", RAW_SOURCE, list(hashes)[0][0])
        check(experiment + " analysis hash", ANALYSIS, list(hashes)[0][1])
        check(experiment + " all cells official validated", ["OFFICIAL — VALIDATED COMPLETE"], sorted(status))
    t_total = 0
    for experiment in ["E5", "E6"]:
        result = recompute_t(cells[experiment])
        t_total = t_total + result["checked"]
        check(experiment + " t-interval recomputations disagreeing", [], result["bad"])
    info("t-intervals recomputed here across every interval column with n = 50 or 100", str(t_total) + "; R5's 1,419 has its own scope, and its script is not in this repository")
    report_text = open(REPORT, encoding="utf-8").read()
    appendix = report_text[report_text.index("## Appendix"):]
    seen = 0
    for experiment in ["E5", "E6"]:
        for row in cells[experiment]:
            if row["cell_id"] in appendix:
                seen = seen + 1
    check("Report appendix contains every cell", 147, seen)
    comparison = tools.read_csv(os.path.join(EVIDENCE, "published_target_comparison.csv"))
    check("Paper-target comparison rows", 41, len(comparison))
    for experiment in ["E5", "E6"]:
        windows = official(experiment, "scoring_windows")
        primary_rows = {}
        for row in windows:
            if row["scoring_role"].startswith("PRIMARY"):
                primary_rows[row["cell_id"]] = primary_rows.get(row["cell_id"], 0) + 1
        expected = 0
        wrong = 0
        for row in cells[experiment]:
            if row["cell_id"] in primary_rows:
                expected = expected + 1
                if primary_rows[row["cell_id"]] != 1:
                    wrong = wrong + 1
        check(experiment + " cells with more than one primary scoring row", 0, wrong)
        info(experiment + " scoring roles", str(count_field(windows, "scoring_role")) + "; cells with a primary row " + str(expected))
    pytest_tail = open(os.path.join(EVIDENCE, "logs", "pytest_final.txt")).read().strip().splitlines()[-1]
    check("Final regression log says 462 passed", True, "462 passed" in pytest_tail)
    verify_log = open(os.path.join(EVIDENCE, "logs", "phase5_verify.log")).read()
    rerun_log = open(os.path.join(EVIDENCE, "logs", "phase5_rerun.log")).read()
    check("Verify log covers E5 and E6", 2, verify_log.count("verified "))
    check("Rerun log reports identical for E5 and E6", 2, rerun_log.count("identical "))

    print("")
    print("== Sec. 2 raw records (every one read here; the review could not) ==")
    raw_problems = []
    raw_count = 0
    raw_fpr_mismatch = []
    flagged_runs = {}
    all_records = {}
    for experiment in ["E5", "E6"]:
        for row in cells[experiment]:
            loaded = load_records(experiment, row["cell_id"])
            all_records[row["cell_id"]] = loaded
            ever = 0
            for record in loaded:
                raw_count = raw_count + 1
                provenance = record["provenance"]
                if provenance["git_commit_at_run"] != COMMIT or provenance["git_dirty_at_run"] is not False or provenance["key"]["source_hash"] != RAW_SOURCE:
                    raw_problems.append(row["cell_id"] + "/" + str(provenance["seed"]))
                block = record["fpr"][row["primary_window"]]
                ever = ever + block["ever_count"]
                if block["ever_count"] > 0 and row["method"] == "aewma" and experiment == "E5":
                    flagged_runs[(row["cell_id"], provenance["seed"])] = True
            official_ever = int(row["fpr_" + row["primary_window"] + "_total_ever_count"])
            if ever != official_ever:
                raw_fpr_mismatch.append(row["cell_id"])
    check("Raw records read", 8700, raw_count)
    check("Records with wrong commit, dirty flag or source hash", [], raw_problems)
    check("Cells whose raw honest flags differ from the official numerator", [], raw_fpr_mismatch)

    print("")
    print("== Sec. 2 E5 TtD and FPR tables ==")
    e5 = cells["E5"]
    ttd_table = [[10, 2, 1.00, 14.65, 8.05], [20, 3, 1.00, 12.03, 8.02], [50, 8, 1.00, 12.00, 8.01], [100, 15, 1.00, 12.00, 8.02]]
    for entry in ttd_table:
        n = entry[0]
        raw = primary_cell(e5, n, "aewma", "raw", "", True)
        normalized = primary_cell(e5, n, "aewma", "normalized", "", True)
        static = primary_cell(e5, n, "static", "not_applicable", "", True)
        check("E5 attackers at N=" + str(n), entry[1], int(raw["n_attackers"]))
        check("E5 raw TtD N=" + str(n), entry[2], round(float(raw["fresh_ttd_run_mean_mean"]), 2))
        check("E5 normalized TtD N=" + str(n), entry[3], round(float(normalized["fresh_ttd_run_mean_mean"]), 2))
        static_mean = float(static["fresh_ttd_run_mean_mean"])
        if round(static_mean, 2) != entry[4]:
            difference("E5 static TtD N=" + str(n), entry[4], static["fresh_ttd_run_mean_mean"], "official mean rounds to " + str(round(static_mean, 2)))
        else:
            check("E5 static TtD N=" + str(n), entry[4], round(static_mean, 2))
    fpr_table = [[10, "264/400", "256/400"], [20, "17/850", "646/850"], [50, "0/2100", "2016/2100"], [100, "0/4250", "4165/4250"]]
    for entry in fpr_table:
        n = entry[0]
        raw = primary_cell(e5, n, "aewma", "raw", "std", False)
        normalized = primary_cell(e5, n, "aewma", "normalized", "std", False)
        static = primary_cell(e5, n, "static", "not_applicable", "std", False)
        check("E5 raw SD FPR N=" + str(n), entry[1], fraction(raw))
        check("E5 normalized SD FPR N=" + str(n), entry[2], fraction(normalized))
        check("E5 static SD FPR flags N=" + str(n), "0", fraction(static).split("/")[0])
    variance_flags = 0
    variance_cells = 0
    for row in e5:
        if row["run_label"].startswith("PRIMARY-BY-PROVENANCE") and row["gamma_mode"] == "variance" and row["gamma"] != "" and row["attacker_state"] == "active":
            variance_cells = variance_cells + 1
            variance_flags = variance_flags + int(row["fpr_" + row["primary_window"] + "_total_ever_count"])
    check("E5 primary 5× variance cells, total honest flags", 0, variance_flags)
    info("E5 primary 5× variance cells", variance_cells)
    check("Attacker share at N=10 %", 20.0, 100.0 * 2 / 10)
    check("Attacker share at N=50 %", 16.0, 100.0 * 8 / 50)
    paired_e5 = official("E5", "paired_fpr")
    check("E5 paired FPR rows", 320, len(paired_e5))
    check("E5 paired FPR statuses", {"UNDEFINED_ZERO_COMPARATOR": 320}, count_field(paired_e5, "improvement_status"))
    filled = 0
    for row in paired_e5:
        if row["improvement_pct"] != "":
            filled = filled + 1
    check("E5 paired FPR rows carrying a numeric improvement", 0, filled)
    check("Exact 95% upper limit for 0/50 %", 7.11, tools.clopper_pearson(0, 50)[1])
    check("Exact 95% upper limit for 1/50 %", [0.05, 10.65], tools.clopper_pearson(1, 50))
    paired_ttd_e5 = official("E5", "paired_ttd")
    check("E5 paired TtD statuses", {"COMPLETE_COMPARABLE": 96}, count_field(paired_ttd_e5, "status"))

    print("")
    print("== Sec. 2, 3.1 interval precision: five versus six ==")
    e5_range = out_of_range(e5)
    e6_range = out_of_range(cells["E6"])
    check("E5 cells with out-of-range primary ever-FPR t-interval", 5, len(e5_range["ever"]))
    check("E5 cells with an out-of-range t-interval in any primary percentage metric", 6, len(e5_range["any"]))
    sixth = []
    for cell_id in e5_range["any"]:
        if cell_id not in e5_range["ever"]:
            sixth.append(cell_id)
    check("The sixth E5 cell", ["E5-ba4f26d737"], sixth)
    for cell_id in sorted(e5_range["any"]):
        info("E5 out-of-range metrics " + cell_id, ",".join(e5_range["any"][cell_id]) + " | label " + find(e5, cell_id=cell_id)[0]["run_label"] + " | N " + find(e5, cell_id=cell_id)[0]["N"] + " |A| " + find(e5, cell_id=cell_id)[0]["n_attackers"])
    check("E6 cells with an out-of-range ever-FPR t-interval", [], e6_range["ever"])
    info("E6 cells with an out-of-range t-interval in any primary percentage metric", sorted(e6_range["any"].keys()))
    write_intervals(e5, e5_range["any"], all_records)

    print("")
    print("== Sec. 2 consensus-capture count ==")
    equivalents = 0
    for row in e5:
        if row["method"] == "aewma" and row["attacker_state"] == "active":
            block = "fpr_" + row["primary_window"] + "_total_"
            if int(row[block + "ever_count"]) > 0:
                per_run = int(row[block + "denominator"]) // int(row["trials_found"])
                equivalents = equivalents + int(row[block + "ever_count"]) // per_run
    check("Official numerators / honest per run, AEWMA active cells", 338, equivalents)
    audit_seen = {}
    with gzip.open(os.path.join(EVIDENCE, "derived", "E5_capture_audit_flagged_runs.csv.gz"), "rt") as handle:
        for row in csv.DictReader(handle):
            audit_seen[(row["cell_id"], int(row["seed"]))] = row
    check("Audit run list equals runs flagged in raw records", sorted(flagged_runs.keys()), sorted(audit_seen.keys()))
    every_round = 0
    first_all = 0
    for key in audit_seen:
        row = audit_seen[key]
        if row["flag_rounds_set_only_attackers"] == row["honest_flag_rounds"] and row["flag_rounds_set_mixed"] == "0" and row["flag_rounds_set_no_attackers"] == "0":
            every_round = every_round + 1
        if row["honest_flagged_at_first_flag"] == row["honest_denominator"]:
            first_all = first_all + 1
    check("Audit rows: every flag round attackers-only", 338, every_round)
    check("Audit rows: all honest flagged at first flag", 338, first_all)
    info("Round-level causal claim", "not re-derived here beyond the run list and the audit's own replay equality; label stays PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED")

    print("")
    print("== Sec. 2 E6 ==")
    e6 = cells["E6"]
    e6_table = [[3, 1.00, 12.03, 8.04], [5, 1.78, 14.96, 8.04], [7, 2.00, 16.00, 8.03]]
    for entry in e6_table:
        for method, beta, target in [["aewma", "raw", entry[1]], ["aewma", "normalized", entry[2]], ["static", "not_applicable", entry[3]]]:
            row = find(e6, n_attackers=entry[0], method=method, beta_mode=beta, identity_policy="highest")[0]
            check("E6 TtD |A|=" + str(entry[0]) + " " + method + " " + beta, target, round(float(row["fresh_ttd_run_mean_mean"]), 2))
            check("E6 highest-ID honest flags |A|=" + str(entry[0]) + " " + method + " " + beta, 0, int(row["fpr_post_switch_total_ever_count"]))
    raw7 = find(e6, n_attackers=7, method="aewma", beta_mode="raw", identity_policy="highest")[0]
    norm7 = find(e6, n_attackers=7, method="aewma", beta_mode="normalized", identity_policy="highest")[0]
    static7 = find(e6, n_attackers=7, method="static", identity_policy="highest")[0]
    reduction_raw = 100.0 * (float(static7["fresh_ttd_run_mean_mean"]) - float(raw7["fresh_ttd_run_mean_mean"])) / float(static7["fresh_ttd_run_mean_mean"])
    reduction_norm = 100.0 * (float(static7["fresh_ttd_run_mean_mean"]) - float(norm7["fresh_ttd_run_mean_mean"])) / float(static7["fresh_ttd_run_mean_mean"])
    check("Reduction at |A|=7, raw β %", 75.1, round(reduction_raw, 1))
    info("Reduction at |A|=7, normalized β % (unrounded)", reduction_norm)
    difference("Reduction at |A|=7, normalized β, one decimal", "about −99.2", round(reduction_norm, 1), "−99.2528 rounds to −99.3; Report Sec. 1 and 6 also say −99.2 while its Sec. 4.1 says −99.3; erratum")
    identity_table = {3: [0, 19, 100], 5: [0, 29, 100], 7: [0, 42, 100]}
    policies = ["highest", "random", "lowest"]
    for attackers in identity_table:
        for index in range(3):
            row = find(e6, n_attackers=attackers, method="static", identity_policy=policies[index])[0]
            check("E6 static ever-FPR |A|=" + str(attackers) + " " + policies[index], float(identity_table[attackers][index]), float(row["fpr_post_switch_ever_pct_mean"]))
    degenerate_all = True
    singleton = []
    for row in find(e6, method="static", identity_policy="highest"):
        if row["baseline_graph_degenerate_runs"] != row["trials_found"]:
            degenerate_all = False
        singleton.append(round(float(row["frac_rounds_singleton_mis_mean"]), 3))
    check("E6 primary static runs all baseline-degenerate", True, degenerate_all)
    check("E6 primary static singleton fraction", [0.948, 0.948, 0.948], singleton)
    paired_ttd_e6 = official("E6", "paired_ttd")
    statuses = count_field(paired_ttd_e6, "status")
    info("E6 paired TtD statuses", statuses)
    leaks = 0
    for row in paired_ttd_e6:
        if row["status"] != "COMPLETE_COMPARABLE" and row["paper_style_reduction_pct"] != "":
            leaks = leaks + 1
    check("Non-complete E6 paired rows carrying a paper-style reduction", 0, leaks)
    detected = {"complete": 0, "partial": 0, "none": 0, "preflag": 0, "censored": 0}
    for row in e6:
        detected["complete"] = detected["complete"] + int(row["runs_status_complete"])
        detected["partial"] = detected["partial"] + int(row["runs_status_partial_censored"])
        detected["none"] = detected["none"] + int(row["runs_status_none_eligible"])
        detected["preflag"] = detected["preflag"] + int(row["total_preflag_any_count"])
        detected["censored"] = detected["censored"] + int(row["total_censored_count"])
    info("E6 run status across 27 cells", detected)

    print("")
    print("== Sec. 3 mechanism, timing and exact MIS ==")
    check("Pairwise updates at N=100", 4950, 100 * 99 // 2)
    profile = tools.read_csv(os.path.join(EVIDENCE, "derived", "timing_profile_by_N.csv"))
    info("Timing profile columns", list(profile[0].keys()))
    slope = slope_of(profile, "aewma")
    check("AEWMA whole-round log-log slope recomputed from the profile, against the report's seconds-per-run slope 1.01, two decimals near", True, abs(slope["whole"] - 1.0) < 0.2)
    info("AEWMA whole-round slope from the profile (µs per round)", slope["whole"])
    info("AEWMA greedy MIS slope from the profile", slope["mis"])
    info("Greedy MIS share at N=100 %", slope["share"])
    check("Greedy MIS share rounds to 88%", 88, round(slope["share"]))
    solvers = set()
    audits = set()
    for experiment in ["E5", "E6"]:
        for row in cells[experiment]:
            solvers.add(row["mis_solver"])
            audits.add(row["audit_exact"])
    check("Phase 5 cells: MIS solver", ["greedy"], sorted(solvers))
    check("Phase 5 cells: exact audit flag", ["False"], sorted(audits))
    theta = set()
    noise = set()
    for experiment in ["E5", "E6"]:
        for row in cells[experiment]:
            theta.add(row["theta_multiplier"])
            noise.add(row["attack_noise"])
    check("Phase 5 cells: θ multiplier values (no θ factor)", ["3.0"], sorted(theta))
    check("Phase 5 cells: attack noise values (no noise factor)", ["none"], sorted(noise))

    print("")
    print("== Sec. 2 paired intervals from per-seed raw records (the review could not do this) ==")
    for experiment in ["E5", "E6"]:
        outcome = recompute_paired(official(experiment, "paired_fpr"), official(experiment, "paired_ttd"), all_records)
        check(experiment + " paired FPR intervals disagreeing with raw per-seed recomputation", [], outcome["fpr_bad"])
        check(experiment + " paired TtD intervals disagreeing with raw per-seed recomputation", [], outcome["ttd_bad"])
        info(experiment + " paired intervals recomputed", "FPR " + str(outcome["fpr_checked"]) + ", complete TtD " + str(outcome["ttd_checked"]))

    print("")
    print("== Sec. 3.7 preservation ==")
    sums = os.path.join(ARCHIVE, "SHA256SUMS")
    tar_hash = sha256_file(os.path.join(ARCHIVE, "journal_R2_phase5.tar"))
    check("Archive SHA-256", "0c7e458325c225958c4f6d5fc4237172747947e92d4a4b1418a738546d54fdbe", tar_hash)
    check("Archive hash is in SHA256SUMS", True, tar_hash in open(sums).read())
    check("Archive file is read-only", 0, stat.S_IMODE(os.stat(os.path.join(ARCHIVE, "journal_R2_phase5.tar")).st_mode) & 0o222)
    writable = 0
    for base, folders, names in os.walk(RUN_ROOT):
        for name in names:
            if stat.S_IMODE(os.stat(os.path.join(base, name)).st_mode) & 0o222:
                writable = writable + 1
    check("Writable files in the raw run folder", 0, writable)
    check("Report hash unchanged", "eb8c21f8812a2c3c1a1d664913d18bae27c9160e0e31456f1850e382f05733a2", sha256_file(REPORT))
    info("Off-device copy", "none verified; see RAW_ARCHIVE_STATUS.md")
    print("")
    print("failures:", len(FAILURES), FAILURES)
    print("differences needing a written response:", len(DIFFERENCES), DIFFERENCES)


def by_seed(records):
    mapping = {}
    for record in records:
        mapping[record["provenance"]["seed"]] = record
    return mapping


def paired_interval(differences):
    n = len(differences)
    mean = sum(differences) / n
    total = 0.0
    for value in differences:
        total = total + (value - mean) * (value - mean)
    half = T_QUANTILE[n] * math.sqrt(total / (n - 1)) / math.sqrt(n)
    return [mean - half, mean + half]


def run_ttd(record):
    values = []
    for attacker in record["detection"]["attackers"]:
        values.append(attacker["fresh_ttd"])
    return sum(values) / len(values)


def recompute_paired(paired_fpr, paired_ttd, all_records):
    outcome = {"fpr_bad": [], "ttd_bad": [], "fpr_checked": 0, "ttd_checked": 0}
    for row in paired_fpr:
        if row["paired_ci_low"] == "":
            continue
        aewma = by_seed(all_records[row["aewma_cell"]])
        static = by_seed(all_records[row["static_cell"]])
        differences = []
        for seed in sorted(aewma):
            metric = row["metric"].split(":")[1]
            differences.append(aewma[seed]["fpr"][row["scoring_window"]][metric] - static[seed]["fpr"][row["scoring_window"]][metric])
        interval = paired_interval(differences)
        outcome["fpr_checked"] = outcome["fpr_checked"] + 1
        if abs(interval[0] - float(row["paired_ci_low"])) > 1e-6 or abs(interval[1] - float(row["paired_ci_high"])) > 1e-6:
            outcome["fpr_bad"].append(row["aewma_cell"] + ":" + row["metric"] + ":" + row["scoring_window"])
    for row in paired_ttd:
        if row["status"] != "COMPLETE_COMPARABLE":
            continue
        aewma = by_seed(all_records[row["aewma_cell"]])
        static = by_seed(all_records[row["static_cell"]])
        differences = []
        for seed in sorted(aewma):
            differences.append(run_ttd(aewma[seed]) - run_ttd(static[seed]))
        interval = paired_interval(differences)
        outcome["ttd_checked"] = outcome["ttd_checked"] + 1
        if abs(interval[0] - float(row["complete_paired_ci_low"])) > 1e-6 or abs(interval[1] - float(row["complete_paired_ci_high"])) > 1e-6:
            outcome["ttd_bad"].append(row["aewma_cell"])
    return outcome


def count_field(rows, field):
    counts = {}
    for row in rows:
        counts[row[field]] = counts.get(row[field], 0) + 1
    return counts


def manifest_hash(manifest, name):
    found = find_value(manifest["tables"], name)
    return found


def find_value(value, name):
    if isinstance(value, dict):
        for key in value:
            if key == name and isinstance(value[key], str):
                return value[key]
            if key == name and isinstance(value[key], dict):
                for inner in value[key]:
                    if inner in ["sha256", "hash"]:
                        return value[key][inner]
            inner_value = find_value(value[key], name)
            if inner_value is not None:
                return inner_value
    if isinstance(value, list):
        for item in value:
            inner_value = find_value(item, name)
            if inner_value is not None:
                return inner_value
    return None


def fraction(row):
    prefix = "fpr_" + row["primary_window"] + "_total_"
    return row[prefix + "ever_count"] + "/" + row[prefix + "denominator"]


def write_intervals(cells, flagged, all_records):
    rows = []
    for row in cells:
        if row["cell_id"] not in flagged:
            continue
        prefix = "fpr_" + row["primary_window"] + "_"
        for metric in flagged[row["cell_id"]]:
            count_field = metric.replace("_pct", "_count")
            affected = 0
            total = 0
            for record in all_records[row["cell_id"]]:
                block = record["fpr"][row["primary_window"]]
                total = total + 1
                if count_field in block and block[count_field] > 0:
                    affected = affected + 1
                if count_field not in block and block[metric] > 0.0:
                    affected = affected + 1
            exact = tools.clopper_pearson(affected, total)
            entry = {}
            entry["cell_id"] = row["cell_id"]
            entry["N"] = row["N"]
            entry["beta_mode"] = row["beta_mode"]
            entry["metric"] = metric
            entry["role"] = "SECONDARY"
            if metric == "ever_pct":
                entry["role"] = "PRIMARY EVER-FPR"
            entry["mean_pct"] = row[prefix + metric + "_mean"]
            entry["frozen_t_ci_low"] = row[prefix + metric + "_ci_low"]
            entry["frozen_t_ci_high"] = row[prefix + metric + "_ci_high"]
            entry["runs_with_nonzero_metric"] = affected
            entry["runs"] = total
            entry["posthoc_exact_low_pct"] = exact[0]
            entry["posthoc_exact_high_pct"] = exact[1]
            entry["label"] = "POST-HOC SUPPLEMENTARY; interval on the chance of a run having a nonzero value of this metric; does not replace the frozen t-interval"
            rows.append(entry)
            print("INFO post-hoc", entry["cell_id"], metric, "mean", entry["mean_pct"], "t", entry["frozen_t_ci_low"], entry["frozen_t_ci_high"], "runs", affected, "/", total, "exact", exact)
    with open(os.path.join(OUT, "fpr_bounded_intervals_posthoc.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        for entry in rows:
            writer.writerow(entry)


def slope_of(profile, method):
    points = []
    mis = []
    share = None
    for row in profile:
        if row["method"] != method:
            continue
        whole = float(row["microseconds_per_round"])
        greedy = float(row["microseconds_per_round__greedy_MIS"])
        points.append([math.log(float(row["N"])), math.log(whole)])
        mis.append([math.log(float(row["N"])), math.log(greedy)])
        if row["N"] == "100":
            share = 100.0 * greedy / whole
    return {"whole": least_squares(points), "mis": least_squares(mis), "share": share}


def least_squares(points):
    x_total = 0.0
    y_total = 0.0
    for point in points:
        x_total = x_total + point[0]
        y_total = y_total + point[1]
    x_mean = x_total / len(points)
    y_mean = y_total / len(points)
    top = 0.0
    bottom = 0.0
    for point in points:
        top = top + (point[0] - x_mean) * (point[1] - y_mean)
        bottom = bottom + (point[0] - x_mean) * (point[0] - x_mean)
    return top / bottom


if __name__ == "__main__":
    main()
