# Phase 8 — Independent scientific reproduction review (aggregate-evidence pass; final gate pending)

**Review date:** 7 November 2026  
**Paper:** Ababneh et al., *Dynamic Trust Decay: Adaptive Profiling Mechanism for Blockchain Oracles*, *Cluster Computing* 29:725 (2026)  
**Reviewer status:** **CONDITIONAL PASS on supplied tables, comparison mapping and scientific reporting; HOLD on final project acceptance** pending the Phase 8 post-commit logs, raw evidence access and final-version provenance.  
**Scope:** Simulation-only, synthetic historical-price surrogate. Phase 7's Solidity/gas aspects are explicitly out of scope.

## 1. Evidence actually available

I inspected the submitted `FINAL_REPRODUCTION_REPORT.md`, `FINAL_REPRODUCIBILITY_AUDIT.md`, `FINAL_ASSUMPTION_AND_LIMITATION_REGISTER.md`, `FINAL_EVIDENCE_INDEX.md`, both final CSVs, 11 Phase 8 code/test files, the published journal PDF, the 7 official manifests, the registered configuration JSON, and all 32 official E1/E2/E3/E4/E5/E6/A29 CSVs that were mounted from this conversation. I did **not** receive or execute Phase 8 post-commit release/test logs, the 88,390 individual compressed raw-trial records, the three complete raw archives, `recomputed_cells.csv`, the four Phase 8 figures, or the fresh Phase 8 closing commit. No final-stage Git tree was accessible for independent inspection.

The user indicated that additional logs were being supplied, but **no new Phase 8 log attachment was visible or mountable in the current message** when this review was prepared. Earlier Phase 6 logs cannot establish Phase 8's final state. Do not mistake the project-reported log contents quoted in a Markdown report for an independently inspected original log.

## 2. Independently performed checks

The attached `phase8_independent_final_audit.py` is my read-only Python checker; `PHASE8_INDEPENDENT_AUDIT_CHECKS.txt` is the execution result. It imports no module from `final_published/`, `experiments/`, or the frozen `dtd/` package; `scipy` is used only for an independent Student-t reference distribution.

**32,676 checks passed, 0 failed** on the supplied aggregate data and code artifact hashes. Specifically:

| Domain | Independent finding |
|---|---|
| Paper identity | The supplied journal PDF matches pinned SHA-256 `7d9b05be…7de` |
| Registry | The provided 1,171-cell registry matches its pinned SHA-256; cell IDs are unique |
| Official manifests | Seven experiment manifests pass validation, carry matching frozen hashes and have their own bytes cross-checked against the final evidence index |
| Official CSVs | **32 of 32** CSVs match their manifest byte hashes |
| Registered coverage | Exactly **1,171 official cells**, each with its registered method, labels, trial count and zero missing seeds reported |
| Reported trial totals | **88,390** across the seven experiment groups; this is a verified *sum of official table counts*, not an independent raw-trial count |
| Aggregate arithmetic | Run counts, primary-window ever/end/node-round FPR means, honest-node pooled denominators, symmetric Student-t CIs, and other cell-level relationships reconcile |
| Statistical formulas | Student-t confidence intervals were independently reconstructed using SciPy; an additional 42 Clopper–Pearson reference evaluations matched SciPy |
| Final comparison table | **110 rows**, with the stated five verdict categories summing correctly; the individual TtD, FPR, recovery, paired reduction, E4 range and A29 audit claims checked against corresponding official CSVs |
| Phase 6 carry-forward | Final matrix has 65 entries, including 34 mathematical-claim rows. Each math verdict matches the finalized Phase 6 matrix, with the declared terminology conversion of `COUNTEREXAMPLE FOUND` to `THEOREM COUNTEREXAMPLE` |
| Evidence index | All five submitted primary final deliverables and all eleven submitted Phase 8 code/test files match their SHA-256 entries in the Phase 8 evidence index |

The output includes per-category check totals. This is a consistency and reproducibility-of-aggregates audit, **not** proof that the experimental code produced every raw record correctly.

### Independently validated breakdown

| Experiment | Registered cells | Reported records | Official tables |
|---|---:|---:|---:|
| E1 | 31 | 3,100 | 5 |
| E2 | 490 | 49,000 | 5 |
| A29 | 3 | 90 | 3 |
| E3 | 50 | 5,000 | 4 |
| E4 | 450 | 22,500 | 5 |
| E5 | 120 | 6,000 | 5 |
| E6 | 27 | 2,700 | 5 |
| **Total** | **1,171** | **88,390** | **32** |

The report's five comparison-verdict counts are correct at the **row** level: 60 DOES NOT REPRODUCE, 18 APPROXIMATES, 16 AMBIGUOUS/NOT IDENTIFIABLE, 11 MATCHES, and 5 DIRECTION ONLY. They should not be treated as 110 independent experiments or independent statistical hypotheses.

### Confidence interval boundary count

The **18 out-of-range primary-window ever-FPR Student-t intervals** are independently verified: E2 **3**, E3 **1**, E4 **9**, E5 **5**, E1/E6 **0**. The three E2 cells are alternative/sensitivity settings, not primary cells. The registered t-intervals are left unchanged; bounded run-level exact intervals are appropriately identified as supplementary, and pooled honest-node observations are not treated as independent trials.

## 3. Scientific reading of the paper and report

The journal's Table 4 reports static TtD 8.5 ± 0.6 [8.4, 8.6], AEWMA TtD 1.7 ± 0.5 [1.6, 1.8], static FPR 6.9% ± 8.5% [5.2%, 8.6%] and AEWMA FPR 0.06% ± 0.59% [0.0%, 0.2%]. I confirmed these entries in the supplied published PDF.

The project-reported primary E1 results, independently matched to the official CSV, are static **8.037** rounds, AEWMA raw-β **1.000**, and AEWMA normalized-β **12.030**. E2 primary 5×-SD FPR is static **0%**, AEWMA raw-β **6%**, normalized-β **74%**. Hence the table's joint result is **not reproduced** under the frozen protocol. The report does not retune β, γ or θ to hide this result.

The statements that E5's SD-reading false-positive advantage is not reproduced and that E6's raw-β detection agrees at seven attackers are also consistent with the supplied official results. The Phase 6 theorem verdicts are carried through unchanged; a failed general theorem is not incorrectly presented as proof that the authors' numerical run was wrong.

I endorse the report's **scope-qualified** scientific conclusion: the protocol reproduces equations and algorithmic components under stated choices, but fails to reproduce most headline numbers and omits Solidity/gas. The label "faithfully implemented" must always be qualified by the frozen assumptions and synthetic data, rather than interpreted as source-code equivalence with the authors' unavailable implementation.

## 4. Code and reproducibility review

The new `final_published/` code is isolated from the frozen engine as intended. The aggregate comparison logic explicitly uses eligible-attacker set equality when pairing detection-delay seeds; zero-comparator FPR improvement is represented as undefined; the comparison builder cites source tables; the theory and final stage gates preserve a separate fail-closed simulation runner.

The new statistics implementation's Student-t and Clopper–Pearson formulas agree with SciPy on tested reference values. The final comparison builder emits run-level means and clearly distinguishes secondary windows and descriptive grids.

**Important evidence boundary:** `cleanroom_tables.py` imports the project's **frozen summarizer and verifier**. Thus, regenerating all 32 tables byte-identically is valuable preservation evidence, but the clean-room table regeneration is not an independent mathematical implementation of the summarizer. The separate Phase 8 `aggregate.py` is logically independent of that summarizer, but was authored by the same project. Without raw archives, I cannot verify its reported 86,550 checks, its first 1,146 failed checks and corrections, its 86 overlap pairs/4,530 shared seed records, or the 1,171 seed replays.

The final-stage runtime guard checks only stage approval and the gate record; it does not re-evaluate all 20 prerequisite checks each invocation. This is explicitly disclosed and is acceptable as a **point-in-time** pre-work gate, provided a post-commit clean-tree gate is captured for the actual handover SHA.

## 5. Findings and closure requirements

### R8-1 — Missing final Phase 8 provenance **[FINAL-APPROVAL BLOCKER]**

The supplied index explicitly says Phase 8 was uncommitted at its handover. The new final commit SHA, commit/tree cleanliness, versioned approval state, post-commit 20/20 final-stage gate log, simulation runner refusal, and full post-commit pytest log are not visible here. These must be supplied and matched to the reviewed files. Do not grant final release based solely on a READY result from the pre-work gate commit `57215dd…`.

### R8-2 — Raw-record and clean-room evidence not independently checked **[EVIDENCE LIMIT]**

The official CSV hashes and aggregations are verified. The 88,390 original compressed records and three archives are not mounted here. Consequently, the project-reported 86,550 independently recomputed statistics, 4,530 repeated-seed agreements, 1,171 simulation seed replays, byte-identical archive extraction and first 1,146 error corrections remain attestations. The independent-review packet should include the original logs and ideally sample raw records or a verified archive-access path. No official data should be changed to satisfy this request.

### R8-3 — Final completeness of the reporting packet **[HANDOVER REQUIREMENT]**

`FINAL_EXECUTIVE_SUMMARY.md`, `PHASE7_SCOPE_EXCLUSION.md`, `PHASE6_FINAL_CLOSURE.md`, the four output figures, final derived `recomputed_cells.csv`, the final release-gate record, and actual post-commit Phase 8 logs are not among the mounted final attachments. They are referenced by SHA-256 in the evidence index, but an index is not the artifact itself. For a full final approval, inspect these specific files or provide a self-contained ZIP.

### R8-4 — Scientific limitations to retain **[NONBLOCKING]**

Do not erase the distinctions between synthetic versus historical truth; variance versus SD γ; raw versus normalized β; preregistered versus post-hoc diagnostics; ever-flagged versus per-round FPR; static graph degeneracy under the frozen θ; consensus capture as project-generated replay; run-level sampling; greedy maximal versus exact maximum independent sets; and computation-time operation counts versus measured wall time or Solidity gas. The missing Phase 4/5 off-device backups remain a material reproducibility risk.

No new numerical defect was found in the **mounted official aggregate and final comparison files**. I have not independently certified the raw experiment execution.

## 6. Release decision

**Scientific/reporting pass at the aggregate level, but FINAL PHASE 8 REVIEW: CONDITIONAL / HOLD.**

Do not change or rerun Phases 1–6. Do not authorize Phase 7. Complete the evidence handover by attaching: the final Phase 8 commit SHA; a clean-tree log, full post-commit pytest result, final-stage gate and simulation-refusal logs, independent-aggregation log, clean-room/archive verification and table-regeneration logs, deterministic-rerun log, the executive summary and four figures. A compact ZIP of `phase8_evidence/logs/` plus the final commit metadata is preferable. Once these are available and consistent, the final verdict can be upgraded without repeating the 32,676 checked aggregate assertions.

**Independent audit script:** `phase8_independent_final_audit.py`  
**Audit results:** `PHASE8_INDEPENDENT_AUDIT_CHECKS.txt`  
**Original source files:** Mounted conversation attachments listed above.
