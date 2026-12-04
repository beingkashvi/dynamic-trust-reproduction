# Phase 2 R2b fixes: response to independent review R2b

**Status:** all three mandatory corrections are implemented and tested. **STOP for final approval.** No E1–E6 or A29 run has been made. `APPROVALS.json` still approves no stage, and nothing has been committed.

**Scope:** reporting and release-gate code only. No frozen assumption, AEWMA formula, published parameter, simulation code or registered cell changed.

| Identity | Value | Compared with F2b |
|---|---|---|
| Raw source hash (11 simulation files) | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839` | **Unchanged** |
| Analysis hash | `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254` | Changed from `ada54e8c…4e9e` because `summarize.py` and `validate_results.py` changed |
| `EXPERIMENT_REGISTRY.json` | `0dfd6adb…1d0c` | Unchanged |
| `PRE_REGISTERED_EXPERIMENTS.yaml` | `2b7ebe05…04bc` | Unchanged |
| `APPROVALS.json` (no stage approved) | `da23f58d…d19b` | Unchanged |

All three defects were reproduced on the unmodified F2b code before any fix (`logs/phase2_r2b_precheck_F2bcode.txt`). None is disputed.

## R2b-1: verify the actual published PDF

**Code:**
- `verify_reference_pdf()`: `experiments/published/validate_results.py:83`
- refusal in `build_context()`: `validate_results.py:101`
- guard in `write_official()`: `experiments/published/summarize.py:591`
- release check: `experiments/published/release_check.py:34-37` and `:50`

| Situation | Before | After |
|---|---|---|
| Official summary, PDF missing | Exit 0; tables written with `pdf_file_verified: false` | Exit 2; no official folder |
| Official summary, PDF bytes changed | Exit 0; tables written | Exit 2; no official folder |
| `--analysis-metadata` supplied | Not relevant to the PDF | Cannot bypass the refusal |
| `--verify`, PDF missing | Check not made | Exit 2 |
| `release_check --stage phase3`, PDF missing or changed | PDF not examined | `FAIL published PDF bytes match the pinned hash`; NOT READY |

The pinned hash and the real PDF are unchanged. Tests point `PDF_PATH` at a missing path or a temporary file, so the real PDF is never altered. The validation log confirms its hash before and after. `--allow-partial-preview` stays exempt because it produces nothing official.

## R2b-2: never call a tampered summary "identical"

**Code:** `write_official()` at `summarize.py:591` now calls `verify_official()` (`summarize.py:621`) on an existing target before comparing fields.

`verify_official()` was also hardened, because the rerun now depends on it:
- A malformed or incomplete manifest is an integrity error, not an uncaught exception.
- Any file in the folder that the manifest does not list is refused.
- The manifest must record a passed validation and a verified PDF.

| After a valid summary, the rerun finds | Before | After |
|---|---|---|
| Nothing changed | `identical` | `identical`; no byte changes |
| CSV edited | Exit 0, `identical` | Exit 2 |
| CSV deleted | Exit 0, `identical` | Exit 2 |
| Manifest deleted or malformed | Uncaught error or rewrite | Exit 2 |
| Extra file added | `identical` | Exit 2 |
| CSV edited and its manifest hash rewritten | `identical` | Exit 2 (rebuilt tables differ) |
| CSV and its manifest entry both removed | `identical` | Exit 2 (rebuilt tables differ) |
| Manifest says validation failed | `identical` | Exit 2 |

Every refused rerun leaves the folder byte-for-byte as it found it.

## R2b-3: paired tables use validated records only

**Code:** `comparison_view()` at `summarize.py:482`; `validated_tables()` at `summarize.py:495`, retaining views at `:530` and using them at `:536-537`. `validated_tables` no longer calls `load_cell_records`.

| | Before | After |
|---|---|---|
| Source of paired tables | Second read of storage, unchecked | Records parsed from the same bytes that were hashed during validation |
| File replaced after validation | Paired FPR table changed | Paired tables byte-equal to the clean build |
| Manifest input digest | First pass | First pass, unchanged |
| Corrupt input at validation | Refused | Refused |

**One deliberate departure from the review's wording.** The review suggests retaining validated records. The code retains a projection of each validated record, holding only the fields the paired tables read, because full records for E2's paired cells could strain the 8 GB machine. A test confirms that both paired tables are identical whether built from views or from full records.

| Experiment | Paired runs retained | Estimated memory |
|---|---|---|
| E1 | 2,700 | 9 MB |
| E2 | 45,000 | 152 MB |
| E3 | 4,200 | 14 MB |
| E4 | 20,500 | 69 MB |
| E5 | 6,000 | 44 MB |
| E6 | 2,700 | 9 MB |

These are estimates, not measurements of those experiments: 3,537 bytes per smoke record (N = 20), scaled linearly by each cell's node count.

## Nonblocking note 1: source hash mapping

Every official manifest now carries a note mapping the registry's `journal_source_hash` (`76b3a002…`) to the authorized F2b hash (`56302724…`) and saying the difference is not data corruption (`summarize.SOURCE_HASH_NOTE`). The review asked for this in the eventual run manifest. It touches reporting code only.

## Tests

New file: `tests/published/test_journal_r2b_release_integrity.py`, 26 tests.

| Item | Tests |
|---|---|
| R2b-1 | `test_reference_pdf_check_accepts_exact_bytes_only`, `test_directory_in_place_of_the_pdf_is_not_verified`, `test_official_summary_refuses_a_missing_pdf`, `test_official_summary_refuses_changed_pdf_bytes`, `test_analysis_metadata_cannot_bypass_the_pdf_check`, `test_write_official_refuses_an_unverified_context_directly`, `test_verify_mode_refuses_a_missing_pdf`, `test_release_gate_needs_a_verified_pdf`, `test_release_check_command_is_not_ready_without_the_real_pdf_bytes` (2 cases), `test_real_reference_pdf_verifies_against_the_paper_manifest` |
| R2b-2 | `test_rerun_refuses_a_tampered_official_summary_and_leaves_it_alone` (8 cases), `test_untouched_official_summary_stays_idempotent` |
| R2b-3 | `test_paired_tables_never_read_storage_after_validation`, `test_paired_tables_use_validated_records_when_files_change_after_validation`, `test_files_changed_after_validation_are_caught_by_verify`, `test_corrupt_input_at_validation_still_fails_closed`, `test_comparison_view_is_enough_for_both_paired_tables_and_matches_full_records` |
| Note 1 | `test_official_manifest_maps_the_registry_source_hash_to_the_authorized_one` |

**One existing test helper changed.** `release_inputs()` in `tests/published/test_journal_r2_provenance.py` now includes a verified `pdf` entry. The release gate has a new required condition, so the "every condition holds" fixture had to state it. No assertion was changed or loosened.

## Results

| Check | Result | Evidence |
|---|---|---|
| Full suite | **462 passed, 0 failed** (148 legacy + 314 journal; R2 had 288 journal, plus 26 new) | `logs/phase2_r2b_pytest_full.txt` |
| Validation | 63 checks OK, 0 failures | `logs/phase2_r2b_validation.txt` |
| Removing each fix in turn | 7 of 7 removals make at least one new test fail; 26 of 26 pass with the fixes in place | `logs/phase2_r2b_revert_check.txt` |
| Code diff | Against the R2b input state | `logs/phase2_r2b_code_diff.patch` |

The validation log's FAIL lines for `stage is approved` and `work is committed` are the expected state of the release check today. Its final count is the one to read.

The Phase 1 mutation check was not rerun, because the raw source hash shows that no simulation code changed.

## Consequences and limits

1. **The local PDF is now required.** The PDF is gitignored, so on a fresh clone official summaries refuse to run, `release_check` reports NOT READY, and tests that build an official context fail until the PDF is restored. This is the fail-closed behaviour the review asked for.
2. **The F2b smoke summary is now stale.** `smoke_R2b_clean/official/.../analysis_A1-smoke__ada54e8c8586` is kept as evidence and is refused by the F2c analysis code. Its raw records remain valid, because the raw source hash did not change.
3. **`--verify` alone cannot detect a consistent forgery.** If someone edits a CSV and rewrites its manifest hash, `--verify` still sees matching hashes, because the manifest is not signed. **A rerun of the same `--analysis-version` does catch it,** because it rebuilds the tables from validated records. Use the rerun as the final check on headline results.
4. **Files changed during a summary run.** The tables stay correct and the manifest records the first-pass digest. The change itself is only reported by a later `--verify`.
5. **Replay is unchanged.** One seed per cell is re-executed by default. This is the disclosed limitation from R2, and the review's suggestion of a fuller audit for headline E1 and E2 cells remains open.
6. **`PHASE2_R2_FIXES.md` is historical.** Its limitation "Pairs are re-read after validation" (line 232) is closed by this document. That file was left unedited.
7. **`scripts/phase2_r2_validation.py` must not be rerun.** It is F2b evidence, it deletes `smoke_R2b_*`, and it targets the old version label. `scripts/phase2_r2b_validation.py` replaces it and works only on temporary copies.

## Files

- **Changed code:** `experiments/published/validate_results.py`, `summarize.py`, `release_check.py`.
- **Changed tests:** `tests/published/test_journal_r2_provenance.py`.
- **New tests:** `tests/published/test_journal_r2b_release_integrity.py`.
- **New scripts:** `scripts/phase2_r2b_precheck_F2bcode.py`, `phase2_r2b_write_baseline.py`, `phase2_r2b_validation.py`, `phase2_r2b_revert_check.py`.
- **Refreshed:** `ANALYSIS_BASELINE.json`, with F2b kept at `archive/ANALYSIS_BASELINE_F2b.json`.
- **Appended:** `DECISIONS.md` (J2-17 to J2-21), `FREEZE_LOG.md` (F2c), `README.md`.

## Steps after approval (not done)

As set out in Sec. 5 of the review:
1. Commit the Phase 2, R2 and R2b work on `published-reproduction` and record the SHA.
2. Approve only `phase3` in `APPROVALS.json` and commit that.
3. Run `python -m experiments.published.release_check --stage phase3` and proceed only on READY.
4. Run the preregistered E1 and E2.
