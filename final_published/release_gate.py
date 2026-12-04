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

GATE_PATH = os.path.join(ROOT, "reports", "published", "FINAL_STAGE_GATE.json")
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


def is_ancestor(commit):
    result = subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], cwd=ROOT, capture_output=True)
    return result.returncode == 0


def bytes_at_commit(commit, path):
    result = subprocess.run(["git", "show", commit + ":" + path], cwd=ROOT, capture_output=True)
    if result.returncode != 0:
        return None
    return result.stdout


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        block = handle.read(1048576)
        while block != b"":
            digest.update(block)
            block = handle.read(1048576)
    return digest.hexdigest()


def closure_state(record):
    state = {}
    commit = record["phase6_closing_commit"]
    state["closing_commit"] = commit
    state["closing_is_ancestor"] = is_ancestor(commit)
    missing = []
    for path in record["phase6_closing_files"]:
        if bytes_at_commit(commit, path) is None:
            missing.append(path)
    state["missing_files"] = missing
    approval = bytes_at_commit(commit, record["phase6_approval"])
    state["approval_matches"] = approval is not None and sha256_bytes(approval) == record["phase6_approval_sha256"]
    state["approval_passes"] = approval is not None and b"**Decision:** **PASS" in approval
    matrix_path = os.path.join(ROOT, record["phase6_matrix"])
    state["matrix_matches"] = os.path.exists(matrix_path) and sha256_file(matrix_path) == record["phase6_matrix_sha256"]
    scope = bytes_at_commit("HEAD", record["phase7_scope_record"])
    state["phase7_recorded"] = scope is not None and record["phase7_scope_marker"].encode() in scope
    archives = []
    for archive in record["archives"]:
        found = None
        if os.path.exists(archive["path"]):
            found = sha256_file(archive["path"])
        archives.append({"phase": archive["phase"], "matches": found == archive["sha256"], "sha256": found})
    state["archives"] = archives
    return state


def gate_checks(stage, approved, git, baseline, current, record, closure):
    checks = []
    version = None
    final_stages = []
    if isinstance(record, dict):
        version = record.get("gate_version")
        if isinstance(record.get("final_stages"), list):
            final_stages = record["final_stages"]
    checks.append(entry("gate record has the expected version", version == GATE_VERSION, str(version)))
    checks.append(entry("stage is a registered final stage", stage in final_stages, stage))
    stages = stored_stages(approved)
    checks.append(entry("APPROVALS.json approves exactly this stage", stages == [stage], str(stages)))
    refusals = simulation_refusals(approved)
    checks.append(entry("every registered simulation stays refused by the runner", refusals["allowed"] == [] and refusals["refused"] > 0, str(refusals["refused"]) + " refused, allowed " + str(refusals["allowed"])))
    failed = simulation_gate_refuses(stage, approved, git, baseline, current)
    checks.append(entry("simulation release check refuses this stage", "stage is registered" in failed and "APPROVALS.json is valid" in failed, str(failed)))
    checks.append(entry("work is committed (clean tree)", git["commit"] is not None and git["dirty"] is False, "commit " + str(git["commit"]) + ", dirty " + str(git["dirty"])))
    checks.append(entry("Phase 6 closing commit is in history", closure["closing_is_ancestor"] is True, str(closure["closing_commit"])))
    checks.append(entry("Phase 6 closing files exist at the closing commit", closure["missing_files"] == [], "missing " + str(closure["missing_files"])))
    checks.append(entry("Phase 6 final approval is the recorded PASS document", closure["approval_matches"] is True and closure["approval_passes"] is True, "hash " + str(closure["approval_matches"]) + ", PASS " + str(closure["approval_passes"])))
    checks.append(entry("theorem verdict matrix is the closed version", closure["matrix_matches"] is True, str(closure["matrix_matches"])))
    checks.append(entry("Phase 7 is recorded as OUT OF SCOPE at HEAD", closure["phase7_recorded"] is True, str(closure["phase7_recorded"])))
    for archive in closure["archives"]:
        checks.append(entry(archive["phase"] + " raw archive matches its recorded hash", archive["matches"] is True, str(archive["sha256"])))
    for field in ["raw_source_hash", "analysis_hash", "registry_sha256", "registry_yaml_sha256"]:
        checks.append(entry(field + " equals the frozen baseline", baseline[field] == current[field], current[field]))
    checks.append(entry("registry code expands to the frozen JSON", current["registry_matches"] is True, str(current["registry_matches"])))
    pdf = current.get("pdf")
    if not isinstance(pdf, dict):
        pdf = {"verified": False, "detail": "published PDF was not checked"}
    checks.append(entry("published PDF bytes match the pinned hash", pdf["verified"] is True, pdf["detail"]))
    return checks


def require_final_stage(stage):
    approved = runner.approvals()
    stages = stored_stages(approved)
    if stages != [stage]:
        raise PermissionError("final stage " + stage + " is not the only approved stage in reports/published/APPROVALS.json; refusing to run")
    record = load_gate_record()
    if record.get("gate_version") != GATE_VERSION or stage not in record.get("final_stages", []):
        raise PermissionError("final stage " + stage + " is not registered in reports/published/FINAL_STAGE_GATE.json; refusing to run")


def main(arguments):
    parser = argparse.ArgumentParser(description="Pre-work gate for the final reproduction-package stage; runs nothing and authorizes no simulation")
    parser.add_argument("--stage", required=True)
    parsed = parser.parse_args(arguments)
    record = load_gate_record()
    checks = gate_checks(parsed.stage, runner.approvals(), runner.git_state(), validate_results.load_baseline(), release_check.current_state(), record, closure_state(record))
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
    print("READY: every final-stage check passed for", parsed.stage)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
