import gzip
import json
import os
import shutil

import pytest

from experiments.published import registry, runner, summarize, validate_results


def tiny_cell(name, overrides, method, trials):
    spec = registry.spec_base("SMOKE", ["SMOKE - NON-HEADLINE", name], method, "raw", "std", overrides, {"start": 10, "end": 25, "gamma": 4}, "event", "R2 integrity test cell")
    spec["trials"] = trials
    spec["seed_start"] = 90000
    spec["store_curves"] = True
    return registry.make_cell(spec)


ATTACK = {"N": 8, "n_attackers": 2, "T": 30, "first_malicious_round": 20, "attacker_state": "active"}
AEWMA = tiny_cell("attack", ATTACK, "aewma", 4)
STATIC = tiny_cell("attack", ATTACK, "static", 4)
CELLS = [AEWMA, STATIC]


@pytest.fixture(scope="module")
def finished_run(tmp_path_factory):
    root = str(tmp_path_factory.mktemp("finished") / "run")
    options = {"source_hash": runner.source_content_hash(), "trace_seeds": 0}
    for cell in CELLS:
        runner.run_cell(cell, root, options)
    return root


@pytest.fixture(autouse=True)
def current_baseline(monkeypatch):
    baseline = {}
    baseline["raw_source_hash"] = runner.source_content_hash()
    baseline["analysis_hash"] = validate_results.analysis_content_hash(validate_results.ROOT)
    baseline["registry_sha256"] = validate_results.sha256_file(validate_results.REGISTRY_JSON)
    baseline["registry_yaml_sha256"] = validate_results.sha256_file(validate_results.REGISTRY_YAML)
    baseline["registry_version"] = registry.REGISTRY_VERSION
    monkeypatch.setattr(validate_results, "load_baseline", frozen_loader(baseline))


def frozen_loader(baseline):
    def load():
        return dict(baseline)
    return load


def copy_run(finished_run, tmp_path):
    results = str(tmp_path / "results")
    root = os.path.join(results, "run")
    shutil.copytree(finished_run, root)
    return root


def run_main(root, monkeypatch, extra):
    def cells_only(experiment, labels_filter, limit):
        return CELLS
    monkeypatch.setattr(runner, "RESULTS_ROOT", os.path.dirname(root))
    monkeypatch.setattr(runner, "select_cells", cells_only)
    return summarize.main(["--experiment", "SMOKE", "--run-id", "run"] + extra)


def edit_record(root, cell, seed, editor):
    path = runner.seed_path(root, cell, seed)
    record = runner.read_json(path)
    editor(record)
    runner.write_atomic(path, record)


def missing_last_seed(root):
    os.remove(runner.seed_path(root, AEWMA, 90003))


def missing_first_seed(root):
    os.remove(runner.seed_path(root, STATIC, 90000))


def missing_whole_cell(root):
    shutil.rmtree(os.path.dirname(runner.seed_path(root, STATIC, 90000)))


def wrong_source_hash(root):
    def editor(record):
        record["provenance"]["key"]["source_hash"] = "0" * 64
    edit_record(root, AEWMA, 90001, editor)


def wrong_pdf_hash(root):
    def editor(record):
        record["provenance"]["key"]["pdf_sha256"] = "0" * 64
    edit_record(root, AEWMA, 90001, editor)


def wrong_cell_id(root):
    def editor(record):
        record["provenance"]["key"]["cell_id"] = STATIC["cell_id"]
    edit_record(root, AEWMA, 90001, editor)


def wrong_config_hash(root):
    def editor(record):
        record["provenance"]["key"]["config_hash"] = "0" * 16
    edit_record(root, AEWMA, 90001, editor)


def wrong_registry_version(root):
    def editor(record):
        record["provenance"]["key"]["registry_version"] = 1
    edit_record(root, AEWMA, 90001, editor)


def wrong_seed_inside_file(root):
    def editor(record):
        record["provenance"]["seed"] = 90002
    edit_record(root, AEWMA, 90001, editor)


def duplicated_record(root):
    shutil.copy(runner.seed_path(root, AEWMA, 90000), runner.seed_path(root, AEWMA, 90001))


def record_copied_from_other_cell(root):
    shutil.copy(runner.seed_path(root, STATIC, 90001), runner.seed_path(root, AEWMA, 90001))


def malformed_gzip(root):
    with open(runner.seed_path(root, AEWMA, 90002), "wb") as handle:
        handle.write(b"this is not gzip")


def truncated_gzip(root):
    path = runner.seed_path(root, AEWMA, 90002)
    with open(path, "rb") as handle:
        data = handle.read()
    with open(path, "wb") as handle:
        handle.write(data[:len(data) // 2])


def gzip_of_invalid_json(root):
    with open(runner.seed_path(root, AEWMA, 90002), "wb") as handle:
        handle.write(gzip.compress(b"{not json"))


def record_is_not_an_object(root):
    with open(runner.seed_path(root, AEWMA, 90002), "wb") as handle:
        handle.write(gzip.compress(b"[1, 2, 3]"))


def extra_unintended_seed(root):
    shutil.copy(runner.seed_path(root, AEWMA, 90000), os.path.join(os.path.dirname(runner.seed_path(root, AEWMA, 90000)), "seed_090004.json.gz"))


def duplicate_under_another_name(root):
    shutil.copy(runner.seed_path(root, AEWMA, 90000), runner.seed_path(root, AEWMA, 90000) + ".copy")


def leftover_temporary_file(root):
    with open(runner.seed_path(root, AEWMA, 90000) + ".tmp-123", "w") as handle:
        handle.write("partial")


def unregistered_cell_folder(root):
    os.makedirs(os.path.join(root, "raw_trials", "SMOKE", "SMOKE-0000000000"))


def wrong_report_hash(root):
    def editor(record):
        record["provenance"]["report_hash"] = "0" * 64
    edit_record(root, AEWMA, 90001, editor)


def wrong_schedule(root):
    def editor(record):
        record["provenance"]["schedule"]["gamma"] = 5
    edit_record(root, AEWMA, 90001, editor)


def wrong_calibration(root):
    def editor(record):
        record["provenance"]["calibration"]["theta"] = 9.0
    edit_record(root, AEWMA, 90001, editor)


def wrong_honest_set(root):
    def editor(record):
        record["groups"]["honest_counted"] = [0, 1, 2, 3, 4]
    edit_record(root, AEWMA, 90001, editor)


def wrong_group_count(root):
    def editor(record):
        record["groups"]["honest_counted_count"] = 8
    edit_record(root, AEWMA, 90001, editor)


def wrong_denominator(root):
    def editor(record):
        record["fpr"]["event"]["denominator"] = 8
    edit_record(root, AEWMA, 90001, editor)


def percent_disagrees_with_counts(root):
    def editor(record):
        record["fpr"]["event"]["ever_pct"] = 0.06
    edit_record(root, AEWMA, 90001, editor)


def impossible_counts(root):
    def editor(record):
        record["fpr"]["event"]["ever_count"] = 99
    edit_record(root, AEWMA, 90001, editor)


def changed_scoring_window(root):
    def editor(record):
        record["scoring_windows"]["event"] = [12, 25]
    edit_record(root, AEWMA, 90001, editor)


def changed_primary_window(root):
    def editor(record):
        record["primary_window"] = "full_run"
    edit_record(root, AEWMA, 90001, editor)


def preflagged_attacker_with_ttd(root):
    def editor(record):
        record["detection"]["attackers"][0]["preflag_last"] = True
        record["detection"]["attackers"][0]["eligible"] = False
        record["detection"]["attackers"][0]["fresh_ttd"] = 1
    edit_record(root, AEWMA, 90001, editor)


def trace_wrong_length(root):
    def editor(record):
        record["trace"]["mis_size"] = record["trace"]["mis_size"][:-1]
    edit_record(root, AEWMA, 90001, editor)


def trace_disagrees_with_fpr(root):
    def editor(record):
        record["trace"]["honest_flagged_count"][0] = record["trace"]["honest_flagged_count"][0] + 1
    edit_record(root, AEWMA, 90001, editor)


def missing_block(root):
    def editor(record):
        del record["graph"]
    edit_record(root, AEWMA, 90001, editor)


def alpha_role_mislabelled(root):
    def editor(record):
        record["parameters"]["alpha_role"] = "applied"
    edit_record(root, STATIC, 90001, editor)


def cell_file_tampered(root):
    path = os.path.join(os.path.dirname(runner.seed_path(root, AEWMA, 90000)), "cell.json")
    stored = runner.read_json(path)
    stored["params"]["K_aewma"] = 2.0
    runner.write_atomic(path, stored)


def cell_file_missing(root):
    os.remove(os.path.join(os.path.dirname(runner.seed_path(root, AEWMA, 90000)), "cell.json"))


CORRUPTIONS = [
    missing_last_seed, missing_first_seed, missing_whole_cell, wrong_source_hash, wrong_pdf_hash, wrong_cell_id, wrong_config_hash,
    wrong_registry_version, wrong_seed_inside_file, duplicated_record, record_copied_from_other_cell, malformed_gzip, truncated_gzip,
    gzip_of_invalid_json, record_is_not_an_object, extra_unintended_seed, duplicate_under_another_name, leftover_temporary_file,
    unregistered_cell_folder, wrong_report_hash, wrong_schedule, wrong_calibration, wrong_honest_set, wrong_group_count, wrong_denominator,
    percent_disagrees_with_counts, impossible_counts, changed_scoring_window, changed_primary_window, preflagged_attacker_with_ttd,
    trace_wrong_length, trace_disagrees_with_fpr, missing_block, alpha_role_mislabelled, cell_file_tampered, cell_file_missing,
]


def official_tables(root):
    found = []
    for entry in os.walk(os.path.join(root, "official")):
        for name in entry[2]:
            found.append(name)
    return found


@pytest.mark.parametrize("corruption", CORRUPTIONS)
def test_official_summary_refuses_corrupted_input(corruption, finished_run, tmp_path, monkeypatch, capsys):
    root = copy_run(finished_run, tmp_path)
    corruption(root)
    code = run_main(root, monkeypatch, ["--analysis-version", "T1"])
    assert code == 2
    assert "REFUSED" in capsys.readouterr().out
    assert official_tables(root) == []


def test_full_completed_cells_aggregate_successfully(finished_run, tmp_path, monkeypatch):
    root = copy_run(finished_run, tmp_path)
    assert run_main(root, monkeypatch, ["--analysis-version", "T1"]) == 0
    tables = official_tables(root)
    for name in ["SMOKE_cells.csv", "SMOKE_graph_degeneracy.csv", "SMOKE_scoring_windows.csv", "SMOKE_paired_fpr.csv", "SMOKE_paired_ttd.csv", "summary_manifest.json"]:
        assert name in tables


def test_official_summary_needs_a_version_label(finished_run, tmp_path, monkeypatch):
    root = copy_run(finished_run, tmp_path)
    assert run_main(root, monkeypatch, []) == 2
    assert run_main(root, monkeypatch, ["--analysis-version", "bad version/.."]) == 2
    assert official_tables(root) == []


def test_replay_catches_a_self_consistent_metric_edit(finished_run, tmp_path, monkeypatch):
    root = copy_run(finished_run, tmp_path)
    def editor(record):
        record["stake"]["honest_stake_lost_at_horizon_pct"] = 12.5
    edit_record(root, AEWMA, 90000, editor)
    assert run_main(root, monkeypatch, ["--analysis-version", "T1"]) == 2
    other = copy_run(finished_run, tmp_path / "second")
    edit_record(other, AEWMA, 90003, editor)
    assert run_main(other, monkeypatch, ["--analysis-version", "T1", "--replay-seeds-per-cell", "4"]) == 2


def test_stale_records_from_an_older_engine_are_refused(finished_run, tmp_path, monkeypatch):
    root = copy_run(finished_run, tmp_path)
    real = runner.source_content_hash()
    def newer():
        return "e" * 64
    monkeypatch.setattr(runner, "source_content_hash", newer)
    def baseline():
        return {"raw_source_hash": newer(), "analysis_hash": validate_results.analysis_content_hash(validate_results.ROOT), "registry_sha256": validate_results.sha256_file(validate_results.REGISTRY_JSON), "registry_yaml_sha256": validate_results.sha256_file(validate_results.REGISTRY_YAML), "registry_version": registry.REGISTRY_VERSION}
    monkeypatch.setattr(validate_results, "load_baseline", baseline)
    assert run_main(root, monkeypatch, ["--analysis-version", "T1"]) == 2
    assert real != newer()
    assert official_tables(root) == []


def test_changed_code_or_registry_needs_explicit_versioned_metadata(finished_run, tmp_path, monkeypatch):
    root = copy_run(finished_run, tmp_path)
    frozen_source = runner.source_content_hash()
    def changed_engine():
        return "e" * 64
    monkeypatch.setattr(runner, "source_content_hash", changed_engine)
    assert run_main(root, monkeypatch, ["--analysis-version", "T2"]) == 2
    assert official_tables(root) == []
    metadata = {"analysis_version": "T2", "decision_id": "J-test", "reason": "test", "raw_source_hash": frozen_source, "registry_sha256": validate_results.sha256_file(validate_results.REGISTRY_JSON), "analysis_hash": validate_results.analysis_content_hash(validate_results.ROOT)}
    path = tmp_path / "metadata.json"
    path.write_text(json.dumps(metadata))
    assert run_main(root, monkeypatch, ["--analysis-version", "T2", "--analysis-metadata", str(path)]) == 0
    folder = summarize.official_folder(root, "SMOKE", "T2", metadata["analysis_hash"])
    manifest = json.load(open(os.path.join(folder, "summary_manifest.json")))
    assert manifest["relation_to_frozen_baseline"] == "declared_reanalysis"
    assert manifest["analysis_metadata"]["decision_id"] == "J-test"
    assert manifest["raw_source_hash"] == frozen_source
    assert manifest["validation"]["seeds_replayed"] == 0
    assert len(manifest["changes_from_baseline"]) == 1
    metadata["analysis_version"] = "OTHER"
    path.write_text(json.dumps(metadata))
    assert run_main(root, monkeypatch, ["--analysis-version", "T3", "--analysis-metadata", str(path)]) == 2
    incomplete = {"analysis_version": "T3", "decision_id": "J-test"}
    path.write_text(json.dumps(incomplete))
    assert run_main(root, monkeypatch, ["--analysis-version", "T3", "--analysis-metadata", str(path)]) == 2


def test_registry_change_needs_metadata(finished_run, tmp_path, monkeypatch):
    root = copy_run(finished_run, tmp_path)
    def registry_differs():
        return False
    monkeypatch.setattr(validate_results, "registry_matches_frozen_json", registry_differs)
    assert run_main(root, monkeypatch, ["--analysis-version", "T1"]) == 2
    assert official_tables(root) == []


def test_partial_preview_is_labelled_and_never_official(finished_run, tmp_path, monkeypatch):
    root = copy_run(finished_run, tmp_path)
    missing_last_seed(root)
    assert run_main(root, monkeypatch, ["--allow-partial-preview"]) == 0
    assert official_tables(root) == []
    folder = os.path.join(root, "preview", "SMOKE")
    names = sorted(os.listdir(folder))
    for name in names:
        assert name.startswith("INCOMPLETE_NOT_A_REPRODUCTION_RESULT__")
    with open(os.path.join(folder, names[0])) as handle:
        text = handle.read()
    for line in text.strip().split("\n")[1:]:
        assert line.startswith("INCOMPLETE — NOT A REPRODUCTION RESULT")
    with open(os.path.join(folder, names[1])) as handle:
        problems = handle.read()
    assert "missing record" in problems


def test_preview_excludes_records_with_a_wrong_source_hash(finished_run, tmp_path, monkeypatch):
    root = copy_run(finished_run, tmp_path)
    wrong_source_hash(root)
    assert run_main(root, monkeypatch, ["--allow-partial-preview"]) == 0
    folder = os.path.join(root, "preview", "SMOKE")
    with open(os.path.join(folder, "INCOMPLETE_NOT_A_REPRODUCTION_RESULT__SMOKE_problems.txt")) as handle:
        assert "wrong source hash" in handle.read()
    with open(os.path.join(folder, "INCOMPLETE_NOT_A_REPRODUCTION_RESULT__SMOKE_cells.csv")) as handle:
        lines = handle.read().strip().split("\n")
    header = lines[0].split(",")
    position = header.index("trials_found")
    values = []
    for line in lines[1:]:
        values.append(line.split(",")[position])
    assert "3" in values


def test_preview_does_not_touch_an_existing_official_summary(finished_run, tmp_path, monkeypatch):
    root = copy_run(finished_run, tmp_path)
    assert run_main(root, monkeypatch, ["--analysis-version", "T1"]) == 0
    before = sorted(official_tables(root))
    assert run_main(root, monkeypatch, ["--allow-partial-preview"]) == 0
    assert sorted(official_tables(root)) == before


def test_resuming_over_a_corrupted_record_fails_and_keeps_it(finished_run, tmp_path):
    root = copy_run(finished_run, tmp_path)
    malformed_gzip(root)
    path = runner.seed_path(root, AEWMA, 90002)
    with open(path, "rb") as handle:
        before = handle.read()
    options = {"source_hash": runner.source_content_hash(), "trace_seeds": 0}
    with pytest.raises((OSError, EOFError, ValueError)):
        runner.run_cell(AEWMA, root, options)
    with open(path, "rb") as handle:
        assert handle.read() == before


def test_interrupted_then_resumed_run_validates_and_matches_a_clean_run(finished_run, tmp_path, monkeypatch):
    results = str(tmp_path / "results")
    root = os.path.join(results, "run")
    options = {"source_hash": runner.source_content_hash(), "trace_seeds": 0}
    real = runner.generate_reports
    state = {"calls": 0}
    def stopping(params, seed, schedule):
        if state["calls"] == 2:
            raise KeyboardInterrupt()
        state["calls"] = state["calls"] + 1
        return real(params, seed, schedule)
    monkeypatch.setattr(runner, "generate_reports", stopping)
    with pytest.raises(KeyboardInterrupt):
        runner.run_cell(AEWMA, root, options)
    monkeypatch.setattr(runner, "generate_reports", real)
    assert run_main(root, monkeypatch, ["--analysis-version", "T1"]) == 2
    assert official_tables(root) == []
    continued = runner.run_cell(AEWMA, root, options)
    assert continued["skipped"] == 2
    assert continued["written"] == 2
    runner.run_cell(STATIC, root, options)
    assert run_main(root, monkeypatch, ["--analysis-version", "T1"]) == 0
    for seed in range(90000, 90004):
        with open(runner.seed_path(root, AEWMA, seed), "rb") as left:
            with open(runner.seed_path(finished_run, AEWMA, seed), "rb") as right:
                assert left.read() == right.read()
