import json
import math
import os
import sys
from decimal import Decimal, getcontext

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXTENSION = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from dtd import core, journal_calibration, journal_config, journal_engine
import reference_model

getcontext().prec = 60
SCALE = 10 ** 18
PROFILES = {"raw": "journal_raw_beta__std_gamma", "normalized": "journal_normalized_beta__std_gamma"}
INPUT_DIR = os.path.join(EXTENSION, "fixtures", "inputs")
REFERENCE_DIR = os.path.join(EXTENSION, "results", "python_reference")


def to_fixed(value):
    return int((Decimal(repr(value)) * SCALE).to_integral_value())


def calibrated(mode):
    return journal_calibration.calibrate(journal_config.journal_params(PROFILES[mode], None))


def run_params(base, T, N):
    params = dict(base)
    params["T"] = T
    params["N"] = N
    params["first_malicious_round"] = T
    return params


def contract_params(base, mode, N):
    result = {}
    result["alphaBase"] = str(to_fixed(base["alpha_base"]))
    result["betaValue"] = str(to_fixed(base["beta_value"]))
    result["betaMode"] = 0 if mode == "raw" else 1
    result["sigmaNormal"] = str(to_fixed(base["sigma_normal"]))
    result["theta"] = str(to_fixed(base["theta"]))
    result["trustScale"] = str(to_fixed(base["K_aewma"]))
    result["lambda"] = str((SCALE * SCALE) // to_fixed(base["K_aewma"]))
    result["tau"] = str(to_fixed(base["tau"]))
    result["minStake"] = str(to_fixed(base["initial_stake"]))
    result["minReports"] = N // 2 + 1
    return result


def fmt(value, places):
    return format(Decimal(repr(float(value))).quantize(Decimal(1).scaleb(-places)), "f")


def matrix_strings(values, places):
    rows = []
    for t in range(values.shape[0]):
        row = []
        for node in range(values.shape[1]):
            if math.isnan(values[t, node]):
                row.append(None)
            else:
                row.append(fmt(values[t, node], places))
        rows.append(row)
    return rows


def parsed(rows):
    values = np.full((len(rows), len(rows[0])), np.nan)
    for t in range(len(rows)):
        for node in range(len(rows[t])):
            if rows[t][node] is not None:
                values[t, node] = float(rows[t][node])
    return values


def truth_series(rng, T):
    return 2000.0 + rng.normal(0.0, 5.0, T)


def honest_matrix(rng, T, N, sd):
    truth = truth_series(rng, T)
    noise = rng.normal(0.0, 1.0, (T, N))
    values = np.zeros((T, N))
    for t in range(T):
        values[t] = truth[t] + sd[t] * noise[t]
    return [values, truth]


def scenario_inputs():
    scenarios = []
    rng = np.random.default_rng(20261204)
    T = 15
    truth = truth_series(rng, T)
    values = np.zeros((T, 20))
    for t in range(T):
        values[t] = truth[t]
    scenarios.append(["s01_all_agree", values, 6, "every oracle reports the same value each round"])

    T = 30
    pair = honest_matrix(np.random.default_rng(1), T, 20, np.full(T, 0.052))
    values = pair[0]
    truth = pair[1]
    scenarios.append(["s02_small_noise", values, 6, "honest noise SD 0.052 (Table 3)"])

    pair = honest_matrix(np.random.default_rng(2), T, 20, np.full(T, 0.052))

    values = pair[0]

    truth = pair[1]
    for t in range(10, T):
        values[t, 19] = truth[t] + 3.0
    scenarios.append(["s03_one_malicious", values, 6, "oracle 19 reports truth + 3.0 from round 10"])

    pair = honest_matrix(np.random.default_rng(3), T, 20, np.full(T, 0.052))

    values = pair[0]

    truth = pair[1]
    for t in range(10, T):
        for node in [17, 18, 19]:
            values[t, node] = truth[t] + 3.0
    scenarios.append(["s04_three_coordinated", values, 6, "oracles 17-19 report identical truth + 3.0 from round 10"])

    T = 40
    pair = honest_matrix(np.random.default_rng(4), T, 20, np.full(T, 0.052))
    values = pair[0]
    truth = pair[1]
    for t in range(20, T):
        values[t, 19] = truth[t] + 3.0
    scenarios.append(["s05_whitewashing", values, 6, "oracle 19 honest for rounds 0-19, then truth + 3.0"])

    sd = np.full(T, 0.052)
    for t in range(15, 25):
        sd[t] = 0.052 * 5.0
    pair = honest_matrix(np.random.default_rng(5), T, 20, sd)
    values = pair[0]
    truth = pair[1]
    scenarios.append(["s06_flash_crash", values, 6, "honest only; noise SD x 5 in rounds 15-24"])

    T = 30
    pair = honest_matrix(np.random.default_rng(7), T, 20, np.full(T, 0.052))
    values = pair[0]
    truth = pair[1]
    for t in range(10, T):
        values[t, 19] = truth[t] + 3.0
    values[0, 0] = np.nan
    for t in [5, 6, 7]:
        values[t, 3] = np.nan
    values[12, 19] = np.nan
    for t in [20, 21, 22]:
        for node in range(10, 15):
            values[t, node] = np.nan
    for node in range(0, 9):
        values[25, node] = np.nan
    scenarios.append(["s07_missing_submissions", values, 6, "oracle 19 attacks from round 10; fixed pattern of missing reports, round 25 at exactly quorum (11 of 20)"])

    T = 20
    values = np.zeros((T, 20))
    for t in range(10):
        values[t] = 2000.0
    for t in range(10, T):
        for node in range(20):
            values[t, node] = 2000.0 + node * 1e-9
    scenarios.append(["s09_zero_and_near_zero_volatility", values, 12, "identical reports in rounds 0-9 (sigma 0); spread of 1e-9 per index in rounds 10-19"])

    T = 15
    pair = honest_matrix(np.random.default_rng(10), T, 32, np.full(T, 0.052))
    values = pair[0]
    truth = pair[1]
    for t in range(5, T):
        for node in [29, 30, 31]:
            values[t, node] = truth[t] + 3.0
    scenarios.append(["s10_max_network_32", values, 6, "N = 32 = MAX_ORACLES; oracles 29-31 attack from round 5"])
    return scenarios


def deviant_matrix(d, T):
    values = np.full((T, 20), 2000.0)
    for t in range(T):
        values[t, 19] = 2000.0 + d
    return values


def python_log(values, params):
    return journal_engine.run_journal(values, params, "aewma", {"keep_weights": True, "audit_exact": False})


def boundary_value(values, base, kind):
    params = run_params(base, values.shape[0], values.shape[1])
    log = python_log(values, params)
    last = values.shape[0] - 1
    if kind == "trust":
        return float(log["trust"][last][19])
    return float(log["weights"][last][0, 19])


def boundary_inputs(base, mode):
    T = 30
    targets = []
    targets.append(["s08a_trust_just_above_tau", "trust", base["tau"] + 1e-7, "deviant oracle 19 ends at S = tau + 1e-7 (not flagged)"])
    targets.append(["s08b_trust_just_below_tau", "trust", base["tau"] - 1e-7, "deviant oracle 19 ends at S = tau - 1e-7 (flagged in the last round only)"])
    targets.append(["s08c_weight_just_below_theta", "weight", base["theta"] - 1e-7, "deviant-honest weights end at theta - 1e-7 (no edge)"])
    targets.append(["s08d_weight_just_above_theta", "weight", base["theta"] + 1e-7, "deviant-honest weights end at theta + 1e-7 (edges)"])
    result = []
    for target in targets:
        low = 0.0
        high = 50.0
        for step in range(200):
            middle = (low + high) / 2.0
            value = boundary_value(deviant_matrix(middle, T), base, target[1])
            if target[1] == "trust":
                if value > target[2]:
                    low = middle
                else:
                    high = middle
            else:
                if value < target[2]:
                    low = middle
                else:
                    high = middle
        d = float(Decimal(repr((low + high) / 2.0)).quantize(Decimal("1e-12")))
        values = deviant_matrix(d, T)
        result.append([target[0] + "", values, 12, target[3] + "; d = " + repr(d), target[1], target[2]])
    return result


def jsonable_log(log, T, n, theta, has_conflict):
    rounds = []
    for t in range(T):
        weights = np.asarray(log["weights"][t])
        if has_conflict:
            conflict = np.asarray(log["conflict"][t])
        else:
            conflict = core.build_conflict_matrix(weights, theta)
        upper = []
        edges = []
        for i in range(n):
            for j in range(i + 1, n):
                upper.append(repr(float(weights[i, j])))
                if conflict[i, j]:
                    edges.append([i, j])
        entry = {}
        entry["sigma"] = repr(float(log["sigma"][t]))
        entry["alpha"] = repr(float(log["alpha"][t]))
        entry["weights_upper"] = upper
        entry["edges"] = edges
        members = []
        for node in log["mis_members"][t]:
            members.append(int(node))
        entry["consensus_set"] = members
        values = []
        for x in np.asarray(log["averages"][t]):
            values.append(repr(float(x)))
        entry["averages"] = values
        values = []
        for x in np.asarray(log["trust"][t]):
            values.append(repr(float(x)))
        entry["trust"] = values
        flagged = []
        for node in range(n):
            if bool(np.asarray(log["flagged"][t])[node]):
                flagged.append(node)
        entry["flagged"] = flagged
        values = []
        for x in np.asarray(log["penalty"][t]):
            values.append(repr(float(x)))
        entry["penalty"] = values
        values = []
        for x in np.asarray(log["stake"][t]):
            values.append(repr(float(x)))
        entry["stake"] = values
        entry["consensus_value"] = repr(float(log["consensus"][t]))
        rounds.append(entry)
    return rounds


def max_difference(first, second):
    worst = 0.0
    for key in ["sigma", "alpha", "consensus"]:
        a = np.asarray(first[key], dtype=float)
        b = np.asarray(second[key], dtype=float)
        worst = max(worst, float(np.max(np.abs(a - b))))
    for key in ["weights", "averages", "trust", "penalty", "stake"]:
        a = np.asarray(first[key], dtype=float)
        b = np.asarray(second[key], dtype=float)
        worst = max(worst, float(np.max(np.abs(a - b))))
    same_sets = True
    for t in range(len(first["mis_members"])):
        if list(first["mis_members"][t]) != list(second["mis_members"][t]):
            same_sets = False
        if not np.array_equal(np.asarray(first["flagged"][t]), np.asarray(second["flagged"][t])):
            same_sets = False
    return [worst, same_sets]


def main():
    os.makedirs(INPUT_DIR, exist_ok=True)
    os.makedirs(REFERENCE_DIR, exist_ok=True)
    lines = []
    for mode in ["raw", "normalized"]:
        base = calibrated(mode)
        lines.append(mode + ": theta " + repr(base["theta"]) + ", sigma_normal " + repr(base["sigma_normal"]) + ", K " + repr(base["K_aewma"]) + ", tau " + repr(base["tau"]) + ", beta_mode " + base["beta_mode"] + ", calibration report hash " + base["calibration"]["report_hash"])
        cases = []
        for item in scenario_inputs():
            cases.append([item[0], item[1], item[2], item[3], None, None])
        for item in boundary_inputs(base, mode):
            cases.append(item)
        for case in cases:
            name = case[0] + "__" + mode
            rows = matrix_strings(case[1], case[2])
            values = parsed(rows)
            T = values.shape[0]
            n = values.shape[1]
            params = run_params(base, T, n)
            complete = bool(np.all(np.isfinite(values)))
            model = reference_model.run_with_missing(values, params)
            if complete:
                log = python_log(values, params)
                reference = jsonable_log(log, T, n, params["theta"], False)
                engine = "frozen dtd.journal_engine.run_journal (keep_weights)"
                difference = max_difference(log, model)
                worst = difference[0]
                same = difference[1]
                check = "extension reference model vs run_journal: max abs difference " + repr(worst) + ", identical sets " + str(same)
            else:
                reference = jsonable_log(model, T, n, params["theta"], True)
                engine = "harness/reference_model.py (frozen dtd.core and dtd.mis functions; C-07 missing-report rule)"
                check = "journal engine rejects missing reports; reference model used"
            fixture = {}
            fixture["name"] = name
            fixture["scenario"] = case[0]
            fixture["beta_mode"] = mode
            fixture["description"] = case[3]
            fixture["N"] = n
            fixture["T"] = T
            fixture["contract_params"] = contract_params(base, mode, n)
            fixture["reports"] = rows
            if case[4] is not None:
                fixture["boundary"] = {"kind": case[4], "target": repr(case[5])}
            with open(os.path.join(INPUT_DIR, name + ".json"), "w") as handle:
                json.dump(fixture, handle, indent=1)
            output = {}
            output["name"] = name
            output["engine"] = engine
            output["rounds"] = reference
            with open(os.path.join(REFERENCE_DIR, name + ".json"), "w") as handle:
                json.dump(output, handle)
            margin = ""
            if case[4] == "trust":
                margin = ", final S of oracle 19 " + reference[T - 1]["trust"][19] + " vs tau " + repr(base["tau"])
            if case[4] == "weight":
                margin = ", final w(0,19) " + reference[T - 1]["weights_upper"][19 - 1] + " vs theta " + repr(base["theta"])
            lines.append(name + ": N " + str(n) + ", T " + str(T) + ", complete " + str(complete) + "; " + check + margin)
    with open(os.path.join(EXTENSION, "results", "python_reference_log.txt"), "w") as handle:
        handle.write("\n".join(lines) + "\n")
    for line in lines:
        print(line)


if __name__ == "__main__":
    main()
