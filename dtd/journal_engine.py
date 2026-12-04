import numpy as np

from dtd import core
from dtd.journal_config import METHODS, penalty_rate, theta_for, trust_scale, validate
from dtd.mis import EXACT_BUDGET, exact_mis_search, greedy_mis_ordered


def default_options():
    options = {}
    options["keep_weights"] = False
    options["audit_exact"] = False
    return options


def resolve_options(options):
    resolved = default_options()
    if options is None:
        return resolved
    if not isinstance(options, dict):
        raise ValueError("options must be a dict or None")
    for key in options:
        if key not in resolved:
            raise ValueError("unknown engine option: " + str(key))
        if not isinstance(options[key], bool):
            raise ValueError("engine option " + key + " must be True or False")
        resolved[key] = options[key]
    return resolved


def validated_reports(reports, params):
    values = np.asarray(reports, dtype=float)
    if values.ndim != 2:
        raise ValueError("reports must be a two-dimensional rounds x nodes array")
    if values.shape[0] != params["T"]:
        raise ValueError("reports have " + str(values.shape[0]) + " rounds but T = " + str(params["T"]))
    if values.shape[1] != params["N"]:
        raise ValueError("reports have " + str(values.shape[1]) + " columns but N = " + str(params["N"]))
    if not np.all(np.isfinite(values)):
        raise ValueError("reports contain NaN or infinite values")
    return values


def sigma_normal_for_round(params, sigma_history, round_index):
    if params["calibration_source"] == "independent":
        return params["sigma_normal"]
    last = min(round_index, params["sigma_normal_rounds"] - 1)
    window = []
    for position in range(last + 1):
        window.append(sigma_history[position])
    if params["sigma_normal_statistic"] == "median":
        return float(np.median(np.asarray(window)))
    return float(np.mean(np.asarray(window)))


def effective_beta(params, sigma_normal_now):
    if params["beta_mode"] == "raw":
        return params["beta_value"]
    if sigma_normal_now is None or sigma_normal_now <= 0.0:
        raise ValueError("normalized beta needs a positive sigma_normal (A-02)")
    return params["beta_value"] / sigma_normal_now


def select_consensus(conflict, solver):
    selection = {}
    if solver == "greedy":
        greedy = greedy_mis_ordered(conflict)
        selection["nodes"] = greedy["nodes"]
        selection["order"] = greedy["order"]
        selection["certified"] = False
        return selection
    search = exact_mis_search(conflict, EXACT_BUDGET["calls"])
    order = []
    for node in search["nodes"]:
        order.append(node)
    selection["nodes"] = search["nodes"]
    selection["order"] = order
    selection["certified"] = search["certified"]
    return selection


def require_consensus(nodes):
    if len(nodes) == 0:
        raise ValueError("empty consensus set: no eligible input (A-06)")


def apply_slashing(scores, averages, stake, tau, rate, policy, slashed_before):
    n = len(scores)
    flagged = np.zeros(n, dtype=bool)
    penalty = np.zeros(n)
    new_stake = np.array(stake, dtype=float)
    new_slashed = np.array(slashed_before, dtype=bool)
    for node in range(n):
        if scores[node] < tau:
            flagged[node] = True
            if policy == "repeat" or not slashed_before[node]:
                amount = core.compute_penalty(new_stake[node], averages[node], rate)
                penalty[node] = amount
                new_stake[node] = new_stake[node] - amount
                new_slashed[node] = True
    result = {}
    result["flagged"] = flagged
    result["penalty"] = penalty
    result["stake"] = new_stake
    result["slashed"] = new_slashed
    return result


def method_weights(method, weights, sums, round_index):
    if method == "aewma":
        return weights
    if method == "static":
        return sums
    return sums / (round_index + 1)


def conflict_edges(conflict):
    return int(np.count_nonzero(conflict)) // 2


def run_journal(reports, params, method, options):
    validate(params, True)
    if method not in METHODS:
        raise ValueError("unknown method: " + str(method))
    options = resolve_options(options)
    values = validated_reports(reports, params)
    T = values.shape[0]
    n = values.shape[1]
    K = trust_scale(params, method)
    rate = penalty_rate(params, method)
    pairs = n * (n - 1) // 2

    log = {}
    log["sigma"] = np.zeros(T)
    log["sigma_normal"] = np.zeros(T)
    log["beta_effective"] = np.zeros(T)
    log["beta_star"] = np.zeros(T)
    log["alpha"] = np.zeros(T)
    log["theta"] = np.zeros(T)
    log["edges"] = np.zeros(T, dtype=int)
    log["density"] = np.zeros(T)
    log["mis_size"] = np.zeros(T, dtype=int)
    log["mis_certified"] = np.zeros(T, dtype=bool)
    log["consensus"] = np.zeros(T)
    log["averages"] = np.zeros((T, n))
    log["trust"] = np.zeros((T, n))
    log["flagged"] = np.zeros((T, n), dtype=bool)
    log["penalty"] = np.zeros((T, n))
    log["stake"] = np.zeros((T, n))
    log["mis_members"] = []
    log["mis_order"] = []
    if options["keep_weights"]:
        log["weights"] = np.zeros((T, n, n))
    if options["audit_exact"]:
        log["exact_size"] = np.zeros(T, dtype=int)
        log["exact_certified"] = np.zeros(T, dtype=bool)
        log["exact_members"] = []

    weights = np.zeros((n, n))
    sums = np.zeros((n, n))
    stake = np.full(n, float(params["initial_stake"]))
    slashed = np.zeros(n, dtype=bool)
    sigma_history = []

    for t in range(T):
        round_reports = values[t]
        sigma = core.compute_volatility(round_reports)
        sigma_history.append(sigma)
        sigma_normal_now = sigma_normal_for_round(params, sigma_history, t)
        beta_now = effective_beta(params, sigma_normal_now)
        alpha = core.compute_alpha(sigma, params["alpha_base"], beta_now)

        if method == "aewma":
            weights = core.update_aewma_weights(weights, round_reports, alpha)
        else:
            sums = core.update_static_sums(sums, round_reports)
        current = method_weights(method, weights, sums, t)

        theta = theta_for(params, method, t)
        conflict = core.build_conflict_matrix(current, theta)
        selection = select_consensus(conflict, params["mis_solver"])
        require_consensus(selection["nodes"])

        averages = core.trust_averages(current, selection["nodes"], params["trust_average"])
        scores = np.exp(-averages / K)
        slash = apply_slashing(scores, averages, stake, params["tau"], rate, params["slash_policy"], slashed)
        stake = slash["stake"]
        slashed = slash["slashed"]

        log["sigma"][t] = sigma
        if sigma_normal_now is None:
            log["sigma_normal"][t] = np.nan
            log["beta_star"][t] = np.nan
        else:
            log["sigma_normal"][t] = sigma_normal_now
            log["beta_star"][t] = beta_now * sigma_normal_now
        log["beta_effective"][t] = beta_now
        log["alpha"][t] = alpha
        log["theta"][t] = theta
        edges = conflict_edges(conflict)
        log["edges"][t] = edges
        log["density"][t] = edges / pairs
        log["mis_size"][t] = len(selection["nodes"])
        log["mis_certified"][t] = selection["certified"]
        log["mis_members"].append(selection["nodes"])
        log["mis_order"].append(selection["order"])
        log["consensus"][t] = core.consensus_value(round_reports, selection["nodes"])
        log["averages"][t] = averages
        log["trust"][t] = scores
        log["flagged"][t] = slash["flagged"]
        log["penalty"][t] = slash["penalty"]
        log["stake"][t] = stake
        if options["keep_weights"]:
            log["weights"][t] = current
        if options["audit_exact"]:
            search = exact_mis_search(conflict, EXACT_BUDGET["calls"])
            log["exact_size"][t] = len(search["nodes"])
            log["exact_certified"][t] = search["certified"]
            log["exact_members"].append(search["nodes"])

    log["method"] = method
    if method == "aewma":
        log["alpha_role"] = "applied"
    else:
        log["alpha_role"] = "diagnostic_not_applied"
    log["K"] = K
    log["penalty_rate"] = rate
    log["T"] = T
    log["N"] = n
    return log
