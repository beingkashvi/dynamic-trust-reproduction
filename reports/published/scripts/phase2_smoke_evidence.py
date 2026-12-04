import csv
import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

import numpy as np

from dtd.journal_config import journal_params
from dtd.journal_reports import generate_reports
from experiments.published import registry, runner, summarize

CLEAN = os.path.join(runner.RESULTS_ROOT, "smoke_R2_clean")
RESUMED = os.path.join(runner.RESULTS_ROOT, "smoke_R2_resumed")
SAMPLES = os.path.join(runner.RESULTS_ROOT, "phase2_samples")
SAMPLE_DESIGNS = [
    ["e1_design_seed0", "journal_raw_beta__variance_gamma", {}, None],
    ["e2_primary_std_gamma5_seed0", "journal_raw_beta__std_gamma", {"attacker_state": "active"}, {"start": 100, "end": 139, "gamma": 5}],
    ["e2_primary_variance_gamma5_seed0", "journal_raw_beta__variance_gamma", {"attacker_state": "active"}, {"start": 100, "end": 139, "gamma": 5}],
    ["e3_crash_variance_gamma50_seed0", "journal_raw_beta__variance_gamma", {"attacker_state": "none"}, {"start": 75, "end": 85, "gamma": 50}],
    ["e3_crash_std_gamma50_seed0", "journal_raw_beta__std_gamma", {"attacker_state": "none"}, {"start": 75, "end": 85, "gamma": 50}],
]


def file_hash(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def seed_files(run_root):
    found = {}
    folder = os.path.join(run_root, "raw_trials")
    for entry in os.walk(folder):
        for name in sorted(entry[2]):
            if name.startswith("seed_"):
                path = os.path.join(entry[0], name)
                found[os.path.relpath(path, run_root)] = file_hash(path)
    return found


def write_samples():
    os.makedirs(SAMPLES, exist_ok=True)
    rows = []
    for design in SAMPLE_DESIGNS:
        generated = generate_reports(journal_params(design[1], design[2]), 0, design[3])
        path = os.path.join(SAMPLES, design[0] + "_reports.csv")
        with open(path, "w", newline="") as handle:
            writer = csv.writer(handle)
            header = ["round", "truth"]
            for node in range(generated["reports"].shape[1]):
                header.append("node_" + str(node))
            writer.writerow(header)
            for t in range(generated["reports"].shape[0]):
                row = [t, repr(float(generated["truth"][t]))]
                for value in generated["reports"][t]:
                    row.append(repr(float(value)))
                writer.writerow(row)
        rows.append([design[0], design[1], str(design[2]), str(design[3]), str(generated["designated"]), generated["report_hash"], file_hash(path)])
        print("sample", design[0], "report_hash", generated["report_hash"])
    with open(os.path.join(SAMPLES, "SAMPLES_MANIFEST.csv"), "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["sample", "profile", "overrides", "schedule", "designated_attackers", "report_matrix_sha256", "csv_sha256"])
        for row in rows:
            writer.writerow(row)


def main():
    for folder in [CLEAN, RESUMED]:
        if os.path.exists(folder):
            print("refusing to delete preserved F2 evidence:", folder, "(use phase2_r2_validation.py for fresh smoke evidence)")
            return 1
    cells = registry.smoke_cells()
    options = {"source_hash": runner.source_content_hash(), "trace_seeds": 2}
    print("source hash", options["source_hash"])
    runner.write_run_manifest(CLEAN, cells, options["source_hash"])
    runner.write_run_manifest(RESUMED, cells, options["source_hash"])
    for cell in cells:
        clean = runner.run_cell(cell, CLEAN, options)
        partial = dict(cell)
        partial["trials"] = max(1, cell["trials"] // 2)
        first = runner.run_cell(partial, RESUMED, options)
        second = runner.run_cell(cell, RESUMED, options)
        print("cell", cell["cell_id"], "clean written", clean["written"], "| resumed: first", first["written"], "then written", second["written"], "skipped", second["skipped"])
    left = seed_files(CLEAN)
    right = seed_files(RESUMED)
    identical = left == right
    print("seed files clean", len(left), "resumed", len(right), "byte-identical:", identical)
    rerun_written = 0
    for cell in cells:
        rerun_written = rerun_written + runner.run_cell(cell, CLEAN, options)["written"]
    print("idempotent rerun on the clean directory wrote", rerun_written, "files")
    rows = []
    for cell in cells:
        rows.append(summarize.cell_row(cell, CLEAN))
    summarize.write_rows(os.path.join(CLEAN, "metrics", "SMOKE_cells.csv"), rows)
    summarize.write_rows(os.path.join(CLEAN, "metrics", "SMOKE_graph_degeneracy.csv"), summarize.degeneracy_rows(rows))
    print("summary rows", len(rows), "columns", len(rows[0]))
    with open(os.path.join(CLEAN, "logs", "timing.csv")) as handle:
        for line in handle:
            print("timing", line.strip())
    write_samples()
    if not identical or rerun_written != 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
