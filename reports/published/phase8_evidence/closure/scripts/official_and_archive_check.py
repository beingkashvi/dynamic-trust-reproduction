import hashlib
import json
import os
import sys
import tarfile

ROOT = sys.argv[1]
FROZEN = {"raw_source_hash": "563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839", "analysis_hash": "ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254", "registry_sha256": "0dfd6adb50289575f564ce35b2a8b46ecac998144e6261735ef9a1b36da21d0c", "registry_yaml_sha256": "2b7ebe057001cc95046c63f4452bbe8229ca63378f8d12378bbc09f385aa04bc", "pdf_sha256": "7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de"}
ARCHIVES = [["phase3", "journal_R2", "/Users/kashvi/Desktop/dtd_snapshots/phase3_journal_R2_20261105/journal_R2.tar", "812064c9f5f93e552a31e4beff158d3fd74460938fbf30577e78a56d4b04fb07"], ["phase4", "journal_R2_phase4", "/Users/kashvi/Desktop/dtd_snapshots/phase4_journal_R2_phase4_20261105/journal_R2_phase4.tar", "2bb8ba18c18355058a8aa64df486dcaddd969a725a5459643c2233ffc19ed508"], ["phase5", "journal_R2_phase5", "/Users/kashvi/Desktop/dtd_snapshots/phase5_journal_R2_phase5_20261105/journal_R2_phase5.tar", "0c7e458325c225958c4f6d5fc4237172747947e92d4a4b1418a738546d54fdbe"]]
EXPERIMENTS = [["journal_R2", "E1"], ["journal_R2", "E2"], ["journal_R2", "A29"], ["journal_R2_phase4", "E3"], ["journal_R2_phase4", "E4"], ["journal_R2_phase5", "E5"], ["journal_R2_phase5", "E6"]]
ANALYSIS = "analysis_A1__ba3f93a4a343"

passed = 0
failed = 0


def check(name, ok, detail):
    global passed
    global failed
    if ok:
        passed = passed + 1
        print("PASS", name, "|", detail)
    else:
        failed = failed + 1
        print("FAIL", name, "|", detail)


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1048576)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


print("Read-only check of official tables and raw archives; standard library only; imports no project module")
for frozen_file in [["registry JSON", "reports/published/EXPERIMENT_REGISTRY.json", "registry_sha256"], ["registry YAML", "reports/published/PRE_REGISTERED_EXPERIMENTS.yaml", "registry_yaml_sha256"], ["published PDF", "dynamic_trust_final_paper.pdf", "pdf_sha256"]]:
    path = os.path.join(ROOT, frozen_file[1])
    if os.path.isfile(path):
        digest = sha_file(path)
        check(frozen_file[0] + " bytes equal the frozen hash", digest == FROZEN[frozen_file[2]], frozen_file[1] + " " + digest)
    else:
        check(frozen_file[0] + " present", False, frozen_file[1] + " not found")

archive_members = {}
for archive in ARCHIVES:
    digest = sha_file(archive[2])
    check(archive[0] + " archive equals its recorded hash", digest == archive[3], digest)
    members = {}
    with tarfile.open(archive[2]) as tar:
        for member in tar.getmembers():
            if member.isfile() and "/official/" in member.name:
                members[member.name] = sha_bytes(tar.extractfile(member).read())
    archive_members[archive[1]] = members

tables = 0
manifests = 0
for experiment in EXPERIMENTS:
    folder = os.path.join(ROOT, "results", "published", experiment[0], "official", experiment[1], ANALYSIS)
    manifest_path = os.path.join(folder, "summary_manifest.json")
    with open(manifest_path, "rb") as handle:
        manifest_bytes = handle.read()
    manifest = json.loads(manifest_bytes)
    manifests = manifests + 1
    for key in ["raw_source_hash", "analysis_hash", "registry_sha256", "registry_yaml_sha256", "pdf_sha256"]:
        check(experiment[1] + " manifest " + key + " is frozen", manifest[key] == FROZEN[key], manifest[key])
    check(experiment[1] + " manifest status", manifest["status"] == "OFFICIAL — VALIDATED COMPLETE", manifest["status"])
    suffix = experiment[0] + "/official/" + experiment[1] + "/" + ANALYSIS + "/summary_manifest.json"
    archived = None
    for name in archive_members[experiment[0]]:
        if name.endswith(suffix):
            archived = archive_members[experiment[0]][name]
    check(experiment[1] + " manifest equals the archived copy", archived == sha_bytes(manifest_bytes), str(archived))
    names = sorted(manifest["tables"].keys())
    for name in names:
        digest = sha_file(os.path.join(folder, name))
        check(experiment[1] + " " + name + " equals its manifest hash", digest == manifest["tables"][name], digest)
        table_suffix = experiment[0] + "/official/" + experiment[1] + "/" + ANALYSIS + "/" + name
        archived_table = None
        for member in archive_members[experiment[0]]:
            if member.endswith(table_suffix):
                archived_table = archive_members[experiment[0]][member]
        check(experiment[1] + " " + name + " equals the archived copy", archived_table == digest, str(archived_table))
        tables = tables + 1
    check(experiment[1] + " run folder is read-only", not os.access(os.path.join(ROOT, "results", "published", experiment[0]), os.W_OK), experiment[0])

check("official tables checked", tables == 32, tables)
check("manifests checked", manifests == 7, manifests)
print("checks passed", passed, "failed", failed)
if failed > 0:
    sys.exit(1)
