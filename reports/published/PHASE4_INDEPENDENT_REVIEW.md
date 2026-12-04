# Phase 4 (E3/E4) — Independent numerical and methodological review

**Review R4 — 2026-11-05**  
**Paper:** Ababneh et al., *Dynamic Trust Decay: Adaptive Profiling Mechanism for Blockchain Oracles*, *Cluster Computing* 29:725 (2026).  
**Reference PDF SHA-256:** `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de` — independently checked against the PDF supplied in this conversation.  
**Decision:** **PASS for the Phase 4 numerical milestone, subject to maintaining the limitations below. Phase 5 is permitted only through its separate commit/approval/READY release gate.** No further Phase 4 simulation or parameter adjustment is requested.

## 1. Exact scope and evidence boundary

Inspected: `PHASE4_RESULTS.md`, `PHASE3_REVIEW_RESPONSE.md`, `PHASE3_RESULTS_ERRATA.md`, E3 and E4 official `*_cells.csv`, `*_graph_degeneracy.csv`, `*_paired_fpr.csv`, `*_scoring_windows.csv`, E4 `*_paired_ttd.csv`, E3/E4 `summary_manifest.json`, `release_check_phase4.txt`, `phase4_complete_check.txt`, `phase4_verify.log`, `phase4_rerun.log`, and `pytest_final.txt`.

**Available here:** official aggregated results and their manifests; logs that attest to validation and replay; the underlying published paper PDF; earlier Phase 2 protocol and code patches. **Not available in this Phase 4 submission:** the 27,500 compressed per-seed raw records, the project's complete repository at the run commit, the Phase 4 derived per-round trust arrays, the mechanism replay files, or the original author implementation. Consequently:

- Independently verified **CSV bytes and their calculations** — not the claimed raw-record-by-raw-record replay.
- Treat the 27,500/27,500 replay and 462 test passes as **project-reported** results corroborated by consistent manifests/logs; do not call them independently rerun.
- Results are a simulation-only reproduction **under frozen, disclosed assumptions**, not confirmation or refutation of the authors' undocumented implementation.

## 2. Independent checks actually performed

Two read-only Python audits accompany this review: `phase4_independent_audit.py` and `phase4_report_reconcile.py`; their output is in `PHASE4_OFFICIAL_AUDIT_CHECKS.txt` and `PHASE4_REPORT_RECONCILIATION.txt`.

| Audit | Result |
|---|---:|
| Official CSV SHA-256 vs. each manifest | **9/9 match** |
| E3 cells, records according to manifest and table | **50 cells; 5,000 records** |
| E4 cells, records according to manifest and table | **450 cells; 22,500 records** |
| E3 / E4 graph-summary table keys | **50/50; 450/450** |
| Independent field-level consistency checks | **25,704 checks; zero failures** |
| Report-vs-CSV comparisons, including all 400 E4 β×γ grid entries | **636 comparisons; zero errors** |
| Independently recomputed Student-t CIs | **2,370 checks; zero errors** |
| E3 / E4 primary scoring-window joins | **500/500 consistent** |
| E3 / E4 paired FPR rows | **112 + 1,600 consistent** |
| E4 paired TtD rows | **800 internally consistent** |
| E4 β×γ FPR grid | **400 cells correctly reproduced in report** |
| E4 detection-only cells | **40, correctly using `post_switch` rather than the `event` FPR field** |
| Registry labels represented | E3: **6 primary, 20 sensitivity, 24 diagnostic**; E4: **400 grid, 40 detection, 10 static reference** |

**Audit-method note:** The E4 detection-only cells have `primary_window=post_switch` and empty `fpr_event_*` fields, by design. The first audit pass incorrectly joined them to `fpr_event_*`; corrected the auditor to compare to `fpr_post_switch_*` instead. All 40 then agreed, so this was **not** a data defect. The final auditable script contains this correction.

Manifest statements: both report `status=OFFICIAL — VALIDATED COMPLETE`, `analysis_version=A1`, a clean generation tree at commit `1d91c8f8dc8991e6a83b67ea5a3cbeeffdc94450`, the same frozen source/analysis hashes, and **100 replay seeds/cell**. `release_check_phase4.txt` says READY, 11/11 checks. `phase4_verify.log` and the rerun log say the two summaries verified and reran identically. The attached `pytest_final(1).txt` says **462 passed**. These are **log and manifest attestations**, not tests run independently in the original environment.

## 3. E3: substantive results

The paper's textual configuration is a **50-fold *variance* spike** at rounds 75–85; the alternative 50-fold standard-deviation spike must remain visibly secondary.

| Configuration, primary by provenance | Per-run mean recovery, rounds (95% CI) | Honest FPR, crash window | Honest stake lost by round 139 |
|---|---:|---:|---:|
| AEWMA raw β, variance ×50 | **3.14** [2.64, 3.64] | **0.25%** (5/2,000) | **0.15%** |
| AEWMA normalized β, variance ×50 | **6.49** [6.04, 6.94] | **0%** | **0%** |
| Static, variance ×50 | Never returns at the run-mean level | **0%** | **0%** |
| AEWMA raw β, SD ×50 (cross-reading) | **4.76** [4.17, 5.35] | **97.35%** (1,947/2,000) | **96.74%** |
| AEWMA normalized β, SD ×50 (cross-reading) | **7.78** [7.30, 8.26] | **0%** | **0%** |
| Static, SD ×50 (cross-reading) | Never returns at the run-mean level | **81.95%** (1,639/2,000) | **89.90%** |

All recovery means/CIs, FPR numerators, and horizon stake values shown above match the official cell CSV. The paper reports **4.7 ± 0.8 rounds**, CI **[4.5, 4.9]**. Only the *cross-reading* raw-β recovery mean is close; its SD is **2.95**, rather than **0.8**, and its economic outcome is catastrophically different under the frozen **assumed** repeated-slashing policy.

**Important interpretation:** Recovery of the trust score is **not** restoration of stake. The gap is a valid and consequential observation *under slashing assumption A-15*, but must never be represented as a verified property of the authors' smart-contract implementation. The report explicitly discloses the assumption and does not hide the 96.74% stake loss. That is appropriate.

The static baseline is nonrepresentative under the selected constant θ: consensus collapses to node 0, which never receives an adverse trust flag as sole consensus member; it is misleading to interpret the static FPR of 0% in the variance reading as evidence of sound multi-oracle consensus. The reported node-0 exception and static degeneracy are rightly visible.

**Paper comparison:** At round 119, static mean trust is approximately **0.722 (variance)** or **0.336 (SD)**, against the paper's approximate **0.22** and the slashing boundary **τ=0.4**. Thus the paper's below-threshold statement occurs only under the alternative SD reading in this reproduction; even there its numerical mean is materially higher.

**Recovery evidence limitation:** The full per-round mean trust and per-node recovery distributions in the report are project-derived from raw records; their corresponding arrays have not been submitted. The official cells do verify their aggregate recovery statistics, within-node summary fields, and flags; they do **not** independently establish every round of the displayed trust curves. This is not a blocker for the numerical milestone.

## 4. E4: substantive results

Official E4 grid: 20 β levels × 5 γ levels × 2 β semantics × 2 γ semantics = **400** AEWMA grid cells (50 runs each), plus 40 TtD-only and 10 static-reference cells. All **400** reported FPR grid entries were independently cross-checked against their corresponding CSV rows. The corresponding official FPR and TtD values at 5× SD are:

| β setting | γ mode | Mean FPR, 5× SD | Detection time, rounds | Note |
|---|---|---:|---:|---|
| Raw β = 0.2 | std | **0%** | **1.00** | No low-β FPR rise |
| Raw β = 1.0 | std | **2%** | **1.01** | 1/50 flagged-run equivalents |
| Raw β = 1.2 | std | **12%** | **1.57** | Not the paper's specified β |
| Raw β = 1.6 | std | **38%** | **2.00** | High β does *not* universally suppress flags |
| Raw β = 2.0 | std | **68%** | **2.00** | Reverse of expected high-β ordering |
| Normalized β* = 0.2 | std | **100%** | **3.00** | Elevated false positives |
| Normalized β* = 1.0 | std | **76%** | **12.79** | Not a safe low-FPR zone |
| Normalized β* = 1.6 | std | **0%** | **19.79** | Suppression with latency |
| Normalized β* = 2.0 | std | **0%** | **24.33** | Suppression with large latency |

The entire **variance ×γ** FPR grid is zero across both β semantics. These findings match the official CSV and the published paper's stated directional claims **do not hold jointly under a single frozen interpretation**. The meaning of the β* horizontal axis is not interchangeable with unnormalized raw β; the report keeps them separate.

The E4 grid has **12,121 pooled flagged-honest observations** under SD ×γ: **2,975 raw and 9,146 normalized**. These are **arithmetically equivalent to 175 and 538 full-set flagged runs**, respectively, if all-or-nothing holds. This independently reconciles the report's **713** flagged-run count, but **does not alone prove every flagged *round* used an attackers-only consensus**. The claim that all 713 affected runs had attacker-only capture comes from project-generated replay evidence not included here and remains independently unconfirmed. Keep the explicit label `PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED`.

E4's 10 static-reference cells all show baseline degeneracy in **50/50 runs** and mean singleton consensus for **~94.77% of rounds**. All **1,600 E4 paired-FPR rows** classify improvement as `UNDEFINED_ZERO_COMPARATOR`; that is mathematically correct given the zero static FPR. None should be translated into a numeric “99% reduction.” All **800 paired TtD rows** are complete-comparable, according to the uploaded official table.

**Why E4 β=1.0 gives a 2% FPR whereas E2 β=1.0 gave 6%**: E4 has 50 trials/cell, E2 has 100. The two percentages do not represent the same number of sampled seeds and are not necessarily contradictory. The project's claim of seed-by-seed cross-phase equality for the first 50 seeds is attested in its logs but is not independently checkable from aggregate CSVs alone.

## 5. Statistical and methodological cautions

1. **Bounded outcome, unbounded Student-t CI.** The pre-registered t-CI formula has been applied correctly, but **1 E3 cell and 9 E4 cells** have FPR bounds below 0% or above 100%. For example, E4 raw β=1.0 at 5× SD gives 2% with a frozen t interval **[−2.02%, 6.02%]**. Do not describe a negative bound as a possible FPR. Retain the frozen intervals for transparent reproducibility, but add an explicit note and a *separately labelled post-hoc, run-cluster-aware bounded interval* before using those cells in publication-level inferential claims. For the all-or-nothing outcome with one affected run of 50, an illustrative exact binomial 95% interval is **[0.05%, 10.65%]**. This is **supplementary, not a replacement for the registered estimator**.
2. **A zero from 50 runs is not proof of zero population FPR.** For 0/50 affected runs, the two-sided exact binomial 95% upper endpoint is **7.11%**; for 0/100, **3.62%**. These intervals concern the probability of a run being affected under a binary-run interpretation, not 850 or 2,000 independent oracle outcomes. Avoid false precision and treating correlated nodes as independent trials.
3. **Multiplicity:** The E4 report compares many correlated β×γ cells (shared seeds) without a multiplicity-adjusted discovery procedure. Treat the curve's qualitative pattern as descriptive/exploratory even though its grid was frozen before execution. Avoid a sweeping claim of statistical significance at every cell.
4. **Slashing-rule dependence:** 96.74% honest stake loss is meaningful *only under frozen policy A-15*. E3's alternative λ=1 and slash-once rows are useful preregistered sensitivities; do not conflate one policy with the published protocol.
5. **Graph degeneracy and attacker IDs:** Static outcomes are heavily affected by the frozen constant θ and lowest-index greedy tie-breaking; neither is established as the paper authors' exact setting.
6. **Paper figures:** Approximate visual values (e.g. trust dipping to ~0.08, static to ~0.22) are not equally precise as tabular statistics. Preserve “approximate, visually read” qualifiers.
7. **Derived mechanism:** The asserted 713 captured E4 runs and precise E3 per-round trust/stake profiles require `phase4_evidence/derived/` or raw representative trajectories for independent mechanistic inspection; this is **not** a Phase 5 execution blocker but is an open evidence limitation.

No error was found requiring the simulation engine, assumptions, seed stream, metrics, or frozen experiment registry to change. **Do not retune β, γ, θ, attack magnitude, or recovery criteria in response to these outputs.**

## 6. Phase 3 response and errata

`PHASE3_REVIEW_RESPONSE.md` properly acknowledges the independent reviews and preserves the limitation that mechanism replays were project-generated. Its corresponding `PHASE3_RESULTS_ERRATA.md` explicitly corrects several overclaims. In particular, the earlier “all honest nodes flagged in the same first flag round” statement is withdrawn for **61 of 1,148** affected E2 runs; **1,087** satisfy it in the first flagged round. The corrected statement is that across all 1,148 flagged E2 runs, the project reports attackers-only consensus on every round with an honest flag. The original Phase 3 paper comparison remains unchanged. This handling is scientifically appropriate, subject to the same independent raw-replay limitation.

The earlier highest-ID adversary assignment is identified correctly as **frozen reproduction assumption A-28**, not a paper-published default. No Phase 3 rerun or post-outcome parameter adaptation is indicated in the supplied documents.

## 7. Release and preservation

**Current Phase 4 status:** official summaries complete and version A1 verified by the project's logs; Phase 4 evidence may be finalized. **Phase 5 is not currently approved**, so its runner should continue to refuse E5/E6 until its own release approval and clean-commit check.

- Create a `PHASE4_REVIEW_RESPONSE.md` responding to this review. Reference the approved main results, disclosed limits, and the CI caveat. An erratum to report wording is appropriate if needed; **do not alter the official A1 CSVs or old logs.**
- Preserve the Phase 4 official outputs, the two hash manifests, raw files, per-seed provenance, scripts, logs, and review response under a new committed evidence index. Never rewrite earlier freeze logs or run records.
- The report states that the Phase 4 raw archive presently has **only one copy on the Mac**. This is a genuine recoverability risk. An independently stored, checksummed copy is strongly recommended; if deferred, transparently record the accepted risk and protect the existing source/archive from mutation. Do not misstate this as verified off-device backup.
- Freeze the Phase 4 closing commit, update tests for the new approval state *without weakening fail-closed checks*, authorize **only `phase5`**, then run `python -m experiments.published.release_check --stage phase5`. **Run nothing unless it returns READY with a clean worktree.**
- Frozen registry expectation for next stage: **E5 = 120 cells / 6,000 runs; E6 = 27 cells / 2,700 runs**, **147 cells / 8,700 runs total**. Check these live against frozen registry before executing. Keep β×γ readings, graph degeneracy, attacker identity, coordinate attacks, and sample sizes separate.
- After the E5/E6 runs, validate every seed and invariant, build official A1 summaries, rerun/verify, preserve raw archives, produce a `PHASE5_RESULTS.md`, and **STOP for independent review**. Do not start Phase 6 or new diagnostic tuning automatically.

## 8. Final decision

**PASS — Phase 4 E3/E4 official numerical milestone.** The uploaded official tables, statistical aggregates and the detailed report are mutually consistent within the available evidence. The negative reproduction conclusion is supported under the stated frozen protocol. The nonblocking items are (i) bounded-proportion CI interpretation, (ii) independent verification of project-derived mechanism/curves, (iii) clearly differentiated paper vs reproduction assumptions, and (iv) single-location raw archive risk.

**Authorize preparation for Phase 5; execution is conditional on the separate committed `phase5` approval and `release_check=READY`.**

### Audit artifacts

- `phase4_independent_audit.py`: independent checks of all official table hashes, cells, confidence intervals, grouping, denominators, paired comparisons, graph and scoring-window consistency.
- `phase4_report_reconcile.py`: check all 400 E4 grid values and selected E3/E4 report tables directly against official CSV values.
- `PHASE4_OFFICIAL_AUDIT_CHECKS.txt`: output summary of 25,704 checks, zero failures.
- `PHASE4_REPORT_RECONCILIATION.txt`: 636 comparisons, zero errors.
