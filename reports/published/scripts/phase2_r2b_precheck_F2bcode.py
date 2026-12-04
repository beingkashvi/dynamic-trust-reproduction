import csv
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "published"))

import test_journal_r2_integrity as integrity

from experiments.published import runner, summarize, validate_results

work = tempfile.mkdtemp()
results = os.path.join(work, "results")
root = os.path.join(results, "run")
options = {"source_hash": runner.source_content_hash(), "trace_seeds": 0}
for cell in integrity.CELLS:
    runner.run_cell(cell, root, options)
runner.RESULTS_ROOT = results


def cells_only(experiment, labels_filter, limit):
    return integrity.CELLS


runner.select_cells = cells_only
real_pdf = validate_results.PDF_PATH

print("R2b-1 on the F2b code")
validate_results.PDF_PATH = os.path.join(work, "no_such.pdf")
code = summarize.main(["--experiment", "SMOKE", "--run-id", "run", "--analysis-version", "NOPDF"])
print("  PDF missing: official summary exit code", code, "| official tables written:", len(integrity.official_tables(root)) > 0)
validate_results.PDF_PATH = real_pdf
shutil.rmtree(os.path.join(root, "official"))

print("R2b-2 on the F2b code")
code = summarize.main(["--experiment", "SMOKE", "--run-id", "run", "--analysis-version", "T1"])
folder = summarize.official_folder(root, "SMOKE", "T1", validate_results.analysis_content_hash(ROOT))
with open(os.path.join(folder, "SMOKE_cells.csv"), "a") as handle:
    handle.write("edited\n")
print("  CSV edited, rerun exit code", summarize.main(["--experiment", "SMOKE", "--run-id", "run", "--analysis-version", "T1"]))
os.remove(os.path.join(folder, "SMOKE_paired_fpr.csv"))
print("  CSV deleted, rerun exit code", summarize.main(["--experiment", "SMOKE", "--run-id", "run", "--analysis-version", "T1"]))
shutil.rmtree(os.path.join(root, "official"))

print("R2b-3 on the F2b code")
real_validate = validate_results.validate_cell
state = {"count": 0}


def validate_then_replace(run_root, cell, context, replay_seeds, cache):
    outcome = real_validate(run_root, cell, context, replay_seeds, cache)
    state["count"] = state["count"] + 1
    if state["count"] == len(integrity.CELLS):
        for target in integrity.CELLS:
            path = runner.seed_path(run_root, target, 90000)
            record = runner.read_json(path)
            record["fpr"]["event"]["ever_pct"] = 77.0
            runner.write_atomic(path, record)
    return outcome


before = summarize.validated_tables(root, "SMOKE", integrity.CELLS, validate_results.build_context(None), 1, "T")
validate_results.validate_cell = validate_then_replace
after = summarize.validated_tables(root, "SMOKE", integrity.CELLS, validate_results.build_context(None), 1, "T")
validate_results.validate_cell = real_validate
print("  file replaced after validation: paired FPR table changed:", before["tables"]["SMOKE_paired_fpr.csv"] != after["tables"]["SMOKE_paired_fpr.csv"])
shutil.rmtree(work)
