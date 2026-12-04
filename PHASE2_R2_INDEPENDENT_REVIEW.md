# Independent review R2b — Phase 2 corrections

**Project:** Dynamic Trust Decay, published *Cluster Computing* 2026 version  
**Reviewed:** `PHASE2_R2_FIXES.md`, `phase2_r2_code_diff.patch`, `phase2_r2_pytest_full.txt`, `phase2_r2_validation.txt`  
**Decision:** **CONDITIONAL ACCEPTANCE OF THE CORRECTIONS; PHASE 3 EXECUTION NOT YET AUTHORIZED.**  
**Scope:** Static review of submitted source diff and test logs. The full repository was not supplied, so the reported suite was not independently executed. No journal E1–E6 results were reviewed or generated.

## 1. Summary

The central findings of review R2 are substantively resolved. The submitted log reports **436 passed, 0 failed** (148 legacy + 288 journal), and the validation transcript records 36 deliberate corruptions rejected by the official summarizer, clean/resumed byte-for-byte agreement for 41 smoke records, and appropriate refusal of unapproved E1–E6 stages. The new `approved_stage_list()` check additionally closes a genuine fail-open approval bug.

Three **small, targeted release-integrity corrections** remain in the new code. They are not reasons to redo Phases 0–2 or change any frozen experimental assumptions, but they should be fixed before allowing the 88,390-run registered experiment suite.

| Item | Verdict | Evidence |
|---|---|---|
| R2-1: Fail closed on missing, inconsistent, duplicate or corrupt trial data | **Substantially resolved** | `validate_results.py`, `summarize.validated_tables`; negative cases in validation transcript |
| R2-2: Compatible populations and censoring | **Resolved** | `comparisons.py`; refusal of dormant/none pairing; TtD restricted-mean and eligibility contracts |
| R2-3: Analysis provenance and frozen code | **Resolved with a final identity check needed** | `ANALYSIS_BASELINE.json`; `analysis_content_hash`, manifest and `--verify` |
| R2-4: Graph degeneracy proof | **Resolved as stated** | Now conditional on pairwise persistent disagreement, including identical attacker-report exception |
| R2-5: Scoring windows | **Resolved** | Primary window in official cell tables, secondary windows in separate sensitivity table |
| R2-6: Release controls | **Implemented; user action pending** | Stage check currently NOT READY due to no approval and uncommitted work |
| New approval-gate defect | **Fixed** | `approved_stage_list` requires a list of known names, rejecting a dict containing `phase3: false` or misleading strings |

## 2. Mandatory release corrections (before Phase 3)

### R2b-1 — Verify the *actual* published PDF before producing official results

**Observed in patch:** In `experiments/published/validate_results.py`, `build_context()` sets:

```python
context["pdf_file_verified"] = os.path.exists(PDF_PATH) and sha256_file(PDF_PATH) == PDF_SHA256
```

But that boolean is **not a refusal condition**. `build_context()` can otherwise return and `write_official()` can produce a valid-looking official report with `pdf_file_verified: false`. `release_check.py` checks frozen code/registry hashes, but likewise does not require the PDF file and its actual hash to match the published-paper manifest.

**Required fix:** Fail closed if the published PDF is missing or its bytes do not hash to the pinned published-paper SHA-256. Enforce this in the official analysis entry point **and** the Phase 3 release check. Preserve the existing pinned journal hash; do not change the published paper or its identity. Test missing-file and changed-file cases using mocks or isolated fixtures without altering the real reference PDF.

**Pass criterion:** Official summary exits nonzero with no new official output; `release_check --stage phase3` returns NOT READY if the actual PDF cannot be verified.

### R2b-2 — Do not report an existing *tampered* official summary as “identical”

**Observed in patch:** `experiments/published/summarize.py::write_official()` finds an existing target, reads `summary_manifest.json` and compares only `COMPARED_MANIFEST_FIELDS` against newly built metadata. It does **not** verify that the existing CSV files still match the hashes in their manifest or that the complete existing output set is intact. It can therefore return `{"status": "identical"}` even when an existing CSV has been edited or removed. A separate `--verify` command detects this, but an ordinary rerun bypasses that protection.

**Required fix:** Before returning `identical`, call the same official-artifact verification used by `--verify` (or explicitly check every expected CSV exists and has the declared SHA-256 and that the manifest matches). Fail rather than silently overwriting or accepting tampering.

**Pass criterion:** After a valid smoke summary is generated, modify or delete one official CSV and rerun the identical `--analysis-version`. It must exit nonzero and refuse to claim the result is identical. The original untouched summary must still be idempotent.

### R2b-3 — Use validated in-memory records for paired tables

**Observed in patch:** `summarize.validated_tables()` validates each cell with `validate_results.validate_cell()`, but then builds paired FPR and TtD tables by calling `load_cell_records()` again. Those records are re-read without provenance checks or rehashing (the author also acknowledges this in `PHASE2_R2_FIXES.md`, “Pairs are re-read after validation”). There is a time-of-check/time-of-use gap: a file changed between these operations could affect a supposedly validated paired table.

**Required fix:** Retain validated records from each `validate_cell()` result in a dictionary keyed by `cell_id` and use **only those** to construct paired comparisons. Keep the first-pass file hashes and manifest input digest. This avoids re-reading potentially changed files. Alternatively, independently revalidate and rehash immediately before pairing, but avoid unnecessary duplicate work.

**Pass criterion:** A test monkeypatches or mutates the storage read path after cell validation. Paired table values must come from the validated records and be unaffected by the unvalidated replacement. Summaries with corrupt input at the original validation step must still fail closed.

## 3. Nonblocking notes

1. **Different raw source hash:** The new runner approval fix changes the source hash from the F2 value (`76b3a002…`) to `56302724…`. Because no E1–E6 results exist yet and the change is disclosed, preserving the frozen registry JSON while adding `ANALYSIS_BASELINE.json` is defensible. Keep a prominent note in the eventual run manifest mapping the frozen registry's original `journal_source_hash` to the authorized F2b hash, so readers do not mistake the difference for data corruption.
2. **Replay samples:** One seed per cell is re-executed by default. This is an explicit limitation, not an undisclosed guarantee. For final headline results, consider a full re-execution audit on primary E1 and E2 cells, and publish the number of replays.
3. **Golden-trace and legacy status:** The logs show they were preserved, but this reviewer did not independently rehash the entire repository or rerun the test suite. Do not claim a full independent code-execution audit.
4. **Synthetic ETH/USD surrogate:** Remains a declared assumption; no result may be described as an exact historical-data reproduction.
5. **No results tuning:** Keep the preregistered θ, β, γ, attacker-state, and scoring-window choices unchanged. No numerical E1–E6 outcomes should be inspected or used to choose among them.

## 4. Required R2b completion packet

Make only the three fixes above and their targeted tests. Do **not** restart the protocol, rerun phases or revise frozen methodological choices.

Provide under `reports/published/`:

- `PHASE2_R2B_FIXES.md`: each item with actual code locations, before/after behavior, exact tests, and status.
- `logs/phase2_r2b_code_diff.patch`: targeted changes relative to the R2b input state.
- `logs/phase2_r2b_pytest_full.txt`: full legacy + journal pytest output.
- `logs/phase2_r2b_validation.txt`: demonstrations of missing/wrong PDF refusal, tampered official table refusal, and use of validated paired data.

Update the analysis freeze/hash and `DECISIONS.md`/`FREEZE_LOG.md` **only if necessary**, retaining earlier immutable versions and recording the new hashes and decision. If only reporting code changes, do not needlessly invalidate the frozen engine or experiment registry. If the source hash really must change, explain precisely why before any headline runs. Leave `APPROVALS.json` unapproved during this correction.

## 5. Phase 3 release decision

**Current: HOLD FOR TARGETED R2b FIXES.** The review accepts the substantive R2 corrections but does not yet authorize the full published-paper experiments. After the three tests pass and an independently reviewed correction packet is available:

1. Commit the complete accepted Phase 2 + R2/R2b work on `published-reproduction` and record the commit SHA.
2. Approve only `phase3` in `reports/published/APPROVALS.json`, following the project's documented approval protocol. Because changing the approval file may dirty the tree, commit that change as required by the release gate.
3. Run `python -m experiments.published.release_check --stage phase3`; proceed only if the output is **READY**.
4. Run preregistered E1/E2, including the negative findings and graph-degeneracy diagnostics; do not relabel diagnostics as primary or tune for the journal's target values.

**Overall scientific status:** A well-structured, auditable preregistered experiment protocol has been implemented. The remaining work is narrowly scoped to integrity of publication artifacts and release controls, not AEWMA mathematics.
