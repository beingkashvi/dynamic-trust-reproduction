import argparse
import gzip
import hashlib
import json
import os
import platform
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import numpy as np

from dtd.journal_calibration import calibrate
from dtd.journal_config import CODE_VERSION, PDF_SHA256, config_hash, journal_params
from dtd.journal_engine import run_journal
from dtd.journal_reports import generate_reports
from experiments.published import records
from experiments.published import registry

RESULTS_ROOT = os.path.join(ROOT, "results", "published")
APPROVALS_PATH = os.path.join(ROOT, "reports", "published", "APPROVALS.json")
SOURCE_FILES = [
    "dtd/core.py",
    "dtd/mis.py",
    "dtd/metrics.py",
    "dtd/journal_config.py",
    "dtd/journal_reports.py",
    "dtd/journal_calibration.py",
    "dtd/journal_engine.py",
    "dtd/journal_metrics.py",
    "experiments/published/registry.py",
    "experiments/published/records.py",
    "experiments/published/runner.py",
]


def source_content_hash():
    digest = hashlib.sha256()
    for path in sorted(SOURCE_FILES):
        digest.update(path.encode("utf-8"))
        digest.update(b"\0")
        with open(os.path.join(ROOT, path), "rb") as handle:
            digest.update(handle.read())
        digest.update(b"\0")
    return digest.hexdigest()


def git_state():
    state = {"commit": None, "dirty": None}
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True)
        state["commit"] = commit.stdout.strip()
        status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, check=True)
        state["dirty"] = len(status.stdout.strip()) > 0
    except (OSError, subprocess.CalledProcessError):
        pass
    return state


def approvals():
    if not os.path.exists(APPROVALS_PATH):
        return {"approved_stages": []}
    with open(APPROVALS_PATH) as handle:
        return json.load(handle)


def approved_stage_list(approved):
    stages = None
    if isinstance(approved, dict):
        stages = approved.get("approved_stages")
    if not isinstance(stages, list):
        raise PermissionError("approved_stages in reports/published/APPROVALS.json must be a list of stage names; refusing to run")
    known = []
    for experiment in registry.STAGES:
        if registry.STAGES[experiment] != "smoke":
            known.append(registry.STAGES[experiment])
    for stage in stages:
        if stage not in known:
            raise PermissionError("unknown approved stage " + repr(stage) + " in reports/published/APPROVALS.json; refusing to run")
    return stages


def require_approval(cell, approved):
    if cell["stage"] == "smoke":
        return
    if cell["stage"] not in approved_stage_list(approved):
        raise PermissionError("stage " + cell["stage"] + " (" + cell["experiment"] + ") is not approved in reports/published/APPROVALS.json; full E1-E6 runs wait for the Phase 2 review")


def cell_params(cell):
    return calibrate(journal_params(cell["profile"], cell["overrides"]))


def cell_key(cell, params, source_hash):
    key = {}
    key["registry_version"] = registry.REGISTRY_VERSION
    key["cell_id"] = cell["cell_id"]
    key["config_hash"] = config_hash(params)
    key["source_hash"] = source_hash
    key["pdf_sha256"] = PDF_SHA256
    key["code_version"] = CODE_VERSION
    return key


TRACE_LABELS = ["PRIMARY-BY-PROVENANCE", "AUDIT-A29-NAMED", "AUDIT-EXTRA", "SMOKE - NON-HEADLINE"]


def seed_path(run_root, cell, seed):
    return os.path.join(run_root, "raw_trials", cell["experiment"], cell["cell_id"], "seed_" + str(seed).zfill(6) + ".json.gz")


def trace_path(run_root, cell, seed):
    return os.path.join(run_root, "traces", cell["experiment"], cell["cell_id"], "seed_" + str(seed).zfill(6) + ".json.gz")


def traced_seeds(cell, limit):
    for label in cell["labels"]:
        if label in TRACE_LABELS:
            return limit
    return 0


def write_atomic(path, payload):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = path + ".tmp-" + str(os.getpid())
    text = json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"
    with open(temporary, "wb") as raw:
        if path.endswith(".gz"):
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=6) as handle:
                handle.write(text.encode("utf-8"))
        else:
            raw.write(text.encode("utf-8"))
        raw.flush()
        os.fsync(raw.fileno())
    os.replace(temporary, path)


def read_json(path):
    if path.endswith(".gz"):
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            return json.load(handle)
    with open(path) as handle:
        return json.load(handle)


def check_or_write_cell_file(run_root, cell, params, key):
    path = os.path.join(run_root, "raw_trials", cell["experiment"], cell["cell_id"], "cell.json")
    payload = records.to_plain({"cell": cell, "key": key, "params": params})
    if os.path.exists(path):
        existing = read_json(path)
        if existing["key"] != payload["key"]:
            raise ValueError("cell " + cell["cell_id"] + " already exists under " + run_root + " with a different key; refusing to mix results (use a new run directory)")
        return
    write_atomic(path, payload)


def run_cell(cell, run_root, options):
    approved = approvals()
    require_approval(cell, approved)
    params = cell_params(cell)
    source_hash = options["source_hash"]
    key = cell_key(cell, params, source_hash)
    check_or_write_cell_file(run_root, cell, params, key)
    git = git_state()
    counts = {"written": 0, "skipped": 0}
    start = time.time()
    first = cell["seed_start"]
    for seed in range(first, first + cell["trials"]):
        path = seed_path(run_root, cell, seed)
        if os.path.exists(path):
            existing = read_json(path)
            if existing["provenance"]["key"] != records.to_plain(key):
                raise ValueError(path + " exists with a different key; refusing to overwrite")
            counts["skipped"] = counts["skipped"] + 1
            continue
        generated = generate_reports(params, seed, cell["schedule"])
        engine_options = {"audit_exact": cell["audit_exact"], "keep_weights": False}
        log = run_journal(generated["reports"], params, cell["method"], engine_options)
        provenance = {}
        provenance["key"] = key
        provenance["seed"] = seed
        provenance["experiment"] = cell["experiment"]
        provenance["labels"] = cell["labels"]
        provenance["method"] = cell["method"]
        provenance["profile"] = cell["profile"]
        provenance["beta_mode"] = "not_applicable"
        if cell["beta_applicable"]:
            provenance["beta_mode"] = cell["beta_mode"]
        provenance["gamma_mode"] = "not_applicable"
        if cell["gamma_applicable"]:
            provenance["gamma_mode"] = cell["gamma_mode"]
        provenance["schedule"] = cell["schedule"]
        provenance["report_hash"] = generated["report_hash"]
        provenance["calibration"] = {"sigma_normal": params["sigma_normal"], "mu_d": params["mu_d"], "theta": params["theta"], "seed": params["calibration_seed"], "rounds": params["sigma_normal_rounds"]}
        provenance["git_commit_at_run"] = git["commit"]
        provenance["git_dirty_at_run"] = git["dirty"]
        record = records.build_record(cell, params, seed, generated, log, records.to_plain(provenance))
        write_atomic(path, record)
        if seed - first < traced_seeds(cell, options["trace_seeds"]):
            trace = {"provenance": records.to_plain(provenance), "reports": generated["reports"], "malicious": generated["malicious"], "log": records.full_trace(log)}
            write_atomic(trace_path(run_root, cell, seed), records.to_plain(trace))
        counts["written"] = counts["written"] + 1
    counts["seconds"] = time.time() - start
    append_timing(run_root, cell, counts)
    return counts


def append_timing(run_root, cell, counts):
    path = os.path.join(run_root, "logs", "timing.csv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new_file = not os.path.exists(path)
    with open(path, "a") as handle:
        if new_file:
            handle.write("utc,experiment,cell_id,written,skipped,seconds,seconds_per_written_run\n")
        per_run = ""
        if counts["written"] > 0:
            per_run = str(round(counts["seconds"] / counts["written"], 5))
        handle.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "," + cell["experiment"] + "," + cell["cell_id"] + "," + str(counts["written"]) + "," + str(counts["skipped"]) + "," + str(round(counts["seconds"], 4)) + "," + per_run + "\n")


def write_run_manifest(run_root, cells, source_hash):
    manifest = {}
    manifest["registry_version"] = registry.REGISTRY_VERSION
    manifest["source_hash"] = source_hash
    manifest["source_files"] = SOURCE_FILES
    manifest["pdf_sha256"] = PDF_SHA256
    manifest["code_version"] = CODE_VERSION
    manifest["git"] = git_state()
    manifest["environment"] = {"python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform()}
    manifest["cells"] = []
    for cell in cells:
        manifest["cells"].append(cell["cell_id"])
    path = os.path.join(run_root, "manifests", "run_manifest_" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "_" + str(os.getpid()) + ".json")
    write_atomic(path, manifest)
    return path


def select_cells(experiment, labels_filter, limit):
    if experiment == "SMOKE":
        cells = registry.smoke_cells()
    else:
        cells = []
        for cell in registry.all_cells():
            if experiment == "ALL" or cell["experiment"] == experiment:
                cells.append(cell)
    if labels_filter is not None:
        kept = []
        for cell in cells:
            if labels_filter in cell["labels"]:
                kept.append(cell)
        cells = kept
    if limit is not None:
        cells = cells[:limit]
    return cells


def main(arguments):
    parser = argparse.ArgumentParser(description="Run registered journal-reproduction cells (results/published only)")
    parser.add_argument("--experiment", required=True, help="E1, A29, E2, E3, E4, E5, E6, ALL or SMOKE")
    parser.add_argument("--run-id", required=True, help="directory name under results/published")
    parser.add_argument("--label", default=None, help="only cells carrying this label")
    parser.add_argument("--limit-cells", type=int, default=None)
    parser.add_argument("--trace-seeds", type=int, default=registry.TRACE_SEEDS, help="full per-round traces for this many seeds of primary, audit and smoke cells")
    parser.add_argument("--plan", action="store_true", help="print the cells and run counts without running")
    parsed = parser.parse_args(arguments)
    cells = select_cells(parsed.experiment, parsed.label, parsed.limit_cells)
    run_root = os.path.join(RESULTS_ROOT, parsed.run_id)
    total_runs = 0
    for cell in cells:
        total_runs = total_runs + cell["trials"]
    print("cells:", len(cells), "| runs:", total_runs, "| run directory:", run_root)
    if parsed.plan:
        for cell in cells:
            print(" ", cell["cell_id"], cell["labels"], cell["method"], cell["profile"], cell["overrides"], cell["schedule"], "trials", cell["trials"])
        return 0
    approved = approvals()
    for cell in cells:
        require_approval(cell, approved)
    source_hash = source_content_hash()
    print("source hash:", source_hash)
    write_run_manifest(run_root, cells, source_hash)
    options = {"source_hash": source_hash, "trace_seeds": parsed.trace_seeds}
    for cell in cells:
        counts = run_cell(cell, run_root, options)
        print(" ", cell["cell_id"], "written", counts["written"], "skipped", counts["skipped"], "seconds", round(counts["seconds"], 2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
