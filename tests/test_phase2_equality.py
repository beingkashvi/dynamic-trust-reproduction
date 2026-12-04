import os

import pytest

from experiments import common
from experiments import e1_whitewashing


def test_e1_through_labelled_path_matches_phase2_rows(tmp_path):
    phase2_file = common.raw_path("e1")
    if not os.path.exists(phase2_file):
        pytest.skip("Phase 2 E1 results are not present")
    phase2_rows = {}
    for row in common.read_rows(phase2_file):
        phase2_rows[row["method"] + "|" + row["seed"]] = row

    label = {"ablation": "check", "config": "default"}
    e1_whitewashing.run({}, label, 10, str(tmp_path))
    new_rows = common.read_rows(os.path.join(str(tmp_path), "check_e1_whitewashing.csv"))

    assert len(new_rows) == 20
    compared_columns = common.raw_columns("e1")
    for row in new_rows:
        old = phase2_rows[row["method"] + "|" + row["seed"]]
        for column in compared_columns:
            assert row[column] == old[column], column + " differs for " + row["method"] + " seed " + row["seed"]
        assert row["ablation"] == "check"
        assert row["config"] == "default"
