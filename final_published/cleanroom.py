import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from final_published import release_gate

PDF = "dynamic_trust_final_paper.pdf"
PDF_SHA256 = "7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de"
PROBE = """import json
import os
import sys
sys.path.insert(0, os.getcwd())
from experiments.published import release_check, validate_results
current = release_check.current_state()
baseline = validate_results.load_baseline()
equal = {}
for key in ["raw_source_hash", "analysis_hash", "registry_sha256", "registry_yaml_sha256"]:
    equal[key] = current[key] == baseline[key]
print(json.dumps({"raw_source_hash": current["raw_source_hash"], "analysis_hash": current["analysis_hash"], "equal_to_baseline": equal, "registry_matches": current["registry_matches"], "pdf": current["pdf"]["verified"]}))
"""
EXPERIMENTS = [["journal_R2", "E1"], ["journal_R2", "E2"], ["journal_R2", "A29"], ["journal_R2_phase4", "E3"], ["journal_R2_phase4", "E4"], ["journal_R2_phase5", "E5"], ["journal_R2_phase5", "E6"]]


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        block = handle.read(1048576)
        while block != b"":
            digest.update(block)
            block = handle.read(1048576)
    return digest.hexdigest()


def tree_hashes(folder):
    hashes = {}
    for directory, names, files in os.walk(folder):
        names.sort()
        for name in sorted(files):
            if name == ".DS_Store":
                continue
            path = os.path.join(directory, name)
            hashes[os.path.relpath(path, folder)] = sha256_file(path)
    return hashes


def main(arguments):
    release_gate.require_final_stage("phase8")
    target = arguments[0]
    commit = arguments[1]
    if os.path.exists(target):
        raise SystemExit("clean-room folder already exists: " + target)
    os.makedirs(target)
    code = os.path.join(target, "code")
    os.makedirs(code)
    lines = []
    archive = subprocess.run(["git", "archive", "--format=tar", commit], cwd=ROOT, capture_output=True, check=True).stdout
    with open(os.path.join(target, "code.tar"), "wb") as handle:
        handle.write(archive)
    with tarfile.open(os.path.join(target, "code.tar")) as handle:
        handle.extractall(code, filter="data")
    lines.append("clean-room code: git archive of " + commit + " (tracked files only), extracted to " + code)
    shutil.copyfile(os.path.join(ROOT, PDF), os.path.join(code, PDF))
    found = sha256_file(os.path.join(code, PDF))
    lines.append("published PDF copied in (untracked by git): sha256 " + found + " matches pinned " + str(found == PDF_SHA256))
    record = release_gate.load_gate_record()
    results = os.path.join(code, "results", "published")
    os.makedirs(results, exist_ok=True)
    for name in ["journal_R2", "journal_R2_phase4", "journal_R2_phase5"]:
        if os.path.exists(os.path.join(results, name)):
            raise SystemExit("tracked files already occupy " + name)
    all_equal = True
    for item in record["archives"]:
        found = sha256_file(item["path"])
        lines.append(item["phase"] + " archive " + item["path"] + " sha256 " + found + " matches recorded " + str(found == item["sha256"]))
        with tarfile.open(item["path"]) as handle:
            handle.extractall(results, filter="data")
    for name in ["journal_R2", "journal_R2_phase4", "journal_R2_phase5"]:
        extracted = tree_hashes(os.path.join(results, name))
        working = tree_hashes(os.path.join(ROOT, "results", "published", name))
        missing = 0
        extra = 0
        different = 0
        for path in working:
            if path not in extracted:
                missing = missing + 1
            elif extracted[path] != working[path]:
                different = different + 1
        for path in extracted:
            if path not in working:
                extra = extra + 1
        equal = missing == 0 and extra == 0 and different == 0
        all_equal = all_equal and equal
        lines.append(name + ": archive files " + str(len(extracted)) + ", working-folder files " + str(len(working)) + ", missing from archive " + str(missing) + ", only in archive " + str(extra) + ", byte-different " + str(different) + " -> identical " + str(equal))
    statuses = []
    for item in EXPERIMENTS:
        folder = os.path.join(results, item[0], "official", item[1], "analysis_A1__ba3f93a4a343")
        before = tree_hashes(folder)
        command = [sys.executable, "-m", "experiments.published.summarize", "--experiment", item[1], "--run-id", item[0], "--verify", folder, "--replay-seeds-per-cell", "1"]
        completed = subprocess.run(command, cwd=code, capture_output=True, text=True)
        after = tree_hashes(folder)
        output = (completed.stdout + completed.stderr).strip().replace("\n", " | ")
        statuses.append(completed.returncode)
        lines.append("verify " + item[0] + "/" + item[1] + ": exit " + str(completed.returncode) + "; official files unchanged by verify " + str(before == after) + "; output: " + output)
    probe_path = os.path.join(target, "probe.py")
    with open(probe_path, "w") as handle:
        handle.write(PROBE)
    probe = subprocess.run([sys.executable, probe_path], cwd=code, capture_output=True, text=True)
    lines.append("frozen hashes computed inside the clean-room code: " + probe.stdout.strip() + probe.stderr.strip())
    passed = all_equal
    for status in statuses:
        passed = passed and status == 0
    lines.append("CLEAN-ROOM RESULT: " + str(passed))
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
