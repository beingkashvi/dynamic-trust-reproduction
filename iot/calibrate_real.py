import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dtd import core
from dtd.config import default_params
from dtd.simulation import carry_forward
from experiments import common

PREPARED_DIR = os.path.join(common.ROOT, "data", "prepared")
PHASE4_DIR = os.path.join(common.ROOT, "results", "phase4")
SUMMARY_DIR = os.path.join(PHASE4_DIR, "summary")
VARIABLES = ["temperature", "humidity"]
UNITS = {"temperature": "C", "humidity": "%"}


def window_suffix(window):
    if window == "A":
        return ""
    if window == "B":
        return "_B"
    raise ValueError("unknown window: " + str(window))


def load_dataset(name, window="A"):
    data = np.load(os.path.join(PREPARED_DIR, name + window_suffix(window) + ".npz"))
    dataset = {}
    dataset["name"] = name
    dataset["window"] = window
    dataset["unit"] = UNITS[name]
    dataset["reports"] = data["reports"]
    dataset["available"] = data["available"]
    dataset["timestamps"] = data["timestamps"]
    dataset["sensor_ids"] = data["sensor_ids"]
    dataset["positions"] = data["positions"]
    dataset["training_rounds"] = int(data["training_rounds"])
    dataset["rounds_per_day"] = int(data["rounds_per_day"])
    dataset["round_minutes"] = int(data["round_minutes"])
    return dataset


def mean_present_pair_weight(weights, present):
    n = weights.shape[0]
    upper = np.triu(np.ones((n, n), dtype=bool), 1)
    both = np.logical_and(np.logical_and.outer(present, present), upper)
    if not both.any():
        return None
    return float(np.mean(weights[both]))


def calibrate_real(dataset):
    params = default_params()
    training = dataset["training_rounds"]
    observed = carry_forward(dataset["reports"][:training], dataset["available"][:training], params["carry_forward_rounds"])
    n = dataset["reports"].shape[1]
    weights = np.zeros((n, n))
    pair_totals = np.zeros((n, n))
    pair_counts = np.zeros((n, n))
    round_means = []
    sigmas = []
    alphas = []
    for t in range(training):
        present = observed["present"][t]
        values = observed["values"][t]
        sigma = core.compute_volatility(values[present])
        alpha = core.compute_alpha(sigma, params["alpha_base"], params["beta"])
        updated = core.update_aewma_weights(weights, values, alpha)
        weights = core.keep_present_pairs(weights, updated, present)
        both = np.logical_and.outer(present, present)
        pair_totals = pair_totals + np.where(both, core.pairwise_differences(values), 0.0)
        pair_counts = pair_counts + both
        sigmas.append(sigma)
        alphas.append(alpha)
        if t >= training // 2:
            value = mean_present_pair_weight(weights, present)
            if value is not None:
                round_means.append(value)

    mu = float(np.mean(round_means))
    sigma_calm = float(np.median(sigmas))
    pair_means = np.zeros((n, n))
    np.divide(pair_totals, pair_counts, out=pair_means, where=pair_counts > 0)

    result = {}
    result["mu"] = mu
    result["K"] = mu / (-math.log(params["trust_target"]))
    result["theta"] = params["theta_multiplier"] * mu
    result["lambda_penalty"] = 1.0 / result["K"]
    result["sigma_calm"] = sigma_calm
    result["s"] = mu
    result["sigma_mean"] = float(np.mean(sigmas))
    result["alpha_raw_median"] = float(np.median(alphas))
    result["alpha_norm_median"] = core.compute_alpha(1.0, params["alpha_base"], params["beta"])
    result["pair_means"] = pair_means
    return result


def iot_params(calibration, dataset, sigma_mode):
    params = default_params()
    params["N"] = dataset["reports"].shape[1]
    params["T"] = dataset["reports"].shape[0]
    params["n_attackers"] = 0
    params["mu"] = calibration["mu"]
    params["K"] = calibration["K"]
    params["theta"] = calibration["theta"]
    params["lambda_penalty"] = calibration["lambda_penalty"]
    params["sigma_calm"] = calibration["sigma_calm"]
    params["s"] = calibration["s"]
    params["sigma_mode"] = sigma_mode
    return params


def distance(positions, a, b):
    return math.sqrt((positions[a][0] - positions[b][0]) ** 2 + (positions[a][1] - positions[b][1]) ** 2)


def pair_rows(dataset, calibration):
    n = dataset["reports"].shape[1]
    rows = []
    for i in range(n):
        for j in range(i + 1, n):
            row = {}
            row["variable"] = dataset["name"]
            row["sensor_a"] = int(dataset["sensor_ids"][i])
            row["sensor_b"] = int(dataset["sensor_ids"][j])
            row["mean_abs_difference"] = calibration["pair_means"][i, j]
            row["in_units_of_s"] = calibration["pair_means"][i, j] / calibration["s"]
            row["distance_m"] = distance(dataset["positions"], i, j)
            rows.append(row)
    return rows


def largest_first(rows, column):
    ordered = []
    for row in rows:
        ordered.append(row)
    for i in range(len(ordered)):
        best = i
        for j in range(i + 1, len(ordered)):
            if ordered[j][column] > ordered[best][column]:
                best = j
        if best != i:
            chosen = ordered[best]
            ordered[best] = ordered[i]
            ordered[i] = chosen
    return ordered


def sensor_rows(dataset, calibration):
    n = dataset["reports"].shape[1]
    rows = []
    for i in range(n):
        total = 0.0
        for j in range(n):
            if j != i:
                total = total + calibration["pair_means"][i, j]
        row = {}
        row["variable"] = dataset["name"]
        row["sensor"] = int(dataset["sensor_ids"][i])
        row["x"] = dataset["positions"][i][0]
        row["y"] = dataset["positions"][i][1]
        row["mean_abs_difference_to_others"] = total / (n - 1)
        row["in_units_of_s"] = total / (n - 1) / calibration["s"]
        rows.append(row)
    return rows


def spread_summary(rows):
    values = []
    distances = []
    for row in rows:
        values.append(row["mean_abs_difference"])
        distances.append(row["distance_m"])
    result = {}
    result["median"] = float(np.median(values))
    result["p95"] = float(np.percentile(values, 95))
    result["max"] = float(np.max(values))
    result["min"] = float(np.min(values))
    result["correlation_with_distance"] = float(np.corrcoef(values, distances)[0, 1])
    return result


def clean_row(row):
    cleaned = {}
    for column in row:
        if isinstance(row[column], str):
            cleaned[column] = row[column]
        else:
            cleaned[column] = common.clean_value(row[column])
    return cleaned


def main():
    os.makedirs(SUMMARY_DIR, exist_ok=True)
    calibration_rows = []
    all_pairs = []
    all_sensors = []
    for name in VARIABLES:
        dataset = load_dataset(name)
        calibration = calibrate_real(dataset)
        pairs = pair_rows(dataset, calibration)
        spread = spread_summary(pairs)
        print("")
        print("==", name, "==")
        print("K", round(calibration["K"], 4), "theta", round(calibration["theta"], 4), "sigma_calm", round(calibration["sigma_calm"], 4), "s", round(calibration["s"], 4), dataset["unit"])
        print("trust threshold K ln(1/tau)", round(calibration["K"] * math.log(1.0 / 0.4), 4), "=", round(calibration["K"] * math.log(1.0 / 0.4) / calibration["s"], 2), "s")
        print("alpha in training: raw sigma median", round(calibration["alpha_raw_median"], 3), "normalized sigma at the median", round(calibration["alpha_norm_median"], 3))
        print("pair mean |x_i - x_j|: min", round(spread["min"], 3), "median", round(spread["median"], 3), "p95", round(spread["p95"], 3), "max", round(spread["max"], 3), "correlation with distance", round(spread["correlation_with_distance"], 3))
        print("5 most-disagreeing pairs:")
        ordered = largest_first(pairs, "mean_abs_difference")
        for row in ordered[:5]:
            print("  sensors", row["sensor_a"], row["sensor_b"], "mean |diff|", round(row["mean_abs_difference"], 3), dataset["unit"], "=", round(row["in_units_of_s"], 2), "s, distance", round(row["distance_m"], 1), "m")
        row = {"variable": name, "unit": dataset["unit"]}
        for column in ["mu", "K", "theta", "lambda_penalty", "sigma_calm", "s", "sigma_mean", "alpha_raw_median", "alpha_norm_median"]:
            row[column] = calibration[column]
        row["trust_threshold"] = calibration["K"] * math.log(1.0 / 0.4)
        for column in spread:
            row["pair_" + column] = spread[column]
        calibration_rows.append(clean_row(row))
        for row in ordered:
            all_pairs.append(clean_row(row))
        for row in largest_first(sensor_rows(dataset, calibration), "mean_abs_difference_to_others"):
            all_sensors.append(clean_row(row))

    calibration_columns = ["variable", "unit", "mu", "K", "theta", "lambda_penalty", "sigma_calm", "s", "sigma_mean", "alpha_raw_median", "alpha_norm_median", "trust_threshold", "pair_min", "pair_median", "pair_p95", "pair_max", "pair_correlation_with_distance"]
    common.write_rows(os.path.join(SUMMARY_DIR, "calibration.csv"), calibration_columns, calibration_rows)
    common.write_rows(os.path.join(SUMMARY_DIR, "honest_pair_offsets.csv"), ["variable", "sensor_a", "sensor_b", "mean_abs_difference", "in_units_of_s", "distance_m"], all_pairs)
    common.write_rows(os.path.join(SUMMARY_DIR, "honest_sensor_offsets.csv"), ["variable", "sensor", "x", "y", "mean_abs_difference_to_others", "in_units_of_s"], all_sensors)
    print("")
    print("wrote calibration.csv, honest_pair_offsets.csv and honest_sensor_offsets.csv in", SUMMARY_DIR)


if __name__ == "__main__":
    main()
