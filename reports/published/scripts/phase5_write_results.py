import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import phase3_write_results as shared
from phase3_write_results import group_of, interval, markdown, method_name, number, stat

ROOT = shared.ROOT
shared.RUN_ROOT = os.path.join(ROOT, "results", "published", "journal_R2_phase5")
EVIDENCE = os.path.join(ROOT, "reports", "published", "phase5_evidence")
TEMPLATE = os.path.join(ROOT, "reports", "published", "scripts", "phase5_results_template.md")
TARGET = os.path.join(ROOT, "reports", "published", "PHASE5_RESULTS.md")
METHODS = [["aewma", "raw", "AEWMA raw β"], ["aewma", "normalized", "AEWMA normalized β"], ["static", "not_applicable", "Static"]]
PRIMARY_N = ["10", "20", "50", "100"]
PAPER_TTD = {"10": "1.0 ± 0.0", "20": "1.8 ± 0.4", "50": "1.7 ± 0.5", "100": "1.9 ± 0.3"}
PAPER_E6 = {"3": "1.7 ± 0.5", "5": "2.0", "7": "2.0"}
PAPER_E6_STATIC = {"3": "8.4", "5": "not stated", "7": "10.7"}


def derived(name):
    rows = []
    with open(os.path.join(EVIDENCE, "derived", name), newline="") as handle:
        for row in csv.DictReader(handle):
            rows.append(row)
    return rows


def find(cells, label, n, attackers, spec, state, reading, event):
    for row in cells:
        if not row["run_label"].startswith(label) or row["N"] != n or row["n_attackers"] != attackers:
            continue
        if row["method"] != spec[0] or row["beta_mode"] != spec[1] or row["attacker_state"] != state:
            continue
        if event and (row["primary_window"] != "event" or row["gamma_mode"] != reading):
            continue
        if not event and row["primary_window"] != "post_switch":
            continue
        return row
    raise ValueError("no such cell")


def half_up(n):
    return {"10": "2", "20": "3", "50": "8", "100": "15"}[n]


def status(row):
    return row["runs_status_complete"] + " / " + row["runs_status_partial_censored"] + " / " + row["runs_status_none_eligible"]


def e5_ttd(cells):
    rows = []
    for n in PRIMARY_N:
        for spec in METHODS:
            row = find(cells, "PRIMARY", n, half_up(n), spec, "active", None, False)
            paper = "–"
            if spec[0] == "aewma":
                paper = PAPER_TTD[n]
            rows.append([n, half_up(n), spec[2], row["cell_id"], paper, stat(row, "fresh_ttd_run_mean", 2), interval(row, "fresh_ttd_run_mean", 2), row["fresh_ttd_run_mean_n"], status(row), number(row["coverage_all_pooled_pct"], 1), row["total_preflag_any_count"] + " / " + row["total_preflag_last_count"], number(row.get("alpha_at_first_malicious_round__applied_mean"), 4)])
    return markdown(["N", "|A|", "Method", "Cell", "Paper TtD", "Ours, mean ± SD", "95% CI", "Runs in TtD", "Complete / partial / none", "Coverage %", "Pre-flag any / last", "α at round 100"], rows)


def level_lookup():
    lookup = {}
    for row in derived("run_level_flagging_by_cell.csv"):
        lookup[row["cell_id"]] = row
    return lookup


def e5_fpr(cells, reading):
    lookup = level_lookup()
    rows = []
    for n in PRIMARY_N:
        for spec in METHODS:
            row = find(cells, "PRIMARY", n, half_up(n), spec, "active", reading, True)
            extra = lookup[row["cell_id"]]
            prefix = "fpr_event_"
            rows.append([n, half_up(n), spec[2], row["cell_id"], stat(row, prefix + "ever_pct", 2), interval(row, prefix + "ever_pct", 2), row[prefix + "total_ever_count"] + " / " + row[prefix + "total_denominator"], extra["runs_all_flagged"] + " / " + extra["runs_partly_flagged"] + " / " + extra["runs_none_flagged"], "[" + extra["posthoc_exact_affected_run_low_pct"] + ", " + extra["posthoc_exact_affected_run_high_pct"] + "]", number(row[prefix + "end_pct_mean"], 2), number(row[prefix + "node_round_pct_mean"], 3), row[prefix + "total_preexisting_count"], number(row[prefix + "honest_stake_lost_cumulative_pct_mean"], 2), stat(row, "fresh_ttd_run_mean", 2)])
    return markdown(["N", "|A|", "Method", "Cell", "Ever % ± SD", "Frozen 95% t-CI", "Flagged / denominator", "Runs all / some / none flagged", "Post-hoc exact, affected runs %", "End %", "Node-round %", "Pre-existing", "Honest stake lost %", "TtD ± SD"], rows)


def e5_states(cells):
    rows = []
    for state in ["active", "dormant", "none"]:
        for reading in ["std", "variance"]:
            for spec in METHODS:
                entry = [state, reading, spec[2]]
                for n in PRIMARY_N:
                    row = find(cells, "PRIMARY", n, half_up(n), spec, state, reading, True)
                    entry.append(number(row["fpr_event_ever_pct_mean"], 2) + " (" + row["fpr_event_total_ever_count"] + "/" + row["fpr_event_total_denominator"] + ")")
                rows.append(entry)
    return markdown(["Attackers", "γ reading", "Method", "N = 10", "N = 20", "N = 50", "N = 100"], rows)


def e5_other(cells, label):
    lookup = level_lookup()
    rows = []
    for row in cells:
        if not row["run_label"].startswith(label):
            continue
        if row["primary_window"] == "post_switch":
            kind = "TtD"
            fpr = number(row["fpr_post_switch_ever_pct_mean"], 2)
            flagged = "–"
            reading = "–"
        else:
            kind = "FPR at 5×"
            fpr = number(row["fpr_event_ever_pct_mean"], 2)
            flagged = row["fpr_event_total_ever_count"] + " / " + row["fpr_event_total_denominator"]
            reading = row["gamma_mode"]
        extra = lookup[row["cell_id"]]
        rows.append([row["N"], row["n_attackers"], kind, reading, method_name(row), row["cell_id"], stat(row, "fresh_ttd_run_mean", 2), fpr, flagged, extra["runs_all_flagged"] + " / " + extra["runs_partly_flagged"] + " / " + extra["runs_none_flagged"], row["baseline_graph_degenerate_runs"]])
    return markdown(["N", "|A|", "Design", "γ reading", "Method", "Cell", "TtD ± SD", "FPR ever %", "Flagged / denominator", "Runs all / some / none flagged", "Degenerate runs"], rows)


def e5_graph(cells):
    rows = []
    for n in PRIMARY_N:
        for spec in METHODS:
            ttd = find(cells, "PRIMARY", n, half_up(n), spec, "active", None, False)
            event = find(cells, "PRIMARY", n, half_up(n), spec, "active", "std", True)
            rows.append([n, spec[2], ttd["baseline_graph_degenerate_runs"] + " / " + ttd["baseline_graph_degenerate_defined_runs"], number(ttd["frac_rounds_complete_graph_mean"], 3), number(ttd["frac_rounds_singleton_mis_mean"], 3), ttd["singleton_ids_runs"] if ttd["singleton_ids_runs"] != "" else "–", number(ttd["attacker_in_mis_rounds_post_switch_mean"], 2), number(event["attacker_in_mis_rounds_post_switch_mean"], 2), ttd["baseline_honest_ever_flagged_total"]])
    return markdown(["N", "Method", "Baseline degenerate runs", "Complete-graph rounds (fraction)", "Singleton-set rounds (fraction)", "Singleton node: runs", "Attacker-in-set rounds, no volatility", "Attacker-in-set rounds, SD × 5", "Baseline honest flags"], rows)


def e6_primary(cells):
    rows = []
    for count in ["3", "5", "7"]:
        for spec in METHODS:
            for row in cells:
                if row["run_label"].startswith("PRIMARY") and row["n_attackers"] == count and row["method"] == spec[0] and row["beta_mode"] == spec[1]:
                    paper = PAPER_E6_STATIC[count]
                    if spec[0] == "aewma":
                        paper = PAPER_E6[count]
                    rows.append([count, spec[2], row["cell_id"], paper, stat(row, "fresh_ttd_run_mean", 2), interval(row, "fresh_ttd_run_mean", 2), row["fresh_ttd_run_mean_n"], status(row), number(row["coverage_all_pooled_pct"], 1), stat(row, "fpr_post_switch_ever_pct", 2), row["fpr_post_switch_total_ever_count"] + " / " + row["fpr_post_switch_total_denominator"], row["total_preflag_any_count"]])
    return markdown(["|A|", "Method", "Cell", "Paper TtD", "Ours, mean ± SD", "95% CI", "Runs in TtD", "Complete / partial / none", "Coverage %", "FPR ever % ± SD", "Flagged / denominator", "Pre-flagged"], rows)


def e6_paired(paired):
    rows = []
    for row in paired:
        if row["run_label"].startswith("PRIMARY") and row["eligibility_rule"] == "primary":
            rows.append([row["aewma_attackers"], "AEWMA " + row["beta_mode"] + " β vs static", row["status"], number(row["complete_mean_aewma"], 3), number(row["complete_mean_static"], 3), number(row["complete_paired_difference"], 3), "[" + number(row["complete_paired_ci_low"], 3) + ", " + number(row["complete_paired_ci_high"], 3) + "]", row["seeds_comparable_complete"], number(row["paper_style_reduction_pct"], 1)])
    return markdown(["Attacker-runs counted", "Comparison", "Status", "AEWMA", "Static", "Paired difference", "95% CI", "Seeds", "Reduction % (DERIVED)"], rows)


def e6_params(cells):
    rows = []
    for count in ["3", "5", "7"]:
        for spec in METHODS[:2]:
            for row in cells:
                if row["run_label"].startswith("PRIMARY") and row["n_attackers"] == count and row["method"] == spec[0] and row["beta_mode"] == spec[1]:
                    rows.append([count, spec[2], number(row["sigma_primary_window_mean_mean"], 4), number(row["alpha_at_first_malicious_round__applied_mean"], 4), number(row["fresh_ttd_run_mean_mean"], 3), number(row["attacker_in_mis_rounds_post_switch_mean"], 2)])
    return markdown(["|A|", "Method", "Mean σ_t, rounds 100–139", "α_t at round 100", "TtD", "Attacker-in-set rounds"], rows)


def e6_identity(cells):
    lookup = level_lookup()
    rows = []
    for count in ["3", "5", "7"]:
        for policy in ["highest", "random", "lowest"]:
            for spec in METHODS:
                for row in cells:
                    if row["n_attackers"] == count and row["identity_policy"] == policy and row["method"] == spec[0] and row["beta_mode"] == spec[1]:
                        extra = lookup[row["cell_id"]]
                        rows.append([count, policy, spec[2], row["cell_id"], stat(row, "fresh_ttd_run_mean", 2), status(row), number(row["coverage_all_pooled_pct"], 1), number(row["fresh_ttd_km_restricted_mean"], 2), stat(row, "fpr_post_switch_ever_pct", 2), row["fpr_post_switch_total_ever_count"] + " / " + row["fpr_post_switch_total_denominator"], row["node0_designated_runs"], extra["node0_attacker_runs_flagged"] + " / " + extra["node0_honest_runs_flagged"], number(row["frac_rounds_singleton_mis_mean"], 3), number(row["attacker_in_mis_rounds_post_switch_mean"], 2)])
    return markdown(["|A|", "IDs", "Method", "Cell", "TtD ± SD", "Complete / partial / none", "Coverage %", "KM mean", "FPR ever % ± SD", "Flagged / denominator", "Node 0 attacker runs", "Flagged runs: node 0 attacker / honest", "Singleton-set rounds", "Attacker-in-set rounds"], rows)


def timing_official():
    registry = {}
    with open(os.path.join(ROOT, "reports", "published", "EXPERIMENT_REGISTRY.json")) as handle:
        for cell in json.load(handle)["cells"]:
            registry[cell["cell_id"]] = cell
    groups = {}
    with open(os.path.join(EVIDENCE, "logs", "timing.csv"), newline="") as handle:
        for row in csv.DictReader(handle):
            cell = registry[row["cell_id"]]
            key = (cell["overrides"].get("N", 20), cell["method"])
            if key not in groups:
                groups[key] = []
            groups[key].append(float(row["seconds_per_written_run"]))
    rows = []
    for key in sorted(groups):
        total = 0.0
        for value in groups[key]:
            total = total + value
        rows.append([key[0], key[1], key[0] * (key[0] - 1) // 2, len(groups[key]), number(total / len(groups[key]), 4), number(min(groups[key]), 4), number(max(groups[key]), 4)])
    return markdown(["N", "Method", "Pairwise updates per round", "Cells", "Seconds per run, mean", "Lowest cell", "Highest cell"], rows)


def timing_profile():
    data = derived("timing_profile_by_N.csv")
    data.sort(key=profile_key)
    rows = []
    for row in data:
        rows.append([row["N"], row["method"], row["pairwise_updates_per_round"], number(row["microseconds_per_round"], 1), number(row["microseconds_per_round__edge_weight_update"], 1), number(row["microseconds_per_round__graph_thresholding"], 1), number(row["microseconds_per_round__greedy_MIS"], 1), number(row["microseconds_per_round__trust_averages"], 1), number(row["microseconds_per_round__slashing"], 1), number(row["microseconds_per_round__consensus_value"], 1), number(row["microseconds_per_round__other"], 1), number(row["peak_traced_mib_one_run"], 2)])
    return markdown(["N", "Method", "Pairs", "Whole round, µs", "Edge update", "Graph threshold", "Greedy MIS", "Trust", "Slashing", "Consensus", "Other", "Peak MiB, one run"], rows)


def profile_key(row):
    return (row["method"], int(row["N"]))


def timing_slopes():
    rows = []
    for row in derived("timing_loglog_slopes.csv"):
        rows.append([row["method"], row["quantity"].replace("microseconds_per_round__", "").replace("_", " "), row["points"], number(row["log_log_slope_on_N"], 2)])
    return markdown(["Method", "Quantity", "N values", "Log-log slope on N"], rows)


def bounded():
    lookup = level_lookup()
    rows = []
    for row in derived("fpr_t_intervals_outside_0_100.csv"):
        extra = lookup[row["cell_id"]]
        affected = int(extra["runs_all_flagged"]) + int(extra["runs_partly_flagged"])
        rows.append([row["cell_id"], "N = " + extra["N"] + ", AEWMA " + extra["beta_mode"] + " β, " + extra["gamma_mode"], number(row["fpr_ever_mean_pct"], 0), "[" + number(row["frozen_t_ci_low"], 2) + ", " + number(row["frozen_t_ci_high"], 2) + "]", str(affected) + " of " + extra["runs_total"], "[" + extra["posthoc_exact_affected_run_low_pct"] + ", " + extra["posthoc_exact_affected_run_high_pct"] + "]"])
    return markdown(["Cell", "Setting", "FPR %", "Frozen t-interval %", "Affected runs", "Post-hoc exact %"], rows)


def cross_phase():
    data = derived("cross_phase_seed_agreement.csv")
    equal = 0
    different = 0
    for row in data:
        equal = equal + int(row["seeds_equal"])
        different = different + int(row["seeds_different"])
    return markdown(["Phase 5 cells with a Phase 3 partner", "Seed records equal", "Seed records different"], [[len(data), equal, different]])


def target_csv(e5, e6):
    rows = []
    for n in PRIMARY_N:
        for spec in METHODS[:2]:
            row = find(e5, "PRIMARY", n, half_up(n), spec, "active", None, False)
            rows.append({"claim": "E5 TtD", "setting": "N=" + n + ",|A|=" + half_up(n) + " (A-19)", "reading": spec[2], "paper": PAPER_TTD[n], "ours_mean": row["fresh_ttd_run_mean_mean"], "ours_sd": row["fresh_ttd_run_mean_sd"], "ours_ci_low": row["fresh_ttd_run_mean_ci_low"], "ours_ci_high": row["fresh_ttd_run_mean_ci_high"], "n": row["fresh_ttd_run_mean_n"]})
        for reading in ["std", "variance"]:
            for spec in METHODS:
                row = find(e5, "PRIMARY", n, half_up(n), spec, "active", reading, True)
                paper = "< 0.15%"
                if n == "100":
                    paper = "0.12%"
                if spec[0] == "static":
                    paper = "5.4%-8.7% across N"
                rows.append({"claim": "E5 FPR at 5x", "setting": "N=" + n + ",|A|=" + half_up(n) + ",gamma=" + reading, "reading": spec[2], "paper": paper, "ours_mean": row["fpr_event_ever_pct_mean"], "ours_sd": row["fpr_event_ever_pct_sd"], "ours_ci_low": row["fpr_event_ever_pct_ci_low"], "ours_ci_high": row["fpr_event_ever_pct_ci_high"], "n": row["trials_found"]})
    for count in ["3", "5", "7"]:
        for spec in METHODS:
            for row in e6:
                if row["run_label"].startswith("PRIMARY") and row["n_attackers"] == count and row["method"] == spec[0] and row["beta_mode"] == spec[1]:
                    paper = PAPER_E6_STATIC[count]
                    if spec[0] == "aewma":
                        paper = PAPER_E6[count]
                    rows.append({"claim": "E6 TtD", "setting": "N=20,|A|=" + count, "reading": spec[2], "paper": paper, "ours_mean": row["fresh_ttd_run_mean_mean"], "ours_sd": row["fresh_ttd_run_mean_sd"], "ours_ci_low": row["fresh_ttd_run_mean_ci_low"], "ours_ci_high": row["fresh_ttd_run_mean_ci_high"], "n": row["fresh_ttd_run_mean_n"]})
    with open(os.path.join(EVIDENCE, "published_target_comparison.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def appendix(cells, experiment):
    sections = []
    for group in ["PRIMARY-BY-PROVENANCE", "SENSITIVITY", "EXTENSION"]:
        rows = []
        for row in cells:
            if group_of_extended(row) != group:
                continue
            window = row["primary_window"]
            prefix = "fpr_" + window + "_"
            reading = row["gamma_mode"][:3]
            if row["event_start"] == "":
                reading = "–"
            status_text = "–"
            if row.get("runs_status_complete") not in [None, ""]:
                status_text = row["runs_status_complete"] + "/" + row["runs_status_partial_censored"] + "/" + row["runs_status_none_eligible"]
            preflag = "–"
            if row.get("total_preflag_any_count") not in [None, ""]:
                preflag = row["total_preflag_any_count"] + "/" + row["total_preflag_last_count"]
            rows.append([row["cell_id"], row["run_label"].split(";")[-1] if ";" in row["run_label"] else row["run_label"], method_name(row), row["N"], row["n_attackers"], row["attacker_state"], row["identity_policy"], reading, number(row["gamma"], 0), stat(row, "fresh_ttd_run_mean", 2), interval(row, "fresh_ttd_run_mean", 2), status_text, number(row.get("coverage_all_pooled_pct"), 1), number(row.get("fresh_ttd_km_restricted_mean"), 2), preflag, stat(row, prefix + "ever_pct", 2), interval(row, prefix + "ever_pct", 2), row[prefix + "total_ever_count"] + "/" + row[prefix + "total_denominator"], number(row[prefix + "end_pct_mean"], 2), number(row[prefix + "node_round_pct_mean"], 3), row[prefix + "total_preexisting_count"], number(row[prefix + "honest_stake_lost_cumulative_pct_mean"], 2), row["baseline_graph_degenerate_runs"] + "/" + row["baseline_graph_degenerate_defined_runs"], number(row["frac_rounds_singleton_mis_mean"], 3)])
        if len(rows) > 0:
            sections.append("#### " + experiment + ": " + group + " (" + str(len(rows)) + " cells)\n\n" + markdown(["Cell", "Label", "Method", "N", "|A|", "Attackers", "IDs", "γ reading", "γ", "TtD ± SD", "95% CI", "C/P/N", "Cov %", "KM", "Pre-flag any/last", "FPR ever % ± SD", "95% CI", "Flag/denom", "End %", "Node-round %", "Pre-exist", "Stake lost %", "Degenerate", "Singleton"], rows))
    return "\n\n".join(sections)


def group_of_extended(row):
    for group in ["PRIMARY-BY-PROVENANCE", "SENSITIVITY", "EXTENSION"]:
        if row["run_label"].startswith(group):
            return group
    return "OTHER"


def main():
    e5 = shared.verified_table("E5", "cells")
    e6 = shared.verified_table("E6", "cells")
    paired = shared.verified_table("E6", "paired_ttd")
    target_csv(e5, e6)
    tables = {}
    tables["e5_ttd"] = e5_ttd(e5)
    tables["e5_fpr_std"] = e5_fpr(e5, "std")
    tables["e5_fpr_variance"] = e5_fpr(e5, "variance")
    tables["e5_states"] = e5_states(e5)
    tables["e5_sensitivity"] = e5_other(e5, "SENSITIVITY")
    tables["e5_extension"] = e5_other(e5, "EXTENSION")
    tables["e5_graph"] = e5_graph(e5)
    tables["e6_primary"] = e6_primary(e6)
    tables["e6_paired"] = e6_paired(paired)
    tables["e6_params"] = e6_params(e6)
    tables["e6_identity"] = e6_identity(e6)
    tables["timing_official"] = timing_official()
    tables["timing_profile"] = timing_profile()
    tables["timing_slopes"] = timing_slopes()
    tables["bounded"] = bounded()
    tables["cross_phase"] = cross_phase()
    tables["appendix_e5"] = appendix(e5, "E5")
    tables["appendix_e6"] = appendix(e6, "E6")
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
