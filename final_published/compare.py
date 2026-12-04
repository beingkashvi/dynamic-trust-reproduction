import csv
import os

from final_published import aggregate

ROOT = aggregate.ROOT
REPORTS = os.path.join(ROOT, "reports", "published")
OFFICIAL = {
    "E1": "results/published/journal_R2/official/E1/analysis_A1__ba3f93a4a343/",
    "E2": "results/published/journal_R2/official/E2/analysis_A1__ba3f93a4a343/",
    "A29": "results/published/journal_R2/official/A29/analysis_A1__ba3f93a4a343/",
    "E3": "results/published/journal_R2_phase4/official/E3/analysis_A1__ba3f93a4a343/",
    "E4": "results/published/journal_R2_phase4/official/E4/analysis_A1__ba3f93a4a343/",
    "E5": "results/published/journal_R2_phase5/official/E5/analysis_A1__ba3f93a4a343/",
    "E6": "results/published/journal_R2_phase5/official/E6/analysis_A1__ba3f93a4a343/",
}
PROFILE_NAMES = {
    "journal_raw_beta__variance_gamma": "AEWMA raw beta",
    "journal_normalized_beta__variance_gamma": "AEWMA normalized beta",
    "journal_raw_beta__std_gamma": "AEWMA raw beta",
    "journal_normalized_beta__std_gamma": "AEWMA normalized beta",
}
COLUMNS = ["comparison_id", "experiment", "paper_claim", "paper_value", "paper_value_kind", "paper_location", "method_and_reading", "beta_reading", "gamma_reading", "configuration", "cell_id", "metric", "metric_definition", "trials", "unit_of_inference", "denominator", "reproduced_value", "reproduced_sd", "ci_low", "ci_high", "ci_method", "supplementary_interval", "comparison_status", "verdict", "note", "source_file"]
CI_T = "frozen registered Student-t 95% CI of the run-level mean (n - 1 df), recomputed in Phase 8"
CI_NONE = "none"


def load_cells(derived):
    cells = {}
    for row in aggregate.read_csv(os.path.join(derived, "recomputed_cells.csv")):
        cells[row["cell_id"]] = row
    return cells


def number(text):
    if text is None or text == "":
        return None
    return float(text)


def fmt(value, digits):
    if value is None:
        return ""
    return format(value, "." + str(digits) + "f")


def method_label(cell):
    if cell["method"] == "static":
        return "Static cumulative (Eq. 2)"
    return PROFILE_NAMES[cell["profile"]]


def beta_reading(cell):
    if cell["method"] == "static":
        return "not applicable"
    if cell["beta_mode"] == "raw":
        return "raw beta = 1.0 (Eq. 11)"
    return "normalized beta* = 1.0 (Eq. 12)"


def gamma_reading(cell):
    if cell["gamma"] == "":
        return "no volatility"
    if cell["gamma_mode"] == "std":
        return "SD x gamma (Sec. 7.1 text, textual anchor for E2/E4/E5)"
    return "variance x gamma (Eq. 5; textual anchor for E3)"


def configuration(cell):
    parts = ["N=" + cell["N"], "malicious=" + cell["malicious_attackers"], "attackers " + cell["attacker_state"] + " (" + cell["identity_policy"] + " IDs)", "theta=" + cell["theta_multiplier"] + " mu_d " + cell["theta_policy"], "greedy MIS", "window " + cell["window"]]
    if cell["gamma"] != "":
        parts.append("gamma=" + cell["gamma"] + " schedule " + cell["schedule"])
    return "; ".join(parts)


def require(cell, expected):
    for key in expected:
        if key == "label":
            if expected[key] not in cell["labels"].split(";"):
                raise ValueError(cell["cell_id"] + " is not labelled " + expected[key])
            continue
        if str(cell[key]) != str(expected[key]):
            raise ValueError(cell["cell_id"] + " has " + key + "=" + str(cell[key]) + ", expected " + str(expected[key]))


def base_row(claim, cell, metric, definition):
    row = {}
    for column in COLUMNS:
        row[column] = ""
    row["comparison_id"] = claim["id"]
    row["experiment"] = claim["experiment"]
    row["paper_claim"] = claim["claim"]
    row["paper_value"] = claim["value"]
    row["paper_value_kind"] = claim["kind"]
    row["paper_location"] = claim["where"]
    if cell is not None:
        row["method_and_reading"] = method_label(cell)
        row["beta_reading"] = beta_reading(cell)
        row["gamma_reading"] = gamma_reading(cell)
        row["configuration"] = configuration(cell)
        row["cell_id"] = cell["cell_id"]
        row["trials"] = cell["trials"]
        row["unit_of_inference"] = "simulation run (trial); oracles within a run are not independent"
        row["source_file"] = OFFICIAL[cell["experiment"]] + cell["experiment"] + "_cells.csv; recomputed from raw records in reports/published/phase8_evidence/derived/recomputed_cells.csv"
    row["metric"] = metric
    row["metric_definition"] = definition
    return row


def ttd_row(claim, cell, verdict, note):
    row = base_row(claim, cell, "fresh TtD, run mean", "Inclusive rounds from the first malicious round (round 100 = 1) until trust < tau, eligible attackers only; run TtD = mean over the run's attackers; runs complete only if every eligible attacker is detected")
    row["denominator"] = cell["runs_complete"] + " complete of " + cell["trials"] + " runs (partial " + cell["runs_partial_censored"] + ", none eligible " + cell["runs_none_eligible"] + ")"
    row["reproduced_value"] = fmt(number(cell["ttd_run_mean"]), 3)
    row["reproduced_sd"] = fmt(number(cell["ttd_run_sd"]), 3)
    row["ci_low"] = fmt(number(cell["ttd_run_ci_low"]), 3)
    row["ci_high"] = fmt(number(cell["ttd_run_ci_high"]), 3)
    row["ci_method"] = CI_T
    row["comparison_status"] = claim["status"]
    row["verdict"] = verdict
    row["note"] = note
    return row


def fpr_row(claim, cell, verdict, note):
    row = base_row(claim, cell, "FPR ever-flagged %, run mean", "Per run: 100 x distinct honest oracles flagged at least once in the window / honest oracles (A-14 primary); mean over runs. End-of-window and node-round FPR are separate metrics")
    row["denominator"] = cell["fpr_ever_flagged_pooled"] + " / " + cell["fpr_denominator_pooled"] + " pooled honest node-runs (not independent); runs with any honest flag " + cell["runs_with_any_honest_flag"] + " / " + cell["trials"] + "; end-of-window " + fmt(number(cell["fpr_end_mean"]), 2) + "%; node-round " + fmt(number(cell["fpr_node_round_mean"]), 3) + "%"
    row["reproduced_value"] = fmt(number(cell["fpr_ever_mean"]), 2)
    row["reproduced_sd"] = fmt(number(cell["fpr_ever_sd"]), 2)
    row["ci_low"] = fmt(number(cell["fpr_ever_ci_low"]), 2)
    row["ci_high"] = fmt(number(cell["fpr_ever_ci_high"]), 2)
    row["ci_method"] = CI_T + "; may extend outside 0-100 for near-binary outcomes"
    row["supplementary_interval"] = "post-hoc Clopper-Pearson 95% for share of runs with any honest flag: [" + fmt(number(cell["affected_runs_exact_ci_low_pct"]), 2) + ", " + fmt(number(cell["affected_runs_exact_ci_high_pct"]), 2) + "]%"
    row["comparison_status"] = claim["status"]
    row["verdict"] = verdict
    row["note"] = note
    return row


def recovery_row(claim, cell, verdict, note):
    row = base_row(claim, cell, "per-run recovery rounds", "Run's honest-mean trust returns within epsilon = 0.01 of its round-74 value, strict, first crossing, round 86 = 1 (A-26); never-recovered runs counted, not imputed")
    row["denominator"] = cell["recovery_run_n"] + " recovered of " + cell["trials"] + " runs; never " + cell["recovery_runs_never"] + "; mean-trajectory recovery " + cell["recovery_mean_trajectory"] + " rounds"
    row["reproduced_value"] = fmt(number(cell["recovery_run_mean"]), 2)
    row["reproduced_sd"] = fmt(number(cell["recovery_run_sd"]), 2)
    row["ci_low"] = fmt(number(cell["recovery_run_ci_low"]), 2)
    row["ci_high"] = fmt(number(cell["recovery_run_ci_high"]), 2)
    row["ci_method"] = CI_T
    row["comparison_status"] = claim["status"]
    row["verdict"] = verdict
    row["note"] = note
    return row


def trust_row(claim, cell, field, label, verdict, note):
    row = base_row(claim, cell, label, "Honest-mean trust per run from the stored per-round trace (every E3 record), mean and SD over runs; DERIVED from raw records, not an official table column")
    row["denominator"] = cell["trials"] + " runs x all honest oracles (run-level mean)"
    row["reproduced_value"] = fmt(number(cell[field + "_mean"]), 3)
    row["reproduced_sd"] = fmt(number(cell[field + "_sd"]), 3)
    row["ci_method"] = CI_NONE
    row["comparison_status"] = claim["status"]
    row["verdict"] = verdict
    row["note"] = note
    row["source_file"] = "recomputed from raw records (trace.honest_mean_trust) in reports/published/phase8_evidence/derived/recomputed_cells.csv; not an official table value"
    return row


def share_row(claim, cell, verdict, note):
    row = base_row(claim, cell, "% runs with every attacker detected within 2 rounds", "Share of runs that are complete with no pre-flag or censoring and maximum fresh TtD <= 2")
    row["denominator"] = cell["trials"] + " runs"
    row["reproduced_value"] = fmt(number(cell["runs_all_detected_within_2_pct"]), 1)
    row["ci_method"] = CI_NONE
    row["comparison_status"] = claim["status"]
    row["verdict"] = verdict
    row["note"] = note
    row["source_file"] = "recomputed from raw records in reports/published/phase8_evidence/derived/recomputed_cells.csv"
    return row


def paired_reduction(experiment, aewma, static):
    path = os.path.join(ROOT, OFFICIAL[experiment], experiment + "_paired_ttd.csv")
    for row in aggregate.read_csv(path):
        if row["aewma_cell"] == aewma and row["static_cell"] == static and row["eligibility_rule"] == "primary":
            return row
    raise ValueError("no paired row " + aewma + " " + static)


def paired_fpr(experiment, aewma, static):
    path = os.path.join(ROOT, OFFICIAL[experiment], experiment + "_paired_fpr.csv")
    for row in aggregate.read_csv(path):
        if row["aewma_cell"] == aewma and row["static_cell"] == static and row["metric"] == "fpr:ever_pct" and row["scoring_role"] == "PRIMARY":
            return row
    raise ValueError("no paired fpr row " + aewma + " " + static)


def reduction_row(claim, experiment, aewma_cell, static_cell, verdict, note):
    paired = paired_reduction(experiment, aewma_cell["cell_id"], static_cell["cell_id"])
    row = base_row(claim, aewma_cell, "TtD reduction %, DERIVED", "100 x (static mean - AEWMA mean) / static mean on paired seeds with identical eligible attackers and complete detection in both (COMPLETE_COMPARABLE only)")
    row["cell_id"] = aewma_cell["cell_id"] + " vs " + static_cell["cell_id"]
    row["denominator"] = paired["seeds_comparable_complete"] + " of " + paired["seeds"] + " paired seeds; status " + paired["status"]
    row["reproduced_value"] = fmt(number(paired["paper_style_reduction_pct"]), 1)
    row["ci_low"] = ""
    row["ci_method"] = "paired difference " + fmt(number(paired["complete_paired_difference"]), 3) + " rounds, Student-t 95% CI [" + fmt(number(paired["complete_paired_ci_low"]), 3) + ", " + fmt(number(paired["complete_paired_ci_high"]), 3) + "]"
    row["comparison_status"] = claim["status"]
    row["verdict"] = verdict
    row["note"] = note
    row["source_file"] = OFFICIAL[experiment] + experiment + "_paired_ttd.csv (recomputed from raw records by the Phase 8 aggregator)"
    return row


def fpr_reduction_row(claim, aewma_cell, static_cell, verdict, note):
    paired = paired_fpr("E2", aewma_cell["cell_id"], static_cell["cell_id"])
    row = base_row(claim, aewma_cell, "FPR reduction %, DERIVED", "100 x (static - AEWMA) / static ever-FPR on paired seeds; undefined when the static mean is 0")
    row["cell_id"] = aewma_cell["cell_id"] + " vs " + static_cell["cell_id"]
    row["denominator"] = paired["seeds_defined"] + " paired seeds"
    row["reproduced_value"] = paired["improvement_status"]
    row["ci_method"] = "paired difference AEWMA - static " + fmt(number(paired["paired_mean_difference"]), 2) + " points, Student-t 95% CI [" + fmt(number(paired["paired_ci_low"]), 2) + ", " + fmt(number(paired["paired_ci_high"]), 2) + "]"
    row["comparison_status"] = claim["status"]
    row["verdict"] = verdict
    row["note"] = note
    row["source_file"] = "results/published/journal_R2/official/E2/analysis_A1__ba3f93a4a343/E2_paired_fpr.csv (recomputed by the Phase 8 aggregator)"
    return row


def select(cells, conditions):
    found = []
    for cell_id in sorted(cells.keys()):
        cell = cells[cell_id]
        good = True
        for key in conditions:
            if key == "label":
                if conditions[key] not in cell["labels"].split(";"):
                    good = False
            elif str(cell[key]) != str(conditions[key]):
                good = False
        if good:
            found.append(cell)
    return found


def e4_range_row(claim, cells, axis, gamma_mode, low, high, verdict, note):
    chosen = []
    for cell in select(cells, {"experiment": "E4", "label": "E4-GRID", "beta_mode": axis, "gamma_mode": gamma_mode, "gamma": "5"}):
        value = number(cell["beta_value_configured"])
        if value >= low - 1e-9 and value <= high + 1e-9:
            chosen.append(cell)
    if len(chosen) == 0:
        raise ValueError("no E4 cells for " + claim["id"])
    fprs = []
    ttds = []
    flagged = 0
    denominator = 0
    for cell in chosen:
        fprs.append(number(cell["fpr_ever_mean"]))
        ttds.append(number(cell["ttd_run_mean"]))
        flagged = flagged + int(cell["fpr_ever_flagged_pooled"])
        denominator = denominator + int(cell["fpr_denominator_pooled"])
    row = base_row(claim, chosen[0], "FPR ever-flagged % range over cells, gamma = 5", "Per-cell run-mean ever-FPR at gamma = 5 for each beta in the range; minimum to maximum, with TtD range")
    if axis == "raw":
        row["method_and_reading"] = "AEWMA raw beta"
        row["beta_reading"] = "raw beta in [" + str(low) + ", " + str(high) + "] (horizontal axis read as raw beta)"
    else:
        row["method_and_reading"] = "AEWMA normalized beta"
        row["beta_reading"] = "beta* in [" + str(low) + ", " + str(high) + "] (horizontal axis read as beta*)"
    row["cell_id"] = str(len(chosen)) + " E4 grid cells"
    row["trials"] = str(50 * len(chosen)) + " (50 per cell)"
    row["denominator"] = str(flagged) + " / " + str(denominator) + " pooled honest node-runs"
    row["reproduced_value"] = fmt(min(fprs), 0) + " to " + fmt(max(fprs), 0) + "% FPR; TtD " + fmt(min(ttds), 2) + " to " + fmt(max(ttds), 2)
    row["ci_method"] = "per-cell frozen Student-t intervals in E4_cells.csv; grid is descriptive, no multiplicity adjustment"
    row["comparison_status"] = claim["status"]
    row["verdict"] = verdict
    row["note"] = note
    row["source_file"] = OFFICIAL["E4"] + "E4_cells.csv (recomputed from raw records)"
    return row


def claim(identifier, experiment, text, value, kind, where, status):
    return {"id": identifier, "experiment": experiment, "claim": text, "value": value, "kind": kind, "where": where, "status": status}


def build_rows(cells):
    rows = []
    primary = "PRIMARY-BY-PROVENANCE"

    def get(cell_id, expected):
        cell = cells[cell_id]
        require(cell, expected)
        return cell

    e1_raw = get("E1-f9670c8db5", {"experiment": "E1", "method": "aewma", "beta_mode": "raw", "N": 20, "malicious_attackers": 3, "identity_policy": "highest", "label": primary})
    e1_norm = get("E1-cc818a5b33", {"experiment": "E1", "method": "aewma", "beta_mode": "normalized", "N": 20, "malicious_attackers": 3, "identity_policy": "highest", "label": primary})
    e1_static = get("E1-bc74d50328", {"experiment": "E1", "method": "static", "N": 20, "malicious_attackers": 3, "identity_policy": "highest", "label": primary})
    c = claim("E1-TTD-STATIC", "E1", "Static TtD under whitewashing", "8.5 ± 0.6 [8.4, 8.6]", "PUBLISHED-TABLE", "Table 4, p. 12; text p. 11", "VALID")
    rows.append(ttd_row(c, e1_static, "DOES NOT REPRODUCE", "Close (-0.46 rounds) but the 95% intervals do not overlap and the SD is about 4.5x smaller; consensus set is node 0 alone in about 95% of rounds (static degeneracy)"))
    c = claim("E1-TTD-AEWMA", "E1", "AEWMA TtD under whitewashing", "1.7 ± 0.5 [1.6, 1.8]", "PUBLISHED-TABLE", "Table 4, p. 12; text p. 11", "VALID")
    rows.append(ttd_row(c, e1_raw, "DOES NOT REPRODUCE", "Every attacker crosses in the first malicious round because alpha_100 = 0.386 exceeds the one-round threshold of about 0.351"))
    rows.append(ttd_row(c, e1_norm, "DOES NOT REPRODUCE", "Effective beta 19.9 gives alpha_100 = 0.036, so AEWMA is slower than static"))
    c = claim("E1-REDUCTION", "E1", "TtD reduction AEWMA vs static", "about 80%", "PUBLISHED-TABLE", "Table 4, p. 12; abstract p. 1", "VALID")
    rows.append(reduction_row(c, "E1", e1_raw, e1_static, "DIRECTION ONLY", "Faster than static as claimed, but by more than the paper reports and with neither TtD matching"))
    rows.append(reduction_row(c, "E1", e1_norm, e1_static, "DOES NOT REPRODUCE", "Negative: AEWMA slower than static"))
    c = claim("E1-WITHIN2", "E1", "95% of runs detect within 2 rounds", "95%", "PUBLISHED-TEXT", "p. 11", "VALID")
    rows.append(share_row(c, e1_raw, "MATCHES", "Threshold claim holds (all runs at 1 round); the implied 1/2-round mixture of the paper is not seen"))
    rows.append(share_row(c, e1_norm, "DOES NOT REPRODUCE", "No run detects within 2 rounds"))
    c = claim("E1-FIG3", "E1", "Static honest trust near round 100 (Fig. 3)", "about 0.80", "FIGURE-APPROX", "Fig. 3, p. 12", "UNAVAILABLE")
    row = base_row(c, e1_static, "honest mean trust, round 99", "Per-round trust is stored for 2 seeds per E1 cell only")
    row["comparison_status"] = "UNAVAILABLE"
    row["verdict"] = "AMBIGUOUS/NOT IDENTIFIABLE"
    row["note"] = "Not recomputed in Phase 8: E1 stores per-round trust for 2 seeds only. Phase 3 reported 0.841 at round 99 from those traces; figure values are approximate"
    rows.append(row)

    groups = [
        ["std", "5", "E2-7544aed3c1", "E2-cd3df901f9", "E2-016e1a9391"],
        ["variance", "5", "E2-7d9ed6015e", "E2-f4a5b4ab42", "E2-f728639e03"],
        ["std", "4", "E2-6fa88fc46f", "E2-af53dc3d1b", "E2-1c61e386af"],
        ["variance", "4", "E2-84acf454b4", "E2-396fe591d2", "E2-40cd8b0e9f"],
        ["std", "1", "E2-6cc8fc19ea", "E2-9afb9a344e", "E2-8376d13495"],
        ["variance", "1", "E2-a90520572d", "E2-3b3ea09403", "E2-79c4ce47ad"],
    ]
    e2 = {}
    for group in groups:
        base = {"experiment": "E2", "gamma_mode": group[0], "gamma": group[1], "N": 20, "malicious_attackers": 3, "attacker_state": "active", "identity_policy": "highest", "label": primary, "theta_multiplier": "3.0"}
        raw_expect = dict(base)
        raw_expect["method"] = "aewma"
        raw_expect["beta_mode"] = "raw"
        norm_expect = dict(base)
        norm_expect["method"] = "aewma"
        norm_expect["beta_mode"] = "normalized"
        static_expect = dict(base)
        static_expect["method"] = "static"
        e2[group[0] + group[1]] = [get(group[2], raw_expect), get(group[3], norm_expect), get(group[4], static_expect)]
    c = claim("E2-FPR5-STATIC", "E2", "Static FPR at 5x volatility", "6.9% ± 8.5% [5.2, 8.6]", "PUBLISHED-TABLE", "Table 4, p. 12; text p. 12", "PARTIAL")
    rows.append(fpr_row(c, e2["std5"][2], "DOES NOT REPRODUCE", "No honest flag: 40-round exposure leaves honest weight to node 0 near 17.5, below the 28.86 threshold"))
    rows.append(fpr_row(c, e2["variance5"][2], "DOES NOT REPRODUCE", "No honest flag"))
    c = claim("E2-FPR5-AEWMA", "E2", "AEWMA FPR at 5x volatility", "0.06% ± 0.59% [0.0, 0.2]", "PUBLISHED-TABLE", "Table 4, p. 12; text p. 12", "PARTIAL")
    rows.append(fpr_row(c, e2["std5"][0], "DOES NOT REPRODUCE", "Consensus capture: in every flagged run each honest-flag round has an attackers-only consensus set (project-generated audit)"))
    rows.append(fpr_row(c, e2["std5"][1], "DOES NOT REPRODUCE", "Consensus capture, as above"))
    rows.append(fpr_row(c, e2["variance5"][0], "APPROXIMATES", "Inside the paper's interval with zero flags; the paired static value is also 0, so the claimed reduction is undefined"))
    rows.append(fpr_row(c, e2["variance5"][1], "APPROXIMATES", "As above"))
    c = claim("E2-FPR-REDUCTION", "E2", "FPR reduction at 5x", "99%", "PUBLISHED-TABLE", "Table 4, p. 12; text p. 12", "UNDEFINED")
    rows.append(fpr_reduction_row(c, e2["std5"][0], e2["std5"][2], "DOES NOT REPRODUCE", "Static is 0, so no ratio exists; AEWMA has more false positives than static"))
    rows.append(fpr_reduction_row(c, e2["std5"][1], e2["std5"][2], "DOES NOT REPRODUCE", "As above"))
    rows.append(fpr_reduction_row(c, e2["variance5"][0], e2["variance5"][2], "DOES NOT REPRODUCE", "Both 0; ratio undefined"))
    rows.append(fpr_reduction_row(c, e2["variance5"][1], e2["variance5"][2], "DOES NOT REPRODUCE", "Both 0; ratio undefined"))
    c = claim("E2-FPR1", "E2", "Near-zero FPR for both methods at 1x", "0% (both)", "PUBLISHED-TEXT", "p. 12; Fig. 4", "VALID")
    for key in ["std1", "variance1"]:
        for cell in e2[key]:
            rows.append(fpr_row(c, cell, "MATCHES", "No honest flag at 1x"))
    c = claim("E2-FPR4-AEWMA", "E2", "Small non-zero AEWMA bar at 4x (Fig. 4)", "small, non-zero", "FIGURE-APPROX", "Fig. 4, p. 12", "PARTIAL")
    for key in ["std4", "variance4"]:
        rows.append(fpr_row(c, e2[key][0], "DOES NOT REPRODUCE", "Zero at 4x; figure value is approximate"))
        rows.append(fpr_row(c, e2[key][1], "DOES NOT REPRODUCE", "Zero at 4x; figure value is approximate"))

    e3 = {}
    for spec in [["variance", "E3-08b8edf6bd", "E3-82124cd3d3", "E3-c083c56f82"], ["std", "E3-c5ab4e42f9", "E3-9598282076", "E3-6a4b92eb9f"]]:
        base = {"experiment": "E3", "gamma_mode": spec[0], "gamma": "50", "N": 20, "malicious_attackers": 0, "label": primary}
        raw_expect = dict(base)
        raw_expect["method"] = "aewma"
        raw_expect["beta_mode"] = "raw"
        norm_expect = dict(base)
        norm_expect["method"] = "aewma"
        norm_expect["beta_mode"] = "normalized"
        static_expect = dict(base)
        static_expect["method"] = "static"
        e3[spec[0]] = [get(spec[1], raw_expect), get(spec[2], norm_expect), get(spec[3], static_expect)]
    c = claim("E3-RECOVERY", "E3", "AEWMA per-run recovery after the flash crash", "4.7 ± 0.8 [4.5, 4.9]", "PUBLISHED-TEXT", "p. 13; Sec. 7.4 p. 14", "PARTIAL")
    rows.append(recovery_row(c, e3["variance"][0], "DOES NOT REPRODUCE", "Faster than the paper; variance x 50 is the paper's stated wording"))
    rows.append(recovery_row(c, e3["variance"][1], "DOES NOT REPRODUCE", "Slower than the paper"))
    rows.append(recovery_row(c, e3["std"][0], "APPROXIMATES", "Mean interval contains 4.7, but SD 2.95 against 0.8, and 97% of honest nodes are flagged during the crash"))
    rows.append(recovery_row(c, e3["std"][1], "DOES NOT REPRODUCE", "Slower than the paper"))
    c = claim("E3-PRE-AEWMA", "E3", "AEWMA honest trust before the crash", "approximately 0.94", "PUBLISHED-TEXT", "p. 12", "VALID")
    rows.append(trust_row(c, e3["variance"][0], "trust_r74", "honest mean trust, round 74", "APPROXIMATES", "About 0.015 higher; same in all four AEWMA profiles"))
    rows.append(trust_row(c, e3["variance"][1], "trust_r74", "honest mean trust, round 74", "APPROXIMATES", "As above"))
    c = claim("E3-PRE-STATIC", "E3", "Static honest trust before the crash", "erodes to 0.85", "PUBLISHED-TEXT", "p. 13", "VALID")
    rows.append(trust_row(c, e3["variance"][2], "trust_r74", "honest mean trust, round 74", "APPROXIMATES", "About 0.03 higher; includes node 0, whose trust is 1 when it is the consensus set"))
    c = claim("E3-POST-STATIC", "E3", "Static honest trust after the crash, below tau", "0.22 ± 0.03", "PUBLISHED-TEXT", "p. 13", "PARTIAL")
    rows.append(trust_row(c, e3["variance"][2], "trust_r119", "honest mean trust, round 119 (A-24 horizon reading)", "DOES NOT REPRODUCE", "Stays above tau = 0.4 under the stated variance reading"))
    rows.append(trust_row(c, e3["std"][2], "trust_r119", "honest mean trust, round 119 (A-24 horizon reading)", "DIRECTION ONLY", "Below tau as claimed but higher than 0.22; the paper's exact read-out round is not stated"))
    c = claim("E3-DIP", "E3", "AEWMA mean trust dips during the crash (Fig. 5)", "about 0.08", "FIGURE-APPROX", "Fig. 5, p. 13", "PARTIAL")
    for spec in [["variance", 0], ["variance", 1], ["std", 0], ["std", 1]]:
        verdict = "DOES NOT REPRODUCE"
        note = "Much shallower dip"
        if spec[0] == "std" and spec[1] == 0:
            verdict = "DIRECTION ONLY"
            note = "Nearest profile; dip below tau with honest flags in the crash"
        rows.append(trust_row(c, e3[spec[0]][spec[1]], "trust_trough_75_85", "lowest honest mean trust, rounds 75-85", verdict, note))
    c = claim("E3-HARM", "E3", "Honest flags and stake loss during the crash", "not reported", "NOT PUBLISHED", "-", "UNAVAILABLE")
    for spec in [["variance", 0], ["variance", 1], ["std", 0], ["std", 1]]:
        cell = e3[spec[0]][spec[1]]
        row = fpr_row(c, cell, "NOT RUN", "")
        row["verdict"] = "AMBIGUOUS/NOT IDENTIFIABLE"
        row["comparison_status"] = "UNAVAILABLE"
        row["note"] = "No paper value. Honest stake lost by round 139: " + fmt(number(cell["honest_stake_lost_horizon_mean"]), 2) + "% under frozen slashing assumption A-15; trust recovery does not restore stake"
        rows.append(row)

    c = claim("E4-SAFE", "E4", "beta about 1.0 is a safe zone across gamma with rapid detection", "safe zone at beta about 1.0", "PUBLISHED-TEXT", "p. 13; Fig. 6", "PARTIAL")
    rows.append(e4_range_row(c, cells, "raw", "std", 1.0, 1.0, "DOES NOT REPRODUCE", "2% FPR at 5x SD, TtD about 1; raw beta 0.1-0.9 also gives 0%, so beta = 1.0 is not distinguished"))
    rows.append(e4_range_row(c, cells, "normalized", "std", 1.0, 1.0, "DOES NOT REPRODUCE", "76% FPR at 5x SD"))
    rows.append(e4_range_row(c, cells, "raw", "variance", 1.0, 1.0, "AMBIGUOUS/NOT IDENTIFIABLE", "Whole variance-reading grid is 0%, so no zone is distinguished"))
    rows.append(e4_range_row(c, cells, "normalized", "variance", 1.0, 1.0, "AMBIGUOUS/NOT IDENTIFIABLE", "Whole variance-reading grid is 0%, so no zone is distinguished"))
    c = claim("E4-PLATEAU", "E4", "Safe plateau around beta* in [0.8, 1.3]", "low FPR plateau", "PUBLISHED-TEXT", "Sec. 4.1.1, p. 7; p. 15", "PARTIAL")
    rows.append(e4_range_row(c, cells, "normalized", "std", 0.8, 1.3, "DOES NOT REPRODUCE", "FPR 8-90% across the plateau at 5x SD"))
    rows.append(e4_range_row(c, cells, "normalized", "variance", 0.8, 1.3, "AMBIGUOUS/NOT IDENTIFIABLE", "All 0%"))
    rows.append(e4_range_row(c, cells, "raw", "std", 0.8, 1.3, "DOES NOT REPRODUCE", "Read on the raw-beta axis: FPR rises within the range at 5x SD, so it is not a plateau; the paper defines the plateau in beta*"))
    rows.append(e4_range_row(c, cells, "raw", "variance", 0.8, 1.3, "AMBIGUOUS/NOT IDENTIFIABLE", "All 0%"))
    c = claim("E4-LOW", "E4", "beta < 0.5 is under-damped with elevated FPR", "elevated FPR", "PUBLISHED-TEXT", "p. 13", "PARTIAL")
    rows.append(e4_range_row(c, cells, "raw", "std", 0.1, 0.4, "DOES NOT REPRODUCE", "0% under raw beta"))
    rows.append(e4_range_row(c, cells, "normalized", "std", 0.1, 0.4, "DIRECTION ONLY", "Elevated, but from consensus capture, not static-like drift; static itself is 0%"))
    rows.append(e4_range_row(c, cells, "raw", "variance", 0.1, 0.4, "DOES NOT REPRODUCE", "0% everywhere under the variance reading"))
    rows.append(e4_range_row(c, cells, "normalized", "variance", 0.1, 0.4, "DOES NOT REPRODUCE", "0% everywhere under the variance reading"))
    c = claim("E4-HIGH", "E4", "beta > 1.5 suppresses false positives universally with slower detection", "suppressed FPR, slower TtD", "PUBLISHED-TEXT", "p. 13", "PARTIAL")
    rows.append(e4_range_row(c, cells, "raw", "std", 1.6, 2.0, "DOES NOT REPRODUCE", "38-68% FPR at 5x SD"))
    rows.append(e4_range_row(c, cells, "normalized", "std", 1.6, 2.0, "MATCHES", "Qualitative claim holds: 0% FPR at 5x SD with TtD about 20-24 rounds"))
    rows.append(e4_range_row(c, cells, "raw", "variance", 1.6, 2.0, "AMBIGUOUS/NOT IDENTIFIABLE", "0% FPR, but the whole variance-reading grid is 0%, so suppression is not specific to beta > 1.5"))
    rows.append(e4_range_row(c, cells, "normalized", "variance", 1.6, 2.0, "AMBIGUOUS/NOT IDENTIFIABLE", "As above, with slower detection"))

    e5_ttd = [["10", "2", "E5-3b60640786", "E5-d1cb59e91e", "E5-53bbcf282c", "1.0 ± 0.0"], ["20", "3", "E5-02588ec9ec", "E5-1a69092a06", "E5-c9bd3d4d5e", "1.8 ± 0.4"], ["50", "8", "E5-6f0089acfa", "E5-e5f0b6808f", "E5-5f7d228b59", "1.7 ± 0.5"], ["100", "15", "E5-ac96b3a5a8", "E5-cba86c2ff6", "E5-a4a57db505", "1.9 ± 0.3"]]
    for spec in e5_ttd:
        base = {"experiment": "E5", "N": spec[0], "malicious_attackers": spec[1], "gamma": "", "label": primary}
        raw_expect = dict(base)
        raw_expect["method"] = "aewma"
        raw_expect["beta_mode"] = "raw"
        norm_expect = dict(base)
        norm_expect["method"] = "aewma"
        norm_expect["beta_mode"] = "normalized"
        static_expect = dict(base)
        static_expect["method"] = "static"
        c = claim("E5-TTD-N" + spec[0], "E5", "AEWMA TtD at N = " + spec[0] + " (15% attackers)", spec[5], "PUBLISHED-TEXT", "p. 14", "VALID")
        verdict = "DOES NOT REPRODUCE"
        if spec[0] == "10":
            verdict = "MATCHES"
        rows.append(ttd_row(c, get(spec[2], raw_expect), verdict, "Integer attacker count is assumption A-19 (half-up rounding)"))
        rows.append(ttd_row(c, get(spec[3], norm_expect), "DOES NOT REPRODUCE", "About 12-15 rounds"))
        c2 = claim("E5-TTD-STATIC-N" + spec[0], "E5", "Static TtD at N = " + spec[0], "not reported", "NOT PUBLISHED", "-", "UNAVAILABLE")
        row = ttd_row(c2, get(spec[4], static_expect), "AMBIGUOUS/NOT IDENTIFIABLE", "No paper value for E5 static TtD")
        rows.append(row)
    e5_fpr = [["10", "2", "E5-ba4f26d737", "E5-a9beb68e17", "E5-e1208bf02d", "E5-836278b749", "E5-259ad53f84", "E5-875fa72329"], ["20", "3", "E5-f660393051", "E5-59c1ad793a", "E5-f932eb2d78", "E5-7a8016b66d", "E5-39e8775bde", "E5-7f1cae206a"], ["50", "8", "E5-b5acbdbe26", "E5-38c434315b", "E5-5eb38ca4fa", "E5-d52043ad04", "E5-b0b0a9b27e", "E5-3d16092af7"], ["100", "15", "E5-65395ddf02", "E5-7a60383681", "E5-1606532614", "E5-0f13f7749b", "E5-09de07583e", "E5-0977da4a98"]]
    for spec in e5_fpr:
        paper_value = "< 0.15%"
        if spec[0] == "100":
            paper_value = "0.12% (and < 0.15%)"
        c = claim("E5-FPR-AEWMA-N" + spec[0], "E5", "AEWMA FPR at 5x volatility, N = " + spec[0], paper_value, "PUBLISHED-TEXT", "p. 14", "PARTIAL")
        cs = claim("E5-FPR-STATIC-N" + spec[0], "E5", "Static FPR at 5x volatility, N = " + spec[0], "between 5.4% and 8.7% across sizes", "PUBLISHED-TEXT", "p. 14", "PARTIAL")
        index = 2
        for mode in ["std", "variance"]:
            base = {"experiment": "E5", "N": spec[0], "malicious_attackers": spec[1], "gamma": "5", "gamma_mode": mode, "attacker_state": "active", "label": primary}
            raw_expect = dict(base)
            raw_expect["method"] = "aewma"
            raw_expect["beta_mode"] = "raw"
            norm_expect = dict(base)
            norm_expect["method"] = "aewma"
            norm_expect["beta_mode"] = "normalized"
            static_expect = dict(base)
            static_expect["method"] = "static"
            raw_cell = get(spec[index], raw_expect)
            norm_cell = get(spec[index + 1], norm_expect)
            static_cell = get(spec[index + 2], static_expect)
            raw_verdict = "DOES NOT REPRODUCE"
            if number(raw_cell["fpr_ever_mean"]) == 0.0:
                raw_verdict = "APPROXIMATES"
            norm_verdict = "DOES NOT REPRODUCE"
            if number(norm_cell["fpr_ever_mean"]) == 0.0:
                norm_verdict = "APPROXIMATES"
            rows.append(fpr_row(c, raw_cell, raw_verdict, "Below the paper's bound only where no flag occurs; zero flags are not evidence of a rate below 0.15% at 50 runs"))
            rows.append(fpr_row(c, norm_cell, norm_verdict, "Consensus capture where non-zero (project-generated audit)"))
            rows.append(fpr_row(cs, static_cell, "DOES NOT REPRODUCE", "Static is 0% at every N"))
            index = index + 3
    c = claim("E5-UPDATES", "E5", "Pairwise edge updates per round at N = 100", "4,950", "PUBLISHED-TEXT", "p. 14", "VALID")
    row = base_row(c, None, "N(N-1)/2", "Exact count of unordered oracle pairs updated per round")
    row["reproduced_value"] = str(100 * 99 // 2)
    row["comparison_status"] = "VALID"
    row["verdict"] = "MATCHES"
    row["note"] = "Arithmetic and code count; measured CPU time is a separate quantity, and greedy MIS dominated measured round time at N = 100 (project-generated profile)"
    row["source_file"] = "PHASE5_RESULTS.md Sec. 5; PHASE6_THEORY.md (TIME-ROUND)"
    rows.append(row)

    e6 = [["3", "E6-c1e9e5419d", "E6-4d2c7d79f2", "E6-20c2903d22", "1.7 ± 0.5", "8.4"], ["5", "E6-74816f2264", "E6-d5bf1eb62d", "E6-78c2ed2ecc", "2.0", "not stated"], ["7", "E6-844c64792c", "E6-2c411ec7b4", "E6-9a64a01135", "2.0", "10.7"]]
    e6_cells = {}
    for spec in e6:
        base = {"experiment": "E6", "N": 20, "malicious_attackers": spec[0], "identity_policy": "highest", "label": primary}
        raw_expect = dict(base)
        raw_expect["method"] = "aewma"
        raw_expect["beta_mode"] = "raw"
        norm_expect = dict(base)
        norm_expect["method"] = "aewma"
        norm_expect["beta_mode"] = "normalized"
        static_expect = dict(base)
        static_expect["method"] = "static"
        raw_cell = get(spec[1], raw_expect)
        norm_cell = get(spec[2], norm_expect)
        static_cell = get(spec[3], static_expect)
        e6_cells[spec[0]] = [raw_cell, norm_cell, static_cell]
        c = claim("E6-TTD-AEWMA-A" + spec[0], "E6", "AEWMA TtD with |A| = " + spec[0] + " coordinated attackers", spec[4], "PUBLISHED-TEXT", "p. 14", "VALID")
        raw_verdict = "DOES NOT REPRODUCE"
        raw_note = "All attackers cross in round 1"
        if spec[0] == "5":
            raw_verdict = "APPROXIMATES"
            raw_note = "Mixed 1/2-round detection as alpha falls past about 0.35; close to, not equal to, 2.0"
        if spec[0] == "7":
            raw_verdict = "MATCHES"
            raw_note = "Equal; agreement here alone does not validate the raw-beta reading, whose E2 and E5 FPR results disagree with the paper"
        rows.append(ttd_row(c, raw_cell, raw_verdict, raw_note))
        rows.append(ttd_row(c, norm_cell, "DOES NOT REPRODUCE", "12-16 rounds"))
        c = claim("E6-TTD-STATIC-A" + spec[0], "E6", "Static TtD with |A| = " + spec[0], spec[5], "PUBLISHED-TEXT", "p. 14", "VALID")
        if spec[5] == "not stated":
            c["status"] = "UNAVAILABLE"
            rows.append(ttd_row(c, static_cell, "AMBIGUOUS/NOT IDENTIFIABLE", "No paper value at |A| = 5"))
        else:
            rows.append(ttd_row(c, static_cell, "DOES NOT REPRODUCE", "Static TtD is flat near 8.03 because the consensus set is node 0 and Eq. 2 has no volatility term (A-27)"))
    c = claim("E6-REDUCTION-A7", "E6", "Improvement over static at |A| = 7", "81%", "PUBLISHED-TEXT", "p. 14", "VALID")
    rows.append(reduction_row(c, "E6", e6_cells["7"][0], e6_cells["7"][2], "DIRECTION ONLY", "Faster than static, by less than the paper reports"))
    rows.append(reduction_row(c, "E6", e6_cells["7"][1], e6_cells["7"][2], "DOES NOT REPRODUCE", "Negative: AEWMA slower than static"))

    a29_named = get("A29-1c4b9f4633", {"experiment": "A29", "method": "aewma", "beta_mode": "raw", "N": 20})
    c = claim("A29-GREEDY", "A29", "Greedy minimum-degree extraction recovers the honest set when Proposition 1's conditions hold", "Proposition 1; greedy exact outside the transition", "PUBLISHED-TEXT", "Sec. 4.3, p. 8", "PARTIAL")
    row = base_row(c, a29_named, "greedy size equals exact maximum (certified rounds)", "Exact solver with a 2,000,000-call budget; size agreement counted only in certified rounds; membership differences reported separately")
    parts = []
    for cell_id in ["A29-1c4b9f4633", "A29-1fa9252dc5", "A29-14641afa4d"]:
        audited = cells[cell_id]
        parts.append(method_label(audited) + ": " + audited["audit_size_equal_rounds"] + "/" + audited["audit_certified_rounds"] + " certified rounds equal size, " + audited["audit_membership_differs_rounds"] + " with different members, " + audited["audit_uncertified_rounds"] + " uncertified")
    row["reproduced_value"] = "; ".join(parts)
    row["denominator"] = "30 runs x 140 rounds per cell, no-volatility E1 design only"
    row["comparison_status"] = "PARTIAL"
    row["verdict"] = "APPROXIMATES"
    row["note"] = "Cardinality-optimal on the recorded states of this scenario only; not a statement about arbitrary graphs or the high-volatility capture rounds (not audited)"
    row["source_file"] = OFFICIAL["A29"] + "A29_cells.csv (audit totals recomputed from raw records)"
    rows.append(row)
    return rows


MATRIX_COLUMNS = ["claim_id", "claim", "paper_source", "claim_type", "evidence", "reproduction_outcome", "limitations", "final_verdict"]


def theorem_rows():
    path = os.path.join(REPORTS, "THEOREM_VERDICT_MATRIX.csv")
    rows = []
    for row in aggregate.read_csv(path):
        verdict = row["final_status"]
        if verdict == "COUNTEREXAMPLE FOUND":
            verdict = "THEOREM COUNTEREXAMPLE"
        claim_type = "mathematical claim in the journal"
        if row["claim_id"].endswith("-CONDITIONAL"):
            claim_type = "project conditional result (not a journal claim; accepted in independent review R6/R6b)"
        rows.append({"claim_id": "MATH-" + row["claim_id"], "claim": row["claim"], "paper_source": row["journal_location"], "claim_type": claim_type, "evidence": row["evidence_type"] + ": " + row["computational_evidence"] + " (" + row["test_path"] + ")", "reproduction_outcome": "Phase 6 status: " + row["final_status"], "limitations": row["valid_version_or_limitation"], "final_verdict": verdict})
    return rows


def run(derived):
    cells = load_cells(derived)
    rows = build_rows(cells)
    with open(os.path.join(REPORTS, "FINAL_COMPARISON_TABLES.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    from final_published import claims_matrix
    matrix = claims_matrix.empirical_rows()
    for row in theorem_rows():
        matrix.append(row)
    with open(os.path.join(REPORTS, "FINAL_CLAIM_VERDICT_MATRIX.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=MATRIX_COLUMNS)
        writer.writeheader()
        for row in matrix:
            writer.writerow(row)
    print("comparison rows", len(rows), "claim rows", len(matrix))
    return {"comparison": len(rows), "claims": len(matrix)}
