import json
import os
import platform
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

import numpy as np

from dtd.journal_calibration import calibrate
from dtd.journal_config import PROFILES, attackers_for_share, config_hash, edge_count, journal_params, manifest

TARGET = os.path.join(ROOT, "reports", "published", "JOURNAL_CONFIG_MANIFEST.json")
SIZES = [10, 20, 50, 100]


def main():
    result = manifest()
    result["environment"] = {"python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform()}
    calibrations = {}
    for n in SIZES:
        attackers = attackers_for_share(n, 0.15, "half_up")
        params = calibrate(journal_params("journal_raw_beta__variance_gamma", {"N": n, "n_attackers": attackers}))
        entry = {}
        entry["n_attackers_half_up"] = attackers
        entry["edges"] = edge_count(n)
        entry["sigma_normal"] = params["sigma_normal"]
        entry["mu_d"] = params["mu_d"]
        entry["theta"] = params["theta"]
        entry["calibration_report_hash"] = params["calibration"]["report_hash"]
        calibrations["N=" + str(n)] = entry
    result["calibrations"] = calibrations
    hashes = {}
    for name in PROFILES:
        hashes[name] = config_hash(calibrate(journal_params(name, None)))
    result["config_hashes_N20"] = hashes
    with open(TARGET, "w") as handle:
        json.dump(result, handle, indent=1, sort_keys=True)
        handle.write("\n")
    print("wrote", TARGET)
    for key in calibrations:
        print(" ", key, calibrations[key])
    for name in hashes:
        print(" ", name, hashes[name])


if __name__ == "__main__":
    main()
