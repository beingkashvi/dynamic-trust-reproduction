import math
import time

import numpy as np

from dtd import core
from dtd.calibration import calibrate
from dtd.config import profile_params
from dtd.metrics import detection_record, node_recovery
from dtd.mis import exact_mis_search
from dtd.simulation import make_volatility_schedule, run_engine, run_simulation
from experiments import common


def literal_base():
    return calibrate(profile_params("paper_literal"))


def unrolled_weight(alphas, differences, initial):
    t = len(alphas)
    total = 0.0
    weights_sum = 0.0
    for k in range(t):
        coefficient = alphas[t - 1 - k]
        for l in range(k):
            coefficient = coefficient * (1.0 - alphas[t - 1 - l])
        total = total + coefficient * differences[t - 1 - k]
        weights_sum = weights_sum + coefficient
    remainder = 1.0
    for l in range(t):
        remainder = remainder * (1.0 - alphas[t - 1 - l])
    result = {}
    result["value"] = total + remainder * initial
    result["weights_sum"] = weights_sum
    result["remainder"] = remainder
    return result


def recursive_weight(alphas, differences, initial):
    weight = initial
    for index in range(len(alphas)):
        weight = (1.0 - alphas[index]) * weight + alphas[index] * differences[index]
    return weight


def eq14_rows(seed):
    rng = np.random.default_rng(seed)
    rows = []
    for t in [1, 2, 5, 20, 100]:
        alphas = rng.uniform(0.05, 0.9, size=t)
        differences = np.abs(rng.normal(0.0, 1.0, size=t))
        initial = float(rng.uniform(0.0, 2.0))
        unrolled = unrolled_weight(alphas, differences, initial)
        recursive = recursive_weight(alphas, differences, initial)
        row = {}
        row["rounds"] = t
        row["initial_weight"] = initial
        row["recursive"] = recursive
        row["unrolled"] = unrolled["value"]
        row["abs_difference"] = abs(recursive - unrolled["value"])
        row["coefficient_sum"] = unrolled["weights_sum"]
        row["initial_remainder_coefficient"] = unrolled["remainder"]
        row["coefficients_plus_remainder"] = unrolled["weights_sum"] + unrolled["remainder"]
        rows.append(row)
    return rows


def stationary_pair_run(seed, T, n, mode):
    rng = np.random.default_rng(seed)
    weights = np.zeros((n, n))
    alpha_d = 0.0
    alpha_sum = 0.0
    d_sum = 0.0
    count = 0
    for t in range(T):
        if mode["kind"] == "mixture":
            if rng.random() < 0.5:
                scale = mode["low"]
            else:
                scale = mode["high"]
        else:
            scale = mode["scale"]
        reports = rng.normal(0.0, scale, size=n)
        sigma = core.compute_volatility(reports)
        if mode["alpha"] == "constant":
            alpha = mode["alpha_value"]
        else:
            alpha = core.compute_alpha(sigma, 0.8, 1.0)
        differences = core.pairwise_differences(reports)
        weights = (1.0 - alpha) * weights + alpha * differences
        if t >= T // 2:
            mean_difference = float(np.mean(differences[np.triu_indices(n, 1)]))
            alpha_d = alpha_d + alpha * mean_difference
            alpha_sum = alpha_sum + alpha
            d_sum = d_sum + mean_difference
            count = count + 1
    result = {}
    result["final_weight"] = float(np.mean(weights[np.triu_indices(n, 1)]))
    result["mu_d"] = d_sum / count
    result["alpha_weighted"] = alpha_d / alpha_sum
    return result


THEOREM1_MODES = [
    {"name": "constant alpha 0.8, noise 1.0", "kind": "fixed", "scale": 1.0, "alpha": "constant", "alpha_value": 0.8},
    {"name": "adaptive alpha, calm synthetic noise 0.02", "kind": "fixed", "scale": 0.02, "alpha": "adaptive"},
    {"name": "adaptive alpha, noise 1.0", "kind": "fixed", "scale": 1.0, "alpha": "adaptive"},
    {"name": "adaptive alpha, stationary mixture of noise 0.5 / 3.0", "kind": "mixture", "low": 0.5, "high": 3.0, "alpha": "adaptive"},
]


def theorem1_rows(seeds, T, n):
    rows = []
    for mode in THEOREM1_MODES:
        finals = []
        mus = []
        weighted = []
        for seed in range(seeds):
            run = stationary_pair_run(seed, T, n, mode)
            finals.append(run["final_weight"])
            mus.append(run["mu_d"])
            weighted.append(run["alpha_weighted"])
        final_mean = float(np.mean(finals))
        mu = float(np.mean(mus))
        half = 1.96 * float(np.std(finals, ddof=1)) / math.sqrt(len(finals))
        row = {}
        row["setting"] = mode["name"]
        row["seeds"] = seeds
        row["rounds"] = T
        row["mean_final_weight"] = final_mean
        row["ci_low"] = final_mean - half
        row["ci_high"] = final_mean + half
        row["mu_d"] = mu
        row["alpha_weighted_mean_d"] = float(np.mean(weighted))
        row["relative_gap_to_mu_d_pct"] = 100.0 * (final_mean - mu) / mu
        row["mu_d_inside_ci"] = row["ci_low"] <= mu <= row["ci_high"]
        rows.append(row)
    return rows


def constructed_reports(rng, T, n, deviator, deviation):
    reports = np.zeros((T, n))
    for t in range(T):
        truth = rng.normal(2000.0, 5.0)
        reports[t] = truth + rng.normal(0.0, 0.02, size=n)
    reports[T - 1, deviator] = reports[T - 1, deviator] + deviation
    return reports


def eq3_rows(base, seeds):
    rows = []
    deviator = 5
    for history in [10, 25, 50, 100, 200, 400]:
        for method_name in ["aewma", "static_raw", "static_mean"]:
            changes = []
            for seed in range(seeds):
                rng = np.random.default_rng(seed)
                params = dict(base)
                params["T"] = history + 1
                params["N"] = 20
                if method_name == "static_raw":
                    params["static_mode"] = "raw"
                    method = "static"
                elif method_name == "static_mean":
                    params["static_mode"] = "mean"
                    method = "static"
                else:
                    method = "aewma"
                reports = constructed_reports(rng, history + 1, 20, deviator, 3.0)
                result = run_engine(reports, np.ones(reports.shape, dtype=bool), params, method)
                before = -params["K"] * math.log(max(result["trust"][history - 1, deviator], 1e-300))
                after = -params["K"] * math.log(max(result["trust"][history, deviator], 1e-300))
                changes.append((after - before) / params["K"])
            row = {}
            row["history_rounds"] = history
            row["method"] = method_name
            row["seeds"] = seeds
            row["log_trust_drop_mean"] = float(np.mean(changes))
            row["relative_trust_change_mean"] = float(1.0 - math.exp(-float(np.mean(changes))))
            rows.append(row)
    return rows


def ttd_for(result, node, start, end):
    record = detection_record(result["flagged"], node, start, end)
    return record


def eq4_rows(base, seeds):
    rows = []
    for history in [20, 50, 100, 200, 400]:
        for method_name in ["static_raw", "static_mean", "aewma"]:
            params = dict(base)
            params["T_switch"] = history
            params["T"] = history + 150
            if method_name == "aewma":
                method = "aewma"
            else:
                method = "static"
                params["static_mode"] = method_name.replace("static_", "")
            violations = 0
            already = 0
            detected = 0
            delays = []
            bounds = []
            attackers = 0
            for seed in range(seeds):
                result = run_simulation(params, method, seed, {}, True)
                honest = result["honest"]
                epsilon_bar = honest_disagreement(result["reports"], honest, 0, history - 1)
                for node in result["attackers"]:
                    attackers = attackers + 1
                    w_adv = 0.0
                    for t in range(history):
                        total = 0.0
                        for other in honest:
                            total = total + abs(result["reports"][t, node] - result["reports"][t, other])
                        w_adv = w_adv + total / len(honest)
                    bound = math.ceil(w_adv / (params["delta"] - epsilon_bar))
                    bounds.append(bound)
                    if result["flagged"][history - 1, node]:
                        already = already + 1
                    record = ttd_for(result, node, history, params["T"] - 1)
                    if record["detected"]:
                        detected = detected + 1
                        delays.append(record["delay"])
                        if record["delay"] < bound:
                            violations = violations + 1
            row = {}
            row["history_rounds"] = history
            row["method"] = method_name
            row["attackers"] = attackers
            row["eq4_bound_mean"] = float(np.mean(bounds))
            row["detected"] = detected
            row["delay_mean"] = mean_or_none(delays)
            row["flagged_before_switch"] = already
            row["delay_below_bound"] = violations
            rows.append(row)
    return rows


def mean_or_none(values):
    if len(values) == 0:
        return None
    return float(np.mean(values))


def honest_disagreement(reports, honest, start, end):
    total = 0.0
    count = 0
    for t in range(start, end + 1):
        for a in range(len(honest)):
            for b in range(a + 1, len(honest)):
                total = total + abs(reports[t, honest[a]] - reports[t, honest[b]])
                count = count + 1
    return total / count


def attack_bound_rows(base, seeds, deltas):
    rows = []
    for delta in deltas:
        params = dict(base)
        params["delta"] = delta
        start = params["T_switch"]
        end = params["T"] - 1
        for seed in range(seeds):
            result = run_simulation(params, "aewma", seed, {}, True)
            epsilon_bar = honest_disagreement(result["reports"], result["honest"], start - 10, start - 1)
            alpha_min = float(np.min(result["alpha"][start:end + 1]))
            alpha_switch = float(result["alpha"][start])
            for node in result["attackers"]:
                record = detection_record(result["flagged"], node, start, end)
                trust_pre = float(result["trust"][start - 1, node])
                w_pre = -params["K"] * math.log(trust_pre)
                row = {}
                row["delta"] = delta
                row["seed"] = seed
                row["attacker"] = node
                row["trust_pre"] = trust_pre
                row["w_pre"] = w_pre
                row["epsilon_bar"] = epsilon_bar
                row["alpha_min"] = alpha_min
                row["alpha_switch"] = alpha_switch
                row["detected"] = record["detected"]
                row["delay"] = record["delay"]
                row["censored_at"] = record["censor_time"]
                row["trust_end"] = float(result["trust"][end, node])
                numerator = -math.log(params["tau"]) - w_pre / params["K"]
                step = (delta - epsilon_bar) * alpha_min / params["K"]
                if numerator <= 0:
                    row["theorem2_bound"] = 0
                    row["theorem2_domain"] = "already below tau"
                elif step <= 0:
                    row["theorem2_bound"] = None
                    row["theorem2_domain"] = "delta <= mean honest disagreement"
                else:
                    row["theorem2_bound"] = math.ceil(numerator / step)
                    row["theorem2_domain"] = "valid"
                row["theorem2_violated"] = violated(record, row["theorem2_bound"])
                if trust_pre <= params["tau"]:
                    row["property1_bound"] = None
                    row["property1_domain"] = "S_t0 <= tau"
                else:
                    row["property1_bound"] = math.log(params["tau"] / trust_pre) / math.log(1.0 - alpha_switch)
                    row["property1_domain"] = "valid"
                row["property1_violated_eps0"] = violated(record, row["property1_bound"])
                if row["property1_bound"] is None:
                    row["property1_violated_eps1"] = None
                else:
                    row["property1_violated_eps1"] = violated(record, row["property1_bound"] + 1.0)
                row["floor_K_ln_1_over_tau"] = params["K"] * math.log(1.0 / params["tau"])
                rows.append(row)
    return rows


def violated(record, bound):
    if bound is None:
        return None
    if not record["detected"]:
        return True
    return record["delay"] > bound


def theorem3_rows(e2_rows_by_profile, sigma_calm, beta):
    rows = []
    for profile in e2_rows_by_profile:
        e2_rows = e2_rows_by_profile[profile]
        for gamma in [1, 2, 3, 4, 5]:
            for metric in ["fpr_d12a", "fpr_d12b", "fpr_d12c"]:
                aewma = column_stats(e2_rows, "aewma", gamma, metric)
                for static in ["static_raw", "static_mean"]:
                    static_stats = column_stats(e2_rows, static, gamma, metric)
                    for sigma_reading in [["raw", sigma_calm], ["normalized", 1.0]]:
                        factor = 1.0 / (1.0 + beta * gamma * sigma_reading[1])
                        bound = static_stats["mean"] * factor
                        row = {}
                        row["profile"] = profile
                        row["gamma"] = gamma
                        row["metric"] = metric
                        row["static"] = static
                        row["sigma_normal_reading"] = sigma_reading[0]
                        row["suppression_factor"] = factor
                        row["aewma_mean"] = aewma["mean"]
                        row["aewma_ci_low"] = aewma["ci_low"]
                        row["static_mean"] = static_stats["mean"]
                        row["static_ci_high"] = static_stats["ci_high"]
                        row["bound"] = bound
                        if aewma["mean"] <= bound + 1e-12:
                            row["verdict"] = "holds"
                        elif aewma["ci_low"] > static_stats["ci_high"] * factor + 1e-12:
                            row["verdict"] = "violated"
                        else:
                            row["verdict"] = "inconclusive"
                        rows.append(row)
    return rows


def column_stats(rows, method, gamma, metric):
    values = []
    for row in rows:
        if row["method"] == method and str(row["gamma"]) == str(gamma) and row[metric] != "":
            values.append(float(row[metric]))
    mean = float(np.mean(values))
    half = 1.96 * float(np.std(values, ddof=1)) / math.sqrt(len(values))
    return {"mean": mean, "ci_low": mean - half, "ci_high": mean + half, "n": len(values)}


def property2_rows(e2_rows_by_profile, sigma_calm, beta):
    rows = []
    for profile in e2_rows_by_profile:
        e2_rows = e2_rows_by_profile[profile]
        for method in ["aewma", "static_raw", "static_mean"]:
            for metric in ["fpr_d12a", "fpr_d12c"]:
                needed = 0.0
                values = {}
                for gamma in [1, 2, 3, 4, 5]:
                    stats = column_stats(e2_rows, method, gamma, metric)
                    values[gamma] = stats["mean"]
                    needed = max(needed, stats["mean"] * (1.0 + beta * gamma * sigma_calm))
                first = by_seed(e2_rows, method, 1, metric)
                last = by_seed(e2_rows, method, 5, metric)
                differences = []
                for seed in first:
                    if seed in last:
                        differences.append(last[seed] - first[seed])
                mean = float(np.mean(differences))
                half = 1.96 * float(np.std(differences, ddof=1)) / math.sqrt(len(differences))
                row = {}
                row["profile"] = profile
                row["method"] = method
                row["metric"] = metric
                for gamma in [1, 2, 3, 4, 5]:
                    row["fpr_gamma_" + str(gamma)] = values[gamma]
                row["smallest_c_that_satisfies_eq7"] = needed
                row["paired_change_5_minus_1"] = mean
                row["change_ci_low"] = mean - half
                row["change_ci_high"] = mean + half
                if mean - half > 0:
                    row["trend"] = "FPR rises with gamma"
                elif mean + half < 0:
                    row["trend"] = "FPR falls with gamma"
                else:
                    row["trend"] = "no clear change"
                rows.append(row)
    return rows


def by_seed(rows, method, gamma, metric):
    values = {}
    for row in rows:
        if row["method"] == method and str(row["gamma"]) == str(gamma) and row[metric] != "":
            values[row["seed"]] = float(row[metric])
    return values


def recovery_rows(base, profile_name, seeds, crash_gamma, epsilon, bound):
    rows = []
    params = dict(base)
    params["n_attackers"] = 0
    params["T"] = 120
    crash_start = 75
    crash_end = 85
    schedule = make_volatility_schedule(params["T"], crash_start, crash_end, crash_gamma)
    for seed in range(seeds):
        for control in [False, True]:
            if control:
                result = run_simulation(params, "aewma", seed, {}, False)
            else:
                result = run_simulation(params, "aewma", seed, schedule, False)
            alpha_post = float(np.mean(result["alpha"][crash_end + 1:crash_end + 6]))
            for node in result["honest"]:
                record = node_recovery(result["trust"], node, crash_start, crash_end, epsilon, 1)
                pre = float(result["trust"][crash_start - 1, node])
                peak = float(result["trust"][crash_end, node])
                excess = -params["K"] * math.log(max(peak, 1e-300)) + params["K"] * math.log(pre)
                row = {}
                row["profile"] = profile_name
                row["seed"] = seed
                row["node"] = node
                row["control_no_crash"] = control
                row["trust_pre"] = pre
                row["trust_at_crash_end"] = peak
                row["excess_weight_at_end"] = excess
                row["alpha_post_mean"] = alpha_post
                row["recovered"] = record["recovered"]
                row["recovery_rounds"] = record["rounds"]
                row["theorem4_bound"] = bound
                row["within_bound"] = record["recovered"] and record["rounds"] <= bound
                ratio = epsilon * params["K"] / (pre * max(excess, 1e-12))
                if ratio >= 1.0:
                    row["corrected_prediction"] = 0
                else:
                    row["corrected_prediction"] = math.ceil(math.log(ratio) / math.log(1.0 - alpha_post))
                rows.append(row)
    return rows


def halflife_rows():
    rows = []
    for alpha in [0.8, 0.5, 0.2, 0.1]:
        formula = -math.log(2.0) / math.log(1.0 - alpha)
        weight = 1.0
        previous = 1.0
        k = 0
        while weight > 0.5:
            previous = weight
            weight = weight * (1.0 - alpha)
            k = k + 1
        crossing = (k - 1) + math.log(0.5 / previous) / math.log(weight / previous)
        row = {}
        row["alpha"] = alpha
        row["formula_half_life"] = formula
        row["numeric_half_life"] = crossing
        row["abs_difference"] = abs(formula - crossing)
        rows.append(row)
    return rows


def alpha_claim_rows(sigma_calm_raw):
    rows = []
    row = {}
    row["claim"] = "alpha drops below 0.1 only when volatility exceeds 7 sigma_normal (p. 19)"
    row["raw_sigma_threshold"] = 7.0
    row["raw_threshold_in_sigma_normal_units"] = 7.0 / sigma_calm_raw
    row["normalized_threshold_in_sigma_normal_units"] = 7.0
    rows.append(row)
    second = {}
    second["claim"] = "at 5x volatility alpha is about 0.8 / (1 + 5 sigma_base), much less than alpha_base (p. 16)"
    second["raw_sigma_threshold"] = 0.8 / (1.0 + 5.0 * sigma_calm_raw)
    second["raw_threshold_in_sigma_normal_units"] = None
    second["normalized_threshold_in_sigma_normal_units"] = 0.8 / (1.0 + 5.0)
    rows.append(second)
    return rows


def complexity_rows(base, sizes, rounds):
    rows = []
    rng = np.random.default_rng(0)
    for n in sizes:
        weights = np.zeros((n, n))
        sums = np.zeros((n, n))
        counts = np.zeros((n, n))
        update_seconds = 0.0
        mis_seconds = 0.0
        for t in range(rounds):
            reports = 2000.0 + rng.normal(0.0, 0.02, size=n)
            clock = time.perf_counter()
            weights = core.update_aewma_weights(weights, reports, 0.78)
            update_seconds = update_seconds + time.perf_counter() - clock
            sums = core.update_static_sums(sums, reports)
            counts = counts + 1.0
            conflict = core.build_conflict_matrix(weights, base["theta"])
            clock = time.perf_counter()
            exact_mis_search(conflict, 2000000)
            mis_seconds = mis_seconds + time.perf_counter() - clock
        row = {}
        row["N"] = n
        row["edges"] = n * (n - 1) // 2
        row["aewma_update_us_per_round"] = 1e6 * update_seconds / rounds
        row["exact_mis_us_per_round_calm"] = 1e6 * mis_seconds / rounds
        row["aewma_state_bytes"] = weights.nbytes
        row["static_running_sum_state_bytes"] = sums.nbytes + counts.nbytes
        row["state_bytes_per_edge_aewma"] = weights.nbytes / (n * n)
        row["state_independent_of_rounds"] = True
        rows.append(row)
    return rows


def eq5_rows(base, seeds):
    rows = []
    for mode in ["variance", "std"]:
        params = dict(base)
        params["gamma_mode"] = mode
        for gamma in [1, 5, 50]:
            ratios = []
            for seed in range(seeds):
                calm = run_simulation(params, "aewma", seed, {}, False)
                loud = run_simulation(params, "aewma", seed, make_volatility_schedule(params["T"], 0, params["T"] - 1, gamma), False)
                calm_var = float(np.mean(np.var(calm["reports"] - calm["ground_truth"][:, None], axis=1)))
                loud_var = float(np.mean(np.var(loud["reports"] - loud["ground_truth"][:, None], axis=1)))
                ratios.append(loud_var / calm_var)
            row = {}
            row["gamma_mode"] = mode
            row["gamma"] = gamma
            row["variance_ratio"] = float(np.mean(ratios))
            row["std_ratio"] = math.sqrt(float(np.mean(ratios)))
            rows.append(row)
    return rows


def common_rows(path):
    return common.read_rows(path)
