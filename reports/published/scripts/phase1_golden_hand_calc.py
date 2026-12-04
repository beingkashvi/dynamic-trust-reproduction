import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TARGET = os.path.join(ROOT, "tests", "published", "golden")
ALPHA_BASE = 0.8
TAU = 0.4
THETA = 0.25
K_AEWMA = 0.5
K_STATIC = 2.0


def record(sigma, sigma_normal, beta, alpha, theta, edges, order, averages, K, rate, stake_before, consensus, weights):
    members = []
    for node in order:
        members.append(node)
    members.sort()
    trust = []
    flagged = []
    penalty = []
    stake = []
    for node in range(len(averages)):
        score = math.exp(-averages[node] / K)
        trust.append(score)
        if score < TAU:
            flagged.append(True)
            amount = stake_before[node] * (1.0 - math.exp(-rate * averages[node]))
        else:
            flagged.append(False)
            amount = 0.0
        penalty.append(amount)
        stake.append(stake_before[node] - amount)
    result = {}
    result["sigma"] = sigma
    result["sigma_normal"] = sigma_normal
    result["beta_effective"] = beta
    result["beta_star"] = beta * sigma_normal
    result["alpha"] = alpha
    result["theta"] = theta
    result["edges"] = edges
    result["mis_order"] = order
    result["mis_members"] = members
    result["averages"] = averages
    result["trust"] = trust
    result["flagged"] = flagged
    result["penalty"] = penalty
    result["stake"] = stake
    result["consensus"] = consensus
    result["weights_upper"] = weights
    return result


def trace_a(beta_mode):
    sigma_normal = 0.2
    if beta_mode == "raw":
        beta = 1.0
    else:
        beta = 1.0 / sigma_normal
    sigma0 = 0.4
    alpha0 = ALPHA_BASE / (1.0 + beta * sigma0)
    w0 = {}
    for i in range(4):
        w0[str(i) + "-4"] = alpha0
    edges0 = 4
    order0 = [0, 1, 2, 3]
    averages0 = [0.0, 0.0, 0.0, 0.0, alpha0]
    first = record(sigma0, sigma_normal, beta, alpha0, THETA, edges0, order0, averages0, K_AEWMA, 1.0 / K_AEWMA, [1.0, 1.0, 1.0, 1.0, 1.0], 0.0, w0)
    alpha1 = ALPHA_BASE
    w1_value = (1.0 - alpha1) * alpha0
    w1 = {}
    for i in range(4):
        w1[str(i) + "-4"] = w1_value
    order1 = [0, 1, 2, 3, 4]
    averages1 = [w1_value / 5.0, w1_value / 5.0, w1_value / 5.0, w1_value / 5.0, 4.0 * w1_value / 5.0]
    second = record(0.0, sigma_normal, beta, alpha1, THETA, 0, order1, averages1, K_AEWMA, 1.0 / K_AEWMA, first["stake"], 0.1, w1)
    derivation = [
        "round 0: x = [0, 0, 0, 0, 1]; mean 0.2; sigma = sqrt((4 x 0.04 + 0.64) / 5) = 0.4",
        "alpha_0 = 0.8 / (1 + beta x 0.4); beta = 1 (raw) gives 4/7, beta = 1/0.2 = 5 (normalized) gives 0.8/3",
        "w_i4 = alpha_0 x 1 for i < 4, all other pairs 0; both alpha_0 values are >= theta = 0.25, so edges (i, 4), i = 0..3",
        "greedy: degrees 1,1,1,1,4; take node 0 (lowest of the minimum), drop 0 and 4; nodes 1, 2, 3 isolated, taken in index order: order [0, 1, 2, 3]",
        "Eq. 1 literal, |C| = 4: members average 0; node 4 average = 4 alpha_0 / 4 = alpha_0; S_4 = exp(-alpha_0 / 0.5)",
        "raw: S_4 = exp(-8/7) = 0.3189 < 0.4, flagged, penalty = 1 - exp(-2 x 4/7), stake exp(-8/7); normalized: S_4 = exp(-1.6/3) = 0.5866, not flagged",
        "round 1: x all 0.1, sigma = 0, alpha = 0.8; w_i4 = 0.2 alpha_0 < 0.25, no edges, C = all 5 in order 0..4",
        "averages: members i < 4: (1/5) w_i4; node 4: (4/5) w_i4; consensus median of five 0.1 = 0.1",
    ]
    trace = {}
    trace["name"] = "A_" + beta_mode
    trace["profile"] = "journal_" + beta_mode + "_beta__variance_gamma"
    trace["method"] = "aewma"
    trace["overrides"] = {"N": 5, "T": 2, "first_malicious_round": 2, "attacker_state": "none", "K_aewma": K_AEWMA, "K_static": K_STATIC, "sigma_normal": sigma_normal, "mu_d": THETA / 3.0, "theta": THETA, "calibration": {"source": "golden trace, values set by hand"}}
    trace["reports"] = [[0.0, 0.0, 0.0, 0.0, 1.0], [0.1, 0.1, 0.1, 0.1, 0.1]]
    trace["rounds"] = [first, second]
    trace["derivation"] = derivation
    return trace


def pair_weights_b(scale):
    differences = {"0-1": 0.1, "0-2": 1.0, "0-3": 1.1, "1-2": 0.9, "1-3": 1.0, "2-3": 0.1}
    weights = {}
    for key in differences:
        weights[key] = scale * differences[key]
    return weights


def trace_b(beta_mode):
    if beta_mode == "raw":
        sigma_normal = 0.25
        beta = 1.0
    else:
        sigma_normal = 0.25
        beta = 1.0 / sigma_normal
    sigma = math.sqrt(0.2525)
    alpha = ALPHA_BASE / (1.0 + beta * sigma)
    if beta_mode == "raw":
        order0 = [0, 1]
        edges0 = 4
    else:
        order0 = [1, 0]
        edges0 = 3
    averages0 = [0.05 * alpha, 0.05 * alpha, 0.95 * alpha, 1.05 * alpha]
    first = record(sigma, sigma_normal, beta, alpha, THETA, edges0, order0, averages0, K_AEWMA, 1.0 / K_AEWMA, [1.0, 1.0, 1.0, 1.0], 0.05, pair_weights_b(alpha))
    a1 = alpha * (2.0 - alpha)
    averages1 = [0.05 * a1, 0.05 * a1, 0.95 * a1, 1.05 * a1]
    second = record(sigma, sigma_normal, beta, alpha, THETA, 4, [0, 1], averages1, K_AEWMA, 1.0 / K_AEWMA, first["stake"], 0.05, pair_weights_b(a1))
    derivation = [
        "both rounds: x = [0.0, 0.1, 1.0, 1.1]; mean 0.55; squared deviations 0.3025, 0.2025, 0.2025, 0.3025; sigma = sqrt(0.2525) = 0.502494",
        "pair differences d: (0,1) 0.1, (0,2) 1.0, (0,3) 1.1, (1,2) 0.9, (1,3) 1.0, (2,3) 0.1",
        "alpha = 0.8 / (1 + beta sigma): raw beta 1 gives 0.532448; normalized beta 1/0.25 = 4 gives 0.265784",
        "round 0 weights = alpha d. raw: every cross pair >= 0.479 >= 0.25 and within pairs 0.053 < 0.25, so K(2,2); all degrees 2; take 0, drop 0, 2, 3; take 1: order [0, 1]",
        "round 0 normalized: (1,2) = 0.9 x 0.265784 = 0.239 < 0.25, so edges (0,2), (0,3), (1,3); degrees 2, 1, 1, 2; take 1 (lowest of 1, 2), drop 1 and 3; then 0 (edge 0-2, both degree 1), drop 0 and 2: order [1, 0]",
        "C = {0, 1} in every case; Eq. 1 literal, |C| = 2: averages 0.05 w-scale, 0.05, 0.95, 1.05 times the weight scale; consensus = (0.0 + 0.1) / 2 = 0.05",
        "S = exp(-average / 0.5); with lambda = 1/K the new stake is stake x S when flagged",
        "round 1: same reports and alpha; weight = (1 - alpha) alpha d + alpha d = alpha (2 - alpha) d; all cross pairs above 0.25 in both modes, K(2,2), order [0, 1]",
        "raw: round 0 flags nodes 2 (S 0.3636) and 3 (S 0.3269); round 1 flags both again (S 0.2266, 0.1938), stake multiplies by S each time",
        "normalized: round 0 no flags (S 0.6035, 0.5723); round 1 flags node 3 only (S 0.3799); node 2 S 0.4166 stays above tau",
    ]
    trace = {}
    trace["name"] = "B_" + beta_mode
    trace["profile"] = "journal_" + beta_mode + "_beta__variance_gamma"
    trace["method"] = "aewma"
    trace["overrides"] = {"N": 4, "T": 2, "first_malicious_round": 2, "attacker_state": "none", "K_aewma": K_AEWMA, "K_static": K_STATIC, "sigma_normal": sigma_normal, "mu_d": THETA / 3.0, "theta": THETA, "calibration": {"source": "golden trace, values set by hand"}}
    trace["reports"] = [[0.0, 0.1, 1.0, 1.1], [0.0, 0.1, 1.0, 1.1]]
    trace["rounds"] = [first, second]
    trace["derivation"] = derivation
    return trace


def trace_static(method):
    sigma_normal = 0.2
    alphas = [ALPHA_BASE / 1.4, ALPHA_BASE]
    sigmas = [0.4, 0.0]
    if method == "static":
        K = K_STATIC
        scales = [1.0, 1.0]
    else:
        K = K_AEWMA
        scales = [1.0, 0.5]
    rounds = []
    stake = [1.0, 1.0, 1.0, 1.0, 1.0]
    consensus = [0.0, 0.1]
    for t in range(2):
        weights = {}
        for i in range(4):
            weights[str(i) + "-4"] = scales[t]
        averages = [0.0, 0.0, 0.0, 0.0, scales[t]]
        entry = record(sigmas[t], sigma_normal, 1.0, alphas[t], THETA, 4, [0, 1, 2, 3], averages, K, 1.0 / K, stake, consensus[t], weights)
        stake = entry["stake"]
        rounds.append(entry)
    derivation = [
        "reports as trace A; round 0 differences |x_i - x_4| = 1 for i < 4, round 1 all differences 0",
        "Eq. 2 cumulative: w_i4 = 1 after both rounds; time-averaged diagnostic: 1 then 1/2",
        "both >= theta 0.25: edges (i, 4), greedy order [0, 1, 2, 3] in both rounds",
        "static, K = 2: S_4 = exp(-0.5) = 0.6065 both rounds, no flag; consensus 0 then median of four 0.1 = 0.1",
        "time-averaged diagnostic, K = K_aewma = 0.5: S_4 = exp(-2) then exp(-1), both flagged; stake exp(-2) then exp(-3)",
        "alpha is logged (4/7 then 0.8 under raw beta) but not used by either static form",
    ]
    trace = {}
    trace["name"] = "S_" + method
    trace["profile"] = "journal_raw_beta__variance_gamma"
    trace["method"] = method
    trace["overrides"] = {"N": 5, "T": 2, "first_malicious_round": 2, "attacker_state": "none", "K_aewma": K_AEWMA, "K_static": K_STATIC, "sigma_normal": sigma_normal, "mu_d": THETA / 3.0, "theta": THETA, "calibration": {"source": "golden trace, values set by hand"}}
    trace["reports"] = [[0.0, 0.0, 0.0, 0.0, 1.0], [0.1, 0.1, 0.1, 0.1, 0.1]]
    trace["rounds"] = rounds
    trace["derivation"] = derivation
    return trace


def main():
    os.makedirs(TARGET, exist_ok=True)
    traces = [trace_a("raw"), trace_a("normalized"), trace_b("raw"), trace_b("normalized"), trace_static("static"), trace_static("static_time_averaged")]
    for trace in traces:
        path = os.path.join(TARGET, "golden_" + trace["name"] + ".json")
        with open(path, "w") as handle:
            json.dump(trace, handle, indent=1)
            handle.write("\n")
        print(trace["name"])
        for t in range(len(trace["rounds"])):
            entry = trace["rounds"][t]
            print("   round", t, "sigma", round(entry["sigma"], 6), "alpha", round(entry["alpha"], 6), "order", entry["mis_order"], "flags", entry["flagged"])
            print("      averages", entry["averages"])
            print("      trust", entry["trust"])
            print("      stake", entry["stake"], "consensus", entry["consensus"])


if __name__ == "__main__":
    main()
