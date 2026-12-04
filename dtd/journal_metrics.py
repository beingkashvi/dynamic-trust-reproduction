import math

import numpy as np

from dtd.metrics import restricted_mean


def t_density_constant(df):
    return math.exp(math.lgamma((df + 1.0) / 2.0) - math.lgamma(df / 2.0)) / math.sqrt(df * math.pi)


def t_cdf_positive(x, df):
    intervals = 4000
    width = x / intervals
    constant = t_density_constant(df)
    total = 0.0
    for k in range(intervals + 1):
        point = k * width
        value = constant * (1.0 + point * point / df) ** (-(df + 1.0) / 2.0)
        if k == 0 or k == intervals:
            weight = 1.0
        elif k % 2 == 1:
            weight = 4.0
        else:
            weight = 2.0
        total = total + weight * value
    return 0.5 + total * width / 3.0


T_QUANTILE_CACHE = {}


def t_quantile(probability, df):
    if not 0.5 < probability < 1.0:
        raise ValueError("t_quantile supports probabilities in (0.5, 1)")
    if df < 1:
        raise ValueError("degrees of freedom must be at least 1")
    key = str(probability) + "|" + str(df)
    if key not in T_QUANTILE_CACHE:
        T_QUANTILE_CACHE[key] = t_quantile_uncached(probability, df)
    return T_QUANTILE_CACHE[key]


def t_quantile_uncached(probability, df):
    low = 0.0
    high = 1.0
    while t_cdf_positive(high, df) < probability:
        high = high * 2.0
    for step in range(80):
        middle = (low + high) / 2.0
        if t_cdf_positive(middle, df) < probability:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def summary_stats(values):
    defined = []
    undefined = 0
    for value in values:
        if value is None or (isinstance(value, float) and math.isnan(value)):
            undefined = undefined + 1
        else:
            defined.append(float(value))
    result = {}
    result["n"] = len(defined)
    result["n_undefined"] = undefined
    result["mean"] = None
    result["sd"] = None
    result["ci_low"] = None
    result["ci_high"] = None
    result["ci_method"] = "Student t, 95%, mean +/- t(0.975, n-1) x sd / sqrt(n)"
    if len(defined) == 0:
        return result
    mean = float(np.mean(defined))
    result["mean"] = mean
    if len(defined) < 2:
        return result
    sd = float(np.std(defined, ddof=1))
    half = t_quantile(0.975, len(defined) - 1) * sd / math.sqrt(len(defined))
    result["sd"] = sd
    result["ci_low"] = mean - half
    result["ci_high"] = mean + half
    return result


def percent(numerator, denominator):
    if denominator == 0:
        return None
    return 100.0 * numerator / denominator


def detection_accounting(flagged, attackers, first_malicious, T):
    records = []
    for node in attackers:
        record = {}
        record["node"] = node
        preflag_any = False
        for t in range(0, first_malicious):
            if flagged[t][node]:
                preflag_any = True
        preflag_last = first_malicious >= 1 and bool(flagged[first_malicious - 1][node])
        detection_round = None
        for t in range(first_malicious, T):
            if flagged[t][node]:
                detection_round = t
                break
        record["preflag_any"] = preflag_any
        record["preflag_last"] = preflag_last
        record["eligible"] = not preflag_last
        record["detection_round"] = detection_round
        record["detected_any_post"] = detection_round is not None
        record["fresh_ttd"] = None
        record["censored"] = False
        if record["eligible"]:
            if detection_round is None:
                record["censored"] = True
            else:
                record["fresh_ttd"] = detection_round - first_malicious + 1
        records.append(record)
    summary = {}
    summary["attackers_total"] = len(records)
    summary["preflag_any_count"] = 0
    summary["preflag_last_count"] = 0
    summary["eligible_count"] = 0
    summary["detected_fresh_count"] = 0
    summary["censored_count"] = 0
    summary["detected_any_post_count"] = 0
    fresh = []
    for record in records:
        if record["preflag_any"]:
            summary["preflag_any_count"] = summary["preflag_any_count"] + 1
        if record["preflag_last"]:
            summary["preflag_last_count"] = summary["preflag_last_count"] + 1
        if record["eligible"]:
            summary["eligible_count"] = summary["eligible_count"] + 1
        if record["fresh_ttd"] is not None:
            summary["detected_fresh_count"] = summary["detected_fresh_count"] + 1
            fresh.append(record["fresh_ttd"])
        if record["censored"]:
            summary["censored_count"] = summary["censored_count"] + 1
        if record["detected_any_post"]:
            summary["detected_any_post_count"] = summary["detected_any_post_count"] + 1
    summary["fresh_ttd_values"] = fresh
    summary["at_risk_rounds"] = T - first_malicious
    summary["coverage_all_pct"] = percent(summary["detected_any_post_count"], summary["attackers_total"])
    summary["coverage_eligible_pct"] = percent(summary["detected_fresh_count"], summary["eligible_count"])
    if summary["attackers_total"] == 0:
        status = "no_attackers"
    elif summary["eligible_count"] == 0:
        status = "none_eligible"
    elif summary["censored_count"] > 0:
        status = "partial_censored"
    else:
        status = "complete"
    summary["run_ttd_status"] = status
    summary["run_ttd_mean"] = None
    if status == "complete":
        summary["run_ttd_mean"] = float(np.mean(fresh))
    summary["run_ttd_mean_detected"] = None
    if len(fresh) > 0:
        summary["run_ttd_mean_detected"] = float(np.mean(fresh))
    summary["attackers"] = records
    return summary


def stake_before(stake, round_index, node, initial_stake):
    if round_index < 0:
        return initial_stake
    return float(stake[round_index][node])


def fpr_window(flagged, stake, honest, start, end, initial_stake):
    if start > end:
        raise ValueError("scoring window start must not exceed end")
    result = {}
    result["start"] = start
    result["end"] = end
    result["denominator"] = len(honest)
    ever = 0
    at_end = 0
    node_rounds = 0
    preexisting = 0
    fresh = 0
    slashed_in_window = 0
    lost_window = 0.0
    lost_cumulative = 0.0
    for node in honest:
        hit = False
        penalised = False
        for t in range(start, end + 1):
            if flagged[t][node]:
                hit = True
                node_rounds = node_rounds + 1
            if float(stake[t][node]) < stake_before(stake, t - 1, node, initial_stake):
                penalised = True
        if hit:
            ever = ever + 1
        if flagged[end][node]:
            at_end = at_end + 1
        already = start >= 1 and bool(flagged[start - 1][node])
        if already:
            preexisting = preexisting + 1
        elif hit:
            fresh = fresh + 1
        if penalised:
            slashed_in_window = slashed_in_window + 1
        lost_window = lost_window + (stake_before(stake, start - 1, node, initial_stake) - float(stake[end][node])) / initial_stake
        lost_cumulative = lost_cumulative + (initial_stake - float(stake[end][node])) / initial_stake
    rounds = end - start + 1
    result["ever_count"] = ever
    result["ever_pct"] = percent(ever, len(honest))
    result["end_count"] = at_end
    result["end_pct"] = percent(at_end, len(honest))
    result["node_round_count"] = node_rounds
    result["node_round_total"] = len(honest) * rounds
    result["node_round_pct"] = percent(node_rounds, len(honest) * rounds)
    result["preexisting_count"] = preexisting
    result["fresh_count"] = fresh
    result["fresh_pct"] = percent(fresh, len(honest))
    result["conditional_denominator"] = len(honest) - preexisting
    result["conditional_pct"] = percent(fresh, len(honest) - preexisting)
    result["slashed_nodes_in_window"] = slashed_in_window
    result["honest_stake_lost_window_pct"] = percent(lost_window, len(honest))
    result["honest_stake_lost_cumulative_pct"] = percent(lost_cumulative, len(honest))
    return result


def scoring_windows(schedule, first_malicious, attacks, T):
    windows = {}
    if schedule is not None:
        windows["event"] = [schedule["start"], schedule["end"]]
        if schedule["start"] >= 1:
            windows["pre_event"] = [0, schedule["start"] - 1]
        if schedule["end"] < T - 1:
            windows["post_event"] = [schedule["end"] + 1, T - 1]
    if attacks and first_malicious <= T - 1:
        windows["post_switch"] = [first_malicious, T - 1]
        if first_malicious >= 1:
            windows["pre_switch"] = [0, first_malicious - 1]
    windows["full_run"] = [0, T - 1]
    windows["endpoint"] = [T - 1, T - 1]
    return windows


def baseline_end(schedule, first_malicious, attacks, T):
    end = T
    if attacks:
        end = min(end, first_malicious)
    if schedule is not None:
        end = min(end, schedule["start"])
    return end - 1


def graph_accounting(log, designated, first_malicious, attacks, baseline_last):
    T = len(log["mis_size"])
    n = log["N"]
    pairs = n * (n - 1) // 2
    complete = []
    singleton = []
    singleton_ids = []
    attacker_rounds = 0
    attacker_rounds_post = 0
    singleton_attacker_rounds = 0
    for t in range(T):
        is_complete = int(log["edges"][t]) == pairs
        is_singleton = int(log["mis_size"][t]) == 1
        complete.append(is_complete)
        singleton.append(is_singleton)
        members = log["mis_members"][t]
        if is_singleton and members[0] not in singleton_ids:
            singleton_ids.append(members[0])
        member_attacker = False
        for node in designated:
            if node in members:
                member_attacker = True
        if member_attacker:
            attacker_rounds = attacker_rounds + 1
            if attacks and t >= first_malicious:
                attacker_rounds_post = attacker_rounds_post + 1
            if is_singleton:
                singleton_attacker_rounds = singleton_attacker_rounds + 1
    result = {}
    result["rounds"] = T
    result["complete_rounds"] = int(np.sum(complete))
    result["singleton_rounds"] = int(np.sum(singleton))
    result["frac_complete"] = result["complete_rounds"] / T
    result["frac_singleton"] = result["singleton_rounds"] / T
    result["first_complete_round"] = None
    result["first_singleton_round"] = None
    for t in range(T):
        if complete[t] and result["first_complete_round"] is None:
            result["first_complete_round"] = t
        if singleton[t] and result["first_singleton_round"] is None:
            result["first_singleton_round"] = t
    singleton_ids.sort()
    result["singleton_ids"] = singleton_ids
    result["singleton_attacker_rounds"] = singleton_attacker_rounds
    result["attacker_in_mis_rounds"] = attacker_rounds
    result["attacker_in_mis_rounds_post_switch"] = attacker_rounds_post
    result["node0_designated"] = 0 in designated
    result["density_mean"] = float(np.mean(log["density"]))
    result["density_max"] = float(np.max(log["density"]))
    result["mis_size_mean"] = float(np.mean(log["mis_size"]))
    result["mis_size_min"] = int(np.min(log["mis_size"]))
    result["baseline_last_round"] = baseline_last
    if baseline_last < 0:
        result["baseline_complete_rounds"] = None
        result["baseline_singleton_rounds"] = None
        result["baseline_graph_degenerate"] = None
    else:
        baseline_complete = 0
        baseline_singleton = 0
        for t in range(baseline_last + 1):
            if complete[t]:
                baseline_complete = baseline_complete + 1
            if singleton[t]:
                baseline_singleton = baseline_singleton + 1
        result["baseline_complete_rounds"] = baseline_complete
        result["baseline_singleton_rounds"] = baseline_singleton
        result["baseline_graph_degenerate"] = baseline_complete > 0 or baseline_singleton > 0
    return result


def first_recovery(curve, reference, event_end, epsilon, hold):
    last = len(curve) - 1
    for t in range(event_end + 1, last + 1):
        if t + hold - 1 > last:
            return None
        inside = True
        for k in range(hold):
            if abs(float(curve[t + k]) - reference) >= epsilon:
                inside = False
                break
        if inside:
            return t - event_end
    return None


def recovery_accounting(trust, stake, flagged, honest, event_start, event_end, epsilon, initial_stake):
    T = len(trust)
    mean_curve = []
    for t in range(T):
        total = 0.0
        for node in honest:
            total = total + float(trust[t][node])
        mean_curve.append(total / len(honest))
    reference = mean_curve[event_start - 1]
    result = {}
    result["reference_round"] = event_start - 1
    result["reference_mean_trust"] = reference
    result["run_recovery"] = first_recovery(mean_curve, reference, event_end, epsilon, 1)
    result["run_recovery_sustained3"] = first_recovery(mean_curve, reference, event_end, epsilon, 3)
    node_rounds = []
    node_sustained = []
    for node in honest:
        column = []
        for t in range(T):
            column.append(float(trust[t][node]))
        node_rounds.append(first_recovery(column, column[event_start - 1], event_end, epsilon, 1))
        node_sustained.append(first_recovery(column, column[event_start - 1], event_end, epsilon, 3))
    shares = {}
    for limit in [3, 4, 5, 10]:
        count = 0
        for value in node_rounds:
            if value is not None and value <= limit:
                count = count + 1
        shares["within_" + str(limit)] = percent(count, len(honest))
    never = 0
    for value in node_rounds:
        if value is None:
            never = never + 1
    result["node_recovery_rounds"] = node_rounds
    result["node_recovery_sustained3"] = node_sustained
    result["node_recovered_share_pct"] = shares
    result["node_never_recovered"] = never
    minimum = 1.0
    minimum_mean = 1.0
    flagged_nodes = 0
    flag_node_rounds = 0
    penalties_max = 0
    for t in range(event_start, event_end + 1):
        minimum_mean = min(minimum_mean, mean_curve[t])
    for node in honest:
        node_flagged = False
        penalties = 0
        for t in range(event_start, event_end + 1):
            minimum = min(minimum, float(trust[t][node]))
            if flagged[t][node]:
                node_flagged = True
                flag_node_rounds = flag_node_rounds + 1
            if float(stake[t][node]) < stake_before(stake, t - 1, node, initial_stake):
                penalties = penalties + 1
        if node_flagged:
            flagged_nodes = flagged_nodes + 1
        penalties_max = max(penalties_max, penalties)
    persisting = 0
    lost_event_end = 0.0
    lost_final = 0.0
    for position in range(len(honest)):
        node = honest[position]
        lost_event_end = lost_event_end + (initial_stake - float(stake[event_end][node])) / initial_stake
        lost_final = lost_final + (initial_stake - float(stake[T - 1][node])) / initial_stake
        if node_rounds[position] is not None and float(stake[T - 1][node]) < initial_stake:
            persisting = persisting + 1
    harm = {}
    harm["min_honest_trust_during_event"] = minimum
    harm["min_mean_honest_trust_during_event"] = minimum_mean
    harm["honest_nodes_flagged_during_event"] = flagged_nodes
    harm["honest_flag_node_rounds_during_event"] = flag_node_rounds
    harm["max_penalties_per_honest_node_during_event"] = penalties_max
    harm["honest_stake_lost_at_event_end_pct"] = percent(lost_event_end, len(honest))
    harm["honest_stake_lost_at_horizon_pct"] = percent(lost_final, len(honest))
    harm["nodes_trust_recovered_but_stake_not_restored"] = persisting
    result["harm"] = harm
    result["honest_mean_curve"] = mean_curve
    return result


def restricted_mean_ttd(fresh_values, censored_count, horizon):
    durations = []
    observed = []
    for value in fresh_values:
        durations.append(value)
        observed.append(True)
    for k in range(censored_count):
        durations.append(horizon)
        observed.append(False)
    if len(durations) == 0:
        return None
    return restricted_mean(durations, observed, horizon)


def improvement_from_means(mean_new, mean_old):
    if mean_new is None or mean_old is None or mean_old == 0:
        return None
    return 100.0 * (1.0 - mean_new / mean_old)
