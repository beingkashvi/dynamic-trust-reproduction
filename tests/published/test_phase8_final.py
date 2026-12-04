import csv
import math
import os

import pytest

from final_published import aggregate, claims_matrix, compare, stats

ROOT = aggregate.ROOT
REPORTS = os.path.join(ROOT, "reports", "published")
COMPARISON_VERDICTS = ["MATCHES", "APPROXIMATES", "DIRECTION ONLY", "DOES NOT REPRODUCE", "AMBIGUOUS/NOT IDENTIFIABLE", "NOT RUN", "OUT OF SCOPE"]
CLAIM_TERMS = ["IMPLEMENTATION VERIFIED", "EXPERIMENT REPRODUCED", "QUALITATIVE ONLY", "NOT REPRODUCED", "UNDER-SPECIFIED", "THEOREM COUNTEREXAMPLE", "NOT EVALUATED / OUT OF SCOPE"]
THEOREM_STATUSES = ["PROVEN AS STATED", "VALID WITH ADDITIONAL ASSUMPTIONS", "INCOMPLETE OR UNSUPPORTED PROOF", "THEOREM COUNTEREXAMPLE", "EMPIRICALLY CONSISTENT BUT NOT PROVEN", "NOT VERIFIABLE FROM THE PUBLISHED SPECIFICATION"]


def read(path):
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle))


def test_student_t_quantiles_match_reference_values():
    assert stats.student_t_quantile_975(1) == pytest.approx(12.7062047, abs=1e-6)
    assert stats.student_t_quantile_975(49) == pytest.approx(2.0095752, abs=1e-6)
    assert stats.student_t_quantile_975(99) == pytest.approx(1.9842169, abs=1e-6)


def test_clopper_pearson_matches_errata_values():
    interval = stats.clopper_pearson(1, 50)
    assert round(100 * interval[0], 2) == 0.05
    assert round(100 * interval[1], 2) == 10.65
    interval = stats.clopper_pearson(0, 50)
    assert interval[0] == 0.0
    assert round(100 * interval[1], 2) == 7.11
    interval = stats.clopper_pearson(6, 100)
    assert round(100 * interval[0], 2) == 2.23
    assert round(100 * interval[1], 2) == 12.60


def test_summary_counts_undefined_values_and_uses_sample_sd():
    result = stats.summary([1.0, 2.0, None, 3.0])
    assert result["n"] == 3
    assert result["n_undefined"] == 1
    assert result["mean"] == 2.0
    assert result["sd"] == 1.0
    half = stats.student_t_quantile_975(2) / math.sqrt(3)
    assert result["ci_low"] == pytest.approx(2.0 - half)
    assert stats.summary([None])["mean"] is None
    single = stats.summary([4.0])
    assert single["mean"] == 4.0
    assert single["sd"] is None


def test_close_uses_a_relative_tolerance_and_treats_missing_values_strictly():
    assert aggregate.close(None, None)
    assert not aggregate.close(None, 0.0)
    assert aggregate.close(1000000.0, 1000000.0 + 1e-4)
    assert not aggregate.close(1.0, 1.0 + 1e-6)


def test_require_rejects_a_cell_with_the_wrong_configuration():
    cell = {"cell_id": "X", "method": "aewma", "beta_mode": "raw", "labels": "PRIMARY-BY-PROVENANCE"}
    compare.require(cell, {"method": "aewma", "label": "PRIMARY-BY-PROVENANCE"})
    with pytest.raises(ValueError):
        compare.require(cell, {"beta_mode": "normalized"})
    with pytest.raises(ValueError):
        compare.require(cell, {"label": "SENSITIVITY"})


def test_comparison_table_uses_defined_verdicts_and_cites_sources():
    rows = read(os.path.join(REPORTS, "FINAL_COMPARISON_TABLES.csv"))
    assert len(rows) > 90
    for row in rows:
        assert row["verdict"] in COMPARISON_VERDICTS
        assert row["comparison_status"] in ["VALID", "PARTIAL", "UNDEFINED", "UNAVAILABLE"]
        assert row["paper_value_kind"] in ["PUBLISHED-TABLE", "PUBLISHED-TEXT", "FIGURE-APPROX", "NOT PUBLISHED"]
        assert row["paper_location"] != ""
        assert row["source_file"] != ""
        if row["paper_value_kind"] == "FIGURE-APPROX":
            assert row["verdict"] != "MATCHES"


def test_both_beta_readings_appear_wherever_aewma_is_compared():
    rows = read(os.path.join(REPORTS, "FINAL_COMPARISON_TABLES.csv"))
    readings = {}
    for row in rows:
        if row["method_and_reading"].startswith("AEWMA"):
            if row["comparison_id"] not in readings:
                readings[row["comparison_id"]] = []
            readings[row["comparison_id"]].append(row["method_and_reading"])
    for comparison_id in readings:
        if comparison_id in ["A29-GREEDY", "E3-PRE-AEWMA"]:
            continue
        assert "AEWMA raw beta" in readings[comparison_id]
        assert "AEWMA normalized beta" in readings[comparison_id]


def test_claim_matrix_uses_defined_terms_and_keeps_every_theorem_row():
    rows = read(os.path.join(REPORTS, "FINAL_CLAIM_VERDICT_MATRIX.csv"))
    theorems = read(os.path.join(REPORTS, "THEOREM_VERDICT_MATRIX.csv"))
    math_rows = {}
    for row in rows:
        if row["claim_id"].startswith("MATH-"):
            math_rows[row["claim_id"][5:]] = row
            assert row["final_verdict"] in THEOREM_STATUSES
        else:
            found = False
            for term in CLAIM_TERMS:
                if term in row["final_verdict"]:
                    found = True
            assert found
    assert len(math_rows) == len(theorems) == 34
    for theorem in theorems:
        status = theorem["final_status"]
        if status == "COUNTEREXAMPLE FOUND":
            status = "THEOREM COUNTEREXAMPLE"
        assert math_rows[theorem["claim_id"]]["final_verdict"] == status


def test_out_of_scope_claims_are_never_reported_as_reproduced():
    for entry in claims_matrix.empirical_rows():
        if entry["claim_type"] == "on-chain":
            assert entry["final_verdict"] == "NOT EVALUATED / OUT OF SCOPE"


def test_recomputed_cells_cover_every_registered_record():
    rows = read(os.path.join(REPORTS, "phase8_evidence", "derived", "recomputed_cells.csv"))
    total = 0
    for row in rows:
        total = total + int(row["trials"])
    assert len(rows) == 1171
    assert total == 88390
