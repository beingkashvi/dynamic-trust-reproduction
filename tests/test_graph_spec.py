import itertools

import numpy as np
import pytest

from dtd import core
from dtd.calibration import calibrate
from dtd.config import ENGINE, profile_params
from dtd.mis import brute_force_mis, exact_mis, exact_mis_search, greedy_mis, greedy_mis_fast, greedy_mis_reference, is_independent_set
from dtd.simulation import make_volatility_schedule, run_simulation

AUDIT_REPORTS = [-0.9689, -0.0156, 0.2113, -0.4419, 1.4617, 2.4561, -0.4636, 0.0993, -0.9095]
AUDIT_THETA = 0.532745


def graph_from_edges(n, edges):
    conflict = np.zeros((n, n), dtype=bool)
    for edge in edges:
        conflict[edge[0], edge[1]] = True
        conflict[edge[1], edge[0]] = True
    return conflict


def random_graph(rng, n, p):
    conflict = np.zeros((n, n), dtype=bool)
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                conflict[i, j] = True
                conflict[j, i] = True
    return conflict


def audit_conflict():
    weights = core.pairwise_differences(AUDIT_REPORTS)
    return core.build_conflict_matrix(weights, AUDIT_THETA)


def test_audit_counterexample_greedy_is_not_maximum():
    conflict = audit_conflict()
    greedy = greedy_mis(conflict)
    exact = exact_mis(conflict)
    assert greedy == [1, 2, 7]
    assert exact == [0, 3, 6, 8]
    assert brute_force_mis(conflict) == exact
    assert is_independent_set(conflict, exact)
    assert len(exact) > len(greedy)


def test_exact_matches_brute_force_on_random_graphs():
    rng = np.random.default_rng(2026)
    for trial in range(400):
        n = int(rng.integers(0, 13))
        conflict = random_graph(rng, n, float(rng.random()))
        search = exact_mis_search(conflict, 10000000)
        assert search["certified"]
        assert search["nodes"] == brute_force_mis(conflict)
        assert is_independent_set(conflict, search["nodes"])


def test_exact_matches_brute_force_exhaustively_on_five_nodes():
    pairs = []
    for i in range(5):
        for j in range(i + 1, 5):
            pairs.append([i, j])
    for mask in range(1 << len(pairs)):
        edges = []
        for index in range(len(pairs)):
            if mask & (1 << index):
                edges.append(pairs[index])
        conflict = graph_from_edges(5, edges)
        assert exact_mis(conflict) == brute_force_mis(conflict)


def test_named_graphs():
    assert exact_mis(np.zeros((0, 0), dtype=bool)) == []
    assert exact_mis(np.zeros((1, 1), dtype=bool)) == [0]
    assert exact_mis(np.zeros((4, 4), dtype=bool)) == [0, 1, 2, 3]
    complete = np.ones((5, 5), dtype=bool)
    np.fill_diagonal(complete, False)
    assert exact_mis(complete) == [0]
    path = graph_from_edges(5, [[0, 1], [1, 2], [2, 3], [3, 4]])
    assert exact_mis(path) == [0, 2, 4]
    edges = []
    for left in [0, 1]:
        for right in [2, 3, 4]:
            edges.append([left, right])
    bipartite = graph_from_edges(5, edges)
    assert exact_mis(bipartite) == [2, 3, 4]
    disconnected = graph_from_edges(6, [[0, 1], [2, 3], [3, 4]])
    assert exact_mis(disconnected) == [0, 2, 4, 5]


def test_tie_break_is_lexicographically_smallest():
    cycle = graph_from_edges(4, [[0, 1], [1, 2], [2, 3], [3, 0]])
    assert exact_mis(cycle) == [0, 2]
    two_edges = graph_from_edges(4, [[0, 1], [2, 3]])
    assert exact_mis(two_edges) == [0, 2]


def test_threshold_equality_is_a_conflict_and_no_self_conflict():
    weights = np.array([[0.0, 0.5, 0.4999999], [0.5, 0.0, 0.2], [0.4999999, 0.2, 0.0]])
    conflict = core.build_conflict_matrix(weights, 0.5)
    assert conflict[0, 1] and conflict[1, 0]
    assert not conflict[0, 2]
    assert not conflict.diagonal().any()


def test_greedy_variants_agree_and_stay_approximations():
    rng = np.random.default_rng(5)
    gaps = 0
    for trial in range(200):
        conflict = random_graph(rng, int(rng.integers(5, 13)), float(rng.random()))
        greedy = greedy_mis_reference(conflict)
        assert greedy == greedy_mis_fast(conflict)
        assert is_independent_set(conflict, greedy)
        exact = exact_mis(conflict)
        assert len(greedy) <= len(exact)
        if len(greedy) < len(exact):
            gaps = gaps + 1
    assert gaps > 0


def test_weight_invariants_hold_every_round_in_both_engines():
    base = calibrate(profile_params("paper_literal"))
    base["check_invariants"] = True
    schedule = make_volatility_schedule(base["T"], 100, 139, 5)
    for fast in [True, False]:
        ENGINE["fast"] = fast
        try:
            for method in ["aewma", "static"]:
                for mode in ["raw", "mean"]:
                    params = dict(base)
                    params["static_mode"] = mode
                    params["T"] = 110
                    run_simulation(params, method, 3, schedule, True)
        finally:
            ENGINE["fast"] = True


def test_invariant_checker_rejects_bad_weights():
    good = np.array([[0.0, 1.0], [1.0, 0.0]])
    core.check_weight_invariants(good)
    for bad in [
        np.array([[0.0, -1.0], [-1.0, 0.0]]),
        np.array([[0.0, 1.0], [2.0, 0.0]]),
        np.array([[1.0, 1.0], [1.0, 0.0]]),
        np.array([[0.0, np.inf], [np.inf, 0.0]]),
    ]:
        with pytest.raises(ValueError):
            core.check_weight_invariants(bad)


def test_selected_consensus_set_is_independent_in_current_graph():
    params = calibrate(profile_params("paper_literal"))
    result = run_simulation(params, "aewma", 0, make_volatility_schedule(params["T"], 100, 139, 3), False)
    assert result["mis_certified"].all()
    weights = np.zeros((params["N"], params["N"]))
    for t in range(params["T"]):
        sigma = core.compute_volatility(result["reports"][t])
        alpha = core.compute_alpha(sigma, params["alpha_base"], params["beta"])
        weights = core.update_aewma_weights(weights, result["reports"][t], alpha)
        members = result["consensus_sets"][t]
        for pair in itertools.combinations(members, 2):
            assert weights[pair[0], pair[1]] < params["theta"]
        conflict = core.build_conflict_matrix(weights, params["theta"])
        assert members == exact_mis(conflict)
