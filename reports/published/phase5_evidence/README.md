# Phase 5 evidence package

Evidence for E5 and E6. The report is `../PHASE5_RESULTS.md` (SHA-256 `eb8c21f8812a2c3c1a1d664913d18bae27c9160e0e31456f1850e382f05733a2`).

## Raw-data archive (outside Git)

**Location:** `/Users/kashvi/Desktop/dtd_snapshots/phase5_journal_R2_phase5_20261105/`, read-only.

| File | SHA-256 | Contents |
|---|---|---|
| `journal_R2_phase5.tar` | `0c7e458325c225958c4f6d5fc4237172747947e92d4a4b1418a738546d54fdbe` | The full run folder: 8,700 records, traces, run manifests, official outputs, logs |
| `configs/` | see `SHA256SUMS` | Registry, assumptions, baseline, approvals, protocol, freeze log, decisions, frozen hashes, Git head |
| `SHA256SUMS` | – | Hash of every archive file |

The archive was restored and compared with the run folder, and all files were identical. **It has one copy, on this Mac's disk;** the user deferred further backups. See `../RAW_ARCHIVE_STATUS.md`.

Working copy of the raw records: `results/published/journal_R2_phase5/`, gitignored and read-only.

## Raw-record integrity

- SHA-256 of all 9,035 files under `raw_trials`, `traces` and `manifests` was taken before the summaries, with snapshot digest `9b12176324c44c0278a270d546b0ddda86c6a0176eda4de5bafcdd2b3359319e`. The per-file list is `logs/release/raw_snapshot_phase5.sha256` in the archive.
- Official input digests: E5 `b692d03ddfbbc90b5ebfc6e394c8440ce9c08d86eca382447f6d55260fddcedb`; E6 `a5680ac62fddaf1a84d836d3ce2bfddac2f48967c0e8fb34598b46bfacf2aa30`.

## Contents of this folder

| Path | What it is |
|---|---|
| `official/E5/`, `official/E6/` | Copies of the official A1 tables and `summary_manifest.json` |
| `published_target_comparison.csv` | Paper value against reproduced value, with SD, CI and n |
| `frozen_config_hashes.txt` | Registry, assumption, protocol, baseline, approval, PDF, source and analysis hashes |
| `logs/release_check_phase5.txt` | READY before any Phase 5 run |
| `logs/pytest_phase5_gate.txt`, `logs/pytest_final.txt` | 462 passed at the gate and at hand-over |
| `logs/phase5_complete_check.txt`, `phase5_complete_check.py` | Completeness and provenance check: 147 cells, 8,700 records, 0 problems |
| `logs/phase5_E5.log`, `phase5_E6.log`, `timing.csv` | Run logs and timing |
| `logs/phase5_summary_*.log`, `phase5_verify.log`, `phase5_rerun.log` | Official build, verify and same-version rerun |
| `logs/official_snapshot_*.sha256` | Hashes of official files before and after the rerun, identical |
| `logs/phase5_tree_at_summary.txt` | Tree state when summaries were built: clean at `e5e63b2` |
| `run_manifests/` | Run manifests, with Git state and environment |
| `derived/` | DERIVED and PROJECT-GENERATED: run-level counts with post-hoc exact intervals, capture audit, cross-phase seed check, timing profile. Not official tables |
| `figures/` | E5 TtD and FPR against N, E6 TtD against attackers, round time against N |
| `sample_traces/` | Seed 0 full traces for traced cells |

## After review R5

Added at closure. Nothing above changed.

| Path | What it is |
|---|---|
| `../PHASE5_INDEPENDENT_REVIEW.md`, `review_response/PHASE5_INDEPENDENT_REVIEW.md` | Independent review R5, byte-identical copies. R5's own audit script and check output are not in this repository |
| `../PHASE5_REVIEW_RESPONSE.md` | Response to every R5 finding |
| `../PHASE5_RESULTS_ERRATA.md` | Wording corrections; the report is unchanged |
| `review_response/review_crosscheck.txt`, `../scripts/phase5_review_crosscheck.py` | Project-generated cross-check: 117 passed, 0 failed, 2 rounding differences |
| `review_response/fpr_bounded_intervals_posthoc.csv` | POST-HOC run-level intervals for every out-of-range metric |
