import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SUMMARIZE = "experiments/published/summarize.py"
VALIDATE = "experiments/published/validate_results.py"
RELEASE = "experiments/published/release_check.py"

REVERTS = []
REVERTS.append({"name": "R2b-1: build_context no longer refuses an unverified PDF", "file": VALIDATE, "old": "    if not pdf[\"verified\"]:\n        raise ResultIntegrityError([pdf[\"detail\"]])\n    baseline = load_baseline()", "new": "    baseline = load_baseline()"})
REVERTS.append({"name": "R2b-1: write_official guard removed", "file": SUMMARIZE, "old": "    if context.get(\"pdf_file_verified\") is not True:\n        raise ResultIntegrityError([\"official summaries need the published PDF verified against its pinned hash\"])\n", "new": ""})
REVERTS.append({"name": "R2b-1: release check ignores the PDF", "file": RELEASE, "old": "pdf[\"verified\"] is True, pdf[\"detail\"]", "new": "True, pdf[\"detail\"]"})
REVERTS.append({"name": "R2b-2: rerun trusts the existing manifest without verifying", "file": SUMMARIZE, "old": "        existing = verify_official(target, settings[\"cells\"], context, run_root)\n", "new": "        with open(os.path.join(target, \"summary_manifest.json\")) as handle:\n            existing = json.load(handle)\n"})
REVERTS.append({"name": "R2b-2: unexpected files accepted", "file": SUMMARIZE, "old": "        if name != \"summary_manifest.json\" and name != \".DS_Store\" and name not in manifest[\"tables\"]:\n", "new": "        if False:\n"})
REVERTS.append({"name": "R2b-2: failed validation outcome accepted", "file": SUMMARIZE, "old": "    if manifest[\"validation\"].get(\"outcome\") != \"PASS\" or manifest[\"pdf_file_verified\"] is not True:\n", "new": "    if False:\n"})
REVERTS.append({"name": "R2b-3: pairs re-read storage after validation", "file": SUMMARIZE, "old": "        records_a = validated_views[pair[\"aewma\"][\"cell_id\"]]\n        records_b = validated_views[pair[\"static\"][\"cell_id\"]]\n", "new": "        records_a = load_cell_records(run_root, pair[\"aewma\"])[\"records\"]\n        records_b = load_cell_records(run_root, pair[\"static\"])[\"records\"]\n"})


def copy_repo(target):
    for name in ["dtd", "experiments", "tests"]:
        shutil.copytree(os.path.join(ROOT, name), os.path.join(target, name), ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(os.path.join(ROOT, "reports", "published"), os.path.join(target, "reports", "published"), ignore=shutil.ignore_patterns("logs", "__pycache__"))
    shutil.copy(os.path.join(ROOT, "dynamic_trust_final_paper.pdf"), target)


def run_tests(target):
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/published/test_journal_r2b_release_integrity.py"]
    result = subprocess.run(command, cwd=target, capture_output=True, text=True)
    failed = []
    for line in result.stdout.split("\n"):
        if line.startswith("FAILED") or line.startswith("ERROR"):
            failed.append(line)
    summary = result.stdout.strip().split("\n")[-1]
    return {"failed": failed, "summary": summary}


def main():
    missed = 0
    work = tempfile.mkdtemp()
    target = os.path.join(work, "repo")
    copy_repo(target)
    control = run_tests(target)
    print("unmodified fixes:", control["summary"])
    if len(control["failed"]) > 0:
        missed = missed + 1
    for revert in REVERTS:
        path = os.path.join(target, revert["file"])
        with open(path) as handle:
            original = handle.read()
        if original.count(revert["old"]) != 1:
            print("NOT APPLIED", revert["name"])
            missed = missed + 1
            continue
        with open(path, "w") as handle:
            handle.write(original.replace(revert["old"], revert["new"]))
        outcome = run_tests(target)
        with open(path, "w") as handle:
            handle.write(original)
        print("")
        print(revert["name"])
        print("  ", outcome["summary"])
        for line in outcome["failed"]:
            print("  ", line[:150])
        if len(outcome["failed"]) == 0:
            print("   NOT CAUGHT")
            missed = missed + 1
    shutil.rmtree(work)
    print("")
    print("reverts tried:", len(REVERTS), "| problems:", missed)
    return missed


if __name__ == "__main__":
    sys.exit(main())
