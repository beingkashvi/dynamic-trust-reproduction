import csv
import math
import os
from fractions import Fraction

import numpy as np
import pytest

from dtd import core, mis
from theory_published import claims, model, monte_carlo


def test_eq3_literal_relative_change_is_constant_in_t():
    result = claims.definition4()
    for row in result["rows"]:
        assert row["relative"] == pytest.approx(result["constant"], rel=1e-9)
    assert result["rows"][0]["claimed"] / result["rows"][4]["claimed"] == pytest.approx(10000.0)


def test_eq3_form_appears_only_when_k_scales_with_t():
    result = claims.definition4()
    last = result["rows"][4]
    assert abs(last["scaled"]) == pytest.approx(last["claimed"], rel=1e-3)
    assert abs(last["averaged"]) != pytest.approx(last["claimed"], rel=0.5)


def test_fixed_k_flags_an_honest_cumulative_node_in_finite_time():
    assert claims.definition4()["honest_flag_round"] == pytest.approx(491.91, abs=0.01)


def test_eq4_fails_at_400_rounds_with_fixed_k():
    rows = claims.equation4()["rows"]
    assert rows[1]["actual"] == 2
    assert rows[1]["claimed"] == 8
    assert rows[1]["honest_flagged"] is False


def test_static_ttd_falls_with_history_for_fixed_k_and_rises_for_scaled_k():
    rows = claims.equation4()["history"]
    fixed = []
    scaled = []
    for row in rows:
        fixed.append(row["fixed"])
        scaled.append(row["scaled"])
    assert fixed == sorted(fixed, reverse=True)
    assert scaled == sorted(scaled)
    assert fixed[0] > fixed[-1]
    assert scaled[0] < scaled[-1]


def test_eq6_rhs_below_one_at_alpha_base_and_true_trust_is_not_geometric():
    result = claims.property1()
    assert result["rows"][0]["rhs"] < 1.0
    assert result["never"] is None
    assert result["floor_trust"] > claims.TAU
    assert result["implied"] != pytest.approx(result["actual"], abs=0.1)


def test_eq7_vacuous_on_bounded_range():
    assert claims.property2()["everyone_flagged_satisfies"] is True


def test_eq7_fixed_c_fails_for_unbounded_gamma():
    result = claims.property2()
    assert result["limit_weight"] > model.threshold_weight(claims.K_AEWMA, claims.TAU)
    assert result["rows"][-1]["flagged"] is True
    assert result["rows"][0]["flagged"] is False


def test_eq8_breaks_after_one_later_honest_deviation():
    result = claims.property3()
    assert result["rounds"] == 4
    assert result["distance"] > 0.5


def test_theorem1_two_point_counterexample_is_exact():
    result = claims.theorem1()
    assert result["mean_d"] == 2
    assert result["limit"] == Fraction(7, 4)
    assert result["enumerated"] == result["recursion_12"]
    assert result["gap"] < 1e-12


def test_theorem1_initial_state_weight_is_not_zero_at_finite_horizon():
    result = claims.theorem1()
    assert result["weight_total"] == Fraction(47, 50)
    assert result["initial_weight"] == Fraction(3, 50)
    assert result["weight_total"] + result["initial_weight"] == 1


def test_theorem1_no_uniform_alpha_min_freezes_a_stationary_pair():
    result = claims.theorem1()
    assert result["frozen_weight"] == pytest.approx(0.8316, abs=0.001)
    assert result["frozen_product"] > 0.16
    assert result["frozen_weight"] + result["frozen_product"] == pytest.approx(1.0)


def test_theorem1_constant_alpha_identity_is_exact():
    result = claims.theorem1()
    assert result["constant_ok"] is True
    assert result["variance"] == [Fraction(1, 7), Fraction(1, 3), Fraction(3, 5), Fraction(1)]


def test_theorem2_counterexamples():
    result = claims.theorem2()
    assert result["low"]["bound"] == 2
    assert result["low"]["flag"] is None
    assert result["low"]["final"] > claims.TAU
    assert result["small"] == {"bound": 2, "actual": 3}
    assert result["paper_delta"]["bound"] == 10
    assert result["paper_delta"]["actual"] == 12
    assert result["paper_raw"]["bound"] == 1
    assert result["paper_raw"]["actual"] == 1
    assert result["increments"][1] < 0.8 * 3.0 * 0.5


def test_eq16_never_exceeds_true_ttd_under_constant_alpha():
    grid = claims.theorem2()["grid"]
    assert grid["below"] == 0
    assert grid["above"] > 0
    assert grid["cases"] == grid["equal"] + grid["above"]


def test_volatility_freeze_blocks_detection_that_static_makes():
    freeze = claims.theorem2()["freeze"]
    assert freeze["outcomes"][0]["first_flag_attacker"] == 1
    assert freeze["outcomes"][3]["first_flag_attacker"] is None
    assert freeze["outcomes"][3]["outlier_flag"] == 1
    assert freeze["static_flag"] == 10
    assert freeze["growing_weight"] <= freeze["limit"]
    assert freeze["limit"] < freeze["target"]


def test_attackers_only_set_keeps_attackers_unflagged_with_honest_majority():
    capture = claims.theorem2()["capture"]
    assert capture["consensus"] == [3, 4]
    assert capture["attacker_flag"] is None
    assert capture["flagged"] == [0, 1, 2]


def test_corrected_bound_has_no_violation():
    corrected = claims.theorem2()["corrected"]
    assert corrected["violations"] == 0
    assert corrected["cases"] == 17936
    assert corrected["exact"] > 0


def test_theorem2_history_length_absent_when_stationary():
    assert claims.theorem2()["history"] == [1, 1, 1]


def test_theorem3_counterexamples():
    result = claims.theorem3()
    assert result["zero"]["aewma"] > 0.0
    assert result["zero"]["static"] == 0.0
    assert result["zero"]["rhs"] == 0.0
    assert result["zero"]["score"] < claims.TAU
    assert result["positive"]["static"] > 0.0
    assert result["positive"]["aewma"] > result["positive"]["rhs"]


def test_theorem3_cumulative_is_not_alpha_one():
    result = claims.theorem3()
    assert result["ewma"] == 2.0
    assert result["cumulative"] == 7.0


def test_theorem3_k_ratio_reverses_the_claimed_suppression_per_round():
    for ratio in claims.theorem3()["ratios"]:
        assert ratio > 16.0


def test_theorem4_example_and_conditional_form():
    result = claims.theorem4()
    assert result["example"] == 4
    assert result["example_true"] == 4
    assert result["grid"]["violations"] == 0


def test_theorem4_fails_when_alpha_is_below_base():
    rows = claims.theorem4()["alpha_rows"]
    assert rows[0]["actual"] <= rows[0]["bound"]
    assert rows[1]["actual"] == 11
    assert rows[2]["actual"] == 8
    assert rows[1]["bound"] == 4


def test_theorem4_domain_boundaries():
    result = claims.theorem4()
    domain = result["domain"]
    assert domain["negative"] is not None
    assert domain["zero"] is not None
    assert domain["small"] == -1
    assert domain["one"] is not None
    assert domain["zero_alpha"] is not None
    assert domain["negative_rounds"] == 3
    assert result["set_change"] > 0.8
    assert result["observed_above"] is True


def test_proposition1_exhaustive_and_boundary():
    result = claims.proposition1()
    assert result["cases"] == 917
    assert result["failures"] == 0
    assert result["maximum_failures"] == 0
    assert result["boundary"] == [0, 1]
    assert result["outside"] == [3, 4]


def test_greedy_guarantees_exhaustive_to_six():
    result = claims.greedy_guarantees(6)
    for row in result["rows"]:
        assert row["caro"] == 0
        assert row["ratio"] == 0
        assert row["ratio_edgeless"] == 1
        assert row["not_maximal"] == 0


def test_complexity_counts_are_exact_quadratics():
    result = claims.complexity()
    for row in result["rows"]:
        n = row["n"]
        assert row["pairs"] == n * (n - 1) // 2
        assert row["empty_ops"] == 3 * n * n
        assert row["complete_ops"] == 2 * n * n + n
        assert row["empty_picks"] == n
        assert row["complete_picks"] == 1
    assert result["running"] == result["summed"]


def test_stated_arithmetic():
    result = claims.arithmetic()
    assert result["half_life"] == pytest.approx(0.43, abs=0.001)
    assert result["halved"] == pytest.approx(0.4)
    assert result["below"] == pytest.approx(0.1)
    assert result["rounds_audit"] == 4200
    assert result["gas_edges"] == 2346500
    assert result["single_flag"] == pytest.approx(0.0588, abs=0.0001)
    assert result["raw_gamma"] == pytest.approx(134.6, abs=0.1)


def test_noise_free_ttd_formula_values():
    result = claims.ttd_table()
    expected = [[1, 12, 8], [2, 14, 8], [2, 16, 8]]
    for index in range(3):
        row = result["rows"][index]
        assert [row["raw"], row["normalized"], row["static"]] == expected[index]
    assert result["crossing"] == pytest.approx(0.351, abs=0.001)


def test_model_matches_frozen_core_on_random_rounds():
    rng = np.random.default_rng(6)
    for trial in range(50):
        n = int(rng.integers(2, 25))
        reports = rng.normal(0.0, 1.0, n)
        assert model.population_sigma(reports.tolist()) == pytest.approx(core.compute_volatility(reports), rel=1e-12)
        assert model.alpha_of(0.7, 0.8, 1.3) == core.compute_alpha(0.7, 0.8, 1.3)
        weights = np.abs(rng.normal(0.0, 1.0, (n, n)))
        weights = (weights + weights.T) / 2.0
        np.fill_diagonal(weights, 0.0)
        np.testing.assert_allclose(np.array(model.aewma_step(weights.tolist(), reports.tolist(), 0.3)), core.update_aewma_weights(weights, reports, 0.3))
        np.testing.assert_allclose(np.array(model.cumulative_step(weights.tolist(), reports.tolist())), core.update_static_sums(weights, reports))
        graph = weights >= 0.8
        np.fill_diagonal(graph, False)
        assert model.greedy_min_degree(graph.tolist()) == sorted(mis.greedy_mis_reference(graph))
        assert model.greedy_min_degree(graph.tolist()) == sorted(mis.greedy_mis(graph))
        consensus = model.greedy_min_degree(graph.tolist())
        frozen = core.average_weights_literal(weights, consensus)
        for node in range(n):
            assert model.average_to_set(weights.tolist(), node, consensus) == pytest.approx(frozen[node])


def frozen_trust_after(rounds, alpha_base, beta, K, theta):
    n = len(rounds[0])
    weights = np.zeros((n, n))
    for reports in rounds:
        alpha = core.compute_alpha(core.compute_volatility(reports), alpha_base, beta)
        weights = core.update_aewma_weights(weights, reports, alpha)
    graph = weights >= theta
    np.fill_diagonal(graph, False)
    consensus = sorted(mis.greedy_mis_reference(graph))
    return {"consensus": consensus, "trust": np.exp(-core.average_weights_literal(weights, consensus) / K)}


def test_counterexamples_replay_through_frozen_core():
    single = frozen_trust_after([[0.0, 0.0, 4.0]], claims.ALPHA_BASE, claims.BETA_TABLE, claims.K_AEWMA, 0.5)
    assert single["consensus"] == [0, 1]
    assert single["trust"][2] < claims.TAU
    low = frozen_trust_after([[0.0, 0.0, 0.0, 0.0, 1.0]] * 200, claims.ALPHA_BASE, claims.BETA_TABLE, claims.K_AEWMA, 0.5)
    assert low["trust"][4] > claims.TAU
    capture = frozen_trust_after([[-2.0, 0.0, 2.0, 10.0, 10.0]] * 30, claims.ALPHA_BASE, claims.BETA_TABLE, claims.K_AEWMA, 1.0)
    assert capture["consensus"] == [3, 4]
    assert capture["trust"][3] == 1.0
    assert capture["trust"][0] < claims.TAU
    freeze = frozen_trust_after([[0.0, 0.0, 0.0, 3.0, 10000.0]] * 40, claims.ALPHA_BASE, claims.BETA_TABLE, claims.K_AEWMA, 0.5)
    assert freeze["trust"][3] > claims.TAU
    assert freeze["trust"][4] < claims.TAU


def test_monte_carlo_helpers_are_seed_deterministic():
    first = monte_carlo.pair_bias(5, 1.0, claims.SIGMA_NOISE, 20000, 7)
    second = monte_carlo.pair_bias(5, 1.0, claims.SIGMA_NOISE, 20000, 7)
    assert first == second


def test_quadrature_mean_is_the_half_normal_mean():
    result = monte_carlo.quadrature_n2(1.0, claims.SIGMA_NOISE, 20000)
    assert result["mu"] == pytest.approx(claims.MU_D, rel=1e-6)
    assert result["relative_bias_pct"] < 0.0


def test_verdict_matrix_is_complete_and_uses_defined_verdicts():
    allowed = ["PROVEN AS STATED", "VALID WITH ADDITIONAL ASSUMPTIONS", "INCOMPLETE OR UNSUPPORTED PROOF", "COUNTEREXAMPLE FOUND", "EMPIRICALLY CONSISTENT BUT NOT PROVEN", "NOT VERIFIABLE FROM THE PUBLISHED SPECIFICATION"]
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "reports", "published", "THEOREM_VERDICT_MATRIX.csv")
    with open(path, newline="") as handle:
        rows = list(csv.DictReader(handle))
    names = []
    for row in rows:
        names.append(row["claim_id"])
        assert row["final_status"] in allowed
        assert row["proof_verdict"] in allowed
        assert row["journal_location"] != ""
        test_name = row["test_path"].split("::")[1]
        assert test_name in globals()
    assert len(names) == len(set(names))
    for required in ["D4-EQ3", "P1-AEWMA", "P2-EXISTENTIAL", "P3-PERNODE", "T1", "T2-LOWDELTA", "T3", "T4", "PROP1", "TIME-ROUND", "EQ20"]:
        assert required in names


def test_smallest_greedy_shortfall_example():
    graph = claims.graph_from_mask(6, 926)
    edges = []
    for i in range(6):
        for j in range(i + 1, 6):
            if graph[i][j]:
                edges.append([i, j])
    assert edges == [[0, 2], [0, 3], [0, 4], [0, 5], [1, 4], [1, 5], [2, 3]]
    assert model.greedy_min_degree(graph) == [0, 1]
    assert model.maximum_independent_size(graph) == 3
    assert model.is_independent(graph, [2, 4, 5])
