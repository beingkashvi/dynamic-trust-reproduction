PAPER_SOURCE = "Research Square preprint v1 (DOI 10.21203/rs.3.rs-9152119/v1)"

NUMERIC_VERDICTS = ["matches", "overlaps range", "different level", "not directly comparable", "no paper value", "not computable"]
DIRECTION_VERDICTS = ["same direction", "opposite direction", "no clear difference", "not applicable"]
TREND_VERDICTS = ["same trend", "opposite trend", "no clear trend", "not applicable"]


def spec_value(value):
    return {"kind": "value", "value": value, "text": str(value)}


def spec_range(low, high):
    return {"kind": "range", "low": low, "high": high, "text": str(low) + "-" + str(high)}


def spec_none():
    return None


def numeric_verdict(spec, ours, comparable):
    if spec is None:
        return "no paper value"
    if comparable == "no":
        return "not directly comparable"
    if ours is None or ours.get("mean") is None:
        return "not computable"
    if spec["kind"] == "value":
        if ours["ci_low"] - 1e-9 <= spec["value"] <= ours["ci_high"] + 1e-9:
            return "matches"
        return "different level"
    if spec["kind"] == "range":
        if spec["low"] - 1e-9 <= ours["mean"] <= spec["high"] + 1e-9:
            return "matches"
        if ours["ci_low"] - 1e-9 <= spec["high"] and spec["low"] <= ours["ci_high"] + 1e-9:
            return "overlaps range"
        return "different level"
    raise ValueError("unknown spec kind: " + str(spec["kind"]))


def signed_verdict(paired, expected_sign, labels):
    if paired is None or paired.get("mean") is None or expected_sign == 0:
        return labels[3]
    if paired["ci_low"] > 0:
        observed = 1
    elif paired["ci_high"] < 0:
        observed = -1
    else:
        return labels[2]
    if observed == expected_sign:
        return labels[0]
    return labels[1]


def direction_verdict(paired, expected_sign):
    return signed_verdict(paired, expected_sign, DIRECTION_VERDICTS)


def trend_verdict(paired, expected_sign):
    return signed_verdict(paired, expected_sign, TREND_VERDICTS)


def improvement_percent(baseline_values, proposed_values):
    baseline_total = 0.0
    proposed_total = 0.0
    count = 0
    for index in range(len(baseline_values)):
        if baseline_values[index] is None or proposed_values[index] is None:
            continue
        baseline_total = baseline_total + float(baseline_values[index])
        proposed_total = proposed_total + float(proposed_values[index])
        count = count + 1
    if count == 0 or baseline_total == 0.0:
        return None
    return 100.0 * (baseline_total - proposed_total) / baseline_total
