import hashlib
import os
import sys
import tarfile

root = sys.argv[1]
pairs = [["journal_R2", "/Users/kashvi/Desktop/dtd_snapshots/phase3_journal_R2_20261105/journal_R2.tar"], ["journal_R2_phase4", "/Users/kashvi/Desktop/dtd_snapshots/phase4_journal_R2_phase4_20261105/journal_R2_phase4.tar"], ["journal_R2_phase5", "/Users/kashvi/Desktop/dtd_snapshots/phase5_journal_R2_phase5_20261105/journal_R2_phase5.tar"]]
bad = 0
for pair in pairs:
    archived = {}
    with tarfile.open(pair[1]) as tar:
        for member in tar.getmembers():
            if member.isfile():
                archived[member.name] = hashlib.sha256(tar.extractfile(member).read()).hexdigest()
    working = {}
    base = os.path.join(root, "results", "published")
    for folder, names, files in os.walk(os.path.join(base, pair[0])):
        for name in files:
            if name == ".DS_Store":
                continue
            full = os.path.join(folder, name)
            relative = os.path.relpath(full, base)
            with open(full, "rb") as handle:
                working[relative] = hashlib.sha256(handle.read()).hexdigest()
    archived_clean = {}
    for name in archived:
        if os.path.basename(name) != ".DS_Store":
            archived_clean[name.lstrip("./")] = archived[name]
    equal = 0
    for name in working:
        if archived_clean.get(name) == working[name]:
            equal = equal + 1
    only_working = len(set(working) - set(archived_clean))
    only_archive = len(set(archived_clean) - set(working))
    differ = len(working) - equal - only_working
    print(pair[0], "working files", len(working), "archive files", len(archived_clean), "equal", equal, "differ", differ, "only in working", only_working, "only in archive", only_archive)
    if equal != len(working) or only_archive != 0:
        bad = bad + 1
sys.exit(1 if bad else 0)
