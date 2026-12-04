import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments import common
from experiments.v2 import common_v2 as v2
from theory import checks

THEORY_DIR = os.path.join(common.ROOT, "results", "theory")
SEEDS = 100


def write(name, rows):
    os.makedirs(THEORY_DIR, exist_ok=True)
    path = os.path.join(THEORY_DIR, name)
    columns = []
    for row in rows:
        for column in row:
            if column not in columns:
                columns.append(column)
    common.write_rows(path, columns, rows)
    print("wrote", path, "(", len(rows), "rows )")


def e2_rows():
    rows_by_profile = {}
    for profile in ["paper_literal", "paper_prose_gamma", "historical_v1"]:
        path = v2.raw_file(profile, "e2")
        if os.path.exists(path):
            rows_by_profile[profile] = common.read_rows(path)
    return rows_by_profile


def main():
    start = time.time()
    base = checks.literal_base()
    prose = checks.calibrate(checks.profile_params("paper_prose_gamma"))
    write("eq14_unrolled_aewma.csv", checks.eq14_rows(7))
    write("theorem1_convergence.csv", checks.theorem1_rows(50, 2000, 20))
    write("eq3_reputation_inertia.csv", checks.eq3_rows(base, 20))
    write("eq4_static_lower_bound.csv", checks.eq4_rows(base, 30))
    write("theorem2_property1_per_attacker.csv", checks.attack_bound_rows(base, SEEDS, [0.1, 0.3, 1.0, 3.0]))
    rows_by_profile = e2_rows()
    write("theorem3_fpr_suppression.csv", checks.theorem3_rows(rows_by_profile, base["sigma_calm"], base["beta"]))
    write("property2_volatility_tolerance.csv", checks.property2_rows(rows_by_profile, base["sigma_calm"], base["beta"]))
    recovery = []
    for entry in [["paper_literal", base], ["paper_prose_gamma", prose]]:
        for row in checks.recovery_rows(entry[1], entry[0], 30, 50.0, 0.01, 3):
            recovery.append(row)
    write("property3_theorem4_per_node_recovery.csv", recovery)
    write("halflife.csv", checks.halflife_rows())
    write("alpha_claims.csv", checks.alpha_claim_rows(base["sigma_calm"]))
    write("complexity.csv", checks.complexity_rows(base, [10, 20, 50, 100, 200], 50))
    write("eq5_volatility_injection.csv", checks.eq5_rows(base, 10))
    print("run_theory total time (s):", round(time.time() - start, 1))


if __name__ == "__main__":
    main()
