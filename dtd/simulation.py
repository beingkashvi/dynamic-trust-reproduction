import math

import numpy as np

from dtd import core
from dtd.config import ENGINE, attacker_ids
from dtd.mis import EXACT_BUDGET, exact_mis_search, greedy_mis


def make_volatility_schedule(T, start, end, gamma):
    schedule = {}
    for round_index in range(start, end + 1):
        if 0 <= round_index < T:
            schedule[round_index] = gamma
    return schedule


def make_noise_scales(rng, params):
    n = params["N"]
    if params["heterogeneous_noise"]:
        return rng.uniform(0.5, 2.0, size=n)
    return np.ones(n)


def gamma_factor(gamma, params):
    mode = params["gamma_mode"]
    if mode == "std":
        return gamma
    if mode == "variance":
        return math.sqrt(gamma)
    raise ValueError("unknown gamma_mode: " + str(mode))


def generate_reports(rng, params, round_index, ground_truth, gamma, attack_on, noise_scales):
    n = params["N"]
    sigma_noise = params["sigma_noise"]
    attackers = attacker_ids(params)
    factor = gamma_factor(gamma, params)
    standard_noise = rng.normal(0.0, 1.0, size=n)
    reports = np.zeros(n)
    for node in range(n):
        attacking = attack_on and node in attackers and round_index >= params["T_switch"]
        if attacking:
            reports[node] = ground_truth + params["delta"] + sigma_noise * standard_noise[node]
        else:
            scale = sigma_noise * noise_scales[node] * factor
            reports[node] = ground_truth + scale * standard_noise[node]
    return reports


def trust_scale(params, method):
    if params["K_by_method"] is None:
        return params["K"]
    return params["K_by_method"][method]


def penalty_rate(params, method):
    if params["K_by_method"] is None:
        return params["lambda_penalty"]
    return 1.0 / params["K_by_method"][method]


def trust_reference_set(params, consensus_set, n):
    mode = params["trust_reference"]
    if mode == "consensus":
        return consensus_set
    if mode == "all":
        everyone = []
        for node in range(n):
            everyone.append(node)
        return everyone
    raise ValueError("unknown trust_reference: " + str(mode))


def select_nodes(values, nodes):
    selected = []
    for node in nodes:
        selected.append(values[node])
    return np.array(selected)


def sub_conflict_reference(conflict, active_nodes):
    m = len(active_nodes)
    sub_conflict = np.zeros((m, m), dtype=bool)
    for a in range(m):
        for b in range(m):
            sub_conflict[a, b] = conflict[active_nodes[a], active_nodes[b]]
    return sub_conflict


def sub_conflict_fast(conflict, active_nodes):
    index = np.array(active_nodes, dtype=int)
    return conflict[np.ix_(index, index)]


def consensus_set_among(conflict, active_nodes):
    if ENGINE["fast"]:
        sub_conflict = sub_conflict_fast(conflict, active_nodes)
    else:
        sub_conflict = sub_conflict_reference(conflict, active_nodes)
    local_set = greedy_mis(sub_conflict)
    consensus_set = []
    for local_index in local_set:
        consensus_set.append(active_nodes[local_index])
    return consensus_set


def consensus_selection(conflict, active_nodes, solver):
    selection = {}
    if solver == "greedy":
        selection["nodes"] = consensus_set_among(conflict, active_nodes)
        selection["certified"] = False
        return selection
    if solver != "exact":
        raise ValueError("unknown mis_solver: " + str(solver))
    if ENGINE["fast"]:
        sub_conflict = sub_conflict_fast(conflict, active_nodes)
    else:
        sub_conflict = sub_conflict_reference(conflict, active_nodes)
    search = exact_mis_search(sub_conflict, EXACT_BUDGET["calls"])
    nodes = []
    for local_index in search["nodes"]:
        nodes.append(active_nodes[local_index])
    selection["nodes"] = nodes
    selection["certified"] = search["certified"]
    return selection


def carry_forward(reports, available, max_carry):
    T = reports.shape[0]
    n = reports.shape[1]
    values = np.full((T, n), np.nan)
    present = np.zeros((T, n), dtype=bool)
    last_value = np.full(n, np.nan)
    missing_run = np.zeros(n, dtype=int)
    seen = np.zeros(n, dtype=bool)
    for t in range(T):
        for node in range(n):
            if available[t, node]:
                last_value[node] = reports[t, node]
                missing_run[node] = 0
                seen[node] = True
            else:
                missing_run[node] = missing_run[node] + 1
            if seen[node] and missing_run[node] <= max_carry:
                present[t, node] = True
            values[t, node] = last_value[node]
    result = {}
    result["values"] = values
    result["present"] = present
    return result


def run_engine(reports, available, params, method):
    if method != "aewma" and method != "static":
        raise ValueError("method must be 'aewma' or 'static'")
    if params["K"] is None or params["theta"] is None or params["lambda_penalty"] is None:
        raise ValueError("params must be calibrated first")

    T = reports.shape[0]
    n = reports.shape[1]
    K = trust_scale(params, method)
    lambda_penalty = penalty_rate(params, method)
    theta = params["theta"]
    tau = params["tau"]
    if K <= 0:
        raise ValueError("K must be positive")

    observed = carry_forward(reports, available, params["carry_forward_rounds"])
    values = observed["values"]
    present = observed["present"]

    trust = np.zeros((T, n))
    flagged = np.zeros((T, n), dtype=bool)
    stake_history = np.zeros((T, n))
    alpha_history = np.zeros(T)
    sigma_history = np.zeros(T)
    sigma_effective_history = np.zeros(T)
    mis_size = np.zeros(T, dtype=int)
    mis_certified = np.zeros(T, dtype=bool)
    trust_defined = np.ones(T, dtype=bool)
    consensus = np.zeros(T)
    consensus_sets = []
    solver = params["mis_solver"]
    averaging = params["trust_average"]

    weights = np.zeros((n, n))
    sums = np.zeros((n, n))
    pair_rounds = np.zeros((n, n))
    stake = np.full(n, params["initial_stake"])
    active = np.ones(n, dtype=bool)
    scores = np.ones(n)

    for t in range(T):
        round_reports = values[t]
        has_data = present[t]

        active_nodes = []
        for node in range(n):
            if active[node] and has_data[node]:
                active_nodes.append(node)

        if len(active_nodes) == 0:
            sigma = 0.0
        else:
            sigma = core.compute_volatility(select_nodes(round_reports, active_nodes))
        sigma_effective = core.effective_sigma(sigma, params)
        alpha = core.compute_alpha(sigma_effective, params["alpha_base"], params["beta"])

        if method == "aewma":
            updated = core.update_aewma_weights(weights, round_reports, alpha)
            weights = core.keep_present_pairs(weights, updated, has_data)
            trust_weights = weights
        else:
            updated = core.update_static_sums(sums, round_reports)
            sums = core.keep_present_pairs(sums, updated, has_data)
            pair_rounds = core.keep_present_pairs(pair_rounds, pair_rounds + 1.0, has_data)
            trust_weights = core.static_pair_weights(sums, pair_rounds, params["static_mode"])
        if params["check_invariants"]:
            core.check_weight_invariants(trust_weights)

        conflict = core.build_conflict_matrix(trust_weights, theta)
        if solver == "greedy":
            consensus_set = consensus_set_among(conflict, active_nodes)
        else:
            selection = consensus_selection(conflict, active_nodes, solver)
            consensus_set = selection["nodes"]
            mis_certified[t] = selection["certified"]

        reference = trust_reference_set(params, consensus_set, n)
        if averaging == "self_excluded":
            averages = core.average_weights(trust_weights, reference)
        else:
            averages = core.trust_averages(trust_weights, reference, averaging)
        new_scores = np.exp(-averages / K)
        if len(reference) == 0 and averaging == "literal":
            trust_defined[t] = False

        for node in range(n):
            if not has_data[node] or not trust_defined[t]:
                continue
            scores[node] = new_scores[node]
            if scores[node] < tau:
                flagged[t, node] = True
                penalty = core.compute_penalty(stake[node], averages[node], lambda_penalty)
                stake[node] = stake[node] - penalty
                if params["remove_slashed"]:
                    active[node] = False

        trust[t] = scores
        stake_history[t] = stake
        alpha_history[t] = alpha
        sigma_history[t] = sigma
        sigma_effective_history[t] = sigma_effective
        mis_size[t] = len(consensus_set)
        if len(consensus_set) == 0:
            consensus[t] = float("nan")
        else:
            consensus[t] = core.consensus_value(round_reports, consensus_set)
        consensus_sets.append(consensus_set)

    honest = []
    for node in range(n):
        honest.append(node)

    result = {}
    result["trust"] = trust
    result["flagged"] = flagged
    result["stake"] = stake_history
    result["alpha"] = alpha_history
    result["sigma"] = sigma_history
    result["sigma_effective"] = sigma_effective_history
    result["mis_size"] = mis_size
    result["mis_certified"] = mis_certified
    result["trust_defined"] = trust_defined
    result["spec_profile"] = params["spec_profile"]
    result["mis_solver"] = solver
    result["consensus"] = consensus
    result["consensus_sets"] = consensus_sets
    result["ground_truth"] = None
    result["reports"] = values
    result["absent"] = np.logical_not(present)
    result["attackers"] = []
    result["honest"] = honest
    result["method"] = method
    result["seed"] = None
    return result


def run_simulation(params, method, seed, volatility_schedule, attack_on):
    rng = np.random.default_rng(seed)
    n = params["N"]
    T = params["T"]

    noise_scales = make_noise_scales(rng, params)

    if attack_on:
        attackers = attacker_ids(params)
    else:
        attackers = []
    honest = []
    for node in range(n):
        if node not in attackers:
            honest.append(node)

    ground_truth_history = np.zeros(T)
    report_history = np.zeros((T, n))
    for t in range(T):
        ground_truth = rng.normal(params["ground_truth_mean"], params["ground_truth_std"])
        gamma = volatility_schedule.get(t, 1.0)
        report_history[t] = generate_reports(rng, params, t, ground_truth, gamma, attack_on, noise_scales)
        ground_truth_history[t] = ground_truth

    available = np.ones((T, n), dtype=bool)
    result = run_engine(report_history, available, params, method)
    result["ground_truth"] = ground_truth_history
    result["attackers"] = attackers
    result["honest"] = honest
    result["seed"] = seed
    return result
