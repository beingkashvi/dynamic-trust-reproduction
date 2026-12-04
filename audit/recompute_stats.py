import csv
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2 = os.path.join(ROOT, "results", "v2")
OUT_DIR = os.path.join(ROOT, "results", "audit")


def rows_of(path):
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle))


def select(rows, match):
    chosen = []
    for row in rows:
        keep = True
        for key in match:
            if row[key] != match[key]:
                keep = False
        if keep:
            chosen.append(row)
    return chosen


def mean_interval(values):
    n = len(values)
    total = 0.0
    for value in values:
        total = total + value
    mean = total / n
    squares = 0.0
    for value in values:
        squares = squares + (value - mean) * (value - mean)
    if n > 1:
        std = math.sqrt(squares / (n - 1))
    else:
        std = 0.0
    half = 1.96 * std / math.sqrt(n)
    return {"mean": mean, "low": mean - half, "high": mean + half, "n": n}


def floats(rows, column):
    values = []
    for row in rows:
        if row[column] != "":
            values.append(float(row[column]))
    return values


def summary_value(profile, key, match, metric):
    for row in rows_of(os.path.join(V2, profile, "summary", key + "_summary.csv")):
        keep = row["metric"] == metric
        for name in match:
            if row[name] != match[name]:
                keep = False
        if keep:
            return {"mean": float(row["mean"]), "low": float(row["ci_low"]), "high": float(row["ci_high"]), "n": int(row["n"])}
    return None


def averaged_recovery(profile, method):
    curves = select(rows_of(os.path.join(V2, profile, "raw", "e3_curves.csv")), {"method": method})
    length = 120
    averaged = []
    for t in range(length):
        total = 0.0
        for row in curves:
            total = total + float(row["t" + str(t)])
        averaged.append(total / len(curves))
    reference = 0.0
    for t in range(65, 75):
        reference = reference + averaged[t]
    reference = reference / 10.0
    for t in range(86, length):
        if abs(averaged[t] - reference) <= 0.01:
            return t - 85
    return None


def stat_checks():
    specs = [
        ["paper_literal", "e1", {"method": "static_mean"}, "detect_delay_mean"],
        ["paper_prose_gamma", "e2", {"method": "aewma", "gamma": "5"}, "fpr_d12a"],
        ["paper_literal", "e3", {"method": "aewma"}, "curve_recovery_rounds"],
        ["paper_prose_gamma", "e5", {"method": "aewma", "N": "100"}, "fpr_d12a_5x"],
        ["paper_literal", "e6", {"method": "static_mean", "n_attackers": "7"}, "detect_delay_mean"],
    ]
    output = []
    for spec in specs:
        raw = select(rows_of(os.path.join(V2, spec[0], "raw", spec[1] + ".csv")), spec[2])
        mine = mean_interval(floats(raw, spec[3]))
        theirs = summary_value(spec[0], spec[1], spec[2], spec[3])
        same = abs(mine["mean"] - theirs["mean"]) < 1e-5 and abs(mine["low"] - theirs["low"]) < 1e-5 and mine["n"] == theirs["n"]
        output.append({"check": spec[0] + " " + spec[1] + " " + str(spec[2]) + " " + spec[3], "recomputed": round(mine["mean"], 6),
                       "recomputed_ci": str(round(mine["low"], 6)) + " / " + str(round(mine["high"], 6)), "summary": theirs["mean"], "n": mine["n"], "agree": same})
    recovery = averaged_recovery("paper_literal", "aewma")
    reported = None
    for row in rows_of(os.path.join(V2, "paper_literal", "summary", "e3_averaged_curve.csv")):
        if row["method"] == "aewma":
            reported = int(row["recovery_rounds"])
    output.append({"check": "paper_literal e3 averaged-curve recovery, aewma (Fig. 5)", "recomputed": recovery, "recomputed_ci": "", "summary": reported, "n": 30, "agree": recovery == reported})
    return output


def v1_cross_checks():
    output = []
    phase2 = rows_of(os.path.join(ROOT, "results", "phase2", "raw", "e2_fpr_volatility.csv"))
    harness = rows_of(os.path.join(V2, "historical_v1", "raw", "e2.csv"))
    pairs = [["aewma", "aewma"], ["static", "static_mean"]]
    for pair in pairs:
        mismatches = 0
        compared = 0
        for row in select(phase2, {"method": pair[0]}):
            match = select(harness, {"method": pair[1], "gamma": row["gamma"], "seed": row["seed"]})
            if len(match) == 1:
                compared = compared + 1
                if abs(float(row["fpr_ever"]) - float(match[0]["fpr_d12a"])) > 1e-9 or abs(float(row["fpr_end"]) - float(match[0]["fpr_d12b"])) > 1e-9:
                    mismatches = mismatches + 1
        output.append({"check": "Phase 2 E2 " + pair[0] + " vs v2 harness historical_v1 " + pair[1] + " (D12a, D12b per seed)", "recomputed": compared, "recomputed_ci": "", "summary": mismatches, "n": compared, "agree": mismatches == 0 and compared == 500})
    phase2 = rows_of(os.path.join(ROOT, "results", "phase2", "raw", "e1_whitewashing.csv"))
    harness = rows_of(os.path.join(V2, "historical_v1", "raw", "e1.csv"))
    mismatches = 0
    for row in phase2:
        method = row["method"]
        if method == "static":
            method = "static_mean"
        match = select(harness, {"method": method, "seed": row["seed"]})
        if abs(float(row["ttd_mean"]) - float(match[0]["ttd_v1_convention"])) > 1e-9:
            mismatches = mismatches + 1
    output.append({"check": "Phase 2 E1 TtD vs v2 harness historical_v1 ttd_v1_convention (per seed)", "recomputed": len(phase2), "recomputed_ci": "", "summary": mismatches, "n": len(phase2), "agree": mismatches == 0})
    return output


def numeric_rule(row):
    if row["paper_value"] == "":
        return "no paper value"
    if row["comparable"] == "no":
        return "not directly comparable"
    if row["ours_mean"] == "":
        return "not computable"
    mean = float(row["ours_mean"])
    low = float(row["ours_ci_low"])
    high = float(row["ours_ci_high"])
    text = row["paper_value"]
    if "-" in text and not text.startswith("-"):
        parts = text.split("-")
        first = float(parts[0])
        second = float(parts[1])
        if first - 1e-4 <= mean <= second + 1e-4:
            return "matches"
        if low - 1e-4 <= second and first <= high + 1e-4:
            return "overlaps range"
        return "different level"
    value = float(text)
    if low - 1e-4 <= value <= high + 1e-4:
        return "matches"
    return "different level"


def signed_rule(row, labels):
    if row["paired_diff_mean"] == "":
        return labels[3]
    low = float(row["paired_diff_ci_low"])
    high = float(row["paired_diff_ci_high"])
    if low > 0:
        return "positive"
    if high < 0:
        return "negative"
    return labels[2]


def verdict_checks():
    output = []
    for profile in ["paper_literal", "paper_prose_gamma", "historical_v1"]:
        disagreements = 0
        rows = rows_of(os.path.join(V2, profile, "summary", "paper_vs_ours.csv"))
        for row in rows:
            if numeric_rule(row) != row["numeric_verdict"]:
                disagreements = disagreements + 1
            observed = signed_rule(row, ["", "", "no clear", "none"])
            if row["direction_verdict"] in ["same direction", "opposite direction"] and observed not in ["positive", "negative"]:
                disagreements = disagreements + 1
            if row["trend_verdict"] in ["same trend", "opposite trend"] and observed not in ["positive", "negative"]:
                disagreements = disagreements + 1
            if row["direction_verdict"] == "no clear difference" and observed != "no clear":
                disagreements = disagreements + 1
        output.append({"check": profile + " paper_vs_ours verdicts re-derived from their documented rules", "recomputed": len(rows), "recomputed_ci": "", "summary": disagreements, "n": len(rows), "agree": disagreements == 0})
    return output


def schema_checks():
    output = []
    expected = {"e1": 300, "e2": 1500, "e3": 90, "e4": 6000, "e5": 900, "e6": 900}
    known_methods = ["aewma", "static_raw", "static_mean"]
    for profile in ["paper_literal", "paper_prose_gamma", "historical_v1"]:
        problems = []
        for key in expected:
            rows = rows_of(os.path.join(V2, profile, "raw", key + ".csv"))
            if len(rows) != expected[key]:
                problems.append(key + " has " + str(len(rows)) + " rows, expected " + str(expected[key]))
            seen = {}
            hashes = {}
            for row in rows:
                identity = ""
                for column in row:
                    if column in ["method", "seed", "gamma", "sweep", "beta", "N", "n_attackers"]:
                        identity = identity + column + "=" + row[column] + ";"
                if identity in seen:
                    problems.append(key + " duplicate " + identity)
                seen[identity] = True
                hashes[row["profile_hash"]] = True
                if row["method"] not in known_methods:
                    problems.append(key + " unknown method " + row["method"])
                if row["profile"] != profile:
                    problems.append(key + " wrong profile label " + row["profile"])
                for column in row:
                    if row[column] in ["nan", "NaN", "inf", "-inf"]:
                        problems.append(key + " " + column + " is " + row[column])
            if len(hashes) != 1:
                problems.append(key + " mixes " + str(len(hashes)) + " configuration hashes")
        output.append({"check": profile + " raw schema: row counts, duplicates, NaN, methods, single config hash", "recomputed": len(problems), "recomputed_ci": "; ".join(problems[:5]), "summary": 0, "n": 6, "agree": len(problems) == 0})
    return output


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    for group in [stat_checks(), v1_cross_checks(), verdict_checks(), schema_checks()]:
        for row in group:
            rows.append(row)
    path = os.path.join(OUT_DIR, "recompute_check.csv")
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["check", "recomputed", "recomputed_ci", "summary", "n", "agree"])
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    failures = 0
    for row in rows:
        print(row["agree"], "|", row["check"], "|", row["recomputed"], "|", row["summary"])
        if not row["agree"]:
            failures = failures + 1
    print("wrote", path, ":", len(rows), "checks,", failures, "disagreements")
    if failures > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
