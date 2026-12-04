import csv
import hashlib
import subprocess
import sys

ROOT = sys.argv[1]
COMMIT = sys.argv[2]
PARENT = sys.argv[3]
OUT = sys.argv[4]


def git(arguments):
    return subprocess.run(["git"] + arguments, cwd=ROOT, capture_output=True, check=True).stdout


changed = {}
for line in git(["diff", "--name-status", PARENT, COMMIT]).decode().splitlines():
    parts = line.split("\t")
    changed[parts[-1]] = parts[0]

paths = git(["ls-tree", "-r", "--name-only", COMMIT]).decode().splitlines()
rows = []
for path in paths:
    data = git(["show", COMMIT + ":" + path])
    status = "unchanged"
    if path in changed:
        status = {"A": "added", "M": "modified"}.get(changed[path], changed[path])
    rows.append({"path": path, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "in_package_commit": status})

with open(OUT, "w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["path", "sha256", "bytes", "in_package_commit"])
    writer.writeheader()
    for row in rows:
        writer.writerow(row)

added = 0
modified = 0
for row in rows:
    if row["in_package_commit"] == "added":
        added = added + 1
    if row["in_package_commit"] == "modified":
        modified = modified + 1
print("commit", COMMIT, "parent", PARENT, "tracked files", len(rows), "added", added, "modified", modified, "deleted", len(changed) - added - modified)
