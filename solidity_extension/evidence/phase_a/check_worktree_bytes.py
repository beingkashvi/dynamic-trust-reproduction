import csv
import hashlib
import os
import sys

root = sys.argv[1]
manifest = sys.argv[2]
same = 0
different = []
for row in csv.DictReader(open(manifest, newline="")):
    path = os.path.join(root, row["path"])
    if row["mode"] == "120000":
        data = os.readlink(path).encode()
    else:
        with open(path, "rb") as handle:
            data = handle.read()
    if hashlib.sha256(data).hexdigest() == row["sha256"]:
        same = same + 1
    else:
        different.append(row["path"])
print("working files equal to manifest", same, "different", len(different))
for path in different:
    print("DIFFERENT", path)
if different:
    sys.exit(1)
