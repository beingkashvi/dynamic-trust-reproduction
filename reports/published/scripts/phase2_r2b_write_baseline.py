import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

from experiments.published import registry, runner, validate_results


def main():
    baseline = {}
    baseline["purpose"] = "Frozen identity of the simulation code, analysis code and registry for official summaries (freeze F2c; the F2b version is kept at archive/ANALYSIS_BASELINE_F2b.json). Any difference requires explicit versioned analysis metadata."
    baseline["raw_source_hash"] = runner.source_content_hash()
    baseline["raw_source_files"] = runner.SOURCE_FILES
    baseline["analysis_hash"] = validate_results.analysis_content_hash(ROOT)
    baseline["analysis_files"] = validate_results.ANALYSIS_FILES
    baseline["registry_version"] = registry.REGISTRY_VERSION
    baseline["registry_sha256"] = validate_results.sha256_file(validate_results.REGISTRY_JSON)
    baseline["registry_yaml_sha256"] = validate_results.sha256_file(validate_results.REGISTRY_YAML)
    baseline["pdf_sha256"] = runner.PDF_SHA256
    with open(validate_results.BASELINE_PATH, "w") as handle:
        json.dump(baseline, handle, indent=1, sort_keys=True)
        handle.write("\n")
    print(json.dumps(baseline, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
