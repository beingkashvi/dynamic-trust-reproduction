# Phase 3 evidence package

Everything an independent reviewer needs for E1, E2 and A29. The report is `../PHASE3_RESULTS.md`.

## Raw-data archive (outside Git)

**Location:** `/Users/kashvi/Desktop/dtd_snapshots/phase3_journal_R2_20261105/`

| File | SHA-256 | Contents |
|---|---|---|
| `journal_R2.tar` | `812064c9f5f93e552a31e4beff158d3fd74460938fbf30577e78a56d4b04fb07` | The full run folder: 52,190 records, traces, run manifests, official outputs, logs |
| `configs/` | see `SHA256SUMS` | Registry, assumptions, baseline, approvals, protocol, freeze log, decisions, Git head |
| `SHA256SUMS` | – | Hash of every archive file |

The archive was restored and compared with the run folder: all 52,834 files were identical. It has one copy, on this machine's disk, and should be copied elsewhere for safety. The published PDF is not archived; only its pinned hash is recorded.

Working copy of the raw records: `results/published/journal_R2/`, gitignored. Treat it as read-only.

## Raw-record integrity

- SHA-256 of all 52,790 files under `raw_trials`, `traces` and `manifests` was taken after A29 and before any summary, with snapshot digest `61e0fb127f2d526823b60e9aee67bfde60f83c620e7f575cbde04727db8537a1`. The per-file list is `logs/release/raw_snapshot_after_A29.sha256` in the archive.
- Recomputed after all summaries and reruns: 0 differences.

| Official input digest | Value |
|---|---|
| E1 | `5eb1f440c2e31bb5a0ad39b0a79be40a2748b63d1b5b2750859c24b49baf3694` |
| E2 | `308ceb38e7fa53715d175baa92c121ea5cd2d993e8c795317ba2ad6281c92594` |
| A29 | `58cfd3c1f8659c5d23e6329c101cda15e651c054b9eda08373fde86998005a9f` |

## Contents of this folder

| Path | What it is |
|---|---|
| `RELEASE_RECORD.md` | Byte-identical copy of the record written after E1 and E2 finished; SHA-256 `2cdb14867037426f6759484784cd0ee3adb1be73f1da5329ee0b27d2fe80d39e`. Its original is `logs/release/RELEASE_RECORD.md` in the run folder. It is a point-in-time record: its open items (A29 not run, no summaries, 2 failing tests) were closed afterwards, as `../PHASE3_RESULTS.md` Sec. 2 shows |
| `official/` | Copies of the official A1 tables and `summary_manifest.json` for E1, E2, A29 |
| `logs/phase3_complete_check.txt` | Completeness and provenance check, 524 cells, 52,190 records, 0 problems |
| `logs/phase3_summary_*.log`, `phase3_verify.log`, `phase3_rerun.log` | Official build, verify and same-version rerun |
| `logs/official_snapshot_*.sha256` | Hashes of official files before and after the rerun, identical |
| `logs/pytest_phase2_commit.txt` | 462 passed at the Phase 2 commit |
| `logs/pytest_approval_commit.txt` | 460 passed, 2 failed at the approval commit: the two outdated approval tests |
| `logs/pytest_phase3_tests_corrected.txt`, `pytest_final.txt` | 462 passed after the test correction, and at hand-over |
| `logs/phase3_test_correction.patch` | The test correction |
| `logs/release_check_phase3.txt` | READY before E1 and E2 |
| `logs/phase3_tree_at_summary.txt` | Tree state when summaries were built |
| `logs/phase3_E1.log`, `phase3_E2_*.log`, `phase3_A29.log`, `timing.csv` | Run logs and timing |
| `run_manifests/` | Run manifests, with Git state and environment |
| `mechanism/` | DERIVED from validated records and replays of registered seeds; not official tables |
| `figures/` | Figures generated from official tables, traces and `mechanism/` |
| `sample_traces/` | Seed 0 full traces: E1 primary, and E2 primary at SD × 5 |
