import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MANIFEST = os.path.join(ROOT, "reports", "legacy", "LEGACY_MANIFEST.json")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1 << 20)
            if len(block) == 0:
                break
            digest.update(block)
    return digest.hexdigest()


def test_legacy_artifacts_are_unchanged():
    with open(MANIFEST) as handle:
        manifest = json.load(handle)
    assert manifest["file_count"] == len(manifest["files"])
    assert manifest["file_count"] >= 700
    missing = []
    changed = []
    for path in sorted(manifest["files"]):
        full = os.path.join(ROOT, path)
        if not os.path.exists(full):
            missing.append(path)
        elif sha256_file(full) != manifest["files"][path]:
            changed.append(path)
    assert missing == []
    assert changed == []


def test_legacy_reports_are_listed():
    with open(MANIFEST) as handle:
        manifest = json.load(handle)
    for name in ["README.md", "narrative.md", "PHASE2_REPORT.md", "PHASE6_REPORT.md", "BASELINE_SUMMARY.md", "THEORY_VALIDATION.md"]:
        assert name in manifest["files"]
    assert os.path.join("baseline", "FROZEN.json") in manifest["files"]
    assert os.path.join("baseline", "FROZEN_V2.json") in manifest["files"]
