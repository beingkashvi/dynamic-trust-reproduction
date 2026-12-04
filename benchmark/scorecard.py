import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from benchmark import harness
from experiments import common
from experiments import summarize

GROUP_COLUMNS = ["method", "trust_target", "window", "scenario", "variable", "config", "kind", "sign", "size_s", "ramp_hours", "k", "m", "n_attackers"]
SCORECARD_PATH = os.path.join(harness.BENCHMARK_DIR, "scorecard.csv")
OPERATING_PATH = os.path.join(harness.BENCHMARK_DIR, "operating_points.csv")


def scorecard_columns():
    columns = []
    for column in GROUP_COLUMNS:
        columns.append(column)
    columns.append("runs")
    for metric in harness.METRICS:
        columns.append(metric)
        columns.append(metric + "_low")
        columns.append(metric + "_high")
        columns.append(metric + "_n")
    return columns


def read_all_raw():
    rows = []
    if not os.path.exists(harness.RAW_DIR):
        return rows
    for name in sorted(os.listdir(harness.RAW_DIR)):
        if name.endswith(".csv"):
            for row in common.read_rows(os.path.join(harness.RAW_DIR, name)):
                rows.append(row)
    return rows


def group_rows(rows):
    order = []
    groups = {}
    for row in rows:
        parts = []
        for column in GROUP_COLUMNS:
            parts.append(row[column])
        label = "|".join(parts)
        if label not in groups:
            groups[label] = []
            order.append(label)
        groups[label].append(row)
    return {"order": order, "groups": groups}


def summary_row(group):
    out = {}
    for column in GROUP_COLUMNS:
        out[column] = group[0][column]
    out["runs"] = len(group)
    for metric in harness.METRICS:
        values = []
        for row in group:
            if row[metric] != "":
                values.append(float(row[metric]))
        stats = summarize.describe(values)
        out[metric] = common.clean_value(stats["mean"])
        out[metric + "_low"] = common.clean_value(stats["ci_low"])
        out[metric + "_high"] = common.clean_value(stats["ci_high"])
        out[metric + "_n"] = stats["n"]
    return out


def is_default_target(row):
    return abs(float(row["trust_target"]) - harness.DEFAULT_TARGET) < 1e-9


def operating_config_labels():
    labels = []
    for config in harness.operating_configs():
        labels.append(config["variable"] + "|" + config["config"])
    return labels


def load_scorecard(path):
    return common.read_rows(path)


def main():
    rows = read_all_raw()
    grouped = group_rows(rows)
    scorecard = []
    operating = []
    labels = operating_config_labels()
    for label in grouped["order"]:
        out = summary_row(grouped["groups"][label])
        if is_default_target(out):
            scorecard.append(out)
        if out["window"] == "A" and out["method"].startswith("dtd_") and out["variable"] + "|" + out["config"] in labels:
            operating.append(out)
    columns = scorecard_columns()
    common.write_rows(SCORECARD_PATH, columns, scorecard)
    common.write_rows(OPERATING_PATH, columns, operating)
    methods = []
    for row in scorecard:
        if row["method"] not in methods:
            methods.append(row["method"])
    print("wrote", SCORECARD_PATH, ":", len(scorecard), "rows for methods", methods)
    print("wrote", OPERATING_PATH, ":", len(operating), "rows")


if __name__ == "__main__":
    main()
