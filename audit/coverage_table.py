import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "audit", "paper_coverage.csv")
TARGET = os.path.join(ROOT, "PAPER_COVERAGE.md")

INTRO = """# Paper coverage matrix

Every element of the preprint (Ababneh et al., Research Square v1, DOI 10.21203/rs.3.rs-9152119/v1), with its location, status, code, tests, deviation and evidence. This file is generated from `audit/paper_coverage.csv` by `audit/coverage_table.py`; edit the CSV, not this file.

**Scope.** This is a complete implementation of the specified simulation logic, with documented interpretation variants. It is not a verified reproduction of every number in the paper. Four things are excluded:

- the Solidity contract (Sec. 6)
- Ethereum / on-chain execution
- the Table 2 gas benchmarks
- the historical ETH/USD ingestion pipeline (Sec. 7.1)

They are listed below as OUT OF SCOPE, with reasons. What is evaluated instead:

- reproducible synthetic oracle reports, under the profiles `paper_literal` (primary), `paper_prose_gamma` and `historical_v1`
- a separately labelled extension on Intel Berkeley Lab IoT data

**Status values.**

| Status | Meaning |
|---|---|
| IMPLEMENTED | code plus hand-calculated or reference tests |
| CHECKED - ... | a formal statement evaluated against runs (see THEORY_VALIDATION.md) |
| REPRODUCED - ... | a paper experiment rerun from code; the suffix says how our result relates to the paper |
| AMBIGUOUS | the paper contradicts itself; the choice is recorded |
| OUT OF SCOPE | deliberately not implemented |
| EXTENSION | beyond the paper |

"""


def main():
    with open(SOURCE, newline="") as handle:
        rows = list(csv.DictReader(handle))
    counts = {}
    order = []
    for row in rows:
        status = row["status"]
        if status not in counts:
            counts[status] = 0
            order.append(status)
        counts[status] = counts[status] + 1
    lines = [INTRO]
    lines.append("**Counts:** " + str(len(rows)) + " elements")
    for status in order:
        lines.append("- " + status + ": " + str(counts[status]))
    lines.append("")
    lines.append("| Element | Location | Status | Source | Tests | Deviation / assumption | Evidence |")
    lines.append("|---|---|---|---|---|---|---|")
    for row in rows:
        cells = []
        for column in ["element", "location", "status", "source", "tests", "deviation", "evidence"]:
            cells.append(row[column].replace("|", "\\|"))
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("## Change-impact log")
    lines.append("")
    lines.append("Which outputs must be regenerated when a core component changes. A change to anything in `dtd/` must leave `tests/test_frozen.py` (baseline-v1) passing; if it changes v2 behaviour, `baseline/make_frozen_v2.py` is rerun and the version is bumped.")
    lines.append("")
    lines.append("| Component changed | Rerun |")
    lines.append("|---|---|")
    impacts = [
        ["MIS solver (dtd/mis.py)", "experiments/v2 (all profiles), sensitivity, theory (complexity, Theorem 2), benchmark v2 variants, FROZEN_V2"],
        ["trust averaging (core.trust_averages)", "experiments/v2, sensitivity, theory (recovery, Theorem 2), benchmark v2 variants, FROZEN_V2"],
        ["static weights (core.static_pair_weights)", "experiments/v2 static_raw / static_mean rows, theory Eq. 3 / Eq. 4, benchmark static variants"],
        ["sigma / alpha (core.compute_volatility, compute_alpha)", "everything: Phases 1-5 (v1 frozen tests will fail by design), v2, theory, benchmark"],
        ["metrics (dtd/metrics.py new functions)", "experiments/v2 summaries, theory summaries, audit/recompute_stats.py"],
        ["verdict rules (experiments/v2/verdicts_v2.py)", "summarize_v2.py only (raw runs unchanged)"],
        ["calibration (dtd/calibration.py, iot/calibrate_real.py)", "everything; both frozen records"],
    ]
    for impact in impacts:
        lines.append("| " + impact[0] + " | " + impact[1] + " |")
    lines.append("")
    with open(TARGET, "w") as handle:
        handle.write("\n".join(lines))
    print("wrote", TARGET, "(", len(rows), "elements )")


if __name__ == "__main__":
    main()
