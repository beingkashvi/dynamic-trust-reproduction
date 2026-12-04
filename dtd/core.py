import math

import numpy as np

from dtd.config import ENGINE

def compute_volatility(reports):
    values = np.asarray(reports, dtype=float)
    return float(np.std(values))


def compute_alpha(sigma, alpha_base, beta):
    return alpha_base / (1.0 + beta * sigma)


def effective_sigma(sigma, params):
    mode = params["sigma_mode"]
    if mode == "raw":
        return sigma
    if mode == "normalized":
        if params["sigma_calm"] is None:
            raise ValueError("sigma_calm must be calibrated before using normalized mode")
        return sigma / params["sigma_calm"]
    raise ValueError("unknown sigma_mode: " + str(mode))


def pairwise_differences(reports):
    values = np.asarray(reports, dtype=float)
    return np.abs(np.subtract.outer(values, values))


def update_aewma_weights(weights, reports, alpha):
    differences = pairwise_differences(reports)
    new_weights = (1.0 - alpha) * weights + alpha * differences
    np.fill_diagonal(new_weights, 0.0)
    return new_weights


def update_static_sums(sums, reports):
    differences = pairwise_differences(reports)
    new_sums = sums + differences
    np.fill_diagonal(new_sums, 0.0)
    return new_sums


def update_aewma_weights_reference(weights, reports, alpha):
    n = len(reports)
    new_weights = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                new_weights[i, j] = (1.0 - alpha) * weights[i, j] + alpha * abs(reports[i] - reports[j])
    return new_weights


def update_static_sums_reference(sums, reports):
    n = len(reports)
    new_sums = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                new_sums[i, j] = sums[i, j] + abs(reports[i] - reports[j])
    return new_sums


def keep_present_pairs(old_values, new_values, present):
    both_present = np.logical_and.outer(present, present)
    return np.where(both_present, new_values, old_values)


def static_effective_weights(sums, rounds_done, mode):
    if mode == "mean":
        return sums / rounds_done
    if mode == "raw":
        return sums.copy()
    raise ValueError("unknown static_mode: " + str(mode))


def static_pair_weights(sums, pair_rounds, mode):
    if mode == "mean":
        weights = np.zeros(sums.shape)
        np.divide(sums, pair_rounds, out=weights, where=pair_rounds > 0)
        return weights
    if mode == "raw":
        return sums.copy()
    raise ValueError("unknown static_mode: " + str(mode))


def build_conflict_matrix(weights, theta):
    conflict = weights >= theta
    np.fill_diagonal(conflict, False)
    return conflict


def average_weight_to_set(weights, node, node_set):
    others = []
    for other in node_set:
        if other != node:
            others.append(other)
    if len(others) == 0:
        for other in range(weights.shape[0]):
            if other != node:
                others.append(other)
    total = 0.0
    for other in others:
        total = total + weights[node, other]
    return total / len(others)


def average_weights_reference(weights, consensus_set):
    n = weights.shape[0]
    averages = np.zeros(n)
    for node in range(n):
        averages[node] = average_weight_to_set(weights, node, consensus_set)
    return averages


def average_weights_fast(weights, consensus_set):
    n = weights.shape[0]
    m = len(consensus_set)
    counts = np.full(n, m)
    totals = np.zeros(n)
    if m > 0:
        selected = weights[:, np.array(consensus_set, dtype=int)]
        for position in range(m):
            node = consensus_set[position]
            selected[node, position] = 0.0
            counts[node] = counts[node] - 1
        totals = np.cumsum(selected, axis=1)[:, m - 1]
    averages = np.zeros(n)
    for node in range(n):
        if counts[node] == 0:
            averages[node] = average_weight_to_set(weights, node, consensus_set)
        else:
            averages[node] = totals[node] / counts[node]
    return averages


def average_weights(weights, consensus_set):
    if ENGINE["fast"]:
        return average_weights_fast(weights, consensus_set)
    return average_weights_reference(weights, consensus_set)


def average_weights_literal_reference(weights, consensus_set):
    n = weights.shape[0]
    m = len(consensus_set)
    averages = np.full(n, np.nan)
    if m == 0:
        return averages
    for node in range(n):
        total = 0.0
        for other in consensus_set:
            if other != node:
                total = total + weights[node, other]
        averages[node] = total / m
    return averages


def average_weights_literal_fast(weights, consensus_set):
    n = weights.shape[0]
    m = len(consensus_set)
    if m == 0:
        return np.full(n, np.nan)
    selected = weights[:, np.array(consensus_set, dtype=int)]
    for position in range(m):
        selected[consensus_set[position], position] = 0.0
    totals = np.cumsum(selected, axis=1)[:, m - 1]
    return totals / m


def average_weights_literal(weights, consensus_set):
    if ENGINE["fast"]:
        return average_weights_literal_fast(weights, consensus_set)
    return average_weights_literal_reference(weights, consensus_set)


def trust_averages(weights, reference_set, mode):
    if mode == "self_excluded":
        return average_weights(weights, reference_set)
    if mode == "literal":
        return average_weights_literal(weights, reference_set)
    raise ValueError("unknown trust_average: " + str(mode))


def check_weight_invariants(weights):
    if not np.all(np.isfinite(weights)):
        raise ValueError("weights must be finite")
    if np.any(weights < 0.0):
        raise ValueError("weights must be nonnegative")
    if not np.array_equal(weights, weights.T):
        raise ValueError("weights must be symmetric")
    if np.any(np.diag(weights) != 0.0):
        raise ValueError("weights must have a zero diagonal")


def compute_trust_scores(weights, consensus_set, K):
    averages = average_weights(weights, consensus_set)
    return np.exp(-averages / K)


def compute_penalty(stake, avg_weight, lambda_penalty):
    return stake * (1.0 - math.exp(-lambda_penalty * avg_weight))


def consensus_value(reports, consensus_set):
    selected = []
    for node in consensus_set:
        selected.append(reports[node])
    return float(np.median(selected))
