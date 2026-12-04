import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

from dtd import core
from dtd import journal_config
from dtd import journal_engine
from dtd import journal_reports
from dtd import mis

ORIGINAL = {}
ORIGINAL["greedy"] = mis.greedy_mis_ordered
ORIGINAL["engine_greedy"] = journal_engine.greedy_mis_ordered
ORIGINAL["trust_averages"] = core.trust_averages
ORIGINAL["volatility"] = core.compute_volatility
ORIGINAL["method_weights"] = journal_engine.method_weights
ORIGINAL["apply_slashing"] = journal_engine.apply_slashing
ORIGINAL["effective_beta"] = journal_engine.effective_beta
ORIGINAL["conflict"] = core.build_conflict_matrix
ORIGINAL["theta_for"] = journal_engine.theta_for
ORIGINAL["multiplier"] = journal_reports.gamma_multiplier


def greedy_highest_tie(conflict):
    flipped = conflict[::-1, ::-1]
    result = ORIGINAL["greedy"](flipped)
    n = conflict.shape[0]
    order = []
    for node in result["order"]:
        order.append(n - 1 - node)
    nodes = []
    for node in order:
        nodes.append(node)
    nodes.sort()
    return {"nodes": nodes, "order": order}


def trust_self_excluded(weights, reference_set, mode):
    return ORIGINAL["trust_averages"](weights, reference_set, "self_excluded")


def sample_sd(reports):
    values = np.asarray(reports, dtype=float)
    if len(values) < 2:
        return 0.0
    return float(np.std(values, ddof=1))


def static_divided(method, weights, sums, round_index):
    if method == "static":
        return sums / (round_index + 1)
    return ORIGINAL["method_weights"](method, weights, sums, round_index)


def slash_non_strict(scores, averages, stake, tau, rate, policy, slashed_before):
    return ORIGINAL["apply_slashing"](scores, averages, stake, tau + 1e-9, rate, policy, slashed_before)


def beta_not_normalized(params, sigma_normal_now):
    return params["beta_value"]


def conflict_strict(weights, theta):
    conflict = weights > theta
    np.fill_diagonal(conflict, False)
    return conflict


def theta_static_unscaled(params, method, round_index):
    return params["theta"]


def gamma_swapped(gamma, mode):
    if mode == "variance":
        return float(gamma)
    return float(np.sqrt(gamma))


MUTATIONS = [
    ["greedy ties go to the highest index", "engine_greedy", greedy_highest_tie],
    ["Eq. 1 self-excluded instead of literal", "trust_averages", trust_self_excluded],
    ["sigma uses the sample SD (ddof = 1)", "volatility", sample_sd],
    ["static Eq. 2 divided by t", "method_weights", static_divided],
    ["slashing at S <= tau (plus 1e-9)", "apply_slashing", slash_non_strict],
    ["normalized beta not divided by sigma_normal", "effective_beta", beta_not_normalized],
    ["conflict edge iff w > theta (not >=)", "conflict", conflict_strict],
    ["theta policies ignored for static", "theta_for", theta_static_unscaled],
    ["gamma readings swapped", "multiplier", gamma_swapped],
]


def install(key, function):
    if key == "engine_greedy":
        journal_engine.greedy_mis_ordered = function
    if key == "trust_averages":
        core.trust_averages = function
    if key == "volatility":
        core.compute_volatility = function
    if key == "method_weights":
        journal_engine.method_weights = function
    if key == "apply_slashing":
        journal_engine.apply_slashing = function
    if key == "effective_beta":
        journal_engine.effective_beta = function
    if key == "conflict":
        core.build_conflict_matrix = function
    if key == "theta_for":
        journal_engine.theta_for = function
    if key == "multiplier":
        journal_reports.gamma_multiplier = function


def main():
    results = []
    for mutation in MUTATIONS:
        install(mutation[1], mutation[2])
        code = pytest.main(["-q", "-x", "-p", "no:cacheprovider", "--no-header", "-o", "addopts=", os.path.join(ROOT, "tests", "published")])
        install(mutation[1], ORIGINAL[mutation[1]])
        caught = code != 0
        results.append([mutation[0], caught])
    clean = pytest.main(["-q", "-p", "no:cacheprovider", "--no-header", os.path.join(ROOT, "tests", "published")])
    print("")
    print("mutation results")
    caught_count = 0
    for entry in results:
        if entry[1]:
            caught_count = caught_count + 1
            print("   CAUGHT -", entry[0])
        else:
            print("   MISSED -", entry[0])
    if clean == 0:
        print("caught", caught_count, "of", len(results), "| clean run after restoring: passed")
    else:
        print("caught", caught_count, "of", len(results), "| clean run after restoring: FAILED")
    if caught_count == len(results) and clean == 0:
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
