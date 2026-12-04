import collections
import glob
import hashlib
import os
import sys

sys.path.insert(0, os.getcwd())

from experiments.published import records, registry, runner

ROOT = os.path.join(runner.RESULTS_ROOT, "journal_R2_phase4")
source_hash = runner.source_content_hash()
print("current source hash", source_hash)
problems = []
commits = collections.Counter()
dirty = collections.Counter()
source_hashes = collections.Counter()
total_cells = 0
total_records = 0
for experiment in ["E3", "E4"]:
    cells = runner.select_cells(experiment, None, None)
    expected_ids = set()
    seen = 0
    for cell in cells:
        expected_ids.add(cell["cell_id"])
        key = records.to_plain(runner.cell_key(cell, runner.cell_params(cell), source_hash))
        folder = os.path.join(ROOT, "raw_trials", experiment, cell["cell_id"])
        cell_file = os.path.join(folder, "cell.json")
        if not os.path.exists(cell_file):
            problems.append("missing cell.json " + cell["cell_id"])
        elif runner.read_json(cell_file)["key"] != key:
            problems.append("cell key mismatch " + cell["cell_id"])
        expected_files = set([cell_file])
        for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
            path = runner.seed_path(ROOT, cell, seed)
            expected_files.add(path)
            if not os.path.exists(path):
                problems.append("missing " + path)
                continue
            provenance = runner.read_json(path)["provenance"]
            seen = seen + 1
            if provenance["key"] != key:
                problems.append("key mismatch " + path)
            if provenance["seed"] != seed:
                problems.append("seed mismatch " + path)
            source_hashes[provenance["key"]["source_hash"]] = source_hashes[provenance["key"]["source_hash"]] + 1
            commits[provenance["git_commit_at_run"]] = commits[provenance["git_commit_at_run"]] + 1
            dirty[str(provenance["git_dirty_at_run"])] = dirty[str(provenance["git_dirty_at_run"])] + 1
        for path in glob.glob(os.path.join(folder, "*")):
            if path not in expected_files:
                problems.append("unexpected " + path)
    on_disk = set(os.listdir(os.path.join(ROOT, "raw_trials", experiment)))
    for name in sorted(on_disk - expected_ids):
        problems.append("unregistered cell folder " + name)
    traces = len(glob.glob(os.path.join(ROOT, "traces", experiment, "*", "seed_*.json.gz")))
    print(experiment, "cells", len(cells), "records", seen, "traces", traces)
    total_cells = total_cells + len(cells)
    total_records = total_records + seen
print("TOTAL cells", total_cells, "records", total_records, "expected 500 and 27500")
if total_cells != 500 or total_records != 27500:
    problems.append("totals differ from the registered phase4 stage")
print("source_hash in records", dict(source_hashes))
print("git_commit_at_run", dict(commits))
print("git_dirty_at_run", dict(dirty))
print("temporary files", len(glob.glob(os.path.join(ROOT, "**", "*.tmp-*"), recursive=True)))
print("experiments on disk", sorted(os.listdir(os.path.join(ROOT, "raw_trials"))))
print("top level of run folder", sorted(os.listdir(ROOT)))
print("problems", len(problems))
for problem in problems[:20]:
    print(" ", problem)
lines = []
for base in ["raw_trials", "traces", "manifests"]:
    for folder, names, files in os.walk(os.path.join(ROOT, base)):
        names.sort()
        for name in sorted(files):
            path = os.path.join(folder, name)
            with open(path, "rb") as handle:
                lines.append(hashlib.sha256(handle.read()).hexdigest() + "  " + os.path.relpath(path, ROOT))
with open(sys.argv[1], "w") as handle:
    handle.write("\n".join(lines) + "\n")
print("raw snapshot files", len(lines), "digest", hashlib.sha256(("\n".join(lines) + "\n").encode()).hexdigest())
