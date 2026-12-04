import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from theory_published import claims, monte_carlo, release_gate


def main(arguments):
    parser = argparse.ArgumentParser(description="Deterministic Phase 6 proof and counterexample checks, and seeded Monte Carlo observations")
    parser.add_argument("--part", required=True, choices=["deterministic", "monte_carlo"])
    parser.add_argument("--max-graph-n", type=int, default=6)
    parser.add_argument("--out", default=os.path.join(ROOT, "reports", "published", "phase6_evidence", "derived"))
    parsed = parser.parse_args(arguments)
    release_gate.require_theory_stage("phase6")
    if parsed.part == "deterministic":
        claims.run_all(parsed.max_graph_n)
    else:
        os.makedirs(parsed.out, exist_ok=True)
        monte_carlo.run_all(parsed.out, 200, 300, 100, 2000000)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
