import numpy as np

from dtd.journal_metrics import baseline_end, detection_accounting, fpr_window, graph_accounting, recovery_accounting, scoring_windows
from dtd.mis import EXACT_BUDGET


def to_plain(value):
    if isinstance(value, dict):
        result = {}
        for key in value:
            result[str(key)] = to_plain(value[key])
        return result
    if isinstance(value, (list, tuple)):
        result = []
        for item in value:
            result.append(to_plain(item))
        return result
    if isinstance(value, np.ndarray):
        return to_plain(value.tolist())
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        number = float(value)
        if number != number:
            return None
        return number
    if isinstance(value, float) and value != value:
        return None
    return value


def malicious_nodes(generated):
    nodes = []
    malicious = generated["malicious"]
    for node in range(malicious.shape[1]):
        if bool(malicious[:, node].any()):
            nodes.append(node)
    return nodes


def group_counts(params, generated):
    truly = malicious_nodes(generated)
    groups = {}
    groups["attacker_state"] = params["attacker_state"]
    groups["designated"] = generated["designated"]
    groups["designated_count"] = len(generated["designated"])
    groups["truly_malicious"] = truly
    groups["truly_malicious_count"] = len(truly)
    groups["honestly_behaving_count"] = params["N"] - len(truly)
    groups["honest_counted"] = generated["honest"]
    groups["honest_counted_count"] = len(generated["honest"])
    groups["designated_but_dormant_count"] = len(generated["designated"]) - len(truly)
    groups["node0_designated"] = 0 in generated["designated"]
    return groups


def series_summary(values, start, end):
    window = []
    for t in range(start, end + 1):
        window.append(float(values[t]))
    return {"mean": float(np.mean(window)), "min": float(np.min(window)), "max": float(np.max(window))}


def parameter_summary(log, params, primary):
    T = log["T"]
    summary = {}
    summary["alpha_role"] = log["alpha_role"]
    summary["beta_role"] = log["alpha_role"]
    summary["beta_mode"] = params["beta_mode"]
    summary["beta_value_configured"] = params["beta_value"]
    summary["sigma_normal_first"] = float(log["sigma_normal"][0])
    summary["sigma_normal_last"] = float(log["sigma_normal"][T - 1])
    summary["beta_effective_first"] = float(log["beta_effective"][0])
    summary["beta_star_first"] = float(log["beta_star"][0])
    summary["alpha_all"] = series_summary(log["alpha"], 0, T - 1)
    summary["alpha_primary_window"] = series_summary(log["alpha"], primary[0], primary[1])
    summary["sigma_all"] = series_summary(log["sigma"], 0, T - 1)
    summary["sigma_primary_window"] = series_summary(log["sigma"], primary[0], primary[1])
    summary["theta_first"] = float(log["theta"][0])
    summary["theta_last"] = float(log["theta"][T - 1])
    first = params["first_malicious_round"]
    if first < T:
        summary["alpha_at_first_malicious_round"] = float(log["alpha"][first])
        summary["sigma_at_first_malicious_round"] = float(log["sigma"][first])
    return summary


def trust_summary(log, honest, designated, first, baseline_last, attacks):
    T = log["T"]
    result = {}
    if len(honest) > 0:
        if baseline_last >= 0:
            result["honest_mean_trust_at_baseline_end"] = float(np.mean(log["trust"][baseline_last, honest]))
            result["honest_min_trust_at_baseline_end"] = float(np.min(log["trust"][baseline_last, honest]))
        result["honest_mean_trust_at_horizon"] = float(np.mean(log["trust"][T - 1, honest]))
        result["honest_min_trust_overall"] = float(np.min(log["trust"][:, honest]))
    if attacks and len(designated) > 0:
        if first >= 1:
            result["attacker_mean_trust_before_switch"] = float(np.mean(log["trust"][first - 1, designated]))
        if first < T:
            result["attacker_mean_trust_at_switch"] = float(np.mean(log["trust"][first, designated]))
    return result


def stake_summary(log, honest, designated, initial):
    T = log["T"]
    result = {}
    honest_lost = 0.0
    for node in honest:
        honest_lost = honest_lost + (initial - float(log["stake"][T - 1, node])) / initial
    attacker_lost = 0.0
    for node in designated:
        attacker_lost = attacker_lost + (initial - float(log["stake"][T - 1, node])) / initial
    result["honest_stake_lost_at_horizon_pct"] = None
    result["attacker_stake_lost_at_horizon_pct"] = None
    if len(honest) > 0:
        result["honest_stake_lost_at_horizon_pct"] = 100.0 * honest_lost / len(honest)
    if len(designated) > 0:
        result["attacker_stake_lost_at_horizon_pct"] = 100.0 * attacker_lost / len(designated)
    return result


def audit_summary(log):
    T = log["T"]
    certified = 0
    equal = 0
    mismatch = 0
    member_differs = 0
    uncertified = 0
    differing_rounds = []
    for t in range(T):
        if not log["exact_certified"][t]:
            uncertified = uncertified + 1
            continue
        certified = certified + 1
        if int(log["exact_size"][t]) == int(log["mis_size"][t]):
            equal = equal + 1
        else:
            mismatch = mismatch + 1
            differing_rounds.append(t)
        if list(log["exact_members"][t]) != list(log["mis_members"][t]):
            member_differs = member_differs + 1
    result = {}
    result["exact_solver_budget_calls"] = EXACT_BUDGET["calls"]
    result["rule"] = "size agreement counted only in rounds where the exact solver is certified; membership differences reported even when sizes match"
    result["rounds"] = T
    result["certified_rounds"] = certified
    result["uncertified_rounds"] = uncertified
    result["size_equal_rounds"] = equal
    result["size_mismatch_rounds"] = mismatch
    result["size_mismatch_round_indices"] = differing_rounds
    result["membership_differs_rounds"] = member_differs
    return result


def compact_trace(log, honest, designated, store_curves):
    T = log["T"]
    trace = {}
    honest_counts = []
    attacker_counts = []
    complete = []
    pairs = log["N"] * (log["N"] - 1) // 2
    for t in range(T):
        honest_count = 0
        for node in honest:
            if log["flagged"][t, node]:
                honest_count = honest_count + 1
        attacker_count = 0
        for node in designated:
            if log["flagged"][t, node]:
                attacker_count = attacker_count + 1
        honest_counts.append(honest_count)
        attacker_counts.append(attacker_count)
        if int(log["edges"][t]) == pairs:
            complete.append(1)
        else:
            complete.append(0)
    trace["honest_flagged_count"] = honest_counts
    trace["attacker_flagged_count"] = attacker_counts
    trace["mis_size"] = log["mis_size"]
    trace["complete_graph"] = complete
    if store_curves:
        means = []
        for t in range(T):
            if len(honest) > 0:
                means.append(float(np.mean(log["trust"][t, honest])))
            else:
                means.append(None)
        trace["honest_mean_trust"] = means
        if len(designated) > 0:
            attacker_means = []
            for t in range(T):
                attacker_means.append(float(np.mean(log["trust"][t, designated])))
            trace["attacker_mean_trust"] = attacker_means
        trace["alpha"] = log["alpha"]
        trace["sigma"] = log["sigma"]
    return trace


def full_trace(log):
    trace = {}
    for key in ["sigma", "sigma_normal", "beta_effective", "beta_star", "alpha", "theta", "edges", "density", "mis_size", "consensus", "trust", "flagged", "penalty", "stake", "averages", "mis_members", "mis_order"]:
        trace[key] = log[key]
    trace["alpha_role"] = log["alpha_role"]
    return trace


def build_record(cell, params, seed, generated, log, provenance):
    T = params["T"]
    first = params["first_malicious_round"]
    attacks = params["attacker_state"] == "active"
    designated = generated["designated"]
    honest = generated["honest"]
    schedule = cell["schedule"]
    windows = scoring_windows(schedule, first, attacks, T)
    if cell["primary_window"] not in windows:
        raise ValueError("primary window " + cell["primary_window"] + " is not defined for cell " + cell["cell_id"])
    fpr = {}
    for name in windows:
        bounds = windows[name]
        fpr[name] = fpr_window(log["flagged"], log["stake"], honest, bounds[0], bounds[1], params["initial_stake"])
    baseline_last = baseline_end(schedule, first, attacks, T)
    record = {}
    record["provenance"] = provenance
    record["groups"] = group_counts(params, generated)
    record["scoring_windows"] = windows
    record["primary_window"] = cell["primary_window"]
    record["fpr"] = fpr
    record["baseline_last_round"] = baseline_last
    if baseline_last >= 0:
        record["baseline_flags"] = fpr_window(log["flagged"], log["stake"], honest, 0, baseline_last, params["initial_stake"])
    else:
        record["baseline_flags"] = None
    record["detection"] = None
    if attacks:
        record["detection"] = detection_accounting(log["flagged"], designated, first, T)
    record["graph"] = graph_accounting(log, designated, first, attacks, baseline_last)
    record["parameters"] = parameter_summary(log, params, windows[cell["primary_window"]])
    record["trust"] = trust_summary(log, honest, designated, first, baseline_last, attacks)
    record["stake"] = stake_summary(log, honest, designated, params["initial_stake"])
    record["recovery"] = None
    if cell["recovery"] is not None:
        spec = cell["recovery"]
        recovery = recovery_accounting(log["trust"], log["stake"], log["flagged"], honest, spec["start"], spec["end"], spec["epsilon"], params["initial_stake"])
        del recovery["honest_mean_curve"]
        record["recovery"] = recovery
    record["audit"] = None
    if cell["audit_exact"]:
        record["audit"] = audit_summary(log)
    record["trace"] = compact_trace(log, honest, designated, cell["store_curves"])
    return to_plain(record)
