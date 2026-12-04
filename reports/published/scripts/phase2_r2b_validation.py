import gc
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tracemalloc

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "published"))

import test_journal_r2_integrity as integrity
import test_journal_r2b_release_integrity as r2b

from experiments.published import registry, release_check, runner, summarize, validate_results

SOURCE_RUN = os.path.join(runner.RESULTS_ROOT, "smoke_R2b_clean")
REAL_RESULTS = runner.RESULTS_ROOT
REAL_PDF = validate_results.PDF_PATH
REAL_SELECT = runner.select_cells
VERSION = "A2-smoke"
FAILURES = []


def heading(text):
    print("")
    print("=== " + text)


def expect(condition, text):
    if condition:
        print("  OK   " + text)
    else:
        print("  FAIL " + text)
        FAILURES.append(text)


def fresh_run(work, name):
    run = os.path.join(work, name)
    os.makedirs(run)
    shutil.copytree(os.path.join(SOURCE_RUN, "raw_trials"), os.path.join(run, "raw_trials"))
    return run


def official_exists(run):
    return os.path.exists(os.path.join(run, "official"))


def identities():
    heading("Identities and things that must not have moved")
    baseline = validate_results.load_baseline()
    raw = runner.source_content_hash()
    analysis = validate_results.analysis_content_hash(ROOT)
    print("  git", runner.git_state())
    print("  raw source hash", raw)
    print("  analysis hash", analysis)
    expect(raw.startswith("563027245b71"), "raw source hash is still the F2b value")
    expect(baseline["raw_source_hash"] == raw, "frozen baseline equals the current raw source hash")
    expect(baseline["analysis_hash"] == analysis, "frozen baseline equals the current analysis hash")
    expect(not analysis.startswith("ada54e8c"), "analysis hash moved from F2b, as reporting code changed")
    expect(validate_results.registry_matches_frozen_json(), "registry code expands to the frozen JSON (1,171 cells)")
    expect(validate_results.sha256_file(validate_results.REGISTRY_JSON).startswith("0dfd6adb"), "EXPERIMENT_REGISTRY.json unchanged from F2")
    expect(validate_results.sha256_file(validate_results.REGISTRY_YAML).startswith("2b7ebe05"), "PRE_REGISTERED_EXPERIMENTS.yaml unchanged from F2")
    expect(validate_results.sha256_file(os.path.join(ROOT, "experiments", "published", "runner.py")).startswith("1b6ee84b"), "runner.py unchanged from F2b")
    golden = subprocess.run(["git", "diff", "--stat", "bb0d94c", "--", "tests/published/golden"], cwd=ROOT, capture_output=True, text=True).stdout
    expect(golden == "", "golden traces unchanged since commit bb0d94c")
    with open(os.path.join(ROOT, "reports", "published", "APPROVALS.json")) as handle:
        approvals = json.load(handle)
    expect(approvals["approved_stages"] == [], "APPROVALS.json approves no stage")
    present = sorted(os.listdir(REAL_RESULTS))
    print("  results/published holds", present)
    allowed = ["phase1_diagnostics", "phase2_samples", "smoke_R2_clean", "smoke_R2_resumed", "smoke_R2b_clean", "smoke_R2b_resumed", ".DS_Store"]
    extra = []
    for name in present:
        if name not in allowed:
            extra.append(name)
    expect(extra == [], "no E1-E6 or A29 run folder exists")


def pdf_refusal(work):
    heading("R2b-1: official summary and release check refuse an unverified PDF (real smoke records, isolated copies)")
    before = validate_results.sha256_file(REAL_PDF)
    runner.RESULTS_ROOT = work
    stand_in = os.path.join(work, "changed.pdf")
    with open(REAL_PDF, "rb") as handle:
        data = bytearray(handle.read())
    data[len(data) // 2] = (data[len(data) // 2] + 1) % 256
    with open(stand_in, "wb") as handle:
        handle.write(bytes(data))
    cases = {"missing": os.path.join(work, "absent.pdf"), "one byte changed": stand_in}
    for label in sorted(cases):
        name = "pdf_" + label.replace(" ", "_")
        run = fresh_run(work, name)
        validate_results.PDF_PATH = cases[label]
        print("  --- PDF", label, ": official summary")
        code = summarize.main(["--experiment", "SMOKE", "--run-id", name, "--analysis-version", VERSION])
        expect(code == 2, "official summary exits 2 with the PDF " + label)
        expect(not official_exists(run), "no official output written with the PDF " + label)
        print("  --- PDF", label, ": release check")
        code = release_check.main(["--stage", "phase3"])
        expect(code == 1, "release_check --stage phase3 is NOT READY with the PDF " + label)
        pdf_check = release_check.release_checks("phase3", {"approved_stages": ["phase3"]}, {"commit": "abc", "dirty": False}, validate_results.load_baseline(), release_check.current_state(), 100000.0)
        failed = []
        for check in pdf_check:
            if not check["passed"]:
                failed.append(check["check"])
        expect(failed == ["published PDF bytes match the pinned hash"], "with every other condition good, the PDF alone blocks the release: " + str(failed))
        metadata = {"analysis_version": "A2-override", "decision_id": "J-test", "reason": "attempted bypass", "raw_source_hash": runner.source_content_hash(), "registry_sha256": validate_results.sha256_file(validate_results.REGISTRY_JSON), "analysis_hash": validate_results.analysis_content_hash(ROOT)}
        path = os.path.join(work, "metadata.json")
        with open(path, "w") as handle:
            json.dump(metadata, handle)
        code = summarize.main(["--experiment", "SMOKE", "--run-id", name, "--analysis-version", "A2-override", "--analysis-metadata", path])
        expect(code == 2 and not official_exists(run), "analysis metadata cannot bypass the check with the PDF " + label)
    validate_results.PDF_PATH = REAL_PDF
    print("  --- real PDF, release check (NOT READY is expected: no approval, uncommitted work)")
    code = release_check.main(["--stage", "phase3"])
    expect(code == 1, "today's release check stays NOT READY")
    expect(release_check.current_state()["pdf"]["verified"] is True, "the real PDF verifies")
    expect(validate_results.sha256_file(REAL_PDF) == before and before == validate_results.PDF_SHA256, "the real reference PDF was not altered: " + before)
    runner.RESULTS_ROOT = REAL_RESULTS


def snapshot(folder):
    contents = {}
    for name in sorted(os.listdir(folder)):
        with open(os.path.join(folder, name), "rb") as handle:
            contents[name] = handle.read()
    return contents


def restore(folder, contents):
    shutil.rmtree(folder)
    os.makedirs(folder)
    for name in contents:
        with open(os.path.join(folder, name), "wb") as handle:
            handle.write(contents[name])


def tampering(work):
    heading("R2b-2: a rerun verifies an existing official summary first (real smoke records, isolated copy)")
    runner.RESULTS_ROOT = work
    run = fresh_run(work, "tamper")
    code = summarize.main(["--experiment", "SMOKE", "--run-id", "tamper", "--analysis-version", VERSION])
    expect(code == 0, "first official summary is written")
    folder = summarize.official_folder(run, "SMOKE", VERSION, validate_results.analysis_content_hash(ROOT))
    print("  tables:", sorted(os.listdir(folder)))
    clean = snapshot(folder)
    code = summarize.main(["--experiment", "SMOKE", "--run-id", "tamper", "--analysis-version", VERSION])
    expect(code == 0, "untouched rerun is idempotent and reported identical")
    expect(snapshot(folder) == clean, "untouched rerun changes no byte")
    cases = []
    for function in r2b.TAMPERINGS:
        cases.append(function)
    for function in cases:
        print("  --- " + function.__name__)
        function(folder)
        tampered = snapshot(folder)
        code = summarize.main(["--experiment", "SMOKE", "--run-id", "tamper", "--analysis-version", VERSION])
        expect(code == 2, function.__name__ + ": rerun exits 2, not identical")
        expect(snapshot(folder) == tampered, function.__name__ + ": refused rerun overwrites nothing")
        restore(folder, clean)
    code = summarize.main(["--experiment", "SMOKE", "--run-id", "tamper", "--analysis-version", VERSION])
    expect(code == 0, "restored summary is accepted again")
    print("  --- F2b summary A1-smoke, read-only check against the F2c analysis code")
    context = validate_results.build_context(None)
    stale = summarize.official_folder(SOURCE_RUN, "SMOKE", "A1-smoke", "ada54e8c85869432b3cf8872184f721f6e94f9e4e7e5a00244a331a740e64e9e")
    refused = False
    try:
        summarize.verify_official(stale, runner.select_cells("SMOKE", None, None), context, SOURCE_RUN)
    except validate_results.ResultIntegrityError as error:
        refused = True
        print("  REFUSED:", error.problems)
    expect(refused, "the F2b summary, kept as evidence, is refused as stale under the new analysis hash")
    runner.RESULTS_ROOT = REAL_RESULTS


def paired_rows(root):
    rows = {}
    pair = {"aewma": integrity.AEWMA, "static": integrity.STATIC}
    records_a = summarize.load_cell_records(root, integrity.AEWMA)["records"]
    records_b = summarize.load_cell_records(root, integrity.STATIC)["records"]
    rows["fpr"] = summarize.fpr_comparison_rows(pair, records_a, records_b)
    rows["ttd"] = summarize.ttd_comparison_rows(pair, records_a, records_b)
    return rows


def validated_pairs(work):
    heading("R2b-3: paired tables come from validated records (tiny two-arm fixture of integrity tests)")
    base = os.path.join(work, "finished")
    options = {"source_hash": runner.source_content_hash(), "trace_seeds": 0}
    for cell in integrity.CELLS:
        runner.run_cell(cell, base, options)
    context = validate_results.build_context(None)
    expected = summarize.validated_tables(base, "SMOKE", integrity.CELLS, context, 1, "T")
    clean_rows = paired_rows(base)
    raced = os.path.join(work, "raced")
    shutil.copytree(base, raced)
    real = validate_results.validate_cell
    validate_results.validate_cell = r2b.replacing_validator(real, integrity.CELLS)
    built = summarize.validated_tables(raced, "SMOKE", integrity.CELLS, context, 1, "T")
    validate_results.validate_cell = real
    replaced_rows = paired_rows(raced)
    expect(replaced_rows != clean_rows, "control: the records now on disk give different paired rows, so a re-read would be visible")
    expect(built["tables"]["SMOKE_paired_fpr.csv"] == expected["tables"]["SMOKE_paired_fpr.csv"], "paired FPR table is byte-equal to the clean build, ignoring the replacement")
    expect(built["tables"]["SMOKE_paired_ttd.csv"] == expected["tables"]["SMOKE_paired_ttd.csv"], "paired TtD table is byte-equal to the clean build, ignoring the replacement")
    expect(built["file_hashes"] == expected["file_hashes"], "first-pass file hashes are kept for the manifest input digest")
    print("  paired FPR table built from validated records:")
    print(built["tables"]["SMOKE_paired_fpr.csv"])
    forbidden = summarize.load_cell_records
    summarize.load_cell_records = r2b.forbidden_read
    again = summarize.validated_tables(base, "SMOKE", integrity.CELLS, context, 1, "T")
    summarize.load_cell_records = forbidden
    expect(again["tables"] == expected["tables"], "official tables build with the unvalidated read path disabled")
    raced_official = os.path.join(work, "raced_official")
    shutil.copytree(base, raced_official)
    validate_results.validate_cell = r2b.replacing_validator(real, integrity.CELLS)
    written = summarize.write_official({"run_root": raced_official, "run_id": "raced_official", "experiment": "SMOKE", "cells": integrity.CELLS, "analysis_version": "T1", "replay_seeds": 1, "context": context})
    validate_results.validate_cell = real
    refused = False
    try:
        summarize.verify_official(written["folder"], integrity.CELLS, context, raced_official)
    except validate_results.ResultIntegrityError as error:
        refused = True
        print("  --verify says:", error.problems)
    expect(refused, "--verify afterwards reports that the raw records changed")
    corrupt = os.path.join(work, "corrupt")
    shutil.copytree(base, corrupt)
    integrity.malformed_gzip(corrupt)
    refused = False
    try:
        summarize.validated_tables(corrupt, "SMOKE", integrity.CELLS, context, 1, "T")
    except validate_results.ResultIntegrityError as error:
        refused = True
        print("  corrupt input:", error.problems[:1])
    expect(refused, "corrupt input at the validation step still fails closed")


def node_count(cell):
    return runner.cell_params(cell)["N"]


def memory_estimate():
    heading("Memory for retained comparison views (estimate from smoke records; no experiment was run)")
    cells = runner.select_cells("SMOKE", None, None)
    cell = cells[0]
    smoke_nodes = node_count(cell)
    print("  measured cell", cell["cell_id"], "trials", cell["trials"], "nodes", smoke_nodes)
    stored = summarize.load_cell_records(SOURCE_RUN, cell)["records"]
    gc.collect()
    tracemalloc.start()
    views = []
    for record in stored:
        loaded = json.loads(json.dumps(record))
        views.append(summarize.comparison_view(loaded, cell["primary_window"]))
        del loaded
    gc.collect()
    used = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    per_record = used / float(len(views))
    print("  retained bytes per record:", int(per_record))
    print("  uncompressed JSON bytes per full record:", int(len(json.dumps(stored[0]))), "; per view:", int(len(json.dumps(views[0]))))
    print("  estimate = runs x bytes per record x (cell nodes / smoke nodes), per summarised experiment; records of other sizes were not measured")
    for name, cells_of in [("E1", registry.e1_cells), ("E2", registry.e2_cells), ("E3", registry.e3_cells), ("E4", registry.e4_cells), ("E5", registry.e5_cells), ("E6", registry.e6_cells)]:
        seen = []
        runs = 0
        estimate = 0.0
        for pair in summarize.comparison_pairs(cells_of()):
            for arm in [pair["aewma"], pair["static"]]:
                if arm["cell_id"] not in seen:
                    seen.append(arm["cell_id"])
                    runs = runs + arm["trials"]
                    estimate = estimate + arm["trials"] * per_record * node_count(arm) / float(smoke_nodes)
        print(" ", name, "paired cells", len(seen), "runs retained", runs, "estimated MB", round(estimate / (1024.0 * 1024.0), 1))


def main():
    print("Phase 2 R2b validation: no E1-E6 run is made; all tampering is on temporary copies")
    work = tempfile.mkdtemp()
    identities()
    pdf_refusal(work)
    tampering(work)
    runner.select_cells = r2b_select
    validated_pairs(work)
    runner.select_cells = REAL_SELECT
    memory_estimate()
    identities()
    shutil.rmtree(work)
    print("")
    print("failures:", len(FAILURES))
    for failure in FAILURES:
        print("  ", failure)
    return len(FAILURES)


def r2b_select(experiment, stage, cell_id):
    return integrity.CELLS


if __name__ == "__main__":
    sys.exit(main())
