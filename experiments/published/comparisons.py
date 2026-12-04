import numpy as np

from dtd.journal_metrics import improvement_from_means, restricted_mean_ttd, summary_stats

FPR_FIELDS = ["ever_pct", "end_pct", "node_round_pct", "honest_stake_lost_cumulative_pct"]


class NonComparableError(ValueError):
    pass


def value_at(record, path):
    current = record
    for key in path:
        if current is None or key not in current:
            return None
        current = current[key]
    return current


def by_seed(records, label):
    table = {}
    for record in records:
        seed = record["provenance"]["seed"]
        if seed in table:
            raise NonComparableError(label + " holds seed " + str(seed) + " twice")
        table[seed] = record
    return table


def matched_seeds(records_a, records_b):
    first = by_seed(records_a, "first arm")
    second = by_seed(records_b, "second arm")
    seeds = sorted(first.keys())
    if len(seeds) == 0:
        raise NonComparableError("nothing to compare: the first arm has no records")
    if seeds != sorted(second.keys()):
        raise NonComparableError("the two arms do not hold exactly the same seeds")
    return {"seeds": seeds, "first": first, "second": second}


def assert_same_population(first, second, seed):
    where = "seed " + str(seed) + ": "
    if first["provenance"]["experiment"] != second["provenance"]["experiment"]:
        raise NonComparableError(where + "the arms belong to different experiments")
    if first["provenance"]["report_hash"] != second["provenance"]["report_hash"]:
        raise NonComparableError(where + "the arms use different report streams")
    if first["provenance"]["schedule"] != second["provenance"]["schedule"]:
        raise NonComparableError(where + "the arms use different volatility schedules")
    for field in ["attacker_state", "designated", "truly_malicious", "honest_counted"]:
        if first["groups"][field] != second["groups"][field]:
            raise NonComparableError(where + "the arms differ in " + field + " (same reports do not imply the same evaluation population)")


def assert_same_metric(first, second, path_a, path_b, seed):
    where = "seed " + str(seed) + ": "
    if path_a != path_b:
        raise NonComparableError(where + "the arms use different metrics or scoring windows: " + str(path_a) + " vs " + str(path_b))
    if path_a[0] != "fpr":
        return
    window = path_a[1]
    if window not in first["scoring_windows"] or window not in second["scoring_windows"]:
        raise NonComparableError(where + "scoring window " + window + " is not defined in both arms")
    if first["scoring_windows"][window] != second["scoring_windows"][window]:
        raise NonComparableError(where + "scoring window " + window + " covers different rounds in the two arms")
    if first["fpr"][window]["denominator"] != second["fpr"][window]["denominator"]:
        raise NonComparableError(where + "scoring window " + window + " has different denominators in the two arms")


def paired_comparison(records_a, records_b, path, path_b=None):
    if path_b is None:
        path_b = path
    if path[0] == "detection":
        raise NonComparableError("TtD must use paired_ttd_comparison, which handles eligibility and censoring")
    matched = matched_seeds(records_a, records_b)
    differences = []
    values_a = []
    values_b = []
    undefined = 0
    for seed in matched["seeds"]:
        first = matched["first"][seed]
        second = matched["second"][seed]
        assert_same_population(first, second, seed)
        assert_same_metric(first, second, path, path_b, seed)
        value_a = value_at(first, path)
        value_b = value_at(second, path_b)
        if value_a is None or value_b is None:
            undefined = undefined + 1
            continue
        values_a.append(value_a)
        values_b.append(value_b)
        differences.append(value_a - value_b)
    result = summary_stats(differences)
    result["pairs"] = len(matched["seeds"])
    result["pairs_defined"] = len(differences)
    result["pairs_undefined"] = undefined
    result["mean_first_arm"] = summary_stats(values_a)["mean"]
    result["mean_second_arm"] = summary_stats(values_b)["mean"]
    result["improvement_from_means_pct"] = None
    if len(differences) == 0:
        result["improvement_status"] = "UNDEFINED_NO_DEFINED_PAIRS"
    elif undefined > 0:
        result["improvement_status"] = "CONDITIONAL_SOME_PAIRS_UNDEFINED"
    elif result["mean_second_arm"] == 0:
        result["improvement_status"] = "UNDEFINED_ZERO_COMPARATOR"
    else:
        result["improvement_status"] = "DEFINED"
        result["improvement_from_means_pct"] = improvement_from_means(result["mean_first_arm"], result["mean_second_arm"])
    return result


def attacker_view(detection, strict):
    view = {"eligible": [], "fresh": [], "censored": 0, "status": None, "run_mean": None, "restricted": None}
    horizon = detection["at_risk_rounds"]
    restricted = []
    for entry in detection["attackers"]:
        included = not entry["preflag_last"]
        if strict:
            included = not entry["preflag_any"]
        if not included:
            continue
        view["eligible"].append(entry["node"])
        if entry["detection_round"] is None:
            view["censored"] = view["censored"] + 1
            restricted.append(horizon)
        else:
            view["fresh"].append(entry["fresh_ttd"])
            restricted.append(entry["fresh_ttd"])
    if len(view["eligible"]) == 0:
        view["status"] = "none_eligible"
    elif view["censored"] > 0:
        view["status"] = "partial_censored"
    else:
        view["status"] = "complete"
        view["run_mean"] = float(np.mean(view["fresh"]))
    if len(restricted) > 0:
        view["restricted"] = float(np.mean(restricted))
    return view


def arm_summary(records, strict):
    summary = {"attackers": 0, "detected_any_post": 0, "preflag_any": 0, "preflag_last": 0, "eligible": 0, "detected_fresh": 0, "censored": 0, "runs_complete": 0, "runs_partial_censored": 0, "runs_none_eligible": 0}
    fresh = []
    horizon = None
    for record in records:
        detection = record["detection"]
        horizon = detection["at_risk_rounds"]
        view = attacker_view(detection, strict)
        summary["attackers"] = summary["attackers"] + detection["attackers_total"]
        summary["detected_any_post"] = summary["detected_any_post"] + detection["detected_any_post_count"]
        summary["preflag_any"] = summary["preflag_any"] + detection["preflag_any_count"]
        summary["preflag_last"] = summary["preflag_last"] + detection["preflag_last_count"]
        summary["eligible"] = summary["eligible"] + len(view["eligible"])
        summary["detected_fresh"] = summary["detected_fresh"] + len(view["fresh"])
        summary["censored"] = summary["censored"] + view["censored"]
        summary["runs_" + view["status"]] = summary["runs_" + view["status"]] + 1
        for value in view["fresh"]:
            fresh.append(value)
    summary["coverage_all_pct"] = None
    if summary["attackers"] > 0:
        summary["coverage_all_pct"] = 100.0 * summary["detected_any_post"] / summary["attackers"]
    summary["coverage_eligible_pct"] = None
    if summary["eligible"] > 0:
        summary["coverage_eligible_pct"] = 100.0 * summary["detected_fresh"] / summary["eligible"]
    summary["restricted_mean_ttd"] = restricted_mean_ttd(fresh, summary["censored"], horizon)
    summary["restricted_horizon"] = horizon
    return summary


def ttd_block(matched, strict):
    comparable = []
    restricted_differences = []
    same_eligible_seeds = 0
    for seed in matched["seeds"]:
        view_a = attacker_view(matched["first"][seed]["detection"], strict)
        view_b = attacker_view(matched["second"][seed]["detection"], strict)
        same_eligible = view_a["eligible"] == view_b["eligible"] and len(view_a["eligible"]) > 0
        if same_eligible:
            same_eligible_seeds = same_eligible_seeds + 1
            restricted_differences.append(view_a["restricted"] - view_b["restricted"])
        if same_eligible and view_a["status"] == "complete" and view_b["status"] == "complete":
            comparable.append({"a": view_a["run_mean"], "b": view_b["run_mean"]})
    records_a = []
    records_b = []
    for seed in matched["seeds"]:
        records_a.append(matched["first"][seed])
        records_b.append(matched["second"][seed])
    block = {}
    block["first_arm"] = arm_summary(records_a, strict)
    block["second_arm"] = arm_summary(records_b, strict)
    block["seeds"] = len(matched["seeds"])
    block["seeds_same_eligible_attackers"] = same_eligible_seeds
    block["seeds_comparable_complete"] = len(comparable)
    block["restricted_mean_paired_difference"] = summary_stats(restricted_differences)
    means_a = []
    means_b = []
    differences = []
    for entry in comparable:
        means_a.append(entry["a"])
        means_b.append(entry["b"])
        differences.append(entry["a"] - entry["b"])
    block["complete_mean_first_arm"] = summary_stats(means_a)["mean"]
    block["complete_mean_second_arm"] = summary_stats(means_b)["mean"]
    block["complete_paired_difference"] = summary_stats(differences)
    block["paper_style_reduction_pct"] = None
    block["conditional_reduction_pct"] = None
    if len(comparable) == len(matched["seeds"]):
        block["status"] = "COMPLETE_COMPARABLE"
        block["paper_style_reduction_pct"] = improvement_from_means(block["complete_mean_first_arm"], block["complete_mean_second_arm"])
    elif len(comparable) > 0:
        block["status"] = "CONDITIONAL_NON_COMPARABLE"
        block["conditional_reduction_pct"] = improvement_from_means(block["complete_mean_first_arm"], block["complete_mean_second_arm"])
    else:
        block["status"] = "NOT_COMPARABLE"
    return block


def paired_ttd_comparison(records_a, records_b):
    matched = matched_seeds(records_a, records_b)
    for seed in matched["seeds"]:
        first = matched["first"][seed]
        second = matched["second"][seed]
        assert_same_population(first, second, seed)
        if first["detection"] is None or second["detection"] is None:
            raise NonComparableError("seed " + str(seed) + ": TtD needs active attackers in both arms")
        if first["detection"]["at_risk_rounds"] != second["detection"]["at_risk_rounds"]:
            raise NonComparableError("seed " + str(seed) + ": the arms have different at-risk horizons")
    result = {}
    result["primary"] = ttd_block(matched, False)
    result["never_preflagged_sensitivity"] = ttd_block(matched, True)
    return result
