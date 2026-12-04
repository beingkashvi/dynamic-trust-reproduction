import math

import numpy as np


def time_to_detection(trust, node, T_switch, tau):
    T = trust.shape[0]
    for t in range(T_switch, T):
        if trust[t, node] < tau:
            return t - T_switch + 1
    return T - T_switch + 1


def fpr_ever(trust, honest, tau, start, end):
    if len(honest) == 0:
        return 0.0
    count = 0
    for node in honest:
        for t in range(start, end + 1):
            if trust[t, node] < tau:
                count = count + 1
                break
    return 100.0 * count / len(honest)


def fpr_end(trust, honest, tau, round_index):
    if len(honest) == 0:
        return 0.0
    count = 0
    for node in honest:
        if trust[round_index, node] < tau:
            count = count + 1
    return 100.0 * count / len(honest)


def fpr_rate(trust, honest, tau, start, end):
    if len(honest) == 0:
        return 0.0
    flagged = 0
    total = 0
    for node in honest:
        for t in range(start, end + 1):
            total = total + 1
            if trust[t, node] < tau:
                flagged = flagged + 1
    return 100.0 * flagged / total


def stake_lost(stake, honest, initial_stake, round_index):
    if len(honest) == 0:
        return 0.0
    total = 0.0
    for node in honest:
        total = total + (initial_stake - stake[round_index, node]) / initial_stake
    return 100.0 * total / len(honest)


def recovery_rounds(mean_trust, crash_start, crash_end, tolerance):
    pre_start = max(0, crash_start - 10)
    total = 0.0
    for t in range(pre_start, crash_start):
        total = total + mean_trust[t]
    pre_crash = total / (crash_start - pre_start)
    for t in range(crash_end + 1, len(mean_trust)):
        if abs(mean_trust[t] - pre_crash) <= tolerance:
            return t - crash_end
    return None


def mean_trust_over(trust, nodes):
    T = trust.shape[0]
    means = []
    for t in range(T):
        total = 0.0
        for node in nodes:
            total = total + trust[t, node]
        means.append(total / len(nodes))
    return means


def detection_record(flagged, node, start, end):
    record = {}
    record["at_risk_rounds"] = end - start + 1
    record["detected"] = False
    record["delay"] = None
    record["censor_time"] = None
    for t in range(start, end + 1):
        if flagged[t, node]:
            record["detected"] = True
            record["delay"] = t - start + 1
            return record
    record["censor_time"] = end - start + 1
    return record


def detection_summary(records):
    summary = {}
    summary["count"] = len(records)
    detected = []
    for record in records:
        if record["detected"]:
            detected.append(record["delay"])
    summary["detected"] = len(detected)
    if len(records) == 0:
        summary["detection_rate"] = None
    else:
        summary["detection_rate"] = 100.0 * len(detected) / len(records)
    if len(detected) == 0:
        summary["conditional_delay"] = None
    else:
        summary["conditional_delay"] = float(np.mean(detected))
    return summary


def present_mask(result):
    if result.get("absent") is None:
        return np.ones(result["flagged"].shape, dtype=bool)
    return np.logical_not(result["absent"])


def fpr_ever_flagged(flagged, present, honest, start, end):
    eligible = 0
    count = 0
    for node in honest:
        seen = False
        hit = False
        for t in range(start, end + 1):
            if present[t, node]:
                seen = True
                if flagged[t, node]:
                    hit = True
        if seen:
            eligible = eligible + 1
            if hit:
                count = count + 1
    if eligible == 0:
        return None
    return 100.0 * count / eligible


def fpr_end_flagged(flagged, present, honest, round_index):
    eligible = 0
    count = 0
    for node in honest:
        if present[round_index, node]:
            eligible = eligible + 1
            if flagged[round_index, node]:
                count = count + 1
    if eligible == 0:
        return None
    return 100.0 * count / eligible


def fpr_node_rounds(flagged, present, honest, start, end):
    eligible = 0
    count = 0
    for node in honest:
        for t in range(start, end + 1):
            if present[t, node]:
                eligible = eligible + 1
                if flagged[t, node]:
                    count = count + 1
    if eligible == 0:
        return None
    return 100.0 * count / eligible


def node_recovery(trust, node, event_start, event_end, epsilon, hold):
    record = {}
    reference = float(trust[event_start - 1, node])
    record["reference"] = reference
    record["recovered"] = False
    record["rounds"] = None
    last = trust.shape[0] - 1
    record["observed_rounds"] = last - event_end
    for t in range(event_end + 1, last + 1):
        if t + hold - 1 > last:
            break
        inside = True
        for k in range(hold):
            if abs(float(trust[t + k, node]) - reference) >= epsilon:
                inside = False
                break
        if inside:
            record["recovered"] = True
            record["rounds"] = t - event_end
            return record
    return record


def kaplan_meier(durations, observed):
    times = []
    for index in range(len(durations)):
        if observed[index] and durations[index] not in times:
            times.append(durations[index])
    times.sort()
    curve = []
    survival = 1.0
    for time_point in times:
        at_risk = 0
        events = 0
        for index in range(len(durations)):
            if durations[index] >= time_point:
                at_risk = at_risk + 1
            if observed[index] and durations[index] == time_point:
                events = events + 1
        survival = survival * (1.0 - events / at_risk)
        curve.append({"time": time_point, "survival": survival, "at_risk": at_risk, "events": events})
    return curve


def restricted_mean(durations, observed, horizon):
    curve = kaplan_meier(durations, observed)
    total = 0.0
    previous_time = 0
    previous_survival = 1.0
    for point in curve:
        if point["time"] > horizon:
            break
        total = total + previous_survival * (point["time"] - previous_time)
        previous_time = point["time"]
        previous_survival = point["survival"]
    total = total + previous_survival * (horizon - previous_time)
    return total


def paired_difference(first, second):
    differences = []
    for index in range(len(first)):
        if first[index] is None or second[index] is None:
            continue
        differences.append(float(first[index]) - float(second[index]))
    result = {}
    result["n"] = len(differences)
    if len(differences) == 0:
        result["mean"] = None
        result["ci_low"] = None
        result["ci_high"] = None
        return result
    mean = float(np.mean(differences))
    if len(differences) > 1:
        std = float(np.std(differences, ddof=1))
    else:
        std = 0.0
    half = 1.96 * std / math.sqrt(len(differences))
    result["mean"] = mean
    result["ci_low"] = mean - half
    result["ci_high"] = mean + half
    return result
