import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

from experiments.published import registry, runner, summarize

work = tempfile.mkdtemp()
runner.RESULTS_ROOT = work
shutil.copytree(os.path.join(ROOT, "results", "published", "smoke_R2_clean"), os.path.join(work, "copy"))
cell = registry.smoke_cells()[0]

print("R2-1 cross-check on the F2 code")
os.remove(runner.seed_path(os.path.join(work, "copy"), cell, 90009))
code = summarize.main(["--experiment", "SMOKE", "--run-id", "copy"])
print("  missing last seed: exit code", code, "| table written:", os.path.exists(os.path.join(work, "copy", "metrics", "SMOKE_cells.csv")))
shutil.copy(runner.seed_path(os.path.join(work, "copy"), cell, 90001), runner.seed_path(os.path.join(work, "copy"), cell, 90002))
code = summarize.main(["--experiment", "SMOKE", "--run-id", "copy"])
print("  record of seed 90001 copied over seed 90002: exit code", code)
path = runner.seed_path(os.path.join(work, "copy"), cell, 90003)
record = runner.read_json(path)
record["provenance"]["key"]["source_hash"] = "0" * 64
record["provenance"]["key"]["pdf_sha256"] = "1" * 64
runner.write_atomic(path, record)
code = summarize.main(["--experiment", "SMOKE", "--run-id", "copy"])
print("  wrong source and PDF hash: exit code", code)
shutil.copy(runner.seed_path(os.path.join(work, "copy"), cell, 90004), os.path.join(os.path.dirname(path), "seed_999999.json.gz"))
code = summarize.main(["--experiment", "SMOKE", "--run-id", "copy"])
print("  extra unintended seed file: exit code", code)

print("R2-2 cross-check on the F2 code")
root = os.path.join(work, "pairs")
def tiny(state):
    spec = registry.spec_base("SMOKE", ["SMOKE - NON-HEADLINE", state], "static", "raw", "std", {"N": 8, "n_attackers": 2, "T": 30, "first_malicious_round": 20, "attacker_state": state}, {"start": 10, "end": 25, "gamma": 4}, "event", "precheck")
    spec["trials"] = 3
    spec["seed_start"] = 90000
    return registry.make_cell(spec)
dormant = tiny("dormant")
none = tiny("none")
options = {"source_hash": runner.source_content_hash(), "trace_seeds": 0}
runner.run_cell(dormant, root, options)
runner.run_cell(none, root, options)
result = summarize.paired_comparison(summarize.load_cell_records(root, dormant)["records"], summarize.load_cell_records(root, none)["records"], ["fpr", "event", "ever_pct"])
print("  dormant (6 counted) vs none (8 counted) with identical reports: accepted, pairs =", result["pairs"])

print("R2-3 cross-check on the F2 code")
print("  summarize.py in runner.SOURCE_FILES:", "experiments/published/summarize.py" in runner.SOURCE_FILES)

print("Approval gate edge cases on the F2 code")
e1 = registry.e1_cells()[0]
for approved in [{"approved_stages": []}, {"approved_stages": {"phase3": False}}, {"approved_stages": "not phase3 yet"}]:
    try:
        runner.require_approval(e1, approved)
        print("  ", json.dumps(approved), "-> ALLOWED")
    except PermissionError:
        print("  ", json.dumps(approved), "-> refused")
shutil.rmtree(work)
