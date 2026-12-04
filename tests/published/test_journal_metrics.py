import math

import numpy as np
import pytest

from dtd.journal_metrics import (
    baseline_end,
    detection_accounting,
    fpr_window,
    graph_accounting,
    improvement_from_means,
    recovery_accounting,
    restricted_mean_ttd,
    scoring_windows,
    summary_stats,
    t_quantile,
)


def false_matrix(rows, columns):
    matrix = []
    for t in range(rows):
        row = []
        for node in range(columns):
            row.append(False)
        matrix.append(row)
    return matrix


def test_t_quantiles_match_reference_values():
    assert t_quantile(0.975, 99) == pytest.approx(1.9842169515, abs=1e-6)
    assert t_quantile(0.975, 49) == pytest.approx(2.0095752344, abs=1e-6)
    assert t_quantile(0.975, 29) == pytest.approx(2.0452296421, abs=1e-6)
    assert t_quantile(0.975, 9) == pytest.approx(2.2621571628, abs=1e-6)
    assert t_quantile(0.975, 3) == pytest.approx(3.1824463053, abs=1e-6)
    assert t_quantile(0.975, 1) == pytest.approx(12.7062047362, abs=1e-4)


def test_summary_stats_by_hand():
    result = summary_stats([1.0, 2.0, 3.0, 4.0, None])
    assert result["n"] == 4
    assert result["n_undefined"] == 1
    assert result["mean"] == 2.5
    assert result["sd"] == pytest.approx(math.sqrt(5.0 / 3.0))
    half = 3.1824463053 * math.sqrt(5.0 / 3.0) / 2.0
    assert result["ci_low"] == pytest.approx(2.5 - half, abs=1e-6)
    assert result["ci_high"] == pytest.approx(2.5 + half, abs=1e-6)
    single = summary_stats([7.0])
    assert single["mean"] == 7.0
    assert single["sd"] is None
    assert summary_stats([None, None])["mean"] is None


def test_one_flag_in_seventeen_in_one_of_one_hundred_runs():
    values = [100.0 / 17.0]
    for run in range(99):
        values.append(0.0)
    result = summary_stats(values)
    assert result["mean"] == pytest.approx(0.0588235, abs=1e-6)
    assert result["sd"] == pytest.approx(0.5882353, abs=1e-6)
    assert result["ci_low"] == pytest.approx(0.0588235 - 1.9842169515 * 0.05882353, abs=1e-6)
    assert result["ci_high"] == pytest.approx(0.0588235 + 1.9842169515 * 0.05882353, abs=1e-6)


def fpr_example():
    flagged = false_matrix(6, 6)
    flagged[1][1] = True
    flagged[2][1] = True
    flagged[2][2] = True
    flagged[3][3] = True
    flagged[4][1] = True
    flagged[5][4] = True
    flagged[3][5] = True
    stake = []
    current = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
    for t in range(6):
        for node in range(6):
            if flagged[t][node]:
                current[node] = current[node] * 0.9
        row = []
        for value in current:
            row.append(value)
        stake.append(row)
    return {"flagged": flagged, "stake": stake}


def test_fpr_window_counts_distinct_nodes_node_rounds_and_fresh_flags():
    example = fpr_example()
    result = fpr_window(example["flagged"], example["stake"], [0, 1, 2, 3, 4], 2, 4, 1.0)
    assert result["denominator"] == 5
    assert result["ever_count"] == 3
    assert result["ever_pct"] == pytest.approx(60.0)
    assert result["end_count"] == 1
    assert result["end_pct"] == pytest.approx(20.0)
    assert result["node_round_count"] == 4
    assert result["node_round_total"] == 15
    assert result["node_round_pct"] == pytest.approx(100.0 * 4.0 / 15.0)
    assert result["preexisting_count"] == 1
    assert result["fresh_count"] == 2
    assert result["fresh_pct"] == pytest.approx(40.0)
    assert result["conditional_denominator"] == 4
    assert result["conditional_pct"] == pytest.approx(50.0)
    assert result["slashed_nodes_in_window"] == 3
    assert result["honest_stake_lost_window_pct"] == pytest.approx(100.0 * (0.171 + 0.1 + 0.1) / 5.0)
    assert result["honest_stake_lost_cumulative_pct"] == pytest.approx(100.0 * (0.271 + 0.1 + 0.1) / 5.0)


def test_fpr_window_at_round_zero_has_no_preexisting_flags_and_rejects_reversed_windows():
    example = fpr_example()
    result = fpr_window(example["flagged"], example["stake"], [0, 1, 2, 3, 4], 0, 5, 1.0)
    assert result["preexisting_count"] == 0
    assert result["ever_count"] == 4
    assert result["fresh_count"] == 4
    with pytest.raises(ValueError):
        fpr_window(example["flagged"], example["stake"], [0, 1], 4, 2, 1.0)
    empty = fpr_window(example["flagged"], example["stake"], [], 0, 5, 1.0)
    assert empty["ever_pct"] is None


def test_detection_accounting_never_codes_a_preflagged_attacker_as_detected():
    flagged = false_matrix(6, 9)
    flagged[3][5] = True
    flagged[2][6] = True
    flagged[3][6] = True
    flagged[0][7] = True
    flagged[5][7] = True
    result = detection_accounting(flagged, [5, 6, 7, 8], 3, 6)
    by_node = {}
    for record in result["attackers"]:
        by_node[record["node"]] = record
    assert by_node[5]["fresh_ttd"] == 1
    assert by_node[6]["preflag_last"] and not by_node[6]["eligible"]
    assert by_node[6]["fresh_ttd"] is None
    assert by_node[6]["detected_any_post"]
    assert by_node[7]["preflag_any"] and by_node[7]["eligible"]
    assert by_node[7]["fresh_ttd"] == 3
    assert by_node[8]["censored"]
    assert result["attackers_total"] == 4
    assert result["preflag_any_count"] == 2
    assert result["preflag_last_count"] == 1
    assert result["eligible_count"] == 3
    assert result["detected_fresh_count"] == 2
    assert result["censored_count"] == 1
    assert result["detected_any_post_count"] == 3
    assert result["coverage_all_pct"] == pytest.approx(75.0)
    assert result["coverage_eligible_pct"] == pytest.approx(200.0 / 3.0)
    assert result["run_ttd_status"] == "partial_censored"
    assert result["run_ttd_mean"] is None
    assert result["run_ttd_mean_detected"] == 2.0
    assert result["fresh_ttd_values"] == [1, 3]
    assert result["at_risk_rounds"] == 3


def test_detection_status_categories():
    all_preflagged = false_matrix(4, 3)
    all_preflagged[1][2] = True
    all_preflagged[2][2] = True
    result = detection_accounting(all_preflagged, [2], 2, 4)
    assert result["run_ttd_status"] == "none_eligible"
    assert result["run_ttd_mean"] is None
    assert result["fresh_ttd_values"] == []
    assert detection_accounting(all_preflagged, [], 2, 4)["run_ttd_status"] == "no_attackers"
    complete = false_matrix(5, 3)
    complete[2][1] = True
    complete[3][2] = True
    result = detection_accounting(complete, [1, 2], 2, 5)
    assert result["run_ttd_status"] == "complete"
    assert result["run_ttd_mean"] == 1.5


def test_restricted_mean_counts_censored_attackers():
    assert restricted_mean_ttd([1, 3], 1, 3) == pytest.approx(1.0 + (2.0 / 3.0) * 2.0)
    assert restricted_mean_ttd([1, 1, 1], 0, 40) == pytest.approx(1.0)
    assert restricted_mean_ttd([], 2, 40) == pytest.approx(40.0)
    assert restricted_mean_ttd([], 0, 40) is None


def test_recovery_and_harm_are_separate():
    node0 = [0.9, 0.9, 0.9, 0.9, 0.3, 0.3, 0.3, 0.85, 0.895, 0.9, 0.9, 0.9]
    node1 = [0.8, 0.8, 0.8, 0.8, 0.2, 0.2, 0.2, 0.795, 0.7, 0.8, 0.8, 0.8]
    trust = []
    flagged = []
    stake = []
    current = [1.0, 1.0]
    for t in range(12):
        trust.append([node0[t], node1[t]])
        row = [node0[t] < 0.4, node1[t] < 0.4]
        flagged.append(row)
        for node in range(2):
            if row[node]:
                current[node] = current[node] * 0.5
        stake.append([current[0], current[1]])
    result = recovery_accounting(trust, stake, flagged, [0, 1], 4, 6, 0.01, 1.0)
    assert result["reference_mean_trust"] == pytest.approx(0.85)
    assert result["run_recovery"] == 3
    assert result["run_recovery_sustained3"] == 3
    assert result["node_recovery_rounds"] == [2, 1]
    assert result["node_recovery_sustained3"] == [2, 3]
    assert result["node_recovered_share_pct"]["within_3"] == 100.0
    assert result["node_never_recovered"] == 0
    harm = result["harm"]
    assert harm["min_honest_trust_during_event"] == 0.2
    assert harm["min_mean_honest_trust_during_event"] == pytest.approx(0.25)
    assert harm["honest_nodes_flagged_during_event"] == 2
    assert harm["honest_flag_node_rounds_during_event"] == 6
    assert harm["max_penalties_per_honest_node_during_event"] == 3
    assert harm["honest_stake_lost_at_event_end_pct"] == pytest.approx(87.5)
    assert harm["honest_stake_lost_at_horizon_pct"] == pytest.approx(87.5)
    assert harm["nodes_trust_recovered_but_stake_not_restored"] == 2


def test_graph_accounting_by_hand():
    log = {}
    log["N"] = 3
    log["edges"] = np.array([0, 3, 3, 1])
    log["mis_size"] = np.array([3, 1, 1, 2])
    log["mis_members"] = [[0, 1, 2], [0], [2], [0, 1]]
    log["density"] = np.array([0.0, 1.0, 1.0, 1.0 / 3.0])
    result = graph_accounting(log, [2], 2, True, 1)
    assert result["complete_rounds"] == 2
    assert result["singleton_rounds"] == 2
    assert result["frac_complete"] == 0.5
    assert result["first_complete_round"] == 1
    assert result["first_singleton_round"] == 1
    assert result["singleton_ids"] == [0, 2]
    assert result["singleton_attacker_rounds"] == 1
    assert result["attacker_in_mis_rounds"] == 2
    assert result["attacker_in_mis_rounds_post_switch"] == 1
    assert result["node0_designated"] is False
    assert result["baseline_complete_rounds"] == 1
    assert result["baseline_graph_degenerate"] is True
    undefined = graph_accounting(log, [2], 2, True, -1)
    assert undefined["baseline_graph_degenerate"] is None
    healthy = graph_accounting(log, [0], 2, True, 0)
    assert healthy["baseline_graph_degenerate"] is False
    assert healthy["node0_designated"] is True


def test_scoring_windows_and_baseline_rule():
    windows = scoring_windows({"start": 100, "end": 139, "gamma": 5}, 100, True, 140)
    assert windows == {"event": [100, 139], "pre_event": [0, 99], "post_switch": [100, 139], "pre_switch": [0, 99], "full_run": [0, 139], "endpoint": [139, 139]}
    crash = scoring_windows({"start": 75, "end": 85, "gamma": 50}, 140, False, 140)
    assert crash == {"event": [75, 85], "pre_event": [0, 74], "post_event": [86, 139], "full_run": [0, 139], "endpoint": [139, 139]}
    calm = scoring_windows(None, 100, True, 140)
    assert calm == {"post_switch": [100, 139], "pre_switch": [0, 99], "full_run": [0, 139], "endpoint": [139, 139]}
    assert baseline_end(None, 100, True, 140) == 99
    assert baseline_end({"start": 0, "end": 139, "gamma": 5}, 100, True, 140) == -1
    assert baseline_end({"start": 75, "end": 85, "gamma": 50}, 140, False, 140) == 74
    assert baseline_end({"start": 100, "end": 139, "gamma": 5}, 100, False, 140) == 99


def test_improvement_from_means_uses_the_paper_convention():
    assert improvement_from_means(1.7, 8.5) == pytest.approx(80.0)
    assert improvement_from_means(None, 8.5) is None
    assert improvement_from_means(1.0, 0.0) is None
