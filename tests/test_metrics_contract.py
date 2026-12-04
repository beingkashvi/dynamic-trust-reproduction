import numpy as np
import pytest

from dtd.metrics import (
    detection_record,
    detection_summary,
    fpr_end_flagged,
    fpr_ever_flagged,
    fpr_node_rounds,
    kaplan_meier,
    node_recovery,
    paired_difference,
    restricted_mean,
)


def flags(T, n, hits):
    matrix = np.zeros((T, n), dtype=bool)
    for hit in hits:
        matrix[hit[0], hit[1]] = True
    return matrix


def test_detection_in_first_attacked_round_is_one():
    record = detection_record(flags(10, 2, [[5, 1]]), 1, 5, 9)
    assert record["detected"] and record["delay"] == 1 and record["censor_time"] is None
    assert record["at_risk_rounds"] == 5


def test_never_detected_is_censored_not_a_delay():
    record = detection_record(flags(140, 2, []), 1, 100, 139)
    assert not record["detected"]
    assert record["delay"] is None
    assert record["censor_time"] == 40
    assert record["at_risk_rounds"] == 40


def test_detection_on_last_round_and_flags_before_start_ignored():
    record = detection_record(flags(140, 2, [[50, 1], [139, 1]]), 1, 100, 139)
    assert record["delay"] == 40


def test_detection_summary_separates_rate_and_conditional_delay():
    records = [
        {"detected": True, "delay": 2},
        {"detected": False, "delay": None},
        {"detected": True, "delay": 4},
        {"detected": False, "delay": None},
    ]
    summary = detection_summary(records)
    assert summary["detection_rate"] == 50.0
    assert summary["conditional_delay"] == 3.0
    assert detection_summary([])["detection_rate"] is None


def test_fpr_definitions_and_denominators():
    flagged = flags(4, 3, [[1, 0], [2, 0], [3, 1]])
    present = np.ones((4, 3), dtype=bool)
    assert fpr_ever_flagged(flagged, present, [0, 1, 2], 0, 3) == pytest.approx(200.0 / 3.0)
    assert fpr_end_flagged(flagged, present, [0, 1, 2], 3) == pytest.approx(100.0 / 3.0)
    assert fpr_node_rounds(flagged, present, [0, 1, 2], 0, 3) == pytest.approx(100.0 * 3.0 / 12.0)


def test_absent_node_rounds_leave_the_denominator():
    flagged = flags(4, 2, [[1, 0]])
    present = np.ones((4, 2), dtype=bool)
    present[2, 1] = False
    present[3, 1] = False
    assert fpr_node_rounds(flagged, present, [0, 1], 0, 3) == pytest.approx(100.0 / 6.0)
    present[3, 0] = False
    assert fpr_end_flagged(flagged, present, [0, 1], 3) is None


def test_empty_honest_set_and_one_false_flag():
    flagged = flags(3, 2, [[0, 0]])
    present = np.ones((3, 2), dtype=bool)
    assert fpr_node_rounds(flagged, present, [], 0, 2) is None
    assert fpr_ever_flagged(flagged, present, [0], 0, 2) == 100.0
    assert fpr_node_rounds(flagged, present, [0], 0, 2) == pytest.approx(100.0 / 3.0)
    everyone = np.ones((3, 2), dtype=bool)
    assert fpr_node_rounds(everyone, present, [0, 1], 0, 2) == 100.0


def test_node_recovery_against_own_reference():
    trust = np.full((12, 2), 0.9)
    trust[4:7, 0] = 0.3
    trust[7, 0] = 0.85
    trust[8, 0] = 0.895
    trust[:, 1] = 0.7
    trust[3, 1] = 0.75
    first = node_recovery(trust, 0, 4, 6, 0.01, 1)
    assert first["recovered"] and first["rounds"] == 2 and first["reference"] == 0.9
    second = node_recovery(trust, 1, 4, 6, 0.01, 1)
    assert not second["recovered"] and second["rounds"] is None
    assert second["observed_rounds"] == 5


def test_node_recovery_hold_and_event_ending_on_last_round():
    trust = np.full((10, 1), 0.9)
    trust[4, 0] = 0.5
    held = node_recovery(trust, 0, 2, 3, 0.01, 3)
    assert held["rounds"] == 2
    trust[7, 0] = 0.5
    no_room = node_recovery(trust, 0, 2, 3, 0.01, 5)
    assert not no_room["recovered"]
    late = node_recovery(trust, 0, 2, 9, 0.01, 1)
    assert not late["recovered"] and late["observed_rounds"] == 0


def test_kaplan_meier_and_restricted_mean():
    durations = [1, 2, 2, 40, 40]
    observed = [True, True, True, False, False]
    curve = kaplan_meier(durations, observed)
    assert curve[0]["survival"] == pytest.approx(0.8)
    assert curve[1]["survival"] == pytest.approx(0.8 * (1.0 - 2.0 / 4.0))
    assert restricted_mean(durations, observed, 40) == pytest.approx(1.0 + 0.8 * 1.0 + 0.4 * 38.0)
    assert restricted_mean([5, 5], [False, False], 5) == pytest.approx(5.0)


def test_paired_difference_uses_matched_seeds():
    result = paired_difference([1.0, 2.0, 3.0, None], [0.5, 1.0, 2.0, 7.0])
    assert result["n"] == 3
    assert result["mean"] == pytest.approx((0.5 + 1.0 + 1.0) / 3.0)
    assert result["ci_low"] < result["mean"] < result["ci_high"]
    constant = paired_difference([2.0, 3.0], [1.0, 2.0])
    assert constant["ci_low"] == constant["ci_high"] == 1.0
