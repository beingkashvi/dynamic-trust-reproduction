from experiments.summarize import (
    comparison_verdict,
    describe,
    level_verdict,
    sign_verdict,
    spec_below,
    spec_range,
    spec_value,
)


def interval(mean, half):
    stats = {}
    stats["mean"] = mean
    stats["half"] = half
    stats["ci_low"] = mean - half
    stats["ci_high"] = mean + half
    stats["n"] = 10
    return stats


def test_describe_interval():
    stats = describe([1.0, 2.0, 3.0, 4.0])
    assert abs(stats["mean"] - 2.5) < 1e-12
    assert abs(stats["half"] - 1.96 * 1.2909944487358056 / 2.0) < 1e-9


def test_matches_when_paper_inside_interval():
    ours = interval(9.1, 0.5)
    other = interval(1.0, 0.1)
    assert comparison_verdict(spec_value(9.0), ours, other, ours, True) == "matches"


def test_same_direction():
    aewma = interval(1.0, 0.0)
    static = interval(6.6, 0.05)
    assert comparison_verdict(spec_value(9.0), static, aewma, static, True) == "same direction"


def test_contradicts():
    aewma = interval(85.0, 1.7)
    static = interval(0.0, 0.0)
    assert comparison_verdict(spec_value(0.4), aewma, aewma, static, True) == "contradicts"


def test_no_clear_difference():
    aewma = interval(1.0, 0.2)
    static = interval(1.1, 0.2)
    assert comparison_verdict(spec_value(5.0), aewma, aewma, static, True) == "no clear difference"


def test_range_and_below_specs():
    ours = interval(5.2, 0.5)
    assert level_verdict(spec_range(3, 5), ours) == "matches"
    assert level_verdict(spec_range(6, 8), ours) == "differs (level claim)"
    assert level_verdict(spec_below(0.1), interval(0.0, 0.0)) == "matches"


def test_sign_verdict():
    assert sign_verdict(spec_value(81.0), interval(84.8, 0.1)) == "same direction"
    assert sign_verdict(spec_value(81.0), interval(81.2, 0.5)) == "matches"
