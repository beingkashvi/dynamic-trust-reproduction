# Reproducibility

How to rebuild every number and figure from a clean checkout, and how to check that nothing has drifted.

## Environment

- **Python:** 3.13 (tested with 3.13.5 on macOS, Intel, 8 cores).
- **Dependencies:** `requirements.txt` pins the full set: numpy 2.5.4, matplotlib 3.11.2, pytest 9.2.0, plus their dependencies. There are no other dependencies.
- **Clean install, checked on 2026-10-31:** a fresh `uv venv` with `uv pip install --no-cache -r requirements.txt` resolved and installed every pinned version from the package index. The full test suite then passed in that environment (see PHASE6_REPORT.md, Section 7).

```
make install          # uv venv .venv --python 3.13 && uv pip install -r requirements.txt
make smoke            # 88 fast tests, under 20 s
make test             # full suite, a few minutes
make frozen           # baseline-v1 and baseline-v2 regression checks only
```

**CI.** `.github/workflows/tests.yml` runs the smoke tests, `run_phase1.py`, both frozen checks, and the benchmark, leakage and theory tests. It has not run yet, because the repository has no remote.

## Inputs

| Input | Where | Hash |
|---|---|---|
| Intel Berkeley Lab raw data | `data/raw/` (git-ignored; `iot/prepare_data.py` downloads it) | `baseline/FROZEN.json` → `raw_data_sha256` |
| Prepared windows A and B | `data/prepared/*.npz` (in git) | file and per-array SHA-256 in `FROZEN.json` and `FROZEN_V2.json` |
| Synthetic reports | generated from seeds | determined by the seed; identical for every method and profile (`tests/test_trust_spec.py` hashes them) |

## Stages and commands

All runners resume: rows already in a raw CSV are skipped. The v2 runners also refuse to resume onto rows written under a different configuration hash, so a stale cache cannot be mixed in. To recompute a stage from scratch, delete its `raw/` folder first.

| Stage | Command | Output | Compute |
|---|---|---|---|
| Phase 1 | `make phase1` | `results/phase1_*.png` | < 1 min |
| Phase 2 (v1) | `make phase2` | `results/phase2/` | 29 min before the Phase 4 engine speed-up (faster now; not re-timed) |
| Phase 3 (v1 ablations) | `make phase3` | `results/phase3/` | 27 min before the speed-up (not re-timed) |
| Phase 4 (IoT, v1) | `make phase4` | `results/phase4/` | 19.5 min |
| Phase 5 benchmark (v1) | `make benchmark` | `results/benchmark/` | 91 min process time (11.5 min wall in 10 processes) |
| Phase 6 E1–E6 | `make v2 PROFILE=paper_literal`, the same for `paper_prose_gamma` and `historical_v1`, then `make v2-summary` | `results/v2/<profile>/{raw,summary,figures,traces}` and `results/v2/paper_vs_ours_{primary,sensitivity}.csv` | 38 min for three profiles |
| Phase 6 sensitivity | `make sensitivity` | `results/v2/sensitivity/`, `results/v2/sensitivity_influence.csv` | 7 min |
| Phase 6 theory | `make theory` | `results/theory/` | 1.5 min |
| Phase 6 benchmark v2 | `benchmark/run_benchmark.py --methods=dtd_v2_aewma_raw` (and the other three `dtd_v2_*`), `--scope=operating --methods=dtd_v2_aewma_raw,dtd_v2_aewma_norm,dtd_v2_static_mean`, then `benchmark/scorecard.py` | `results/benchmark/raw/dtd_v2_*`, `scorecard.csv` | see PHASE6_REPORT.md |
| Audit | `make audit`, `make coverage` | `results/audit/`, `PAPER_COVERAGE.md` | about 2 min |

## Seeds

| Use | Seeds |
|---|---|
| Synthetic evaluation | 0 … R − 1 per configuration (E1, E2, E6: R = 100; E3: 30; E4, E5: 50), the same seeds for every method and profile |
| Calibration | seed 1000 (outside every evaluation range; `tests/test_leakage.py`) |
| Sensitivity | 0–49 (E1, E2), 0–29 (E3) |
| Theory | 0–99 (per-attacker bounds), 0–29 (recovery), 0–49 (Theorem 1), 0–19 (Eq. 3), 0–29 (Eq. 4) |
| IoT benchmark | R = 30 per scenario, with seed rule P4-11 |

No seed was chosen by looking at its outcome. Representative figures always use seed 0.

## Checks that guard the results

| Check | What it guards |
|---|---|
| `tests/test_frozen.py` | every baseline-v1 result (Phases 1–5) is unchanged |
| `tests/test_frozen_v2.py` | profiles, calibrations and the baseline-v2 regression runs |
| `tests/test_v2_runner.py` | a clean run and a resumed run write identical CSVs; rows from another configuration or duplicate rows are refused |
| `audit/recompute_stats.py` | five headline statistics and every claim verdict, recomputed from raw CSVs without the summarizers; per-seed equality between Phase 2 raw results and the v2 harness under `historical_v1`; raw schema checks (completeness, duplicates, NaN, methods, single config hash). Last run: 15 checks, 0 disagreements |
| `audit/mutation_check.py` | 11 planted core bugs (σ ddof, α, AEWMA order, ≥ θ, Eq. 1 denominator, strict τ, MIS pruning, delay off-by-one, FPR denominators, λ, median) are each caught by the fast tests. Last run: 11 of 11 caught; the clean copy passes |
| `audit/make_manifest.py` | writes `results/audit/AUDIT_MANIFEST.json`: commit, versions, input hashes, calibrations per profile and window, seed lists, and a SHA-256 of every result CSV |
