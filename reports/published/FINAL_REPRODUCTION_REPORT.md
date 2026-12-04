# Final reproduction report: Dynamic Trust Decay (Ababneh et al., 2026)

**Paper:** N. Ababneh, K. Almi'ani, A. K. Abasi, V. Kumar, *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, Cluster Computing 29:725 (2026), DOI 10.1007/s10586-026-06529-4. The reference PDF is `dynamic_trust_final_paper.pdf`, SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`, 17 pages.
**Status:** Phase 8 package, **awaiting final independent review**. Prepared 2026-11-07 on branch `published-reproduction`.
**Authority:** the published journal PDF only. The earlier preprint and the authors' repository (printed on pp. 10 and 16) were never consulted.
**Scope:** simulation only, with synthetic ground truth. Solidity and gas (Phase 7) are out of scope.

## 1. Executive summary

**The paper's headline quantitative results were not reproduced under this project's frozen, preregistered protocol, and its four theorems do not hold as stated.** Several qualitative claims hold under one reading of the paper's ambiguous parameters. No single reading reproduces the paper's results as a set.

| Question | Answer |
|---|---|
| Was the stated method implemented faithfully? | Yes, from the journal text: Eqs. 1, 2, 9–13, Algorithm 1 and greedy minimum-degree extraction. Unstated details are frozen as assumptions A-01 to A-33 before any experiment |
| Do the headline numbers agree? | **Mostly not.** Table 4 is not reproduced. E3 recovery matches only in mean, under one of four readings. E5 FPR is not reproduced. E6 AEWMA agrees under raw β at \|A\| = 5 and 7 |
| Do the qualitative claims hold? | **Partly, and only under particular readings.** AEWMA is faster than static under raw β (87.6% in E1), and AEWMA mean trust returns to its pre-crash level. The FPR advantage is **reversed** under the paper's "5× standard deviation" wording |
| Are the theorems valid? | Theorems 1–4, Definition 4's Eq. 3 and Properties 1–3 each have deterministic counterexamples as stated. Proposition 1, the Caro–Wei bound, the O(N²) operation count and Eq. 20's O(1) storage per edge are proven |
| Was the on-chain system reproduced? | **No. Out of scope.** Table 2 gas and the contract are not evaluated |

**Five findings matter most:**

1. **Two parameter readings that the paper does not settle decide most outcomes.**
   - **β (A-01).** Table 3's "β = 1.0" read as raw β gives E1 AEWMA TtD 1.00. Read as β* through Eq. 12 (effective β ≈ 19.9), it gives 12.03.
   - **γ (A-03).** The abstract says γ scales the standard deviation, while Eq. 5 and the E3 text say it scales the variance. Under the SD reading AEWMA flags 6% or 74% of honest nodes at 5×; under the variance reading it flags none.
2. **AEWMA's false positives come from consensus capture**, not from honest nodes drifting past τ. In every audited run with honest flags, each honest-flag round had a consensus set made only of attackers. The audits cover 1,148 E2 runs, 713 E4 runs and 338 E5 runs; this evidence is project-generated.
3. **The static comparator is degenerate under the frozen θ.** Its consensus set is node 0 alone in 94.8% of rounds. This makes static FPR 0% in the primary cells and its TtD flat with |A|, and it inverts the method when node 0 is an attacker.
4. **Trust recovery is not economic recovery.** Under SD × 50 with raw β, the only reading whose mean recovery matches the paper, AEWMA flags 97.35% of honest nodes during the crash. They lose 96.74% of stake by round 139 under the frozen slashing rule A-15.
5. **No theorem fully supports the reported behaviour.** Each of Theorems 1–4 fails as stated. **This does not by itself invalidate the authors' experiments.**

**Scope of these findings.** They describe this implementation under its frozen assumptions and synthetic data. They are **not a refutation of the authors' private configuration**, which the paper does not fully specify. A faithful negative reproduction is reported as such. No parameter was tuned toward the paper.

## 2. Paper objectives and claims

The paper proposes Adaptive EWMA (AEWMA) trust decay for blockchain oracles:

- **Edge update:** the weight is w ← (1 − α_t)w + α_t|x_i − x_j| (Eq. 9).
- **Adaptive rate:** α_t = α_base/(1 + βσ_t) shrinks under market volatility (Eqs. 10–12).
- **Trust:** S = exp(−w̄/K) is averaged over a consensus set chosen by greedy minimum-degree independent-set extraction on a conflict graph (Eq. 1, Sec. 4.3).
- **Slashing:** a node is slashed when S < τ (Eq. 13).

**What the paper claims:**

- **E1 (Table 4):** whitewashing detection in 1.7 ± 0.5 rounds against 8.5 ± 0.6 for a cumulative static baseline, about 80% faster.
- **E2 (Table 4):** false-positive suppression at 5× volatility, 0.06% against 6.9%.
- **E3:** recovery from a flash crash in 4.7 ± 0.8 rounds.
- **E4:** a β "safe zone".
- **E5:** scale-insensitive detection with FPR below 0.15%.
- **E6:** robustness to coordinated attackers.
- **Theory:** four theorems on convergence, bounded detection, FPR suppression and recovery.
- **On-chain:** a Solidity implementation with Table 2 gas costs.

`FINAL_CLAIM_VERDICT_MATRIX.csv` lists 31 empirical, implementation, data and on-chain claims and 34 mathematical rows, each with its page.

## 3. Reproduction scope

| In scope | Out of scope |
|---|---|
| All published equations and Algorithm 1 in Python/NumPy (Phase 1) | Solidity contract, Hardhat, gas (Table 2): **Phase 7 out of scope** (`PHASE7_SCOPE_EXCLUSION.md`) |
| E1–E6 with the published trial counts (100; 50 for E4 and E5), plus A29, a greedy-versus-exact audit (Phases 3–5) | Historical ETH/USD data: dates, cadence and preprocessing are unpublished, so **synthetic ground truth** is used (A-11) |
| Every published mathematical claim (Phase 6) | The authors' code: deliberately not consulted (A-20) |
| Cross-phase recomputation, comparison and clean-room checks (Phase 8) | Any experiment not preregistered in `EXPERIMENT_REGISTRY.json` |

## 4. Implemented methodology

- **Engine** (`dtd/journal_engine.py`, `dtd/journal_metrics.py`, `dtd/core.py`, `dtd/mis.py`):
  - Literal Eq. 2 cumulative static with K = 31.5, and Eq. 9 AEWMA with K = 1.19.
  - Population SD centred on the mean, Eq. 10.
  - Greedy minimum-degree extraction with lowest-index ties.
  - Strict S < τ, and Eq. 13 slashing.
  - Table 3 constants used exactly: N 20, |A| 3, α_base 0.8, β 1.0, τ 0.4, σ_noise 0.052, δ 3.0, attack from round 100, T 140.
- **Profiles.** Four journal profiles, crossing raw or normalized β with variance or SD γ, plus static on **identical report streams**, checked seed by seed.
- **Registry.** 1,171 frozen cells and 88,390 seed records (`EXPERIMENT_REGISTRY.json`, registry version 2). Each cell has a label: PRIMARY-BY-PROVENANCE, MANDATORY-ALTERNATIVE, SENSITIVITY, DIAGNOSTIC, EXTENSION, E4-GRID or AUDIT.
- **Metrics** (`PHASE2_PROTOCOL.md`):
  - **TtD** is inclusive, so detection in round 100 counts as 1. Pre-flagged attackers are never credited, and censored attackers are counted, never imputed.
  - **FPR (primary)** is distinct honest nodes ever flagged in the window over honest nodes. End-of-window and node-round FPR are reported separately.
  - **Recovery** is defined per run, per node, sustained and as a mean trajectory.
- **Statistics.** The run is the unit. Results are reported as mean and sample SD with a frozen Student-t 95% CI. Phase 8 adds Clopper–Pearson run-level intervals for the share of runs with any honest flag, as supplementary post-hoc intervals.
- **Integrity.**
  - **Gating.** Each stage was gated by an approval file and release checks.
  - **Provenance.** Each record carries the frozen source hash `563027245b71…`, the execution commit and `git_dirty_at_run: false`. Official tables are bound to analysis hash `ba3f93a4a343…`.
  - **Replay.** Every seed of every cell was replayed at execution time.

## 5. Frozen assumptions

The full set is in `FINAL_ASSUMPTION_AND_LIMITATION_REGISTER.md` and `ASSUMPTION_REGISTER.md`. The decisive ones are:

| ID | Choice | Why it matters |
|---|---|---|
| A-01 | β is run both raw and as β* | Changes TtD by about 11 rounds |
| A-03 | γ is run both on variance and on SD | Decides whether AEWMA has any false positives at 5× |
| A-04 | θ = 3μ_d (provisional; θ is not published) | Creates consensus capture and static degeneracy |
| A-12 / A-13 | E2 window [100, 139] with 3 active attackers | Decides static FPR |
| A-15 | λ = 1/K, repeated slashing, no removal | Sets every stake figure |
| A-28 | Attackers on the highest indices | Static inverts when node 0 is an attacker |

None of these was chosen by agreement with the paper.

## 6. Results by experiment

**How to read the tables.** Values are run means ± SD with the frozen t-CI, recomputed from raw records in Phase 8. The verdict column uses the plan's vocabulary: MATCHES, APPROXIMATES, DIRECTION ONLY, DOES NOT REPRODUCE, AMBIGUOUS/NOT IDENTIFIABLE. The full table, with configurations, denominators, exact intervals and source files, is `FINAL_COMPARISON_TABLES.csv` (110 rows).

**What the paper's values are.** All are explicitly published (Table 4 or text), confirmed against the PDF text layer (`phase8_evidence/derived/published_value_locations.txt`). Values read from figures are marked "approx.".

### 6.1 E1: whitewashing (Table 4; 100 runs; N = 20, |A| = 3)

| Quantity | Paper | AEWMA raw β | AEWMA normalized β | Static |
|---|---|---|---|---|
| TtD, rounds | AEWMA 1.7 ± 0.5 [1.6, 1.8]; static 8.5 ± 0.6 [8.4, 8.6] | 1.00 ± 0.00 [1.00, 1.00] | 12.03 ± 0.11 [12.01, 12.05] | 8.04 ± 0.13 [8.01, 8.06] |
| Reduction vs static | about 80% | 87.6% | −49.7% (slower) | – |
| Runs fully detected within 2 rounds | 95% | 100% | 0% | – |
| Verdict | | AEWMA value does not reproduce; reduction is direction only | Does not reproduce | Does not reproduce (close, intervals disjoint) |

**Why.** Under raw β, α at round 100 is 0.386. That is above the one-round threshold of about 0.351, so every attacker crosses τ immediately. Under normalized β, α is 0.036. Static detection takes about 8 rounds, because each attacker's weight to the single consensus node grows by δ = 3 per round toward K ln(1/τ) = 28.86.

### 6.2 E2: volatility and false positives (Table 4; 100 runs; 17 honest nodes)

| γ = 5 | Paper | AEWMA raw β | AEWMA normalized β | Static |
|---|---|---|---|---|
| SD × 5 (abstract wording) | AEWMA 0.06% ± 0.59% [0.0, 0.2]; static 6.9% ± 8.5% [5.2, 8.6] | 6.00% ± 23.87% [1.26, 10.74]; 6/100 runs affected, exact [2.23, 12.60] | 74.00% ± 44.08% [65.25, 82.75]; 74/100 runs, exact [64.27, 82.26] | 0.00%; 0/100 runs, exact upper limit 3.62% |
| variance × 5 (Eq. 5) | as above | 0.00% | 0.00% | 0.00% |
| 99% reduction | 99% | Undefined (static 0); AEWMA worse under SD | Undefined; AEWMA worse under SD | – |
| γ = 1 | about 0% for both | 0% | 0% | 0% |

- **Under SD × 5 the paper's ordering is reversed:** AEWMA flags more honest nodes than static.
- **Under variance × 5 all three methods are 0%.** AEWMA then lies inside the paper's interval with no flag at all, and the 99% reduction is undefined.
- **No registered cell reproduces both Table 4 FPR values together.**

### 6.3 E3: flash crash (100 runs; N = 20; no attackers; rounds 75–85)

| Quantity | Paper | var × 50 raw β | var × 50 normalized β | SD × 50 raw β | SD × 50 normalized β |
|---|---|---|---|---|---|
| Per-run recovery, rounds | 4.7 ± 0.8 [4.5, 4.9] | 3.14 ± 2.54 [2.64, 3.64] | 6.49 ± 2.27 [6.04, 6.94] | **4.76 ± 2.95 [4.17, 5.35]** | 7.78 ± 2.42 [7.30, 8.26] |
| Mean-trajectory recovery (Theorem 4 says ≤ 4) | – | 3 | 6 | 4 | 7 |
| AEWMA trust before the crash | about 0.94 | 0.955 | 0.955 | 0.955 | 0.955 |
| AEWMA trough, mean trust (Fig. 5 approx.) | about 0.08 | 0.728 | 0.808 | 0.153 | 0.668 |
| Honest nodes flagged during the crash | not reported | 0.25% | 0% | **97.35%** | 0% |
| Honest stake lost by round 139 (A-15) | not reported | 0.15% | 0% | **96.74%** | 0% |

| Static | Paper | variance × 50 | SD × 50 |
|---|---|---|---|
| Trust before the crash, round 74 | erodes to 0.85 | 0.878 | 0.878 |
| Trust after the crash, round 119 | 0.22 ± 0.03, below τ | 0.722 ± 0.014, **above τ** | 0.336 ± 0.035, below τ |
| Honest flagged in the crash; stake lost | "every honest node would be slashed" | 0%; 0% | 81.95% of node-runs; 89.90% |

**Only SD × 50 with raw β matches the mean recovery.** Its SD is 3.7 times the paper's, and it flags almost every honest node. The paper's stated variance reading makes static stay above τ, which contradicts the paper. AEWMA mean trust returns to its pre-crash level under all four profiles.

### 6.4 E4: β sensitivity (Fig. 6; 50 runs per cell; 400 AEWMA grid cells, 10 static and 40 detection)

| Paper claim | Raw-β axis, SD × γ | β* axis, SD × γ | Variance × γ, either axis |
|---|---|---|---|
| Safe zone at β ≈ 1.0 with rapid detection | 2% FPR, TtD 1.01 | 76% FPR, TtD 12.8 | 0%: no zone distinguished |
| Plateau β* ∈ [0.8, 1.3] | 0–14%, rising | 8–90% | 0% |
| β < 0.5 under-damped, elevated FPR | 0% | 68–100% (capture) | 0% |
| β > 1.5 suppresses FPR, slower detection | 38–68% | **0%, TtD 20–24** | 0% |

**The two axes give opposite FPR trends.** On the raw-β axis, FPR rises with β; on the β* axis, it falls. Only the β* axis under SD × γ shows the paper's high-β regime. No reading puts a safe zone at β ≈ 1.

### 6.5 E5: scalability (50 runs per cell; 2, 3, 8 and 15 attackers, A-19)

| N | Paper AEWMA TtD | Raw β | Normalized β | Static | FPR at 5× SD: raw / normalized / static | FPR at 5× variance |
|---|---|---|---|---|---|---|
| 10 | 1.0 ± 0.0 | **1.00** | 14.65 ± 0.38 | 8.05 | 66% / 64% / 0% | 0 / 0 / 0% |
| 20 | 1.8 ± 0.4 | 1.00 | 12.03 ± 0.10 | 8.02 | 2% / 76% / 0% | 0 / 0 / 0% |
| 50 | 1.7 ± 0.5 | 1.00 | 12.00 | 8.01 | 0% / 96% / 0% | 0 / 0 / 0% |
| 100 | 1.9 ± 0.3 | 1.00 | 12.00 | 8.01 | 0% / 98% / 0% | 0 / 0 / 0% |

**Paper values for comparison:** AEWMA FPR below 0.15% at every N (0.12% at N = 100), and static FPR of 5.4–8.7%.

- **Detection.** Raw-β detection doesn't depend on N, as the paper claims, but sits at 1.00. It matches the paper at N = 10 only.
- **False positives.** Under the SD reading, FPR moves in opposite directions with N for the two β readings. Static is 0% at every N, so all 320 E5 paired improvements are undefined.
- **Operation count.** The paper's 4,950 pairwise updates at N = 100 is exact.

### 6.6 E6: coordinated attackers (100 runs; N = 20; highest-ID attackers)

| \|A\| | Paper AEWMA | Raw β | Normalized β | Paper static | Static |
|---|---|---|---|---|---|
| 3 | 1.7 ± 0.5 | 1.00 | 12.03 | 8.4 | 8.04 |
| 5 | 2.0 | **1.78 ± 0.21** | 14.96 | – | 8.04 |
| 7 | 2.0 | **2.00** | 16.00 | 10.7 | 8.03 |
| Reduction at 7 | 81% | 75.1% | −99.3% | | |

- **AEWMA under raw β** is the closest agreement in the project. As |A| grows, σ_t rises and α_t falls past about 0.35, giving 1 → 1.78 → 2.
- **Static stays flat.** The consensus set is node 0, and Eq. 2 has no volatility term to produce the paper's rise from 8.4 to 10.7 (A-27, not identifiable).
- **Identity stress.** With random IDs, static flags every honest node in exactly the runs where node 0 is an attacker: 19, 29 and 42 runs out of 100. With low IDs it inverts, giving 100% FPR and 0% detection.

### 6.7 A29: greedy against exact independent sets (30 runs × 140 rounds per cell; no volatility; N = 20)

The exact solver certified every one of 4,200 rounds per cell.

| Profile | Greedy size equal to exact | Same size, different members |
|---|---|---|
| AEWMA raw β (named scenario) | 4,200 / 4,200 | 23 |
| AEWMA normalized β | 4,200 / 4,200 | 0 |
| Static | 4,197 / 4,200 | 45 |

**Greedy is cardinality-optimal on these recorded states.** It is not optimal on every static state, and equal size doesn't mean equal membership.

## 7. Cross-experiment synthesis

### A. Non-reproduction of published results

**The pattern across experiments:**

- **Nothing matches Table 4.** No registered cell reproduces it. A post-hoc scan of all 521 E1 and E2 cells found no AEWMA or static E1 cell inside the paper's intervals, and no E2 pair with both methods inside theirs.
- **Matches are isolated.** They occur under raw β only: E1 "within 2 rounds", E5 TtD at N = 10, E6 AEWMA at |A| = 7, and E6 at |A| = 5 approximately. The E2 1× zeros match under every reading.
- **One reading doesn't fit everything.** The raw-β reading that matches E6 disagrees with the paper on E2 and E5 false positives. Under the SD reading, the β* reading that reproduces E4's high-β regime gives E1 TtD 12.03.
- **No parameter was changed to improve agreement.** One post-hoc observation, raw β = 1.2 giving TtD 1.59 near the paper's 1.7, is reported as such and not adopted. At that β, FPR at 5× SD is 12%.

### B. Consensus capture

**What capture is.** Coordinated attackers send identical reports (A-10), so they have no conflict edges among themselves. Under SD × γ volatility, honest pairwise weights pass θ = 3μ_d and the honest conflict graph becomes dense. Greedy extraction then selects an attackers-only set, and every honest node is measured against the attackers and flagged together.

**Evidence, which is project-generated replay and not independent verification:**

- **E2:** in all 1,148 flagged AEWMA runs, every honest-flag round has an attackers-only set (errata 1–5 qualify the wording).
- **E4:** all 713 flagged runs show the same pattern.
- **E5:** all 338 flagged runs do too.

**Presence is not capture.** All 3,099 AEWMA E2 runs where an attacker was in the set without honest flags had mixed sets and no attackers-only round. Capture vanishes at θ ≥ 5μ_d, under the variance reading, and with dormant or absent attackers.

**Whether the authors' setup has this failure mode is unknown.**

### C. Static graph degeneracy

**What happens.** Under the shared θ = 3μ_d, cumulative weights pass θ for every pair by about round 7. The conflict graph becomes complete, and greedy picks the lowest-index node: the consensus set is node 0 alone in **94.8%** of rounds in every primary static cell.

**Consequences:**

- each node's trust is its weight to node 0;
- node 0 can never be flagged;
- static FPR is 0% in short windows;
- static E6 TtD doesn't depend on |A|;
- the method inverts when node 0 is an attacker.

**So static's 0% FPR is not evidence of sound multi-oracle consensus.** It makes the static comparator a weak baseline here. Whether the authors' static graph was degenerate can't be determined from the paper.

### D. β and γ ambiguities

**Both are genuine textual conflicts.**

- **β.** Table 3 says "β = 1.0", while Sec. 4.1.1 and Sec. 8 describe a plateau in β* = β·σ_normal.
- **γ.** Eq. 5 and the E3 text scale variance; Sec. 7.1 and the abstract scale SD.

**Each reading changes results by large factors:** TtD 1 against 12, FPR 0% against 74%, and static above or below τ after the crash.

**The readings were never chosen afterwards.** Textual anchors were fixed before any run: SD for E2, E4 and E5, and variance for E3. Both readings are always reported, and agreement with the paper was not used to pick one.

### E. Recovery against economic loss

- **Trust and stake differ.** Trust recovery measures whether the trust score returns. Slashing removes stake that never returns. In E3 under SD × 50 with raw β, an average of 19.3 of 20 honest nodes per run end with trust recovered and stake not restored.
- **Stake figures depend on assumptions.** All of them rest on the frozen economic assumption A-15: λ = 1/K, repeated slashing, no removal. They are **not a verified reproduction of the authors' contract**, which is out of scope.

### F. Greedy MIS

**Three objects that are often conflated:**

- **Maximal independent set:** greedy always returns one.
- **Maximum-cardinality independent set:** what Definition 2 names.
- **Exact-solver evidence:** A29.

**What is established:**

- **Proposition 1** (honest-set recovery under both separation conditions) is proven.
- **Greedy optimality** was audited only on A29's recorded no-volatility states at N = 20. Greedy matched the exact size there in 12,597 of 12,600 rounds, and membership can differ.
- **Not audited:** the capture rounds, N ≠ 20, or arbitrary graphs. The smallest graph where greedy is below maximum has 6 nodes (Phase 6).

### G. Scalability

| Quantity | Result | Kind of evidence |
|---|---|---|
| Operation count | N(N − 1)/2 pairwise updates per round; 4,950 at N = 100 | Exact (arithmetic and code) |
| Asymptotic complexity | Θ(N²) per round for the updates; O(1) state per edge (Eq. 20); greedy needs maintained degrees to stay O(N²) | Proven analytically in Phase 6 |
| Measured runtime | AEWMA whole-round time across N = 10–100 rises with log-log slope about 1.0; greedy MIS takes 88% of AEWMA round time at N = 100 | One machine (Apple M2), project-generated |
| Empirical slope | Doesn't establish O(N), and doesn't contradict O(N²) over this small range | Interpretation |
| Gas | Not measured | Out of scope |

### H. Mathematical claims (Phase 6, accepted in final independent approval R6c)

The 34-row verdict matrix gives 15 counterexamples, 8 valid with additional assumptions, 5 proven, 4 incomplete or unsupported proofs, 1 empirically consistent and 1 not verifiable.

- **Definition 4, Eq. 3.** The relative sensitivity is exp(−Δ/K) − 1, independent of t, so it doesn't decay as 1/t.
- **Property 1.** An attacker with δ < K ln(1/τ) is never flagged.
- **Property 2.** Vacuous on a bounded γ range.
- **Property 3.** Per-node recovery fails.
- **Theorem 1.** Exact limit 7/4 against μ_d = 2, because α_t and d_t share a round's reports.
- **Theorem 2.** Bound 10 against true TtD 12 at δ = 3 under normalized β.
- **Theorem 3.** FPR 1/3 against a right side of 0; the proof treats Eq. 2 as an EWMA with α = 1.
- **Theorem 4.** Bound 4 against 11 under normalized β, because α_t never reaches α_base.
- **"No new attack vector."** A sacrificial outlier suppresses α_t; there is no proof in the paper.
- **Conditional corrections.** Prop. C1–C3 and the conditional Theorems 1 and 4 are this project's own statements, accepted in review. The strict ⌊x⌋ + 1 bound was corrected under R6b-1 and the quantifiers under R6b-2.

**A failed general theorem doesn't invalidate the authors' reported experiments.** Exceeding a published bound is not evidence of an implementation fault here: normalized-β TtD is expected to exceed Eq. 16.

## 8. Sensitivity and robustness

These are reported beside the primary results and never substituted for them (`PHASE3_RESULTS.md` to `PHASE5_RESULTS.md`):

| Factor | Effect |
|---|---|
| First malicious round 100 or 101 | TtD changes by ≤ 0.01 |
| Noisy attack reports (E1) | Small TtD change; not tested under volatility |
| Self-excluded trust average | No change |
| θ = 2, 5 or 10 μ_d (E1, E2 diagnostics) | No TtD effect; capture appears at 2μ_d (100%) and disappears at ≥ 5μ_d |
| Random or low attacker IDs | Strong for static (inversion); raises AEWMA capture |
| Floor attacker counts in E5 | One attacker at N = 10 gives no honest flags |
| FPR window [0, 139] | Static FPR rises to 94% |
| Dormant or absent attackers | AEWMA FPR is 0% |

**Repeated configurations agree exactly.** Configurations repeated across experiments agree on every shared seed: 86 cell pairs and 4,530 seed records, recomputed in Phase 8. They span E1, E2, E4, E5, E6 and A29; the largest groups are E2–E4 (30 pairs), E2–E5 (18) and E1–E6 (9).

## 9. Implementation and evidence limitations

The full list is in `FINAL_ASSUMPTION_AND_LIMITATION_REGISTER.md` Sec. 3. The essentials:

- **Scope and data.** Simulation only, with synthetic data and no author artifact.
- **Inference.** Inference is at the run level because flags cluster within runs. Pooled node counts are not independent trials, and zeros in 50 or 100 runs allow up to 7.11% or 3.62% of runs affected.
- **Intervals.** The frozen t-intervals leave 0–100% in 18 cells; post-hoc exact intervals are supplementary.
- **Multiplicity.** Grids are descriptive, with no multiplicity control.
- **Project-generated evidence.** The capture audits and the timing profile come from this project's code.
- **Figure values.** Values read from figures are approximate.
- **Preservation.** The Phase 4 and Phase 5 raw archives have no verified off-device backup.

## 10. Reproducibility

The details are in `FINAL_REPRODUCIBILITY_AUDIT.md` and `FINAL_EVIDENCE_INDEX.md`.

- **Commits:**
  - Phase 3 execution `211f483` and closing `a367021`;
  - Phase 4 `1d91c8f` and `307c069`;
  - Phase 5 `e5e63b2` and `3d7c1b0`;
  - Phase 6 closing `5b75b49`;
  - Phase 8 gate `57215dd`.
- **Frozen engine:** unchanged since Phase 2 for the raw source hash. The analysis hash and registry are unchanged.
- **Phase 8 independent recomputation:**
  - all 88,390 raw records and 1,171 cells were read without the project's summarizer;
  - **86,550 checks passed and 0 failed**;
  - all 32 official tables match their manifests.
- **Clean room:** a `git archive` of `57215dd` was extracted beside the three raw archives in an isolated folder.
  - Archives and working folders are byte-identical (89,940 files).
  - The frozen verifier passed for all seven experiments.
  - The frozen summarizer regenerated **all 32 official tables byte-identically** in memory. It validated all 88,390 records and replayed 1,171 seeds (one per cell) through the frozen engine.
  - No archived file was modified, and no new record was written. Dependencies are the existing pinned environment (`requirements.txt`; Python 3.13.5, NumPy 2.5.4), not a fresh install: the machine was offline.
- **Commands:**
  - `python -m final_published.run_phase8 --part aggregate|compare|figures`, which refuses unless `phase8` alone is approved;
  - `python -m final_published.release_gate --stage phase8`;
  - `python -m pytest`.
  - Experiments themselves were run with `python -m experiments.published.runner` under their own stage approvals, now refused.

## 11. Conclusions

The five things this report must keep apart:

1. **Implementation of the stated method:** verified against the journal's equations and algorithm, with tests and an independent reference path. Every unstated detail is a declared, frozen assumption.
2. **Results under frozen assumptions:** E1–E6 and A29 were run with the published trial counts. Results are reported for all predeclared readings, including negative ones.
3. **Numerical agreement with the paper:** largely absent.
   - Table 4 is **not reproduced**.
   - E3 recovery approximates the paper in mean under one of four readings, with large honest harm.
   - E5 detection approximates the paper only in its scale-insensitivity, under raw β.
   - E6 AEWMA under raw β agrees most closely.
   - The FPR superiority claims are **not reproduced**, and under the paper's own "standard deviation" wording the ordering is reversed.
4. **Mathematical validity:** Theorems 1–4 and several definitions and properties fail as stated, with deterministic counterexamples. Proposition 1, the Caro–Wei bound, the operation count and per-edge storage hold.
5. **On-chain claims:** not evaluated. This is a scope limitation and carries no evidence for or against Table 2.

**Overall.** **This is not a full reproduction of the paper.** The method was implemented and run as published where the paper is specific. Most published quantitative results were not reproduced, and the published theorems don't hold as stated. These conclusions are conditional on the frozen assumptions and synthetic data, and they don't establish that the authors' own experiments were wrong.

**This package awaits final independent review.**
