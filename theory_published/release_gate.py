import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from experiments.published import registry, release_check, runner, validate_results

GATE_PATH = os.path.join(ROOT, "reports", "published", "THEORY_STAGE_GATE.json")
GATE_VERSION = 1


def entry(name, passed, detail):
    return {"check": name, "passed": passed, "detail": detail}


def load_gate_record():
    with open(GATE_PATH) as handle:
        return json.load(handle)


def stored_stages(approved):
    if not isinstance(approved, dict):
        return None
    stages = approved.get("approved_stages")
    if not isinstance(stages, list):
        return None
    return stages


def simulation_refusals(approved):
    refused = 0
    allowed = []
    names = sorted(registry.STAGES.keys())
    for experiment in names:
        if registry.STAGES[experiment] == "smoke":
            continue
        cell = runner.select_cells(experiment, None, 1)[0]
        try:
            runner.require_approval(cell, approved)
            allowed.append(experiment)
        except PermissionError:
            refused = refused + 1
    return {"refused": refused, "allowed": allowed}


def simulation_gate_refuses(stage, approved, git, baseline, current):
    checks = release_check.release_checks(stage, approved, git, baseline, current, 1000000.0)
    failed = []
    for check in checks:
        if not check["passed"]:
            failed.append(check["check"])
    return failed


def gate_checks(stage, approved, git, baseline, current, record, phase5):
    checks = []
    version = None
    theory_stages = []
    if isinstance(record, dict):
        version = record.get("gate_version")
        if isinstance(record.get("theory_stages"), list):
            theory_stages = record["theory_stages"]
    checks.append(entry("gate record has the expected version", version == GATE_VERSION, str(version)))
    checks.append(entry("stage is a registered theory stage", stage in theory_stages, stage))
    stages = stored_stages(approved)
    checks.append(entry("APPROVALS.json approves exactly this stage", stages == [stage], str(stages)))
    refusals = simulation_refusals(approved)
    checks.append(entry("every registered simulation stays refused by the runner", refusals["allowed"] == [] and refusals["refused"] > 0, str(refusals["refused"]) + " refused, allowed " + str(refusals["allowed"])))
    failed = simulation_gate_refuses(stage, approved, git, baseline, current)
    checks.append(entry("simulation release check refuses this stage", "stage is registered" in failed and "APPROVALS.json is valid" in failed, str(failed)))
    checks.append(entry("work is committed (clean tree)", git["commit"] is not None and git["dirty"] is False, "commit " + str(git["commit"]) + ", dirty " + str(git["dirty"])))
    checks.append(entry("Phase 5 closing commit is in history", phase5["closing_is_ancestor"] is True, str(phase5["closing_commit"])))
    checks.append(entry("Phase 5 execution commit is in history", phase5["execution_is_ancestor"] is True, str(phase5["execution_commit"])))
    checks.append(entry("Phase 5 closing files exist at the closing commit", phase5["missing_files"] == [], "missing " + str(phase5["missing_files"])))
    checks.append(entry("Phase 5 report at the closing commit is the reviewed version", phase5["report_matches"] is True, str(phase5["report_sha256"])))
    checks.append(entry("Phase 5 archive matches its recorded hash", phase5["archive_matches"] is True, str(phase5["archive_sha256"])))
    for field in ["raw_source_hash", "analysis_hash", "registry_sha256", "registry_yaml_sha256"]:
        checks.append(entry(field + " equals the frozen baseline", baseline[field] == current[field], current[field]))
    checks.append(entry("registry code expands to the frozen JSON", current["registry_matches"] is True, str(current["registry_matches"])))
    pdf = current.get("pdf")
    if not isinstance(pdf, dict):
        pdf = {"verified": False, "detail": "published PDF was not checked"}
    checks.append(entry("published PDF bytes match the pinned hash", pdf["verified"] is True, pdf["detail"]))
    return checks


def is_ancestor(commit):
    result = subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], cwd=ROOT, capture_output=True)
    return result.returncode == 0


def sha256_at_commit(commit, path):
    result = subprocess.run(["git", "show", commit + ":" + path], cwd=ROOT, capture_output=True)
    if result.returncode != 0:
        return None
    return hashlib.sha256(result.stdout).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        block = handle.read(1048576)
        while block != b"":
            digest.update(block)
            block = handle.read(1048576)
    return digest.hexdigest()


def phase5_state(record):
    state = {}
    state["closing_commit"] = record["phase5_closing_commit"]
    state["execution_commit"] = record["phase5_execution_commit"]
    state["closing_is_ancestor"] = is_ancestor(record["phase5_closing_commit"])
    state["execution_is_ancestor"] = is_ancestor(record["phase5_execution_commit"])
    missing = []
    for path in record["phase5_closing_files"]:
        if sha256_at_commit(record["phase5_closing_commit"], path) is None:
            missing.append(path)
    state["missing_files"] = missing
    state["report_sha256"] = sha256_at_commit(record["phase5_closing_commit"], record["phase5_report"])
    state["report_matches"] = state["report_sha256"] == record["phase5_report_sha256"]
    state["archive_sha256"] = None
    if os.path.exists(record["phase5_archive"]):
        state["archive_sha256"] = sha256_file(record["phase5_archive"])
    state["archive_matches"] = state["archive_sha256"] == record["phase5_archive_sha256"]
    return state


def require_theory_stage(stage):
    approved = runner.approvals()
    stages = stored_stages(approved)
    if stages != [stage]:
        raise PermissionError("theory stage " + stage + " is not the only approved stage in reports/published/APPROVALS.json; refusing to run")
    record = load_gate_record()
    if record.get("gate_version") != GATE_VERSION or stage not in record.get("theory_stages", []):
        raise PermissionError("theory stage " + stage + " is not registered in reports/published/THEORY_STAGE_GATE.json; refusing to run")


def main(arguments):
    parser = argparse.ArgumentParser(description="Pre-work gate for an analytical stage of the journal reproduction; runs nothing and authorizes no simulation")
    parser.add_argument("--stage", required=True)
    parsed = parser.parse_args(arguments)
    record = load_gate_record()
    checks = gate_checks(parsed.stage, runner.approvals(), runner.git_state(), validate_results.load_baseline(), release_check.current_state(), record, phase5_state(record))
    failed = 0
    for check in checks:
        if check["passed"]:
            print("PASS", check["check"], "|", check["detail"])
        else:
            failed = failed + 1
            print("FAIL", check["check"], "|", check["detail"])
    if failed > 0:
        print("NOT READY:", failed, "check(s) failed; do not begin this stage")
        return 1
    print("READY: every theory-stage check passed for", parsed.stage)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
