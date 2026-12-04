import csv
import hashlib
import os
import sys

root = sys.argv[1]
manifest = sys.argv[2]
prefixes = sys.argv[3:]
recorded = {}
for row in csv.DictReader(open(manifest, newline="")):
    recorded[row["path"]] = row["sha256"]
checked = 0
bad = 0
for prefix in prefixes:
    matched = 0
    for path in sorted(recorded):
        if path == prefix or path.startswith(prefix + "/") or (prefix.endswith("*") and path.startswith(prefix[:-1])):
            with open(os.path.join(root, path), "rb") as handle:
                digest = hashlib.sha256(handle.read()).hexdigest()
            status = "EQUAL"
            if digest != recorded[path]:
                status = "DIFFERENT"
                bad = bad + 1
            print(status, digest, path)
            matched = matched + 1
            checked = checked + 1
    if matched == 0:
        print("MISSING", prefix)
        bad = bad + 1
print("key files checked", checked, "different or missing", bad)
if bad:
    sys.exit(1)
