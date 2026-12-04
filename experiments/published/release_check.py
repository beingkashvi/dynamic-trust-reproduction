import argparse
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from experiments.published import runner, validate_results

STAGE_STORAGE_MB = {"phase3": 190, "phase4": 100, "phase5": 80}
SAFETY_FACTOR = 2


def entry(name, passed, detail):
    return {"check": name, "passed": passed, "detail": detail}


def release_checks(stage, approved, git, baseline, current, free_mb):
    checks = []
    checks.append(entry("stage is registered", stage in STAGE_STORAGE_MB, stage))
    try:
        stages = runner.approved_stage_list(approved)
        checks.append(entry("APPROVALS.json is valid", True, "approved_stages = " + str(stages)))
        checks.append(entry("stage is approved", stage in stages, stage))
    except PermissionError as error:
        checks.append(entry("APPROVALS.json is valid", False, str(error)))
        checks.append(entry("stage is approved", False, stage))
    checks.append(entry("work is committed (clean tree)", git["commit"] is not None and git["dirty"] is False, "commit " + str(git["commit"]) + ", dirty " + str(git["dirty"])))
    for field in ["raw_source_hash", "analysis_hash", "registry_sha256", "registry_yaml_sha256"]:
        checks.append(entry(field + " equals the frozen baseline", baseline[field] == current[field], current[field]))
    checks.append(entry("registry code expands to the frozen JSON", current["registry_matches"], str(current["registry_matches"])))
    pdf = current.get("pdf")
    if not isinstance(pdf, dict):
        pdf = {"verified": False, "detail": "published PDF was not checked"}
    checks.append(entry("published PDF bytes match the pinned hash", pdf["verified"] is True, pdf["detail"]))
    needed = STAGE_STORAGE_MB.get(stage, 0) * SAFETY_FACTOR
    checks.append(entry("free disk at least twice the storage estimate", free_mb >= needed, str(int(free_mb)) + " MB free, " + str(needed) + " MB needed"))
    return checks


def current_state():
    current = {}
    current["raw_source_hash"] = runner.source_content_hash()
    current["analysis_hash"] = validate_results.analysis_content_hash(ROOT)
    current["registry_sha256"] = validate_results.sha256_file(validate_results.REGISTRY_JSON)
    current["registry_yaml_sha256"] = validate_results.sha256_file(validate_results.REGISTRY_YAML)
    current["registry_matches"] = validate_results.registry_matches_frozen_json()
    current["pdf"] = validate_results.verify_reference_pdf()
    return current


def main(arguments):
    parser = argparse.ArgumentParser(description="Pre-execution gate for a stage of the journal reproduction; runs nothing")
    parser.add_argument("--stage", required=True)
    parsed = parser.parse_args(arguments)
    free_mb = shutil.disk_usage(ROOT).free / (1024.0 * 1024.0)
    checks = release_checks(parsed.stage, runner.approvals(), runner.git_state(), validate_results.load_baseline(), current_state(), free_mb)
    failed = 0
    for check in checks:
        if check["passed"]:
            print("PASS", check["check"], "|", check["detail"])
        else:
            failed = failed + 1
            print("FAIL", check["check"], "|", check["detail"])
    if failed > 0:
        print("NOT READY:", failed, "check(s) failed; do not run this stage")
        return 1
    print("READY: every release check passed for", parsed.stage)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
