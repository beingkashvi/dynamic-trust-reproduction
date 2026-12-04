# Phase 5 results: E5 scalability and E6 coordinated attacks

**Paper:** Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, Cluster Computing (2026) 29:725. PDF SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.
**Status:** complete, stopped for independent review. Phase 6 has not started.
**Analysis version:** A1. Tables are generated from the hash-checked official outputs by `scripts/phase5_write_results.py`. Items from `phase5_evidence/derived/` are labelled DERIVED and are not official tables.

## 1. Summary

**The paper's E5 false-positive claims were not reproduced. Its E5 and E6 detection claims were reproduced only in part, and mainly under raw β.** E6 under raw β is the closest agreement in this reproduction so far, for AEWMA only.

| Paper claim | Paper | Raw β | Normalized β | Static |
|---|---|---|---|---|
| E5 TtD, N = 10 / 20 / 50 / 100 | 1.0 / 1.8 / 1.7 / 1.9 | 1.00 / 1.00 / 1.00 / 1.00 | 14.65 / 12.03 / 12.00 / 12.00 | 8.05 / 8.02 / 8.01 / 8.01 (paper gives no E5 static TtD) |
| E5 FPR at 5×, SD reading | AEWMA < 0.15% at every N; static 5.4–8.7% | **66% / 2% / 0% / 0%** | **64% / 76% / 96% / 98%** | 0% at every N |
| E5 FPR at 5×, variance reading | As above | 0% at every N | 0% at every N | 0% at every N |
| E6 TtD, \|A\| = 3 / 5 / 7 | AEWMA 1.7 / 2.0 / 2.0; static 8.4 to 10.7 | 1.00 / 1.78 / 2.00 | 12.03 / 14.96 / 16.00 | 8.04 / 8.04 / 8.03 |
| Reduction at \|A\| = 7 | 81% | 75.1% | −99.2% (slower than static) | – |

The main findings are:

1. **Raw-β detection doesn't change with N, in line with the paper's claim, but at 1.00 rather than about 1.8.** Under normalized β, TtD follows the attacker fraction rather than N: 14.65 at N = 10, where 2 attackers make 20%, and 12.0 elsewhere.
2. **FPR moves in opposite directions with N under the SD reading.** Raw β falls from 66% to 0%. Normalized β rises from 64% to 98%. Static is 0% throughout, against the paper's 5.4–8.7%.
3. **A false-positive claim of "well below static" can't hold where static is 0%.** All 320 E5 paired improvements are `UNDEFINED_ZERO_COMPARATOR`.
4. **All 338 flagged E5 runs follow the attackers-only pattern seen in E2 and E4** (PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED). With a single attacker at N = 10 there are no honest flags under either β reading, which is what the degree rule in Sec. 3.5 implies.
5. **Static is flat in E6, contrary to the paper.** TtD stays near 8.03 as |A| rises. In the identity-stress cells, a run flags honest nodes exactly when node 0 is an attacker, so random-ID FPR rises to 19%, 29% and 42%, and low-ID FPR is 100% with 0% detection.
6. **Pairwise-update counts are exactly as the paper states** (4,950 at N = 100). Measured time over N = 10–100 grows about linearly for AEWMA, and **greedy MIS, not edge updates, takes 88% of AEWMA round time at N = 100**.

These results describe this implementation under its frozen assumptions, with synthetic ground truth. They do not show the paper is wrong: θ, the integer attacker counts, the slashing rule and other details are unstated or assumed.

No parameter, formula, seed, metric or registry entry changed after earlier results were seen. Agreement with the paper was not a criterion for any choice.

## 2. Execution and integrity

| Item | Result |
|---|---|
| Phase 4 closing commit | `307c069cd7eb17403064ff497d2919cbeec36ce5` |
| Approval commit, and the commit of every record | `e5e63b24ae3e83a84b75b7bc7e5522835c3ac1ae` |
| Approved stage | `phase5` only; earlier stages are refused |
| Release check | READY, 11 of 11 checks, clean tree (`logs/release_check_phase5.txt`) |
| Registered runs | 147 cells, 8,700 records: E5 120 / 6,000; E6 27 / 2,700. Frozen JSON equals the live registry for these cells |
| Provenance check | 0 problems; every record has the frozen source hash, commit `e5e63b2` and `git_dirty_at_run: false` |
| Raw source hash | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839`, unchanged |
| Analysis hash | `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254`, unchanged |
| Seed replay | Every seed of every cell replayed and matched: 6,000 + 2,700 = 8,700 |
| Official summaries | E5 and E6 under `--analysis-version A1`, built on a clean tree; `--verify` passed for each |
| Same-version rerun | Each reported `identical`; all official file hashes unchanged |
| Full test suite | 462 passed, 0 failed (`logs/pytest_final.txt`) |

**These are project-reported.** No reviewer has rerun them.

Cells that repeat a Phase 3 design match it seed by seed (DERIVED, project-generated):

{{T:cross_phase}}

**Departures to review:**

- **New run folder:** `results/published/journal_R2_phase5`, so earlier read-only folders aren't touched.
- **Replay beyond the default:** every seed was replayed.
- **Plan items not run or only partly met:**
  - **Exact MIS at other N:** E5 and E6 have no registered exact-MIS audit, so greedy optimality is only audited at N = 20 (A29).
  - **Component timing:** not in the runner. Sec. 5 uses a separate post-hoc profile.
  - **Deliverable name:** this report replaces the plan's `PHASE5_E5_E6.md`.
- **Backups:** the Phase 5 archive has one copy on this Mac (Sec. 9).

## 3. E5: scalability

**Design:** N ∈ {10, 20, 50, 100} at |A|/N ≈ 0.15, 50 runs per cell. The paper doesn't give integer attacker counts: half-up rounding gives 2, 3, 8, 15 (A-19, primary), floor rounding at N = 10 and 50 gives 1 and 7 (sensitivity), and N = 40 and 60 are an extension outside the headline table. TtD uses the E1 design without volatility. FPR uses volatility on honest reports at [100, 139] with γ = 5.

### 3.1 Detection time

{{T:e5_ttd}}

No attacker is pre-flagged or censored in any E5 cell. All paired TtD rows (96) are `COMPLETE_COMPARABLE`.

![E5 TtD and FPR against N](phase5_evidence/figures/fig_E5_scaling_ttd_fpr.png)

### 3.2 False positives at 5×, SD reading (textual anchor)

"Post-hoc exact" is a supplementary interval on the chance of a run having any honest flag. It does not replace the registered t-interval, and the pooled denominators are not independent trials.

{{T:e5_fpr_std}}

### 3.3 False positives at 5×, variance reading (cross-reading)

{{T:e5_fpr_variance}}

**A zero is not proof of zero.** With 0 of 50 affected runs, the exact 95% upper limit on the chance of a run being affected is 7.11%.

### 3.4 Attacker state

Mean ever-flagged %, with pooled flags over pooled denominators:

{{T:e5_states}}

All honest flags in the primary cells occur with active attackers under the SD reading. Dormant and no-attacker cells have none, at any N, for any method.

### 3.5 Why FPR moves with N

**Audit: PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED.** Replays of registered seeds, each required to equal its stored record (`derived/E5_capture_audit_summary.txt`):

| Result, E5 AEWMA active-attacker FPR cells | Count |
|---|---|
| Runs with an honest flag in the primary window | 338 |
| Of those: every honest-flag round has an attackers-only set | 338 |
| Of those: all honest nodes flagged in the first flag round | 338 |
| Of those: consensus error at first flag within 0.5 of +3 | 338 |
| Runs with an attacker in the set and no honest flag | 65 |
| Of those: runs with an attackers-only round | 0 |

So attacker presence is again not sufficient. This describes this configuration only, not the authors' implementation.

**DERIVED, a degree rule for the frozen tie-break, with highest-ID attackers.** Identical attackers have no edges with each other once their mutual weights fall below θ, so each has degree up to N − |A|. Greedy selects them first only if **every** honest node has a strictly higher degree, which means each honest node may miss at most |A| − 2 edges to other honest nodes:

| N, \|A\| | Honest neighbours | May miss at most | Share needed | Raw β | Normalized β |
|---|---|---|---|---|---|
| 10, 1 | 8 | Impossible: attacker's degree 9 is the maximum, and ties go to honest nodes | – | 0% | 0% |
| 10, 2 | 7 | 0 | 100% | 66% | 64% |
| 20, 3 | 16 | 1 | 94% | 2% | 76% |
| 40, 6 | 33 | 4 | 88% | 0% | 84% |
| 50, 7 | 42 | 5 | 88% | 0% | 96% |
| 50, 8 | 41 | 6 | 85% | 0% | 96% |
| 60, 9 | 50 | 7 | 86% | 0% | 94% |
| 100, 15 | 84 | 13 | 85% | 0% | 98% |

**HYPOTHESIS, not separately tested.**

- **Raw β:** α ≈ 0.38 keeps individual honest weights noisy. As N grows, more nodes must all clear a high neighbour share at once, which noisy weights rarely do, so capture vanishes.
- **Normalized β:** α ≈ 0.035 makes weights rise smoothly and reach the same side of θ together late in the event. That fits first flags at rounds 125–139 under normalized β, and larger N doesn't hinder it.
- **N = 10:** only 28 honest pairs have to be above θ at once, which is achievable even with noisy weights.

### 3.6 Graph degeneracy

{{T:e5_graph}}

All static runs are degenerate at baseline at every N, with node 0 alone in the consensus set for 93–96% of rounds. **Static's 0% FPR is therefore not evidence of sound multi-oracle consensus.** It depends on the frozen θ = 3μ_d and lowest-index tie-breaking, neither established as the authors' setting. E5 has no identity-stress cells, so static's node-0 dependence at other N is not measured directly.

### 3.7 Rounding sensitivity (A-19)

{{T:e5_sensitivity}}

Floor rounding matters at N = 10: one attacker has no coalition and raises α. At N = 50, 7 versus 8 attackers changes little.

### 3.8 Extension: N = 40 and 60

**EXTENSION, outside the paper's headline table.**

{{T:e5_extension}}

## 4. E6: coordinated attackers

**Design:** N = 20, |A| ∈ {3, 5, 7}, attack from round 100, no volatility, 100 runs. Primary cells use highest-ID attackers (A-28, our frozen assumption). Random and lowest IDs are sensitivities.

### 4.1 Primary

{{T:e6_primary}}

![E6 TtD against attackers](phase5_evidence/figures/fig_E6_coordinated_ttd.png)

Paired comparisons, same reports:

{{T:e6_paired}}

### 4.2 σ, α and consensus membership

{{T:e6_params}}

The paper says σ_t rises and α_t "decreases slightly" with |A|. Both hold: under raw β, α goes from 0.386 to 0.329. Raw β crosses the flag threshold at α ≈ 0.35 (Phase 3 D1, E4 D6): 0.348 at |A| = 5 gives the mixed 1.78, and 0.329 at |A| = 7 gives 2.00.

### 4.3 Attacker identity

{{T:e6_identity}}

- **Static:** across all random-ID and low-ID cells, a run has honest flags if and only if node 0 is an attacker. Random IDs give node 0 as an attacker in 19, 29 and 42 of 100 runs, matching FPR of 19%, 29% and 42%. Low IDs give 100% FPR and 0% detection at every |A|, with first flags at round 107. Censoring is high in those cells, so the static TtD means cover only the complete runs.
- **AEWMA:** identity barely changes TtD here, and no honest flags occur without volatility.
- **Paired status:** of 36 paired TtD rows, 12 are complete, 12 conditional and 12 not comparable. No reduction is reported for the last two groups.

**Not a Byzantine-tolerance result.** Detection at |A| = 7 (35%) under raw β doesn't establish tolerance of coalitions in general. E6 has no volatility, and Phase 3 and E5 show attacker coalitions can capture the consensus set under volatility in this setup.

## 5. Computational scaling

The paper claims O(N²) per round because of pairwise updates, with 4,950 updates at N = 100. The count N(N − 1)/2 is exact.

**Official run timing,** from `timing.csv`, including metrics and gzip writes, single process on an Apple M2 with 8 GB:

{{T:timing_official}}

**Component profile.** DERIVED, post-hoc, not official: 5 registered seeds, E5 TtD design, one warm-up pass then 3 timed passes, 140 rounds. Timing wrappers add small overhead. See `derived/timing_environment.json`.

{{T:timing_profile}}

![Round time against N](phase5_evidence/figures/fig_timing_vs_N.png)

Log-log slopes across N = 10–100:

{{T:timing_slopes}}

**Reading these results:**

- **The measured slope is not a complexity result.** AEWMA whole-round slope is about 1.0 and static about 0.3, below 2. Over this small range, vectorized NumPy and constant per-round overhead hide the N² growth. Nothing here contradicts the O(N²) operation count, and it doesn't verify asymptotic behaviour either.
- **Edge updates aren't the main cost in this implementation.** Greedy MIS takes 88% of AEWMA round time at N = 100, against about 2% for edge updates. Its slope is the steepest, about 1.2.
- **The two methods differ because of their graphs.** Static's complete graph ends greedy after one pick, while AEWMA's sparse graph needs many.
- **Scope:** this is greedy only. Exact MIS isn't timed at any N in this phase. Hardware, and the implementation language, set these absolute times, and they say nothing about on-chain cost.

## 6. Comparison with the published values

`phase5_evidence/published_target_comparison.csv` holds every comparison.

| Claim | Paper | Ours | Same metric? | Status |
|---|---|---|---|---|
| TtD N = 10 | 1.0 ± 0.0 | Raw 1.00 ± 0.00; normalized 14.65 ± 0.38 | Yes, with A-19's 2 attackers; integer unknown | Raw matches |
| TtD N = 20 | 1.8 ± 0.4 | Raw 1.00 ± 0.00; normalized 12.03 ± 0.10 | Yes | Not reproduced |
| TtD N = 50 | 1.7 ± 0.5 | Raw 1.00 ± 0.00; normalized 12.00 ± 0.00 | Yes | Not reproduced |
| TtD N = 100 | 1.9 ± 0.3 | Raw 1.00 ± 0.00; normalized 12.00 ± 0.00 | Yes | Not reproduced |
| Mean TtD ≤ 1.9 at every N | Yes | Raw yes; normalized no | Yes | Raw holds |
| Detection independent of scale | Yes | Raw yes; normalized yes at fixed fraction | Yes | Holds at fixed attacker fraction |
| AEWMA FPR at 5× < 0.15% | Every N | SD: raw 66, 2, 0, 0%; normalized 64, 76, 96, 98%. Variance: 0% | Assumed: A-14, A-12, A-13 | SD: no. Variance: consistent, but no flag occurs |
| AEWMA FPR at N = 100 | 0.12% | SD: raw 0%; normalized 98%. Variance: 0% | Assumed | Not reproduced |
| Static FPR at 5× | 5.4–8.7% | 0% at every N, both readings | Assumed | Not reproduced |
| O(N²) from pairwise updates; 4,950 at N = 100 | Yes | Count exact; greedy MIS dominates measured time | Count yes; time no | Count holds |
| E6 AEWMA \|A\| = 3 | 1.7 ± 0.5 | Raw 1.00 ± 0.00; normalized 12.03 ± 0.11 | Yes | Not reproduced |
| E6 AEWMA \|A\| = 5 | 2.0 | Raw 1.78 ± 0.21; normalized 14.96 ± 0.09 | Yes | Raw close, not equal |
| E6 AEWMA \|A\| = 7 | 2.0 | Raw 2.00 ± 0.00; normalized 16.00 ± 0.00 | Yes | **Raw matches** |
| E6 static \|A\| = 3 → 7 | 8.4 → 10.7 | 8.04 → 8.03 | Yes | Not reproduced; flat |
| Reduction at \|A\| = 7 | 81% | Raw 75.1%; normalized −99.2% | Yes, DERIVED | Not reproduced |
| Detection within 2 rounds at \|A\| = 7 | Yes | Raw yes; normalized no | Yes | Raw holds |

**Arithmetic on the paper's values (DERIVED):** 0.12% at N = 100 equals about 5 honest flags across the 4,250 pooled node-runs, which implies some partial flagging. All 338 flagged runs here flag every honest node, so that pattern never occurs in E5.

## 7. Discrepancies and their explanations

Labels are as before: **EVIDENCED** (validated records or project replays), **DERIVED** (calculated, not separately simulated), **HYPOTHESIS** (consistent, untested) and **UNRESOLVED**. No hypothesis was tested by changing a parameter.

### D1. E5 TtD: 1.00 against 1.7–1.9

- **EVIDENCED.** Raw α at round 100 is 0.364–0.386 at all primary N, above the flag threshold of about 0.351, so all attackers cross in round 1.
- **HYPOTHESIS.** The paper's configuration may sit nearer the threshold. Phase 4's raw β = 1.2 observation gave 1.59. Nothing is adopted from that.
- **UNRESOLVED.** Why the paper's N = 10 alone is 1.0. Its attacker count there isn't stated, and in this reproduction both 1 and 2 attackers give 1.00 under raw β.

### D2. E5 FPR: AEWMA

- **EVIDENCED (project-generated).** Attackers-only rounds in every flag round.
- **DERIVED and HYPOTHESIS.** Sec. 3.5.
- **HYPOTHESIS.** A larger θ or non-identical attacker reports would change the rule, as Phase 3 showed for θ at N = 20. E5 has no θ or attack-noise factor.
- **UNRESOLVED.** Whether the paper's setup has this failure mode at all.

### D3. E5 FPR: static, 0% against 5.4–8.7%

- **EVIDENCED.** The 40-round exposure leaves honest weight below the flag threshold, as Phase 3 D3 showed at N = 20. This holds at every N here, because C_t = {0} makes each node's weight a single pair's.
- **HYPOTHESIS.** The paper's exposure or graph may differ. Unresolved, as in Phase 3.

### D4. E6 static: flat against 8.4 → 10.7

- **DERIVED and EVIDENCED.** With C_t = {0}, an attacker's average weight is its weight to node 0, growing by about δ per round whatever |A| is. Eq. 2 has no volatility term, and TtD stays at 8.03–8.04.
- **UNRESOLVED.** The paper attributes the rise to "the volatility normalization", which Eq. 2 doesn't contain (A-27, recorded as not identifiable). A non-degenerate consensus set could produce a dependence on |A|, but this is untested.

### D5. E6 raw β: 1.00 / 1.78 / 2.00 against 1.7 / 2.0 / 2.0

- **EVIDENCED.** The shape agrees at |A| = 5 and 7, driven by α falling past about 0.35.
- **HYPOTHESIS.** The paper's curve looks like ours shifted to reach the threshold at a smaller |A|. This fits D1, and doesn't identify a cause. **Agreement at |A| = 7 alone doesn't validate the raw-β reading:** the same reading's E5 and E2 FPR results disagree with the paper.

## 8. Limitations and unresolved assumptions

| ID | Assumption | Effect seen here |
|---|---|---|
| A-01 | β raw vs normalized | Decisive: E5 and E6 TtD differ by about 10 rounds; FPR moves in opposite directions with N |
| A-03 | γ on SD vs variance | Decisive: all FPR is 0% under variance |
| A-04 | θ = 3μ_d, unspecified in the paper, provisional | Sets the capture condition and static degeneracy. **E5 and E6 have no θ factor** |
| A-05 | Greedy, lowest-index ties | Sets who wins degree ties, and the rule in Sec. 3.5 |
| A-10 | Exact y + δ attacks | Creates the coalition |
| A-11 | Synthetic truth | Not a historical-data reproduction |
| A-12, A-13, A-31 | FPR window, active attackers, inherited E2 design | FPR occurs only with active attackers |
| A-15 | Slashing rule | All stake figures hold only under this assumption, and it is not a property of the authors' contract |
| A-19 | Integer attacker counts | Large at N = 10 |
| A-27 | Static "volatility normalization" | Can't be identified; see D4 |
| A-28 | Highest-ID attackers | Strong effect on static; no E5 identity cells |

**Statistical limits:**

- **Bounded outcomes.** Frozen t-intervals are correct as registered but can leave 0–100%. **A negative bound is not a possible FPR.** Five cells do so here, with supplementary post-hoc intervals below.
- **Run-level clustering.** Flags are all-or-none per run, so pooled denominators are not independent trials.
- **Sample size.** E5 uses 50 runs per cell, so a zero still allows up to 7.11% of runs at the exact 95% limit.
- **Multiplicity.** E5 and E6 compare many correlated cells on shared seeds without adjustment. Patterns across N and |A| are descriptive.
- **Zero comparator.** All 320 E5 improvement ratios are undefined and aren't reported as reductions.

{{T:bounded}}

**Other limits:**

- **Project-generated evidence.** The audit, degree checks, timing profile, seed agreement and all replays come from this project's code and have not been independently executed.
- **Stake figures** depend on A-15.
- **Full traces are limited** to 2 seeds of primary cells.
- **Timing** covers one machine and one small range, under an implementation not optimized for this.
- **Exact MIS** is not audited outside N = 20.
- **Paper values** in E5 and E6 are stated in text. Implementation details aren't given, and the authors' code wasn't consulted.
- **Not a full reproduction:** simulation only, no Solidity.
- **Phase 6 not started.**

## 9. Evidence

Under `reports/published/phase5_evidence/`; see its `README.md` for hashes and the archive location. Backup status for all three archives is in `reports/published/RAW_ARCHIVE_STATUS.md`. **The Phase 5 archive has one copy on this Mac; further backups were deferred by the user.**

| Item | Path |
|---|---|
| Official tables and manifests | `official/` |
| Published-target comparison | `published_target_comparison.csv` |
| Release, validation, verify and rerun logs; test results | `logs/` |
| DERIVED evidence | `derived/` |
| Figures | `figures/` |
| Sample traces | `sample_traces/` |
| Frozen configuration | `frozen_config_hashes.txt` |
| Generators | `reports/published/scripts/phase5_*` |

## Appendix: all E5 and E6 cells

C/P/N = runs complete / partial censored / none eligible. FPR columns use each cell's primary window. Only PRIMARY-BY-PROVENANCE cells are primary. In E5, dormant and no-attacker cells also carry the MANDATORY-ALTERNATIVE label, shown in the official tables. EXTENSION cells are outside the paper's headline table. The official CSVs hold every column.

{{T:appendix_e5}}

{{T:appendix_e6}}
