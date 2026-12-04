import math

import numpy as np
import pytest

from theory import checks


def test_eq14_unrolled_expansion_equals_recursion():
    for row in checks.eq14_rows(3):
        assert row["abs_difference"] < 1e-12
        assert row["coefficients_plus_remainder"] == pytest.approx(1.0, abs=1e-12)
        if row["rounds"] <= 5:
            assert row["coefficient_sum"] < 1.0


def test_half_life_formula_matches_decay_trace():
    for row in checks.halflife_rows():
        assert row["abs_difference"] < 1e-12
    first = checks.halflife_rows()[0]
    assert first["alpha"] == 0.8
    assert first["formula_half_life"] == pytest.approx(0.4307, abs=1e-4)


def test_eq3_literal_eq2_change_does_not_shrink_with_history():
    base = checks.literal_base()
    rows = checks.eq3_rows(base, 3)
    values = {}
    for row in rows:
        values[row["method"] + "|" + str(row["history_rounds"])] = row["log_trust_drop_mean"]
    assert values["static_raw|400"] == pytest.approx(values["static_raw|10"], rel=0.05)
    assert values["static_mean|10"] / values["static_mean|100"] == pytest.approx(10.0, rel=0.15)
    assert values["aewma|400"] == pytest.approx(values["aewma|10"], rel=0.05)


def test_theorem1_constant_alpha_converges_but_adaptive_mixture_does_not():
    constant = checks.stationary_pair_run(0, 1500, 10, checks.THEOREM1_MODES[0])
    assert constant["final_weight"] == pytest.approx(constant["mu_d"], rel=0.25)
    finals = []
    mus = []
    for seed in range(10):
        run = checks.stationary_pair_run(seed, 800, 10, checks.THEOREM1_MODES[3])
        finals.append(run["final_weight"])
        mus.append(run["mu_d"])
    assert np.mean(finals) < 0.8 * np.mean(mus)


def test_eq5_variance_reading_multiplies_variance():
    base = checks.literal_base()
    rows = checks.eq5_rows(base, 2)
    for row in rows:
        if row["gamma_mode"] == "variance":
            assert row["variance_ratio"] == pytest.approx(row["gamma"], rel=1e-9)
        else:
            assert row["variance_ratio"] == pytest.approx(row["gamma"] ** 2, rel=1e-9)


def test_property1_bound_uses_alpha_of_the_switch_round():
    base = checks.literal_base()
    rows = checks.attack_bound_rows(base, 2, [3.0])
    for row in rows:
        assert row["property1_domain"] == "valid"
        assert row["alpha_switch"] < 0.5
        expected = math.log(base["tau"] / row["trust_pre"]) / math.log(1.0 - row["alpha_switch"])
        assert row["property1_bound"] == pytest.approx(expected)
        assert row["delay"] == 1
        assert not row["property1_violated_eps0"]


def test_complexity_state_is_one_float_per_ordered_pair():
    base = checks.literal_base()
    for row in checks.complexity_rows(base, [10, 30], 3):
        assert row["state_bytes_per_edge_aewma"] == 8.0
        assert row["edges"] == row["N"] * (row["N"] - 1) // 2
