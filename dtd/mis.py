import numpy as np

from dtd.config import ENGINE


def greedy_mis_reference(conflict):
    n = conflict.shape[0]
    alive = []
    for node in range(n):
        alive.append(True)
    chosen = []
    remaining = n
    while remaining > 0:
        best_node = -1
        best_degree = n + 1
        for node in range(n):
            if not alive[node]:
                continue
            degree = 0
            for other in range(n):
                if alive[other] and conflict[node, other]:
                    degree = degree + 1
            if degree < best_degree:
                best_degree = degree
                best_node = node
        chosen.append(best_node)
        alive[best_node] = False
        remaining = remaining - 1
        for other in range(n):
            if alive[other] and conflict[best_node, other]:
                alive[other] = False
                remaining = remaining - 1
    chosen.sort()
    return chosen


def greedy_mis_fast(conflict):
    n = conflict.shape[0]
    alive = np.ones(n, dtype=bool)
    chosen = []
    while alive.any():
        degrees = conflict[:, alive].sum(axis=1)
        in_degrees = conflict[alive, :].sum(axis=0)
        isolated = np.logical_and(alive, np.logical_and(degrees == 0, in_degrees == 0))
        if isolated.any():
            for node in np.nonzero(isolated)[0]:
                chosen.append(int(node))
            alive[isolated] = False
            continue
        degrees[np.logical_not(alive)] = n + 1
        best_node = int(np.argmin(degrees))
        chosen.append(best_node)
        alive[best_node] = False
        alive[conflict[best_node]] = False
    chosen.sort()
    return chosen


def greedy_mis(conflict):
    if ENGINE["fast"]:
        return greedy_mis_fast(conflict)
    return greedy_mis_reference(conflict)


def greedy_mis_ordered(conflict):
    n = conflict.shape[0]
    adjacency = np.logical_or(conflict, conflict.T)
    np.fill_diagonal(adjacency, False)
    alive = np.ones(n, dtype=bool)
    order = []
    while alive.any():
        degrees = adjacency[:, alive].sum(axis=1)
        degrees[np.logical_not(alive)] = n + 1
        best_node = int(np.argmin(degrees))
        order.append(best_node)
        alive[best_node] = False
        alive[adjacency[best_node]] = False
    nodes = []
    for node in order:
        nodes.append(node)
    nodes.sort()
    result = {}
    result["nodes"] = nodes
    result["order"] = order
    return result


def neighbour_masks(conflict):
    n = conflict.shape[0]
    masks = []
    for node in range(n):
        mask = 0
        for other in range(n):
            if other != node and (conflict[node, other] or conflict[other, node]):
                mask = mask | (1 << other)
        masks.append(mask)
    return masks


def lowest_node(mask):
    return (mask & (-mask)).bit_length() - 1


def count_bits(mask):
    return bin(mask).count("1")


def mask_to_nodes(mask):
    nodes = []
    while mask:
        node = lowest_node(mask)
        nodes.append(node)
        mask = mask & (mask - 1)
    return nodes


def isolated_in(candidates, masks):
    isolated = 0
    remaining = candidates
    while remaining:
        node = lowest_node(remaining)
        remaining = remaining & (remaining - 1)
        if masks[node] & candidates == 0:
            isolated = isolated | (1 << node)
    return isolated


def clique_cover_bound(candidates, masks):
    count = 0
    remaining = candidates
    while remaining:
        node = lowest_node(remaining)
        remaining = remaining & ~(1 << node)
        joinable = remaining & masks[node]
        while joinable:
            member = lowest_node(joinable)
            remaining = remaining & ~(1 << member)
            joinable = joinable & masks[member]
        count = count + 1
    return count


def highest_degree_node(candidates, masks):
    best_node = -1
    best_degree = -1
    remaining = candidates
    while remaining:
        node = lowest_node(remaining)
        remaining = remaining & (remaining - 1)
        degree = count_bits(masks[node] & candidates)
        if degree > best_degree:
            best_degree = degree
            best_node = node
    return best_node


def size_search(state, chosen_size, candidates):
    state["calls"] = state["calls"] + 1
    if state["calls"] > state["budget"]:
        state["exhausted"] = True
        return
    forced = isolated_in(candidates, state["masks"])
    chosen_size = chosen_size + count_bits(forced)
    candidates = candidates & ~forced
    if candidates == 0:
        if chosen_size > state["best"]:
            state["best"] = chosen_size
        return
    if chosen_size + clique_cover_bound(candidates, state["masks"]) <= state["best"]:
        return
    node = highest_degree_node(candidates, state["masks"])
    rest = candidates & ~(1 << node)
    size_search(state, chosen_size + 1, rest & ~state["masks"][node])
    if state["exhausted"]:
        return
    size_search(state, chosen_size, rest)


def first_set_search(state, chosen, chosen_size, candidates):
    state["calls"] = state["calls"] + 1
    if state["calls"] > state["budget"]:
        state["exhausted"] = True
        return
    forced = isolated_in(candidates, state["masks"])
    chosen = chosen | forced
    chosen_size = chosen_size + count_bits(forced)
    candidates = candidates & ~forced
    if candidates == 0:
        if chosen_size == state["target"]:
            state["found"] = chosen
        return
    if chosen_size + clique_cover_bound(candidates, state["masks"]) < state["target"]:
        return
    node = lowest_node(candidates)
    rest = candidates & ~(1 << node)
    first_set_search(state, chosen | (1 << node), chosen_size + 1, rest & ~state["masks"][node])
    if state["found"] is not None or state["exhausted"]:
        return
    first_set_search(state, chosen, chosen_size, rest)


def exact_mis_search(conflict, budget):
    n = conflict.shape[0]
    result = {}
    result["nodes"] = []
    result["certified"] = True
    result["calls"] = 0
    if n == 0:
        return result
    masks = neighbour_masks(conflict)
    everyone = (1 << n) - 1
    state = {}
    state["masks"] = masks
    state["budget"] = budget
    state["calls"] = 0
    state["exhausted"] = False
    state["best"] = len(greedy_mis_fast(conflict))
    size_search(state, 0, everyone)
    if state["exhausted"]:
        result["nodes"] = greedy_mis_fast(conflict)
        result["certified"] = False
        result["calls"] = state["calls"]
        return result
    state["target"] = state["best"]
    state["found"] = None
    state["calls"] = 0
    first_set_search(state, 0, 0, everyone)
    result["calls"] = state["calls"]
    if state["found"] is None:
        result["nodes"] = greedy_mis_fast(conflict)
        result["certified"] = False
        return result
    result["nodes"] = mask_to_nodes(state["found"])
    return result


EXACT_BUDGET = {"calls": 2000000}


def exact_mis(conflict):
    return exact_mis_search(conflict, EXACT_BUDGET["calls"])["nodes"]


def brute_force_mis(conflict):
    n = conflict.shape[0]
    if n > 14:
        raise ValueError("brute_force_mis is only meant for graphs with at most 14 nodes")
    best = []
    for mask in range(1 << n):
        members = []
        for node in range(n):
            if mask & (1 << node):
                members.append(node)
        if len(members) < len(best) or not is_independent_set(conflict, members):
            continue
        if len(members) > len(best) or members < best:
            best = members
    return best


def select_mis(conflict, solver):
    if solver == "greedy":
        return greedy_mis(conflict)
    if solver == "exact":
        return exact_mis(conflict)
    raise ValueError("unknown mis_solver: " + str(solver))


def is_independent_set(conflict, node_set):
    for a in node_set:
        for b in node_set:
            if a != b and conflict[a, b]:
                return False
    return True


def exact_mis_size(conflict):
    n = conflict.shape[0]
    if n > 12:
        raise ValueError("exact_mis_size is only meant for graphs with at most 12 nodes")
    best = 0
    for mask in range(1 << n):
        members = []
        for node in range(n):
            if mask & (1 << node):
                members.append(node)
        if len(members) > best and is_independent_set(conflict, members):
            best = len(members)
    return best
