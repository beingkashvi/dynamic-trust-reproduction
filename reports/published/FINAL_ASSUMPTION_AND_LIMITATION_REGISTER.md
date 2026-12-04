# Final assumption and limitation register

**Scope.** This consolidates every consequential implementation choice, every unstated paper detail and every limitation of the simulation-only reproduction of Ababneh et al., *Cluster Computing* 29:725 (2026). The frozen source of truth is `ASSUMPTION_REGISTER.md` (frozen v1, A-01 to A-33) together with `DECISIONS.md`. This page adds what each assumption turned out to do, from Phases 3–6. **No assumption was changed after results were seen**, and none was chosen for agreement with the paper.

## 1. Assumptions that decide outcomes

In each case the paper doesn't settle the point and different reasonable readings give materially different results. Both readings were run wherever they were predeclared, and neither is called the paper's configuration.

| ID | What the paper leaves open | Frozen choice | Observed effect | Size of effect |
|---|---|---|---|---|
| A-01 | Table 3 "β = 1.0": raw β in Eq. 11, or β* in Eq. 12 (effective β = β*/σ_normal ≈ 19.9) | **Both run as co-equal profiles** | E1 AEWMA TtD 1.00 (raw) against 12.03 (normalized). E3 recovery 3–5 against 6–8 rounds. E5 FPR falls with N under raw and rises under normalized. E6 1.00/1.78/2.00 against 12.03/14.96/16.00 | **Decisive** |
| A-03 | γ scales variance (Eq. 5, and the E3 text "variance spikes by 50×") or SD (Sec. 7.1 and the abstract's "5× standard deviation") | **Both run**. Textual anchors: SD for E2, E4 and E5; variance for E3 | E2 AEWMA FPR at 5× is 6% or 74% under SD and 0% under variance. E3 static ends above τ under variance and below it under SD. The E4 and E5 variance grids are all 0% | **Decisive** |
| A-04 | Conflict threshold θ (not in Table 3) | θ = 3·μ_d, shared by both methods. **Provisional** | Consensus capture appears at 3μ_d and vanishes at 5μ_d and 10μ_d in E2 (Phase 3 diagnostics); at 2μ_d capture is 100%. It also makes the static graph complete by about round 7, so the consensus set is a singleton. E4, E5 and E6 have no θ factor | **Decisive** for FPR and static degeneracy |
| A-05 / A-28 | Tie-breaking in greedy extraction; which node indices attackers hold | Lowest index wins ties; attackers on the **highest** indices. Random and low IDs are sensitivities | Static inverts when node 0 is an attacker: 100% honest FPR and 0% detection with low IDs, and 19/29/42% FPR with random IDs in E6. AEWMA capture rises with low IDs (E2 at 5× SD: raw 6% → 65%) | **Large** |
| A-10 | Attack reports exactly y + δ, or with noise | Exact y + δ; noisy variant only in E1 | Identical attacker reports form a coalition with no conflict edges, which is a precondition of capture. The noisy variant was not run under volatility | **Unmeasured under volatility** |
| A-12 / A-13 | E2 FPR window and attacker state (the text describes no attackers; Table 4's 0.06% implies 17 honest nodes) | Window [100, 139] with 3 active attackers; [75, 85] and [0, 139], and dormant or no attackers, all run | Static FPR 0% on [100, 139] but 94% on [0, 139]. AEWMA FPR occurs only with active attackers | **Decisive** for static FPR |
| A-14 | FPR statistic | Distinct honest nodes ever flagged per run (the paper's 1/17 arithmetic) | End-of-window and node-round FPR reported separately; they differ | Definition matters |
| A-15 | λ, initial stake, repeated slashing, removal | λ = 1/K_method, stake 1, repeated slashing, no removal | **Sets every stake figure**, for example 96.74% honest stake lost under SD × 50 with raw β. Not a property of the authors' contract | **All economic results** |
| A-19 | Integer attacker counts at 15% in E5 | Half-up: 2, 3, 8, 15. Floor (1 and 7) as sensitivity | At N = 10, one attacker gives no honest flags, while two give 66% (raw) at 5× SD | Large at small N |
| A-24 / A-26 | E3 horizon and recovery definition | T = 140; per-run recovery against round 74, strict, first crossing; sustained and per-node also reported | The SD of recovery is 2.3–3.0 under the registered definition, against 0.48–0.63 under a predeclared mean-reference alternative computed afterwards (not official) | Large on SD, small on mean |
| A-27 | Static's "volatility normalization" (p. 14) | Eq. 2 literally (no volatility term) | Static E6 TtD stays flat at about 8.03. **Not identifiable** from the paper | Explains the E6 static gap |
| A-30 | Fig. 6 axis: raw β or β* | Each reading sweeps its own axis, never mixed | The two axes give opposite FPR trends at 5× SD | **Decisive** for E4 |

## 2. Assumptions with small observed effect

| ID | Choice | Effect seen |
|---|---|---|
| A-02 | σ_normal from an independent 30-round calm run, median | The trial-prefix alternative changes E1 normalized TtD from 12.03 to 12.50 |
| A-06 | Literal Eq. 1 average including the zero self-weight | Self-excluded average: no change in E1 |
| A-07, A-08 | Algorithm 1 order; mean-centred σ_t | The PDF resolves A-08 (Alg. 1 line 1 is the mean) |
| A-09 | First malicious round 100 (101 as sensitivity) | 101 changes TtD by at most 0.01 |
| A-11 | Synthetic ground truth N(2000, 5), no historical ETH/USD data | Trust metrics are translation-invariant under additive noise. This is **not a historical-data reproduction** |
| A-16 | Weights start at 0; seeds 0..R−1; named RNG streams | Matched report streams across methods, checked seed by seed |
| A-17, A-33 | Literal cumulative static with K = 31.5; per-method K never recalibrated | The time-averaged static diagnostic never detects within 40 rounds |
| A-20 | Independent NumPy implementation; the authors' code was not consulted | Differences from the authors' code can't be ruled out |
| A-21 | Strict S < τ; underflow allowed | Equality cases are handled exactly |
| A-22 | Run is the unit; mean, sample SD, Student-t CI | t-intervals can leave 0–100% for near-binary FPR; post-hoc exact intervals are supplementary |
| A-23 | Attackers flagged before the switch are never credited as TtD = 1 | Matters only in one cell (E2 static [0, 139], 157 pre-flags) |
| A-25 | Crash rounds 75–85 inclusive, no attackers, 100 runs | An end at round 84 changes little |
| A-29 | Greedy-vs-exact audit on one named 30 × 140 scenario | Greedy optimality is unknown outside N = 20 and outside the audited no-volatility states |
| A-31, A-32 | E5 FPR inherits the E2 design; volatility on honest reports only | As for E2 |

## 3. Limitations of the evidence

**Scope:**

- **Simulation only.** Solidity, contract execution, gas and on-chain benchmarks are out of scope (`PHASE7_SCOPE_EXCLUSION.md`). Table 2 is not reproduced.
- **Synthetic data.** No historical price data. The paper gives no dates, cadence or preprocessing.
- **No author artifact.** The authors' repository, printed on pp. 10 and 16, was never consulted.

**Statistics:**

- **Unit of inference.** Inference is at the run level. Honest flags cluster almost entirely by run (in the audited capture runs, every honest node or none). Pooled node denominators such as 4,250 are **not independent trials**.
- **Zeros.** Zero events in 50 or 100 runs still allow up to 7.11% or 3.62% of runs to be affected (exact 95% upper limits).
- **Intervals.** Frozen Student-t intervals for ever-FPR extend below 0% or above 100% in **18 cells**: 3 in E2, 1 in E3, 9 in E4 and 5 in E5. The E2 cells are two sensitivities and one mandatory alternative, and Phase 3 didn't count them. The Phase 4 and Phase 5 errata counted 10 and 5. Post-hoc Clopper–Pearson run-level intervals are supplementary and don't replace the frozen ones.
- **Multiplicity.** Grids such as E4 and the E5 N series compare many correlated cells on shared seeds with no adjustment, so patterns across them are descriptive.
- **Figure values.** Values read from the paper's figures (Fig. 3 trust near 0.80, the Fig. 5 dip near 0.08, the Fig. 4 bar at 4×) are approximate and are labelled FIGURE-APPROX.

**Mechanism evidence:**

- **Project-generated, not independently replayed.** The consensus-capture audits (1,148 E2 runs, 713 E4 runs, 338 E5 runs) were produced by this project's code. Official tables reconcile the counts but don't show consensus membership per round.
- **Necessary condition, not explanation.** The E5 degree rule is a necessary condition under stated assumptions, not a proven explanation of every outcome.

**Data coverage:**

- **Traces.** Per-round trust is stored for 2 seeds per E1, E2, E5 and E6 cell, and for every E3 record. E1's Fig. 3 value is therefore not recomputed in Phase 8.
- **Exact MIS.** The exact solver was audited only at N = 20 without volatility (A29).
- **Timing.** One machine (Apple M2), N = 10–100, a project-generated post-hoc component profile.

**Mathematics:**

- **Counterexamples are targeted.** They are chosen to break claims and aren't typical cases.
- **Conditional results are this project's statements.** Prop. C1–C3 and the conditional Theorems 1 and 4 are new statements, accepted in independent review R6/R6b, not the authors' theorems.
- **Arithmetic convention.** Exact arithmetic on float inputs can differ from round-by-round float accumulation at exact ties (R6c).

**Preservation:**

- **No verified off-device backup for Phases 4 and 5.** Phase 3 has an iCloud copy that macOS reports as uploaded but that has not been verified from another device (`RAW_ARCHIVE_STATUS.md`).

**Attestation:**

- **Project-reported runs.** Test runs, gates, replays and the Phase 8 recomputation are project-reported. Independent reviewers corroborated parts of the evidence in each phase, but no reviewer has rerun the full repository.

## 4. Points the paper leaves unresolvable

These can't be settled without information the paper doesn't give:

- the meaning of β in Table 3 and the Fig. 6 axis;
- whether γ scales variance or SD in each experiment;
- θ;
- the FPR window and attacker state in E2;
- the slashing parameters;
- integer attacker counts;
- static's "volatility normalization";
- the recovery definition;
- the read-out round for static trust after the crash;
- the historical data used;
- the authors' simulator configuration.

**A matching value under one reading is not evidence that the authors used that reading.**
