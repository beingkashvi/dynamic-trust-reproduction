import csv
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RUN_ROOT = os.path.join(ROOT, "results", "published", "journal_R2")
EVIDENCE = os.path.join(ROOT, "reports", "published", "phase3_evidence")
TEMPLATE = os.path.join(ROOT, "reports", "published", "scripts", "phase3_results_template.md")
TARGET = os.path.join(ROOT, "reports", "published", "PHASE3_RESULTS.md")
FOLDER = "analysis_A1__ba3f93a4a343"
GROUP_ORDER = ["PRIMARY-BY-PROVENANCE", "MANDATORY-ALTERNATIVE", "SENSITIVITY", "DIAGNOSTIC", "AUDIT"]
WINDOW_ORDER = [["100", "139"], ["75", "85"], ["0", "139"]]
METHODS = [["aewma", "raw", "AEWMA raw β"], ["aewma", "normalized", "AEWMA normalized β"], ["static", "not_applicable", "Static"]]


def verified_table(experiment, name):
    folder = os.path.join(RUN_ROOT, "official", experiment, FOLDER)
    with open(os.path.join(folder, "summary_manifest.json")) as handle:
        manifest = json.load(handle)
    filename = experiment + "_" + name + ".csv"
    with open(os.path.join(folder, filename), "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != manifest["tables"][filename]:
        raise ValueError(filename + " does not match its manifest")
    rows = []
    with open(os.path.join(folder, filename), newline="") as handle:
        for row in csv.DictReader(handle):
            rows.append(row)
    return rows


def evidence_table(name):
    rows = []
    with open(os.path.join(EVIDENCE, "mechanism", name), newline="") as handle:
        for row in csv.DictReader(handle):
            rows.append(row)
    return rows


def number(value, places):
    if value is None or value == "":
        return "–"
    return format(float(value), "." + str(places) + "f")


def stat(row, prefix, places):
    if row.get(prefix + "_mean") in [None, ""]:
        return "–"
    return number(row[prefix + "_mean"], places) + " ± " + number(row[prefix + "_sd"], places)


def interval(row, prefix, places):
    if row.get(prefix + "_ci_low") in [None, ""]:
        return "–"
    return "[" + number(row[prefix + "_ci_low"], places) + ", " + number(row[prefix + "_ci_high"], places) + "]"


def markdown(headers, rows):
    lines = ["| " + " | ".join(headers) + " |"]
    separators = []
    for header in headers:
        separators.append("---")
    lines.append("|" + "|".join(separators) + "|")
    for row in rows:
        cells = []
        for cell in row:
            cells.append(str(cell))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def group_of(row):
    label = row["run_label"]
    for group in GROUP_ORDER:
        if label.startswith(group):
            return group
    return "OTHER"


def method_name(row):
    if row["method"] == "aewma":
        return "AEWMA " + row["beta_mode"] + " β"
    if row["method"] == "static":
        return "Static"
    return "Static time-averaged"


def plain(row):
    return row["theta_policy"] == "shared" and row["theta_multiplier"] == "3.0" and row["identity_policy"] == "highest" and row["trust_average"] == "literal" and row["calibration_source"] == "independent" and row["attack_noise"] == "none" and row["first_malicious_round"] == "100" and row["beta_value"] == "1.0"


def is_method(row, spec):
    return row["method"] == spec[0] and row["beta_mode"] == spec[1]


def status_text(row):
    return row["runs_status_complete"] + " / " + row["runs_status_partial_censored"] + " / " + row["runs_status_none_eligible"]


def e1_primary(cells):
    rows = []
    for row in cells:
        if group_of(row) == "PRIMARY-BY-PROVENANCE":
            rows.append([method_name(row), row["cell_id"], stat(row, "fresh_ttd_run_mean", 2), interval(row, "fresh_ttd_run_mean", 2), row["fresh_ttd_run_mean_n"], status_text(row), number(row["coverage_all_pooled_pct"], 1), row["total_preflag_any_count"] + " / " + row["total_preflag_last_count"], row["total_eligible_count"] + " / " + row["total_detected_fresh_count"] + " / " + row["total_censored_count"], stat(row, "fresh_ttd_per_attacker", 2) + " (n " + row["fresh_ttd_per_attacker_n"] + ")", number(row["fresh_ttd_km_restricted_mean"], 2)])
    return markdown(["Method", "Cell", "TtD mean ± SD", "95% CI", "Runs in TtD", "Complete / partial / none eligible", "Coverage %", "Pre-flag any / last", "Eligible / detected / censored", "Per attacker", "KM mean"], rows)


def e1_fpr(cells):
    rows = []
    for row in cells:
        if group_of(row) == "PRIMARY-BY-PROVENANCE":
            prefix = "fpr_post_switch_"
            rows.append([method_name(row), stat(row, prefix + "ever_pct", 2), interval(row, prefix + "ever_pct", 2), row[prefix + "total_ever_count"] + " / " + row[prefix + "total_denominator"], row[prefix + "total_end_count"], row[prefix + "total_node_round_count"] + " / " + row[prefix + "total_node_round_total"], row[prefix + "total_preexisting_count"], row[prefix + "total_fresh_count"], row["baseline_honest_ever_flagged_total"]])
    return markdown(["Method", "Ever % mean ± SD", "95% CI", "Ever flagged / denominator", "End flagged", "Node-rounds flagged / total", "Pre-existing", "Fresh", "Baseline honest flags"], rows)


def e1_group(cells, group):
    rows = []
    for row in cells:
        if group_of(row) != group:
            continue
        factors = []
        if row["first_malicious_round"] != "100":
            factors.append("F = " + row["first_malicious_round"])
        if row["attack_noise"] != "none":
            factors.append("attack noise")
        if row["identity_policy"] != "highest":
            factors.append(row["identity_policy"] + " IDs")
        if row["trust_average"] != "literal":
            factors.append("self-excluded average")
        if row["calibration_source"] != "independent":
            factors.append("trial-prefix σ_normal")
        if row["theta_policy"] != "shared":
            factors.append("θ " + row["theta_policy"])
        elif row["theta_multiplier"] != "3.0":
            factors.append("θ = " + number(row["theta_multiplier"], 0) + "μ_d")
        rows.append([", ".join(factors), method_name(row), row["cell_id"], stat(row, "fresh_ttd_run_mean", 2), interval(row, "fresh_ttd_run_mean", 2), status_text(row), number(row["coverage_all_pooled_pct"], 1), number(row["fresh_ttd_km_restricted_mean"], 2), stat(row, "fpr_post_switch_ever_pct", 2), row["fpr_post_switch_total_ever_count"] + " / " + row["fpr_post_switch_total_denominator"]])
    return markdown(["Change from primary", "Method", "Cell", "TtD mean ± SD", "95% CI", "Complete / partial / none", "Coverage %", "KM mean", "FPR ever %", "Ever flagged / denominator"], rows)


def paired_e1(paired):
    rows = []
    for row in paired:
        if row["run_label"].startswith("PRIMARY") and row["eligibility_rule"] == "primary":
            rows.append(["AEWMA " + row["beta_mode"] + " β vs static", row["status"], number(row["complete_mean_aewma"], 3), number(row["complete_mean_static"], 3), number(row["complete_paired_difference"], 3), "[" + number(row["complete_paired_ci_low"], 3) + ", " + number(row["complete_paired_ci_high"], 3) + "]", row["seeds_comparable_complete"], number(row["paper_style_reduction_pct"], 1)])
    return markdown(["Comparison", "Status", "AEWMA", "Static", "Paired difference", "95% CI", "Seeds", "Reduction % (DERIVED)"], rows)


def e2_primary(cells, reading):
    rows = []
    for gamma in ["1", "2", "3", "4", "5"]:
        for spec in METHODS:
            for row in cells:
                if group_of(row) == "PRIMARY-BY-PROVENANCE" and row["gamma_mode"] == reading and float(row["gamma"]) == float(gamma) and is_method(row, spec):
                    prefix = "fpr_event_"
                    rows.append([gamma + "×", spec[2], row["cell_id"], stat(row, prefix + "ever_pct", 2), interval(row, prefix + "ever_pct", 2), row[prefix + "total_ever_count"] + " / " + row[prefix + "total_denominator"], number(row[prefix + "end_pct_mean"], 2), number(row[prefix + "node_round_pct_mean"], 3), row[prefix + "total_preexisting_count"], row[prefix + "total_fresh_count"], number(row[prefix + "conditional_pct_mean"], 2), number(row[prefix + "honest_stake_lost_cumulative_pct_mean"], 2), stat(row, "fresh_ttd_run_mean", 2), status_text(row), number(row["coverage_all_pooled_pct"], 1)])
    return markdown(["γ", "Method", "Cell", "Ever % mean ± SD", "95% CI", "Ever flagged / denominator", "End %", "Node-round %", "Pre-existing", "Fresh", "Conditional %", "Honest stake lost %", "TtD mean ± SD", "Complete / partial / none", "Coverage %"], rows)


def e2_factorial(cells, reading):
    rows = []
    for state in ["active", "dormant", "none"]:
        for window in WINDOW_ORDER:
            for spec in METHODS:
                entry = [state, "[" + window[0] + ", " + window[1] + "]", spec[2]]
                for gamma in ["1", "2", "3", "4", "5"]:
                    found = "?"
                    for row in cells:
                        if plain(row) and row["gamma_mode"] == reading and row["attacker_state"] == state and row["event_start"] == window[0] and row["event_end"] == window[1] and float(row["gamma"]) == float(gamma) and is_method(row, spec):
                            found = number(row["fpr_event_ever_pct_mean"], 2) + " (" + row["fpr_event_total_ever_count"] + "/" + row["fpr_event_total_denominator"] + ")"
                    entry.append(found)
                rows.append(entry)
    return markdown(["Attackers", "Event = FPR window", "Method", "1×", "2×", "3×", "4×", "5×"], rows)


def e2_windows(cells, windows):
    rows = []
    for reading in ["std", "variance"]:
        for spec in METHODS:
            for cell in cells:
                if group_of(cell) == "PRIMARY-BY-PROVENANCE" and cell["gamma_mode"] == reading and float(cell["gamma"]) == 5 and is_method(cell, spec):
                    for row in windows:
                        if row["cell_id"] == cell["cell_id"]:
                            rows.append([reading, spec[2], row["window"], row["scoring_role"], "[" + row["window_start"] + ", " + row["window_end"] + "]", stat(row, "ever_pct", 2), row["total_ever_count"] + " / " + row["total_denominator"], number(row["end_pct_mean"], 2), number(row["node_round_pct_mean"], 3), row["total_preexisting_count"], row["total_fresh_count"]])
    return markdown(["γ reading", "Method", "Window", "Role", "Rounds", "Ever % mean ± SD", "Ever flagged / denominator", "End %", "Node-round %", "Pre-existing", "Fresh"], rows)


def e2_paired(paired):
    rows = []
    for row in paired:
        schedule = json.loads(row["schedule"])
        if row["run_label"].startswith("PRIMARY") and row["metric"] == "fpr:ever_pct" and schedule["gamma"] == 5:
            rows.append([row["gamma_mode"], "AEWMA " + row["beta_mode"] + " β − static", row["aewma_cell"], row["static_cell"], number(row["mean_aewma"], 2), number(row["mean_static"], 2), number(row["paired_mean_difference"], 2), "[" + number(row["paired_ci_low"], 2) + ", " + number(row["paired_ci_high"], 2) + "]", row["seeds_defined"], row["improvement_status"], number(row["improvement_pct"], 1)])
    return markdown(["γ reading", "Comparison", "AEWMA cell", "Static cell", "AEWMA %", "Static %", "Paired difference", "95% CI", "Seeds", "Improvement status", "Improvement %"], rows)


def run_level_row(row):
    first = "–"
    if row["first_honest_flag_min"] != "":
        first = row["first_honest_flag_min"] + " / " + number(row["first_honest_flag_median"], 1) + " / " + row["first_honest_flag_max"]
    return [row["runs_none_flagged"], row["runs_all_flagged"], row["runs_partly_flagged"], row["runs_attacker_in_consensus_after_switch"], row["runs_flagged_with_attacker_in_consensus"], row["runs_flagged_without_attacker_in_consensus"], first]


def e2_run_level(level):
    rows = []
    for row in level:
        if not row["run_label"].startswith("PRIMARY") or float(row["gamma"]) < 4:
            continue
        name = "Static"
        if row["method"] == "aewma":
            name = "AEWMA " + row["beta_mode"] + " β"
        entry = [row["gamma_mode"], row["gamma"] + "×", name, row["cell_id"]]
        for cell in run_level_row(row):
            entry.append(cell)
        rows.append(entry)
    return markdown(["γ reading", "γ", "Method", "Cell", "Runs: none flagged", "Runs: all flagged", "Runs: some flagged", "Runs: attacker in set", "Flagged, attacker in set", "Flagged, no attacker in set", "First honest flag min / median / max"], rows)


def run_totals(level):
    rows = []
    groups = [["aewma", "AEWMA"], ["static", "Static"], ["static_time_averaged", "Static time-averaged (diagnostic)"]]
    for group in groups:
        cells = 0
        flagged_all = 0
        flagged_some = 0
        with_set = 0
        without_set = 0
        for row in level:
            if row["method"] == group[0]:
                cells = cells + 1
                flagged_all = flagged_all + int(row["runs_all_flagged"])
                flagged_some = flagged_some + int(row["runs_partly_flagged"])
                with_set = with_set + int(row["runs_flagged_with_attacker_in_consensus"])
                without_set = without_set + int(row["runs_flagged_without_attacker_in_consensus"])
        rows.append([group[1], cells, flagged_all, flagged_some, with_set, without_set])
    return markdown(["Group", "Cells", "Runs: all honest flagged", "Runs: some honest flagged", "Flagged, attacker in set", "Flagged, no attacker in set"], rows)


def e2_stress(cells, field, values, gammas):
    rows = []
    for reading in ["std", "variance"]:
        for gamma in gammas:
            for spec in METHODS:
                for value in values:
                    for row in cells:
                        if row["attacker_state"] != "active" or row["event_start"] != "100" or row["gamma_mode"] != reading or float(row["gamma"]) != gamma or not is_method(row, spec):
                            continue
                        changed = dict(row)
                        changed[field] = {"identity_policy": "highest", "theta_multiplier": "3.0", "trust_average": "literal", "calibration_source": "independent"}[field]
                        if row[field] == value and plain(changed):
                            rows.append([reading, str(gamma) + "×", spec[2], value, row["cell_id"], stat(row, "fpr_event_ever_pct", 2), row["fpr_event_total_ever_count"] + " / " + row["fpr_event_total_denominator"], stat(row, "fresh_ttd_run_mean", 2), status_text(row), number(row["coverage_all_pooled_pct"], 1), number(row["fresh_ttd_km_restricted_mean"], 2), number(row["attacker_in_mis_rounds_post_switch_mean"], 2), row["node0_designated_runs"]])
    return markdown(["γ reading", "γ", "Method", field, "Cell", "FPR ever % mean ± SD", "Ever flagged / denominator", "TtD mean ± SD", "Complete / partial / none", "Coverage %", "KM mean", "Attacker-in-set rounds after switch", "Node 0 attacker runs"], rows)


def e2_theta(cells):
    rows = []
    for reading in ["std", "variance"]:
        for row in cells:
            if row["attacker_state"] != "active" or row["event_start"] != "100" or row["gamma_mode"] != reading or float(row["gamma"]) != 5 or group_of(row) != "DIAGNOSTIC":
                continue
            policy = row["theta_policy"]
            if policy == "shared":
                policy = number(row["theta_multiplier"], 0) + "μ_d shared"
            rows.append([reading, method_name(row), policy, row["cell_id"], stat(row, "fpr_event_ever_pct", 2), row["fpr_event_total_ever_count"] + " / " + row["fpr_event_total_denominator"], stat(row, "fresh_ttd_run_mean", 2), status_text(row), number(row["coverage_all_pooled_pct"], 1), number(row["attacker_in_mis_rounds_post_switch_mean"], 2), row["baseline_graph_degenerate_runs"]])
    return markdown(["γ reading", "Method", "θ", "Cell", "FPR ever % mean ± SD", "Ever flagged / denominator", "TtD mean ± SD", "Complete / partial / none", "Coverage %", "Attacker-in-set rounds", "Degenerate runs"], rows)


def graph_rows(cells, wanted):
    rows = []
    for row in cells:
        if not wanted(row):
            continue
        reading = row["gamma_mode"][:3]
        if row["experiment"] == "E1":
            reading = "–"
        rows.append([row["experiment"], method_name(row), reading, number(row["gamma"], 0), row["identity_policy"], row["baseline_graph_degenerate_runs"] + " / " + row["baseline_graph_degenerate_defined_runs"], number(row["frac_rounds_complete_graph_mean"], 3), number(row["frac_rounds_singleton_mis_mean"], 3), row["singleton_ids_runs"] if row["singleton_ids_runs"] != "" else "–", row["node0_designated_runs"], number(row["singleton_attacker_rounds_mean"], 1), number(row["attacker_in_mis_rounds_post_switch_mean"], 2), row["baseline_honest_ever_flagged_total"], row["total_preflag_any_count"] + " / " + row["total_preflag_last_count"]])
    return markdown(["Exp.", "Method", "γ reading", "γ", "IDs", "Baseline degenerate runs", "Complete-graph rounds (fraction)", "Singleton-set rounds (fraction)", "Singleton node: runs", "Node 0 attacker runs", "Singleton-attacker rounds", "Attacker-in-set rounds after switch", "Baseline honest flags", "Attacker pre-flags any / last"], rows)


def graph_primary(e1_cells, e2_cells):
    joined = []
    for row in e1_cells:
        joined.append(row)
    for row in e2_cells:
        joined.append(row)
    return graph_rows(joined, primary_graph_filter)


def primary_graph_filter(row):
    if group_of(row) != "PRIMARY-BY-PROVENANCE":
        return False
    if row["experiment"] == "E1":
        return True
    return float(row["gamma"]) in [1.0, 5.0]


def identity_graph_filter(row):
    if row["identity_policy"] == "highest" or row["attacker_state"] != "active" or row["theta_multiplier"] != "3.0":
        return False
    if row["experiment"] == "E1":
        return True
    return float(row["gamma"]) == 5.0 and row["event_start"] == "100"


def graph_identity(e1_cells, e2_cells):
    joined = []
    for row in e1_cells:
        joined.append(row)
    for row in e2_cells:
        joined.append(row)
    return graph_rows(joined, identity_graph_filter)


def alpha_table(cells):
    rows = []
    for row in cells:
        if group_of(row) == "PRIMARY-BY-PROVENANCE" and row["method"] == "aewma" and float(row["gamma"]) in [1.0, 5.0]:
            rows.append([row["gamma_mode"], row["gamma"] + "×", method_name(row), number(row["beta_effective_first_run0"], 4), number(row["beta_star_first_run0"], 4), number(row["sigma_primary_window_mean_mean"], 4), number(row["alpha_primary_window_mean__applied_mean"], 4), number(row["alpha_at_first_malicious_round__applied_mean"], 4)])
    return markdown(["γ reading", "γ", "Method", "Effective β", "β*", "Mean σ_t in window", "Mean α_t in window", "α_t at round 100"], rows)


def a29_table(cells):
    rows = []
    for row in cells:
        name = method_name(row)
        role = "NAMED scenario"
        if row["run_label"].startswith("AUDIT-EXTRA"):
            role = "Extra audit"
        rows.append([role, name, row["cell_id"], row["trials_found"], row["audit_total_rounds"], row["audit_total_certified_rounds"], row["audit_total_uncertified_rounds"], row["audit_total_size_equal_rounds"], row["audit_total_size_mismatch_rounds"], row["audit_total_membership_differs_rounds"], number(row["fresh_ttd_run_mean_mean"], 2), number(row["fpr_post_switch_ever_pct_mean"], 2)])
    return markdown(["Role", "Method", "Cell", "Runs", "Rounds", "Certified", "Uncertified", "Same size", "Size differs", "Same size, different members", "TtD mean", "FPR ever %"], rows)


def e1_margins():
    rows = []
    for row in evidence_table("E1_detection_margins.csv"):
        alpha = number(row["alpha_round_100_mean"], 4)
        if row["method"] == "Static":
            alpha = "not applied"
        rows.append([row["method"], number(row["flag_threshold_on_average_weight"], 3), number(row["attacker_average_weight_round_99_mean"], 3), number(row["attacker_average_weight_round_100_mean"], 3), "[" + number(row["attacker_average_weight_round_100_min"], 3) + ", " + number(row["attacker_average_weight_round_100_max"], 3) + "]", alpha, number(row["sigma_round_100_mean"], 4), number(row["honest_mean_trust_round_99"], 3)])
    return markdown(["Method", "Flag threshold on w̄ (K·ln 1/τ)", "Attacker w̄, round 99", "Attacker w̄, round 100", "Run range, round 100", "α_100", "σ_100", "Honest trust, round 99"], rows)


def end_state():
    rows = []
    for row in evidence_table("E2_primary_end_state.csv"):
        if row["gamma"] != "5":
            continue
        name = "Static"
        if row["method"] == "aewma":
            name = "AEWMA " + row["beta_mode"] + " β"
        rows.append([row["gamma_mode"], name, number(row["attackers_flagged_at_round_139_mean"], 2), number(row["attacker_flagged_rounds_of_40_mean"], 2), number(row["honest_mean_trust_at_round_139_mean"], 3)])
    return markdown(["γ reading", "Method", "Attackers flagged at round 139 (of 3)", "Flagged rounds per attacker (of 40)", "Honest mean trust, round 139"], rows)


def capture_rounds():
    rows = []
    previous = {}
    for row in evidence_table("E2_replayed_round_traces.csv"):
        key = row["attackers_in_consensus_set"] + "," + row["honest_flagged"] + "," + row["attackers_flagged"]
        if previous.get(row["scenario"]) != key:
            rows.append([row["scenario"], row["seed"], row["round"], row["consensus_set_size"], row["attackers_in_consensus_set"], number(row["density"], 3), number(row["honest_mean_pair_weight"], 3), number(row["theta"], 3), row["honest_degree_min"], row["attacker_degree_max"], row["honest_flagged"], row["attackers_flagged"], number(row["honest_mean_trust"], 3), number(row["attacker_mean_trust"], 3), number(row["consensus_error"], 3)])
        previous[row["scenario"]] = key
    return markdown(["Scenario", "Seed", "Round", "Set size", "Attackers in set", "Density", "Honest pair w̄", "θ", "Lowest honest degree", "Attacker degree", "Honest flagged", "Attackers flagged", "Honest trust", "Attacker trust", "Consensus error"], rows)


def scan(e1_cells, e2_cells, e2_paired_rows):
    static_e1 = 0
    aewma_e1 = 0
    for row in e1_cells:
        if row["fresh_ttd_run_mean_mean"] == "":
            continue
        value = float(row["fresh_ttd_run_mean_mean"])
        if row["method"] == "static" and 8.38 <= value <= 8.62:
            static_e1 = static_e1 + 1
        if row["method"] == "aewma" and 1.60 <= value <= 1.80:
            aewma_e1 = aewma_e1 + 1
    static_e2 = []
    static_cells = 0
    aewma_zero = 0
    aewma_cells = 0
    for row in e2_cells:
        if float(row["gamma"]) != 5:
            continue
        value = float(row["fpr_event_ever_pct_mean"])
        if row["method"] == "static":
            static_cells = static_cells + 1
        if row["method"] == "static" and 5.21 <= value <= 8.59:
            static_e2.append(row["cell_id"] + " (" + number(value, 2) + " ± " + number(row["fpr_event_ever_pct_sd"], 2) + ")")
        if row["method"] == "aewma":
            aewma_cells = aewma_cells + 1
            if value <= 0.18:
                aewma_zero = aewma_zero + 1
    both = []
    for row in e2_paired_rows:
        schedule = json.loads(row["schedule"])
        if row["metric"] == "fpr:ever_pct" and schedule["gamma"] == 5 and 5.21 <= float(row["mean_static"]) <= 8.59 and float(row["mean_aewma"]) <= 0.18:
            both.append(row["aewma_cell"])
    rows = []
    rows.append(["E1 static TtD inside 8.38–8.62", "31 cells", static_e1])
    rows.append(["E1 AEWMA TtD inside 1.60–1.80", "31 cells", aewma_e1])
    rows.append(["E2 static FPR at 5× inside 5.21–8.59", str(static_cells) + " static cells at 5×", str(len(static_e2)) + ": " + "; ".join(static_e2)])
    rows.append(["E2 AEWMA FPR at 5× inside 0–0.18", str(aewma_cells) + " AEWMA cells at 5×", aewma_zero])
    rows.append(["E2 pairs with both inside their paper intervals", "all paired cells at 5×", str(len(both))])
    return markdown(["Post-hoc scan, not a selection", "Searched", "Cells inside"], rows)


def appendix(cells, experiment):
    sections = []
    for group in GROUP_ORDER:
        rows = []
        for row in cells:
            if group_of(row) != group:
                continue
            window = row["primary_window"]
            prefix = "fpr_" + window + "_"
            rows.append(appendix_row(row, prefix, experiment))
        if len(rows) > 0:
            headers = ["Cell", "Label", "Method"]
            if experiment == "E2":
                headers = headers + ["γ reading", "γ", "Attackers", "Window"]
            headers = headers + ["Other factors", "TtD ± SD", "95% CI", "C/P/N", "Cov %", "KM", "Pre-flag any/last", "FPR ever % ± SD", "95% CI", "Ever / denom", "End %", "Node-round %", "Pre-exist", "Fresh", "Stake lost %", "Degenerate"]
            sections.append("#### " + experiment + ": " + group + " (" + str(len(rows)) + " cells)\n\n" + markdown(headers, rows))
    return "\n\n".join(sections)


def appendix_row(row, prefix, experiment):
    label = row["run_label"].split(" - ")[0]
    factors = []
    if row["first_malicious_round"] != "100":
        factors.append("F" + row["first_malicious_round"])
    if row["attack_noise"] != "none":
        factors.append("attack noise")
    if row["identity_policy"] != "highest":
        factors.append(row["identity_policy"] + " IDs")
    if row["trust_average"] != "literal":
        factors.append("self-excl.")
    if row["calibration_source"] != "independent":
        factors.append("prefix σ")
    if row["theta_policy"] != "shared":
        factors.append("θ " + row["theta_policy"])
    elif row["theta_multiplier"] != "3.0":
        factors.append("θ " + number(row["theta_multiplier"], 0) + "μ")
    if len(factors) == 0:
        factors.append("–")
    entry = [row["cell_id"], label, method_name(row)]
    if experiment == "E2":
        entry = entry + [row["gamma_mode"][:3], row["gamma"], row["attacker_state"], "[" + row["event_start"] + ", " + row["event_end"] + "]"]
    status = "–"
    if row.get("runs_status_complete") not in [None, ""]:
        status = status_text(row)
    preflag = "–"
    if row.get("total_preflag_any_count") not in [None, ""]:
        preflag = row["total_preflag_any_count"] + "/" + row["total_preflag_last_count"]
    entry = entry + [", ".join(factors), stat(row, "fresh_ttd_run_mean", 2), interval(row, "fresh_ttd_run_mean", 2), status, number(row.get("coverage_all_pooled_pct"), 1), number(row.get("fresh_ttd_km_restricted_mean"), 2), preflag, stat(row, prefix + "ever_pct", 2), interval(row, prefix + "ever_pct", 2), row[prefix + "total_ever_count"] + "/" + row[prefix + "total_denominator"], number(row[prefix + "end_pct_mean"], 2), number(row[prefix + "node_round_pct_mean"], 3), row[prefix + "total_preexisting_count"], row[prefix + "total_fresh_count"], number(row[prefix + "honest_stake_lost_cumulative_pct_mean"], 2), row["baseline_graph_degenerate_runs"] + "/" + row["baseline_graph_degenerate_defined_runs"]]
    return entry


def preflag_scan(e1_cells, e2_cells):
    rows = []
    groups = [["E1", e1_cells], ["E2", e2_cells]]
    for group in groups:
        attackers = 0
        pre_any = 0
        pre_last = 0
        window_pre = 0
        cells_with_pre = 0
        for row in group[1]:
            if row.get("total_attackers_total") not in [None, ""]:
                attackers = attackers + int(row["total_attackers_total"])
                pre_any = pre_any + int(row["total_preflag_any_count"])
                pre_last = pre_last + int(row["total_preflag_last_count"])
                if int(row["total_preflag_any_count"]) > 0:
                    cells_with_pre = cells_with_pre + 1
            prefix = "fpr_" + row["primary_window"] + "_"
            window_pre = window_pre + int(row[prefix + "total_preexisting_count"])
        rows.append([group[0], len(group[1]), attackers, pre_any, pre_last, cells_with_pre, window_pre])
    return markdown(["Exp.", "Cells", "Attacker-runs counted", "Attackers pre-flagged (any round)", "Attackers pre-flagged (last round)", "Cells with any attacker pre-flag", "Honest pre-existing flags at window start"], rows)


def main():
    e1_cells = verified_table("E1", "cells")
    e2_cells = verified_table("E2", "cells")
    a29_cells = verified_table("A29", "cells")
    e1_paired_rows = verified_table("E1", "paired_ttd")
    e2_paired_rows = verified_table("E2", "paired_fpr")
    e2_window_rows = verified_table("E2", "scoring_windows")
    level = evidence_table("E2_run_level_flagging_by_cell.csv")
    tables = {}
    tables["e1_primary"] = e1_primary(e1_cells)
    tables["e1_fpr"] = e1_fpr(e1_cells)
    tables["e1_paired"] = paired_e1(e1_paired_rows)
    tables["e1_sensitivity"] = e1_group(e1_cells, "SENSITIVITY")
    tables["e1_diagnostic"] = e1_group(e1_cells, "DIAGNOSTIC")
    tables["e1_margins"] = e1_margins()
    tables["e2_std"] = e2_primary(e2_cells, "std")
    tables["e2_variance"] = e2_primary(e2_cells, "variance")
    tables["e2_factorial_std"] = e2_factorial(e2_cells, "std")
    tables["e2_factorial_variance"] = e2_factorial(e2_cells, "variance")
    tables["e2_windows"] = e2_windows(e2_cells, e2_window_rows)
    tables["e2_paired"] = e2_paired(e2_paired_rows)
    tables["e2_run_level"] = e2_run_level(level)
    tables["e2_run_totals"] = run_totals(level)
    tables["e2_identity"] = e2_stress(e2_cells, "identity_policy", ["highest", "random", "lowest"], [5])
    tables["e2_self"] = e2_stress(e2_cells, "trust_average", ["self_excluded"], [5])
    tables["e2_prefix"] = e2_stress(e2_cells, "calibration_source", ["trial_prefix"], [5])
    tables["e2_theta"] = e2_theta(e2_cells)
    tables["e2_alpha"] = alpha_table(e2_cells)
    tables["end_state"] = end_state()
    tables["capture_rounds"] = capture_rounds()
    tables["graph_primary"] = graph_primary(e1_cells, e2_cells)
    tables["graph_identity"] = graph_identity(e1_cells, e2_cells)
    tables["a29"] = a29_table(a29_cells)
    tables["scan"] = scan(e1_cells, e2_cells, e2_paired_rows)
    tables["preflag"] = preflag_scan(e1_cells, e2_cells)
    tables["appendix_e1"] = appendix(e1_cells, "E1")
    tables["appendix_e2"] = appendix(e2_cells, "E2")
    with open(TEMPLATE, encoding="utf-8") as handle:
        text = handle.read()
    used = re.findall(r"\{\{T:([a-z0-9_]+)\}\}", text)
    for name in used:
        text = text.replace("{{T:" + name + "}}", tables[name])
    for name in tables:
        if name not in used:
            raise ValueError("table not placed in the report: " + name)
    with open(TARGET, "w", encoding="utf-8") as handle:
        handle.write(text)
    print("wrote", TARGET, len(text.encode("utf-8")), "bytes")


if __name__ == "__main__":
    main()
