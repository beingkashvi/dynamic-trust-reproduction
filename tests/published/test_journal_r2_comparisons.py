import copy

import pytest

from dtd.journal_metrics import summary_stats
from experiments.published import comparisons, registry, runner, summarize


def tiny_cell(name, overrides, schedule, method, trials):
    spec = registry.spec_base("SMOKE", ["SMOKE - NON-HEADLINE", name], method, "raw", "std", overrides, schedule, "event", "R2 comparison test cell")
    spec["trials"] = trials
    spec["seed_start"] = 90000
    return registry.make_cell(spec)


def overrides_for(state):
    return {"N": 8, "n_attackers": 2, "T": 30, "first_malicious_round": 20, "attacker_state": state}


SCHEDULE = {"start": 10, "end": 25, "gamma": 4}


def run(cell, root):
    runner.run_cell(cell, root, {"source_hash": runner.source_content_hash(), "trace_seeds": 0})
    return summarize.load_cell_records(root, cell)["records"]


def attacker(node, preflag_any, preflag_last, detection_round, first):
    entry = {"node": node, "preflag_any": preflag_any, "preflag_last": preflag_last, "eligible": not preflag_last, "detection_round": detection_round, "detected_any_post": detection_round is not None, "fresh_ttd": None, "censored": False}
    if not preflag_last:
        if detection_round is None:
            entry["censored"] = True
        else:
            entry["fresh_ttd"] = detection_round - first + 1
    return entry


def synthetic_record(seed, attackers, first):
    detection = {"attackers": attackers, "at_risk_rounds": 40, "attackers_total": len(attackers), "preflag_any_count": 0, "preflag_last_count": 0, "detected_any_post_count": 0}
    for entry in attackers:
        if entry["preflag_any"]:
            detection["preflag_any_count"] = detection["preflag_any_count"] + 1
        if entry["preflag_last"]:
            detection["preflag_last_count"] = detection["preflag_last_count"] + 1
        if entry["detection_round"] is not None:
            detection["detected_any_post_count"] = detection["detected_any_post_count"] + 1
    provenance = {"seed": seed, "experiment": "E1", "report_hash": "r" + str(seed), "schedule": None}
    groups = {"attacker_state": "active", "designated": [17, 18, 19], "truly_malicious": [17, 18, 19], "honest_counted": list(range(17))}
    return {"provenance": provenance, "groups": groups, "detection": detection}


def arm(delays_by_seed):
    records = []
    for seed in range(len(delays_by_seed)):
        attackers = []
        delays = delays_by_seed[seed]
        for position in range(len(delays)):
            value = delays[position]
            node = 17 + position
            if value == "censored":
                attackers.append(attacker(node, False, False, None, 100))
            elif value == "preflag_last":
                attackers.append(attacker(node, True, True, 100, 100))
            elif value == "preflag_earlier":
                attackers.append(attacker(node, True, False, 101, 100))
            else:
                attackers.append(attacker(node, False, False, 100 + value - 1, 100))
        records.append(synthetic_record(seed, attackers, 100))
    return records


def test_dormant_and_none_have_identical_reports_but_are_refused(tmp_path):
    root = str(tmp_path / "run")
    dormant = run(tiny_cell("dormant", overrides_for("dormant"), SCHEDULE, "static", 3), root)
    none = run(tiny_cell("none", overrides_for("none"), SCHEDULE, "static", 3), root)
    assert dormant[0]["provenance"]["report_hash"] == none[0]["provenance"]["report_hash"]
    with pytest.raises(comparisons.NonComparableError) as error:
        summarize.paired_comparison(dormant, none, ["fpr", "event", "ever_pct"])
    assert "attacker_state" in str(error.value) or "designated" in str(error.value)


def test_different_scoring_windows_are_refused(tmp_path):
    root = str(tmp_path / "run")
    first = run(tiny_cell("a", overrides_for("active"), SCHEDULE, "aewma", 3), root)
    second = run(tiny_cell("a", overrides_for("active"), SCHEDULE, "static", 3), root)
    with pytest.raises(comparisons.NonComparableError):
        comparisons.paired_comparison(first, second, ["fpr", "event", "ever_pct"], ["fpr", "full_run", "ever_pct"])
    changed = copy.deepcopy(second)
    for record in changed:
        record["scoring_windows"]["event"] = [10, 24]
    with pytest.raises(comparisons.NonComparableError):
        comparisons.paired_comparison(first, changed, ["fpr", "event", "ever_pct"])
    changed = copy.deepcopy(second)
    for record in changed:
        record["fpr"]["event"]["denominator"] = 8
    with pytest.raises(comparisons.NonComparableError):
        comparisons.paired_comparison(first, changed, ["fpr", "event", "ever_pct"])


def test_different_attacker_sets_are_refused(tmp_path):
    root = str(tmp_path / "run")
    first = run(tiny_cell("a", overrides_for("active"), SCHEDULE, "aewma", 3), root)
    second = run(tiny_cell("a", overrides_for("active"), SCHEDULE, "static", 3), root)
    for field in ["designated", "truly_malicious", "honest_counted"]:
        changed = copy.deepcopy(second)
        for record in changed:
            record["groups"][field] = [0, 1]
        with pytest.raises(comparisons.NonComparableError):
            comparisons.paired_comparison(first, changed, ["fpr", "event", "ever_pct"])
        with pytest.raises(comparisons.NonComparableError):
            comparisons.paired_ttd_comparison(first, changed)


def test_different_reports_schedules_or_experiments_are_refused(tmp_path):
    root = str(tmp_path / "run")
    first = run(tiny_cell("a", overrides_for("active"), SCHEDULE, "aewma", 3), root)
    other_schedule = run(tiny_cell("a", overrides_for("active"), {"start": 12, "end": 25, "gamma": 4}, "static", 3), root)
    with pytest.raises(comparisons.NonComparableError):
        comparisons.paired_comparison(first, other_schedule, ["fpr", "event", "ever_pct"])
    second = run(tiny_cell("a", overrides_for("active"), SCHEDULE, "static", 3), root)
    changed = copy.deepcopy(second)
    for record in changed:
        record["provenance"]["experiment"] = "E2"
    with pytest.raises(comparisons.NonComparableError):
        comparisons.paired_comparison(first, changed, ["fpr", "event", "ever_pct"])
    changed = copy.deepcopy(second)
    for record in changed:
        record["provenance"]["schedule"] = {"start": 1, "end": 2, "gamma": 4}
    with pytest.raises(comparisons.NonComparableError):
        comparisons.paired_comparison(first, changed, ["fpr", "event", "ever_pct"])


def test_arms_must_hold_exactly_the_same_seeds(tmp_path):
    root = str(tmp_path / "run")
    first = run(tiny_cell("a", overrides_for("active"), SCHEDULE, "aewma", 3), root)
    second = run(tiny_cell("a", overrides_for("active"), SCHEDULE, "static", 3), root)
    with pytest.raises(comparisons.NonComparableError):
        comparisons.paired_comparison(first, second[:2], ["fpr", "event", "ever_pct"])
    with pytest.raises(comparisons.NonComparableError):
        comparisons.paired_comparison(first + first[:1], second, ["fpr", "event", "ever_pct"])
    with pytest.raises(comparisons.NonComparableError):
        comparisons.paired_comparison([], second, ["fpr", "event", "ever_pct"])


def test_ttd_cannot_go_through_the_generic_comparison():
    with pytest.raises(comparisons.NonComparableError):
        comparisons.paired_comparison(arm([[1, 1, 1]]), arm([[8, 8, 8]]), ["detection", "run_ttd_mean"])


def test_matched_fully_detected_arms_give_the_reduction_and_paired_ci():
    fast = arm([[1, 2, 2], [2, 2, 1], [1, 1, 2], [2, 2, 2]])
    slow = arm([[8, 9, 8], [9, 8, 9], [8, 8, 9], [9, 9, 9]])
    result = comparisons.paired_ttd_comparison(fast, slow)["primary"]
    assert result["status"] == "COMPLETE_COMPARABLE"
    means_fast = [5.0 / 3.0, 5.0 / 3.0, 4.0 / 3.0, 2.0]
    means_slow = [25.0 / 3.0, 26.0 / 3.0, 25.0 / 3.0, 9.0]
    expected = 100.0 * (1.0 - (sum(means_fast) / 4.0) / (sum(means_slow) / 4.0))
    assert result["paper_style_reduction_pct"] == pytest.approx(expected)
    assert result["conditional_reduction_pct"] is None
    differences = []
    for position in range(4):
        differences.append(means_fast[position] - means_slow[position])
    stats = summary_stats(differences)
    assert result["complete_paired_difference"]["mean"] == pytest.approx(stats["mean"])
    assert result["complete_paired_difference"]["ci_low"] == pytest.approx(stats["ci_low"])
    assert result["complete_paired_difference"]["n"] == 4
    assert result["first_arm"]["coverage_all_pct"] == 100.0


def test_one_censored_arm_gets_no_headline_percentage():
    fast = arm([[1, 1, 1], [1, 1, 1], [1, 1, 1]])
    slow = arm([[8, 8, 8], [8, 8, "censored"], [8, 8, 8]])
    result = comparisons.paired_ttd_comparison(fast, slow)["primary"]
    assert result["status"] == "CONDITIONAL_NON_COMPARABLE"
    assert result["paper_style_reduction_pct"] is None
    assert result["conditional_reduction_pct"] == pytest.approx(100.0 * (1.0 - 1.0 / 8.0))
    assert result["seeds_comparable_complete"] == 2
    assert result["second_arm"]["censored"] == 1
    assert result["second_arm"]["coverage_all_pct"] == pytest.approx(100.0 * 8.0 / 9.0)
    assert result["second_arm"]["restricted_mean_ttd"] == pytest.approx((8.0 * 8.0 + 40.0) / 9.0)
    assert result["restricted_mean_paired_difference"]["n"] == 3


def test_all_censored_comparator_is_not_comparable():
    fast = arm([[1, 1, 1], [1, 1, 1]])
    never = arm([["censored", "censored", "censored"], ["censored", "censored", "censored"]])
    result = comparisons.paired_ttd_comparison(fast, never)["primary"]
    assert result["status"] == "NOT_COMPARABLE"
    assert result["paper_style_reduction_pct"] is None
    assert result["conditional_reduction_pct"] is None
    assert result["second_arm"]["coverage_all_pct"] == 0.0
    assert result["second_arm"]["restricted_mean_ttd"] == pytest.approx(40.0)


def test_preflagged_attacker_changes_eligibility_and_blocks_the_percentage():
    clean = arm([[1, 1, 1], [1, 1, 1]])
    flagged = arm([["preflag_last", 8, 8], [8, 8, 8]])
    result = comparisons.paired_ttd_comparison(clean, flagged)["primary"]
    assert result["status"] == "CONDITIONAL_NON_COMPARABLE"
    assert result["paper_style_reduction_pct"] is None
    assert result["seeds_same_eligible_attackers"] == 1
    assert result["second_arm"]["preflag_last"] == 1
    assert result["second_arm"]["eligible"] == 5
    assert result["second_arm"]["coverage_all_pct"] == 100.0
    assert result["second_arm"]["restricted_mean_ttd"] == pytest.approx(8.0)


def test_zero_eligible_runs_stay_visible():
    clean = arm([[1, 1, 1], [1, 1, 1]])
    flagged = arm([["preflag_last", "preflag_last", "preflag_last"], [8, 8, 8]])
    result = comparisons.paired_ttd_comparison(clean, flagged)["primary"]
    assert result["second_arm"]["runs_none_eligible"] == 1
    assert result["paper_style_reduction_pct"] is None
    assert result["seeds_same_eligible_attackers"] == 1


def test_never_preflagged_sensitivity_is_stricter():
    clean = arm([[1, 1, 1]])
    recovered = arm([["preflag_earlier", 8, 8]])
    result = comparisons.paired_ttd_comparison(clean, recovered)
    assert result["primary"]["status"] == "COMPLETE_COMPARABLE"
    assert result["primary"]["second_arm"]["eligible"] == 3
    assert result["never_preflagged_sensitivity"]["status"] == "NOT_COMPARABLE"
    assert result["never_preflagged_sensitivity"]["second_arm"]["eligible"] == 2
    assert result["never_preflagged_sensitivity"]["paper_style_reduction_pct"] is None


def fpr_records(values):
    records = []
    for seed in range(len(values)):
        record = {"provenance": {"seed": seed, "experiment": "E2", "report_hash": "r" + str(seed), "schedule": {"start": 1, "end": 2, "gamma": 5}}, "groups": {"attacker_state": "active", "designated": [2], "truly_malicious": [2], "honest_counted": [0, 1]}, "scoring_windows": {"event": [1, 2]}, "fpr": {"event": {"denominator": 2, "ever_pct": values[seed]}}}
        records.append(record)
    return records


def test_fpr_improvement_is_undefined_when_the_comparator_is_zero():
    result = comparisons.paired_comparison(fpr_records([0.0, 50.0]), fpr_records([0.0, 0.0]), ["fpr", "event", "ever_pct"])
    assert result["improvement_status"] == "UNDEFINED_ZERO_COMPARATOR"
    assert result["improvement_from_means_pct"] is None
    assert result["mean"] == 25.0


def test_fpr_improvement_is_conditional_when_pairs_are_undefined():
    result = comparisons.paired_comparison(fpr_records([10.0, None]), fpr_records([20.0, 30.0]), ["fpr", "event", "ever_pct"])
    assert result["improvement_status"] == "CONDITIONAL_SOME_PAIRS_UNDEFINED"
    assert result["improvement_from_means_pct"] is None
    assert result["pairs"] == 2
    assert result["pairs_defined"] == 1
    assert result["mean_second_arm"] == 20.0
    undefined = comparisons.paired_comparison(fpr_records([None, None]), fpr_records([20.0, 30.0]), ["fpr", "event", "ever_pct"])
    assert undefined["improvement_status"] == "UNDEFINED_NO_DEFINED_PAIRS"


def test_fpr_improvement_defined_and_may_be_negative():
    better = comparisons.paired_comparison(fpr_records([1.0, 1.0]), fpr_records([10.0, 10.0]), ["fpr", "event", "ever_pct"])
    assert better["improvement_status"] == "DEFINED"
    assert better["improvement_from_means_pct"] == pytest.approx(90.0)
    worse = comparisons.paired_comparison(fpr_records([20.0, 20.0]), fpr_records([10.0, 10.0]), ["fpr", "event", "ever_pct"])
    assert worse["improvement_from_means_pct"] == pytest.approx(-100.0)


def test_registered_comparison_pairs_share_the_whole_population_definition():
    for builder in [registry.e1_cells, registry.e2_cells, registry.e6_cells]:
        cells = builder()
        pairs = summarize.comparison_pairs(cells)
        assert len(pairs) > 0
        for pair in pairs:
            assert pair["aewma"]["method"] == "aewma"
            assert pair["static"]["method"] == "static"
            assert pair["aewma"]["schedule"] == pair["static"]["schedule"]
            assert pair["aewma"]["overrides"] == pair["static"]["overrides"]
            assert pair["aewma"]["primary_window"] == pair["static"]["primary_window"]
            if pair["aewma"]["gamma_applicable"]:
                assert pair["aewma"]["gamma_mode"] == pair["static"]["gamma_mode"]
    e4 = summarize.comparison_pairs(registry.e4_cells())
    for pair in e4:
        assert pair["static"]["overrides"]["attacker_state"] == pair["aewma"]["overrides"]["attacker_state"]
    assert summarize.comparison_pairs(registry.a29_cells()) == []
