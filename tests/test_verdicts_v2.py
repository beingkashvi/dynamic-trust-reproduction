import numpy as np
import pytest

from dtd.calibration import calibrate
from dtd.config import profile_params
from experiments.v2 import common_v2 as v2
from experiments.v2 import paper_experiments as pe
from experiments.v2 import summarize_v2 as sv
from experiments.v2 import verdicts_v2 as vd


def stats(mean, low, high):
    return {"mean": mean, "ci_low": low, "ci_high": high, "n": 10}


def test_numeric_verdicts():
    assert vd.numeric_verdict(vd.spec_value(9.0), stats(9.1, 8.8, 9.4), "partly") == "matches"
    assert vd.numeric_verdict(vd.spec_value(9.0), stats(6.6, 6.5, 6.7), "partly") == "different level"
    assert vd.numeric_verdict(vd.spec_range(3, 5), stats(4.0, 3.5, 4.5), "partly") == "matches"
    assert vd.numeric_verdict(vd.spec_range(3, 5), stats(5.2, 4.7, 5.7), "partly") == "overlaps range"
    assert vd.numeric_verdict(vd.spec_range(3, 5), stats(7.0, 6.5, 7.5), "partly") == "different level"
    assert vd.numeric_verdict(vd.spec_value(0.4), stats(5.0, 4.8, 5.2), "no") == "not directly comparable"
    assert vd.numeric_verdict(None, stats(5.0, 4.8, 5.2), "yes") == "no paper value"
    assert vd.numeric_verdict(vd.spec_value(1.0), stats(None, None, None), "yes") == "not computable"


def test_direction_and_trend_verdicts_use_paired_intervals():
    assert vd.direction_verdict(stats(5.0, 4.0, 6.0), 1) == "same direction"
    assert vd.direction_verdict(stats(-5.0, -6.0, -4.0), 1) == "opposite direction"
    assert vd.direction_verdict(stats(0.1, -0.2, 0.4), 1) == "no clear difference"
    assert vd.direction_verdict(None, 1) == "not applicable"
    assert vd.trend_verdict(stats(-0.3, -0.4, -0.2), -1) == "same trend"
    assert vd.trend_verdict(stats(0.0, 0.0, 0.0), 1) == "no clear trend"


def test_improvement_uses_only_matched_observations():
    assert vd.improvement_percent([10.0, 10.0, None], [2.0, 4.0, 1.0]) == pytest.approx(70.0)
    assert vd.improvement_percent([0.0, 0.0], [0.0, 0.0]) is None


def fake_e5_rows():
    rows = []
    for method in v2.ALL_METHODS:
        for entry in pe.SCALE_GRID:
            for seed in range(3):
                rows.append({
                    "method": method, "N": str(entry[0]), "n_attackers": str(entry[1]), "seed": str(seed),
                    "detect_delay_mean": "1.0", "ttd_v1_convention": "1.0", "fpr_d12a_5x": str(seed), "fpr_d12c_5x": "0.5",
                    "edges": str(entry[0] * (entry[0] - 1) // 2),
                })
    return rows


def test_n10_has_no_paper_fpr_target_and_n20_carries_it():
    claims = []
    sv.claims_e5("paper_literal", fake_e5_rows(), claims)
    found_n10 = 0
    for row in claims:
        if row["claim_id"].startswith("E5-fpr-") and "-N10-" in row["claim_id"]:
            found_n10 = found_n10 + 1
            assert row["paper_value"] == ""
            assert row["numeric_verdict"] == "no paper value"
        if row["claim_id"] == "E5-fpr-aewma-N20-fpr_d12a_5x":
            assert row["paper_value"] == "0.4"
        if row["claim_id"] == "E5-fpr-static_mean-N100-fpr_d12a_5x":
            assert row["paper_value"] == "11.3"
        if row["claim_id"] == "E5-fpr-trend-fpr_d12a_5x":
            assert "N=100 vs N=20" == row["config"]
    assert found_n10 == 6


def test_claim_keys_carry_profile_and_estimand():
    claims = []
    rows = []
    for method in v2.ALL_METHODS:
        for gamma in [1, 5]:
            for seed in range(3):
                rows.append({"method": method, "gamma": str(gamma), "seed": str(seed), "fpr_d12a": "1.0", "fpr_d12b": "0.0", "fpr_d12c": "0.2"})
    sv.claims_e2("paper_prose_gamma", rows, claims)
    for row in claims:
        assert row["profile"] == "paper_prose_gamma"
        if row["claim_id"].startswith("E2-fpr"):
            assert row["claim_id"].endswith("fpr_d12a") or row["claim_id"].endswith("fpr_d12b") or row["claim_id"].endswith("fpr_d12c")
            if row["claim_id"].endswith("fpr_d12c"):
                assert row["numeric_verdict"] in ["not directly comparable", "no paper value"]


def test_censored_attacker_is_not_a_detection_delay():
    params = calibrate(profile_params("paper_literal"))
    params["delta"] = 0.1
    result = v2.simulate(params, "aewma", 0, {}, True)
    fields = v2.detection_fields(result, params, 100, 139)
    assert fields["detected"] == 0
    assert fields["censored"] == 3
    assert fields["detect_delay_mean"] is None
    assert fields["detect_rate"] == 0.0
    assert fields["ttd_v1_convention"] == 41.0
    assert fields["delays"] == "c40;c40;c40"


def test_pooled_delay_parser():
    records = sv.parse_delays("1;c40;3")
    assert records[0] == {"detected": True, "time": 1}
    assert records[1] == {"detected": False, "time": 40}
    assert len(sv.parse_delays("")) == 0


def test_v1_summarizer_places_e5_fpr_targets_at_n20():
    from experiments import summarize
    stats = {}
    configs = [["10", "2"], ["20", "3"], ["50", "8"], ["100", "15"]]
    for method in ["aewma", "static"]:
        for config in configs:
            for metric in ["ttd_mean", "fpr_ever_5x"]:
                entry = summarize.describe([1.0, 2.0, 3.0])
                entry["runs"] = 3
                stats[summarize.group_label(method, config) + "|" + metric] = entry
    rows = []
    summarize.claims_e5(rows, stats)
    targets = {}
    for row in rows:
        targets[row["claim"]] = row["paper_preprint"]
    assert targets["FPR at 5x, AEWMA, N = 10 (D12a, %)"] == ""
    assert targets["FPR at 5x, static, N = 10 (D12a, %)"] == ""
    assert targets["FPR at 5x, AEWMA, N = 20 (D12a, %)"] == "0.4"
    assert targets["FPR at 5x, static, N = 20 (D12a, %)"] == "7.1"
    assert targets["FPR at 5x, AEWMA, N = 100 (D12a, %)"] == "0.8"
    assert "AEWMA FPR at 5x rises with N: N = 100 vs N = 20 (D12a, %)" in targets
