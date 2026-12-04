import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments import common
from experiments import summarize
from iot import experiments as ex
from iot.calibrate_real import SUMMARY_DIR

TEXT_COLUMNS = ["experiment", "variable", "config", "kind", "method", "attackers", "start_time", "event_point", "ttd_list", "seed", "start", "seconds"]
GROUP_COLUMNS = ["experiment", "variable", "config", "kind", "size_s", "size_units", "ramp_hours", "k", "m", "n_attackers", "method"]
STAT_COLUMNS = ["metric", "runs", "n", "mean", "std", "ci_low", "ci_high"]
KEY_METRICS = {
    "i1": ["detection_rate", "ttd_mean", "ttd_minutes", "ttd_detected_mean", "fpr_d12c", "fpr_d12a", "honest_stake_lost", "attacker_in_mis_share", "consensus_error_attack", "alpha_attack", "sigma_attack", "mis_mean", "absent_share"],
    "i2": ["detection_rate", "ttd_mean", "ttd_detected_mean", "bias_at_detection_s", "bias_at_detection_units", "fpr_d12c", "attacker_in_mis_share", "consensus_error_attack", "alpha_attack", "sigma_attack", "absent_share"],
    "i3": ["detection_rate", "on_caught_share", "off_caught_share", "on_in_mis_share", "consensus_error_on", "consensus_error_off", "attacker_stake_lost", "fpr_d12c", "alpha_attack", "sigma_attack", "absent_share"],
    "i4": ["detection_rate", "ttd_mean", "ttd_detected_mean", "attacker_in_mis_share", "consensus_error_attack", "fpr_d12c", "fpr_d12a", "honest_stake_lost", "alpha_attack", "sigma_attack", "mis_mean", "absent_share"],
    "i5": ["fpr_d12c_event", "fpr_d12c_event_base", "fpr_d12c_after", "fpr_d12c_after_base", "fpr_d12a_event_after", "fpr_d12a_event_after_base", "stake_lost_event", "stake_lost_event_base", "min_trust_event", "min_trust_event_base", "max_trust_gap", "recovery_rounds", "recovered", "alpha_event", "sigma_event", "mis_event", "consensus_error_event", "consensus_error_event_base", "absent_share"],
}


def metric_columns():
    columns = []
    for column in ex.raw_columns():
        if column not in TEXT_COLUMNS and column not in GROUP_COLUMNS:
            columns.append(column)
    return columns


def group_rows(rows):
    order = []
    groups = {}
    for row in rows:
        parts = []
        for column in GROUP_COLUMNS:
            parts.append(row[column])
        label = "|".join(parts)
        if label not in groups:
            groups[label] = {"first": row, "rows": []}
            order.append(label)
        groups[label]["rows"].append(row)
    result = {"order": order, "groups": groups}
    return result


def stats_for(group_rows_list, metric):
    values = []
    for row in group_rows_list:
        if row[metric] != "":
            values.append(float(row[metric]))
    stats = summarize.describe(values)
    stats["runs"] = len(group_rows_list)
    return stats


def interval_text(stats):
    if stats["mean"] is None:
        return ""
    return str(round(stats["mean"], 3)) + " [" + str(round(stats["ci_low"], 3)) + ", " + str(round(stats["ci_high"], 3)) + "]"


def summarize_experiment(experiment):
    rows = common.read_rows(ex.raw_file(experiment))
    grouped = group_rows(rows)
    long_rows = []
    key_rows = []
    for label in grouped["order"]:
        group = grouped["groups"][label]
        key = {}
        for column in GROUP_COLUMNS:
            key[column] = group["first"][column]
        key["runs"] = len(group["rows"])
        for metric in metric_columns():
            stats = stats_for(group["rows"], metric)
            out = {}
            for column in GROUP_COLUMNS:
                out[column] = group["first"][column]
            out["metric"] = metric
            out["runs"] = stats["runs"]
            out["n"] = stats["n"]
            out["mean"] = common.clean_value(stats["mean"])
            out["std"] = common.clean_value(stats["std"])
            out["ci_low"] = common.clean_value(stats["ci_low"])
            out["ci_high"] = common.clean_value(stats["ci_high"])
            long_rows.append(out)
            if metric in KEY_METRICS[experiment]:
                key[metric] = interval_text(stats)
        key_rows.append(key)
    columns = []
    for column in GROUP_COLUMNS:
        columns.append(column)
    for column in STAT_COLUMNS:
        columns.append(column)
    common.write_rows(os.path.join(SUMMARY_DIR, experiment + "_summary.csv"), columns, long_rows)
    key_columns = []
    for column in GROUP_COLUMNS:
        key_columns.append(column)
    key_columns.append("runs")
    for metric in KEY_METRICS[experiment]:
        key_columns.append(metric)
    common.write_rows(os.path.join(SUMMARY_DIR, "key_" + experiment + ".csv"), key_columns, key_rows)
    print("summarized", experiment, ":", len(rows), "rows,", len(grouped["order"]), "groups")
    return long_rows


def inertia_rows():
    rows = common.read_rows(ex.raw_file("i1"))
    grouped = group_rows(rows)
    output = []
    for label in grouped["order"]:
        group = grouped["groups"][label]
        starts = []
        ttds = []
        for row in group["rows"]:
            if float(row["detection_rate"]) == 100.0:
                starts.append(float(row["start"]))
                ttds.append(float(row["ttd_mean"]))
        out = {}
        out["variable"] = group["first"]["variable"]
        out["config"] = group["first"]["config"]
        out["method"] = group["first"]["method"]
        out["runs"] = len(group["rows"])
        out["runs_all_detected"] = len(starts)
        if len(starts) >= 3 and float(np.std(starts)) > 0.0 and float(np.std(ttds)) > 0.0:
            out["correlation_start_ttd"] = common.clean_value(float(np.corrcoef(starts, ttds)[0, 1]))
            out["slope_ttd_per_round_of_start"] = common.clean_value(float(np.polyfit(starts, ttds, 1)[0]))
        else:
            out["correlation_start_ttd"] = ""
            out["slope_ttd_per_round_of_start"] = ""
        output.append(out)
    columns = ["variable", "config", "method", "runs", "runs_all_detected", "correlation_start_ttd", "slope_ttd_per_round_of_start"]
    common.write_rows(os.path.join(SUMMARY_DIR, "i1_static_inertia.csv"), columns, output)
    print("wrote i1_static_inertia.csv")


def lowest_first(rows, column):
    ordered = []
    for row in rows:
        ordered.append(row)
    for i in range(len(ordered)):
        best = i
        for j in range(i + 1, len(ordered)):
            if float(ordered[j][column]) < float(ordered[best][column]):
                best = j
        if best != i:
            chosen = ordered[best]
            ordered[best] = ordered[i]
            ordered[i] = chosen
    return ordered


def i0_summary():
    rows = common.read_rows(os.path.join(ex.RAW_DIR, "i0_no_attack.csv"))
    columns = []
    for column in rows[0]:
        columns.append(column)
    common.write_rows(os.path.join(SUMMARY_DIR, "i0_summary.csv"), columns, rows)
    sensors = common.read_rows(os.path.join(ex.RAW_DIR, "i0_sensors.csv"))
    closest = []
    for variable in ["temperature", "humidity"]:
        for entry in ex.METHODS:
            selected = []
            for row in sensors:
                if row["variable"] == variable and row["method"] == entry["label"]:
                    selected.append(row)
            ordered = lowest_first(selected, "min_trust_eval")
            for row in ordered[:5]:
                closest.append(row)
    common.write_rows(os.path.join(SUMMARY_DIR, "i0_closest_to_tau.csv"), ex.I0_SENSOR_COLUMNS, closest)
    print("wrote i0_summary.csv and i0_closest_to_tau.csv")


def run_counts():
    output = []
    for experiment in ["i1", "i2", "i3", "i4", "i5"]:
        rows = common.read_rows(ex.raw_file(experiment))
        seconds = 0.0
        for row in rows:
            seconds = seconds + float(row["seconds"])
        output.append({"experiment": experiment, "rows": len(rows), "compute_seconds": common.clean_value(seconds)})
    common.write_rows(os.path.join(SUMMARY_DIR, "run_counts.csv"), ["experiment", "rows", "compute_seconds"], output)
    for row in output:
        print(row["experiment"], "rows", row["rows"], "compute s", row["compute_seconds"])


def main():
    os.makedirs(SUMMARY_DIR, exist_ok=True)
    all_rows = []
    for experiment in ["i1", "i2", "i3", "i4", "i5"]:
        for row in summarize_experiment(experiment):
            all_rows.append(row)
    columns = []
    for column in GROUP_COLUMNS:
        columns.append(column)
    for column in STAT_COLUMNS:
        columns.append(column)
    common.write_rows(os.path.join(SUMMARY_DIR, "all_summary.csv"), columns, all_rows)
    inertia_rows()
    i0_summary()
    run_counts()


if __name__ == "__main__":
    main()
