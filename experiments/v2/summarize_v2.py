import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import numpy as np

from dtd.metrics import kaplan_meier, paired_difference, recovery_rounds, restricted_mean
from experiments import common
from experiments.summarize import describe
from experiments.v2 import common_v2 as v2
from experiments.v2 import paper_experiments as pe
from experiments.v2 import verdicts_v2 as vd

SUMMARY_TAIL = ["metric", "runs", "n", "mean", "std", "ci_low", "ci_high"]
PROFILES_RUN = ["paper_literal", "paper_prose_gamma", "historical_v1"]
PRIMARY_PROFILE = "paper_literal"

CLAIM_COLUMNS = [
    "claim_id", "claim", "paper_location", "paper_value", "paper_estimand", "profile", "method", "config", "our_estimand",
    "comparable", "ours_mean", "ours_ci_low", "ours_ci_high", "ours_n", "comparator", "compared_mean", "compared_ci_low",
    "compared_ci_high", "paired_diff_mean", "paired_diff_ci_low", "paired_diff_ci_high", "numeric_verdict",
    "direction_verdict", "trend_verdict", "note",
]


def load(profile, key):
    return common.read_rows(v2.raw_file(profile, key))


def matches(row, match):
    for column in match:
        if str(row[column]) != str(match[column]):
            return False
    return True


def select(rows, match):
    selected = []
    for row in rows:
        if matches(row, match):
            selected.append(row)
    return selected


def number(text):
    if text == "" or text is None:
        return None
    return float(text)


def column_values(rows, metric):
    values = []
    for row in rows:
        value = number(row[metric])
        if value is not None:
            values.append(value)
    return values


def stats_for(rows, match, metric):
    selected = select(rows, match)
    stats = describe(column_values(selected, metric))
    stats["runs"] = len(selected)
    return stats


def by_seed(rows, match, metric):
    values = {}
    for row in select(rows, match):
        values[row["seed"]] = number(row[metric])
    return values


def paired(rows_first, match_first, rows_second, match_second, metric):
    first = by_seed(rows_first, match_first, metric)
    second = by_seed(rows_second, match_second, metric)
    left = []
    right = []
    for seed in first:
        if seed in second:
            left.append(first[seed])
            right.append(second[seed])
    return paired_difference(left, right)


def write_summary(profile, key):
    spec = pe.EXPERIMENTS[key]
    rows = load(profile, key)
    order = []
    groups = {}
    for row in rows:
        label = row["method"]
        for column in spec["config_columns"]:
            label = label + "|" + row[column]
        if label not in groups:
            groups[label] = []
            order.append(label)
        groups[label].append(row)
    columns = ["profile", "experiment", "method"]
    for column in spec["config_columns"]:
        columns.append(column)
    for column in SUMMARY_TAIL:
        columns.append(column)
    output = []
    for label in order:
        group = groups[label]
        for metric in spec["metrics"]:
            if metric == "delays":
                continue
            stats = describe(column_values(group, metric))
            out = {}
            out["profile"] = profile
            out["experiment"] = key
            out["method"] = group[0]["method"]
            for column in spec["config_columns"]:
                out[column] = group[0][column]
            out["metric"] = metric
            out["runs"] = len(group)
            out["n"] = stats["n"]
            out["mean"] = common.clean_value(stats["mean"])
            out["std"] = common.clean_value(stats["std"])
            out["ci_low"] = common.clean_value(stats["ci_low"])
            out["ci_high"] = common.clean_value(stats["ci_high"])
            output.append(out)
    path = os.path.join(v2.folder(profile, "summary"), key + "_summary.csv")
    common.write_rows(path, columns, output)
    return path


def parse_delays(text):
    records = []
    if text == "":
        return records
    for part in text.split(";"):
        if part.startswith("c"):
            records.append({"detected": False, "time": int(part[1:])})
        else:
            records.append({"detected": True, "time": int(part)})
    return records


DETECTION_SOURCES = [["e1", []], ["e4", ["sweep", "beta", "gamma"]], ["e5", ["N", "n_attackers"]], ["e6", ["n_attackers"]]]


def pooled_detection(profile):
    pooled_rows = []
    km_rows = []
    for source in DETECTION_SOURCES:
        key = source[0]
        config_columns = source[1]
        rows = load(profile, key)
        groups = {}
        order = []
        for row in rows:
            if row.get("delays") is None or (key == "e4" and row["sweep"] != "detection"):
                continue
            label = row["method"]
            for column in config_columns:
                label = label + "|" + row[column]
            if label not in groups:
                groups[label] = []
                order.append(label)
            groups[label].append(row)
        for label in order:
            group = groups[label]
            durations = []
            observed = []
            delays = []
            horizon = int(group[0]["at_risk_rounds"])
            for row in group:
                for record in parse_delays(row["delays"]):
                    durations.append(record["time"])
                    observed.append(record["detected"])
                    if record["detected"]:
                        delays.append(record["time"])
            stats = describe(delays)
            out = {}
            out["profile"] = profile
            out["experiment"] = key
            out["group"] = label
            out["runs"] = len(group)
            out["attackers"] = len(durations)
            out["detected"] = len(delays)
            out["detection_rate"] = common.clean_value(100.0 * len(delays) / len(durations))
            out["conditional_delay_mean"] = common.clean_value(stats["mean"])
            out["conditional_delay_ci_low"] = common.clean_value(stats["ci_low"])
            out["conditional_delay_ci_high"] = common.clean_value(stats["ci_high"])
            out["horizon"] = horizon
            out["restricted_mean_delay"] = common.clean_value(restricted_mean(durations, observed, horizon))
            pooled_rows.append(out)
            for point in kaplan_meier(durations, observed):
                km_rows.append({"profile": profile, "experiment": key, "group": label, "time": point["time"],
                                "undetected_share": common.clean_value(point["survival"]), "at_risk": point["at_risk"], "events": point["events"]})
    summary = v2.folder(profile, "summary")
    columns = ["profile", "experiment", "group", "runs", "attackers", "detected", "detection_rate", "conditional_delay_mean",
               "conditional_delay_ci_low", "conditional_delay_ci_high", "horizon", "restricted_mean_delay"]
    common.write_rows(os.path.join(summary, "detection_pooled.csv"), columns, pooled_rows)
    common.write_rows(os.path.join(summary, "detection_km.csv"), ["profile", "experiment", "group", "time", "undetected_share", "at_risk", "events"], km_rows)
    return pooled_rows


def averaged_curve(profile):
    curves = {}
    for row in common.read_rows(v2.curves_file(profile, "e3")):
        values = []
        t = 0
        while ("t" + str(t)) in row:
            values.append(float(row["t" + str(t)]))
            t = t + 1
        if row["method"] not in curves:
            curves[row["method"]] = []
        curves[row["method"]].append(values)
    rows = []
    results = {}
    for method in v2.ALL_METHODS:
        if method not in curves:
            continue
        averaged = np.mean(np.array(curves[method]), axis=0)
        recovery = recovery_rounds(averaged, pe.CRASH_START, pe.CRASH_END, pe.EPSILON)
        row = {}
        row["profile"] = profile
        row["method"] = method
        row["runs"] = len(curves[method])
        row["pre_crash_mean"] = common.clean_value(common.mean_over(averaged, pe.CRASH_START - 10, pe.CRASH_START - 1))
        row["min_during_crash"] = common.clean_value(common.min_over(averaged, pe.CRASH_START, pe.CRASH_END))
        row["value_at_end"] = common.clean_value(averaged[-1])
        if recovery is None:
            row["recovery_rounds"] = "not recovered"
        else:
            row["recovery_rounds"] = recovery
        rows.append(row)
        results[method] = recovery
    columns = ["profile", "method", "runs", "pre_crash_mean", "min_during_crash", "value_at_end", "recovery_rounds"]
    common.write_rows(os.path.join(v2.folder(profile, "summary"), "e3_averaged_curve.csv"), columns, rows)
    return results


def point(value):
    if value is None:
        return {"mean": None, "ci_low": None, "ci_high": None, "n": 0}
    return {"mean": value, "ci_low": value, "ci_high": value, "n": 1}


def make_claim(fields):
    row = {}
    for column in CLAIM_COLUMNS:
        row[column] = ""
    for name in fields:
        if name in ["ours", "compared", "paired", "spec", "direction_sign", "trend_sign"]:
            continue
        row[name] = fields[name]
    spec = fields.get("spec")
    if spec is not None:
        row["paper_value"] = spec["text"]
    ours = fields.get("ours")
    if ours is not None:
        row["ours_mean"] = round_or_blank(ours["mean"])
        row["ours_ci_low"] = round_or_blank(ours["ci_low"])
        row["ours_ci_high"] = round_or_blank(ours["ci_high"])
        row["ours_n"] = ours["n"]
    compared = fields.get("compared")
    if compared is not None:
        row["compared_mean"] = round_or_blank(compared["mean"])
        row["compared_ci_low"] = round_or_blank(compared["ci_low"])
        row["compared_ci_high"] = round_or_blank(compared["ci_high"])
    pair = fields.get("paired")
    if pair is not None:
        row["paired_diff_mean"] = round_or_blank(pair["mean"])
        row["paired_diff_ci_low"] = round_or_blank(pair["ci_low"])
        row["paired_diff_ci_high"] = round_or_blank(pair["ci_high"])
    row["numeric_verdict"] = vd.numeric_verdict(spec, ours, fields.get("comparable", "partly"))
    row["direction_verdict"] = vd.direction_verdict(pair, fields.get("direction_sign", 0))
    row["trend_verdict"] = vd.trend_verdict(pair, fields.get("trend_sign", 0))
    if row["trend_verdict"] != "not applicable":
        row["direction_verdict"] = "not applicable"
    return row


def round_or_blank(value):
    if value is None:
        return ""
    return round(float(value), 4)


TTD_ESTIMAND = "mean over runs of the per-run mean delay of detected attackers (rounds, first attacked round = 1); detection rate reported separately"
FPR_D12A = "D12a: % of honest nodes flagged at least once in rounds 100-139"
FPR_D12B = "D12b: % of honest nodes flagged in round 139"
FPR_D12C = "D12c: % of honest node-rounds flagged in rounds 100-139"
PAPER_FPR = "% of honest nodes incorrectly flagged during high-volatility events (window and timing undefined)"
PAPER_TTD = "average rounds for a malicious node's trust to drop below tau, 100 runs (indexing and never-detected handling undefined)"


def static_tracks():
    return [["static_raw", "track A (literal Eq. 2)"], ["static_mean", "track B (time-averaged, not literal)"]]


def claims_e1(profile, rows, claims):
    location = "Sec. 7.2, Table 4 and Fig. 3 (p. 16)"
    for track in static_tracks():
        method = track[0]
        claims.append(make_claim({
            "claim_id": "E1-ttd-" + method, "claim": "Static TtD 9.0 rounds (" + track[1] + ")", "paper_location": location,
            "spec": vd.spec_value(9.0), "paper_estimand": PAPER_TTD, "profile": profile, "method": method,
            "our_estimand": TTD_ESTIMAND, "comparable": "partly", "ours": stats_for(rows, {"method": method}, "detect_delay_mean"),
            "comparator": "aewma", "compared": stats_for(rows, {"method": "aewma"}, "detect_delay_mean"),
            "paired": paired(rows, {"method": method}, rows, {"method": "aewma"}, "ttd_v1_convention"), "direction_sign": 1,
            "note": "detection rate " + text_of(stats_for(rows, {"method": method}, "detect_rate")) + "%; honest D12c before the attack " + text_of(stats_for(rows, {"method": method}, "fpr_d12c_pre")) + "%; paired difference uses never-detected = 41",
        }))
    claims.append(make_claim({
        "claim_id": "E1-ttd-aewma", "claim": "AEWMA TtD 1.7 rounds", "paper_location": location, "spec": vd.spec_value(1.7),
        "paper_estimand": PAPER_TTD, "profile": profile, "method": "aewma", "our_estimand": TTD_ESTIMAND, "comparable": "partly",
        "ours": stats_for(rows, {"method": "aewma"}, "detect_delay_mean"),
        "note": "detection rate " + text_of(stats_for(rows, {"method": "aewma"}, "detect_rate")) + "%",
    }))
    for track in static_tracks():
        method = track[0]
        static_ttd = by_seed(rows, {"method": method}, "ttd_v1_convention")
        aewma_ttd = by_seed(rows, {"method": "aewma"}, "ttd_v1_convention")
        per_seed = []
        static_list = []
        aewma_list = []
        for seed in static_ttd:
            if seed in aewma_ttd and static_ttd[seed] is not None and aewma_ttd[seed] is not None and static_ttd[seed] > 0:
                per_seed.append(100.0 * (1.0 - aewma_ttd[seed] / static_ttd[seed]))
                static_list.append(static_ttd[seed])
                aewma_list.append(aewma_ttd[seed])
        ratio = vd.improvement_percent(static_list, aewma_list)
        claims.append(make_claim({
            "claim_id": "E1-improvement-" + method, "claim": "TtD improvement 81% (" + track[1] + ")", "paper_location": location,
            "spec": vd.spec_value(81.0), "paper_estimand": "100 x (9.0 - 1.7) / 9.0", "profile": profile, "method": "aewma",
            "comparator": method, "our_estimand": "per-seed matched 100 x (1 - TtD_aewma / TtD_static), never-detected = 41",
            "comparable": "partly", "ours": describe(per_seed),
            "paired": paired(rows, {"method": method}, rows, {"method": "aewma"}, "ttd_v1_convention"), "direction_sign": 1,
            "note": "ratio of matched means 100 x (S - A) / S = " + text_value(ratio),
        }))


def text_of(stats):
    if stats["mean"] is None:
        return "n/a"
    return str(round(stats["mean"], 2)) + " [" + str(round(stats["ci_low"], 2)) + ", " + str(round(stats["ci_high"], 2)) + "]"


def text_value(value):
    if value is None:
        return "n/a"
    return str(round(value, 2))


def claims_e2(profile, rows, claims):
    location = "Sec. 7.2-7.3, Table 4 (p. 16) and Fig. 4 (p. 17)"
    estimands = [["fpr_d12a", FPR_D12A, "partly"], ["fpr_d12b", FPR_D12B, "partly"], ["fpr_d12c", FPR_D12C, "no"]]
    for estimand in estimands:
        metric = estimand[0]
        for method in v2.ALL_METHODS:
            claims.append(make_claim({
                "claim_id": "E2-fpr1-" + method + "-" + metric, "claim": "FPR at 1x is 0% (" + method + ")", "paper_location": location,
                "spec": vd.spec_value(0.0), "paper_estimand": PAPER_FPR, "profile": profile, "method": method, "config": "gamma=1",
                "our_estimand": estimand[1], "comparable": estimand[2], "ours": stats_for(rows, {"method": method, "gamma": 1}, metric),
            }))
        for track in static_tracks():
            method = track[0]
            claims.append(make_claim({
                "claim_id": "E2-fpr5-" + method + "-" + metric, "claim": "Static FPR at 5x is 7.1% (" + track[1] + ")", "paper_location": location,
                "spec": vd.spec_value(7.1), "paper_estimand": PAPER_FPR, "profile": profile, "method": method, "config": "gamma=5",
                "our_estimand": estimand[1], "comparable": estimand[2], "ours": stats_for(rows, {"method": method, "gamma": 5}, metric),
                "comparator": "aewma", "compared": stats_for(rows, {"method": "aewma", "gamma": 5}, metric),
                "paired": paired(rows, {"method": method, "gamma": 5}, rows, {"method": "aewma", "gamma": 5}, metric), "direction_sign": 1,
                "note": "direction: paper says static flags more honest nodes than AEWMA at 5x",
            }))
        claims.append(make_claim({
            "claim_id": "E2-fpr5-aewma-" + metric, "claim": "AEWMA FPR at 5x is 0.4%", "paper_location": location,
            "spec": vd.spec_value(0.4), "paper_estimand": PAPER_FPR, "profile": profile, "method": "aewma", "config": "gamma=5",
            "our_estimand": estimand[1], "comparable": estimand[2], "ours": stats_for(rows, {"method": "aewma", "gamma": 5}, metric),
        }))
    for track in static_tracks():
        method = track[0]
        static_values = by_seed(rows, {"method": method, "gamma": 5}, "fpr_d12a")
        aewma_values = by_seed(rows, {"method": "aewma", "gamma": 5}, "fpr_d12a")
        static_list = []
        aewma_list = []
        for seed in static_values:
            if seed in aewma_values:
                static_list.append(static_values[seed])
                aewma_list.append(aewma_values[seed])
        claims.append(make_claim({
            "claim_id": "E2-improvement-" + method, "claim": "FPR reduction 94% at 5x (" + track[1] + ")", "paper_location": "Sec. 7.2, Table 4 (p. 16)",
            "spec": vd.spec_value(94.0), "paper_estimand": "100 x (7.1 - 0.4) / 7.1", "profile": profile, "method": "aewma", "comparator": method,
            "config": "gamma=5", "our_estimand": "ratio of matched means of D12a, 100 x (S - A) / S (point estimate only)", "comparable": "partly",
            "ours": point(vd.improvement_percent(static_list, aewma_list)),
            "paired": paired(rows, {"method": method, "gamma": 5}, rows, {"method": "aewma", "gamma": 5}, "fpr_d12a"), "direction_sign": 1,
            "note": "undefined when the static FPR is 0",
        }))


def claims_e3(profile, rows, claims, averaged):
    location = "Sec. 7.3 (pp. 16-17) and Fig. 5 (p. 18)"
    for method in v2.ALL_METHODS:
        claims.append(make_claim({
            "claim_id": "E3-pre-" + method, "claim": "Pre-crash honest trust about 0.92 (" + method + ")", "paper_location": location,
            "spec": vd.spec_value(0.92), "paper_estimand": "average honest trust, rounds 0-74", "profile": profile, "method": method,
            "our_estimand": "mean honest trust, rounds 65-74", "comparable": "partly", "ours": stats_for(rows, {"method": method}, "pre_trust"),
            "note": "K is calibrated for calm trust 0.90 (D1)",
        }))
    claims.append(make_claim({
        "claim_id": "E3-recovery-averaged", "claim": "AEWMA recovers to pre-crash trust within 3-5 rounds", "paper_location": location,
        "spec": vd.spec_range(3, 5), "paper_estimand": "average honest trust curve over 30 runs", "profile": profile, "method": "aewma",
        "our_estimand": "averaged curve over 30 runs: first round after 85 within 0.01 of its rounds 65-74 mean", "comparable": "partly",
        "ours": point(averaged.get("aewma")), "note": "static averaged-curve recovery: " + str(averaged.get("static_mean")) + " (track B), " + str(averaged.get("static_raw")) + " (track A)",
    }))
    claims.append(make_claim({
        "claim_id": "E3-recovery-per-run", "claim": "AEWMA recovers within 3-5 rounds (per run)", "paper_location": location,
        "spec": vd.spec_range(3, 5), "paper_estimand": "not stated per run", "profile": profile, "method": "aewma",
        "our_estimand": "per-run honest mean curve recovery, mean over recovered runs", "comparable": "partly",
        "ours": stats_for(rows, {"method": "aewma"}, "curve_recovery_rounds"),
        "note": "runs recovered: " + text_of(stats_for(rows, {"method": "aewma"}, "curve_recovered")) + " (share)",
    }))
    for track in static_tracks():
        method = track[0]
        claims.append(make_claim({
            "claim_id": "E3-static-end-" + method, "claim": "Static stays degraded at about 0.78 (" + track[1] + ")", "paper_location": location,
            "spec": vd.spec_value(0.78), "paper_estimand": "average honest trust after the crash", "profile": profile, "method": method,
            "our_estimand": "mean honest trust in round 119", "comparable": "partly", "ours": stats_for(rows, {"method": method}, "trust_end"),
            "comparator": "aewma", "compared": stats_for(rows, {"method": "aewma"}, "trust_end"),
            "paired": paired(rows, {"method": "aewma"}, rows, {"method": method}, "trust_end"), "direction_sign": 1,
            "note": "direction: AEWMA ends higher than static",
        }))


def claims_e4(profile, rows, claims):
    location = "Sec. 7.4 (p. 17) and Fig. 6 (p. 19)"
    for metric in ["fpr_d12a", "fpr_d12c"]:
        comparable = "partly"
        if metric == "fpr_d12c":
            comparable = "no"
        claims.append(make_claim({
            "claim_id": "E4-safe-zone-" + metric, "claim": "beta = 1.0 keeps FPR near zero at 5x (0.4%)", "paper_location": location,
            "spec": vd.spec_value(0.4), "paper_estimand": PAPER_FPR, "profile": profile, "method": "aewma", "config": "beta=1.0 gamma=5",
            "our_estimand": metric, "comparable": comparable, "ours": stats_for(rows, {"sweep": "fpr", "beta": "1.0", "gamma": 5}, metric),
        }))
        claims.append(make_claim({
            "claim_id": "E4-low-beta-" + metric, "claim": "Low beta has higher FPR than high beta at 5x (beta 0.1 vs 2.0)", "paper_location": location,
            "paper_estimand": "heatmap regimes", "profile": profile, "method": "aewma", "config": "gamma=5",
            "our_estimand": metric + ", paired by seed: beta 0.1 minus beta 2.0", "comparable": comparable,
            "ours": stats_for(rows, {"sweep": "fpr", "beta": "0.1", "gamma": 5}, metric), "comparator": "beta=2.0",
            "compared": stats_for(rows, {"sweep": "fpr", "beta": "2.0", "gamma": 5}, metric),
            "paired": paired(rows, {"sweep": "fpr", "beta": "0.1", "gamma": 5}, rows, {"sweep": "fpr", "beta": "2.0", "gamma": 5}, metric),
            "trend_sign": 1,
        }))
    claims.append(make_claim({
        "claim_id": "E4-high-beta-slower", "claim": "High beta slows detection (beta 2.0 vs 0.1)", "paper_location": location,
        "paper_estimand": "detection latency", "profile": profile, "method": "aewma", "config": "gamma=1",
        "our_estimand": "TtD (never-detected = 41), paired by seed: beta 2.0 minus beta 0.1", "comparable": "partly",
        "ours": stats_for(rows, {"sweep": "detection", "beta": "2.0"}, "ttd_v1_convention"), "comparator": "beta=0.1",
        "compared": stats_for(rows, {"sweep": "detection", "beta": "0.1"}, "ttd_v1_convention"),
        "paired": paired(rows, {"sweep": "detection", "beta": "2.0"}, rows, {"sweep": "detection", "beta": "0.1"}, "ttd_v1_convention"),
        "trend_sign": 1,
    }))


def claims_e5(profile, rows, claims):
    location = "Sec. 7.4 (pp. 17-18)"
    paper_ns = [10, 20, 50, 100]
    for entry in pe.SCALE_GRID:
        n = entry[0]
        match = {"method": "aewma", "N": n}
        if n in paper_ns:
            spec = vd.spec_range(1.7, 2.1)
            note = ""
        else:
            spec = None
            note = "N = " + str(n) + " added so |A|/N = 15% exactly; not in the paper"
        claims.append(make_claim({
            "claim_id": "E5-ttd-N" + str(n), "claim": "AEWMA TtD 1.7-2.1 at N = " + str(n), "paper_location": location, "spec": spec,
            "paper_estimand": PAPER_TTD, "profile": profile, "method": "aewma", "config": "N=" + str(n) + " |A|=" + str(entry[1]),
            "our_estimand": TTD_ESTIMAND, "comparable": "partly", "ours": stats_for(rows, match, "detect_delay_mean"), "note": note,
        }))
    targets = {"aewma": {20: 0.4, 100: 0.8}, "static_raw": {20: 7.1, 100: 11.3}, "static_mean": {20: 7.1, 100: 11.3}}
    for method in v2.ALL_METHODS:
        for n in [10, 20, 100]:
            if n in targets[method]:
                spec = vd.spec_value(targets[method][n])
                note = ""
            else:
                spec = None
                note = "the paper gives no FPR value for N = 10 (its 0.4% / 7.1% are N = 20)"
            for metric in ["fpr_d12a_5x", "fpr_d12c_5x"]:
                comparable = "partly"
                if metric == "fpr_d12c_5x":
                    comparable = "no"
                claims.append(make_claim({
                    "claim_id": "E5-fpr-" + method + "-N" + str(n) + "-" + metric, "claim": "FPR at 5x, " + method + ", N = " + str(n),
                    "paper_location": location, "spec": spec, "paper_estimand": PAPER_FPR, "profile": profile, "method": method,
                    "config": "N=" + str(n), "our_estimand": metric, "comparable": comparable,
                    "ours": stats_for(rows, {"method": method, "N": n}, metric), "note": note,
                }))
    for metric in ["fpr_d12a_5x", "fpr_d12c_5x"]:
        claims.append(make_claim({
            "claim_id": "E5-fpr-trend-" + metric, "claim": "AEWMA FPR at 5x rises from N = 20 to N = 100", "paper_location": location,
            "paper_estimand": "0.4% -> 0.8%", "profile": profile, "method": "aewma", "config": "N=100 vs N=20",
            "our_estimand": metric + ", paired by seed: N = 100 minus N = 20", "comparable": "partly",
            "ours": stats_for(rows, {"method": "aewma", "N": 100}, metric), "comparator": "N=20",
            "compared": stats_for(rows, {"method": "aewma", "N": 20}, metric),
            "paired": paired(rows, {"method": "aewma", "N": 100}, rows, {"method": "aewma", "N": 20}, metric), "trend_sign": 1,
        }))
    claims.append(make_claim({
        "claim_id": "E5-edges-N100", "claim": "N = 100 needs 4,950 edge updates per round", "paper_location": location,
        "spec": vd.spec_value(4950), "paper_estimand": "N(N-1)/2", "profile": profile, "method": "aewma", "config": "N=100",
        "our_estimand": "N(N-1)/2 as computed by the run", "comparable": "yes", "ours": stats_for(rows, {"method": "aewma", "N": 100}, "edges"),
    }))


def claims_e6(profile, rows, claims):
    location = "Sec. 7.4 (p. 18)"
    paper = {3: 1.7, 5: 2.3, 7: 3.1}
    for count in pe.ATTACKER_COUNTS:
        claims.append(make_claim({
            "claim_id": "E6-ttd-aewma-A" + str(count), "claim": "AEWMA TtD " + str(paper[count]) + " at |A| = " + str(count),
            "paper_location": location, "spec": vd.spec_value(paper[count]), "paper_estimand": PAPER_TTD, "profile": profile,
            "method": "aewma", "config": "|A|=" + str(count), "our_estimand": TTD_ESTIMAND, "comparable": "partly",
            "ours": stats_for(rows, {"method": "aewma", "n_attackers": count}, "detect_delay_mean"),
        }))
    for track in static_tracks():
        method = track[0]
        claims.append(make_claim({
            "claim_id": "E6-ttd-" + method + "-A7", "claim": "Static TtD 9.2 at |A| = 7 (" + track[1] + ")", "paper_location": location,
            "spec": vd.spec_value(9.2), "paper_estimand": PAPER_TTD, "profile": profile, "method": method, "config": "|A|=7",
            "our_estimand": TTD_ESTIMAND, "comparable": "partly", "ours": stats_for(rows, {"method": method, "n_attackers": 7}, "detect_delay_mean"),
            "comparator": "aewma", "compared": stats_for(rows, {"method": "aewma", "n_attackers": 7}, "detect_delay_mean"),
            "paired": paired(rows, {"method": method, "n_attackers": 7}, rows, {"method": "aewma", "n_attackers": 7}, "ttd_v1_convention"),
            "direction_sign": 1,
        }))
    trends = [
        ["E6-ttd-trend", "AEWMA TtD rises with |A| (7 vs 3)", "ttd_v1_convention", 1],
        ["E6-sigma-trend", "sigma at the attack round rises with |A| (7 vs 3)", "sigma_100", 1],
        ["E6-alpha-trend", "alpha at the attack round falls with |A| (7 vs 3)", "alpha_100", -1],
    ]
    for trend in trends:
        claims.append(make_claim({
            "claim_id": trend[0], "claim": trend[1], "paper_location": location, "paper_estimand": "direction stated in text",
            "profile": profile, "method": "aewma", "config": "|A|=7 vs |A|=3", "our_estimand": trend[2] + ", paired by seed: |A| = 7 minus |A| = 3",
            "comparable": "partly", "ours": stats_for(rows, {"method": "aewma", "n_attackers": 7}, trend[2]), "comparator": "|A|=3",
            "compared": stats_for(rows, {"method": "aewma", "n_attackers": 3}, trend[2]),
            "paired": paired(rows, {"method": "aewma", "n_attackers": 7}, rows, {"method": "aewma", "n_attackers": 3}, trend[2]),
            "trend_sign": trend[3],
        }))


def paper_vs_ours(profile):
    averaged = averaged_curve(profile)
    claims = []
    claims_e1(profile, load(profile, "e1"), claims)
    claims_e2(profile, load(profile, "e2"), claims)
    claims_e3(profile, load(profile, "e3"), claims, averaged)
    claims_e4(profile, load(profile, "e4"), claims)
    claims_e5(profile, load(profile, "e5"), claims)
    claims_e6(profile, load(profile, "e6"), claims)
    path = os.path.join(v2.folder(profile, "summary"), "paper_vs_ours.csv")
    common.write_rows(path, CLAIM_COLUMNS, claims)
    print("wrote", path, "(", len(claims), "claims )")
    return claims


def paired_table(profile):
    rows_out = []
    specs = [
        ["e1", {}, "ttd_v1_convention"], ["e1", {}, "fpr_d12c"], ["e1", {}, "fpr_d12c_pre"],
        ["e2", {"gamma": 5}, "fpr_d12a"], ["e2", {"gamma": 5}, "fpr_d12c"], ["e2", {"gamma": 3}, "fpr_d12c"],
        ["e3", {}, "trust_end"], ["e3", {}, "stake_lost_honest"], ["e3", {}, "fpr_d12c_crash"],
        ["e6", {"n_attackers": 7}, "ttd_v1_convention"],
    ]
    for spec in specs:
        rows = load(profile, spec[0])
        for track in static_tracks():
            first = dict(spec[1])
            first["method"] = "aewma"
            second = dict(spec[1])
            second["method"] = track[0]
            result = paired(rows, first, rows, second, spec[2])
            config = ""
            for name in spec[1]:
                config = config + name + "=" + str(spec[1][name])
            rows_out.append({
                "profile": profile, "experiment": spec[0], "config": config, "metric": spec[2],
                "difference": "aewma minus " + track[0], "n": result["n"], "mean": round_or_blank(result["mean"]),
                "ci_low": round_or_blank(result["ci_low"]), "ci_high": round_or_blank(result["ci_high"]),
            })
    columns = ["profile", "experiment", "config", "metric", "difference", "n", "mean", "ci_low", "ci_high"]
    common.write_rows(os.path.join(v2.folder(profile, "summary"), "paired_differences.csv"), columns, rows_out)


def summarize_profile(profile):
    for key in pe.EXPERIMENTS:
        write_summary(profile, key)
    pooled_detection(profile)
    paired_table(profile)
    return paper_vs_ours(profile)


def main():
    all_claims = {}
    for profile in PROFILES_RUN:
        if not os.path.exists(v2.raw_file(profile, "e1")):
            print("skipping", profile, "(no raw results)")
            continue
        all_claims[profile] = summarize_profile(profile)
    if PRIMARY_PROFILE in all_claims:
        common.write_rows(os.path.join(v2.V2_DIR, "paper_vs_ours_primary.csv"), CLAIM_COLUMNS, all_claims[PRIMARY_PROFILE])
    sensitivity = []
    for profile in all_claims:
        if profile != PRIMARY_PROFILE:
            for row in all_claims[profile]:
                sensitivity.append(row)
    common.write_rows(os.path.join(v2.V2_DIR, "paper_vs_ours_sensitivity.csv"), CLAIM_COLUMNS, sensitivity)
    if PRIMARY_PROFILE in all_claims:
        print("")
        print("Primary profile:", PRIMARY_PROFILE)
        for row in all_claims[PRIMARY_PROFILE]:
            print(" ", row["claim_id"], "| paper", row["paper_value"], "| ours", row["ours_mean"], "[", row["ours_ci_low"], ",", row["ours_ci_high"], "] |", row["numeric_verdict"], "|", row["direction_verdict"], "|", row["trend_verdict"])


if __name__ == "__main__":
    main()
