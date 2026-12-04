import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import phase3_write_results as shared
from phase3_write_results import group_of, interval, markdown, method_name, number, stat

ROOT = shared.ROOT
shared.RUN_ROOT = os.path.join(ROOT, "results", "published", "journal_R2_phase4")
EVIDENCE = os.path.join(ROOT, "reports", "published", "phase4_evidence")
TEMPLATE = os.path.join(ROOT, "reports", "published", "scripts", "phase4_results_template.md")
TARGET = os.path.join(ROOT, "reports", "published", "PHASE4_RESULTS.md")
BETAS = []
for index in range(1, 21):
    BETAS.append(format(index / 10.0, ".1f"))
READINGS = [["variance", "variance × 50 (anchor)"], ["std", "SD × 50 (cross)"]]
METHOD_ORDER = [["aewma", "raw"], ["aewma", "normalized"], ["static", "not_applicable"]]


def derived(name):
    rows = []
    with open(os.path.join(EVIDENCE, "derived", name), newline="") as handle:
        for row in csv.DictReader(handle):
            rows.append(row)
    return rows


def primary_cells(cells):
    ordered = []
    for reading in READINGS:
        for spec in METHOD_ORDER:
            for row in cells:
                if group_of(row) == "PRIMARY-BY-PROVENANCE" and row["gamma_mode"] == reading[0] and row["method"] == spec[0] and row["beta_mode"] == spec[1]:
                    ordered.append(row)
    return ordered


def reading_name(row):
    if row["gamma_mode"] == "variance":
        return "variance"
    return "SD"


def recovery_status(row):
    return row["run_recovery_n"] + " / " + row["run_recovery_n_undefined"]


def e3_recovery(cells):
    rows = []
    for row in primary_cells(cells):
        rows.append([reading_name(row), method_name(row), row["cell_id"], stat(row, "run_recovery", 2), interval(row, "run_recovery", 2), recovery_status(row), stat(row, "run_recovery_sustained3", 2), number(row["mean_trajectory_recovery"], 0), number(row["mean_trajectory_reference"], 4)])
    return markdown(["γ reading", "Method", "Cell", "Per-run recovery, mean ± SD", "95% CI", "Runs recovered / never", "Sustained 3 rounds", "Mean-trajectory recovery", "Reference trust, round 74"], rows)


def e3_nodes(cells):
    per_node = {}
    for row in derived("E3_per_node_recovery.csv"):
        per_node[row["cell_id"]] = row
    rows = []
    for row in primary_cells(cells):
        extra = per_node[row["cell_id"]]
        rows.append([reading_name(row), method_name(row), number(row["node_recovered_within_3_pct_mean"], 1), number(row["node_recovered_within_4_pct_mean"], 1), number(row["node_recovered_within_5_pct_mean"], 1), number(row["node_recovered_within_10_pct_mean"], 1), extra["node_never_recovered"] + " / " + extra["node_runs_total"], extra["node_never_recovered_sustained3"], number(extra.get("node_recovery_median"), 1), number(extra.get("node_recovery_p95"), 1)])
    return markdown(["γ reading", "Method", "Within 3 rounds, %", "Within 4, %", "Within 5, %", "Within 10, %", "Never (node-runs)", "Never, sustained 3", "Median rounds", "95th percentile"], rows)


def e3_distribution(cells):
    lookup = {}
    for row in derived("E3_run_recovery_distribution.csv"):
        lookup[row["cell_id"]] = row
    rows = []
    for row in primary_cells(cells):
        if row["method"] == "static":
            continue
        extra = lookup[row["cell_id"]]
        spread = extra["run_recovery_min"] + " / " + number(extra["run_recovery_q1"], 1) + " / " + number(extra["run_recovery_median"], 1) + " / " + number(extra["run_recovery_q3"], 1) + " / " + extra["run_recovery_max"]
        rows.append([reading_name(row), method_name(row), spread, stat(row, "run_recovery", 2), number(extra["alt_recovery_ref_mean_65_74_le_eps_mean"], 2) + " ± " + number(extra["alt_recovery_ref_mean_65_74_le_eps_sd"], 2), "[" + number(extra["alt_recovery_ref_mean_65_74_le_eps_ci_low"], 2) + ", " + number(extra["alt_recovery_ref_mean_65_74_le_eps_ci_high"], 2) + "]"])
    return markdown(["γ reading", "Method", "Min / Q1 / median / Q3 / max", "Registered mean ± SD", "Alternative reference, mean ± SD", "Alternative 95% CI"], rows)


def e3_trust():
    rows = []
    wanted = ["74", "trough_75_85", "85", "86", "90", "119", "139"]
    data = derived("E3_trust_checkpoints.csv")
    for reading in READINGS:
        for spec in METHOD_ORDER:
            entry = [reading[1], method_label(spec)]
            for point in wanted:
                found = "–"
                for row in data:
                    if row["gamma_mode"] == reading[0] and row["method"] == spec[0] and row["beta_mode"] == spec[1] and row["round"] == point:
                        found = number(row["honest_mean_trust_mean"], 3) + " ± " + number(row["honest_mean_trust_sd"], 3)
                entry.append(found)
            rows.append(entry)
    return markdown(["γ reading", "Method", "Round 74", "Trough 75–85", "Round 85", "Round 86", "Round 90", "Round 119", "Round 139"], rows)


def method_label(spec):
    if spec[0] == "static":
        return "Static"
    return "AEWMA " + spec[1] + " β"


def e3_static_excluding():
    rows = []
    for reading in READINGS:
        for point in ["74", "86", "119", "139"]:
            for row in derived("E3_trust_checkpoints.csv"):
                if row["gamma_mode"] == reading[0] and row["method"] == "static" and row["round"] == point:
                    rows.append([reading[1], point, number(row["honest_mean_trust_mean"], 3) + " ± " + number(row["honest_mean_trust_sd"], 3), number(row["excluding_node0_mean"], 3) + " ± " + number(row["excluding_node0_sd"], 3)])
    return markdown(["γ reading", "Round", "All 20 honest nodes", "Excluding node 0"], rows)


def e3_harm(cells):
    rows = []
    for row in primary_cells(cells):
        rows.append(harm_row(row, []))
    return markdown(["γ reading", "Method", "FPR ever % ± SD", "95% CI", "Flagged / denominator", "Flag node-rounds", "Max penalties per node", "Lowest honest trust", "Lowest mean trust", "Stake lost by crash end %", "Stake lost by round 139 %", "Nodes: trust recovered, stake not"], rows)


def harm_row(row, prefix):
    entry = []
    for item in prefix:
        entry.append(item)
    entry = entry + [reading_name(row), method_name(row), stat(row, "fpr_event_ever_pct", 2), interval(row, "fpr_event_ever_pct", 2), row["fpr_event_total_ever_count"] + " / " + row["fpr_event_total_denominator"], number(row["harm_honest_flag_node_rounds_during_event_mean"], 2), number(row["harm_max_penalties_per_honest_node_during_event_mean"], 2), number(row["harm_min_honest_trust_during_event_mean"], 3), number(row["harm_min_mean_honest_trust_during_event_mean"], 3), number(row["harm_honest_stake_lost_at_event_end_pct_mean"], 2), number(row["harm_honest_stake_lost_at_horizon_pct_mean"], 2), number(row["harm_nodes_trust_recovered_but_stake_not_restored_mean"], 2)]
    return entry


def e3_flag_counts():
    rows = []
    for row in derived("E3_flag_counts.csv"):
        name = "Static"
        if row["method"] == "aewma":
            name = "AEWMA " + row["beta_mode"] + " β"
        rows.append([row["gamma_mode"], name, row["event_ever_count_by_runs"].replace("[[", "").replace("]]", "").replace("], [", "; ").replace(", ", ":"), number(row["event_end_flagged_mean"], 2), number(row["post_event_ever_flagged_mean"], 2), number(row["flagged_at_round_139_mean"], 2)])
    return markdown(["γ reading", "Method", "Nodes flagged in crash : runs", "Flagged at round 85, mean", "Flagged ever after crash, mean", "Flagged at round 139, mean"], rows)


def e3_alpha():
    rows = []
    for row in derived("E3_alpha_sigma.csv"):
        if row["method"] != "aewma":
            continue
        rows.append([row["gamma_mode"], "AEWMA " + row["beta_mode"] + " β", number(row["sigma_during_crash_mean"], 4), number(row["alpha_during_crash_mean"], 4), number(row["sigma_rounds_100_139_mean"], 4), number(row["alpha_rounds_100_139_mean"], 4)])
    return markdown(["γ reading", "Method", "σ_t in crash", "α_t in crash", "σ_t, rounds 100–139", "α_t, rounds 100–139"], rows)


def e3_paired(paired):
    rows = []
    for row in paired:
        if row["run_label"].startswith("PRIMARY") and row["metric"] in ["fpr:ever_pct", "fpr:honest_stake_lost_cumulative_pct"]:
            rows.append([row["gamma_mode"], "AEWMA " + row["beta_mode"] + " β − static", row["metric"].replace("fpr:", ""), number(row["mean_aewma"], 2), number(row["mean_static"], 2), number(row["paired_mean_difference"], 2), "[" + number(row["paired_ci_low"], 2) + ", " + number(row["paired_ci_high"], 2) + "]", row["seeds"], row["improvement_status"], number(row["improvement_pct"], 1)])
    return markdown(["γ reading", "Comparison", "Metric", "AEWMA", "Static", "Paired difference", "95% CI", "Seeds", "Status", "Improvement %"], rows)


def change_of(row):
    parts = []
    if row["event_end"] != "85":
        parts.append("crash 75–" + row["event_end"])
    if row["calibration_source"] != "independent":
        parts.append("trial-prefix σ_normal")
    if row["theta_policy"] != "shared":
        parts.append("θ " + row["theta_policy"])
    elif row["theta_multiplier"] != "3.0":
        parts.append("θ = " + number(row["theta_multiplier"], 0) + "μ_d")
    return parts


def e3_group(cells, group, overrides):
    rows = []
    for row in cells:
        if group_of(row) != group:
            continue
        parts = change_of(row)
        if row["cell_id"] in overrides:
            parts.append(overrides[row["cell_id"]])
        rows.append([", ".join(parts), reading_name(row), method_name(row), row["cell_id"], stat(row, "run_recovery", 2), recovery_status(row), number(row["mean_trajectory_recovery"], 0), number(row["node_recovered_within_5_pct_mean"], 1), number(row["fpr_event_ever_pct_mean"], 2), number(row["harm_honest_stake_lost_at_event_end_pct_mean"], 2), number(row["harm_honest_stake_lost_at_horizon_pct_mean"], 2), number(row["frac_rounds_singleton_mis_mean"], 3), row["baseline_graph_degenerate_runs"]])
    return markdown(["Change from primary", "γ reading", "Method", "Cell", "Recovery ± SD", "Recovered / never", "Mean trajectory", "Nodes within 5, %", "FPR ever %", "Stake lost, crash end %", "Stake lost, round 139 %", "Singleton-set rounds", "Degenerate runs"], rows)


def registry_overrides():
    from experiments.published import runner
    labels = {}
    for cell in runner.select_cells("E3", None, None):
        if cell["overrides"].get("lambda_rule") == "unit":
            labels[cell["cell_id"]] = "λ = 1"
        if cell["overrides"].get("slash_policy") == "once":
            labels[cell["cell_id"]] = "slash once"
    return labels


def e3_windows(cells, windows):
    rows = []
    for cell in primary_cells(cells):
        for row in windows:
            if row["cell_id"] == cell["cell_id"]:
                rows.append([reading_name(cell), method_name(cell), row["window"], row["scoring_role"], "[" + row["window_start"] + ", " + row["window_end"] + "]", stat(row, "ever_pct", 2), row["total_ever_count"] + " / " + row["total_denominator"], number(row["end_pct_mean"], 2), number(row["node_round_pct_mean"], 3), row["total_preexisting_count"], row["total_fresh_count"]])
    return markdown(["γ reading", "Method", "Window", "Role", "Rounds", "Ever % ± SD", "Flagged / denominator", "End %", "Node-round %", "Pre-existing", "Fresh"], rows)


def e3_graph(cells):
    rows = []
    for row in primary_cells(cells):
        rows.append([reading_name(row), method_name(row), row["baseline_graph_degenerate_runs"] + " / " + row["baseline_graph_degenerate_defined_runs"], number(row["frac_rounds_complete_graph_mean"], 3), number(row["frac_rounds_singleton_mis_mean"], 3), row["singleton_ids_runs"] if row["singleton_ids_runs"] != "" else "–", row["baseline_honest_ever_flagged_total"]])
    return markdown(["γ reading", "Method", "Baseline degenerate runs", "Complete-graph rounds (fraction)", "Singleton-set rounds (fraction)", "Singleton node: runs", "Baseline honest flags"], rows)


def grid_cell(cells, reading, beta_mode, beta, gamma):
    for row in cells:
        if row["run_label"].startswith("E4-GRID") and row["gamma_mode"] == reading and row["beta_mode"] == beta_mode and row["beta_value"] == beta and float(row["gamma"]) == gamma:
            return row
    raise ValueError("no such grid cell")


def e4_grid(cells, reading, beta_mode, field, places):
    rows = []
    for gamma in [5, 4, 3, 2, 1]:
        entry = [str(gamma) + "×"]
        for beta in BETAS:
            entry.append(number(grid_cell(cells, reading, beta_mode, beta, gamma)[field], places))
        rows.append(entry)
    headers = ["γ \\ " + ("β" if beta_mode == "raw" else "β*")]
    for beta in BETAS:
        headers.append(beta)
    return markdown(headers, rows)


def e4_gamma5(cells):
    rows = []
    for beta_mode in ["raw", "normalized"]:
        for beta in BETAS:
            row = grid_cell(cells, "std", beta_mode, beta, 5)
            rows.append(["raw β" if beta_mode == "raw" else "β*", beta, row["cell_id"], stat(row, "fpr_event_ever_pct", 2), interval(row, "fpr_event_ever_pct", 2), row["fpr_event_total_ever_count"] + " / " + row["fpr_event_total_denominator"], number(row["fpr_event_honest_stake_lost_cumulative_pct_mean"], 2), stat(row, "fresh_ttd_run_mean", 2), number(row["coverage_all_pooled_pct"], 1)])
    return markdown(["Axis", "Value", "Cell", "FPR ever % ± SD", "95% CI", "Flagged / denominator", "Honest stake lost %", "TtD ± SD", "Coverage %"], rows)


def e4_detection(cells):
    rows = []
    for beta_mode in ["raw", "normalized"]:
        for beta in BETAS:
            for row in cells:
                if row["run_label"].startswith("E4-DETECTION") and row["beta_mode"] == beta_mode and row["beta_value"] == beta:
                    rows.append(["raw β" if beta_mode == "raw" else "β*", beta, row["cell_id"], number(row["beta_effective_first_run0"], 3), number(row["alpha_at_first_malicious_round__applied_mean"], 4), stat(row, "fresh_ttd_run_mean", 3), interval(row, "fresh_ttd_run_mean", 3), row["runs_status_complete"] + " / " + row["runs_status_partial_censored"] + " / " + row["runs_status_none_eligible"], number(row["coverage_all_pooled_pct"], 1), number(row["fpr_post_switch_ever_pct_mean"], 2)])
    return markdown(["Axis", "Value", "Cell", "Effective β", "α at round 100", "TtD ± SD", "95% CI", "Complete / partial / none", "Coverage %", "FPR %"], rows)


def e4_static(cells):
    rows = []
    for row in cells:
        if row["run_label"].startswith("E4-STATIC"):
            rows.append([row["gamma_mode"], row["gamma"] + "×", row["cell_id"], stat(row, "fpr_event_ever_pct", 2), row["fpr_event_total_ever_count"] + " / " + row["fpr_event_total_denominator"], stat(row, "fresh_ttd_run_mean", 2), number(row["coverage_all_pooled_pct"], 1), row["baseline_graph_degenerate_runs"] + " / " + row["baseline_graph_degenerate_defined_runs"], number(row["frac_rounds_singleton_mis_mean"], 3)])
    return markdown(["γ reading", "γ", "Cell", "FPR ever % ± SD", "Flagged / denominator", "TtD ± SD", "Coverage %", "Degenerate runs", "Singleton-set rounds"], rows)


def regime(cells):
    groups = [["β < 0.5 (0.1–0.4)", ["0.1", "0.2", "0.3", "0.4"]], ["β = 1.0", ["1.0"]], ["β > 1.5 (1.6–2.0)", ["1.6", "1.7", "1.8", "1.9", "2.0"]]]
    rows = []
    for reading in ["std", "variance"]:
        for beta_mode in ["raw", "normalized"]:
            for group in groups:
                highest = 0.0
                flagged = 0
                total = 0
                ttd = []
                for beta in group[1]:
                    for gamma in [1, 2, 3, 4, 5]:
                        row = grid_cell(cells, reading, beta_mode, beta, gamma)
                        highest = max(highest, float(row["fpr_event_ever_pct_mean"]))
                        flagged = flagged + int(row["fpr_event_total_ever_count"])
                        total = total + int(row["fpr_event_total_denominator"])
                        if gamma == 1:
                            ttd.append(float(row["fresh_ttd_run_mean_mean"]))
                rows.append([reading, "raw β" if beta_mode == "raw" else "β*", group[0], number(highest, 1), str(flagged) + " / " + str(total), number(min(ttd), 2) + "–" + number(max(ttd), 2)])
    return markdown(["γ reading", "Axis", "Paper's regime", "Highest cell FPR %", "Pooled flagged / denominator", "TtD at γ = 1"], rows)


def e4_run_totals():
    rows = []
    for reading in ["std", "variance"]:
        for beta_mode in ["raw", "normalized"]:
            all_flagged = 0
            partly = 0
            present = 0
            cells = 0
            for row in derived("E4_run_level_flagging_by_cell.csv"):
                if row["gamma_mode"] == reading and row["beta_mode"] == beta_mode:
                    cells = cells + 1
                    all_flagged = all_flagged + int(row["runs_all_flagged"])
                    partly = partly + int(row["runs_partly_flagged"])
                    present = present + int(row["runs_attacker_in_set_after_switch"])
            rows.append([reading, "raw β" if beta_mode == "raw" else "β*", cells, all_flagged, partly, present])
    return markdown(["γ reading", "Axis", "Cells", "Runs: all honest flagged", "Runs: some honest flagged", "Runs: attacker in set after switch"], rows)


def e4_agreement():
    rows = []
    equal = 0
    different = 0
    for row in derived("E4_vs_Phase3_seed_agreement.csv"):
        equal = equal + int(row["seeds_0_49_equal"])
        different = different + int(row["seeds_0_49_different"])
    rows.append([len(derived("E4_vs_Phase3_seed_agreement.csv")), equal, different])
    return markdown(["E4 cells with a Phase 3 partner (β = 1.0)", "Seed records equal", "Seed records different"], rows)


def appendix_e3(cells):
    overrides = registry_overrides()
    sections = []
    for group in ["PRIMARY-BY-PROVENANCE", "SENSITIVITY", "DIAGNOSTIC"]:
        rows = []
        for row in cells:
            if group_of(row) != group:
                continue
            parts = change_of(row)
            if row["cell_id"] in overrides:
                parts.append(overrides[row["cell_id"]])
            if len(parts) == 0:
                parts.append("–")
            rows.append([row["cell_id"], row["run_label"].split(" - ")[0], method_name(row), reading_name(row), ", ".join(parts), stat(row, "run_recovery", 2), interval(row, "run_recovery", 2), recovery_status(row), stat(row, "run_recovery_sustained3", 2), number(row["mean_trajectory_recovery"], 0), number(row["node_recovered_within_3_pct_mean"], 1), number(row["node_recovered_within_5_pct_mean"], 1), number(row["node_recovered_within_10_pct_mean"], 1), row["node_never_recovered_total"], stat(row, "fpr_event_ever_pct", 2), interval(row, "fpr_event_ever_pct", 2), row["fpr_event_total_ever_count"] + "/" + row["fpr_event_total_denominator"], number(row["fpr_event_node_round_pct_mean"], 3), number(row["harm_min_honest_trust_during_event_mean"], 3), number(row["harm_honest_stake_lost_at_event_end_pct_mean"], 2), number(row["harm_honest_stake_lost_at_horizon_pct_mean"], 2), number(row["harm_nodes_trust_recovered_but_stake_not_restored_mean"], 2), row["baseline_graph_degenerate_runs"] + "/" + row["baseline_graph_degenerate_defined_runs"]])
        sections.append("#### E3: " + group + " (" + str(len(rows)) + " cells)\n\n" + markdown(["Cell", "Label", "Method", "γ reading", "Change", "Recovery ± SD", "95% CI", "Rec/never", "Sustained ± SD", "Traj.", "Nodes ≤3 %", "≤5 %", "≤10 %", "Never", "FPR ever % ± SD", "95% CI", "Flag/denom", "Node-round %", "Min trust", "Stake end %", "Stake 139 %", "Trust back, stake not", "Degenerate"], rows))
    return "\n\n".join(sections)


def appendix_e4(cells):
    sections = []
    for group in [["E4-GRID", "AEWMA grid"], ["E4-DETECTION", "Detection sweep, no volatility"], ["E4-STATIC-REFERENCE", "Static reference"]]:
        rows = []
        for row in cells:
            if not row["run_label"].startswith(group[0]):
                continue
            window = row["primary_window"]
            prefix = "fpr_" + window + "_"
            reading = row["gamma_mode"][:3]
            if group[0] == "E4-DETECTION":
                reading = "–"
            rows.append([row["cell_id"], method_name(row), reading, number(row["beta_value"], 1), number(row["gamma"], 0), stat(row, "fresh_ttd_run_mean", 3), interval(row, "fresh_ttd_run_mean", 3), row["runs_status_complete"] + "/" + row["runs_status_partial_censored"] + "/" + row["runs_status_none_eligible"], number(row["coverage_all_pooled_pct"], 1), stat(row, prefix + "ever_pct", 2), interval(row, prefix + "ever_pct", 2), row[prefix + "total_ever_count"] + "/" + row[prefix + "total_denominator"], number(row[prefix + "end_pct_mean"], 2), number(row[prefix + "node_round_pct_mean"], 3), row[prefix + "total_preexisting_count"], number(row[prefix + "honest_stake_lost_cumulative_pct_mean"], 2), row["baseline_graph_degenerate_runs"] + "/" + row["baseline_graph_degenerate_defined_runs"]])
        sections.append("#### E4: " + group[1] + " (" + str(len(rows)) + " cells)\n\n" + markdown(["Cell", "Method", "γ reading", "β value", "γ", "TtD ± SD", "95% CI", "C/P/N", "Cov %", "FPR ever % ± SD", "95% CI", "Flag/denom", "End %", "Node-round %", "Pre-exist", "Stake lost %", "Degenerate"], rows))
    return "\n\n".join(sections)


def main():
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    e3 = shared.verified_table("E3", "cells")
    e4 = shared.verified_table("E4", "cells")
    paired = shared.verified_table("E3", "paired_fpr")
    windows = shared.verified_table("E3", "scoring_windows")
    labels = registry_overrides()
    tables = {}
    tables["e3_recovery"] = e3_recovery(e3)
    tables["e3_nodes"] = e3_nodes(e3)
    tables["e3_distribution"] = e3_distribution(e3)
    tables["e3_trust"] = e3_trust()
    tables["e3_static_excluding"] = e3_static_excluding()
    tables["e3_harm"] = e3_harm(e3)
    tables["e3_flag_counts"] = e3_flag_counts()
    tables["e3_alpha"] = e3_alpha()
    tables["e3_paired"] = e3_paired(paired)
    tables["e3_sensitivity"] = e3_group(e3, "SENSITIVITY", labels)
    tables["e3_diagnostic"] = e3_group(e3, "DIAGNOSTIC", labels)
    tables["e3_windows"] = e3_windows(e3, windows)
    tables["e3_graph"] = e3_graph(e3)
    for reading in ["std", "variance"]:
        for beta_mode in ["raw", "normalized"]:
            tables["grid_fpr_" + reading + "_" + beta_mode] = e4_grid(e4, reading, beta_mode, "fpr_event_ever_pct_mean", 0)
            tables["grid_ttd_" + reading + "_" + beta_mode] = e4_grid(e4, reading, beta_mode, "fresh_ttd_run_mean_mean", 2)
    tables["e4_gamma5"] = e4_gamma5(e4)
    tables["e4_detection"] = e4_detection(e4)
    tables["e4_static"] = e4_static(e4)
    tables["e4_regime"] = regime(e4)
    tables["e4_run_totals"] = e4_run_totals()
    tables["e4_agreement"] = e4_agreement()
    tables["appendix_e3"] = appendix_e3(e3)
    tables["appendix_e4"] = appendix_e4(e4)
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
