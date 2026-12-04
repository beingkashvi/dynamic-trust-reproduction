# Phase 4 results: E3 recovery and E4 β sensitivity

**Paper:** Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, Cluster Computing (2026) 29:725. PDF SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.
**Status:** complete, stopped for independent review. Phase 5 (E5, E6) has not started and is not approved.
**Analysis version:** A1. Tables are generated from the hash-checked official outputs by `scripts/phase4_write_results.py`. Items from `phase4_evidence/derived/` are labelled DERIVED and are not official tables.

## 1. Summary

**The paper's E3 and E4 claims were not reproduced as a set under the frozen protocol.** Several individual claims hold under one reading or another, but no single profile delivers them together, and the most favourable recovery result comes with almost complete honest stake loss.

| Paper claim | Paper value | Variance × 50 (textual anchor) | SD × 50 (cross-reading) |
|---|---|---|---|
| AEWMA recovery, per run | 4.7 ± 0.8 [4.5, 4.9] | Raw β 3.14 ± 2.54; normalized β 6.49 ± 2.27 | Raw β 4.76 ± 2.95; normalized β 7.78 ± 2.42 |
| Static trust after the crash | About 0.22 ± 0.03, below τ | 0.72 at round 119, above τ | 0.34 at round 119, below τ |
| Honest flags in the crash, AEWMA | Not reported | Raw β 0.25%; normalized β 0% | Raw β **97.35%**; normalized β 0% |
| Honest stake lost by round 139, AEWMA | Not reported | Raw β 0.15%; normalized β 0% | Raw β **96.74%**; normalized β 0% |

| E4 claim (Fig. 6, Sec. 7.4) | What was found |
|---|---|
| β ≈ 1.0 is a safe zone across all γ with rapid detection | **Not under SD × γ:** FPR at 5× is 2% with TtD 1.01 (raw β), and 76% with TtD 12.8 (β*). Under variance × γ all FPR is 0%, so no zone is distinguished |
| β < 0.5 is under-damped with elevated FPR | **Opposite under raw β** (0% everywhere). Holds at 5× under β* (68–100%), but these are consensus-capture failures, not static-like behaviour, and static FPR is 0% |
| β > 1.5 suppresses false positives universally, with slower detection | **Holds only under β*:** 0% FPR with TtD 19–24. **Fails under raw β:** 38–68% at 5× SD, with TtD only 2.0 |

The main findings are:

1. **Trust recovery and stake recovery are different things.** Under SD × 50 with raw β, honest trust returns to its pre-crash level within about 4 rounds, but honest nodes have already lost 96.74% of their stake, which never returns. On average 19.3 of 20 nodes end with trust recovered and stake not restored.
2. **No single profile reproduces the paper's E3 story.** SD × 50 with raw β comes closest on recovery time, mean-trajectory recovery and the crash dip, but has a 97% flag rate. SD × 50 with normalized β has no flags but recovers in 7.78 rounds with a much shallower dip. The variance reading the paper's text states leaves static well above τ, contradicting the paper's "permanent degradation below τ".
3. **Raw β and β* behave as one effective-β axis in E4.** FPR at 5× SD rises from 0% to 100% and falls back to 0% across effective β. A rough calculation based on the 40-round event explains the direction of the fall, but not its exact position (Sec. 5.5, DERIVED).
4. **All E4 flags show the same pattern as E2.** In all 713 flagged runs, every honest-flag round has an attackers-only consensus set (project-generated audit, not independent verification).
5. **A post-hoc observation, not a selected setting:** raw β = 1.2 gives TtD 1.59 ± 0.28, near the paper's 1.7 ± 0.5, confirming the threshold calculated in Phase 3. At that β, FPR at 5× SD is 12%, not 0.06%. The paper states β = 1.0, and nothing is adopted from this.

These results describe this implementation under its frozen assumptions, with synthetic ground truth. They do not show the paper is wrong, because it leaves θ, the slashing rule and other details unstated.

No parameter, formula, seed, metric or registry entry changed after Phase 3 or Phase 4 results were seen. No diagnostic was promoted to a primary result.

## 2. Execution and integrity

| Item | Result |
|---|---|
| Phase 3 closing commit | `a367021f076df0a6845e0793583c63f63f9ef884` |
| Approval commit, and the commit of every record | `1d91c8f8dc8991e6a83b67ea5a3cbeeffdc94450` |
| Approved stage | `phase4` only. Phase 5 and Phase 3 cells are refused |
| Release check | READY, 11 of 11 checks, clean tree (`logs/release_check_phase4.txt`) |
| Registered runs | 500 cells, 27,500 records: E3 50 / 5,000; E4 450 / 22,500. Frozen JSON equals the live registry for these cells |
| Provenance check | 0 problems; every record has the frozen source hash, commit `1d91c8f` and `git_dirty_at_run: false` |
| Raw source hash | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839`, unchanged |
| Analysis hash | `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254`, unchanged |
| Seed replay | Every seed of every cell replayed and matched: 5,000 + 22,500 = 27,500 |
| Official summaries | E3 and E4 under `--analysis-version A1`, built on a clean tree (`generation_context.git.dirty` is `false`); `--verify` passed for each |
| Same-version rerun | Each reported `identical`; all 11 official files have unchanged hashes |
| Cross-phase check | Every E4 cell at β = 1.0 with a Phase 3 partner matches it, seed by seed (below) |
| Full test suite | 462 passed, 0 failed (`logs/pytest_final.txt`) |

{{T:e4_agreement}}

**Departures to review:**

- **New run folder:** Phase 4 writes to `results/published/journal_R2_phase4`, so the read-only Phase 3 folder and its `timing.csv` are untouched. The run id is not part of the record key.
- **Replay beyond the default:** every seed was replayed, not just one per cell.
- **macOS `.DS_Store` files** appeared in the run folder after Finder opened it. The validator ignores them, they are not records, and the archive excludes them.
- **Plan items not run:** the plan mentions a smaller-attack-magnitude extension for E4 and an attackers-present stress test for E3. Neither is in the frozen registry, so neither was run. This report replaces the plan's `PHASE4_E3_E4.md`.
- **Further backups deferred by the user.** The Phase 4 archive is on this Mac only (Sec. 9).

## 3. E3: flash crash and recovery

**Design:** N = 20, no attackers, γ = 50 on honest reports at rounds 75–85 inclusive, T = 140, 100 runs, ε = 0.01. The paper's text says "variance spikes by 50×", so the variance reading is the textual anchor. The SD reading is a cross-reading.

**Recovery definitions (A-26):**

- **Per run:** the run's honest-mean trust against its own round-74 value, strict < ε, first crossing, round 86 = 1.
- **Sustained:** within ε for 3 consecutive rounds.
- **Mean trajectory:** the same rule applied to the curve averaged across runs.
- **Per node (Eq. 8):** each node's own trust against its own round-74 value.
- **Never recovered:** no crossing by round 139. These are counted, never imputed.

**Trust recovery, flagging and stake loss are reported separately, because they measure different things.**

### 3.1 Trust recovery

{{T:e3_recovery}}

Per-node recovery:

{{T:e3_nodes}}

**Static shows 5% recovered because node 0 is 1 of 20 honest nodes:** with C_t = {0} its trust is always 1. The other 1,900 node-runs never recover.

A mean recovery does not imply each node recovers by then. Under the variance reading with raw β, only 65.55% of node-runs are back within 3 rounds and 86.65% within 5.

### 3.2 Trust levels

Honest mean trust, mean ± SD over 100 runs (DERIVED from stored per-round curves in every record):

{{T:e3_trust}}

![E3 trust curves](phase4_evidence/figures/fig_E3_trust_recovery.png)

Static with and without node 0, whose trust is fixed at 1:

{{T:e3_static_excluding}}

### 3.3 Honest-node flagging and economic consequences

{{T:e3_harm}}

Number of honest nodes flagged during the crash, and afterwards (DERIVED):

{{T:e3_flag_counts}}

- **AEWMA raw β, SD × 50:** every run flags 19 or 20 of 20 honest nodes during the crash. Flags are gone by round 139, but stake is not restored: 96.74% is lost by the end of the crash.
- **AEWMA normalized β:** no honest flags under either reading. Lowest honest trust stays above τ. It gets this by moving slowly: recovery takes 6.49 or 7.78 rounds, and E4 shows the same setting detects attackers after about 12 rounds.
- **Static, SD × 50:** 16.39 nodes flagged during the crash, and 17.99 still flagged at round 139, so stake keeps falling after the crash: 74.87% at crash end, 89.90% at round 139.
- **A single flag is costly under A-15.** In the variance-reading raw-β cell, 5 flagged node-runs of 2,000 (0.25%) cost 0.15% of all honest stake, so about 61% of a node's stake per flag (DERIVED).

Paired comparison, same reports:

{{T:e3_paired}}

The result depends on the profile. Under SD × 50, raw β is **worse** than static on both flags and stake at crash end, while normalized β is better on both. The improvement ratio is undefined under the variance reading, because static's value is 0.

### 3.4 α and σ during the crash

DERIVED from stored per-round values:

{{T:e3_alpha}}

The paper says α_t "returns to α_base" after the crash. Here it returns to about 0.76 with raw β, close to 0.8, and to about 0.40 with normalized β, which is not α_base. Both are the Eq. value at calm σ, so this difference follows from the β reading.

### 3.5 Scoring windows

Same report streams scored on other windows; these are not additional runs.

{{T:e3_windows}}

### 3.6 Sensitivity

These are **not** paper configurations and do not replace the primary cells.

{{T:e3_sensitivity}}

λ and slash policy change stake only, as registered. Ending the crash at round 84 changes little. Slash-once reduces but does not remove stake loss: 70.65% (raw β, SD × 50) and 56.16% (static, SD × 50).

### 3.7 Diagnostics

**DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION.**

{{T:e3_diagnostic}}

θ has little effect on E3 outcomes, unlike E2, because there are no attackers to select. No θ tested removes the raw-β SD × 50 flags: they are 96.5–99.2% at every multiple. Time-averaged static has no flags, and its trust does not return to reference by the registered rule.

### 3.8 Graph state

{{T:e3_graph}}

Primary static cells are degenerate at baseline in all runs, as in Phase 3. Static trust therefore reflects each node's weight against node 0 alone.

## 4. E3 comparison with the paper

Each row reports one claim under all four AEWMA profiles. "Close" means within the paper's interval or, for values read from figures, within about 0.03. Values marked "approx." were read from the paper's figures.

| Paper claim | Paper | Variance, raw β | Variance, normalized β | SD, raw β | SD, normalized β |
|---|---|---|---|---|---|
| Pre-crash AEWMA trust | About 0.94 | 0.955 | 0.955 | 0.955 | 0.955 |
| Per-run recovery, mean | 4.7 [4.5, 4.9] | 3.14 [2.64, 3.64] | 6.49 [6.04, 6.94] | **4.76 [4.17, 5.35], close** | 7.78 [7.30, 8.26] |
| Per-run recovery, SD | 0.8 | 2.54 | 2.27 | 2.95 | 2.42 |
| Theorem 4: mean trajectory within 4 rounds | ≤ 4 | **3, holds** | 6, fails | **4, holds** | 7, fails |
| Crash dip, AEWMA mean trust | About 0.08, approx. | 0.73 | 0.81 | 0.15, nearest | 0.67 |
| Trust returns to pre-crash level | Yes | **Yes** | **Yes** | **Yes** | **Yes** |
| Honest flags in the crash | Not stated in text | 0.25% | 0% | 97.35% | 0% |
| Honest stake lost by round 139 | Not stated | 0.15% | 0% | 96.74% | 0% |

| Static claim | Paper | Variance × 50 | SD × 50 |
|---|---|---|---|
| Pre-crash trust | About 0.85 | 0.878 | 0.878 |
| Post-crash trust | 0.22 ± 0.03 | 0.72 ± 0.01 (round 119) | 0.34 ± 0.03; excluding node 0, 0.30 ± 0.04 |
| Below τ = 0.4 | Yes | **No** | **Yes** |
| "Every honest node would be slashed" | Yes | **No**, 0 flags | **Nearly:** 19 of 20 at most, because node 0 cannot be flagged |
| Never recovers | Yes | Yes, except node 0 | Yes, except node 0 |

The paper's Fig. 5 shows AEWMA mean trust dipping below τ during the crash. Under the slashing rule that implies flags during the crash, though the paper's text does not discuss this for AEWMA.

## 5. E4: β sensitivity

**Design:** β or β* in 0.1–2.0 × γ 1–5 × β reading × γ reading, E2 primary design, 3 active attackers, 50 runs per cell. **The horizontal axis means different things by reading:** raw β under the raw profile, β* (so effective β = β* / σ_normal ≈ 19.9 β*) under the normalized one. These are never mixed (A-30). The SD reading is the textual anchor for E4. Detection cells use the E1 design without volatility.

### 5.1 FPR grids

Mean % of honest nodes ever flagged. 50 runs, 17 honest nodes per run. SD and CI for every cell are in the appendix.

**SD × γ, raw β (textual anchor):**

{{T:grid_fpr_std_raw}}

**SD × γ, β* (textual anchor):**

{{T:grid_fpr_std_normalized}}

**Variance × γ, raw β (cross-reading):**

{{T:grid_fpr_variance_raw}}

**Variance × γ, β* (cross-reading):**

{{T:grid_fpr_variance_normalized}}

![E4 FPR heatmaps](phase4_evidence/figures/fig_E4_fpr_heatmaps.png)

### 5.2 Full values at 5× SD

{{T:e4_gamma5}}

### 5.3 Paper's three regimes

{{T:e4_regime}}

Sec. 4.1.1 of the paper places the plateau at β* in [0.8, 1.3]. At 5× SD, β* across that range gives 90%, 84%, 76%, 60%, 30% and 8%.

**Does low FPR near β ≈ 1 come with acceptable detection?**

- **Raw β:** at 1.0, FPR is 2% at 5× SD and TtD 1.01. Raw β from 0.1 to 0.9 gives 0% and TtD 1.00, so the frozen data do not favour β = 1.0 over lower values.
- **β*:** the only zero-FPR region under SD × γ is β* ≥ 1.6, with TtD 19–24 rounds. The trade-off there is real, but it is not at β* ≈ 1.

**TtD saturation:** raw-β TtD is pinned at 1.0 for β up to 1.1 and at 2.0 from 1.3, so these grids can't show a finer speed trade-off under raw β. The plan's smaller-attack extension was the proposed test, and it is unregistered and not run.

### 5.4 Detection time against β

Per-run TtD at γ = 1 without volatility, 50 runs. Uses the same seeds as E1.

{{T:e4_detection}}

![TtD against β](phase4_evidence/figures/fig_E4_detection_vs_beta.png)

TtD inside the grid at γ = 1 and 5 is close to this. TtD grids:

**SD × γ, raw β:**

{{T:grid_ttd_std_raw}}

**SD × γ, β*:**

{{T:grid_ttd_std_normalized}}

**Variance × γ, raw β:**

{{T:grid_ttd_variance_raw}}

**Variance × γ, β*:**

{{T:grid_ttd_variance_normalized}}

### 5.5 Why FPR moves with β

**EVIDENCED, project-generated, not independent verification.** Replays of registered seeds, each required to equal its stored record (`derived/E4_capture_audit_summary.txt`):

| Result, 20,000 AEWMA E4 grid runs | Count |
|---|---|
| Runs with an honest flag in the primary window | 713 |
| Of those: every honest-flag round has an attackers-only set | 713 |
| Of those: all honest nodes flagged in the first flag round | 713 |
| Of those: consensus error at first flag within 0.5 of +3 | 713 |
| Runs with an attacker in the set and no honest flag | 4,604 |
| Of those: runs with an attackers-only round | 0 |

{{T:e4_run_totals}}

So attacker presence alone is again not sufficient, and no partial flagging occurs in these cells. This describes this configuration only, not the authors' implementation.

**DERIVED, rough, not separately simulated.** Raw β and β* lie on one effective-β axis: raw β = 2.0 and β* = 0.1 have effective β of 2.0 and 1.99, and both give 68% at 5× SD. Along that axis FPR rises to about 100% and then falls to 0%.

- **The fall:** with small α, honest weights may not reach θ within the event. Starting from about 0.057 with mean pair disagreement 0.293 at 5× SD, the **mean** honest weight reaches θ = 0.174 by the end of 40 rounds only if α is above about 0.017. At σ_t ≈ 1.1 that is effective β of about 42, or β* ≈ 2.1. This checks out against a replay: at α = 0.0351 the formula gives 0.232 at round 138, and seed 0 shows 0.236. FPR actually reaches 0% earlier, from β* = 1.6. That direction is expected, because capture needs nearly all honest pairs above θ, not just the mean, but **this calculation does not predict 1.6**.
- **The rise:** with larger α, individual honest weights are noisy, so fewer nodes are above θ together. Smaller α steadies them above θ, making a dense honest graph more likely. This part is a hypothesis.

Because this depends on event length, a longer event could produce flags at higher β*. E4 has no such cell.

### 5.6 Static reference

{{T:e4_static}}

Static FPR is 0% at every γ, so paired improvements in `E4_paired_fpr.csv` are undefined at every γ. The paper's Fig. 6 statement that low β "mirrors static" can't be tested as a match to an elevated static FPR, because that elevated value did not occur here. All static reference runs are degenerate at baseline, with the singleton fraction about 0.948, as in E1 and E2.

## 6. Discrepancies and their explanations

Each entry is labelled:

- **EVIDENCED:** shown by validated records or project replays.
- **DERIVED:** calculated from the model, not separately simulated.
- **HYPOTHESIS:** consistent with the evidence, untested.
- **UNRESOLVED:** no adequate explanation.

No hypothesis below was tested by changing a parameter, because that would be tuning.

### D1. Recovery time

- **EVIDENCED, SD reading closest.** SD × 50 with raw β gives 4.76, with an interval containing 4.7, and mean-trajectory recovery of 4 rounds. The stated variance reading gives 3.14 and 3.
- **EVIDENCED, why SD is much larger than 0.8.** Medians are near the means, but maxima reach 27 rounds. Trust noise between runs at round 74 has SD 0.005, half of ε, so a run whose round-74 value is unusually high can take a long time to return to within ε.
- **DERIVED, predeclared alternative.** A-26 lists a reference of the mean of rounds 65–74 with ≤ ε. Computed afterwards from stored curves, not official:

{{T:e3_distribution}}

- SD falls to 0.48–0.63 under raw β, comparable to the paper's 0.8, while the SD × 50 mean falls to 4.26, below the paper's interval. So no recovery definition tested here matches both the paper's mean and SD. **This is not adopted.** The registered primary definition stands.
- **UNRESOLVED.** Which definition and reading the paper used.

### D2. Which γ reading fits Fig. 5

- **EVIDENCED.** Dip depth, static level and static crossing of τ are all much closer under SD × 50 than under the stated variance × 50.
- **HYPOTHESIS.** The paper's simulation may scale SD by 50 despite its text saying variance. The same text-versus-figure tension was registered in A-03 and A-25 before any run.
- **Not acted on.** The textual anchor stays variance × 50, and nothing is relabelled. Nor does SD × 50 reproduce everything: static stays at 0.34, and the SD of recovery is 2.95.

### D3. Static level: 0.34 or 0.30, against 0.22

- **EVIDENCED.** With C_t = {0} a node's average weight is its weight to node 0. Excluding node 0, trust at round 119 is 0.301 under SD × 50.
- **DERIVED.** Mean disagreement of about 2.93 per crash round over 11 rounds adds about 32 to a pre-crash weight of 4.35. With calm growth afterwards this gives about 38.6, or trust of about 0.29, close to what was observed. Trust of 0.22 needs weight of about 47.7.
- **UNRESOLVED.** Where the extra weight would come from.

### D4. Baseline trust levels are consistently higher here

**HYPOTHESIS, figure-based.** Converting trust to average weight with each method's K:

| Quantity | Paper trust | Implied w̄ | Our trust | Our w̄ | Ratio |
|---|---|---|---|---|---|
| AEWMA, calm | About 0.94 | 0.074 | 0.955 | 0.055 | 1.34 |
| Static, round 75 (excl. node 0) | About 0.85 | 5.12 | 0.871 | 4.35 | 1.18 |
| Static, round 100 (Fig. 3; excl. node 0) | About 0.80 | 7.03 | 0.831 (round 99) | 5.83 | 1.21 |
| Static, after crash, SD × 50 (excl. node 0) | 0.22 | 47.7 | 0.301 | 37.8 | 1.26 |

The paper's implied weights run about 1.2–1.3 times ours. That could reflect a different averaging, membership or disagreement scale. It is a pattern in approximate values, not a measurement. **σ_noise = 0.052 and K are published values and were not changed or tested.**

### D5. E4 regimes

- **EVIDENCED.** The paper's three regimes do not appear under raw β. Under β* the high-β regime holds, and the safe zone does not sit at β* ≈ 1 under the SD reading.
- **EVIDENCED, conditional.** The flags are attackers-only rounds, as in E2, so θ matters. E2's diagnostics (Phase 3) show AEWMA's flags vanish at θ ≥ 5μ_d at β = 1. E4 has no θ factor, so that isn't known across β.
- **HYPOTHESIS.** The paper may use a higher θ or different attacker behaviour, which could remove these failures and leave a different shape. This is untested and would need a new preregistered design.

### D6. Raw β near 1.2

- **DERIVED in Phase 3, confirmed.** Phase 3 calculated that TtD = 1 needs α above about 0.351, or raw β below about 1.19. Observed: TtD 1.00 at β = 1.1, 1.59 ± 0.28 at β = 1.2, and 2.00 at β = 1.3.
- **Not a reproduction.** This value was seen after the fact, the paper states β = 1.0, its SD of 0.28 is below the paper's 0.5, and FPR at 5× SD is 12% against the paper's 0.06%.
- **HYPOTHESIS.** The paper's effective configuration may lie near this threshold. The D4 pattern could contribute, because a larger effective disagreement scale would also shift it. Untested.

### D7. AEWMA flags in the crash

- **EVIDENCED.** α falls to 0.232 under raw β at SD × 50, but disagreement of about 2.93 per round is far larger than the flag threshold of 1.09 on weight, so weight passes it within about two rounds. Reducing α doesn't "freeze" updates at this scale under raw β. Under normalized β, α is 0.016, which does.
- **DERIVED.** So the paper's "effectively freezing reputation updates" fits normalized β, while its recovery time and dip fit raw β. No single β reading fits both.

## 7. Phase 0 hand calculations

Recorded in `PHASE0_AUDIT.md` before any run, as approximations.

| Quantity | Phase 0 | Observed |
|---|---|---|
| AEWMA trust at crash end, raw β, SD × 50 | 0.11 | 0.17 (trough 0.15) |
| AEWMA trust at crash end, other three profiles | 0.66–0.79 | 0.67, 0.77, 0.81 |
| Static trust at round 85, SD × 50 | 0.33 | 0.355 |
| Static trust at round 85, variance × 50 | 0.75 | 0.766 |

These are all near but not exact, as expected from approximations. The 0.81 is slightly outside the stated range.

## 8. Definitions

**FPR (Phase 2 Sec. 6.2).** `ever_pct` (primary, A-14) is honest nodes flagged in any round of the window, over the honest denominator: 20 per run in E3 (no attackers) and 17 per run in E4 (3 active attackers). `end_pct` is flagged at the window's last round. `node_round_pct` is flagged pairs over total pairs. Pre-existing is flagged at s − 1, and fresh is flagged and not pre-existing. Stake loss is reported separately.

**Detection (Sec. 6.1).** Eligible attackers are those not flagged in round 99. Pre-flagged attackers are never counted as TtD = 1. No attacker is pre-flagged or censored in any of the 450 E4 cells, so every run with attackers is complete. Censored attackers would be counted at the 40-round horizon. See the C/P/N and coverage columns in the appendix.

**Recovery eligibility.** All honest nodes are eligible. A run counts as recovered at its first registered crossing. Static's never-recovered runs are counted in the "never" columns and excluded from the mean, so **a mean recovery is defined only for AEWMA**.

## 9. Unresolved assumptions and limitations

| ID | Assumption | Effect seen here |
|---|---|---|
| A-01 | β raw vs normalized | Decisive: E3 recovery 3–5 vs 6–8 rounds; E4 axis meaning; raw-β flags vs none in E3 |
| A-03 | γ on SD vs variance | Decisive: E3 static above or below τ; E4 grids all-zero or not |
| A-04 | θ = 3μ_d, unspecified in the paper, provisional | Decisive for E4 capture under E2's evidence; little effect on E3 |
| A-11 | Synthetic truth | Not a historical-data reproduction |
| A-15 | λ = 1/K, repeated slashing, no removal | Sets all stake figures. **The paper does not specify enough to confirm these stake numbers** |
| A-24, A-25 | T = 140, crash 75–85 inclusive, no attackers | Round-84 end changes little |
| A-26 | Recovery definition | Large effect on SD, smaller on mean |
| A-28 | Highest-ID attackers in E4 | Phase 3 showed this matters; E4 has no identity factor |
| A-30 | Each β reading sweeps its own axis | Paper's axis is labelled only β |

**Limitations:**

- **Not a full reproduction.** Simulation only, with synthetic truth; no Solidity, no authors' code.
- **Phase 5 not run.**
- **The audit and derived tables are project-generated.** No independent reviewer has re-executed them.
- **E4 uses 50 runs per cell, as the paper does.** Near-binary FPR makes cell estimates coarse (steps of 2%), and many cells are compared without multiplicity control.
- **Figure-derived values are approximate,** and D4 depends on them.
- **Single-round reference.** The registered recovery reference is noisy relative to ε (Sec. 6, D1).
- **Stored traces are limited.** E4 has no full traces and E3 has 2 seeds per primary cell. Stored curves cover honest mean trust in E3 only.
- **Unregistered items not tested:** smaller attacks, E3 with attackers, E4 at other θ or event lengths.
- **Further backups deferred by the user.** The Phase 4 archive is on this Mac's disk only, so a disk failure would lose its only byte-identical raw records. The Phase 3 archive also has a copy in iCloud Drive, made before that decision, which macOS reports as uploaded; it has not been downloaded elsewhere to confirm it.

## 10. Evidence

Under `reports/published/phase4_evidence/` (see its `README.md` for hashes and the archive location).

| Item | Path |
|---|---|
| Official tables and manifests, E3 and E4 | `official/` |
| Release, validation, verify and rerun logs; test results | `logs/` |
| DERIVED evidence: per-node recovery, trust curves, capture audit | `derived/` |
| Figures | `figures/` |
| Sample traces | `sample_traces/` |
| Frozen configuration | `frozen_config_hashes.txt` |
| Generators | `reports/published/scripts/phase4_*` |

## Appendix: all E3 and E4 cells

Labels keep their registered meaning. Only PRIMARY-BY-PROVENANCE cells are primary in E3. E4's labels are E4-GRID, E4-DETECTION and E4-STATIC-REFERENCE. DIAGNOSTIC cells are **not the paper's defined configuration**. The official CSVs hold every column.

{{T:appendix_e3}}

{{T:appendix_e4}}
