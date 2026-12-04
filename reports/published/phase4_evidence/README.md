# Phase 4 evidence package

Evidence for E3 and E4. The report is `../PHASE4_RESULTS.md`.

## Raw-data archive (outside Git)

**Location:** `/Users/kashvi/Desktop/dtd_snapshots/phase4_journal_R2_phase4_20261105/`, read-only.

| File | SHA-256 | Contents |
|---|---|---|
| `journal_R2_phase4.tar` | `2bb8ba18c18355058a8aa64df486dcaddd969a725a5459643c2233ffc19ed508` | The full run folder: 27,500 records, traces, run manifests, official outputs, logs |
| `configs/` | see `SHA256SUMS` | Registry, assumptions, baseline, approvals, protocol, freeze log, decisions, frozen hashes, Git head |
| `SHA256SUMS` | – | Hash of every archive file |

The archive was restored and compared with the run folder: all 28,042 files were identical (`.DS_Store` excluded). **It has one copy, on this Mac's disk;** the user deferred further backups. The published PDF is not archived; only its pinned hash is recorded.

Working copy of the raw records: `results/published/journal_R2_phase4/`, gitignored and read-only.

**Phase 3 archive, unchanged:** `/Users/kashvi/Desktop/dtd_snapshots/phase3_journal_R2_20261105/journal_R2.tar`, SHA-256 `812064c9f5f93e552a31e4beff158d3fd74460938fbf30577e78a56d4b04fb07`. A copy is in `iCloud Drive/dtd_reproduction_backups/`; see `../PHASE3_REVIEW_RESPONSE.md` Sec. 5.

## Raw-record integrity

- SHA-256 of all 28,015 files under `raw_trials`, `traces` and `manifests` was taken before the summaries, with snapshot digest `0f97576add9deda2e62b32e79e67449fe724b1fdf4e00c3dc69d3e06acb79a55`. The per-file list is `logs/release/raw_snapshot_phase4.sha256` in the archive. That count includes macOS `.DS_Store` files present at that time.
- Official input digests: E3 `4f6a3268101c029cd560ccfcf75858038746853cbda5afc0cc9d122a62373e79`; E4 `e97f88e6f3948c23e2570abbf3ac15a6b00b1bdefa493c5c73f7229965f21bd5`.

## Contents of this folder

| Path | What it is |
|---|---|
| `official/E3/`, `official/E4/` | Copies of the official A1 tables and `summary_manifest.json` |
| `frozen_config_hashes.txt` | Registry, assumption, protocol, baseline, approval, PDF, source and analysis hashes |
| `logs/release_check_phase4.txt` | READY before any Phase 4 run |
| `logs/pytest_phase4_gate.txt` | 462 passed, with approvals and tests set for Phase 4 |
| `logs/pytest_final.txt` | 462 passed at hand-over |
| `logs/phase4_complete_check.txt`, `phase4_complete_check.py` | Completeness and provenance check: 500 cells, 27,500 records, 0 problems |
| `logs/phase4_E3.log`, `phase4_E4.log`, `timing.csv` | Run logs and timing |
| `logs/phase4_summary_*.log`, `phase4_verify.log`, `phase4_rerun.log` | Official build, verify and same-version rerun |
| `logs/official_snapshot_*.sha256` | Hashes of official files before and after the rerun, identical |
| `logs/phase4_tree_at_summary.txt` | Tree state when summaries were built: clean at `1d91c8f` |
| `run_manifests/` | Run manifests, with Git state and environment |
| `derived/` | DERIVED from validated records and replays of registered seeds; not official tables. Includes the per-node recovery CSV, trust curves, capture audit and the E4-versus-Phase-3 seed check |
| `figures/` | E3 trust curves, E4 heatmaps, TtD against β |
| `sample_traces/E3/` | Seed 0 full traces for the six primary E3 cells. E4 has no registered traces |
