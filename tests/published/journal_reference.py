import math


def population_sd(values):
    total = 0.0
    for value in values:
        total = total + value
    mean = total / len(values)
    squares = 0.0
    for value in values:
        squares = squares + (value - mean) * (value - mean)
    return math.sqrt(squares / len(values))


def median_of(values):
    ordered = []
    for value in values:
        ordered.append(value)
    ordered.sort()
    middle = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2.0


def mean_of(values):
    total = 0.0
    for value in values:
        total = total + value
    return total / len(values)


def zero_matrix(n):
    rows = []
    for i in range(n):
        row = []
        for j in range(n):
            row.append(0.0)
        rows.append(row)
    return rows


def greedy_reference(edges, n):
    alive = []
    for node in range(n):
        alive.append(True)
    order = []
    left = n
    while left > 0:
        best = -1
        best_degree = n + 1
        for node in range(n):
            if not alive[node]:
                continue
            degree = 0
            for other in range(n):
                if other != node and alive[other] and edges[node][other]:
                    degree = degree + 1
            if degree < best_degree:
                best_degree = degree
                best = node
        order.append(best)
        alive[best] = False
        left = left - 1
        for other in range(n):
            if alive[other] and edges[best][other]:
                alive[other] = False
                left = left - 1
    return order


def reference_run(reports, setting):
    n = len(reports[0])
    weights = zero_matrix(n)
    stake = []
    slashed = []
    for node in range(n):
        stake.append(setting["initial_stake"])
        slashed.append(False)
    if setting["method"] == "aewma":
        K = setting["K_aewma"]
    elif setting["method"] == "static":
        K = setting["K_static"]
    else:
        K = setting["K_aewma"]
    if setting["lambda_rule"] == "inverse_k":
        rate = 1.0 / K
    else:
        rate = 1.0
    sigma_history = []
    rounds = []
    for t in range(len(reports)):
        x = reports[t]
        sigma = population_sd(x)
        sigma_history.append(sigma)
        if setting["calibration_source"] == "independent":
            sigma_normal = setting["sigma_normal"]
        else:
            window = []
            for position in range(min(t, setting["sigma_normal_rounds"] - 1) + 1):
                window.append(sigma_history[position])
            if setting["sigma_normal_statistic"] == "median":
                sigma_normal = median_of(window)
            else:
                sigma_normal = mean_of(window)
        if setting["beta_mode"] == "raw":
            beta = setting["beta_value"]
        else:
            beta = setting["beta_value"] / sigma_normal
        alpha = setting["alpha_base"] / (1.0 + beta * sigma)

        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                difference = abs(x[i] - x[j])
                if setting["method"] == "aewma":
                    weights[i][j] = (1.0 - alpha) * weights[i][j] + alpha * difference
                else:
                    weights[i][j] = weights[i][j] + difference
        used = zero_matrix(n)
        for i in range(n):
            for j in range(n):
                if setting["method"] == "static_time_averaged":
                    used[i][j] = weights[i][j] / (t + 1)
                else:
                    used[i][j] = weights[i][j]

        theta = setting["theta"]
        if setting["method"] == "static" and setting["theta_policy"] == "k_scaled":
            theta = theta * setting["K_static"] / setting["K_aewma"]
        if setting["method"] == "static" and setting["theta_policy"] == "horizon_scaled":
            theta = theta * (t + 1)

        edges = []
        edge_count = 0
        for i in range(n):
            row = []
            for j in range(n):
                row.append(i != j and used[i][j] >= theta)
            edges.append(row)
        for i in range(n):
            for j in range(i + 1, n):
                if edges[i][j]:
                    edge_count = edge_count + 1

        order = greedy_reference(edges, n)
        members = []
        for node in order:
            members.append(node)
        members.sort()

        averages = []
        for i in range(n):
            total = 0.0
            count = 0
            for j in members:
                if j != i:
                    total = total + used[i][j]
                    count = count + 1
                elif setting["trust_average"] == "literal":
                    count = count + 1
            if count == 0:
                for j in range(n):
                    if j != i:
                        total = total + used[i][j]
                        count = count + 1
            averages.append(total / count)

        trust = []
        flagged = []
        penalty = []
        for i in range(n):
            score = math.exp(-averages[i] / K)
            trust.append(score)
            amount = 0.0
            if score < setting["tau"]:
                flagged.append(True)
                if setting["slash_policy"] == "repeat" or not slashed[i]:
                    amount = stake[i] * (1.0 - math.exp(-rate * averages[i]))
                    stake[i] = stake[i] - amount
                    slashed[i] = True
            else:
                flagged.append(False)
            penalty.append(amount)

        selected_reports = []
        for node in members:
            selected_reports.append(x[node])
        record = {}
        record["sigma"] = sigma
        record["sigma_normal"] = sigma_normal
        record["beta_effective"] = beta
        record["alpha"] = alpha
        record["theta"] = theta
        record["edges"] = edge_count
        record["mis_order"] = order
        record["mis_members"] = members
        record["averages"] = averages
        record["trust"] = trust
        record["flagged"] = flagged
        record["penalty"] = penalty
        stake_copy = []
        for value in stake:
            stake_copy.append(value)
        record["stake"] = stake_copy
        record["consensus"] = median_of(selected_reports)
        rounds.append(record)
    return rounds
