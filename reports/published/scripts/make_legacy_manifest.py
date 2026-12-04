import hashlib
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TARGET = os.path.join(ROOT, "reports", "legacy", "LEGACY_MANIFEST.json")
BASE_COMMIT = "080b5c68d643cd7b7a02bd542fff91b628c05bc5"
DOCUMENTS = ["README.md", "narrative.md", "PHASE1.md", "PHASE1_REPORT.md", "PHASE2.md", "PHASE2_REPORT.md", "PHASE3.md", "PHASE3_REPORT.md", "PHASE4.md", "PHASE4_REPORT.md", "PHASE5.md", "PHASE6_REPORT.md", "BASELINE_SUMMARY.md", "PAPER_IMPLEMENTATION_REPORT.md", "PAPER_COVERAGE.md", "PAPER_VS_OURS_METHODS.md", "THEORY_VALIDATION.md", "REPRODUCIBILITY.md", "DTD_FULL_IMPLEMENTATION_CHECKLIST.md"]
FOLDERS = ["results", "data", "baseline"]
EXCLUDED_FOLDERS = [os.path.join("results", "published")]
SUFFIX_FILTER = {"baseline": [".json"]}


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1 << 20)
            if len(block) == 0:
                break
            digest.update(block)
    return digest.hexdigest()


def wanted(relative, folder):
    if os.path.basename(relative) == ".DS_Store":
        return False
    for excluded in EXCLUDED_FOLDERS:
        if relative.startswith(excluded + os.sep):
            return False
    if folder in SUFFIX_FILTER:
        keep = False
        for suffix in SUFFIX_FILTER[folder]:
            if relative.endswith(suffix):
                keep = True
        return keep
    return True


def legacy_paths():
    paths = []
    for name in DOCUMENTS:
        paths.append(name)
    for folder in FOLDERS:
        for entry in os.walk(os.path.join(ROOT, folder)):
            entry[1].sort()
            for name in sorted(entry[2]):
                relative = os.path.relpath(os.path.join(entry[0], name), ROOT)
                if wanted(relative, folder):
                    paths.append(relative)
    return paths


def main():
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    files = {}
    for path in legacy_paths():
        files[path] = sha256_file(os.path.join(ROOT, path))
    manifest = {}
    manifest["purpose"] = "Immutable legacy (pre-journal) artifacts. tests/published/test_journal_legacy_immutable.py fails if any listed file changes or disappears."
    manifest["base_commit"] = BASE_COMMIT
    manifest["head_when_written"] = head
    manifest["covers"] = "19 legacy reports, every file under results/ except results/published/, every file under data/, baseline/*.json"
    manifest["file_count"] = len(files)
    manifest["files"] = files
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    with open(TARGET, "w") as handle:
        json.dump(manifest, handle, indent=1, sort_keys=True)
        handle.write("\n")
    print("wrote", TARGET, "with", len(files), "files")


if __name__ == "__main__":
    main()
