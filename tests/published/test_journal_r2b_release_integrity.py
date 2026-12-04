import json
import os
import shutil

import pytest

import test_journal_r2_integrity as integrity

from experiments.published import release_check, runner, summarize, validate_results

CELLS = integrity.CELLS
AEWMA = integrity.AEWMA
STATIC = integrity.STATIC


@pytest.fixture(scope="module")
def finished_run(tmp_path_factory):
    root = str(tmp_path_factory.mktemp("r2b") / "run")
    options = {"source_hash": runner.source_content_hash(), "trace_seeds": 0}
    for cell in CELLS:
        runner.run_cell(cell, root, options)
    return root


@pytest.fixture
def frozen_to_current(monkeypatch):
    baseline = {}
    baseline["raw_source_hash"] = runner.source_content_hash()
    baseline["analysis_hash"] = validate_results.analysis_content_hash(validate_results.ROOT)
    baseline["registry_sha256"] = validate_results.sha256_file(validate_results.REGISTRY_JSON)
    baseline["registry_yaml_sha256"] = validate_results.sha256_file(validate_results.REGISTRY_YAML)
    baseline["registry_version"] = 2
    monkeypatch.setattr(validate_results, "load_baseline", integrity.frozen_loader(baseline))


@pytest.fixture
def stand_in_pdf(tmp_path, monkeypatch):
    path = tmp_path / "reference.pdf"
    path.write_bytes(b"stand-in bytes")
    monkeypatch.setattr(validate_results, "PDF_PATH", str(path))
    monkeypatch.setattr(validate_results, "PDF_SHA256", validate_results.sha256_file(str(path)))
    return path


def run_summary(root, monkeypatch, version):
    return integrity.run_main(root, monkeypatch, ["--analysis-version", version])


def copy_run(finished_run, tmp_path):
    return integrity.copy_run(finished_run, tmp_path)


def official_summary_folder(root, version):
    return summarize.official_folder(root, "SMOKE", version, validate_results.analysis_content_hash(validate_results.ROOT))


def test_reference_pdf_check_accepts_exact_bytes_only(stand_in_pdf):
    assert validate_results.verify_reference_pdf()["verified"] is True
    stand_in_pdf.write_bytes(b"stand-in bytes changed")
    result = validate_results.verify_reference_pdf()
    assert result["verified"] is False
    assert "pinned hash" in result["detail"]
    os.remove(str(stand_in_pdf))
    result = validate_results.verify_reference_pdf()
    assert result["verified"] is False
    assert "missing" in result["detail"]


def test_directory_in_place_of_the_pdf_is_not_verified(tmp_path, monkeypatch):
    monkeypatch.setattr(validate_results, "PDF_PATH", str(tmp_path))
    assert validate_results.verify_reference_pdf()["verified"] is False


def test_official_summary_refuses_a_missing_pdf(finished_run, tmp_path, monkeypatch, capsys, frozen_to_current):
    root = copy_run(finished_run, tmp_path)
    monkeypatch.setattr(validate_results, "PDF_PATH", str(tmp_path / "absent.pdf"))
    assert run_summary(root, monkeypatch, "T1") == 2
    assert "published PDF is missing" in capsys.readouterr().out
    assert integrity.official_tables(root) == []
    assert not os.path.exists(os.path.join(root, "official"))


def test_official_summary_refuses_changed_pdf_bytes(finished_run, tmp_path, monkeypatch, capsys, frozen_to_current, stand_in_pdf):
    root = copy_run(finished_run, tmp_path)
    stand_in_pdf.write_bytes(b"not the published paper")
    assert run_summary(root, monkeypatch, "T1") == 2
    assert "pinned hash" in capsys.readouterr().out
    assert not os.path.exists(os.path.join(root, "official"))


def test_analysis_metadata_cannot_bypass_the_pdf_check(finished_run, tmp_path, monkeypatch, frozen_to_current):
    root = copy_run(finished_run, tmp_path)
    metadata = {"analysis_version": "T2", "decision_id": "J-test", "reason": "test", "raw_source_hash": runner.source_content_hash(), "registry_sha256": validate_results.sha256_file(validate_results.REGISTRY_JSON), "analysis_hash": validate_results.analysis_content_hash(validate_results.ROOT)}
    path = tmp_path / "metadata.json"
    path.write_text(json.dumps(metadata))
    monkeypatch.setattr(validate_results, "PDF_PATH", str(tmp_path / "absent.pdf"))
    assert integrity.run_main(root, monkeypatch, ["--analysis-version", "T2", "--analysis-metadata", str(path)]) == 2
    assert not os.path.exists(os.path.join(root, "official"))


def test_write_official_refuses_an_unverified_context_directly(finished_run, tmp_path, frozen_to_current):
    root = copy_run(finished_run, tmp_path)
    context = validate_results.build_context(None)
    context["pdf_file_verified"] = False
    with pytest.raises(validate_results.ResultIntegrityError):
        summarize.write_official({"run_root": root, "run_id": "run", "experiment": "SMOKE", "cells": CELLS, "analysis_version": "T1", "replay_seeds": 1, "context": context})
    assert not os.path.exists(os.path.join(root, "official"))


def test_verify_mode_refuses_a_missing_pdf(finished_run, tmp_path, monkeypatch, frozen_to_current):
    root = copy_run(finished_run, tmp_path)
    assert run_summary(root, monkeypatch, "T1") == 0
    folder = official_summary_folder(root, "T1")
    monkeypatch.setattr(validate_results, "PDF_PATH", str(tmp_path / "absent.pdf"))
    assert integrity.run_main(root, monkeypatch, ["--verify", folder]) == 2


def good_release_state():
    baseline = {"raw_source_hash": "r", "analysis_hash": "a", "registry_sha256": "j", "registry_yaml_sha256": "y"}
    current = {"raw_source_hash": "r", "analysis_hash": "a", "registry_sha256": "j", "registry_yaml_sha256": "y", "registry_matches": True, "pdf": {"verified": True, "detail": "ok"}}
    return {"baseline": baseline, "current": current, "git": {"commit": "abc", "dirty": False}, "approved": {"approved_stages": ["phase3"]}}


def failed_names(state):
    checks = release_check.release_checks("phase3", state["approved"], state["git"], state["baseline"], state["current"], 1000.0)
    names = []
    for check in checks:
        if not check["passed"]:
            names.append(check["check"])
    return names


def test_release_gate_needs_a_verified_pdf():
    state = good_release_state()
    assert failed_names(state) == []
    state["current"]["pdf"] = {"verified": False, "detail": "published PDF is missing"}
    assert failed_names(state) == ["published PDF bytes match the pinned hash"]
    del state["current"]["pdf"]
    assert failed_names(state) == ["published PDF bytes match the pinned hash"]


@pytest.mark.parametrize("change", ["missing", "changed"])
def test_release_check_command_is_not_ready_without_the_real_pdf_bytes(change, tmp_path, monkeypatch, capsys, stand_in_pdf):
    if change == "missing":
        os.remove(str(stand_in_pdf))
    else:
        stand_in_pdf.write_bytes(b"not the published paper")
    assert release_check.main(["--stage", "phase3"]) == 1
    output = capsys.readouterr().out
    assert "FAIL published PDF bytes match the pinned hash" in output
    assert "NOT READY" in output


def test_real_reference_pdf_verifies_against_the_paper_manifest():
    assert validate_results.verify_reference_pdf()["verified"] is True
    path = os.path.join(validate_results.ROOT, "reports", "published", "PUBLISHED_PAPER_MANIFEST.json")
    with open(path) as handle:
        manifest = json.load(handle)
    assert manifest["reference_pdf"]["sha256"] == validate_results.PDF_SHA256
    assert validate_results.load_baseline()["pdf_sha256"] == validate_results.PDF_SHA256


def edit_table(folder):
    with open(os.path.join(folder, "SMOKE_cells.csv"), "a") as handle:
        handle.write("edited\n")


def delete_table(folder):
    os.remove(os.path.join(folder, "SMOKE_paired_fpr.csv"))


def delete_manifest(folder):
    os.remove(os.path.join(folder, "summary_manifest.json"))


def corrupt_manifest(folder):
    with open(os.path.join(folder, "summary_manifest.json"), "w") as handle:
        handle.write("{not json")


def add_unexpected_table(folder):
    with open(os.path.join(folder, "SMOKE_extra.csv"), "w") as handle:
        handle.write("a,b\n")


def rehash_edited_table(folder):
    edit_table(folder)
    path = os.path.join(folder, "summary_manifest.json")
    with open(path) as handle:
        manifest = json.load(handle)
    manifest["tables"]["SMOKE_cells.csv"] = validate_results.sha256_file(os.path.join(folder, "SMOKE_cells.csv"))
    with open(path, "w") as handle:
        json.dump(manifest, handle)


def remove_table_and_its_manifest_entry(folder):
    delete_table(folder)
    path = os.path.join(folder, "summary_manifest.json")
    with open(path) as handle:
        manifest = json.load(handle)
    del manifest["tables"]["SMOKE_paired_fpr.csv"]
    with open(path, "w") as handle:
        json.dump(manifest, handle)


def manifest_records_failed_validation(folder):
    path = os.path.join(folder, "summary_manifest.json")
    with open(path) as handle:
        manifest = json.load(handle)
    manifest["validation"]["outcome"] = "FAIL"
    with open(path, "w") as handle:
        json.dump(manifest, handle)


TAMPERINGS = [edit_table, delete_table, delete_manifest, corrupt_manifest, add_unexpected_table, rehash_edited_table, remove_table_and_its_manifest_entry, manifest_records_failed_validation]


def folder_snapshot(folder):
    contents = {}
    for name in sorted(os.listdir(folder)):
        with open(os.path.join(folder, name), "rb") as handle:
            contents[name] = handle.read()
    return contents


@pytest.mark.parametrize("tampering", TAMPERINGS)
def test_rerun_refuses_a_tampered_official_summary_and_leaves_it_alone(tampering, finished_run, tmp_path, monkeypatch, capsys, frozen_to_current):
    root = copy_run(finished_run, tmp_path)
    assert run_summary(root, monkeypatch, "T1") == 0
    folder = official_summary_folder(root, "T1")
    tampering(folder)
    before = folder_snapshot(folder)
    capsys.readouterr()
    assert run_summary(root, monkeypatch, "T1") == 2
    output = capsys.readouterr().out
    assert "REFUSED" in output
    assert "identical" not in output.split("\n")[0]
    assert folder_snapshot(folder) == before


def test_untouched_official_summary_stays_idempotent(finished_run, tmp_path, monkeypatch, capsys, frozen_to_current):
    root = copy_run(finished_run, tmp_path)
    assert run_summary(root, monkeypatch, "T1") == 0
    folder = official_summary_folder(root, "T1")
    before = folder_snapshot(folder)
    capsys.readouterr()
    assert run_summary(root, monkeypatch, "T1") == 0
    assert capsys.readouterr().out.startswith("identical ")
    assert folder_snapshot(folder) == before


def forbidden_read(run_root, cell):
    raise AssertionError("paired tables must not re-read stored records")


def replacing_validator(real, cells):
    state = {"count": 0}

    def validate_then_replace(run_root, cell, context, replay_seeds, cache):
        outcome = real(run_root, cell, context, replay_seeds, cache)
        state["count"] = state["count"] + 1
        if state["count"] == len(cells):
            for target in cells:
                for seed in range(90000, 90004):
                    path = runner.seed_path(run_root, target, seed)
                    record = runner.read_json(path)
                    record["fpr"]["event"]["ever_pct"] = 77.0
                    record["fpr"]["event"]["denominator"] = 1
                    record["groups"]["honest_counted"] = [0]
                    record["detection"] = None
                    runner.write_atomic(path, record)
        return outcome
    return validate_then_replace


def test_paired_tables_never_read_storage_after_validation(finished_run, tmp_path, monkeypatch, frozen_to_current):
    root = copy_run(finished_run, tmp_path)
    monkeypatch.setattr(summarize, "load_cell_records", forbidden_read)
    built = summarize.validated_tables(root, "SMOKE", CELLS, validate_results.build_context(None), 1, "T")
    assert "SMOKE_paired_fpr.csv" in built["tables"]
    assert "SMOKE_paired_ttd.csv" in built["tables"]


def test_paired_tables_use_validated_records_when_files_change_after_validation(finished_run, tmp_path, monkeypatch, frozen_to_current):
    context = validate_results.build_context(None)
    clean_root = copy_run(finished_run, tmp_path / "clean")
    expected = summarize.validated_tables(clean_root, "SMOKE", CELLS, context, 1, "T")
    root = copy_run(finished_run, tmp_path / "raced")
    real = validate_results.validate_cell
    monkeypatch.setattr(validate_results, "validate_cell", replacing_validator(real, CELLS))
    built = summarize.validated_tables(root, "SMOKE", CELLS, context, 1, "T")
    assert built["tables"]["SMOKE_paired_fpr.csv"] == expected["tables"]["SMOKE_paired_fpr.csv"]
    assert built["tables"]["SMOKE_paired_ttd.csv"] == expected["tables"]["SMOKE_paired_ttd.csv"]
    assert built["tables"] == expected["tables"]
    assert validate_results.input_digest(built["file_hashes"]) == validate_results.input_digest(expected["file_hashes"])


def test_files_changed_after_validation_are_caught_by_verify(finished_run, tmp_path, monkeypatch, frozen_to_current):
    root = copy_run(finished_run, tmp_path)
    real = validate_results.validate_cell
    monkeypatch.setattr(validate_results, "validate_cell", replacing_validator(real, CELLS))
    context = validate_results.build_context(None)
    result = summarize.write_official({"run_root": root, "run_id": "run", "experiment": "SMOKE", "cells": CELLS, "analysis_version": "T1", "replay_seeds": 1, "context": context})
    with pytest.raises(validate_results.ResultIntegrityError) as error:
        summarize.verify_official(result["folder"], CELLS, context, root)
    assert "raw records changed" in error.value.problems[0]


def test_corrupt_input_at_validation_still_fails_closed(finished_run, tmp_path, monkeypatch, frozen_to_current):
    root = copy_run(finished_run, tmp_path)
    integrity.malformed_gzip(root)
    assert run_summary(root, monkeypatch, "T1") == 2
    assert integrity.official_tables(root) == []


def test_comparison_view_is_enough_for_both_paired_tables_and_matches_full_records(finished_run):
    window = AEWMA["primary_window"]
    full_a = summarize.load_cell_records(finished_run, AEWMA)["records"]
    full_b = summarize.load_cell_records(finished_run, STATIC)["records"]
    views_a = []
    views_b = []
    for record in full_a:
        views_a.append(summarize.comparison_view(record, window))
    for record in full_b:
        views_b.append(summarize.comparison_view(record, window))
    pair = {"aewma": AEWMA, "static": STATIC}
    assert summarize.fpr_comparison_rows(pair, views_a, views_b) == summarize.fpr_comparison_rows(pair, full_a, full_b)
    assert summarize.ttd_comparison_rows(pair, views_a, views_b) == summarize.ttd_comparison_rows(pair, full_a, full_b)


def test_official_manifest_maps_the_registry_source_hash_to_the_authorized_one(finished_run, tmp_path, monkeypatch, frozen_to_current):
    root = copy_run(finished_run, tmp_path)
    assert run_summary(root, monkeypatch, "T1") == 0
    with open(os.path.join(official_summary_folder(root, "T1"), "summary_manifest.json")) as handle:
        notes = json.load(handle)["notes"]
    assert summarize.SOURCE_HASH_NOTE in notes
    with open(validate_results.REGISTRY_JSON) as handle:
        registry_hash = json.load(handle)["journal_source_hash"]
    assert registry_hash[:16] in summarize.SOURCE_HASH_NOTE
    assert validate_results.load_baseline()["raw_source_hash"][:16] in summarize.SOURCE_HASH_NOTE
