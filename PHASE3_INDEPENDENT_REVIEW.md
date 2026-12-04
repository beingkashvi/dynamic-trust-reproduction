# Phase 3 — Independent review of official E1, E2, and A29 outputs (R3)

**Decision: PASS for the preregistered Phase 3 numerical/reporting milestone; qualified approval to proceed with Phase 4 under a separate release gate.** This is **not** a finding that Table 4 of the published paper has been replicated, nor an independent certification of all 52,190 underlying raw trials. The paper's main E1/E2 numerical claims were **not reproduced under these frozen assumptions**. The mechanism claim (consensus capture) is plausible and reported with detailed trace evidence, but its causal per-run assertion still awaits independent inspection of the `phase3_evidence/mechanism/` files or a small sample of original raw records and traces.

**Reference:** Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, *Cluster Computing* 29:725 (2026), DOI 10.1007/s10586-026-06529-4, published PDF SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.

## 1. Scope and limitations of independent verification

The review used the uploaded `PHASE3_RESULTS.md`, `README`, release/verification/rerun/test logs, the complete **13 official CSV tables and three `summary_manifest.json` manifests**, the previously uploaded frozen experiment registry (`EXPERIMENT_REGISTRY.json`), and the published-paper baseline. The CSVs are summaries: **no 52,190 original compressed raw trial records, full repository, mechanism output directory, or A29 exact-solver certificates were provided**. Thus the independent reviewer could test the internal consistency, provenance of the uploaded CSVs, and numerical calculations from aggregate data, but could not rerun the stochastic engine, independently verify individual record replay, reproduce the mechanism's MIS membership from raw data, or independently validate exact MIS certificates.

The analysis code hash and PDF hash were compared against the manifests; a manifest flag asserting PDF verification or replay success should not be mistaken for a fresh execution of those checks in the reviewer's machine. The `pytest_final.txt` log reports **462 passed**, 0 failed; this was not an independent `pytest` run of the entire repository.

## 2. Independent audit of official artifacts: PASS

The companion audit script is `phase3_official_independent_checks.py`; its output is `PHASE3_OFFICIAL_AUDIT_CHECKS.txt`.

* **All 13 official CSV files exactly match their corresponding SHA-256 checksums** recorded in the three manifests. Uploaded filename suffixes `(1)` were mapped back to the canonical manifest names; no table was omitted.
* All **524 expected registry cell IDs** are present once each, with the registered trial counts: **E1 31 cells/3,100 trials; E2 490/49,000; A29 3/90; total 52,190**. No unregistered or missing cell appears in the uploaded official tables. Every cell declares `trials_found == trials_expected`, an official validated status, and the expected PDF/source/analysis/registry identifiers.
* Each of the corresponding graph-degeneracy table rows matches its parent cell's graph fields for all cells; all are present.
* Recomputed the reported **mean FPR from pooled unique honest flags and honest denominators in every one of 524 cells**; all agree to numerical precision. Recomputed every defined E1/E2/A29 FPR and fresh-TtD 95% t-confidence interval using `scipy.stats.t.ppf(0.975,n-1)` from reported `n`, mean, and sample SD; max discrepancy was below `5 × 10⁻¹³`.
* Checked all **72 E1 and 1,200 E2 paired-FPR table rows** against their corresponding cell-level AEWMA/static means, paired differences, matched trial counts and percentage-improvement formula when defined. All agree.
* Primary scoring windows are exactly one per cell: E1 **31 primary + 93 secondary** scoring-window rows; E2 **490 primary + 2,090 secondary**; A29 **3 primary + 9 secondary**. Primary FPR agrees with cell-level FPR, and scoring sensitivities have not been counted as additional independent trials.
* Examined paired TtD statuses: E1 **28 COMPLETE_COMPARABLE, 4 CONDITIONAL_NON_COMPARABLE, 4 NOT_COMPARABLE** (36 rows including strict eligibility alternatives); E2 **272, 48, 40**, respectively (360 rows). Complete-case mean comparisons agree with parent cell results. The undefined/censored cases have not been silently assigned paper-style reductions.
* Manifests report **all 52,190 records validated and replayed**. These are statements attested by the submitted manifests; the original records were unavailable here for a fresh replay.
* The official outputs report source hash `56302724...9839`, analysis hash `ba3f93a4...8254`, and run commit `211f483...c54`; the manifests truthfully show `generation_context.git.dirty=true` at analysis time, while the Phase 3 report states raw runs themselves were performed from the clean commit. Two uncommitted approval-test edits at analysis time are disclosed and do not appear in the hashed source/analysis code. Preserve that disclosure.

### 2.1 Independent numerical checks: primary E1

| Method | Official TtD mean ± sample SD | Official 95% CI | Detected / eligible | FPR |
|---|---:|---:|---:|---:|
| AEWMA, raw β | 1.000 ± 0.000 | [1.000, 1.000] | 300 / 300 | 0% |
| AEWMA, normalized β | 12.030 ± 0.107 | approximately [12.009, 12.051] | 300 / 300 | 0% |
| Static | 8.037 ± 0.133 | approximately [8.010, 8.063] | 300 / 300 | 0% |

The published paper reports AEWMA **1.7 ± 0.5** and static **8.5 ± 0.6** rounds. Neither AEWMA interpretation reproduces the paper's mean. The official paired TtD reduction is **87.56%** for raw β and **−49.7%** for normalized β. These percentages are mathematically consistent but critically sensitive to how the paper's ambiguous β normalization is interpreted. All 300 attacker detections per primary cell were eligible and uncensored, so these particular comparisons do not depend on a censoring convention.

### 2.2 Independent numerical checks: primary E2, 5× volatility

| Reading | Method | Ever-flagged unique honest nodes / pooled denominator | Per-trial FPR mean ± sample SD | Official 95% t-CI |
|---|---|---:|---:|---:|
| **SD × 5 (paper's section-specific textual anchor)** | AEWMA raw β | **102 / 1,700** | **6.00% ± 23.87%** | [1.26%, 10.74%] |
| SD × 5 | AEWMA normalized β | **1,258 / 1,700** | **74.00% ± 44.08%** | [65.25%, 82.75%] |
| SD × 5 | Static | **0 / 1,700** | **0.00% ± 0.00%** | [0%, 0%] |
| **Variance × 5 (cross-reading)** | AEWMA raw β / normalized β / static | **0 / 1,700 each** | 0% | [0%, 0%] |

Published Table 4 gives static **6.9% ± 8.5%** and AEWMA **0.06% ± 0.59%**. The claimed **99% relative FPR reduction** is *undefined*, not 0% or a negative percentage, in these primary cells because the static comparator's FPR is zero. Under the paper's SD textual reading, AEWMA has *more* false positives than static. Under the alternate variance reading, all methods have 0%, which also fails to reproduce the published two-arm pattern.

**Statistical unit:** Each Monte Carlo run is the unit, not each of the 1,700 pooled honest-oracle observations. The official FPR SDs indicate an all-or-none pattern: raw β affects 6/100 trials (all 17 honest nodes in those trials), and normalized β affects 74/100 trials. Exact two-sided binomial 95% intervals for the affected-run fractions are approximately **[2.23%, 12.60%]** and **[64.27%, 82.26%]**. Those are *additional, reviewer-derived intervals* for the frequency of affected runs, not replacements for the frozen per-run t-CIs or statements about the paper's metric. The six discordant paired trials in the raw-vs-static comparison have two-sided exact sign-test p=0.03125 unadjusted. Multiplicity and highly skewed 0/100 outcomes caution against overclaiming generic significance across the full grid.

### 2.3 Mandatory sensitivity and diagnostic interpretation

The static baseline's primary consensus is a **single oracle, node 0, for about 94.8% of all rounds**; all primary static runs show the specified graph-degeneracy sentinel. Thus its 0% FPR under post-switch volatility does not demonstrate a generally robust independent multi-oracle consensus. Attacker-ID sensitivities are decisive: when oracle 0 is malicious, the static baseline has **100% honest FPR and 0% attacker detection**. For random attacker identities, node 0 was malicious in 19/100 runs and the static FPR was 19%.

A **self-excluded-average sensitivity** has a static E2 FPR of **5.88235%** in an SD×5 cell; that lies in the paper's static CI, but **its paired AEWMA result does not match the paper**. This is a changed trust-averaging assumption, not a paper-primary success. Do not hide this exception when stating that no registered *pair* reproduced Table 4. Other sensitivity cells such as longer exposure can have near-100% static FPR, consistent with accumulation of Eq. 2. Primary assumptions must remain frozen and prominent.

The E2 normalized-β changes the effective β dramatically and produces α values much lower than the raw-β profile; the large E1/E2 differences are therefore not evidence of a random coding instability, but sensitivity to a paper ambiguity. This is an interpretation, not proof that either mode is the authors' intended one.

## 3. A29 greedy versus exact MIS: numerical check PASS, proof scope narrow

The three A29 official cells each contain 30 trials × 140 rounds = **4,200 audited rounds**, and report exactly 4,200 exact-solver-certified rounds in each scenario:

| Scenario | Same greedy/exact size | Size mismatches | Different member sets, including same-size alternatives |
|---|---:|---:|---:|
| AEWMA raw β — **named/paper-aligned audit** | **4,200 / 4,200** | 0 | 23 |
| AEWMA normalized β — additional audit | **4,200 / 4,200** | 0 | 0 |
| Static — additional audit | **4,197 / 4,200** | **3** | 45 |

These values were checked against uploaded official cells and their checksums. **Equal size is not identical membership**, so the named result should be described as *cardinality-optimal on the 4,200 recorded states in this one scenario*, not as globally optimal greedy MIS for arbitrary graphs. The 3 static mismatches also demonstrate why the paper's claim cannot be generalized across methods/graphs. Exact-solver certificates were not attached, so I did not independently inspect their graphs or reproduce optimization.

## 4. Assessment of consensus-capture mechanism: PARTIALLY SUPPORTED

The official E2 summaries establish an unusual **all-or-none honest-flag pattern**. Across 310 AEWMA E2 cells, the implied number of affected trials is **1,148**, and their FPR SD is exactly consistent with per-trial FPR taking only values 0% or 100% (checked for every AEWMA cell). This independently supports the report's *aggregate* statement that no AEWMA trial has an intermediate **ever-flagged percentage**. The official tables alone do **not** establish that every honest oracle was flagged *simultaneously in the same round*, or that attackers belonged to the MIS at the flagging instant. The report says these were separately verified from all raw records and registered-seed replays, and provides detailed examples, but the `phase3_evidence/mechanism/` data, selected raw records, and relevant traces were **not included** with the official tables.

The proposed mechanism is technically plausible: under the frozen θ=3·μ_d, high honest-pair disagreement makes the honest conflict subgraph dense; identical attacker reports have low mutual edge weights, causing minimum-degree greedy MIS to prefer the attacker coalition, shifting the consensus toward y+δ. **Treat “consensus capture caused all 1,148 false-flag runs” as an *author-supported, not independently verified* mechanistic finding** until those source records are inspected. It does not undermine the independently established aggregate E1/E2 mismatch.

**Requested compact mechanism packet (rather than the full ~218 MB archive):** `phase3_evidence/mechanism/`, seed 9 (raw β SD×5 flagged), seed 0 (normalized β SD×5 flagged), at least one unflagged matched seed, associated report matrices or full per-round traces including selected MIS members, honest/attacker flag arrays and consensus, and the script/log generating mechanism tables. Preserve frozen hashes and raw provenance. This is a request to *corroborate an explanatory claim*, not permission to alter experiments or tune θ/β.

## 5. Integrity and preservation follow-up (nonblocking for the numerical milestone)

* The raw archive named in the README, `/Users/kashvi/Desktop/dtd_snapshots/phase3_journal_R2_20261105/journal_R2.tar`, is reported with SHA256 `812064c9...b07`. **Its bytes were not uploaded**. Keep it read-only, create an additional copy on an independent disk or storage service, and run SHA-256 after copying. A sole copy on the same machine is a single point of failure.
* Ensure `reports/published/PHASE3_RESULTS.md`, logs, plots, manifests and exact generated analysis version are committed or snapshotted under a new review-referenced commit. Do **not** alter original raw results to do so. Keep the at-analysis dirty-test state disclosed; this is not evidence of dirty raw runs.
* The `RELEASE_RECORD.md` says A29 and summaries were pending because it is a **point-in-time document** from before those steps; later current manifests and official outputs demonstrate the subsequent completion. Preserve the record, do not rewrite its history.
* The report's 95% t-CIs are arithmetically correct but may be poor small-sample approximations to all-or-none FPR at extremes. Preserve the frozen primary estimator while discussing exact/binomial or cluster-bootstrap intervals as explicitly labelled post-hoc robustness summaries, if desired.
* Continue to label synthetic price truth and unreported paper protocol choices as assumptions. No agreement/disagreement here establishes that the authors' undocumented setup is wrong.

## 6. Verdict and next-stage release gate

**Phase 3 numerical results, registered comparisons, official-table reproducibility, and A29 summary: APPROVED.** The lack of agreement with Table 4 is a **valid negative reproduction finding under the preregistered setup**, not an automatic implementation failure. No retuning or retroactive alteration is authorized. There is no demonstrated numerical error in the uploaded official tables.

**Consensus-capture causal explanation: CONDITIONAL, pending selected mechanism/raw evidence.** This is an evidentiary limit, not a reason to re-run E1/E2 or hold up unrelated E3/E4 work.

**Phase 4:** It is reasonable to proceed after a *separate, explicit Phase 4 release*: archive/commit the accepted Phase 3 evidence, ensure the Phase 4 cells and no other stage are approved, execute the existing release check for `phase4` and obtain `READY`. Do not simply leave the Phase 3 approval as unrestricted authorization. Execute E3/E4 strictly from their already-frozen registry entries and stop for a new independent review. Record all results including those conflicting with the published paper. Provide the mechanism packet before claiming the Phase 3 mechanism was independently verified, preferably before the final Phase 8 report.

**Do not claim:** (a) faithful recovery of the published Table 4 quantitative results; (b) that the paper has been disproved; (c) globally optimal greedy MIS from A29; (d) independent validation of mechanism per-seed causation or full raw replay without the original records.

---

**Created by:** independent evidence review. **Checks:** `/mnt/data/PHASE3_OFFICIAL_AUDIT_CHECKS.txt`; source audit script `/mnt/data/phase3_official_independent_checks.py`. All three are available as review artifacts. This report is not itself a new simulation or an experimental protocol revision.
