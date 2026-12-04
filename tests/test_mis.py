import numpy as np

from dtd.mis import exact_mis_size, greedy_mis, is_independent_set


def graph_from_edges(n, edges):
    conflict = np.zeros((n, n), dtype=bool)
    for edge in edges:
        conflict[edge[0], edge[1]] = True
        conflict[edge[1], edge[0]] = True
    return conflict


def test_path_graph():
    conflict = graph_from_edges(4, [[0, 1], [1, 2], [2, 3]])
    assert greedy_mis(conflict) == [0, 2]


def test_complete_bipartite():
    edges = []
    for left in [0, 1, 2]:
        for right in [3, 4]:
            edges.append([left, right])
    conflict = graph_from_edges(5, edges)
    assert greedy_mis(conflict) == [0, 1, 2]


def test_no_conflicts_and_complete_graph():
    empty = np.zeros((5, 5), dtype=bool)
    assert greedy_mis(empty) == [0, 1, 2, 3, 4]
    complete = np.ones((5, 5), dtype=bool)
    np.fill_diagonal(complete, False)
    assert greedy_mis(complete) == [0]


def test_is_independent_set():
    conflict = graph_from_edges(4, [[0, 1], [1, 2], [2, 3]])
    assert is_independent_set(conflict, [0, 2])
    assert not is_independent_set(conflict, [0, 1])


def test_random_graphs_against_exact():
    rng = np.random.default_rng(123)
    for trial in range(30):
        n = int(rng.integers(8, 13))
        conflict = np.zeros((n, n), dtype=bool)
        for i in range(n):
            for j in range(i + 1, n):
                if rng.random() < 0.3:
                    conflict[i, j] = True
                    conflict[j, i] = True
        greedy = greedy_mis(conflict)
        assert is_independent_set(conflict, greedy)
        assert len(greedy) <= exact_mis_size(conflict)
