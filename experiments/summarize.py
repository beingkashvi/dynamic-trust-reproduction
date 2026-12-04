import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from dtd.metrics import recovery_rounds
from experiments import common
from experiments.e3_flash_crash import CRASH_END, CRASH_START, RECOVERY_TOLERANCE

SUMMARY_COLUMNS_TAIL = ["metric", "runs", "n", "mean", "std", "ci_low", "ci_high"]


def describe(values):
    stats = {}
    n = len(values)
    stats["n"] = n
    if n == 0:
        stats["mean"] = None
        stats["std"] = None
        stats["half"] = None
        stats["ci_low"] = None
        stats["ci_high"] = None
        return stats
    mean = float(np.mean(values))
    if n > 1:
        std = float(np.std(values, ddof=1))
    else:
        std = 0.0
    half = 1.96 * std / math.sqrt(n)
    stats["mean"] = mean
    stats["std"] = std
    stats["half"] = half
    stats["ci_low"] = mean - half
    stats["ci_high"] = mean + half
    return stats


def group_label(method, config_values):
    parts = [method]
    for value in config_values:
        parts.append(str(value))
    return "|".join(parts)


def summarize_experiment(key):
    config_columns = common.EXPERIMENTS[key]["config_columns"]
    metric_columns = common.EXPERIMENTS[key]["metric_columns"]
    rows = common.read_rows(common.raw_path(key))
    order = []
    groups = {}
    for row in rows:
        config_values = []
        for column in config_columns:
            config_values.append(row[column])
        label = group_label(row["method"], config_values)
        if label not in groups:
            groups[label] = {"method": row["method"], "config": config_values, "rows": []}
            order.append(label)
        groups[label]["rows"].append(row)

    columns = ["experiment", "method"]
    for column in config_columns:
        columns.append(column)
    for column in SUMMARY_COLUMNS_TAIL:
        columns.append(column)

    stats_by_key = {}
    output_rows = []
    for label in order:
        group = groups[label]
        for metric in metric_columns:
            values = []
            for row in group["rows"]:
                if row[metric] != "":
                    values.append(float(row[metric]))
            stats = describe(values)
            stats["runs"] = len(group["rows"])
            stats_by_key[label + "|" + metric] = stats
            out = {}
            out["experiment"] = key
            out["method"] = group["method"]
            for index in range(len(config_columns)):
                out[config_columns[index]] = group["config"][index]
            out["metric"] = metric
            out["runs"] = stats["runs"]
            out["n"] = stats["n"]
            out["mean"] = common.clean_value(stats["mean"])
            out["std"] = common.clean_value(stats["std"])
            out["ci_low"] = common.clean_value(stats["ci_low"])
            out["ci_high"] = common.clean_value(stats["ci_high"])
            output_rows.append(out)
    common.write_rows(common.summary_path(key), columns, output_rows)
    print("wrote", common.summary_path(key), "(", len(order), "configurations )")
    return stats_by_key


def row_matches(row, match):
    for column in match:
        if row[column] != match[column]:
            return False
    return True


def load_curves(key):
    return load_curves_from(common.curves_path(key), {})


def load_curves_from(path, match):
    curves_by_method = {}
    latest = {}
    for row in common.read_rows(path):
        if row_matches(row, match):
            latest[row["method"] + "|" + row["seed"]] = row
    for label in latest:
        row = latest[label]
        method = row["method"]
        values = []
        t = 0
        while ("t" + str(t)) in row:
            values.append(float(row["t" + str(t)]))
            t = t + 1
        if method not in curves_by_method:
            curves_by_method[method] = []
        curves_by_method[method].append(values)
    return curves_by_method


def averaged_curve_recovery():
    rows = averaged_recovery_rows(load_curves("e3"))
    results = {}
    for row in rows:
        results[row["method"]] = row
    path = os.path.join(common.SUMMARY_DIR, "e3_flash_crash_averaged_curve.csv")
    common.write_rows(path, AVERAGED_COLUMNS, rows)
    print("wrote", path)
    return results


AVERAGED_COLUMNS = ["method", "runs", "pre_crash_mean", "min_during_crash", "value_at_end", "recovery_rounds"]


def averaged_recovery_rows(curves):
    rows = []
    for method in common.METHODS:
        if method not in curves:
            continue
        averaged = np.mean(np.array(curves[method]), axis=0)
        recovery = recovery_rounds(averaged, CRASH_START, CRASH_END, RECOVERY_TOLERANCE)
        row = {}
        row["method"] = method
        row["runs"] = len(curves[method])
        row["pre_crash_mean"] = common.clean_value(common.mean_over(averaged, CRASH_START - 10, CRASH_START - 1))
        row["min_during_crash"] = common.clean_value(common.min_over(averaged, CRASH_START, CRASH_END))
        row["value_at_end"] = common.clean_value(averaged[-1])
        if recovery is None:
            row["recovery_rounds"] = "not recovered"
        else:
            row["recovery_rounds"] = recovery
        rows.append(row)
    return rows


def paired_improvement():
    return paired_improvement_from(common.read_rows(common.raw_path("e1")))


def paired_improvement_from(rows):
    by_seed = {}
    for row in rows:
        seed = row["seed"]
        if seed not in by_seed:
            by_seed[seed] = {}
        by_seed[seed][row["method"]] = float(row["ttd_mean"])
    values = []
    for seed in by_seed:
        pair = by_seed[seed]
        if "aewma" in pair and "static" in pair:
            values.append(100.0 * (1.0 - pair["aewma"] / pair["static"]))
    return describe(values)


def spec_value(value):
    return {"kind": "value", "value": value, "text": str(value)}


def spec_range(low, high):
    return {"kind": "range", "low": low, "high": high, "text": str(low) + "-" + str(high)}


def spec_below(value):
    return {"kind": "below", "value": value, "text": "< " + str(value)}


def spec_text(text):
    return {"kind": "text", "text": text}


def spec_none():
    return None


def paper_inside(spec, ours):
    if spec is None or ours["mean"] is None:
        return False
    if spec["kind"] == "value":
        return ours["ci_low"] - 1e-9 <= spec["value"] <= ours["ci_high"] + 1e-9
    if spec["kind"] == "range":
        return ours["ci_low"] - 1e-9 <= spec["high"] and spec["low"] <= ours["ci_high"] + 1e-9
    if spec["kind"] == "below":
        return ours["ci_low"] < spec["value"]
    return False


def intervals_overlap(first, second):
    return first["ci_low"] <= second["ci_high"] + 1e-9 and second["ci_low"] <= first["ci_high"] + 1e-9


def comparison_verdict(spec, ours, better, worse, lower_is_better):
    if spec is None:
        return ""
    if paper_inside(spec, ours):
        return "matches"
    if intervals_overlap(better, worse):
        return "no clear difference"
    if lower_is_better:
        better_wins = better["mean"] < worse["mean"]
    else:
        better_wins = better["mean"] > worse["mean"]
    if better_wins:
        return "same direction"
    return "contradicts"


def level_verdict(spec, ours):
    if spec is None:
        return ""
    if paper_inside(spec, ours):
        return "matches"
    return "differs (level claim)"


def sign_verdict(spec, ours):
    if paper_inside(spec, ours):
        return "matches"
    if ours["ci_low"] > 0:
        return "same direction"
    if ours["ci_high"] < 0:
        return "contradicts"
    return "no clear difference"


def fmt(value):
    if value is None:
        return ""
    return round(float(value), 3)


def claim_row(claim, experiment, preprint, published, ours, other_label, other, verdict, verdict_published, note):
    row = {}
    row["claim"] = claim
    row["experiment"] = experiment
    row["paper_preprint"] = ""
    if preprint is not None:
        row["paper_preprint"] = preprint["text"]
    row["paper_published"] = ""
    if published is not None:
        row["paper_published"] = published["text"]
    row["ours_mean"] = fmt(ours["mean"])
    row["ours_ci_low"] = fmt(ours["ci_low"])
    row["ours_ci_high"] = fmt(ours["ci_high"])
    row["ours_n"] = ours["n"]
    row["compared_with"] = other_label
    if other is None:
        row["compared_mean"] = ""
        row["compared_ci_low"] = ""
        row["compared_ci_high"] = ""
    else:
        row["compared_mean"] = fmt(other["mean"])
        row["compared_ci_low"] = fmt(other["ci_low"])
        row["compared_ci_high"] = fmt(other["ci_high"])
    row["verdict"] = verdict
    row["verdict_published"] = verdict_published
    row["note"] = note
    return row


PAPER_COLUMNS = [
    "claim", "experiment", "paper_preprint", "paper_published", "ours_mean", "ours_ci_low", "ours_ci_high",
    "ours_n", "compared_with", "compared_mean", "compared_ci_low", "compared_ci_high",
    "verdict", "verdict_published", "note",
]


def method_pair_rows(rows, claim, experiment, stats, config_values, metric, method, preprint, published, lower_is_better, note):
    ours = stats[group_label(method, config_values) + "|" + metric]
    if method == "aewma":
        other_method = "static"
    else:
        other_method = "aewma"
    other = stats[group_label(other_method, config_values) + "|" + metric]
    aewma = stats[group_label("aewma", config_values) + "|" + metric]
    static = stats[group_label("static", config_values) + "|" + metric]
    verdict = comparison_verdict(preprint, ours, aewma, static, lower_is_better)
    verdict_published = comparison_verdict(published, ours, aewma, static, lower_is_better)
    rows.append(claim_row(claim, experiment, preprint, published, ours, other_method, other, verdict, verdict_published, note))


def claims_e1(rows, e1, improvement):
    method_pair_rows(rows, "TtD, static", "E1", e1, [], "ttd_mean", "static", spec_value(9.0), spec_value(8.5), True, "")
    method_pair_rows(rows, "TtD, AEWMA", "E1", e1, [], "ttd_mean", "aewma", spec_value(1.7), spec_value(1.7), True, "")
    rows.append(claim_row(
        "TtD improvement of AEWMA over static (%)", "E1", spec_value(81.0), spec_value(80.0), improvement,
        "", None, sign_verdict(spec_value(81.0), improvement), sign_verdict(spec_value(80.0), improvement),
        "per-seed paired 100*(1 - TtD_aewma/TtD_static); published % computed from 8.5 vs 1.7",
    ))


def claims_e2(rows, e2):
    fpr_note = "paper does not define when FPR is measured (D12)"
    for gamma in ["1", "5"]:
        for metric in ["fpr_ever", "fpr_end"]:
            if metric == "fpr_ever":
                label = "D12a ever flagged"
            else:
                label = "D12b flagged at end"
            for method in ["aewma", "static"]:
                if gamma == "1":
                    preprint = spec_value(0.0)
                    published = None
                elif method == "aewma":
                    preprint = spec_value(0.4)
                    published = spec_below(0.1)
                else:
                    preprint = spec_value(7.1)
                    published = spec_value(6.9)
                claim = "FPR at " + gamma + "x, " + method + ", " + label + " (%)"
                method_pair_rows(rows, claim, "E2", e2, [gamma], metric, method, preprint, published, True, fpr_note)


def claims_e3(rows, e3, averaged):
    for method in ["aewma", "static"]:
        ours = e3[group_label(method, []) + "|pre_trust"]
        rows.append(claim_row(
            "Pre-crash mean honest trust, " + method, "E3", spec_value(0.92), None, ours, "", None,
            level_verdict(spec_value(0.92), ours), "", "D1 calibrates K so calm honest trust is about 0.90",
        ))
    aewma_recovery = e3[group_label("aewma", []) + "|recovery_rounds"]
    aewma_recovered = e3[group_label("aewma", []) + "|recovered"]
    static_recovered = e3[group_label("static", []) + "|recovered"]
    if paper_inside(spec_range(3, 5), aewma_recovery):
        recovery_verdict = "matches"
    elif intervals_overlap(aewma_recovered, static_recovered):
        recovery_verdict = "no clear difference"
    elif aewma_recovered["mean"] > static_recovered["mean"]:
        recovery_verdict = "same direction"
    else:
        recovery_verdict = "contradicts"
    averaged_text = "averaged-curve recovery: aewma " + str(averaged["aewma"]["recovery_rounds"]) + ", static " + str(averaged["static"]["recovery_rounds"])
    recovered_text = "; runs recovered: aewma " + str(int(round(aewma_recovered["mean"] * aewma_recovered["n"]))) + "/" + str(aewma_recovered["n"]) + ", static " + str(int(round(static_recovered["mean"] * static_recovered["n"]))) + "/" + str(static_recovered["n"])
    rows.append(claim_row(
        "AEWMA recovery rounds after flash crash", "E3", spec_range(3, 5), None, aewma_recovery,
        "static (share of runs recovered)", static_recovered, recovery_verdict, "",
        "per-run mean over recovered runs; " + averaged_text + recovered_text,
    ))
    method_pair_rows(rows, "Static mean honest trust at round 119", "E3", e3, [], "trust_119", "static", spec_value(0.78), None, False, "paper: static stuck at about 0.78")


def claims_e4_fpr(rows, e4, e2):
    beta_one_fpr = e4[group_label("aewma", ["fpr", "1.0", "5"]) + "|fpr_ever"]
    static_five = e2[group_label("static", ["5"]) + "|fpr_ever"]
    rows.append(claim_row(
        "beta = 1.0 is a safe zone: AEWMA FPR at 5x (D12a, %)", "E4", spec_value(0.4), spec_below(0.1), beta_one_fpr,
        "static at 5x (E2)", static_five,
        comparison_verdict(spec_value(0.4), beta_one_fpr, beta_one_fpr, static_five, True),
        comparison_verdict(spec_below(0.1), beta_one_fpr, beta_one_fpr, static_five, True),
        "same setting as the E2 5x row, separate seeds-run in E4",
    ))
    low_beta_fpr = e4[group_label("aewma", ["fpr", "0.1", "5"]) + "|fpr_ever"]
    high_beta_fpr = e4[group_label("aewma", ["fpr", "2.0", "5"]) + "|fpr_ever"]
    rows.append(claim_row(
        "Higher beta lowers FPR at 5x: beta 2.0 vs 0.1 (D12a, %)", "E4", spec_text("lower at high beta"), None, high_beta_fpr,
        "beta = 0.1", low_beta_fpr, comparison_verdict(spec_text("x"), high_beta_fpr, high_beta_fpr, low_beta_fpr, True), "",
        "direction-only claim; ours = beta 2.0",
    ))


def claims_e4_detection(rows, e4):
    low_beta_ttd = e4[group_label("aewma", ["detection", "0.1", "1"]) + "|ttd_mean"]
    high_beta_ttd = e4[group_label("aewma", ["detection", "2.0", "1"]) + "|ttd_mean"]
    rows.append(claim_row(
        "Higher beta slows detection: TtD at beta 2.0 vs 0.1", "E4", spec_text("slower at high beta"), None, high_beta_ttd,
        "beta = 0.1", low_beta_ttd, comparison_verdict(spec_text("x"), high_beta_ttd, low_beta_ttd, high_beta_ttd, True), "",
        "direction-only claim; 'better' here means faster detection at low beta",
    ))


def claims_e5(rows, e5):
    attackers_by_n = {"10": "2", "20": "3", "50": "8", "100": "15"}
    for n in ["10", "20", "50", "100"]:
        config = [n, attackers_by_n[n]]
        method_pair_rows(rows, "TtD AEWMA at N = " + n, "E5", e5, config, "ttd_mean", "aewma", spec_range(1.7, 2.1), None, True, "paper gives 1.7-2.1 across N")
    for n in ["10", "20", "100"]:
        config = [n, attackers_by_n[n]]
        if n == "10":
            aewma_spec = None
            static_spec = None
            note = "the paper gives no FPR value for N = 10 (P6-9 corrects P2-7)"
        elif n == "20":
            aewma_spec = spec_value(0.4)
            static_spec = spec_value(7.1)
            note = "paper p. 17: 0.4% (N = 20); static 7.1% at N = 20 (p. 18)"
        else:
            aewma_spec = spec_value(0.8)
            static_spec = spec_value(11.3)
            note = "paper p. 17-18: 0.8% and 11.3% at N = 100"
        method_pair_rows(rows, "FPR at 5x, AEWMA, N = " + n + " (D12a, %)", "E5", e5, config, "fpr_ever_5x", "aewma", aewma_spec, None, True, note)
        method_pair_rows(rows, "FPR at 5x, static, N = " + n + " (D12a, %)", "E5", e5, config, "fpr_ever_5x", "static", static_spec, None, True, note)

    small_n_fpr = e5[group_label("aewma", ["20", "3"]) + "|fpr_ever_5x"]
    large_n_fpr = e5[group_label("aewma", ["100", "15"]) + "|fpr_ever_5x"]
    rows.append(claim_row(
        "AEWMA FPR at 5x rises with N: N = 100 vs N = 20 (D12a, %)", "E5", spec_text("0.4 -> 0.8 (rises)"), None, large_n_fpr,
        "N = 20", small_n_fpr, comparison_verdict(spec_text("x"), large_n_fpr, small_n_fpr, large_n_fpr, True), "",
        "direction-only claim; paper p. 17: 0.4% (N = 20) to 0.8% (N = 100)",
    ))


def claims_e6(rows, e6):
    paper_e6 = {"3": 1.7, "5": 2.3, "7": 3.1}
    for count in ["3", "5", "7"]:
        method_pair_rows(rows, "TtD AEWMA at |A| = " + count, "E6", e6, [count], "ttd_mean", "aewma", spec_value(paper_e6[count]), None, True, "")
    method_pair_rows(rows, "TtD static at |A| = 7", "E6", e6, ["7"], "ttd_mean", "static", spec_value(9.2), None, True, "")
    few_ttd = e6[group_label("aewma", ["3"]) + "|ttd_mean"]
    many_ttd = e6[group_label("aewma", ["7"]) + "|ttd_mean"]
    rows.append(claim_row(
        "AEWMA TtD rises with |A|: |A| = 7 vs |A| = 3", "E6", spec_text("1.7 -> 3.1 (rises)"), None, many_ttd,
        "|A| = 3", few_ttd, comparison_verdict(spec_text("x"), many_ttd, few_ttd, many_ttd, True), "",
        "direction-only claim; paper says fewer attackers are caught faster",
    ))


def paper_vs_ours(all_stats, averaged):
    rows = []
    claims_e1(rows, all_stats["e1"], paired_improvement())
    claims_e2(rows, all_stats["e2"])
    claims_e3(rows, all_stats["e3"], averaged)
    claims_e4_fpr(rows, all_stats["e4"], all_stats["e2"])
    claims_e4_detection(rows, all_stats["e4"])
    claims_e5(rows, all_stats["e5"])
    claims_e6(rows, all_stats["e6"])
    path = os.path.join(common.SUMMARY_DIR, "paper_vs_ours.csv")
    common.write_rows(path, PAPER_COLUMNS, rows)
    print("wrote", path, "(", len(rows), "claims )")
    return rows


def main():
    common.make_dirs()
    all_stats = {}
    for key in ["e1", "e2", "e3", "e4", "e5", "e6"]:
        all_stats[key] = summarize_experiment(key)
    averaged = averaged_curve_recovery()
    rows = paper_vs_ours(all_stats, averaged)
    print("")
    print("Paper vs ours:")
    for row in rows:
        print(" ", row["claim"], "| paper", row["paper_preprint"], "| ours", row["ours_mean"], "[", row["ours_ci_low"], ",", row["ours_ci_high"], "] |", row["verdict"])


if __name__ == "__main__":
    main()
