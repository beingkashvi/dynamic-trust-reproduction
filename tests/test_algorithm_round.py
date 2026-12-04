import itertools
import math

import numpy as np
import pytest

from dtd.config import profile_params
from dtd.simulation import run_engine

ROUND_0 = [10.0, 10.1, 9.95, 10.05, 10.02]
ROUND_1 = [10.0, 10.08, 9.97, 13.0, 10.01]


def literal_params():
    params = profile_params("paper_literal")
    params["N"] = 5
    params["T"] = 2
    params["K"] = 0.1
    params["theta"] = 0.3
    params["lambda_penalty"] = 10.0
    params["carry_forward_rounds"] = 0
    return params


def population_std(values):
    mean = 0.0
    for value in values:
        mean = mean + value
    mean = mean / len(values)
    total = 0.0
    for value in values:
        total = total + (value - mean) ** 2
    return math.sqrt(total / len(values))


def hand_round(previous, reports, params):
    n = len(reports)
    sigma = population_std(reports)
    alpha = params["alpha_base"] / (1.0 + params["beta"] * sigma)
    weights = []
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(0.0)
            else:
                row.append((1.0 - alpha) * previous[i][j] + alpha * abs(reports[i] - reports[j]))
        weights.append(row)
    best = []
    for size in range(n, 0, -1):
        for members in itertools.combinations(range(n), size):
            independent = True
            for pair in itertools.combinations(members, 2):
                if weights[pair[0]][pair[1]] >= params["theta"]:
                    independent = False
            if independent:
                best = list(members)
                break
        if len(best) > 0:
            break
    trust = []
    averages = []
    for i in range(n):
        total = 0.0
        for j in best:
            total = total + weights[i][j]
        averages.append(total / len(best))
        trust.append(math.exp(-averages[i] / params["K"]))
    selected = []
    for j in best:
        selected.append(reports[j])
    selected.sort()
    middle = len(selected) // 2
    if len(selected) % 2 == 1:
        median = selected[middle]
    else:
        median = 0.5 * (selected[middle - 1] + selected[middle])
    output = {}
    output["sigma"] = sigma
    output["alpha"] = alpha
    output["weights"] = weights
    output["consensus_set"] = best
    output["averages"] = averages
    output["trust"] = trust
    output["median"] = median
    return output


def run_two_rounds(params):
    reports = np.array([ROUND_0, ROUND_1])
    available = np.ones((2, 5), dtype=bool)
    return run_engine(reports, available, params, "aewma")


def test_every_algorithm1_line_matches_hand_calculation():
    params = literal_params()
    zero = []
    for i in range(5):
        zero.append([0.0, 0.0, 0.0, 0.0, 0.0])
    first = hand_round(zero, ROUND_0, params)
    second = hand_round(first["weights"], ROUND_1, params)
    result = run_two_rounds(params)

    assert result["sigma"][1] == pytest.approx(second["sigma"], rel=1e-12)
    assert result["alpha"][1] == pytest.approx(second["alpha"], rel=1e-12)
    assert result["consensus_sets"][0] == first["consensus_set"]
    assert result["consensus_sets"][1] == second["consensus_set"]
    assert result["consensus_sets"][1] == [0, 1, 2, 4]
    for i in range(5):
        assert result["trust"][1, i] == pytest.approx(second["trust"][i], rel=1e-12)
    assert result["consensus"][1] == pytest.approx(second["median"], rel=1e-12)
    assert second["median"] == pytest.approx(0.5 * (10.0 + 10.01))

    expected_stake = 1.0
    for t in range(2):
        rounds = [first, second]
        if rounds[t]["trust"][3] < params["tau"]:
            expected_stake = expected_stake - expected_stake * (1.0 - math.exp(-params["lambda_penalty"] * rounds[t]["averages"][3]))
    assert result["flagged"][1, 3]
    assert not result["flagged"][0, 3]
    for i in [0, 1, 2, 4]:
        assert not result["flagged"][1, i]
    assert result["stake"][1, 3] == pytest.approx(expected_stake, rel=1e-12)
    assert result["stake"][1, 0] == 1.0


def test_trust_uses_new_weights_and_new_consensus_set_in_same_round():
    params = literal_params()
    result = run_two_rounds(params)
    assert result["trust"][0, 3] > params["tau"]
    assert result["trust"][1, 3] < params["tau"]
    assert 3 in result["consensus_sets"][0]
    assert 3 not in result["consensus_sets"][1]


def test_flag_threshold_is_strict():
    params = literal_params()
    result = run_two_rounds(params)
    params["tau"] = float(result["trust"][1, 3])
    again = run_two_rounds(params)
    assert again["trust"][1, 3] == params["tau"]
    assert not again["flagged"][1, 3]
    assert again["stake"][1, 3] == 1.0


def test_repeat_slashing_uses_current_stake():
    params = literal_params()
    params["T"] = 3
    reports = np.array([ROUND_0, ROUND_1, ROUND_1])
    result = run_engine(reports, np.ones((3, 5), dtype=bool), params, "aewma")
    assert result["flagged"][1, 3] and result["flagged"][2, 3]
    averages = -params["K"] * math.log(result["trust"][2, 3])
    expected = result["stake"][1, 3] * math.exp(-params["lambda_penalty"] * averages)
    assert result["stake"][2, 3] == pytest.approx(expected, rel=1e-9)
    assert result["stake"][2, 3] < result["stake"][1, 3]
    assert result["stake"][2, 3] >= 0.0


def test_median_of_even_consensus_set():
    params = literal_params()
    result = run_two_rounds(params)
    assert len(result["consensus_sets"][1]) % 2 == 0
    assert result["consensus"][1] == pytest.approx(10.005)


def test_initial_weights_are_zero_and_first_round_is_round_zero():
    params = literal_params()
    result = run_two_rounds(params)
    sigma = population_std(ROUND_0)
    alpha = params["alpha_base"] / (1.0 + sigma)
    assert result["alpha"][0] == pytest.approx(alpha, rel=1e-12)
    expected = math.exp(-(alpha * (abs(10.0 - 10.1) + abs(10.0 - 9.95) + abs(10.0 - 10.05) + abs(10.0 - 10.02)) / 5.0) / params["K"])
    assert result["trust"][0, 0] == pytest.approx(expected, rel=1e-12)


def test_population_std_examples():
    assert population_std([1.0, 3.0]) == 1.0
    from dtd import core
    assert core.compute_volatility([1.0, 3.0]) == 1.0
    assert core.compute_volatility([5.0]) == 0.0
    assert core.compute_alpha(0.0, 0.8, 1.0) == 0.8
    assert core.compute_alpha(0.0, 0.8, 0.0) == 0.8
    assert core.compute_alpha(1e12, 0.8, 1.0) < 1e-11
    assert core.compute_alpha(3.0, 0.8, 0.0) == 0.8
