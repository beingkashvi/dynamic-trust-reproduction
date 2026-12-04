# Phase 8 independent scientific review — verification of seven execution logs

**Review date:** 7 November 2026  
**Review scope:** The seven Phase 8 log files uploaded after `PHASE8_INDEPENDENT_REVIEW_PRELIMINARY.md`, read directly from the attached files, cross-checked against `FINAL_EVIDENCE_INDEX.md` and the independent aggregate audit.  
**Decision:** **The seven logs pass consistency and integrity review. Final Phase 8 project acceptance remains on hold pending a verifiable Phase 8 final artifact commit and corresponding post-commit gate/test evidence.** No new aggregate numerical defect was discovered.

## 1. Independent log verification

I wrote and executed `phase8_independent_log_check.py`, separate from `final_published`, `dtd`, and the frozen experiment summarizer. **48 checks passed, zero failed.** The verifier reads the actual uploaded log bytes, computes each SHA-256, compares it to the corresponding entry in `FINAL_EVIDENCE_INDEX.md`, parses totals and enumerated rows, and checks the gate, test, and reproducibility outcomes for internal consistency. Each of the seven SHA-256 values matches the final index exactly.

Independently reran the prior read-only aggregate audit `phase8_independent_final_audit.py` against the previously submitted official tables and code: **32,676 checks passed, zero failed**, reproducing the previous result. These are aggregate-level consistency checks, not an execution of 88,390 original simulations. The log cross-checks and aggregate audit inspect overlapping evidence; the combined counts should not be interpreted as independent statistical replications.

| Log | Verified log contents | What the log **does not** independently prove |
|---|---|---|
| `independent_aggregation.txt` | Reports 86,550/86,550 checks, 1,171 registered cells, 88,390 raw records, 32 table hash checks, 86 matched cell pairs and 4,530 equal shared seed comparisons; line-by-line pair counts add up | Reviewer did not have 88,390 compressed raw records to rerun aggregation independently; this is project-generated execution evidence |
| `cleanroom_archive_and_verify.txt` | Reports all three archives matching pinned hashes, 89,940 files matching extracted/working copies, 7 verifier exits of zero, pinned code/PDF hashes | Reviewer could not independently read all archives or execute the clean-room operation |
| `cleanroom_table_regeneration.txt` | Reports 32/32 official CSVs byte-identical, 88,390 raw records validated, 1,171 seed replays (one per cell) | Frozen project summarizer rebuilt the summaries: this is not an independently implemented summarizer; 1,171 seed replays are not 88,390 fresh trial replays |
| `final_gate_phase8.txt` | 20 PASS checks; `READY`, `exit 0`; seven simulation types refused; approval solely `phase8` | **Gate ran at `57215dd38350d6ad420d12c875327c2ffe0887c2`, the pre-analysis gate commit, not a committed final Phase 8 deliverable SHA** |
| `release_check_phase8.txt` | Three expected FAIL checks; `NOT READY`, `exit 1` correctly refuse Phase 8 in the *simulation* runner | Not evidence of failure of the separate finalization-stage gate |
| `pytest_at_gate.txt` | Project log reports 570 tests passed | Test execution not independently rerun |
| `pytest_final_phase8.txt` | Project log reports 580 tests passed | No recorded final package commit SHA or git cleanliness in this file; does not establish a clean-tree post-commit run |

The independently performed log checks establish **integrity of the submitted transcript bytes relative to the index** and internal arithmetic. The transcript claims about execution on the project's Mac remain project attestations.

## 2. Findings relative to preliminary review

**R8-1: Final artifact provenance — remains a blocking condition for final approval.** The provided Phase 8 final evidence index explicitly says the package was *uncommitted* when it was prepared. The uploaded clean-tree finalization gate checks commit **`57215dd…`**, where the final aggregation code, reports and results had not yet been committed. The 580-test transcript has no associated final commit/tree identity. There is no supplied new final deliverables commit SHA or post-commit 20/20 gate log. The independent reviewer cannot inspect Git commit history from this collection of uploaded files.

**R8-2: Raw-record evidence — narrowed, not removed.** The project-generated logs documenting the independent aggregation, 4,530 overlapping seeds, three archive checks, and 1,171 seed replays were supplied and are consistent. However, I did not independently open the raw archives or rerun the full aggregation. The original 1,146 failed recalculation checks and their corrected diagnosis are documented in the report, but the original failed-run transcript was not among these seven logs. This does not invalidate the accepted aggregate data.

**R8-3: Handover completeness — partly outstanding.** `FINAL_EXECUTIVE_SUMMARY.md`, the Phase 7 scope exclusion record, four final figure files, derived `recomputed_cells.csv`, and the final-version post-commit evidence were not included among the files independently inspected in this review. Their hashes and references in the index are not a substitute for inspecting their bytes. These can be supplied in a final artifact ZIP; do not modify the frozen experimental results.

**R8-4: Scientific limitations — unchanged and nonblocking.** The results apply to synthetic inputs and declared assumptions. They are not a universal refutation of the paper's experiments. Critical sensitivities in β, γ, conflict threshold, tie/attacker identities and FPR window remain. Solidity and gas were deliberately excluded. Theorems 1–4 fail as unrestricted statements. Neither zero observed FPR nor project-produced capture traces should be presented with unsupported certainty. Missing verified off-device backups for Phase 4/5 raw archives remain a provenance risk.

## 3. Scientific verdict and next steps

The Phase 8 *numerical, mapping and reporting* review remains a **PASS on supplied aggregate evidence**. The newly submitted logs pass their own integrity and internal consistency review. Their contents reinforce the project's claimed preservation and reproducibility procedures; they do not turn them into independent end-to-end reproductions.

**Final project acceptance: CONDITIONAL / HOLD**, solely for completion of a versioned final artifact and reviewable release-evidence handover, not because of a new defect in the final comparison results.

To close R8-1, the coding assistant should:

1. Commit the final Phase 8 report/CSV/code/tests/figures/evidence package to `published-reproduction`. Do not alter any frozen experimental data, configurations or earlier review artifacts.
2. Supply the **full Phase 8 final package commit SHA**, `git status --short` (clean), and a manifest identifying SHA-256 hashes of actual committed files.
3. Run the full test suite and finalization-stage 20/20 gate **at that final commit SHA**, recording the SHA in each output. Confirm the simulation runner still fails closed and only Phase 8 is approved.
4. If a separate post-commit evidence commit is needed, record it separately and supply the final clean HEAD SHA and all logs with the exact commit they describe.
5. Include the missing final summary, scope record, figures and derived evidence in a self-contained handover packet, where available. Preserve the original negative recalculation log and traceable correction evidence.

**No reruns of E1–E6/A29, theorem rewrites, new experiments, or Solidity implementation are required by these review findings.** The paper as a whole is not reproduced under the frozen simulation and data assumptions; that conclusion is **qualified but supported** by the aggregate evidence examined. Final release should be made only after final-commit provenance has been reviewed.

## Independent checker artifacts

- `PHASE8_LOG_INTEGRITY_CHECKS.txt` — 48/48 checks pass.
- `phase8_independent_log_check.py` — executable checker, uses no project modules.
- `PHASE8_INDEPENDENT_AUDIT_RERUN_CHECKS.txt` — independent 32,676 aggregate checks passing on rerun.
- `PHASE8_INDEPENDENT_REVIEW_PRELIMINARY.md` — original scientific/aggregate review and outstanding findings.
- `phase8_independent_final_audit.py` — independent aggregate checker.
