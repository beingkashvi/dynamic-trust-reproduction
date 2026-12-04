# Phase 2 — Response to independent review R2 (freeze F2b)

**Status:** every R2 finding is addressed except the two release actions in R2-6 that belong to you (commit, approve `phase3`). **No finding is disputed.** Phase 3 has not started, and no E1–E6 or A29 run or outcome exists or was consulted.

**How the findings were checked.** Before any fix, each finding was reproduced on the unmodified F2 code (`scripts/phase2_r2_precheck_F2code.py`, `logs/phase2_r2_precheck_F2code.txt`):

| Check on F2 code | Result |
|---|---|
| Missing last seed; a record copied over another seed; wrong source and PDF hash; extra seed file | Summarizer exit code 0 and tables written, every time |
| Dormant (6 counted honest) vs none (8 counted), identical reports | Accepted as a pairing |
| `summarize.py` in the hashed source files | No |
| `{"approved_stages": {"phase3": false}}`, `{"approved_stages": "not phase3 yet"}` | **Allowed** (new defect, see below) |

**Code lines** below refer to the F2b files. **Tests** are in `tests/published/`.

## Summary

| Finding | Status | Main code | Evidence |
|---|---|---|---|
| R2-1 Fail closed on incomplete or inconsistent results | Fixed | `validate_results.py`, `summarize.py` | `test_journal_r2_integrity.py` (47 tests) |
| R2-2 Comparable populations; honest censoring | Fixed | `comparisons.py`, `summarize.py` | `test_journal_r2_comparisons.py` (16 tests) |
| R2-3 Analysis code frozen separately | Fixed | `validate_results.py`, `summarize.py`, `ANALYSIS_BASELINE.json` | `test_journal_r2_provenance.py` |
| R2-4 Graph note wording | Fixed | `GRAPH_DEGENERACY_NOTE.md` | Arithmetic in the validation log |
| R2-5 Scoring windows are not new experiments | Fixed | `summarize.py` | `test_primary_and_secondary_windows_are_labelled_and_not_counted_as_runs` |
| R2-6 Release safeguards | Tooling done; **commit and `phase3` approval pending you** | `release_check.py` | `test_release_gate_passes_only_when_every_condition_holds` |
| R2 answers 1–4 | Applied | see below | – |
| New: approval gate failed open | Fixed | `runner.py:71-90` | `test_malformed_approvals_fail_closed` (10 cases) |

## R2-1 — Fail closed

**Issue.** The summarizer wrote ordinary tables and exited 0 with missing trials, and never checked a stored record against its registered cell.

**Changes.**

- `validate_results.validate_cell` (`validate_results.py:408`) requires the cell folder, `cell.json` and every registered seed; any other file is a problem (extra seeds, copies, leftover temporary files).
- `validate_results.unregistered_cell_folders` (`:461`) rejects cell folders the registry doesn't list.
- `read_raw_record` (`:386`) turns unreadable files (bad gzip, truncated gzip, bad JSON) into problems.
- `check_provenance` (`:170`) compares the full key (source hash, PDF hash, cell id, config hash, registry version, code version), the seed against the file name, labels, method, profile, schedule and calibration. It also regenerates the report stream and compares its hash.
- `check_groups`, `check_fpr_block`, `check_detection`, `check_graph_and_trace`, `check_parameters`, `check_optional_blocks` (`:207-358`) check group, FPR, detection, trace, α-role and audit invariants.
- `replay_problems` (`:399`) re-executes the first seed of each cell and compares it with the stored record (`--replay-seeds-per-cell`).
- `summarize.validated_tables` (`summarize.py:481`) collects every problem and raises. `main` (`:665`) then returns exit code 2 and writes nothing official.
- `--allow-partial-preview` (`write_preview`, `:624`) writes only under `preview/`. File names start `INCOMPLETE_NOT_A_REPRODUCTION_RESULT__` and every row is labelled `INCOMPLETE — NOT A REPRODUCTION RESULT`. Records with problems are excluded and listed.
- A different code or registry version is refused without explicit metadata (`build_context`, `validate_results.py:83`).

**Test evidence.** `test_official_summary_refuses_corrupted_input` runs 36 corruptions through the real CLI entry point and asserts exit code 2 and no official table:

- **Missing:** last seed; first seed; whole cell; `cell.json`.
- **Wrong identity:** source hash; PDF hash; cell id; config hash; registry version; seed inside a correctly named file.
- **Duplicated or foreign:** record copied over another seed; record from another cell; extra seed; copy under another name; temporary file; unregistered cell folder.
- **Corrupted:** malformed gzip; truncated gzip; invalid JSON; non-object JSON.
- **Inconsistent:** report hash; schedule; calibration; honest set; group count; denominator; percentage vs counts; impossible counts; scoring window; primary window; pre-flagged attacker with a TtD; trace length; trace vs FPR; missing block; α role; `cell.json` contents.

`logs/phase2_r2_validation.txt` prints the exact refusal reason for each one.

Also:

- `test_full_completed_cells_aggregate_successfully`
- `test_official_summary_needs_a_version_label`
- `test_replay_catches_a_self_consistent_metric_edit`
- `test_stale_records_from_an_older_engine_are_refused`
- `test_changed_code_or_registry_needs_explicit_versioned_metadata`
- `test_registry_change_needs_metadata`
- `test_partial_preview_is_labelled_and_never_official`
- `test_preview_excludes_records_with_a_wrong_source_hash`
- `test_preview_does_not_touch_an_existing_official_summary`
- `test_resuming_over_a_corrupted_record_fails_and_keeps_it`
- `test_interrupted_then_resumed_run_validates_and_matches_a_clean_run`

On real files: the F2 smoke records (older source hash) are refused, and a real smoke run missing its last seed is refused.

**Status: fixed.**

## R2-2 — Comparable populations and censoring

**Issue.** Matching report hashes were the only check, but identical reports do not mean identical populations. The improvement ratio ignored censoring and eligibility.

**Changes** (`experiments/published/comparisons.py`; `summarize.paired_comparison` now comes from this module).

- `matched_seeds` (`:31`) refuses unequal or duplicated seed sets instead of silently intersecting them.
- `assert_same_population` (`:42`) requires the same experiment, report hash, schedule, attacker state, and designated, truly malicious and counted honest sets.
- `assert_same_metric` (`:55`) requires the same metric, window bounds and denominator.
- `paired_comparison` (`:70`) refuses TtD and gives every FPR improvement a status: `DEFINED`, `UNDEFINED_ZERO_COMPARATOR`, `CONDITIONAL_SOME_PAIRS_UNDEFINED` or `UNDEFINED_NO_DEFINED_PAIRS`. Means use matched defined pairs only.
- `paired_ttd_comparison` (`:218`) and `ttd_block` (`:170`) lead with coverage, pre-flag, eligibility and censoring counts and a restricted mean.
  - **Restricted mean:** the mean of min(TtD, horizon) with censored attackers at the horizon. Paired differences use per-seed values on seeds with identical eligible attackers.
  - `paper_style_reduction_pct` exists only for `COMPLETE_COMPARABLE` (every seed: identical eligible attackers, complete detection in both arms). Otherwise it is empty, and `conditional_reduction_pct` covers the comparable seeds, or the status is `NOT_COMPARABLE`.
  - The whole block is repeated under the never-preflagged rule.
- `summarize.comparison_pairs` (`summarize.py:325`) generates only AEWMA-vs-static pairs with identical factors (β value aside for the E4 static reference). A29 audits are not paired.

`improvement_from_means` in `dtd/journal_metrics.py` is unchanged. The fix is in who may call it and when, which also keeps that file's hash stable.

**Test evidence.**

- `test_dormant_and_none_have_identical_reports_but_are_refused`
- `test_different_scoring_windows_are_refused`
- `test_different_attacker_sets_are_refused`
- `test_different_reports_schedules_or_experiments_are_refused`
- `test_arms_must_hold_exactly_the_same_seeds`
- `test_ttd_cannot_go_through_the_generic_comparison`
- `test_matched_fully_detected_arms_give_the_reduction_and_paired_ci` (hand-computed means, paired CI)
- `test_one_censored_arm_gets_no_headline_percentage`
- `test_all_censored_comparator_is_not_comparable`
- `test_preflagged_attacker_changes_eligibility_and_blocks_the_percentage`
- `test_zero_eligible_runs_stay_visible`
- `test_never_preflagged_sensitivity_is_stricter`
- `test_fpr_improvement_is_undefined_when_the_comparator_is_zero`
- `test_fpr_improvement_is_conditional_when_pairs_are_undefined`
- `test_fpr_improvement_defined_and_may_be_negative`
- `test_registered_comparison_pairs_share_the_whole_population_definition`

**Status: fixed.**

## R2-3 — Analysis code frozen separately

**Issue.** `summarize.py` was not hashed, so report logic could change after a run without the tables showing it.

**Changes.**

- `validate_results.ANALYSIS_FILES` and `analysis_content_hash` cover `summarize.py`, `comparisons.py`, `validate_results.py`, `dtd/journal_metrics.py` and `dtd/metrics.py`. `runner.SOURCE_FILES` is **unchanged**: summary code stays out of the raw key, so re-analysis never invalidates raw runs.
- `summarize.build_manifest` (`summarize.py:536`) writes `summary_manifest.json`: analysis hash and per-file hashes, raw source hash, registry version and both registry hashes, PDF hash, run id, input digest (SHA-256 over every raw file), completeness outcome, replay count, and table hashes. Cell rows also carry the analysis hash and version.
- `write_official` (`:566`) writes to `official/<exp>/analysis_<version>__<hash>/` by atomic rename.
  - An identical rerun writes nothing.
  - A differing existing folder is refused.
  - A reused version label with different code is refused (`refuse_reused_version`, `:471`).
- `verify_official` (`:595`, CLI `--verify`) rejects stale analysis or raw hashes, a changed registry, edited tables and changed or missing raw records.
- `reports/published/ANALYSIS_BASELINE.json` freezes the hashes. Any difference needs `--analysis-metadata` (version, decision id, reason, raw source hash, registry hash, analysis hash), recorded as `declared_reanalysis`.

**Test evidence.**

- `test_changing_reporting_code_changes_analysis_hash_but_not_raw_hash` (scratch copy)
- `test_analysis_hash_covers_reporting_code_and_is_separate_from_the_raw_hash`
- `test_manifest_identifies_analysis_raw_code_registry_pdf_run_and_validation`
- `test_rerunning_identical_analysis_is_identical_and_writes_nothing`
- `test_changed_analysis_code_never_overwrites_and_needs_a_new_version`
- `test_existing_folder_with_different_contents_is_not_overwritten`
- `test_verify_accepts_a_current_summary_and_rejects_stale_ones`
- `test_verify_rejects_edited_tables_and_changed_raw_records`
- `test_frozen_baseline_matches_the_current_code_and_registry`

**Status: fixed.**

## R2-4 — Graph note

**Issue.** The note claimed every pair crosses θ almost surely, then conceded that identically reporting attackers stop accumulating.

**Change** (`GRAPH_DEGENERACY_NOTE.md` Sec. 1–2; F2 text at `archive/GRAPH_DEGENERACY_NOTE_F2.md`).

- **Claim A:** the almost-sure statement is limited to pairs that keep independent disagreement.
- **Claim B:** whole-graph completion holds only if every pair does, and only as t → ∞, not within T = 140.
- **Claim C:** the whitewashing case is conditional. If every pair crossed θ before the switch, completeness persists; otherwise attacker pairs stay without an edge, so there is no probability-one guarantee.

I also corrected a loose bound of mine: the attacker–honest mean is now ≥ δ by Jensen's inequality. Added, as DERIVED:

| Added item | Value |
|---|---|
| Chance a pair stays below the primary θ after 100 honest rounds | ≤ 2.6 × 10⁻²¹ |
| K-scaled diagnostic θ | ≈ 0.23% per attacker pair, not negligible |
| Greedy in that exception | Selects attackers, because they have the minimum degree |

The Phase 1 observations in Sec. 3 are unchanged, and so are θ, the engine and the experiments.

**Status: fixed.**

## R2-5 — Scoring windows

**Change.** Official `<exp>_cells.csv` holds only the primary window (`validated_tables`, `summarize.py:481`). `<exp>_scoring_windows.csv` (`scoring_window_rows`, `:288`) gives each window a `scoring_role` of `PRIMARY` or `SCORING-WINDOW-SENSITIVITY`, with `n_independent_runs` equal to the trials. Paired tables use only the primary window.

**Evidence.** `test_primary_and_secondary_windows_are_labelled_and_not_counted_as_runs`.

**Status: fixed.**

## R2-6 — Release safeguards

**Done.**

- `python -m experiments.published.release_check --stage phase3` runs nothing and checks: registered stage, valid approvals, stage approved, clean committed tree, four hashes equal to the baseline, registry expansion unchanged, free disk of at least twice the estimate. It reports **NOT READY** today, as it should (not committed, `phase3` not approved).
- `APPROVALS.json` is unchanged from F2 (`da23f58d…d19b`) and approves nothing.
- The review's budget caveats are in the protocol. Summaries add about 0.016 s per record (`logs/phase2_r2_summary_timing.txt`), so about 15 minutes for E2.

**Pending you, deliberately not done here:**

1. Commit the Phase 2 and R2 work and note the SHA. You asked me to stop before Phase 3, and I commit only when asked, so I have not committed this work.
2. Add `phase3` to `APPROVALS.json` after the next review.

**Evidence.** `test_release_gate_passes_only_when_every_condition_holds`, `test_repository_approvals_are_valid_and_empty`.

## R2 answers to the protocol's questions

| Question | Applied how |
|---|---|
| 1. A-23 eligibility: accept, add the never-preflagged sensitivity | `comparisons.attacker_view(detection, strict)`; `never_preflagged_*` columns; a second row in `<exp>_paired_ttd.csv` |
| 2. Scoring windows: accept, distinguish them | See R2-5 |
| 3. `baseline_graph_degenerate`: accept as a sentinel | Manifest note; fractions, first occurrence, identities and attacker overlap kept |
| 4. Staging and commit | Official tables refuse partial stages, so no interpretive table can exist until every registered cell has finished |

## New defect, not listed in the review: approval gate failed open

**Found while checking R2-6.** `require_approval` used `cell["stage"] not in approved["approved_stages"]`. Python's `in` looks at dict keys and substrings, so `{"phase3": false}` and `"not phase3 yet"` approved phase 3.

**Fix** (`runner.py:71-90`). `approved_stage_list` requires a list of known stage names; anything else raises `PermissionError`.

**Consequence, deliberate and disclosed.** R2-3 asks to keep raw records keyed to the frozen engine hash, and this fix changes one hashed file, so the raw source hash moves from `76b3a002…171a` to `56302724…9839`.

- No E1–E6 record exists under either hash.
- A byte comparison shows the other 10 hashed source files are unchanged, and only the approval check in `runner.py` differs.
- The F2 smoke records stay in place under the old hash. They are now refused as stale, which is correct.
- `journal_source_hash` inside the frozen `EXPERIMENT_REGISTRY.json` still shows the F2 value, because that file was deliberately left byte-identical. `ANALYSIS_BASELINE.json` is the authority for the expected hash.

**Evidence.** `test_malformed_approvals_fail_closed` (10 cases), `test_approval_opens_only_the_named_stage`, `test_malformed_approvals_file_stops_the_runner_before_any_write`.

Please check this choice in the next review.

## Verification

| Check | Result | Log |
|---|---|---|
| Full suite | **436 passed**, 0 failed, 0 skipped: 148 legacy + 288 journal (124 Phase 1 + 73 Phase 2 + 91 R2) | `logs/phase2_r2_pytest_full.txt` |
| Phase 1 golden traces and test files | Identical to commit `bb0d94c` | `logs/phase2_r2_validation.txt` |
| Legacy code and results | Identical to commit `080b5c6`; 783-file hash manifest passes | same |
| Phase 2 tests | Unchanged since F2 and passing | `logs/phase2_r2_code_diff.patch` shows no change to them |
| Mutation check (engine) | 9 of 9 caught | `logs/phase2_r2_mutation_check.txt` |
| Negative tests through the real entry point | 36 of 36 refused, each with its reason | `logs/phase2_r2_validation.txt` |
| Approval gate | E1, A29, E2–E6 and ALL refused before any write; 4 malformed files fail closed | same |
| Clean vs interrupted-and-resumed (smoke) | 41 of 41 files byte-identical; official tables byte-identical; rerun writes nothing | same |
| Registry and frozen documents | Registry v2 byte-identical to F2; F1 and F2 documents archived unchanged; assumption register unchanged | same; `test_frozen_documents_are_archived_unchanged` |

A flaw in my own validation harness turned up during this work. Its first resume simulation ran a modified cell, and the new validator correctly refused the resulting `cell.json`. The harness now interrupts a real run mid-cell.

## Remaining limitations

- **Replay is a sample.** By default one seed per cell is re-executed. A self-consistent edit to another seed's record, made before the official summary, passes the validator unless it breaks an invariant or a higher `--replay-seeds-per-cell` is used. After the summary, the input digest catches any edit.
- **Trace files are not validated.** They are diagnostic and no official table reads them.
- **Pairs are re-read after validation.** Paired tables re-read files in the same process without re-hashing them.
- **Timing is estimated from calm smoke cells**, not from attack or volatility cells.
- **Scope limits stay in force.** The synthetic truth (A-11), the deferred Solidity phase, and the fact that agreement with our chosen specification cannot prove the authors' unstated protocol.
- **Preview uses the baseline source hash.** It needs a current `ANALYSIS_BASELINE.json`.

## Integrity statement

- **E1–E6:** no E1–E6 or A29 run or outcome was produced or consulted; the validation log checks this.
- **Frozen choices:** no AEWMA equation, published constant, θ, β or γ reading, registry cell or metric definition changed.
- **Preprint and authors' code:** neither was consulted.
- **Discrepancies:** no failing test was removed or weakened. Phase 1 and Phase 2 test files are unchanged.

## Readiness

The project is ready for the next independent review. It is **not yet cleared to run Phase 3**. That needs:

1. The reviewer's approval of these corrections.
2. Your commit of this work.
3. `phase3` added to `APPROVALS.json`.
4. `release_check --stage phase3` reporting READY.
