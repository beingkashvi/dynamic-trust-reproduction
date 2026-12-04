import numpy as np

from dtd import core
from dtd.mis import exact_mis, greedy_mis_fast, greedy_mis_ordered, greedy_mis_reference, is_independent_set

AUDIT_REPORTS = [-0.9689, -0.0156, 0.2113, -0.4419, 1.4617, 2.4561, -0.4636, 0.0993, -0.9095]
AUDIT_THETA = 0.532745


def graph(n, edges):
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


def test_greedy_min_degree_tie_break_by_lowest_index():
    assert greedy_mis_ordered(graph(5, []))["order"] == [0, 1, 2, 3, 4]
    complete = []
    for i in range(5):
        for j in range(i + 1, 5):
            complete.append([i, j])
    assert greedy_mis_ordered(graph(5, complete))["order"] == [0]
    star = greedy_mis_ordered(graph(5, [[0, 1], [0, 2], [0, 3], [0, 4]]))
    assert star["order"] == [1, 2, 3, 4]
    bipartite = greedy_mis_ordered(graph(4, [[0, 2], [0, 3], [1, 2], [1, 3]]))
    assert bipartite["order"] == [0, 1]
    path = greedy_mis_ordered(graph(4, [[0, 1], [1, 2], [2, 3]]))
    assert path["order"] == [0, 2]


def test_selection_order_is_logged_separately_from_the_set():
    selection = greedy_mis_ordered(graph(4, [[0, 2], [0, 3], [1, 3]]))
    assert selection["order"] == [1, 0]
    assert selection["nodes"] == [0, 1]


def test_tie_break_follows_labels():
    edge = graph(2, [[0, 1]])
    assert greedy_mis_ordered(edge)["nodes"] == [0]
    triangle_with_tail = graph(4, [[0, 1], [1, 2], [0, 2], [2, 3]])
    assert greedy_mis_ordered(triangle_with_tail)["order"] == [3, 0]
    relabelled = graph(4, [[3, 2], [2, 1], [3, 1], [1, 0]])
    assert greedy_mis_ordered(relabelled)["order"] == [0, 2]


def test_ordered_greedy_matches_legacy_greedy_sets():
    rng = np.random.default_rng(31)
    for trial in range(400):
        n = int(rng.integers(1, 16))
        conflict = random_graph(rng, n, float(rng.random()))
        ordered = greedy_mis_ordered(conflict)
        assert ordered["nodes"] == greedy_mis_fast(conflict)
        assert ordered["nodes"] == greedy_mis_reference(conflict)


def test_greedy_output_is_independent_and_maximal():
    rng = np.random.default_rng(32)
    for trial in range(300):
        n = int(rng.integers(1, 21))
        conflict = random_graph(rng, n, float(rng.random()))
        nodes = greedy_mis_ordered(conflict)["nodes"]
        assert is_independent_set(conflict, nodes)
        for other in range(n):
            if other in nodes:
                continue
            touches = False
            for member in nodes:
                if conflict[other, member]:
                    touches = True
            assert touches


def test_caro_wei_bound_holds_for_every_greedy_output():
    rng = np.random.default_rng(33)
    for trial in range(300):
        n = int(rng.integers(1, 21))
        conflict = random_graph(rng, n, float(rng.random()))
        bound = 0.0
        largest = 0
        for node in range(n):
            degree = int(conflict[node].sum())
            bound = bound + 1.0 / (degree + 1)
            largest = max(largest, degree)
        size = len(greedy_mis_ordered(conflict)["nodes"])
        assert size >= bound - 1e-12
        assert bound >= n / (largest + 1) - 1e-12


def test_greedy_is_not_exact_in_general():
    conflict = core.build_conflict_matrix(core.pairwise_differences(AUDIT_REPORTS), AUDIT_THETA)
    greedy = greedy_mis_ordered(conflict)
    exact = exact_mis(conflict)
    assert greedy["nodes"] == [1, 2, 7]
    assert exact == [0, 3, 6, 8]
    assert is_independent_set(conflict, exact)
    assert len(exact) > len(greedy["nodes"])
