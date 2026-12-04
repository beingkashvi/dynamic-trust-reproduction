import numpy as np

from dtd import core
from dtd.journal_engine import effective_beta
from dtd.mis import greedy_mis_ordered


def run_with_missing(values, params):
    T = values.shape[0]
    n = values.shape[1]
    K = params["K_aewma"]
    rate = 1.0 / K
    tau = params["tau"]
    theta = params["theta"]
    beta = effective_beta(params, params["sigma_normal"])
    weights = np.zeros((n, n))
    stake = np.full(n, float(params["initial_stake"]))
    trust = np.ones(n)
    averages = np.zeros(n)
    log = {"sigma": [], "alpha": [], "weights": [], "conflict": [], "mis_members": [], "averages": [], "trust": [], "flagged": [], "penalty": [], "stake": [], "consensus": [], "present": []}
    for t in range(T):
        present = np.isfinite(values[t])
        ids = []
        for node in range(n):
            if present[node]:
                ids.append(node)
        reports = values[t][present]
        sigma = core.compute_volatility(reports)
        alpha = core.compute_alpha(sigma, params["alpha_base"], beta)
        sub = weights[np.ix_(ids, ids)]
        updated_sub = core.update_aewma_weights(sub, reports, alpha)
        full_updated = weights.copy()
        full_updated[np.ix_(ids, ids)] = updated_sub
        weights = core.keep_present_pairs(weights, full_updated, present)
        conflict_sub = core.build_conflict_matrix(weights[np.ix_(ids, ids)], theta)
        local = greedy_mis_ordered(conflict_sub)["nodes"]
        members = []
        for position in local:
            members.append(ids[position])
        local_averages = core.average_weights_literal(weights[np.ix_(ids, ids)], local)
        flagged = np.zeros(n, dtype=bool)
        penalty = np.zeros(n)
        for position in range(len(ids)):
            node = ids[position]
            averages[node] = local_averages[position]
            trust[node] = np.exp(-local_averages[position] / K)
            if trust[node] < tau:
                flagged[node] = True
                amount = core.compute_penalty(stake[node], averages[node], rate)
                penalty[node] = amount
                stake[node] = stake[node] - amount
        conflict = np.zeros((n, n), dtype=bool)
        conflict[np.ix_(ids, ids)] = conflict_sub
        log["sigma"].append(sigma)
        log["alpha"].append(alpha)
        log["weights"].append(weights.copy())
        log["conflict"].append(conflict)
        log["mis_members"].append(members)
        log["averages"].append(averages.copy())
        log["trust"].append(trust.copy())
        log["flagged"].append(flagged)
        log["penalty"].append(penalty)
        log["stake"].append(stake.copy())
        log["consensus"].append(core.consensus_value(values[t], members))
        log["present"].append(present)
    return log
