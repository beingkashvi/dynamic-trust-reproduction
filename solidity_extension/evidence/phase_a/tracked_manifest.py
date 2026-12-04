import csv
import hashlib
import subprocess
import sys

root = sys.argv[1]
commit = sys.argv[2]
out = sys.argv[3]
listing = subprocess.run(["git", "ls-tree", "-r", "-z", commit], cwd=root, capture_output=True, check=True).stdout.split(b"\0")
entries = []
for item in listing:
    if not item:
        continue
    meta, path = item.split(b"\t", 1)
    mode, kind, blob = meta.split(b" ")
    entries.append([path.decode(), mode.decode(), blob.decode()])
entries.sort()
batch = subprocess.Popen(["git", "cat-file", "--batch"], cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
rows = []
for entry in entries:
    batch.stdin.write((entry[2] + "\n").encode())
    batch.stdin.flush()
    header = batch.stdout.readline().split()
    size = int(header[2])
    data = batch.stdout.read(size)
    batch.stdout.read(1)
    rows.append([entry[0], entry[1], entry[2], hashlib.sha256(data).hexdigest(), size])
batch.stdin.close()
batch.wait()
with open(out, "w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["path", "mode", "git_blob", "sha256", "bytes"])
    for row in rows:
        writer.writerow(row)
print("commit", commit, "tracked files", len(rows), "manifest", out)
