import datetime
import gzip
import hashlib
import os
import sys
import urllib.request

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")
PREPARED_DIR = os.path.join(ROOT, "data", "prepared")
SOURCES = [
    {"name": "data.txt.gz", "url": "https://db.csail.mit.edu/labdata/data.txt.gz"},
    {"name": "mote_locs.txt", "url": "https://db.csail.mit.edu/labdata/mote_locs.txt"},
]
BASE_TIME = datetime.datetime(2004, 2, 28, 0, 0, 0)
ROUND_SECONDS = 300
ROUNDS_PER_DAY = 288
WINDOW_DAYS = 7
TRAINING_DAYS = 2
MIN_COVERAGE = 0.9
MIN_COVERAGE_B = 0.8
ROLLING_HALF_WIDTH = 900.0
VARIABLES = {
    "temperature": {"column": 4, "low": 5.0, "high": 50.0, "max_jump": 5.0, "unit": "C"},
    "humidity": {"column": 5, "low": 0.0, "high": 100.0, "max_jump": 5.0, "unit": "%"},
}
MIN_VOLTAGE = 2.3


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1 << 20)
            if len(block) == 0:
                break
            digest.update(block)
    return digest.hexdigest()


def download_all():
    os.makedirs(RAW_DIR, exist_ok=True)
    hashes = {}
    for source in SOURCES:
        path = os.path.join(RAW_DIR, source["name"])
        if not os.path.exists(path):
            print("downloading", source["url"])
            urllib.request.urlretrieve(source["url"], path)
        hashes[source["name"]] = sha256_of(path)
        print(source["name"], "bytes", os.path.getsize(path), "sha256", hashes[source["name"]])
    return hashes


def seconds_since_base(date_text, time_text):
    moment = datetime.datetime.fromisoformat(date_text + " " + time_text)
    return (moment - BASE_TIME).total_seconds()


def read_rows(path):
    times = []
    motes = []
    temperatures = []
    humidities = []
    voltages = []
    total = 0
    missing = 0
    with gzip.open(path, "rt") as handle:
        for line in handle:
            total = total + 1
            parts = line.split()
            if len(parts) != 8:
                missing = missing + 1
                continue
            try:
                moment = seconds_since_base(parts[0], parts[1])
                mote = int(parts[3])
                temperature = float(parts[4])
                humidity = float(parts[5])
                voltage = float(parts[7])
            except ValueError:
                missing = missing + 1
                continue
            times.append(moment)
            motes.append(mote)
            temperatures.append(temperature)
            humidities.append(humidity)
            voltages.append(voltage)
    result = {}
    result["total"] = total
    result["missing"] = missing
    result["time"] = np.array(times)
    result["mote"] = np.array(motes, dtype=int)
    result["temperature"] = np.array(temperatures)
    result["humidity"] = np.array(humidities)
    result["voltage"] = np.array(voltages)
    return result


def rolling_outliers(times, values, motes, half_width, max_jump):
    outlier = np.zeros(len(values), dtype=bool)
    for mote in np.unique(motes):
        indices = np.nonzero(motes == mote)[0]
        order = indices[np.argsort(times[indices], kind="stable")]
        sorted_times = times[order]
        sorted_values = values[order]
        lefts = np.searchsorted(sorted_times, sorted_times - half_width, side="left")
        rights = np.searchsorted(sorted_times, sorted_times + half_width, side="right")
        for position in range(len(order)):
            median = np.median(sorted_values[lefts[position]:rights[position]])
            if abs(sorted_values[position] - median) > max_jump:
                outlier[order[position]] = True
    return outlier


def clean_variable(rows, name):
    spec = VARIABLES[name]
    values = rows[name]
    keep = np.ones(len(values), dtype=bool)
    counts = {}
    counts["rows read"] = rows["total"]
    counts["missing or unreadable values"] = rows["missing"]

    bad_mote = np.logical_or(rows["mote"] < 1, rows["mote"] > 54)
    counts["moteid outside 1-54"] = int(np.sum(np.logical_and(keep, bad_mote)))
    keep = np.logical_and(keep, np.logical_not(bad_mote))

    out_of_range = np.logical_or(values < spec["low"], values > spec["high"])
    counts[name + " outside [" + str(spec["low"]) + ", " + str(spec["high"]) + "] " + spec["unit"]] = int(np.sum(np.logical_and(keep, out_of_range)))
    keep = np.logical_and(keep, np.logical_not(out_of_range))

    low_voltage = rows["voltage"] < MIN_VOLTAGE
    counts["voltage below " + str(MIN_VOLTAGE) + " V"] = int(np.sum(np.logical_and(keep, low_voltage)))
    keep = np.logical_and(keep, np.logical_not(low_voltage))

    kept = np.nonzero(keep)[0]
    outliers = rolling_outliers(rows["time"][kept], values[kept], rows["mote"][kept], ROLLING_HALF_WIDTH, spec["max_jump"])
    counts["more than " + str(spec["max_jump"]) + " " + spec["unit"] + " from the 30-minute rolling median"] = int(np.sum(outliers))
    keep[kept[outliers]] = False
    counts["rows kept"] = int(np.sum(keep))

    result = {}
    result["time"] = rows["time"][keep]
    result["mote"] = rows["mote"][keep]
    result["value"] = values[keep]
    result["counts"] = counts
    return result


def resample(cleaned, total_rounds):
    bins = {}
    for index in range(len(cleaned["value"])):
        round_index = int(cleaned["time"][index] // ROUND_SECONDS)
        if round_index < 0 or round_index >= total_rounds:
            continue
        key = round_index * 54 + int(cleaned["mote"][index]) - 1
        if key not in bins:
            bins[key] = []
        bins[key].append(cleaned["value"][index])
    matrix = np.full((total_rounds, 54), np.nan)
    for key in bins:
        matrix[key // 54, key % 54] = np.median(bins[key])
    return matrix


def choose_window(matrix, earliest_start, min_coverage):
    window = WINDOW_DAYS * ROUNDS_PER_DAY
    present = np.logical_not(np.isnan(matrix)).astype(int)
    cumulative = np.zeros((matrix.shape[0] + 1, matrix.shape[1]), dtype=int)
    cumulative[1:] = np.cumsum(present, axis=0)
    best = {"start": -1, "count": -1, "coverage": -1.0}
    for start in range(earliest_start, matrix.shape[0] - window + 1):
        coverage = (cumulative[start + window] - cumulative[start]) / window
        qualifying = coverage >= min_coverage
        count = int(np.sum(qualifying))
        total_coverage = float(np.sum(coverage[qualifying]))
        better = count > best["count"] or (count == best["count"] and total_coverage > best["coverage"])
        if better:
            best = {"start": start, "count": count, "coverage": total_coverage}
    coverage = (cumulative[best["start"] + window] - cumulative[best["start"]]) / window
    sensors = []
    for mote_index in range(matrix.shape[1]):
        if coverage[mote_index] >= min_coverage:
            sensors.append(mote_index + 1)
    best["sensors"] = sensors
    best["coverage_by_mote"] = coverage
    return best


def read_positions():
    positions = {}
    with open(os.path.join(RAW_DIR, "mote_locs.txt")) as handle:
        for line in handle:
            parts = line.split()
            if len(parts) == 3:
                positions[int(parts[0])] = [float(parts[1]), float(parts[2])]
    return positions


def round_time_text(round_index):
    moment = BASE_TIME + datetime.timedelta(seconds=round_index * ROUND_SECONDS)
    return moment.isoformat(sep=" ")


def window_arrays(matrix, start, sensors, positions):
    window = WINDOW_DAYS * ROUNDS_PER_DAY
    columns = []
    for mote in sensors:
        columns.append(mote - 1)
    reports = matrix[start:start + window][:, columns]
    available = np.logical_not(np.isnan(reports))
    timestamps = []
    for offset in range(window):
        timestamps.append(round_time_text(start + offset))
    position_rows = []
    for mote in sensors:
        position_rows.append(positions[mote])
    result = {}
    result["reports"] = reports
    result["available"] = available
    result["timestamps"] = np.array(timestamps)
    result["sensor_ids"] = np.array(sensors, dtype=int)
    result["positions"] = np.array(position_rows)
    result["start_round"] = start
    return result


def save_prepared(name, arrays):
    os.makedirs(PREPARED_DIR, exist_ok=True)
    path = os.path.join(PREPARED_DIR, name + ".npz")
    if os.path.exists(path):
        print("kept existing", path)
        return
    np.savez(path, reports=arrays["reports"], available=arrays["available"], timestamps=arrays["timestamps"], sensor_ids=arrays["sensor_ids"], positions=arrays["positions"], training_rounds=TRAINING_DAYS * ROUNDS_PER_DAY, rounds_per_day=ROUNDS_PER_DAY, round_minutes=ROUND_SECONDS // 60)
    print("saved", path)


def value_stats(arrays):
    reports = arrays["reports"]
    available = arrays["available"]
    values = reports[available]
    daily_ranges = []
    for column in range(reports.shape[1]):
        for day in range(WINDOW_DAYS):
            block = reports[day * ROUNDS_PER_DAY:(day + 1) * ROUNDS_PER_DAY, column]
            block = block[np.logical_not(np.isnan(block))]
            if len(block) > 0:
                daily_ranges.append(float(np.max(block) - np.min(block)))
    spreads = []
    for t in range(reports.shape[0]):
        row = reports[t][available[t]]
        if len(row) > 1:
            spreads.append(float(np.std(row)))
    result = {}
    result["missing_share"] = 100.0 * (1.0 - float(np.mean(available)))
    result["mean"] = float(np.mean(values))
    result["std"] = float(np.std(values))
    result["min"] = float(np.min(values))
    result["max"] = float(np.max(values))
    result["daily_range_median"] = float(np.median(daily_ranges))
    result["cross_sensor_std_median"] = float(np.median(spreads))
    result["cross_sensor_std_p95"] = float(np.percentile(spreads, 95))
    return result


def rounded(value):
    return str(round(value, 3))


def notes_text(title, window_rule, hashes, counts, window, arrays_by_name, stats_by_name, positions):
    lines = []
    lines.append("# " + title)
    lines.append("")
    lines.append("Written by `iot/prepare_data.py`. Source: https://db.csail.mit.edu/labdata/labdata.html")
    lines.append("")
    lines.append("## Raw files (SHA-256)")
    lines.append("")
    for name in hashes:
        lines.append("- `" + name + "`: " + hashes[name])
    lines.append("")
    lines.append("## Cleaning (rows removed by each rule, applied in this order)")
    lines.append("")
    for name in counts:
        lines.append("### " + name)
        lines.append("")
        lines.append("| Rule | Rows |")
        lines.append("|---|---|")
        for rule in counts[name]:
            lines.append("| " + rule + " | " + str(counts[name][rule]) + " |")
        lines.append("")
    first = arrays_by_name["temperature"]["timestamps"][0]
    last = arrays_by_name["temperature"]["timestamps"][-1]
    training_end = arrays_by_name["temperature"]["timestamps"][TRAINING_DAYS * ROUNDS_PER_DAY - 1]
    lines.append("## Window")
    lines.append("")
    lines.append("- 5-minute rounds; " + str(WINDOW_DAYS) + " days = " + str(WINDOW_DAYS * ROUNDS_PER_DAY) + " rounds, from " + first + " to " + last + " (round start times)")
    lines.append("- Training window (days 1-2, calibration only): rounds 0-" + str(TRAINING_DAYS * ROUNDS_PER_DAY - 1) + ", up to " + training_end)
    lines.append("- Evaluation window (days 3-7): rounds " + str(TRAINING_DAYS * ROUNDS_PER_DAY) + "-" + str(WINDOW_DAYS * ROUNDS_PER_DAY - 1))
    lines.append(window_rule)
    lines.append("- Sensors: " + str(len(window["sensors"])))
    lines.append("")
    lines.append("| Sensor | x (m) | y (m) | temperature rounds present (%) | humidity rounds present (%) |")
    lines.append("|---|---|---|---|---|")
    for index in range(len(window["sensors"])):
        mote = window["sensors"][index]
        temperature_share = 100.0 * float(np.mean(arrays_by_name["temperature"]["available"][:, index]))
        humidity_share = 100.0 * float(np.mean(arrays_by_name["humidity"]["available"][:, index]))
        lines.append("| " + str(mote) + " | " + str(positions[mote][0]) + " | " + str(positions[mote][1]) + " | " + rounded(temperature_share) + " | " + rounded(humidity_share) + " |")
    lines.append("")
    lines.append("## Basic statistics over the window (available readings)")
    lines.append("")
    lines.append("| Variable | Missing node-rounds (%) | Mean | Std | Min | Max | Median daily range per sensor | Median cross-sensor std per round | 95th pct cross-sensor std |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for name in stats_by_name:
        stats = stats_by_name[name]
        lines.append("| " + name + " | " + rounded(stats["missing_share"]) + " | " + rounded(stats["mean"]) + " | " + rounded(stats["std"]) + " | " + rounded(stats["min"]) + " | " + rounded(stats["max"]) + " | " + rounded(stats["daily_range_median"]) + " | " + rounded(stats["cross_sensor_std_median"]) + " | " + rounded(stats["cross_sensor_std_p95"]) + " |")
    lines.append("")
    return "\n".join(lines) + "\n"


def main():
    hashes = download_all()
    rows = read_rows(os.path.join(RAW_DIR, "data.txt.gz"))
    print("rows read", rows["total"], "missing or unreadable", rows["missing"])
    total_rounds = int(np.max(rows["time"]) // ROUND_SECONDS) + 1
    positions = read_positions()

    counts = {}
    matrices = {}
    for name in ["temperature", "humidity"]:
        cleaned = clean_variable(rows, name)
        counts[name] = cleaned["counts"]
        for rule in cleaned["counts"]:
            print(name, "|", rule, "|", cleaned["counts"][rule])
        matrices[name] = resample(cleaned, total_rounds)

    window_a = choose_window(matrices["temperature"], 0, MIN_COVERAGE)
    earliest_b = window_a["start"] + (WINDOW_DAYS + 1) * ROUNDS_PER_DAY
    window_b = choose_window(matrices["temperature"], earliest_b, MIN_COVERAGE_B)
    windows = [
        {"label": "A", "window": window_a, "suffix": "", "notes": "DATA_NOTES.md", "title": "Prepared Intel Berkeley Lab data (Window A, development)", "rule": "- Chosen by temperature: the 7-day span where the most sensors have at least 90% of rounds present (ties: highest total coverage, then earliest). Humidity uses the same window and sensors."},
        {"label": "B", "window": window_b, "suffix": "_B", "notes": "WINDOW_B_NOTES.md", "title": "Prepared Intel Berkeley Lab data (Window B, held-out test)", "rule": "- Same rule as Window A with the presence threshold lowered to 80% (P5-3: at 90% only 9 sensors qualify after Window A, because motes fail through March), restricted to start at least 1 day after Window A ends (earliest start " + round_time_text(earliest_b) + "). Humidity uses the same window and sensors. Calibrated on its own first 2 days. Used once, for the final comparison; nothing may be tuned on it."},
    ]
    for entry in windows:
        window = entry["window"]
        print("window", entry["label"], "start round", window["start"], "at", round_time_text(window["start"]), "sensors", window["count"])
        print("sensors", window["sensors"])
        arrays_by_name = {}
        stats_by_name = {}
        for name in ["temperature", "humidity"]:
            arrays = window_arrays(matrices[name], window["start"], window["sensors"], positions)
            save_prepared(name + entry["suffix"], arrays)
            arrays_by_name[name] = arrays
            stats_by_name[name] = value_stats(arrays)
            print(name, "missing share (%)", round(stats_by_name[name]["missing_share"], 3))
        notes_path = os.path.join(PREPARED_DIR, entry["notes"])
        with open(notes_path, "w") as handle:
            handle.write(notes_text(entry["title"], entry["rule"], hashes, counts, window, arrays_by_name, stats_by_name, positions))
        print("wrote", notes_path)


if __name__ == "__main__":
    main()
