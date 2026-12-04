import csv
import json
import os
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
EXTENSION = os.path.dirname(HERE)
INPUTS = os.path.join(EXTENSION, "fixtures", "inputs")
REFERENCE = os.path.join(EXTENSION, "results", "python_reference")
SOLIDITY = os.path.join(EXTENSION, "results", "solidity_outputs")
OUT = os.path.join(EXTENSION, "results", "comparison")
SCALE = 10 ** 18

TOLERANCES = json.load(open(os.path.join(EXTENSION, "fixtures", "TOLERANCES.json")))
TOL = TOLERANCES["continuous_abs_tolerance"]
BAND = TOLERANCES["boundary_indeterminate_band"]


def fixed(text):
    return Fraction(int(text), SCALE)


def real(text):
    return Fraction(float(text))


def compare_fixture(name):
    fixture = json.load(open(os.path.join(INPUTS, name + ".json")))
    python = json.load(open(os.path.join(REFERENCE, name + ".json")))
    solidity = json.load(open(os.path.join(SOLIDITY, name + ".json")))
    n = fixture["N"]
    theta = Fraction(int(fixture["contract_params"]["theta"]), SCALE)
    tau = Fraction(int(fixture["contract_params"]["tau"]), SCALE)
    worst = {}
    for key in TOL:
        worst[key] = Fraction(0)
    failures = []
    indeterminate = []
    discrete_checks = 0
    continuous_checks = 0
    if len(python["rounds"]) != len(solidity["rounds"]):
        failures.append(["all", "round count", str(len(python["rounds"])), str(len(solidity["rounds"]))])
    for t in range(min(len(python["rounds"]), len(solidity["rounds"]))):
        p = python["rounds"][t]
        s = solidity["rounds"][t]
        pairs = []
        pairs.append(["sigma", "sigma", real(p["sigma"]), fixed(s["sigma"])])
        pairs.append(["alpha", "alpha", real(p["alpha"]), fixed(s["alpha"])])
        pairs.append(["consensus_price", "consensus_value", real(p["consensus_value"]), fixed(s["consensus_value"])])
        for k in range(len(p["weights_upper"])):
            pairs.append(["weights", "weight[" + str(k) + "]", real(p["weights_upper"][k]), fixed(s["weights_upper"][k])])
        for i in range(n):
            pairs.append(["averages", "average[" + str(i) + "]", real(p["averages"][i]), fixed(s["averages"][i])])
            pairs.append(["trust", "trust[" + str(i) + "]", real(p["trust"][i]), fixed(s["trust"][i])])
            pairs.append(["stake_eth", "stake[" + str(i) + "]", real(p["stake"][i]), fixed(s["stake"][i])])
            solidity_penalty = Fraction(0)
            if i in s["flagged"]:
                solidity_penalty = fixed(s["penalty"][i])
            pairs.append(["penalty_eth", "penalty[" + str(i) + "]", real(p["penalty"][i]), solidity_penalty])
        for pair in pairs:
            difference = abs(pair[2] - pair[3])
            continuous_checks = continuous_checks + 1
            if difference > worst[pair[0]]:
                worst[pair[0]] = difference
            if difference > Fraction(TOL[pair[0]]):
                failures.append([t, pair[1], str(float(pair[2])), str(float(pair[3])), str(float(difference))])
        python_edges = []
        for edge in p["edges"]:
            python_edges.append(tuple(edge))
        solidity_edges = []
        for edge in s["edges"]:
            solidity_edges.append(tuple(edge))
        discrete = []
        discrete.append(["edges", sorted(python_edges), sorted(solidity_edges)])
        discrete.append(["consensus_set", sorted(p["consensus_set"]), sorted(s["consensus_set"])])
        discrete.append(["flagged", sorted(p["flagged"]), sorted(s["flagged"])])
        reporters = []
        row = fixture["reports"][t]
        for i in range(n):
            if row[i] is not None:
                reporters.append(i)
        discrete.append(["reporters", reporters, sorted(s["reporters"])])
        discrete.append(["edge_count", len(python_edges), s["edge_count"]])
        for item in discrete:
            discrete_checks = discrete_checks + 1
            if item[1] != item[2]:
                near = False
                if item[0] == "edges":
                    for k in range(len(p["weights_upper"])):
                        if abs(real(p["weights_upper"][k]) - theta) <= Fraction(BAND):
                            near = True
                if item[0] == "flagged":
                    for i in range(n):
                        if abs(real(p["trust"][i]) - tau) <= Fraction(BAND):
                            near = True
                record = [t, item[0], str(item[1]), str(item[2])]
                if near:
                    indeterminate.append(record)
                else:
                    failures.append(record)
    summary = {}
    summary["name"] = name
    summary["engine"] = python["engine"]
    summary["rounds"] = len(solidity["rounds"])
    summary["continuous_checks"] = continuous_checks
    summary["discrete_checks"] = discrete_checks
    summary["failures"] = len(failures)
    summary["boundary_indeterminate"] = len(indeterminate)
    summary["balance_invariant_held_every_round"] = solidity["balance_invariant_held_every_round"]
    for key in worst:
        summary["max_abs_" + key] = float(worst[key])
    return [summary, failures, indeterminate]


def main():
    os.makedirs(OUT, exist_ok=True)
    names = []
    for file in sorted(os.listdir(INPUTS)):
        if file.endswith(".json"):
            names.append(file[:-5])
    summaries = []
    all_failures = []
    all_indeterminate = []
    for name in names:
        if not os.path.exists(os.path.join(SOLIDITY, name + ".json")):
            summaries.append({"name": name, "failures": "MISSING SOLIDITY OUTPUT"})
            continue
        outcome = compare_fixture(name)
        summaries.append(outcome[0])
        for record in outcome[1]:
            all_failures.append([name] + record)
        for record in outcome[2]:
            all_indeterminate.append([name] + record)
    keys = []
    for summary in summaries:
        for key in summary:
            if key not in keys:
                keys.append(key)
    with open(os.path.join(OUT, "comparison_summary.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        for summary in summaries:
            writer.writerow(summary)
    with open(os.path.join(OUT, "failures.csv"), "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fixture", "round", "quantity", "python", "solidity", "abs_difference_or_detail"])
        for record in all_failures:
            writer.writerow(record)
    with open(os.path.join(OUT, "boundary_indeterminate.csv"), "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fixture", "round", "quantity", "python", "solidity"])
        for record in all_indeterminate:
            writer.writerow(record)
    overall = {}
    for key in TOL:
        overall[key] = 0.0
    continuous = 0
    discrete = 0
    failures = 0
    for summary in summaries:
        if isinstance(summary.get("failures"), str):
            failures = failures + 1
            continue
        continuous = continuous + summary["continuous_checks"]
        discrete = discrete + summary["discrete_checks"]
        failures = failures + summary["failures"]
        for key in TOL:
            overall[key] = max(overall[key], summary["max_abs_" + key])
    result = {"fixtures": len(summaries), "continuous_checks": continuous, "discrete_checks": discrete, "failures": failures, "boundary_indeterminate": len(all_indeterminate), "max_abs_difference": overall, "tolerances": TOL}
    with open(os.path.join(OUT, "comparison_overall.json"), "w") as handle:
        json.dump(result, handle, indent=1)
    print(json.dumps(result, indent=1))
    for summary in summaries:
        print(summary["name"], "failures", summary["failures"], "indeterminate", summary.get("boundary_indeterminate"), "invariant", summary.get("balance_invariant_held_every_round"))


if __name__ == "__main__":
    main()
