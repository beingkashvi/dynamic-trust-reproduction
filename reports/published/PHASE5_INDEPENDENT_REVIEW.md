# Phase 5 — Independent review R5

**Project:** simulation-only reproduction of Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, *Cluster Computing* 29:725 (2026), DOI 10.1007/s10586-026-06529-4.  
**Reference:** published journal PDF, SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.  
**Review:** E5 scalability and E6 coordinated attacks; analysis version **A1**, frozen registry v2.  
**Decision:** **PASS — Phase 5 numerical milestone accepted.** Phase 6 mathematical audit is authorized *after* Phase 5 is closed and its separate release safeguards are fulfilled. **Do not start Phase 6 until then.**

## 1. Evidence examined and boundary of this review

Received `PHASE5_RESULTS.md`, `PHASE4_REVIEW_RESPONSE.md`, `PHASE4_RESULTS_ERRATA.md`, `RAW_ARCHIVE_STATUS.md`, the Phase 5 evidence README, E5/E6 official cell, graph, paired-FPR, paired-TtD and scoring-window CSVs, their two `summary_manifest.json` files, `published_target_comparison.csv`, `release_check_phase5.txt`, `phase5_complete_check.txt`, and the three subsequently provided `phase5_verify.log`, `phase5_rerun.log` and `pytest_final(2).txt` files. Checked journal PDF Sect. 7.4 on page 14 and the preregistered Phase 6 plan.

This is an **independent analysis of supplied aggregate data**, *not* an independent rerun of the Python repository or 8,700 raw trial records. All replay, test, release and raw-archive statements in project logs remain **project attestations**. Unuploaded `phase5_evidence/derived/` timing and consensus-capture files, run-level capture identities, exact MIS solver certificates and original raw records were not checked here. Do not attribute those checks to the independent reviewer.

## 2. Integrity and independently verified numerical results

| Check | Result | Basis |
|---|---:|---|
| E5 | 120 registered cells; 6,000 records | CSV rows, counts and E5 manifest |
| E6 | 27 registered cells; 2,700 records | CSV rows, counts and E6 manifest |
| Official CSV hashes | **10/10 match** | Independently computed SHA-256 against each manifest |
| Official code and registry identity | Consistent across E5/E6 | Checked source, analysis, registry, PDF and Git manifest fields |
| Aggregate validation | **15,824 checks; 0 failures** | Separate audit script and detailed output |
| Student-t intervals | **1,419 recomputations consistent** | Reported n, SD and mean; no raw observations supplied |
| Report appendix | All 147 cells reconciled | Cell IDs, rounded TtD/FPR, and flag numerators/denominators |
| Paper-target comparison CSV | 41 rows reconciled | Mean, SD, CI and sample size traced to official cells |
| Paired FPR/TtD tables | Pairing populations, means, statuses and reduction arithmetic consistent | Independent aggregate joins; paired CI variance *not* reproducible without per-seed observations |
| Scoring-window rows | Consistent | Exactly one primary row per cell, no sensitivity window counted as additional independent trials |
| Regression suite | **462 passed** | Submitted `pytest_final(2).txt`; not independently run |
| Official verification and same-version reruns | E5/E6 verified; both reruns said `identical` | Submitted logs; not independently executed |

All 8,700 records reportedly have frozen raw-source hash `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839` and the clean execution commit `e5e63b24ae3e83a84b75b7bc7e5522835c3ac1ae`. The reports and manifests carry analysis hash `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254`. The **logs and manifests attest** exhaustive seed replay (6,000 + 2,700), but those replays were not rerun here.

### E5: TtD independently reconciled (50 runs per cell)

| Oracles | Attackers | AEWMA raw β | AEWMA normalized β | Static | Paper AEWMA |
|---:|---:|---:|---:|---:|---:|
| 10 | 2 | 1.00 | 14.65 | 8.05 | 1.0 |
| 20 | 3 | 1.00 | 12.03 | 8.02 | 1.8 |
| 50 | 8 | 1.00 | 12.00 | 8.01 | 1.7 |
| 100 | 15 | 1.00 | 12.00 | 8.02 | 1.9 |

The claim of fast, largely scale-insensitive detection is **directionally** supported for raw β, but the numerical paper values for N = 20, 50 and 100 are not reproduced. Normalized β is much slower. The specified integer counts produce **20% attackers at N = 10** and **16% at N = 50**, rather than an exactly constant 15%; this discrepancy is preregistered and explicitly disclosed. The floor-rounding sensitivities are not paper-primary results.

### E5: primary 5× standard-deviation FPR independently reconciled

| Oracles | Raw β | Normalized β | Static | Paper |
|---:|---:|---:|---:|---|
| 10 | **66%** (264/400) | **64%** (256/400) | **0%** | AEWMA <0.15%; static 5.4–8.7% |
| 20 | **2%** (17/850) | **76%** (646/850) | **0%** | Same claimed bounds |
| 50 | **0%** (0/2100) | **96%** (2016/2100) | **0%** | Same claimed bounds |
| 100 | **0%** (0/4250) | **98%** (4165/4250) | **0%** | AEWMA 0.12% at N=100; static 5.4–8.7% |

All primary 5× **variance** cells have 0 flagged honest nodes. Those results **do not establish** the claimed 99%-style relative FPR advantage: zero versus zero is not a positive reduction, and the 320 E5 paired FPR rows correctly mark `UNDEFINED_ZERO_COMPARATOR`. Moreover, a zero in 50 runs does not prove that the chance of an affected run is zero: the two-sided exact 95% upper bound for 0/50 is **7.11%**. Pooled oracle denominators should not be treated as independent binomial observations because flagging is clustered by run.

The 338 flagged E5-run equivalents are arithmetically consistent with official numerators divided by the honest nodes per run. This **does not independently verify** that all flagged rounds had attackers-only consensus. The latter requires the unuploaded derived replay or raw traces; retain the label `PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED`.

### E6: primary TtD and identity effects (100 runs per cell)

| Coordinated attackers | AEWMA raw β | AEWMA normalized β | Static | Paper AEWMA; static |
|---:|---:|---:|---:|---|
| 3 of 20 | 1.00 | 12.03 | 8.04 | 1.7; 8.4 |
| 5 of 20 | 1.78 | 14.96 | 8.04 | 2.0; static value not provided individually |
| 7 of 20 | 2.00 | 16.00 | 8.03 | 2.0; 10.7 |

At 7 attackers, raw β achieves `(8.03 - 2.00)/8.03 = 75.1%` faster detection than static, *not* the paper's approximately 81%. Normalized β is around **99.2% slower than static**. Static TtD remains near 8 rounds rather than degrading from 8.4 to 10.7 as the paper states. The paper's TtD narrative is therefore reproduced **in part** for raw β, not jointly with the E5 FPR narrative.

The E6 graph/identity sensitivities independently confirm static ever-flagged honest FPR:

| Attackers | Highest IDs | Random IDs | Lowest IDs |
|---:|---:|---:|---:|
| 3 | 0% | 19% | 100% |
| 5 | 0% | 29% | 100% |
| 7 | 0% | 42% | 100% |

The graph tables show all primary static runs meet the declared baseline-degeneracy sentinel and static consensus is a singleton for about 94.8% of rounds. These findings warn against treating static's low FPR in the highest-ID configuration as evidence of robust multi-oracle consensus. The E6 paired-TtD statuses correctly restrict unconditional percentage reductions to `COMPLETE_COMPARABLE` runs; censored identity sensitivities must not silently contribute to a headline improvement.

## 3. Statistical, mechanistic and performance qualifications

1. **Bounds:** Five E5 cells have *primary ever-FPR* Student-t confidence intervals outside the valid percentage range 0–100%. The intervals were computed correctly as frozen, but must be accompanied by a visible interpretation caveat and separately labeled bounded run-level intervals. Across **all** primary-window percentage metrics, six distinct E5 cells have at least one unbounded t-interval; the sixth is a secondary metric (`end_pct`) in `E5-ba4f26d737`. The report's “five cells” statement is accurate when scoped specifically to *ever-FPR*, but not all measured percentages. This is a precision clarification, **not a numerical bug**.
2. **Multiplicity and dependence:** E5 and E6 contain many related configurations, shared seeds and highly clustered binary outcomes. The interval recalculations do not establish adjusted significance; no sweeping statistical superiority should be inferred from isolated cells. Exact run-level intervals are supplementary; they do not retroactively replace preregistered t-intervals.
3. **Captured-consensus mechanism:** The mechanism explanation involving attackers-only sets and minimum-degree graph selection is compatible with the aggregates, but the 338-run statement and network-size capture argument remain **project-generated** without independent round-level replay in this review. The N-dependent degree rule should remain labeled a *hypothesis* where applicable, not a proven explanation of every outcome.
4. **Measured computational scaling:** The identity `N(N−1)/2 = 4,950` for N=100 is independently verified, and the journal explicitly states O(N²) edge updates. The report's per-run times, log-log slope, 88% greedy-MIS share and component microprofile depend on a separate project-generated timing measurement; no raw timing CSV/profile was provided for independent recalculation. Small-range empirical slope near 1.0 does **not** prove O(N) asymptotic complexity or contradict the pairwise O(N²) operation count. Report CPU and on-chain gas separately.
5. **Exact MIS:** No Phase 5 exact-MIS test was registered at the larger N, so don't generalize the Phase 3 N=20 A29 cardinality audit to N=50/100. This does **not** make the registered Phase 5 trial set incomplete.
6. **Paper underspecification:** θ, attack placement/identity, integer attacker counts, β meaning, report stream, and FPR window were not fully specified by the authors. The frozen assumptions are transparent but not proof that this simulation matches the authors' private setup. Likewise, this is synthetic-ground-truth *simulation-only* work; Solidity and gas replication remain deferred.
7. **Preservation:** The Phase 5 raw archive and working trials are reportedly read-only but reside only on one physical Mac. An additional checksummed **off-device** copy is strongly recommended. The deferred backup risk is disclosed, rather than silently assumed solved. The raw archive path in the project report is not accessible to this reviewer and could not be restored independently.

## 4. Release decision and next mandatory steps

### Decision: PASS with nonblocking qualifications

No aggregate numerical, manifest-integrity, paired-comparison, or report-reconciliation defect was found that requires modifying E5/E6, rerunning a cell, or changing the preregistered protocol. The journal's E5 FPR superiority is **not reproduced**; portions of E6 raw-β detection are close to the paper. This is a valid negative/mixed reproduction result under the stated simulation assumptions, **not a universal refutation** of the paper.

**Phase 6 can begin only after the following release work**; the review is not permission to bypass execution gates:

1. Write `reports/published/PHASE5_REVIEW_RESPONSE.md` addressing each finding and qualification, including report precision (“five ever-FPR cells” versus “six across all percentage metrics”), the derived capture and timing evidence limits, and the single-device archive risk. Retain original A1 official tables and prior reports unchanged; use an erratum if wording needs revision.
2. Commit the accepted Phase 5 report, official summaries, manifests, review response, evidence index and approval-state test updates on `published-reproduction`. Record the closing SHA without rewriting historical run commits.
3. Inspect the **frozen Phase 6 plan** and journal theorem statements rather than copying conclusions from older preprint-era theory files. Phase 6 is an analytic/theorem review; do not reinterpret experimental assumptions to force a theorem to hold.
4. Authorize **only `phase6`** in `APPROVALS.json`; preserve the Phase 5 authorization in Git history. Keep negative tests ensuring malformed or unauthorized stages are rejected. Run the full suite, commit changes, demand a clean worktree and run `python -m experiments.published.release_check --stage phase6` where the tool supports this stage. If the release script does not support Phase 6, document that and obtain an explicit, versioned *theory-stage* gate rather than silently weakening the interlock.
5. Independently re-derive and test **Definition 4 / Eq. 3, Properties 1–3 / Eqs. 6–8, Theorems 1–4 / Eqs. 14–18, Proposition 1**, and complexity/space claims. Use the **published journal** formulation for Theorem 4: `ceil(log(K*epsilon/(S_pre*E0))/log(1-alpha_base))`. Distinguish stated theorem, missing assumptions, proof validity, direct deterministic counterexample, and Monte Carlo observation; preserve counterexamples.
6. Produce `PHASE6_THEORY.md`, `THEOREM_VERDICT_MATRIX.csv`, reproducible deterministic proof/counterexample scripts and test output, with a clear verdict for each item. **STOP for independent review before Phase 7 or Phase 8.** Do not run E5/E6 again and do not change results to achieve agreement.

## 5. Review deliverables and reproducibility

- `PHASE5_INDEPENDENT_REVIEW.md`: this report.
- `PHASE5_OFFICIAL_AUDIT_CHECKS.txt`: independently computed 15,824 aggregate checks, primary numbers, confidence-interval exceptions and status distributions.
- `phase5_independent_audit.py`: the reproducible auditor, restricted to uploaded official CSVs and manifests (requires Python + SciPy).
- **Machine limitation:** because the raw archive and generating repository were not uploaded, all replay/test/derived mechanism/timing claims beyond aggregate consistency are identified as project-reported. An official manifest's `PASS` is an attestation, not a substitute for an independent replay.
