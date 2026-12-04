# Phase 2 — Final Independent Review and Release Approval (R2c)

**Project:** Dynamic Trust Decay — published *Cluster Computing* (2026) reproduction  
**Review scope:** `PHASE2_R2B_FIXES.md`, `phase2_r2b_code_diff.patch`, `phase2_r2b_precheck_F2bcode.txt`, `phase2_r2b_pytest_full.txt`, `phase2_r2b_revert_check.txt`, and `phase2_r2b_validation.txt`  
**Decision:** **APPROVED** — Phase 2 protocol and reporting integrity are accepted. **Phase 3 execution is authorized only after the already-designed commit/approval/release gates pass.**

## 1. Evidence and scope of independent checking

I inspected the supplied 1,324-line patch for the substantive changes in `experiments/published/release_check.py`, `summarize.py`, and `validate_results.py`; inspected the added test cases; cross-checked the before/after evidence, the validation log, and the test summary. The complete repository was not uploaded, so this is a source-diff and evidence review, **not an independent full-repository test run**. Findings reported by the coding assistant are treated as supported by the submitted logs, not as independently rerun results.

The package declares that no E1–E6 or A29 outcomes have been run or used, and the validation log supports that declaration. The published-paper parameters, simulation engine, frozen assumptions, registry cells, and legacy files are reported unchanged. The raw simulation source hash is `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839`; the new analysis hash is `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254`. The 1,171-cell registry remains frozen.

## 2. Disposition of the three mandatory R2b findings

| Review finding | Code-level resolution | Test/evidence observed | Verdict |
|---|---|---|---|
| **R2b-1: Actual journal PDF could be absent/changed while an official summary was written** | `verify_reference_pdf()` hashes the file; `build_context()` refuses an unverified PDF; `write_official()` guards against an unverified context; `release_check` includes the PDF check. | Missing PDF, changed bytes, metadata-bypass, `--verify`, and release-gate negative tests; logs show exit 2 or NOT READY and no official output. | **PASS** |
| **R2b-2: Existing official summary could be altered and yet an identical rerun was accepted** | `write_official()` verifies existing output before declaring `identical`. Verification checks manifest structure, table hashes, extra files, validation status, and the expected code/raw identities. Rebuilt tables are compared to existing tables. | Eight tampering scenarios, untouched idempotent rerun, and validation evidence. Tampered outputs are left unchanged and are not accepted. | **PASS** |
| **R2b-3: Paired tables re-read raw records after validation** | `validated_tables()` retains per-cell projections constructed from the validated records and uses them for FPR and TtD paired tables. No unchecked second read is necessary. | Forbidden-read test, post-validation file-replacement test, comparison-view/full-record equality, and later `--verify` detecting source-record changes. | **PASS** |

The projection rather than retaining every full record is a reasonable memory-saving implementation. It keeps the fields required by the paired-table functions and is supported by equality tests.

## 3. Regression and falsification evidence

- Supplied full-suite log: **462 passed, zero failures** (148 legacy and 314 journal tests).
- Supplied validation log: **zero failures** in the final validation run.
- Supplied revert-check log: **7 of 7 targeted fix removals** caused at least one test to fail; the intact implementation passes all 26 new integrity tests.
- Raw simulation hash unchanged since F2b; analysis hash changed for the reported reporting-code modifications.
- Frozen experiment registry YAML/JSON, journal source, golden traces, and unapproved `APPROVALS.json` are reported unchanged.
- Real published PDF passes the pinned-hash verification in the submitted release-check log.

These are meaningful regression tests, but passing tests do not establish agreement with the paper's experimental results. That will be the subject of Phase 3.

## 4. Residual limitations (accepted, not blockers)

1. **Sample-based replay:** The default validator re-executes one seed per cell. Invariants and input digests still protect results, but a self-consistent alteration to a different seed before summarization could evade a sample replay. **Recommendation:** Use exhaustive replay for the selected primary E1/E2 headline cells if the option is supported and practical, and record the replay count in the official manifest. Do not retroactively alter frozen metrics or cell definitions.
2. **Untrusted output can be consistently forged:** The manifest is hashed but not cryptographically signed. A normal `--verify` alone cannot identify a CSV and manifest that were forged together. A same-version rerun from validated raw inputs catches such inconsistencies. **Recommendation:** Perform a repeat official-summary build with the same analysis-version after results are complete, and retain the source/analysis hashes and Git commit ID.
3. **Race on raw files:** If a raw file changes after its first-pass validation, the official table uses the validated snapshot. A later `--verify` detects a changed raw input. **Recommendation:** Treat the output directory as read-only after a run and verify it again before publishing.
4. **Synthetic ground truth and omitted Solidity:** As already preregistered, the study is a **simulation-only reproduction with synthetic surrogate truth**, not a historical ETH/USD reproduction or a full on-chain reproduction.
5. **Unknown paper protocol details:** Approval of the implementation does not resolve the paper's unstated threshold, FPR window, attacker state, β semantics, or volatility semantics. Preserve all co-equal readings and preregistered sensitivities; never select the best-fitting configuration after viewing results.

Optional robustness improvement (not a release blocker): `release_checks()` assumes the internal `current['pdf']` dictionary has `verified` and `detail` keys; the normal `current_state()` constructs both, but a malformed internal dictionary could produce an exception rather than a clean NOT READY status. This does not affect the observed release workflow.

## 5. Authorization and exact release procedure

**Scientific review:** Phase 2 is **approved**.  
**Operational release:** Phase 3 stays blocked until the following steps finish, in order:

1. On `published-reproduction`, commit the accepted Phase 2 / R2 / R2b files and record the **full commit SHA** in the release report. Verify the commit contains the intended documentation and code but does not move/modify legacy results.
2. Add **only** `phase3` to `APPROVALS.json` using the schema the hardened runner accepts; commit that approval separately and record its SHA. Do not approve `phase4`, `phase5`, or an `all` stage.
3. Confirm the published PDF is physically present and has the pinned SHA-256. Do not replace it with a preprint or silently update the pinned hash.
4. Execute `python -m experiments.published.release_check --stage phase3`; **proceed only if it reports READY** for every check, including a clean working tree, matching source/analysis/registry hashes, valid approvals, and sufficient disk.
5. Run the **frozen** Phase 3 E1/E2 experiment cells. Do not edit the assumptions, θ policy, published constants, experiment registry, measurement windows, eligibility rules, or analysis logic in response to preliminary outcomes. If a genuine defect is found, stop and document a new frozen-version decision before rerunning; preserve prior raw evidence.
6. Generate official results only when the registered trials are complete. Verify output integrity, rerun the same-version summary for identity, and keep the manifest and hashes.
7. **STOP for independent Phase 3 review.** Provide Phase 3 report, complete E1/E2 primary and sensitivity tables, raw/sample traces for representative outcomes, graph-degeneracy tables, figure files, analysis manifest, execution logs and Git SHAs. Explicitly report numerical disagreement with the paper rather than concealing it.

## 6. What the Phase 3 report must explain

- Published vs reproduced TtD and FPR, with matching definitions, confidence intervals, and detection coverage / censoring.
- The two β interpretations, two γ interpretations, and their sensitivity results, each under its preregistered label.
- Static baseline conflict-graph collapse and how selected MIS identities affect the comparison, especially the low-index attacker stress test.
- The three E2 attacker states and all preregistered volatility/FPR windows, distinguishing primary results from sensitivity analysis.
- Honest-stake harm as distinct from trust recovery or apparent FPR.
- Any incomplete comparison, undefined improvement ratio, or anomalous output, with the reason.

## 7. Final decision

**APPROVED for Phase 3 release once the commit and release-gate checks pass.** No additional implementation-fix cycle is required based on this R2b evidence. The next independent checkpoint should evaluate Phase 3 results, not reopen the frozen protocol solely because the numerical results differ from those in the paper.
