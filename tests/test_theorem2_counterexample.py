from theory import checks


def test_theorem2_bound_fails_below_the_detection_floor():
    base = checks.literal_base()
    rows = checks.attack_bound_rows(base, 5, [0.1])
    assert len(rows) == 15
    total = 0.0
    for row in rows:
        total = total + row["trust_end"]
    assert 0.55 < total / len(rows) < 0.7
    for row in rows:
        assert row["theorem2_domain"] == "valid"
        assert 2 <= row["theorem2_bound"] <= 5
        assert not row["detected"]
        assert row["censored_at"] == 40
        assert row["theorem2_violated"]
        assert row["trust_end"] > base["tau"]
        assert row["delta"] - row["epsilon_bar"] < row["floor_K_ln_1_over_tau"]


def test_theorem2_bound_holds_above_the_floor():
    base = checks.literal_base()
    for row in checks.attack_bound_rows(base, 3, [3.0]):
        assert row["detected"]
        assert not row["theorem2_violated"]
