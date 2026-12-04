import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

from experiments.published import registry, runner

TARGET = os.path.join(ROOT, "reports", "published", "EXPERIMENT_REGISTRY.json")


def main():
    cells = registry.all_cells()
    labels = {}
    for cell in cells:
        for label in cell["labels"]:
            labels[label] = labels.get(label, 0) + 1
    payload = {}
    payload["registry_version"] = registry.REGISTRY_VERSION
    payload["generated_from"] = "experiments/published/registry.py"
    payload["registry_source_sha256"] = hashlib.sha256(open(os.path.join(ROOT, "experiments", "published", "registry.py"), "rb").read()).hexdigest()
    payload["journal_source_hash"] = runner.source_content_hash()
    payload["summary"] = registry.registry_summary(cells)
    payload["label_counts"] = labels
    payload["smoke_cells"] = registry.smoke_cells()
    payload["cells"] = cells
    with open(TARGET, "w") as handle:
        json.dump(payload, handle, indent=1, sort_keys=True)
        handle.write("\n")
    print("wrote", TARGET)
    print("summary", json.dumps(payload["summary"], sort_keys=True))
    print("labels", json.dumps(labels, sort_keys=True))
    print("journal source hash", payload["journal_source_hash"])


if __name__ == "__main__":
    main()
