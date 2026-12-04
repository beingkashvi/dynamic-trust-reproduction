import os
import sys

import yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def register_index():
    statuses = {}
    with open(os.path.join(HERE, "ASSUMPTION_REGISTER.md"), encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("| A-"):
                cells = line.strip().strip("|").split("|")
                statuses[cells[0].strip()] = cells[-1].strip()
    return statuses


def block_statuses():
    statuses = {}
    current = None
    with open(os.path.join(HERE, "ASSUMPTION_REGISTER.md"), encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("## A-"):
                current = line[3:7]
            if current is not None and line.startswith("| Status |"):
                statuses[current] = line.split("|")[2].strip()
    return statuses


def main():
    with open(os.path.join(HERE, "assumptions.yaml"), encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    with open(os.path.join(HERE, "PRE_REGISTERED_EXPERIMENTS.yaml"), encoding="utf-8") as handle:
        design = yaml.safe_load(handle)
    index = register_index()
    blocks = block_statuses()
    problems = []
    seen = []
    for entry in data["assumptions"]:
        seen.append(entry["id"])
        if entry["status"] not in data["status_values"]:
            problems.append(entry["id"] + ": status not in vocabulary")
        if entry["id"] not in index:
            problems.append(entry["id"] + ": missing from register index")
        elif not index[entry["id"]].startswith(entry["status"]):
            problems.append(entry["id"] + ": index status '" + index[entry["id"]] + "' vs yaml '" + entry["status"] + "'")
        if entry["id"] not in blocks:
            problems.append(entry["id"] + ": missing register block")
        elif not blocks[entry["id"]].startswith(entry["status"]):
            problems.append(entry["id"] + ": block status '" + blocks[entry["id"]] + "' vs yaml '" + entry["status"] + "'")
    for key in index:
        if key not in seen:
            problems.append(key + ": in register but not in yaml")
    print("yaml entries:", len(seen), "| register index rows:", len(index), "| register blocks:", len(blocks))
    print("design grid version:", design.get("design_version", design.get("registry_version")), "| experiments:", sorted(design["experiments"].keys()))
    print("problems:", len(problems))
    for problem in problems:
        print("  ", problem)
    return len(problems)


if __name__ == "__main__":
    sys.exit(main())
