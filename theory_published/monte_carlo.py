import csv
import math
import os

import numpy as np

from theory_published import claims, model

N = 20
SEED = 20261106


def alpha_array(sigma, beta):
    return claims.ALPHA_BASE / (1.0 + beta * sigma)


def pair_bias(n, beta, sigma_noise, samples, seed):
    rng = np.random.default_rng([seed, n])
    product = 0.0
    alpha_total = 0.0
    disagreement_total = 0.0
    done = 0
    while done < samples:
        size = min(200000, samples - done)
        reports = rng.normal(0.0, sigma_noise, size=(size, n))
        sigma = reports.std(axis=1)
        alpha = alpha_array(sigma, beta)
        d = np.abs(reports[:, 0] - reports[:, 1])
        product = product + float(np.sum(alpha * d))
        alpha_total = alpha_total + float(np.sum(alpha))
        disagreement_total = disagreement_total + float(np.sum(d))
        done = done + size
    limit = product / alpha_total
    mu = disagreement_total / samples
    return {"n": n, "beta": beta, "limit": limit, "mu": mu, "relative_bias_pct": 100.0 * (limit - mu) / mu}


def quadrature_n2(beta, sigma_noise, steps):
    scale = sigma_noise * math.sqrt(2.0)
    upper = 12.0 * scale
    width = upper / steps
    numerator = 0.0
    denominator = 0.0
    mean = 0.0
    for index in range(steps):
        d = (index + 0.5) * width
        density = 2.0 / (scale * math.sqrt(2.0 * math.pi)) * math.exp(-d * d / (2.0 * scale * scale))
        alpha = claims.ALPHA_BASE / (1.0 + beta * d / 2.0)
        numerator = numerator + alpha * d * density * width
        denominator = denominator + alpha * density * width
        mean = mean + d * density * width
    return {"beta": beta, "limit": numerator / denominator, "mu": mean, "relative_bias_pct": 100.0 * (numerator / denominator - mean) / mean}


def one_run(rng, rounds, multipliers, beta, K, theta, method):
    n = N
    weights = np.zeros((n, n))
    averages = np.zeros((rounds, n))
    flagged = np.zeros((rounds, n), dtype=bool)
    for t in range(rounds):
        reports = rng.normal(0.0, claims.SIGMA_NOISE * multipliers[t], size=n)
        difference = np.abs(np.subtract.outer(reports, reports))
        if method == "aewma":
            alpha = claims.ALPHA_BASE / (1.0 + beta * float(reports.std()))
            weights = (1.0 - alpha) * weights + alpha * difference
        else:
            weights = weights + difference
        graph = (weights >= theta)
        np.fill_diagonal(graph, False)
        consensus = model.greedy_min_degree(graph.tolist())
        average = weights[:, consensus].sum(axis=1) / len(consensus)
        averages[t] = average
        flagged[t] = np.exp(-average / K) < claims.TAU
    return {"averages": averages, "flagged": flagged}


def control(beta, label, runs, seed):
    K = claims.K_AEWMA
    theta = 3.0 * claims.MU_D
    rows = []
    gaps = [1, 4, 5, 10, 20]
    multipliers = np.ones(140)
    counts = {}
    totals = {}
    for gap in gaps:
        counts[gap] = 0
        totals[gap] = 0
    for run in range(runs):
        rng = np.random.default_rng([seed, run])
        result = one_run(rng, 140, multipliers, beta, K, theta, "aewma")
        scores = np.exp(-result["averages"] / K)
        for gap in gaps:
            for start in [60, 80, 100, 120 - gap + 0]:
                near = np.abs(scores[start + gap] - scores[start]) < 0.01
                counts[gap] = counts[gap] + int(near.sum())
                totals[gap] = totals[gap] + N
    for gap in gaps:
        rows.append({"beta": label, "rounds_later": gap, "within_0.01_pct": 100.0 * counts[gap] / totals[gap], "node_checks": totals[gap]})
    return rows


def recovery(beta, label, reading, multiplier, runs, seed):
    K = claims.K_AEWMA
    theta = 3.0 * claims.MU_D
    event_start = 75
    event_end = 85
    rounds = 140
    multipliers = np.ones(rounds)
    multipliers[event_start:event_end + 1] = multiplier
    per_run = []
    all_scores = []
    consensus_sizes = []
    for run in range(runs):
        rng = np.random.default_rng([seed, run])
        result = one_run(rng, rounds, multipliers, beta, K, theta, "aewma")
        scores = np.exp(-result["averages"] / K)
        mean_score = scores.mean(axis=1)
        all_scores.append(mean_score)
        pre = mean_score[event_start - 1]
        found = None
        for k in range(0, rounds - event_end):
            if abs(mean_score[event_end + k] - pre) < 0.01:
                found = k
                break
        per_run.append(found)
    stacked = np.array(all_scores)
    mean_trajectory = stacked.mean(axis=0)
    pre_mean = mean_trajectory[event_start - 1]
    trajectory_rounds = None
    for k in range(0, rounds - event_end):
        if abs(mean_trajectory[event_end + k] - pre_mean) < 0.01:
            trajectory_rounds = k
            break
    pre_window = mean_trajectory[50:75].mean()
    stay = None
    for k in range(0, rounds - event_end):
        later = mean_trajectory[event_end + k:]
        if np.all(np.abs(later - pre_window) < 0.01):
            stay = k
            break
    E0 = -K * math.log(float(mean_trajectory[event_end])) + K * math.log(float(pre_window))
    sigma_normal = claims.SIGMA_NOISE
    alpha_applied = claims.ALPHA_BASE / (1.0 + beta * sigma_normal)
    bound_base = None
    bound_applied = None
    if E0 > 0:
        bound_base = max(0, model.eq18_bound(K, 0.01, float(pre_window), E0, claims.ALPHA_BASE))
        bound_applied = max(0, model.eq18_bound(K, 0.01, float(pre_window), E0, alpha_applied))
    found_values = []
    never = 0
    for value in per_run:
        if value is None:
            never = never + 1
        else:
            found_values.append(value)
    return {"beta": label, "reading": reading, "runs": runs, "pre_trust": float(pre_window), "trust_at_end": float(mean_trajectory[event_end]), "E0_equivalent": E0, "alpha_applied": alpha_applied, "eq18_alpha_base": bound_base, "eq18_alpha_applied": bound_applied, "mean_trajectory_first_within": trajectory_rounds, "mean_trajectory_stays_within": stay, "per_run_first_within_mean": float(np.mean(found_values)), "per_run_first_within_sd": float(np.std(found_values, ddof=1)), "per_run_never": never}


def fpr_by_gamma(beta, label, method, K, gammas, runs, seed):
    theta = 3.0 * claims.MU_D
    rows = []
    rounds = 140
    for gamma in gammas:
        multipliers = np.ones(rounds)
        multipliers[100:140] = gamma
        fractions = []
        for run in range(runs):
            rng = np.random.default_rng([seed, run])
            result = one_run(rng, rounds, multipliers, beta, K, theta, method)
            ever = result["flagged"][100:140].any(axis=0)
            fractions.append(float(ever.mean()))
        rows.append({"method": label, "gamma": gamma, "runs": runs, "fpr_pct": 100.0 * float(np.mean(fractions)), "sd_pct": 100.0 * float(np.std(fractions, ddof=1))})
    return rows


def write_rows(path, rows):
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def run_all(out, runs_control, runs_recovery, runs_fpr, samples):
    print("MONTE CARLO OBSERVATIONS, seed " + str(SEED) + ". These are observations under stated settings, not proofs.")
    beta_normalized = 1.0 / claims.SIGMA_NOISE
    betas = [["raw beta=1", 1.0], ["normalized beta*=1", beta_normalized]]
    print("")
    print("== T1: stationary E[w] against mu for one honest pair; alpha_t and d_t share round t's reports ==")
    bias = []
    for entry in betas:
        exact = quadrature_n2(entry[1], claims.SIGMA_NOISE, 200000)
        print("  N=2 quadrature, " + entry[0] + ": limit " + format(exact["limit"], ".6f") + " mu " + format(exact["mu"], ".6f") + " bias % " + format(exact["relative_bias_pct"], ".3f"))
        bias.append({"method": "quadrature", "n": 2, "beta": entry[0], "limit": exact["limit"], "mu": exact["mu"], "relative_bias_pct": exact["relative_bias_pct"]})
        for n in [5, 20, 100]:
            row = pair_bias(n, entry[1], claims.SIGMA_NOISE, samples, SEED)
            print("  N=" + str(n) + " Monte Carlo, " + entry[0] + ": limit " + format(row["limit"], ".6f") + " mu " + format(row["mu"], ".6f") + " bias % " + format(row["relative_bias_pct"], ".3f"))
            bias.append({"method": "monte_carlo", "n": n, "beta": entry[0], "limit": row["limit"], "mu": row["mu"], "relative_bias_pct": row["relative_bias_pct"]})
    write_rows(os.path.join(out, "mc_t1_pair_bias.csv"), bias)
    print("")
    print("== P3 no-crash control: |S_i at t+k - S_i at t| < 0.01, honest nodes, N=20 ==")
    rows = []
    for entry in betas:
        for row in control(entry[1], entry[0], runs_control, SEED + 1):
            print("  " + entry[0] + " k=" + str(row["rounds_later"]) + " within 0.01 in " + format(row["within_0.01_pct"], ".1f") + "% of " + str(row["node_checks"]) + " node checks")
            rows.append(row)
    write_rows(os.path.join(out, "mc_p3_no_crash_control.csv"), rows)
    print("")
    print("== T4 flash crash, rounds 75-85, N=20, no attackers ==")
    rows = []
    for entry in betas:
        for reading in [["variance x 50 (SD x 7.07)", math.sqrt(50.0)], ["SD x 50", 50.0]]:
            row = recovery(entry[1], entry[0], reading[0], reading[1], runs_recovery, SEED + 2)
            print("  " + entry[0] + ", " + reading[0] + ": " + str(row))
            rows.append(row)
    write_rows(os.path.join(out, "mc_t4_recovery.csv"), rows)
    print("")
    print("== P2 and T3: FPR against gamma, Gaussian honest reports, no attackers, N=20, rounds 100-139, SD reading, theta=3*mu_d ==")
    gammas = [1.0, 5.0, 10.0, 20.0, 50.0, 100.0, 1000.0, 10000.0]
    rows = []
    rows = rows + fpr_by_gamma(1.0, "AEWMA raw beta=1", "aewma", claims.K_AEWMA, gammas, runs_fpr, SEED + 3)
    rows = rows + fpr_by_gamma(beta_normalized, "AEWMA normalized beta*=1", "aewma", claims.K_AEWMA, gammas, runs_fpr, SEED + 3)
    rows = rows + fpr_by_gamma(0.0, "Static", "static", claims.K_STATIC, gammas, runs_fpr, SEED + 3)
    for row in rows:
        print("  " + row["method"] + " gamma " + str(row["gamma"]) + " FPR % " + format(row["fpr_pct"], ".2f") + " SD " + format(row["sd_pct"], ".2f") + " runs " + str(row["runs"]))
    write_rows(os.path.join(out, "mc_p2_t3_fpr_by_gamma.csv"), rows)
