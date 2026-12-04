import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from final_published import release_gate


def main(arguments):
    parser = argparse.ArgumentParser(description="Phase 8 final reproduction package: independent aggregation, comparison tables and figures from the official records; runs no simulation")
    parser.add_argument("--part", required=True, choices=["aggregate", "compare", "figures"])
    parser.add_argument("--out", default=os.path.join(ROOT, "reports", "published", "phase8_evidence", "derived"))
    parsed = parser.parse_args(arguments)
    release_gate.require_final_stage("phase8")
    if parsed.part == "aggregate":
        from final_published import aggregate
        result = aggregate.run(parsed.out)
        for line in result["lines"][:12]:
            print(line)
        print("checks passed", result["passed"], "failed", result["failed"])
        if result["failed"] > 0:
            return 1
    if parsed.part == "compare":
        from final_published import compare
        compare.run(parsed.out)
    if parsed.part == "figures":
        from final_published import figures
        figures.run(parsed.out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
