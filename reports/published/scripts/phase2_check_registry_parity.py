import json
import os
import sys

import yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with open(os.path.join(HERE, "PRE_REGISTERED_EXPERIMENTS.yaml"), encoding="utf-8") as handle:
        document = yaml.safe_load(handle)
    with open(os.path.join(HERE, "EXPERIMENT_REGISTRY.json"), encoding="utf-8") as handle:
        expanded = json.load(handle)
    problems = []
    if document["registry_version"] != expanded["registry_version"]:
        problems.append("registry version differs")
    for experiment in document["experiments"]:
        declared = document["experiments"][experiment]
        actual = expanded["summary"].get(experiment)
        if actual is None:
            problems.append(experiment + " missing from the expanded registry")
            continue
        if declared["cells"] != actual["cells"] or declared["runs"] != actual["runs"]:
            problems.append(experiment + ": yaml " + str(declared["cells"]) + "/" + str(declared["runs"]) + " vs json " + str(actual["cells"]) + "/" + str(actual["runs"]))
        stage = None
        for name in document["execution"]["stages"]:
            if experiment in document["execution"]["stages"][name]:
                stage = name
        if stage != actual["stage"]:
            problems.append(experiment + ": stage " + str(stage) + " vs " + actual["stage"])
    if document["totals"] != expanded["summary"]["TOTAL"]:
        problems.append("totals differ")
    for label in expanded["label_counts"]:
        if label not in document["labels"]:
            problems.append("label not documented: " + label)
    print("experiments compared:", len(document["experiments"]), "| totals:", document["totals"], "| labels documented:", len(document["labels"]))
    print("problems:", len(problems))
    for problem in problems:
        print("  ", problem)
    return len(problems)


if __name__ == "__main__":
    sys.exit(main())
