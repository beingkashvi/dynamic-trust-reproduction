import csv
import os

import pytest

from dtd.calibration import calibrate
from dtd.config import profile_params
from experiments.v2 import common_v2 as v2
from experiments.v2 import paper_experiments as pe


def settings_for(params, profile, jobs):
    spec = pe.EXPERIMENTS["e2"]
    settings = {}
    settings["profile"] = profile
    settings["key"] = "e2"
    settings["params"] = params
    settings["config_columns"] = spec["config_columns"]
    settings["metric_columns"] = spec["metrics"]
    settings["run_one"] = spec["run_one"]
    settings["jobs"] = jobs
    return settings


def small_jobs():
    return v2.make_jobs([{"gamma": 1}, {"gamma": 4}], ["aewma", "static_mean"], 2)


def read_text(path):
    with open(path) as handle:
        return handle.read()


@pytest.fixture
def isolated(tmp_path):
    previous = v2.V2_DIR
    v2.V2_DIR = str(tmp_path)
    yield tmp_path
    v2.V2_DIR = previous


def test_clean_and_resumed_runs_are_identical(isolated):
    params = calibrate(profile_params("paper_literal"))
    jobs = small_jobs()
    v2.run_set(settings_for(params, "clean", jobs))
    half = []
    for index in range(len(jobs) // 2):
        half.append(jobs[index])
    v2.run_set(settings_for(params, "resumed", half))
    v2.run_set(settings_for(params, "resumed", jobs))
    v2.run_set(settings_for(params, "resumed", jobs))
    clean = read_text(v2.raw_file("clean", "e2")).replace("clean,", "X,")
    resumed = read_text(v2.raw_file("resumed", "e2")).replace("resumed,", "X,")
    assert clean == resumed
    with open(v2.raw_file("resumed", "e2")) as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == len(jobs)


def test_rows_from_another_configuration_are_refused(isolated):
    params = calibrate(profile_params("paper_literal"))
    v2.run_set(settings_for(params, "guarded", small_jobs()))
    changed = dict(params)
    changed["theta"] = params["theta"] * 2.0
    with pytest.raises(ValueError):
        v2.run_set(settings_for(changed, "guarded", small_jobs()))
    other_profile = calibrate(profile_params("paper_prose_gamma"))
    assert v2.params_hash(other_profile) != v2.params_hash(params)


def test_duplicate_rows_are_refused(isolated):
    params = calibrate(profile_params("paper_literal"))
    v2.run_set(settings_for(params, "dup", small_jobs()))
    path = v2.raw_file("dup", "e2")
    lines = read_text(path).splitlines()
    with open(path, "a") as handle:
        handle.write(lines[1] + "\n")
    with pytest.raises(ValueError):
        v2.run_set(settings_for(params, "dup", small_jobs()))


def test_every_row_records_profile_and_hash(isolated):
    params = calibrate(profile_params("paper_literal"))
    v2.run_set(settings_for(params, "labels", small_jobs()))
    with open(v2.raw_file("labels", "e2")) as handle:
        for row in csv.DictReader(handle):
            assert row["profile"] == "labels"
            assert row["profile_hash"] == v2.params_hash(params)
            assert os.path.exists(v2.raw_file("labels", "e2"))
