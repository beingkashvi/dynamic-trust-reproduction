# Phase 3 results: E1 and E2 headline reproduction

**Paper:** Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, Cluster Computing (2026) 29:725. PDF SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.
**Status:** complete, stopped for independent review. Phase 4 has not started and is not approved.
**Analysis version:** A1. Tables in this report are generated from the hash-checked official outputs by `scripts/phase3_write_results.py`.

## 1. Summary

**The paper's Table 4 headline results were not reproduced under the frozen protocol.** The clearest difference is in E2: under the paper's stated "5× standard deviation" reading, AEWMA flags more honest nodes than the static method, the reverse of the paper's ordering.

| Table 4 value | Paper | This reproduction, primary cells | Agreement |
|---|---|---|---|
| E1 static TtD | 8.5 ± 0.6, CI [8.4, 8.6] | 8.04 ± 0.13, CI [8.01, 8.06] | Close, but the intervals do not overlap |
| E1 AEWMA TtD | 1.7 ± 0.5, CI [1.6, 1.8] | Raw β 1.00 ± 0.00; normalized β 12.03 ± 0.11 | Neither reading |
| E2 static FPR at 5× | 6.9% ± 8.5%, CI [5.2, 8.6] | 0.00% ± 0.00% under both γ readings | No |
| E2 AEWMA FPR at 5× | 0.06% ± 0.59%, CI [0.0, 0.2] | SD reading: raw β 6.00% ± 23.87%, normalized β 74.00% ± 44.08%. Variance reading: 0.00% under both β readings | Not under the SD reading; the variance-reading 0.00% lies inside the paper's interval |

The main findings are:

1. **No registered cell reproduces the Table 4 pattern.** A post-hoc scan of all 521 E1 and E2 cells finds no AEWMA E1 cell inside the paper's interval, no static E1 cell inside it, and no E2 pair with both methods inside theirs (Sec. 6.3).
2. **AEWMA's E2 false positives come from consensus capture, not from honest nodes drifting past τ.** In all 1,148 AEWMA runs with an honest flag, every honest node is flagged and attackers are in the consensus set (Sec. 4.5).
3. **The capture depends on an assumption the paper does not settle.** It appears when θ = 3μ_d (A-04) is exceeded by honest pairwise weights under high volatility. It disappears at θ = 5μ_d and 10μ_d, under the variance reading of γ, and when attackers are dormant or absent.
4. **The static method's zero FPR is what the protocol predicted before any run.** That prediction, and the others in Sec. 8, held.
5. **The static comparator is degenerate in this setup.** In every primary static run the graph becomes complete early and the consensus set is node 0 alone for about 95% of rounds. When node 0 is an attacker, the static method inverts: 100% honest FPR and 0% attacker detection.

These results describe this implementation under its frozen assumptions, with synthetic ground truth. They do not show that the paper is wrong, because the paper leaves θ, the FPR window, the attacker state in E2, and the β and γ semantics unstated.

No parameter, formula, seed, metric or registry entry changed after results were seen. No diagnostic was promoted to a primary result.

## 2. Execution and integrity

| Item | Result |
|---|---|
| Phase 2 commit | `c3a3bfc5b4371271e9f936ff3165781d410887d4` |
| Approval commit, and the commit of every record | `211f483db5e6f3915e4ffbcd56726306fd7b7c54` |
| Approved stage | `phase3` only |
| Registered runs | 524 cells, 52,190 records: E1 31 / 3,100; E2 490 / 49,000; A29 3 / 90 |
| Provenance check | 0 problems; every record has the frozen source hash, commit `211f483` and `git_dirty_at_run: false` |
| Raw source hash | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839`, unchanged |
| Analysis hash | `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254`, unchanged |
| Seed replay | Every seed of every cell replayed byte-for-byte equal: 3,100 + 49,000 + 90 = 52,190 |
| Official summaries | Written for E1, E2 and A29 under `--analysis-version A1`; `--verify` passed for each |
| Same-version rerun | Each reported `identical`; hashes of all official files are unchanged before and after |
| Full test suite | 462 passed, 0 failed (148 legacy, 314 journal) |

**Replay coverage.** You asked for exhaustive replay of every headline E1 and E2 cell, with existing validation kept for the others. The summarizer's replay setting applies to a whole experiment, so all cells were replayed rather than adding new code. This exceeds the request, and each manifest records the count.

**Departures to review:**

- **`.gitignore`:** `results/published/journal_*/` was added in the Phase 2 commit, so run output would not mark its own records as dirty. No hashed file changed. This was not listed in review R2c.
- **Two tests changed:** the two approval-state tests were updated after the runs, as instructed. They now require exactly `["phase3"]`, and one also checks that E3–E6 cells are refused. The patch is `phase3_evidence/logs/phase3_test_correction.patch`.
- **`generation_context.git.dirty` is `true` in the official manifests.** Those two test edits were uncommitted when the summaries were built, and the manifests record this truthfully. `logs/phase3_tree_at_summary.txt` shows they were the only changed files, and neither is part of the source or analysis hash.
- **Deliverable names:** this report replaces the plan's `PHASE3_E1_E2_HEADLINES.md` and `E1_E2_DISCREPANCY_ANALYSIS.md`, as requested.
- **Figures and traces:** stored per-round trust exists only for the first 2 seeds of each primary and audit cell. The plan's shaded across-run trust curves were therefore not produced, and Fig. E1 shows seed 0.

## 3. E1: whitewashing

**Design:** 3 attackers of 20 nodes, attack from round 100, T = 140, no volatility, 100 runs. TtD is inclusive, so detection in round 100 gives 1. Window [100, 139].

### 3.1 Primary

{{T:e1_primary}}

Static and AEWMA runs use identical report streams, checked seed by seed.

{{T:e1_paired}}

The paper reports a reduction of about 80%. Raw β gives 87.6%, and normalized β makes AEWMA **slower** than static.

The paper's claim that 95% of runs detect within 2 rounds holds for raw β (all runs at 1 round) and fails for normalized β (mean about 12 rounds).

![E1 trust curves, seed 0](phase3_evidence/figures/fig_E1_trust_seed0.png)

### 3.2 False positives in E1

{{T:e1_fpr}}

### 3.3 Sensitivity

Results are **not** paper configurations and do not replace the primary cells.

{{T:e1_sensitivity}}

The first malicious round (100 vs 101), noisy attack reports and self-excluded averaging change little. Identity is the one large effect (Sec. 5).

### 3.4 Diagnostics

**DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION.**

{{T:e1_diagnostic}}

Without volatility, θ has no effect on TtD at any tested multiple. The time-averaged static diagnostic never detects an attacker within the 40-round horizon.

## 4. E2: volatility

**Design:** volatility on honest reports only, γ = 1 to 5, 100 runs per cell, FPR window equal to the event window. Primary by provenance means 3 active attackers and event [100, 139], which is the frozen A-12 and A-13 assumption.

The textual anchor for γ is the standard-deviation reading, from the paper's "5× standard deviation". The variance reading is a cross-reading.

### 4.1 Primary, SD × γ (textual anchor)

{{T:e2_std}}

### 4.2 Cross-reading, variance × γ

{{T:e2_variance}}

![E2 FPR by γ](phase3_evidence/figures/fig_E2_fpr_primary.png)

### 4.3 Paired comparison at 5×

{{T:e2_paired}}

Under the SD reading the paper's "99% reduction" has no counterpart: the static mean is 0, so the improvement ratio is undefined, and AEWMA is significantly **worse**, by the paired CIs above.

The registered t-intervals are shown as specified. Flagging here is close to all-or-nothing per run, so those intervals are rough for these cells.

### 4.4 Mandatory alternatives: attacker state and window

Mean ever-flagged % with pooled counts. Denominators are 17 per run when attackers are active or dormant, and 20 when there are none.

**SD × γ (textual anchor):**

{{T:e2_factorial_std}}

**Variance × γ (cross-reading):**

{{T:e2_factorial_variance}}

What the factorial shows:

- **AEWMA flags honest nodes only when attackers are active.** Every AEWMA flag in this table falls in an `active` row, under the SD reading, at γ ≥ 4.
- **Static flags depend on cumulative exposure, not attackers.** With volatility over the whole run, static reaches 91% at 4× and 94.12% at 5× in the active and dormant states. 94.12% is 16 of 17: the 17th honest node is node 0, which cannot be flagged while it is the sole consensus member.
- **The static onset is sharp.** On [0, 139] it goes from 0.35% at 3× to 91% at 4×. No registered cell lands near the paper's 6.9% under the literal average.

### 4.5 Why AEWMA flags honest nodes: consensus capture

**Status: EVIDENCED from validated records and from replays of registered seeds.** The replays use frozen code and registered parameters, and each is checked against the stored report hash and honest-flag series.

Across all E2 runs, by method:

{{T:e2_run_totals}}

For the primary cells at γ ≥ 4:

{{T:e2_run_level}}

Round by round, in replayed runs (rows show each change of state):

{{T:capture_rounds}}

![Consensus capture](phase3_evidence/figures/fig_E2_consensus_capture.png)

The sequence is:

1. **Attackers form a coalition with no internal conflict.** They send identical reports from round 100, so their mutual weights decay towards 0 and they have no edges with each other. Each attacker's degree is 17, one edge to every honest node.
2. **High volatility fills in the honest part of the graph.** The long-run mean honest-pair weight is γ·σ_noise·2/√π (DERIVED). Under the SD reading this is 0.176 at 3×, 0.235 at 4× and 0.293 at 5×, against θ = 0.174. Under the variance reading at 5× it is 0.131, below θ, which is consistent with no captures leading to flags under that reading.
3. **Greedy MIS selects the coalition.** Greedy picks the minimum-degree node. Once every honest node has degree 18 or more, attackers have the lowest degree and the consensus set becomes the attackers.
4. **Every honest node is flagged in the same round.** Consensus error jumps to +3.000 (δ), honest trust collapses, and attacker trust returns to about 1.

The consequences go beyond FPR:

- **Consensus integrity:** in those rounds the attackers set the consensus value.
- **Detection coverage overstates the outcome.** Coverage is 100% in these cells because it counts first detection. By round 139, attackers can already be unflagged again:

{{T:end_state}}

- **Stake:** the honest stake lost in the primary cells is about 5.59% (raw β) and 73.15% (normalized β) across all runs. That is about 93% and 99% per flagged run (DERIVED from the table in Sec. 4.1). A single capture round can do most of that damage under the frozen A-15 slashing rule.

**The all-or-nothing pattern differs from the paper's.** The paper reads 0.06% as a single honest flag in 100 runs. Across 310 AEWMA cells and 31,000 runs here, no run flags only some honest nodes.

The paired-comparison status for TtD is reported in the official tables. Of 180 primary-rule E2 pairs, 136 are complete and comparable, 24 are conditional and 20 are not comparable. The pairs that are not complete are the identity-stress cells, the static [0, 139] cells at high γ, and one θ diagnostic. They are not reported as reductions.

### 4.6 Parameters

{{T:e2_alpha}}

α is not changed by volatility on this scale: at 5× the attack itself dominates σ_t, so raw β gives α ≈ 0.38 and normalized β gives α ≈ 0.035. Static α and β are `diagnostic_not_applied`.

### 4.7 Scoring-window sensitivity at 5×

Same report streams scored on other windows; these are not additional Monte Carlo runs.

{{T:e2_windows}}

### 4.8 Sensitivity at 5×

**Self-excluded trust average:**

{{T:e2_self}}

The 5.88% static value is the only E2 static cell inside the paper's interval, and it is an artefact. **Node 0 alone is flagged** in 100 of 100 runs, and in all 76 flagged runs under the variance reading (`mechanism/E2_static_self_excluded_flagged_nodes.csv`). With C_t = {0} and self-exclusion the reference set is empty, so `average_weight_to_set` falls back to averaging over all other nodes, including attackers. Its SD of 0.00 also does not match the paper's 8.5.

**Trial-prefix σ_normal:**

{{T:e2_prefix}}

### 4.9 Diagnostics at 5×

**DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION.** These do not replace the shared θ = 3μ_d result, and none is adopted.

{{T:e2_theta}}

θ decides the AEWMA outcome: 100% FPR at 2μ_d, 6% or 74% at 3μ_d, and 0% at 5μ_d and 10μ_d. Static FPR stays at 0% at every θ tested with highest-ID attackers, so **no θ tested gives the paper's result for both methods**.

## 5. Static-graph degeneracy, MIS membership and oracle identity

### 5.1 Primary cells

{{T:graph_primary}}

- **Static:** all 100 runs are degenerate at baseline. The consensus set is {node 0} for 94.8% of rounds, as the Phase 2 note predicted. Static trust is therefore measured against a single node.
- **AEWMA:** no baseline degeneracy. Under normalized β an attacker is briefly in the set just after the switch, for 0.12 rounds on average, which is why capture and no-flag can coexist in the run-level table.

`baseline_graph_degenerate` is a conservative sentinel. It does not by itself prove unsound consensus.

### 5.2 Identity stress

{{T:e2_identity}}

{{T:graph_identity}}

- **Static inverts when node 0 is an attacker.** With the lowest IDs, FPR is 100% and detection is 0%, with first honest flags at rounds 106–107, as predicted. With random IDs, node 0 is an attacker in 19 of 100 runs, and exactly those 19 runs flag all 17 honest nodes. The 19.0% FPR and 81.0% coverage follow directly.
- **Greedy's tie-break also favours attackers at low IDs under AEWMA.** At 5× SD, raw β rises from 6% (highest IDs) to 40% (random) and 65% (lowest), and normalized β from 74% to 88% and 96%. An honest degree of 17 ties with the attackers, and ties go to the lowest index, so low-ID attackers win ties that high-ID attackers lose (DERIVED from the tie-break rule, consistent with these results).
- **The paper's highest-ID default may therefore understate the capture rate**, under A-04. Both identity readings are preregistered sensitivities, so neither replaces the primary cell.

## 6. Comparison with the published values

### 6.1 E1

| Claim (paper) | Paper value | Ours | Same metric? | Status |
|---|---|---|---|---|
| Static TtD | 8.5 ± 0.6 [8.4, 8.6] | 8.04 ± 0.13 [8.01, 8.06] | Yes: inclusive, per-run mean | Not reproduced; difference −0.46, SD about 4.5 times smaller |
| AEWMA TtD | 1.7 ± 0.5 [1.6, 1.8] | Raw 1.00 ± 0.00; normalized 12.03 ± 0.11 | Yes | Not reproduced under either reading |
| Reduction | About 80% | Raw 87.6%; normalized −49.7% | Yes, DERIVED | Depends entirely on the β reading |
| Runs detected within 2 rounds | 95% | Raw 100%; normalized 0% | Yes | Depends on the β reading |
| Fig. 3 static honest trust, round 100 | About 0.80 (read from figure) | 0.841 at round 99 | Approximate | Differs |

### 6.2 E2

| Claim (paper) | Paper value | Ours, SD × γ | Ours, variance × γ | Same metric? | Status |
|---|---|---|---|---|---|
| Static FPR at 5× | 6.9% ± 8.5% [5.2, 8.6] | 0.00% ± 0.00% | 0.00% ± 0.00% | Assumed: A-14 distinct honest ever flagged, 17 denominator, A-12 window | Not reproduced |
| AEWMA FPR at 5× | 0.06% ± 0.59% [0.0, 0.2] | Raw 6.00% ± 23.87%; normalized 74.00% ± 44.08% | 0.00% ± 0.00% both | Assumed as above | SD: not reproduced. Variance: consistent with the interval, though no single flag occurs |
| FPR reduction at 5× | 99% | Undefined; AEWMA worse | Undefined; both 0 | DERIVED | Not reproduced |
| Both 0% at 1× | 0% | 0% | 0% | Assumed as above | Reproduced |
| Small AEWMA bar at 4× (Fig. 4) | Small, non-zero | 0% | 0% | Assumed as above | Not observed in primary cells |

The FPR comparison is conditional. The paper does not state its window or attacker state, so matching definitions here means the frozen preregistered choices.

### 6.3 Post-hoc scan

This scan looks across all registered cells for agreement. **It is reporting, not selection**, and no cell found here changes the primary result.

{{T:scan}}

The 49 AEWMA cells near zero are those where capture is absent: the variance reading, θ ≥ 5μ_d and similar. In none of them does the paired static cell also fall inside the paper's interval.

## 7. Discrepancies and their explanations

Each entry is labelled:

- **EVIDENCED:** shown by validated records or replays.
- **DERIVED:** calculated from the model, not separately simulated.
- **HYPOTHESIS:** consistent with the evidence, untested.
- **UNRESOLVED:** no adequate explanation.

No hypothesis below was tested by changing a parameter, because that would be tuning. Any test needs a new preregistered decision.

{{T:e1_margins}}

### D1. E1 AEWMA TtD: 1.00 or 12.03, against 1.7

- **EVIDENCED, raw β gives exactly 1.** α_100 = 0.386, so the attacker's average weight jumps from 0.057 to 1.196 in one round (run range 1.182–1.213), above the flag threshold of 1.090 in every run.
- **EVIDENCED, normalized β gives about 12.** Effective β is 19.89, so α_100 = 0.0358 and the weight grows slowly. It crosses the threshold at about the twelfth round.
- **DERIVED, what 1.7 would require.** Detection in round 1 needs α > about 0.351. At σ_100 = 1.072 that corresponds to raw β of about 1.19. Close to that value run-to-run differences would straddle the threshold, giving a mix of 1 and 2. A 30/70 mix of 1 and 2 has mean 1.7 and SD 0.46, close to the paper's 1.7 ± 0.5.
- **HYPOTHESIS.** The paper's effective configuration sits close to this threshold. This is not established, and the published β = 1.0 under the raw reading does not reach it. The registered E4 detection sweep (Phase 4) covers a β grid, but must not be used to pick a best-fitting value.
- **UNRESOLVED.** Which reading or additional detail produces 1.7.

### D2. E1 static TtD: 8.04 against 8.5

- **EVIDENCED.** With C_t = {0}, an attacker's average weight is its weight to node 0. It starts near 5.80 and grows by about 3 per round towards 28.86, so detection falls on the eighth round, occasionally the ninth. SD is small because the attack increments are nearly deterministic.
- **DERIVED.** The paper's Fig. 3 shows honest static trust near 0.80 at round 100, implying w̄ of about 7.0, higher than ours. A higher start with the same growth would detect **sooner**, not later. Reaching 8.5 from 7.0 needs growth of about 2.6 per round rather than 3.
- **HYPOTHESIS.** The paper's consensus set may not be a single honest node, so an attacker's average might be diluted or vary more between runs. That would also fit its SD being about 4.5 times ours. The θ diagnostics here do not reach 8.5 (range 8.00–8.04).
- **UNRESOLVED.** Figures are read approximately, and the paper does not state θ.

### D3. E2 static FPR: 0% against 6.9%

- **EVIDENCED.** Honest weight to node 0 reaches about 17.5 by round 139 at 5× SD (from honest mean trust excluding node 0), far below the flag threshold of 28.86. This matches the preregistered 17.6.
- **EVIDENCED.** Longer exposure crosses it: 91% at 4× and 94% at 5× on [0, 139].
- **HYPOTHESIS.** An exposure between 40 and 140 rounds could give a low, partial flag rate. A rough calculation suggests about 70 volatile rounds at 5× SD. No registered cell tests that, and it was not run.
- **UNRESOLVED.** The paper's event timing, and whether its graph is degenerate.

### D4. E2 AEWMA FPR: 6% or 74% against 0.06% under the SD reading

- **EVIDENCED.** Consensus capture, Sec. 4.5. It needs identical attacker reports, high SD volatility and θ below the honest pair weight.
- **HYPOTHESIS.** The paper may use a larger θ, the variance reading of γ, or attackers that are not simultaneously active. Each removes capture here. Each also leaves static at 0%, so none alone explains both Table 4 values.
- **UNRESOLVED.** Whether the paper's design has capture at all. No E2 cell tests noisy attacker reports (E1 only), so how much the identical-report assumption (A-10) contributes under volatility is not measured directly.

### D5. Ordering reversal

- **EVIDENCED, conditional.** Under the frozen primary assumptions with the SD reading, AEWMA has higher FPR than static at 5× (paired differences +6.00 and +74.00). Under the variance reading both are 0.
- **DERIVED.** The two methods fail differently under the frozen assumptions. Static needs long cumulative exposure and is insensitive to attackers. AEWMA stays calm until capture, then fails completely.
- This is reported as a substantive finding about the frozen configuration, not as a finding about the authors' experiment.

## 8. Preregistered predictions

These were recorded in Phase 2 Sec. 9 and the graph-degeneracy note before any E1–E6 run.

| Prediction | Expected | Observed | Held? |
|---|---|---|---|
| E1 AEWMA raw β TtD | About 1 | 1.00 | Yes |
| E1 AEWMA normalized β TtD | About 12 | 12.03 | Yes |
| E1 static TtD | About 8 | 8.04 | Yes |
| E2 static, [100, 139], SD × 5 honest w̄ | About 17.6, FPR about 0% | About 17.5, 0.00% | Yes |
| E2 static, [0, 139], SD × 5 | Near 100% | 94.12% (16 of 17; node 0 cannot be flagged) | Yes, with that exception |
| E2 static, [75, 85], SD × 5 | About 0% | 0.00% | Yes |
| Low-ID static stress | Honest FPR near 100% from about round 107; attackers never flagged | 100%, rounds 106–107, 0% coverage | Yes |
| Shared θ: complete graph by rounds 6–8 | Yes | 94.8% of 140 rounds complete, implying about round 7 | Yes |
| Elapsed-rounds θ never degenerates | Yes | 0 degenerate runs | Yes |

AEWMA consensus capture was **not** predicted in Phase 2. The Phase 2 note did describe greedy selecting attackers when only attacker pairs lack edges, for the K-scaled static diagnostic, but not this AEWMA outcome.

## 9. FPR, detection, censoring and pre-existing flags

**FPR definitions (Phase 2 Sec. 6.2).** For honest set H and window [s, e]:

| Estimand | Definition |
|---|---|
| `ever_pct` (**primary**, A-14) | Honest nodes flagged in any round of [s, e], over \|H\| |
| `end_pct` | Flagged in round e, over \|H\| |
| `node_round_pct` | Flagged (node, round) pairs, over \|H\| × window length |
| `preexisting_count` | Flagged in round s − 1 |
| `fresh_pct` | Flagged in [s, e] and not pre-existing, over \|H\| |
| `conditional_pct` | Fresh, over \|H\| − pre-existing |
| Stake lost | Honest stake lost, reported separately from FPR |

\|H\| is 17 with active or dormant attackers, and 20 with none. Pooled denominators are 1,700 and 2,000 per 100-run cell.

**Detection definitions.** An attacker is pre-flagged if flagged before round 100, and is eligible if not flagged in round 99. Fresh TtD is measured only for eligible attackers. Pre-flagged attackers are never counted as TtD = 1. Eligible attackers never detected are censored at 40 rounds. Run TtD exists only when every eligible attacker is detected; others are counted, not imputed.

{{T:preflag}}

The only pre-flags are in `E2-c0df62f165` (static, [0, 139], SD × 5): 157 of 300 attacker-runs. In 22 runs no attacker was eligible, so fresh TtD is undefined there. Its TtD mean of 1.16 covers 78 of 100 runs, reflects cumulative volatility rather than the attack, and is not a detection result.

No attacker was censored in the primary E1 or E2 cells. Censoring appears in 33 E2 cells: static identity-stress, some diagnostics and some AEWMA mandatory alternatives, shown by the partial count and KM mean in the appendix.

## 10. A29: greedy versus exact MIS

**Scope:** 30 runs × 140 rounds per cell, with an exact solver under a 2,000,000-call budget. All rounds were certified.

{{T:a29}}

- **Named scenario (AEWMA raw β):** greedy matched the exact maximum size in all 4,200 of 4,200 certified rounds. The paper's Proposition 1 check holds in this one specified scenario.
- **Membership can still differ.** In 23 of those rounds greedy chose a different set of the same size, so the sets are not interchangeable.
- **Extra audits:** normalized β matched in all rounds with identical membership. Static had 3 size mismatches in 4,200 rounds and 45 membership differences, so greedy is **not** always optimal here.
- **Limit:** the audit covers no-volatility E1 settings only. It does not cover the E2 high-volatility rounds where capture occurs, which is where a greedy-versus-exact difference would matter most. Whether exact MIS would also select the coalition is untested.

## 11. Unresolved assumptions and limitations

**Assumptions the results depend on (`ASSUMPTION_REGISTER.md`):**

| ID | Assumption | Effect seen here |
|---|---|---|
| A-01 | β raw vs normalized | Decisive for E1 AEWMA: 1.00 vs 12.03 |
| A-03 | γ on SD vs variance | Decisive for E2 AEWMA: 6% or 74% vs 0% |
| A-04 | θ = 3μ_d shared; unspecified in the paper; provisional | Decisive for capture: 100%, 6–74%, 0% at 2, 3, 5μ_d |
| A-05, A-29 | Greedy MIS with lowest-index ties | Determines who wins degree ties; see Sec. 5.2 |
| A-06 | Literal average, with fallback when self-exclusion empties the set | Produces the 5.88% node 0 artefact |
| A-10 | Attacks are exactly y + δ | Creates the no-conflict coalition; noisy variant tested in E1 only |
| A-11 | Synthetic truth | Trust metrics are translation-invariant under additive noise; this is not a historical-data reproduction |
| A-12 | FPR window [100, 139] | Static FPR 0% vs 94% on [0, 139] |
| A-13 | 3 active attackers in E2 | AEWMA FPR occurs only with active attackers |
| A-14 | FPR = distinct honest ever flagged | Identified from the paper's 1/17 arithmetic, not stated |
| A-15 | Slashing rule | Sets the stake loss per flag |
| A-23 | Pre-flag eligibility | Matters only in the one [0, 139] cell |
| A-28 | Highest-ID attackers by default | Strong effect on both methods |

**Limitations:**

- **Not a full reproduction.** Simulation only, with synthetic truth; no historical ETH/USD data, no Solidity or gas results, and the authors' code was not consulted.
- **Phase 4 and 5 are not run.** E3, E4, E5 and E6 are out of scope, and Phase 4 needs separate approval.
- **Mechanism replays are examples.** Round-level detail comes from specific registered seeds. The run-level consistency covers all E2 runs, but "attacker in the set after the switch" counts rounds, including brief early presence, so it does not by itself prove the timing in every run.
- **Stored traces are limited.** Full per-round trust exists for 2 seeds per primary cell, so the plan's across-run trust and weight distributions are not available without replay.
- **Rough calculations.** Items marked DERIVED are hand or mean-field estimates, not simulations.
- **Figure-derived paper values.** Values read from the paper's figures are approximate.
- **CIs on all-or-nothing outcomes.** The registered t-interval is rough for near-binary per-run outcomes, and can extend below 0.
- **Integrity limits.** Manifests are hashed, not cryptographically signed. The raw archive has one copy on this machine, so it is not protected against disk loss until it is copied elsewhere.
- **Review scope.** The Phase 1 mutation check was not rerun, because no simulation code changed since it last passed. Results have not been independently re-executed.

## 12. Evidence

Under `reports/published/phase3_evidence/` (see `README.md` there for hashes and the archive location):

| Item | Path |
|---|---|
| Original release record, byte-identical | `RELEASE_RECORD.md` |
| Official tables and manifests, E1, E2, A29 | `official/` |
| Validation, verify and rerun logs; test results | `logs/` |
| Mechanism evidence | `mechanism/` |
| Figures | `figures/` |
| Generators | `reports/published/scripts/phase3_*.py` |

## Appendix: all E1 and E2 cells

C/P/N = runs complete / partial censored / none eligible. KM = Kaplan–Meier restricted mean TtD at the 40-round horizon. FPR columns use each cell's primary window. Labels keep their registered meaning: only PRIMARY-BY-PROVENANCE cells are primary, and DIAGNOSTIC cells are **not the paper's defined configuration**. The official CSVs hold every column, including all CIs.

{{T:appendix_e1}}

{{T:appendix_e2}}
