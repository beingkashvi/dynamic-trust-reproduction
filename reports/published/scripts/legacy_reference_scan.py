import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CANDIDATES = ["README.md", "narrative.md", "PHASE1.md", "PHASE1_REPORT.md", "PHASE2.md", "PHASE2_REPORT.md", "PHASE3.md", "PHASE3_REPORT.md", "PHASE4.md", "PHASE4_REPORT.md", "PHASE5.md", "PHASE6_REPORT.md", "BASELINE_SUMMARY.md", "PAPER_IMPLEMENTATION_REPORT.md", "PAPER_COVERAGE.md", "PAPER_VS_OURS_METHODS.md", "THEORY_VALIDATION.md", "REPRODUCIBILITY.md", "DTD_FULL_IMPLEMENTATION_CHECKLIST.md"]
SKIP_DIRS = [".git", ".venv", ".pytest_cache", "__pycache__", "reports"]
SUFFIXES = [".py", ".md", ".yml", ".json", ".csv", ".txt", ".ini"]
LINK = re.compile(r"\]\(([^)#]+)")


def scanned_files():
    found = []
    for entry in os.walk(ROOT):
        relative_dir = os.path.relpath(entry[0], ROOT)
        skip = False
        for part in relative_dir.split(os.sep):
            if part in SKIP_DIRS:
                skip = True
        if skip:
            continue
        for name in entry[2]:
            keep = name == "Makefile"
            for suffix in SUFFIXES:
                if name.endswith(suffix):
                    keep = True
            if keep:
                found.append(os.path.normpath(os.path.join(relative_dir, name)))
    found.sort()
    return found


def main():
    files = scanned_files()
    texts = {}
    for path in files:
        with open(os.path.join(ROOT, path), encoding="utf-8", errors="ignore") as handle:
            texts[path] = handle.read()
    movable = []
    for target in CANDIDATES:
        code_refs = []
        doc_refs = []
        for path in files:
            if path == target:
                continue
            if target in texts[path]:
                if path.endswith(".md"):
                    doc_refs.append(path)
                else:
                    code_refs.append(path)
        relative_links = []
        for found in LINK.findall(texts[target]):
            if not found.startswith("http") and not found.startswith("mailto"):
                relative_links.append(found)
        print(target)
        print("   referenced by code, data or config:", code_refs)
        print("   referenced by documents:", doc_refs)
        print("   relative links inside the file:", len(relative_links))
        if len(code_refs) == 0 and len(doc_refs) == 0 and len(relative_links) == 0 and target != "README.md":
            movable.append(target)
    print("files that could move without breaking any reference:", movable)


if __name__ == "__main__":
    sys.exit(main())
