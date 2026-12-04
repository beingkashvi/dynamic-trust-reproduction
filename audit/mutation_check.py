import csv
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(ROOT, "results", "audit", "mutation_check.csv")
COPY_FOLDERS = ["dtd", "experiments", "theory", "tests", "iot", "baseline", "benchmark"]
FAST_TESTS = [
    "tests/test_core.py", "tests/test_mis.py", "tests/test_graph_spec.py", "tests/test_trust_spec.py",
    "tests/test_algorithm_round.py", "tests/test_metrics_contract.py", "tests/test_simulation.py",
    "tests/test_theorem2_counterexample.py", "tests/test_regression.py",
]

MUTATIONS = [
    ["population sigma replaced by sample sigma", "dtd/core.py", "return float(np.std(values))", "return float(np.std(values, ddof=1))"],
    ["alpha ignores sigma", "dtd/core.py", "return alpha_base / (1.0 + beta * sigma)", "return alpha_base / (1.0 + beta)"],
    ["AEWMA weights swapped", "dtd/core.py", "new_weights = (1.0 - alpha) * weights + alpha * differences", "new_weights = alpha * weights + (1.0 - alpha) * differences"],
    ["conflict uses > instead of >=", "dtd/core.py", "conflict = weights >= theta", "conflict = weights > theta"],
    ["literal Eq. 1 divides by |C| - 1", "dtd/core.py", "    return totals / m\n", "    return totals / max(m - 1, 1)\n"],
    ["flag on S <= tau", "dtd/simulation.py", "            if scores[node] < tau:", "            if scores[node] <= tau:"],
    ["exact MIS prunes too hard", "dtd/mis.py", "    if chosen_size + clique_cover_bound(candidates, state[\"masks\"]) <= state[\"best\"]:", "    if chosen_size + clique_cover_bound(candidates, state[\"masks\"]) <= state[\"best\"] + 1:"],
    ["detection delay off by one", "dtd/metrics.py", "            record[\"delay\"] = t - start + 1", "            record[\"delay\"] = t - start"],
    ["node-round FPR ignores absence", "dtd/metrics.py", "        for t in range(start, end + 1):\n            if present[t, node]:\n                eligible = eligible + 1\n                if flagged[t, node]:\n                    count = count + 1", "        for t in range(start, end + 1):\n            eligible = eligible + 1\n            if flagged[t, node]:\n                count = count + 1"],
    ["penalty ignores lambda", "dtd/core.py", "return stake * (1.0 - math.exp(-lambda_penalty * avg_weight))", "return stake * (1.0 - math.exp(-avg_weight))"],
    ["consensus uses mean instead of median", "dtd/core.py", "return float(np.median(selected))", "return float(np.mean(selected))"],
]


def make_copy(target):
    for name in COPY_FOLDERS:
        shutil.copytree(os.path.join(ROOT, name), os.path.join(target, name), ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(os.path.join(ROOT, "pytest.ini"), os.path.join(target, "pytest.ini"))
    os.makedirs(os.path.join(target, "data"), exist_ok=True)
    shutil.copytree(os.path.join(ROOT, "data", "prepared"), os.path.join(target, "data", "prepared"))
    if os.path.exists(os.path.join(ROOT, "results", "phase1_whitewashing.png")):
        os.makedirs(os.path.join(target, "results"), exist_ok=True)


def run_tests(folder):
    command = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"]
    for name in FAST_TESTS:
        if os.path.exists(os.path.join(folder, name)):
            command.append(name)
    completed = subprocess.run(command, cwd=folder, capture_output=True, text=True)
    lines = completed.stdout.strip().splitlines()
    last = ""
    if len(lines) > 0:
        last = lines[-1]
    return {"code": completed.returncode, "last": last}


def main():
    rows = []
    with tempfile.TemporaryDirectory() as scratch:
        baseline_folder = os.path.join(scratch, "clean")
        make_copy(baseline_folder)
        clean = run_tests(baseline_folder)
        rows.append({"mutation": "none (clean copy)", "file": "", "caught": clean["code"] != 0, "pytest": clean["last"]})
        for mutation in MUTATIONS:
            folder = os.path.join(scratch, "m" + str(len(rows)))
            make_copy(folder)
            path = os.path.join(folder, mutation[1])
            with open(path) as handle:
                text = handle.read()
            if text.count(mutation[2]) != 1:
                rows.append({"mutation": mutation[0], "file": mutation[1], "caught": "", "pytest": "mutation text not found exactly once"})
                continue
            with open(path, "w") as handle:
                handle.write(text.replace(mutation[2], mutation[3]))
            outcome = run_tests(folder)
            rows.append({"mutation": mutation[0], "file": mutation[1], "caught": outcome["code"] != 0, "pytest": outcome["last"]})
            print(mutation[0], "caught:", outcome["code"] != 0, "|", outcome["last"])
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["mutation", "file", "caught", "pytest"])
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    print("wrote", OUT_PATH)


if __name__ == "__main__":
    main()
