import math
from fractions import Fraction


def population_sigma(reports):
    total = 0.0
    for value in reports:
        total = total + value
    mean = total / len(reports)
    squares = 0.0
    for value in reports:
        squares = squares + (value - mean) * (value - mean)
    return math.sqrt(squares / len(reports))


def alpha_of(sigma, alpha_base, beta):
    return alpha_base / (1 + beta * sigma)


def zero_weights(n):
    weights = []
    for i in range(n):
        row = []
        for j in range(n):
            row.append(0.0)
        weights.append(row)
    return weights


def aewma_step(weights, reports, alpha):
    n = len(reports)
    updated = zero_weights(n)
    for i in range(n):
        for j in range(n):
            if i != j:
                updated[i][j] = (1 - alpha) * weights[i][j] + alpha * abs(reports[i] - reports[j])
    return updated


def cumulative_step(weights, reports):
    n = len(reports)
    updated = zero_weights(n)
    for i in range(n):
        for j in range(n):
            if i != j:
                updated[i][j] = weights[i][j] + abs(reports[i] - reports[j])
    return updated


def conflict_graph(weights, theta):
    n = len(weights)
    graph = []
    for i in range(n):
        row = []
        for j in range(n):
            row.append(i != j and weights[i][j] >= theta)
        graph.append(row)
    return graph


def greedy_min_degree(graph):
    return greedy_counted(graph)["chosen"]


def greedy_counted(graph):
    n = len(graph)
    degree = []
    alive = []
    operations = 0
    for i in range(n):
        count = 0
        for j in range(n):
            operations = operations + 1
            if graph[i][j]:
                count = count + 1
        degree.append(count)
        alive.append(True)
    chosen = []
    remaining = n
    picks = 0
    while remaining > 0:
        best = -1
        best_degree = n + 1
        for i in range(n):
            operations = operations + 1
            if alive[i] and degree[i] < best_degree:
                best = i
                best_degree = degree[i]
        chosen.append(best)
        picks = picks + 1
        removed = [best]
        for j in range(n):
            if alive[j] and graph[best][j]:
                removed.append(j)
        for node in removed:
            alive[node] = False
            remaining = remaining - 1
            for j in range(n):
                operations = operations + 1
                if alive[j] and graph[node][j]:
                    degree[j] = degree[j] - 1
    chosen.sort()
    return {"chosen": chosen, "operations": operations, "picks": picks}


def maximum_independent_size(graph):
    n = len(graph)
    masks = []
    for i in range(n):
        mask = 0
        for j in range(n):
            if graph[i][j]:
                mask = mask | (1 << j)
        masks.append(mask)
    return largest_from((1 << n) - 1, masks)


def largest_from(available, masks):
    if available == 0:
        return 0
    node = 0
    while not (available >> node) & 1:
        node = node + 1
    without = largest_from(available & ~(1 << node), masks)
    with_node = 1 + largest_from(available & ~(1 << node) & ~masks[node], masks)
    if with_node > without:
        return with_node
    return without


def is_independent(graph, nodes):
    for i in nodes:
        for j in nodes:
            if graph[i][j]:
                return False
    return True


def is_maximal(graph, nodes):
    n = len(graph)
    for i in range(n):
        if i in nodes:
            continue
        blocked = False
        for j in nodes:
            if graph[i][j]:
                blocked = True
        if not blocked:
            return False
    return True


def average_to_set(weights, node, consensus):
    total = 0.0
    for other in consensus:
        total = total + weights[node][other]
    return total / len(consensus)


def trust_of(average, K):
    return math.exp(-average / K)


def threshold_weight(K, tau):
    return -K * math.log(tau)


def simulate(report_rounds, method, alpha_base, beta, K, theta, tau):
    n = len(report_rounds[0])
    weights = zero_weights(n)
    history = []
    for reports in report_rounds:
        sigma = population_sigma(reports)
        alpha = None
        if method == "aewma":
            alpha = alpha_of(sigma, alpha_base, beta)
            weights = aewma_step(weights, reports, alpha)
        else:
            weights = cumulative_step(weights, reports)
        graph = conflict_graph(weights, theta)
        consensus = greedy_min_degree(graph)
        averages = []
        scores = []
        flagged = []
        for node in range(n):
            average = average_to_set(weights, node, consensus)
            averages.append(average)
            score = trust_of(average, K)
            scores.append(score)
            if score < tau:
                flagged.append(node)
        history.append({"sigma": sigma, "alpha": alpha, "consensus": consensus, "averages": averages, "scores": scores, "flagged": flagged, "weights": weights})
    return history


def first_flag_round(history, node):
    for index in range(len(history)):
        if node in history[index]["flagged"]:
            return index + 1
    return None


def constant_alpha_ttd(delta, start, alpha, K, tau, limit):
    target = threshold_weight(K, tau)
    weight = start
    for k in range(1, limit + 1):
        weight = (1 - alpha) * weight + alpha * delta
        if weight > target:
            return k
    return None


def eq16_bound(tau, w_pre, K, delta, epsilon_bar, alpha_min):
    return math.ceil((-math.log(tau) - w_pre / K) / ((delta - epsilon_bar) * alpha_min / K))


def crossing_rounds(delta_prime, start, alpha_min, target, strict):
    floor_value = Fraction(delta_prime)
    origin = Fraction(start)
    rate = Fraction(alpha_min)
    goal = Fraction(target)
    if rate <= 0 or rate >= 1:
        raise ValueError("alpha_min must be in (0, 1)")
    if not origin < goal or not goal < floor_value:
        raise ValueError("requires start < target < delta_prime")
    gap = floor_value - goal
    remaining = floor_value - origin
    rounds = 0
    while True:
        rounds = rounds + 1
        remaining = remaining * (1 - rate)
        if remaining < gap:
            return rounds
        if remaining == gap and not strict:
            return rounds


def corrected_ttd_bound(delta_prime, start, alpha_min, K, tau):
    return crossing_rounds(delta_prime, start, alpha_min, threshold_weight(K, tau), True)


def superseded_ceiling_bound(delta_prime, start, alpha_min, K, tau):
    return crossing_rounds(delta_prime, start, alpha_min, threshold_weight(K, tau), False)


def floor_formula_float(delta_prime, start, alpha_min, target):
    return math.floor(math.log((delta_prime - target) / (delta_prime - start)) / math.log(1 - alpha_min)) + 1


def cumulative_ttd(start, delta, target):
    origin = Fraction(start)
    step = Fraction(delta)
    goal = Fraction(target)
    if step <= 0:
        raise ValueError("delta must be positive")
    if origin > goal:
        raise ValueError("start already exceeds target")
    return int((goal - origin) // step) + 1


def eq18_raw(K, epsilon, S_pre, E0, alpha_base):
    return math.log(K * epsilon / (S_pre * E0)) / math.log(1 - alpha_base)


def eq18_bound(K, epsilon, S_pre, E0, alpha_base):
    return math.ceil(eq18_raw(K, epsilon, S_pre, E0, alpha_base))


def recovery_rounds(w_pre, E0, alpha, K, epsilon, limit):
    S_pre = trust_of(w_pre, K)
    excess = E0
    for k in range(0, limit + 1):
        score = trust_of(w_pre + excess, K)
        if abs(score - S_pre) < epsilon:
            return k
        excess = (1 - alpha) * excess
    return None


def mean_absolute_difference(sigma):
    return 2.0 * sigma / math.sqrt(math.pi)
