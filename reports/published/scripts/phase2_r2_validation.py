import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "published"))

import test_journal_r2_integrity as integrity

from dtd.journal_config import journal_params
from experiments.published import comparisons, registry, release_check, runner, summarize, validate_results

CLEAN = "smoke_R2b_clean"
RESUMED = "smoke_R2b_resumed"
REAL_RESULTS = runner.RESULTS_ROOT
REAL_SELECT = runner.select_cells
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


def identities():
    heading("Identities")
    baseline = validate_results.load_baseline()
    print("  git HEAD", runner.git_state())
    print("  raw source hash", runner.source_content_hash())
    print("  analysis hash", validate_results.analysis_content_hash(ROOT))
    print("  registry JSON", validate_results.sha256_file(validate_results.REGISTRY_JSON))
    print("  registry YAML", validate_results.sha256_file(validate_results.REGISTRY_YAML))
    expect(baseline["raw_source_hash"] == runner.source_content_hash(), "frozen baseline equals the current raw source hash")
    expect(baseline["analysis_hash"] == validate_results.analysis_content_hash(ROOT), "frozen baseline equals the current analysis hash")
    expect(validate_results.registry_matches_frozen_json(), "registry code expands to the frozen F2 JSON (1,171 cells)")
    expect(validate_results.sha256_file(validate_results.REGISTRY_JSON).startswith("0dfd6adb"), "EXPERIMENT_REGISTRY.json unchanged from F2")
    expect(validate_results.sha256_file(validate_results.REGISTRY_YAML).startswith("2b7ebe05"), "PRE_REGISTERED_EXPERIMENTS.yaml unchanged from F2")


def negative_tests():
    heading("Negative tests: every corruption is refused with a nonzero exit and no official table")
    work = tempfile.mkdtemp()
    base = os.path.join(work, "finished")
    options = {"source_hash": runner.source_content_hash(), "trace_seeds": 0}
    for cell in integrity.CELLS:
        runner.run_cell(cell, base, options)

    def cells_only(experiment, labels_filter, limit):
        return integrity.CELLS
    runner.select_cells = cells_only
    for corruption in integrity.CORRUPTIONS:
        results = os.path.join(work, corruption.__name__)
        root = os.path.join(results, "run")
        shutil.copytree(base, root)
        corruption(root)
        runner.RESULTS_ROOT = results
        context = validate_results.build_context(None)
        reason = ""
        try:
            summarize.write_official({"run_root": root, "run_id": "run", "experiment": "SMOKE", "cells": integrity.CELLS, "analysis_version": "T1", "replay_seeds": 1, "context": context})
        except validate_results.ResultIntegrityError as error:
            reason = error.problems[0]
        stdout = sys.stdout
        sys.stdout = open(os.devnull, "w")
        code = summarize.main(["--experiment", "SMOKE", "--run-id", "run", "--analysis-version", "T1"])
        sys.stdout.close()
        sys.stdout = stdout
        expect(code == 2 and integrity.official_tables(root) == [] and reason != "", corruption.__name__.ljust(32) + " exit " + str(code) + " | " + reason[:110])
    runner.select_cells = REAL_SELECT
    runner.RESULTS_ROOT = REAL_RESULTS
    shutil.rmtree(work)


def interrupted_run(cell, root, options):
    real = runner.generate_reports
    limit = max(1, cell["trials"] // 2)
    state = {"calls": 0}

    def stopping(params, seed, schedule):
        if state["calls"] == limit:
            raise KeyboardInterrupt()
        state["calls"] = state["calls"] + 1
        return real(params, seed, schedule)
    runner.generate_reports = stopping
    try:
        runner.run_cell(cell, root, options)
    except KeyboardInterrupt:
        pass
    runner.generate_reports = real
    return limit


def smoke_reproducibility():
    heading("Clean and resumed execution on the calm non-headline smoke cells (seeds 90000+)")
    clean = os.path.join(REAL_RESULTS, CLEAN)
    resumed = os.path.join(REAL_RESULTS, RESUMED)
    for folder in [clean, resumed]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
    cells = registry.smoke_cells()
    options = {"source_hash": runner.source_content_hash(), "trace_seeds": 2}
    runner.write_run_manifest(clean, cells, options["source_hash"])
    runner.write_run_manifest(resumed, cells, options["source_hash"])
    for cell in cells:
        runner.run_cell(cell, clean, options)
        stopped = interrupted_run(cell, resumed, options)
        continued = runner.run_cell(cell, resumed, options)
        print("  ", cell["cell_id"], "interrupted after", stopped, "seeds; resume skipped", continued["skipped"], "and wrote", continued["written"])
    first = validate_results.hash_registered_inputs(clean, cells)
    second = validate_results.hash_registered_inputs(resumed, cells)
    expect(first["hashes"] == second["hashes"] and len(first["hashes"]) == 41, "clean and resumed: 41 of 41 record files byte-identical")
    written = 0
    for cell in cells:
        written = written + runner.run_cell(cell, clean, options)["written"]
    expect(written == 0, "idempotent rerun wrote 0 files")


def real_official_summary():
    heading("Official summary pipeline on the completed smoke run (non-headline)")
    code = summarize.main(["--experiment", "SMOKE", "--run-id", CLEAN, "--analysis-version", "A1-smoke"])
    expect(code == 0, "official summary of the complete run succeeds")
    context = validate_results.build_context(None)
    root = os.path.join(REAL_RESULTS, CLEAN)
    folder = summarize.official_folder(root, "SMOKE", "A1-smoke", context["analysis_hash"])
    manifest = json.load(open(os.path.join(folder, "summary_manifest.json")))
    print("  manifest: records", manifest["input_records"], "| cells", manifest["cells"], "| replayed", manifest["validation"]["seeds_replayed"], "| relation", manifest["relation_to_frozen_baseline"], "| tables", sorted(manifest["tables"].keys()))
    expect(manifest["input_records"] == 41 and manifest["validation"]["seeds_replayed"] == 6, "41 records validated, one seed per cell replayed")
    code = summarize.main(["--experiment", "SMOKE", "--run-id", CLEAN, "--analysis-version", "A1-smoke"])
    expect(code == 0, "identical rerun reports identical and writes nothing")
    code = summarize.main(["--experiment", "SMOKE", "--run-id", CLEAN, "--verify", folder])
    expect(code == 0, "--verify accepts the current summary")
    other = os.path.join(REAL_RESULTS, RESUMED)
    summarize.main(["--experiment", "SMOKE", "--run-id", RESUMED, "--analysis-version", "A1-smoke"])
    other_manifest = json.load(open(os.path.join(summarize.official_folder(other, "SMOKE", "A1-smoke", context["analysis_hash"]), "summary_manifest.json")))
    expect(other_manifest["tables"] == manifest["tables"] and other_manifest["input_digest"] == manifest["input_digest"], "clean and resumed runs give byte-identical official tables")
    work = tempfile.mkdtemp()
    runner.RESULTS_ROOT = work
    stale = os.path.join(work, "stale")
    shutil.copytree(os.path.join(REAL_RESULTS, "smoke_R2_clean"), stale)
    code = summarize.main(["--experiment", "SMOKE", "--run-id", "stale", "--analysis-version", "A1-smoke"])
    expect(code == 2 and not os.path.exists(os.path.join(stale, "official")), "real F2 smoke records (older source hash 76b3a002) are refused as stale")
    partial = os.path.join(work, "partial")
    shutil.copytree(root, partial)
    shutil.rmtree(os.path.join(partial, "official"))
    os.remove(runner.seed_path(partial, registry.smoke_cells()[0], 90009))
    code = summarize.main(["--experiment", "SMOKE", "--run-id", "partial", "--analysis-version", "A1-smoke"])
    expect(code == 2 and not os.path.exists(os.path.join(partial, "official")), "real smoke run missing its last seed is refused")
    code = summarize.main(["--experiment", "SMOKE", "--run-id", "partial", "--allow-partial-preview"])
    names = sorted(os.listdir(os.path.join(partial, "preview", "SMOKE")))
    expect(code == 0 and not os.path.exists(os.path.join(partial, "official")) and names[0].startswith("INCOMPLETE_NOT_A_REPRODUCTION_RESULT__"), "preview is written only under preview/, labelled INCOMPLETE")
    runner.RESULTS_ROOT = REAL_RESULTS
    shutil.rmtree(work)


def comparison_refusals():
    heading("Paired comparisons")
    work = tempfile.mkdtemp()
    options = {"source_hash": runner.source_content_hash(), "trace_seeds": 0}
    made = {}
    for state in ["dormant", "none"]:
        cell = integrity.tiny_cell(state, {"N": 8, "n_attackers": 2, "T": 30, "first_malicious_round": 20, "attacker_state": state}, "static", 3)
        runner.run_cell(cell, work, options)
        made[state] = summarize.load_cell_records(work, cell)["records"]
    print("  dormant and none report hashes equal:", made["dormant"][0]["provenance"]["report_hash"] == made["none"][0]["provenance"]["report_hash"], "| counted honest", len(made["dormant"][0]["groups"]["honest_counted"]), "vs", len(made["none"][0]["groups"]["honest_counted"]))
    try:
        summarize.paired_comparison(made["dormant"], made["none"], ["fpr", "event", "ever_pct"])
        expect(False, "dormant vs none refused")
    except comparisons.NonComparableError as error:
        expect(True, "dormant vs none refused: " + str(error)[:90])
    shutil.rmtree(work)
    pairs = summarize.comparison_pairs(registry.e2_cells())
    mixed = 0
    for pair in pairs:
        if pair["aewma"]["overrides"] != pair["static"]["overrides"] or pair["aewma"]["schedule"] != pair["static"]["schedule"] or pair["aewma"]["gamma_mode"] != pair["static"]["gamma_mode"]:
            mixed = mixed + 1
    expect(mixed == 0 and len(pairs) > 0, "registered E2 comparison pairs: " + str(len(pairs)) + ", none across populations")


def approval_gate():
    heading("Approval gate")
    approved = runner.approvals()
    print("  APPROVALS.json approved_stages =", approved["approved_stages"], "| sha256", validate_results.sha256_file(runner.APPROVALS_PATH))
    expect(runner.approved_stage_list(approved) == [], "APPROVALS.json is valid and approves nothing")
    for experiment in ["E1", "A29", "E2", "E3", "E4", "E5", "E6", "ALL"]:
        run_id = "gate_check_" + str(os.getpid())
        refused = False
        try:
            runner.main(["--experiment", experiment, "--run-id", run_id])
        except PermissionError:
            refused = True
        expect(refused and not os.path.exists(os.path.join(REAL_RESULTS, run_id)), experiment + " refused before any write")
    e1 = registry.e1_cells()[0]
    for bad in [{"approved_stages": {"phase3": False}}, {"approved_stages": "not phase3 yet"}, {"approved_stages": ["phase3 maybe"]}, {"approved": ["phase3"]}]:
        refused = False
        try:
            runner.require_approval(e1, bad)
        except PermissionError:
            refused = True
        expect(refused, "fails closed on " + json.dumps(bad))


def release_gate():
    heading("Release check as it stands now (NOT READY is the expected state: not committed, phase3 not approved)")
    code = release_check.main(["--stage", "phase3"])
    expect(code == 1, "release check refuses phase3 today")


def frozen_evidence():
    heading("Frozen evidence and legacy state")
    golden = subprocess.run(["git", "diff", "--stat", "bb0d94c", "--", "tests/published/golden"], cwd=ROOT, capture_output=True, text=True).stdout
    expect(golden.strip() == "", "Phase 1 golden traces identical to commit bb0d94c")
    phase1 = ["tests/published/journal_reference.py", "tests/published/test_journal_config.py", "tests/published/test_journal_reports.py", "tests/published/test_journal_mis.py", "tests/published/test_journal_engine.py", "tests/published/test_journal_reference_agreement.py", "tests/published/test_journal_legacy_immutable.py"]
    tests = subprocess.run(["git", "diff", "--stat", "bb0d94c", "--"] + phase1, cwd=ROOT, capture_output=True, text=True).stdout
    expect(tests.strip() == "", "Phase 1 test files identical to commit bb0d94c")
    legacy = subprocess.run(["git", "diff", "--stat", "080b5c6", "--", "dtd/core.py", "dtd/config.py", "dtd/simulation.py", "dtd/calibration.py", "dtd/metrics.py", "experiments/v2", "theory", "iot", "benchmark", "baseline", "results/v2", "results/phase2", "results/phase3", "results/phase4", "results/theory", "results/benchmark"], cwd=ROOT, capture_output=True, text=True).stdout
    expect(legacy.strip() == "", "legacy code and results identical to the archival commit 080b5c6")
    archive = os.path.join(ROOT, "reports", "published", "archive")
    expect(validate_results.sha256_file(os.path.join(archive, "PHASE2_PROTOCOL_F2.md")).startswith("26edb96a"), "F2 protocol archived unchanged")
    expect(validate_results.sha256_file(os.path.join(archive, "GRAPH_DEGENERACY_NOTE_F2.md")).startswith("35b52b9d"), "F2 graph note archived unchanged")
    expect(validate_results.sha256_file(os.path.join(archive, "PRE_REGISTERED_EXPERIMENTS_v1.yaml")).startswith("06c6bd05"), "F1 design grid archived unchanged")
    expect(validate_results.sha256_file(os.path.join(ROOT, "reports", "published", "ASSUMPTION_REGISTER.md")).startswith("4a8a6640"), "assumption register unchanged from F1")
    headline = []
    for name in sorted(os.listdir(REAL_RESULTS)):
        for experiment in ["E1", "A29", "E2", "E3", "E4", "E5", "E6"]:
            if os.path.exists(os.path.join(REAL_RESULTS, name, "raw_trials", experiment)):
                headline.append(name + "/" + experiment)
    print("  results/published:", sorted(os.listdir(REAL_RESULTS)))
    expect(headline == [], "no E1-E6 or A29 raw results exist anywhere under results/published")


def graph_note_arithmetic():
    heading("Arithmetic behind GRAPH_DEGENERACY_NOTE.md (DERIVED)")
    sigma = journal_params("journal_raw_beta__variance_gamma", None)["sigma_noise"]
    mean = 2.0 * sigma / math.sqrt(math.pi)
    theta = 0.1742574504243236
    z = mean / (sigma * math.sqrt(2.0))
    above = math.erfc(z / math.sqrt(2.0))
    tail = 0.0
    for k in range(3):
        tail = tail + math.comb(100, k) * above ** k * (1.0 - above) ** (100 - k)
    print("  true mean disagreement", mean, "| theta <= 3 x mean:", theta <= 3.0 * mean, "| P(d >= mean)", above)
    print("  P(one pair below primary theta after 100 honest rounds) <=", tail)
    spread = math.sqrt(2.0 * sigma * sigma * (1.0 - 2.0 / math.pi))
    scaled = theta * 31.5 / 1.19
    distance = (100.0 * mean - scaled) / (10.0 * spread)
    below = 0.5 * math.erfc(distance / math.sqrt(2.0))
    print("  K-scaled theta", scaled, "| w after 100 rounds: mean", 100.0 * mean, "SD", 10.0 * spread, "| P(pair below)", below, "| any of 3 attacker pairs", 1.0 - (1.0 - below) ** 3)


def main():
    identities()
    negative_tests()
    smoke_reproducibility()
    real_official_summary()
    comparison_refusals()
    approval_gate()
    release_gate()
    frozen_evidence()
    graph_note_arithmetic()
    print("")
    print("SUMMARY: failures =", len(FAILURES))
    for failure in FAILURES:
        print("  ", failure)
    return len(FAILURES)


if __name__ == "__main__":
    sys.exit(main())
