import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from benchmark import harness
from benchmark.methods import BASELINE_SETS
from benchmark.scorecard import SCORECARD_PATH, load_scorecard
from experiments import common
from experiments import summarize

COMPARED_METRICS = []
for metric_name in harness.METRICS:
    if metric_name != "honest_stake_lost_eq12":
        COMPARED_METRICS.append(metric_name)
ROW_COLUMNS = ["window", "scenario", "variable", "config"]


def row_label(row):
    parts = []
    for column in ROW_COLUMNS:
        parts.append(row[column])
    return "|".join(parts)


def stats_of(row, metric):
    if row[metric] == "":
        return None
    return {"mean": float(row[metric]), "ci_low": float(row[metric + "_low"]), "ci_high": float(row[metric + "_high"])}


def better_mean(first, second, metric):
    if harness.LOWER_IS_BETTER[metric]:
        return first["mean"] < second["mean"]
    return first["mean"] > second["mean"]


def strongest_baseline(baselines, metric):
    best = None
    for row in baselines:
        stats = stats_of(row, metric)
        if stats is None:
            continue
        if best is None or better_mean(stats, best["stats"], metric):
            best = {"method": row["method"], "stats": stats}
    return best


def verdict(new, base, metric):
    if summarize.intervals_overlap(new, base):
        return "no clear difference"
    if better_mean(new, base, metric):
        return "better"
    return "worse"


def interval_text(stats):
    return str(round(stats["mean"], 4)) + " [" + str(round(stats["ci_low"], 4)) + ", " + str(round(stats["ci_high"], 4)) + "]"


def compare(method, windows, baseline_set="v1"):
    baseline_methods = BASELINE_SETS[baseline_set]
    rows = load_scorecard(SCORECARD_PATH)
    baselines_by_label = {}
    for row in rows:
        if row["method"] in baseline_methods:
            label = row_label(row)
            if label not in baselines_by_label:
                baselines_by_label[label] = []
            baselines_by_label[label].append(row)
    results = []
    for row in rows:
        if row["method"] != method or row["window"] not in windows:
            continue
        baselines = baselines_by_label.get(row_label(row), [])
        for metric in COMPARED_METRICS:
            new = stats_of(row, metric)
            if new is None:
                continue
            best = strongest_baseline(baselines, metric)
            if best is None:
                continue
            out = {}
            for column in ROW_COLUMNS:
                out[column] = row[column]
            out["metric"] = metric
            out["lower_is_better"] = harness.LOWER_IS_BETTER[metric]
            out["method"] = method
            out["method_value"] = interval_text(new)
            out["strongest_baseline"] = best["method"]
            out["baseline_value"] = interval_text(best["stats"])
            out["verdict"] = verdict(new, best["stats"], metric)
            results.append(out)
    return results


def markdown(method, windows, results, baseline_set="v1"):
    lines = []
    lines.append("# " + method + " vs the strongest baseline-" + baseline_set + " variant per metric (windows: " + ", ".join(windows) + ")")
    lines.append("")
    lines.append("Each scorecard row and metric is compared with the baseline variant that has the best mean on that metric; verdicts use the P2-6 interval rule (non-overlapping 95% intervals).")
    lines.append("")
    lines.append("| Metric | Better | Worse | No clear difference |")
    lines.append("|---|---|---|---|")
    totals = {"better": 0, "worse": 0, "no clear difference": 0}
    for metric in COMPARED_METRICS:
        counts = {"better": 0, "worse": 0, "no clear difference": 0}
        for row in results:
            if row["metric"] == metric:
                counts[row["verdict"]] = counts[row["verdict"]] + 1
                totals[row["verdict"]] = totals[row["verdict"]] + 1
        if counts["better"] + counts["worse"] + counts["no clear difference"] > 0:
            lines.append("| " + metric + " | " + str(counts["better"]) + " | " + str(counts["worse"]) + " | " + str(counts["no clear difference"]) + " |")
    lines.append("| **all** | **" + str(totals["better"]) + "** | **" + str(totals["worse"]) + "** | **" + str(totals["no clear difference"]) + "** |")
    lines.append("")
    lines.append("Rows where " + method + " is worse:")
    lines.append("")
    lines.append("| Window | Scenario | Variable | Config | Metric | " + method + " | Strongest baseline | Baseline value |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for row in results:
        if row["verdict"] == "worse":
            lines.append("| " + row["window"] + " | " + row["scenario"] + " | " + row["variable"] + " | " + row["config"] + " | " + row["metric"] + " | " + row["method_value"] + " | " + row["strongest_baseline"] + " | " + row["baseline_value"] + " |")
    lines.append("")
    return "\n".join(lines) + "\n"


def main(arguments):
    method = None
    windows = ["A"]
    baseline_set = "v1"
    for argument in arguments:
        if argument.startswith("--method="):
            method = argument[len("--method="):]
        elif argument == "--method":
            continue
        elif argument.startswith("--windows="):
            windows = argument[len("--windows="):].split(",")
        elif argument.startswith("--baselines="):
            baseline_set = argument[len("--baselines="):]
            if baseline_set not in BASELINE_SETS:
                raise ValueError("--baselines must be v1 or v2")
        elif method is None and not argument.startswith("--"):
            method = argument
        else:
            raise ValueError("unknown argument: " + argument)
    if method is None:
        raise ValueError("usage: compare.py --method NAME [--windows=A] [--baselines=v1|v2] (Window B only for the final comparison)")
    if "B" in windows:
        print("note: Window B is the held-out test window; use it once, for the final comparison")
    results = compare(method, windows, baseline_set)
    columns = []
    for column in ROW_COLUMNS:
        columns.append(column)
    for column in ["metric", "lower_is_better", "method", "method_value", "strongest_baseline", "baseline_value", "verdict"]:
        columns.append(column)
    suffix = method + "_" + "".join(windows)
    if baseline_set != "v1":
        suffix = suffix + "_vs_" + baseline_set
    csv_path = os.path.join(harness.BENCHMARK_DIR, "compare_" + suffix + ".csv")
    md_path = os.path.join(harness.BENCHMARK_DIR, "compare_" + suffix + ".md")
    common.write_rows(csv_path, columns, results)
    with open(md_path, "w") as handle:
        handle.write(markdown(method, windows, results, baseline_set))
    print("wrote", csv_path, "and", md_path, ":", len(results), "comparisons")


if __name__ == "__main__":
    main(sys.argv[1:])
