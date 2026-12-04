import csv
import json
import os
import shutil

import pytest

from experiments.published import registry, release_check, runner, summarize, validate_results

ROOT = validate_results.ROOT
EXPECTED_MANIFEST_FIELDS = ["analysis_hash", "analysis_version", "analysis_files", "raw_source_hash", "registry_sha256", "registry_yaml_sha256", "registry_version", "pdf_sha256", "run_id", "input_digest", "input_records", "validation", "tables", "relation_to_frozen_baseline"]
FROZEN_F2_ARCHIVE = {
    "PRE_REGISTERED_EXPERIMENTS_v1.yaml": "06c6bd05ea477841d77e63f947d15c457ea229fb982fdb0f0027e33aea9436d6",
    "PHASE2_PROTOCOL_F2.md": "26edb96a9355368c84aabc2fb41e33ef2cf0ffb326862c0fa0eb7e2e198a01fd",
    "GRAPH_DEGENERACY_NOTE_F2.md": "35b52b9db49eed1a8076c79cf35b0e4972b5e1d680b5559d7fa0ca2ef2f1010a",
}
GOLDEN_PREFIX = {"golden_A_raw.json": "26b283079f58b330", "golden_A_normalized.json": "a22aeb746ce917ba", "golden_B_raw.json": "a409768399b226af", "golden_B_normalized.json": "4214b5b64f9ecd48", "golden_S_static.json": "acbdf9929527cf9a", "golden_S_static_time_averaged.json": "84798adfd23716df"}


def tiny_cell(method):
    overrides = {"N": 8, "n_attackers": 2, "T": 30, "first_malicious_round": 20, "attacker_state": "active"}
    spec = registry.spec_base("SMOKE", ["SMOKE - NON-HEADLINE", "provenance"], method, "raw", "std", overrides, {"start": 10, "end": 25, "gamma": 4}, "event", "R2 provenance test cell")
    spec["trials"] = 3
    spec["seed_start"] = 90000
    return registry.make_cell(spec)


CELLS = [tiny_cell("aewma"), tiny_cell("static")]


@pytest.fixture(scope="module")
def finished_run(tmp_path_factory):
    root = str(tmp_path_factory.mktemp("provenance") / "run")
    for cell in CELLS:
        runner.run_cell(cell, root, {"source_hash": runner.source_content_hash(), "trace_seeds": 0})
    return root


def context():
    result = {}
    result["current_source_hash"] = runner.source_content_hash()
    result["expected_source_hash"] = result["current_source_hash"]
    result["analysis_hash"] = validate_results.analysis_content_hash(ROOT)
    result["analysis_files"] = validate_results.analysis_file_hashes(ROOT)
    result["registry_version"] = registry.REGISTRY_VERSION
    result["registry_sha256"] = validate_results.sha256_file(validate_results.REGISTRY_JSON)
    result["registry_yaml_sha256"] = validate_results.sha256_file(validate_results.REGISTRY_YAML)
    result["pdf_sha256"] = runner.PDF_SHA256
    result["pdf_file_verified"] = True
    result["relation"] = "frozen_baseline"
    result["changes_from_baseline"] = []
    result["metadata"] = None
    return result


def official(root, version, used_context):
    return summarize.write_official({"run_root": root, "run_id": "run", "experiment": "SMOKE", "cells": CELLS, "analysis_version": version, "replay_seeds": 1, "context": used_context})


def copy_run(finished_run, tmp_path):
    root = str(tmp_path / "run")
    shutil.copytree(finished_run, root)
    return root


def scratch_copy(tmp_path):
    scratch = tmp_path / "scratch"
    for path in validate_results.ANALYSIS_FILES + runner.SOURCE_FILES:
        target = scratch / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(os.path.join(ROOT, path), str(target))
    return scratch


def test_analysis_hash_covers_reporting_code_and_is_separate_from_the_raw_hash():
    for path in ["experiments/published/summarize.py", "experiments/published/comparisons.py", "experiments/published/validate_results.py", "dtd/journal_metrics.py"]:
        assert path in validate_results.ANALYSIS_FILES
    assert "experiments/published/summarize.py" not in runner.SOURCE_FILES
    assert "experiments/published/comparisons.py" not in runner.SOURCE_FILES
    assert validate_results.content_hash(runner.SOURCE_FILES, ROOT) == runner.source_content_hash()
    assert validate_results.analysis_content_hash(ROOT) != runner.source_content_hash()


def test_changing_reporting_code_changes_analysis_hash_but_not_raw_hash(tmp_path):
    scratch = scratch_copy(tmp_path)
    before_analysis = validate_results.analysis_content_hash(str(scratch))
    before_raw = validate_results.content_hash(runner.SOURCE_FILES, str(scratch))
    assert before_analysis == validate_results.analysis_content_hash(ROOT)
    with open(scratch / "experiments/published/summarize.py", "a") as handle:
        handle.write("\n# changed reporting code\n")
    assert validate_results.analysis_content_hash(str(scratch)) != before_analysis
    assert validate_results.content_hash(runner.SOURCE_FILES, str(scratch)) == before_raw
    with open(scratch / "dtd/journal_engine.py", "a") as handle:
        handle.write("\n# changed engine code\n")
    assert validate_results.content_hash(runner.SOURCE_FILES, str(scratch)) != before_raw


def test_manifest_identifies_analysis_raw_code_registry_pdf_run_and_validation(finished_run, tmp_path):
    root = copy_run(finished_run, tmp_path)
    result = official(root, "T1", context())
    manifest = result["manifest"]
    for field in EXPECTED_MANIFEST_FIELDS:
        assert field in manifest, field
    assert manifest["analysis_hash"] == validate_results.analysis_content_hash(ROOT)
    assert manifest["raw_source_hash"] == runner.source_content_hash()
    assert manifest["validation"]["outcome"] == "PASS"
    assert manifest["validation"]["records_validated"] == 6
    assert manifest["validation"]["seeds_replayed"] == 2
    assert manifest["input_records"] == 6
    with open(os.path.join(result["folder"], "summary_manifest.json")) as handle:
        assert json.load(handle)["analysis_hash"] == manifest["analysis_hash"]
    for name in manifest["tables"]:
        assert validate_results.sha256_file(os.path.join(result["folder"], name)) == manifest["tables"][name]
    rows = list(csv.DictReader(open(os.path.join(result["folder"], "SMOKE_cells.csv"))))
    for row in rows:
        assert row["analysis_hash"] == manifest["analysis_hash"]
        assert row["analysis_version"] == "T1"
        assert row["source_hash"] == manifest["raw_source_hash"]
        assert row["validation_status"] == summarize.OFFICIAL_LABEL


def test_rerunning_identical_analysis_is_identical_and_writes_nothing(finished_run, tmp_path):
    root = copy_run(finished_run, tmp_path)
    first = official(root, "T1", context())
    stamps = {}
    contents = {}
    for name in os.listdir(first["folder"]):
        path = os.path.join(first["folder"], name)
        stamps[name] = os.stat(path).st_mtime_ns
        with open(path, "rb") as handle:
            contents[name] = handle.read()
    second = official(root, "T1", context())
    assert second["status"] == "identical"
    assert second["folder"] == first["folder"]
    for name in stamps:
        path = os.path.join(first["folder"], name)
        assert os.stat(path).st_mtime_ns == stamps[name]
        with open(path, "rb") as handle:
            assert handle.read() == contents[name]
    other_root = copy_run(finished_run, tmp_path / "other")
    third = official(other_root, "T1", context())
    assert third["manifest"]["tables"] == first["manifest"]["tables"]


def test_changed_analysis_code_never_overwrites_and_needs_a_new_version(finished_run, tmp_path):
    root = copy_run(finished_run, tmp_path)
    first = official(root, "T1", context())
    changed = context()
    changed["analysis_hash"] = "a" * 64
    with pytest.raises(validate_results.ResultIntegrityError):
        official(root, "T1", changed)
    second = official(root, "T2", changed)
    assert second["folder"] != first["folder"]
    assert os.path.exists(os.path.join(first["folder"], "summary_manifest.json"))
    assert first["manifest"]["raw_source_hash"] == second["manifest"]["raw_source_hash"]
    assert first["manifest"]["analysis_hash"] != second["manifest"]["analysis_hash"]
    assert first["manifest"]["tables"] != second["manifest"]["tables"]


def test_existing_folder_with_different_contents_is_not_overwritten(finished_run, tmp_path):
    root = copy_run(finished_run, tmp_path)
    first = official(root, "T1", context())
    path = os.path.join(first["folder"], "summary_manifest.json")
    manifest = json.load(open(path))
    manifest["input_digest"] = "0" * 64
    with open(path, "w") as handle:
        json.dump(manifest, handle)
    with pytest.raises(validate_results.ResultIntegrityError):
        official(root, "T1", context())


def test_verify_accepts_a_current_summary_and_rejects_stale_ones(finished_run, tmp_path):
    root = copy_run(finished_run, tmp_path)
    result = official(root, "T1", context())
    assert summarize.verify_official(result["folder"], CELLS, context(), root)["analysis_version"] == "T1"
    newer = context()
    newer["analysis_hash"] = "b" * 64
    with pytest.raises(validate_results.ResultIntegrityError) as error:
        summarize.verify_official(result["folder"], CELLS, newer, root)
    assert "stale" in error.value.problems[0]
    other_engine = context()
    other_engine["expected_source_hash"] = "c" * 64
    with pytest.raises(validate_results.ResultIntegrityError):
        summarize.verify_official(result["folder"], CELLS, other_engine, root)
    other_registry = context()
    other_registry["registry_sha256"] = "d" * 64
    with pytest.raises(validate_results.ResultIntegrityError):
        summarize.verify_official(result["folder"], CELLS, other_registry, root)


def test_verify_rejects_edited_tables_and_changed_raw_records(finished_run, tmp_path):
    root = copy_run(finished_run, tmp_path)
    result = official(root, "T1", context())
    table = os.path.join(result["folder"], "SMOKE_cells.csv")
    original = open(table).read()
    with open(table, "a") as handle:
        handle.write("edited\n")
    with pytest.raises(validate_results.ResultIntegrityError):
        summarize.verify_official(result["folder"], CELLS, context(), root)
    with open(table, "w") as handle:
        handle.write(original)
    assert summarize.verify_official(result["folder"], CELLS, context(), root) is not None
    path = runner.seed_path(root, CELLS[0], 90001)
    record = runner.read_json(path)
    record["stake"]["honest_stake_lost_at_horizon_pct"] = 1.0
    runner.write_atomic(path, record)
    with pytest.raises(validate_results.ResultIntegrityError) as error:
        summarize.verify_official(result["folder"], CELLS, context(), root)
    assert "raw records changed" in error.value.problems[0]
    os.remove(path)
    with pytest.raises(validate_results.ResultIntegrityError):
        summarize.verify_official(result["folder"], CELLS, context(), root)


def test_primary_and_secondary_windows_are_labelled_and_not_counted_as_runs(finished_run, tmp_path):
    root = copy_run(finished_run, tmp_path)
    result = official(root, "T1", context())
    header = open(os.path.join(result["folder"], "SMOKE_cells.csv")).readline()
    assert "fpr_event_ever_pct_mean" in header
    for name in ["fpr_post_switch", "fpr_full_run", "fpr_endpoint", "fpr_pre_event", "fpr_post_event", "fpr_pre_switch"]:
        assert name not in header
    rows = list(csv.DictReader(open(os.path.join(result["folder"], "SMOKE_scoring_windows.csv"))))
    primary = {}
    for row in rows:
        assert row["n_independent_runs"] == "3"
        if row["scoring_role"] == summarize.PRIMARY_ROLE:
            assert row["window"] == "event"
            primary[row["cell_id"]] = primary.get(row["cell_id"], 0) + 1
        else:
            assert row["scoring_role"] == "SCORING-WINDOW-SENSITIVITY"
    assert sorted(primary.values()) == [1, 1]
    assert result["manifest"]["input_records"] == 6
    paired = list(csv.DictReader(open(os.path.join(result["folder"], "SMOKE_paired_fpr.csv"))))
    for row in paired:
        assert row["scoring_role"] == summarize.PRIMARY_ROLE
        assert row["seeds"] == "3"


def test_official_cells_carry_graph_sentinel_and_strict_eligibility_columns(finished_run, tmp_path):
    root = copy_run(finished_run, tmp_path)
    result = official(root, "T1", context())
    row = list(csv.DictReader(open(os.path.join(result["folder"], "SMOKE_cells.csv"))))[0]
    for column in ["baseline_graph_degenerate_runs", "frac_rounds_complete_graph_mean", "frac_rounds_singleton_mis_mean", "singleton_ids_runs", "node0_designated_runs", "never_preflagged_eligible", "never_preflagged_restricted_mean_ttd", "total_preflag_any_count", "coverage_all_pooled_pct", "fresh_ttd_km_restricted_mean"]:
        assert column in row
    assert any_note(result["manifest"]["notes"], "sentinel")


def any_note(notes, word):
    for note in notes:
        if word in note:
            return True
    return False


@pytest.mark.parametrize("approved", [
    {"approved_stages": {"phase3": False}},
    {"approved_stages": "not phase3 yet"},
    {"approved_stages": "phase3"},
    {"approved_stages": None},
    {"approved_stages": ["phase3 maybe"]},
    {"approved_stages": ["smoke"]},
    {"approved_stages": [["phase3"]]},
    {"approved": ["phase3"]},
    ["phase3"],
    None,
])
def test_malformed_approvals_fail_closed(approved):
    with pytest.raises(PermissionError):
        runner.require_approval(registry.e1_cells()[0], approved)


def test_approval_opens_only_the_named_stage():
    approved = {"approved_stages": ["phase3"]}
    runner.require_approval(registry.e1_cells()[0], approved)
    runner.require_approval(registry.a29_cells()[0], approved)
    runner.require_approval(registry.e2_cells()[0], approved)
    for builder in [registry.e3_cells, registry.e4_cells, registry.e5_cells, registry.e6_cells]:
        with pytest.raises(PermissionError):
            runner.require_approval(builder()[0], approved)
    with pytest.raises(PermissionError):
        runner.require_approval(registry.e1_cells()[0], {"approved_stages": []})


def test_malformed_approvals_file_stops_the_runner_before_any_write(tmp_path, monkeypatch):
    path = tmp_path / "approvals.json"
    monkeypatch.setattr(runner, "APPROVALS_PATH", str(path))
    monkeypatch.setattr(runner, "RESULTS_ROOT", str(tmp_path / "results"))
    path.write_text("{not json")
    with pytest.raises(ValueError):
        runner.main(["--experiment", "E1", "--run-id", "x", "--limit-cells", "1"])
    path.write_text(json.dumps({"approved_stages": {"phase3": False}}))
    with pytest.raises(PermissionError):
        runner.main(["--experiment", "E1", "--run-id", "x", "--limit-cells", "1"])
    assert not os.path.exists(str(tmp_path / "results"))


def test_repository_approvals_are_valid_and_refuse_other_stages():
    with open(runner.APPROVALS_PATH) as handle:
        approved = json.load(handle)
    assert approved["approved_stages"] == ["phase8"]
    assert "phase7" not in approved["approved_stages"]
    with pytest.raises(PermissionError):
        runner.approved_stage_list(approved)
    for experiment in ["E1", "A29", "E2", "E3", "E4", "E5", "E6"]:
        with pytest.raises(PermissionError):
            runner.require_approval(runner.select_cells(experiment, None, 1)[0], approved)


def release_inputs():
    baseline = {"raw_source_hash": "r", "analysis_hash": "a", "registry_sha256": "j", "registry_yaml_sha256": "y"}
    current = {"raw_source_hash": "r", "analysis_hash": "a", "registry_sha256": "j", "registry_yaml_sha256": "y", "registry_matches": True, "pdf": {"verified": True, "detail": "ok"}}
    return {"baseline": baseline, "current": current, "git": {"commit": "abc", "dirty": False}, "approved": {"approved_stages": ["phase3"]}}


def failed_checks(checks):
    names = []
    for check in checks:
        if not check["passed"]:
            names.append(check["check"])
    return names


def test_release_gate_passes_only_when_every_condition_holds():
    good = release_inputs()
    assert failed_checks(release_check.release_checks("phase3", good["approved"], good["git"], good["baseline"], good["current"], 1000.0)) == []
    assert len(failed_checks(release_check.release_checks("phase3", {"approved_stages": []}, good["git"], good["baseline"], good["current"], 1000.0))) == 1
    assert len(failed_checks(release_check.release_checks("phase3", {"approved_stages": {"phase3": False}}, good["git"], good["baseline"], good["current"], 1000.0))) == 2
    assert len(failed_checks(release_check.release_checks("phase3", good["approved"], {"commit": "abc", "dirty": True}, good["baseline"], good["current"], 1000.0))) == 1
    assert len(failed_checks(release_check.release_checks("phase3", good["approved"], good["git"], good["baseline"], good["current"], 100.0))) == 1
    changed = release_inputs()
    changed["current"]["analysis_hash"] = "other"
    assert len(failed_checks(release_check.release_checks("phase3", good["approved"], good["git"], changed["baseline"], changed["current"], 1000.0))) == 1
    changed = release_inputs()
    changed["current"]["registry_matches"] = False
    assert len(failed_checks(release_check.release_checks("phase3", good["approved"], good["git"], changed["baseline"], changed["current"], 1000.0))) == 1
    assert len(failed_checks(release_check.release_checks("phase9", good["approved"], good["git"], good["baseline"], good["current"], 1000.0))) == 2


def test_frozen_baseline_matches_the_current_code_and_registry():
    baseline = validate_results.load_baseline()
    assert baseline["raw_source_hash"] == runner.source_content_hash()
    assert baseline["analysis_hash"] == validate_results.analysis_content_hash(ROOT)
    assert baseline["registry_sha256"] == validate_results.sha256_file(validate_results.REGISTRY_JSON)
    assert baseline["registry_yaml_sha256"] == validate_results.sha256_file(validate_results.REGISTRY_YAML)
    assert baseline["registry_version"] == 2
    assert validate_results.registry_matches_frozen_json()


def test_registry_v2_is_unchanged_from_freeze_f2():
    assert validate_results.sha256_file(validate_results.REGISTRY_JSON) == "0dfd6adb50289575f564ce35b2a8b46ecac998144e6261735ef9a1b36da21d0c"
    assert validate_results.sha256_file(validate_results.REGISTRY_YAML) == "2b7ebe057001cc95046c63f4452bbe8229ca63378f8d12378bbc09f385aa04bc"


def test_frozen_documents_are_archived_unchanged():
    folder = os.path.join(ROOT, "reports", "published", "archive")
    for name in FROZEN_F2_ARCHIVE:
        assert validate_results.sha256_file(os.path.join(folder, name)) == FROZEN_F2_ARCHIVE[name]
    assert validate_results.sha256_file(os.path.join(ROOT, "reports", "published", "ASSUMPTION_REGISTER.md")) == "4a8a6640b28797cd3f567be5c7be272fa2e92b948332949d653e361f91f18e2a"
    assert validate_results.sha256_file(os.path.join(ROOT, "reports", "published", "assumptions.yaml")) == "1c9da5093152758f3403afcacca261744594ac252b85a3577ec2bc129f20b750"


def test_phase1_golden_traces_are_unchanged():
    folder = os.path.join(ROOT, "tests", "published", "golden")
    for name in GOLDEN_PREFIX:
        assert validate_results.sha256_file(os.path.join(folder, name)).startswith(GOLDEN_PREFIX[name])
