# Theory validation: definitions, properties and theorems

This file checks every formal statement in Sections 3–5 of the preprint (Ababneh et al., Research Square v1, DOI 10.21203/rs.3.rs-9152119/v1). Page numbers are the preprint's printed page numbers.

- **What "checked" means:** each statement has executable code, a recorded result and one verdict. A check is complete when it either passes or produces a reproducible counterexample. No test asserts a false claim as true.
- **Where the checks live:**
  - code: `theory/checks.py`
  - runner: `theory/run_theory.py`, then `theory/summarize_theory.py`
  - outputs: `results/theory/*.csv`
  - tests: `tests/test_theory_checks.py`, `tests/test_theorem2_counterexample.py`, `tests/test_graph_spec.py`, `tests/test_trust_spec.py`, `tests/test_algorithm_round.py`
- **Profile:** unless a row says otherwise, the profile is `paper_literal`. It uses an exact MIS, Eq. 1 with denominator |C_t|, raw Eq. 2 sums, γ multiplying the variance (Eq. 5) and raw σ. K = 0.2089 and θ = 0.0660 are calibrated assumptions (D1, D4), not paper values.

**Verdict labels.**

| Label | Meaning |
|---|---|
| supported | the statement holds as written |
| supported with added assumptions | it holds only under conditions the paper does not state |
| under-specified | it cannot be checked without a choice the paper does not make |
| counterexample found | a reproducible run violates it |

These verdicts are independent of the empirical labels in `paper_vs_ours.csv` ("matches", "same direction").

## Summary

| Element | Page | Verdict | One-line reason |
|---|---|---|---|
| Definition 1 (graph) | 6 | supported | weights stay finite, nonnegative and symmetric with a zero diagonal after every update in both engines |
| Definition 2 (consensus set = MIS) | 6 | supported (exact solver) | the exact solver matches brute force on 400 random graphs and on all 1,024 five-node graphs; greedy misses the optimum (audit counterexample: 3 vs 4 nodes) |
| Definition 3 / Eq. 1 | 6 | supported | hand-computed trust matches, e.g. exp(−2/3) under 1/\|C_t\| vs exp(−1) under D5 |
| Definition 4 / Eq. 3 (reputation inertia) | 7 | counterexample found | with Eqs. 1–2 as written, the trust change from one deviation does not shrink as 1/t; it does only with time-averaged weights. Eq. 3 is not dimensionless |
| Eq. 4 (static delay lower bound) | 8 | supported with added assumptions | holds for time-averaged static, but the bound is 1–4 rounds while the actual delay is 2–25; under literal Eq. 2 the attacker is flagged before the switch |
| Eq. 5 (variance ×γ) | 8 | supported | the variance reading gives exactly γ× variance |
| Property 1 / Eq. 6 | 8 | counterexample found | the bound does not depend on δ; attacks below K·ln(1/τ) are never detected; with ε = 0 even 1-round detection exceeds the bound for δ = 0.3–1.0 |
| Property 2 / Eq. 7 | 9 | under-specified (vacuous) | c is existential, so some c always works; the stated intent ("FPR decreases with γ") fails under the prose γ reading |
| Property 3 / Eq. 8 | 9 | counterexample found | for each node, \|S − S_pre\| < 0.01 within 3 rounds fails for 61% of nodes after a crash, and for 45% with no crash at all |
| Theorem 1 / Eqs. 13–14 | 11 | supported with added assumptions | holds for constant α; with adaptive α the weight converges to E[αd]/E[α], 35% below μ_d in a stationary mixture |
| Theorem 2 / Eq. 15 | 11 | counterexample found | δ = 0.1: bound 3.1 rounds, but 0 of 300 attackers detected in 40 rounds (mean trust 0.62 > τ) |
| Theorem 3 / Eq. 16 | 12 | counterexample found (reading-dependent) | holds trivially under `paper_literal` (AEWMA FPR is 0); violated at γ = 3–5 under the prose γ reading and in baseline-v1, where AEWMA > 0 = static |
| Theorem 4 / Eq. 17 | 12 | supported for the averaged curve only | the averaged curve recovers in 3 rounds, at the bound; only 39% of individual nodes recover within 3 rounds |
| Half-life τ½ = −ln 2 / ln(1−α) | 9–10 | supported | 0.4307 rounds at α = 0.8, matching a numerical decay trace to 1e-15 |
| "α < 0.1 only when σ > 7 σ_normal" | 19 | under-specified (D6) | true only for normalized σ; with raw σ the threshold is 372 σ_normal |
| "At 5×, α ≈ 0.8/(1 + 5σ_base) ≪ α_base" | 16 | under-specified (D6) | raw σ gives 0.73 (not ≪ 0.8); normalized σ gives 0.13 |
| O(1) storage per edge; static needs O(t) | 9, 19–20 | partly supported | AEWMA keeps 8 bytes per pair, independent of t; a running sum for Eq. 2 is also O(1) per edge, so the O(t) claim for static is wrong |
| O(N²) per round | 17–18 | supported | 4,950 updates at N = 100; update time grows about ×3.5 from N = 100 to 200. The exact MIS is not O(N²) in general (NP-hard); Table 2's "extractMIS O(N²)" can only be a heuristic |

## Details

### Definition 4 / Eq. 3: reputation inertia (`eq3_reputation_inertia.csv`)

The paper claims ΔS/S ≈ Δ/(t·μ_d·K) ∝ 1/t. Under Eqs. 1–2 as written, one round with extra deviation raises w̄ by some Δ̄ and gives S_new/S_old = exp(−Δ̄/K). That ratio does not depend on t.

**Measurement.** Node 5 deviated by 3.0 in one round after h calm rounds. The table gives the drop in log-trust, averaged over 20 seeds:

| History h | 10 | 25 | 50 | 100 | 200 | 400 |
|---|---|---|---|---|---|---|
| static, literal Eq. 2 sums | 14.36 | 14.32 | 14.32 | 14.36 | 14.34 | 14.41 |
| static, time-averaged (w/t) | 1.30 | 0.55 | 0.28 | 0.134 | 0.067 | 0.034 |
| AEWMA | 6.90 | 6.90 | 6.90 | 6.89 | 6.89 | 6.91 |

- **The 1/t law holds only for time-averaged weights.** h × drop is about 13–14 at every h. The paper's Definition 4 assumes this normalization ("w ≈ t·μ_d") without stating it.
- **With raw sums and a fixed K, there is no 1/t effect.** Instead, honest trust itself decays as exp(−t·μ_d/K). Under `paper_literal`, 95% of honest nodes are flagged in calm conditions (`results/v2/paper_literal`, E2 at γ = 1).
- **Eq. 3 is not dimensionless.** Δ, μ_d and K are all in report units, so Δ/(t·μ_d·K) has units of 1/units.

### Eq. 4: static detection lower bound (`eq4_static_lower_bound.csv`)

The bound Δ_d ≥ ⌈w_adv/(δ − ε̄)⌉ was computed per attacker, with w_adv = Σ (the attacker's mean disagreement with honest nodes) over the honest phase. Each cell is mean delay / mean bound (90 attackers):

| T_switch | 20 | 50 | 100 | 200 | 400 |
|---|---|---|---|---|---|
| static, time-averaged | 2.0 / 1.0 | 3.6 / 1.0 | 6.7 / 1.0 | 12.7 / 2.0 | 24.8 / 3.6 |
| static, literal sums | 1.0 / 1.0 | 1.0 / 1.0 | 1.0 / 1.0 | 1.0 / 2.0 | 1.0 / 3.6 |

- **Time-averaged static:** the bound always holds (0 of 450 attackers below it), and the delay grows linearly with history, as Property 1 says of static.
- **The bound is loose by a factor of 2–7.** It has no τ or K in it, so it cannot produce the paper's 9.0.
- **Literal sums:** every attacker (and every honest node) is already flagged before the switch, so the delay is 1. That is below the bound for T_switch ≥ 200, because the bound's assumption ("not yet flagged") fails.

### Eq. 5: volatility injection (`eq5_volatility_injection.csv`)

With `gamma_mode = variance`, the honest report variance ratio is exactly γ (5.000 and 50.000). With the prose reading (std × γ) it is γ² (25 and 2,500). `paper_literal` uses Eq. 5; `paper_prose_gamma` uses the prose.

### Property 1 / Eq. 6 and Theorem 2 / Eq. 15 (`theorem2_property1_per_attacker.csv`, `theorem2_property1_summary.csv`)

**Setup.** 100 seeds × 3 attackers for each δ. Inputs taken from each run: S_t0 is the attacker's trust in round 99, α_t is α in the switch round (for Eq. 6) or α_min over rounds 100–139 (for Eq. 15), w̄_pre = −K·ln S_t0, and ε̄ is the mean honest disagreement over rounds 90–99. An attacker never detected in the 40 attack rounds counts as a violation (censored at 40); it is not given a delay.

| δ | Detected | Theorem 2 bound (mean) | Theorem 2 violated | Property 1 violated, ε = 0 | ε = 1 | Attacker trust at round 139 |
|---|---|---|---|---|---|---|
| 0.1 | 0% | 3.13 | **100%** | 100% | 100% | 0.624 |
| 0.3 | 100% | 1.0 | 2% | 100% | 2% | 0.240 |
| 1.0 | 100% | 1.0 | 0% | 100% | 0% | 0.008 |
| 3.0 | 100% | 1.0 | 0% | 0% | 0% | 0.000 |

- **Theorem 2's proof step is wrong.** It says that once the attack starts the weight "increases by at least α_min(δ − ε̄) per round". But the per-round change is α_t(d_t − w_{t−1}), so the EWMA saturates at about δ and never grows past it.
- **Missing precondition.** Detection needs the saturated average weight to exceed K·ln(1/τ) = 0.191; the bound assumes this without saying so.
- **The counterexample.** At δ = 0.1 the weight saturates below that floor. The bound promises detection within about 3 rounds, yet no attacker is flagged in 40 rounds, and trust settles near 0.62 > τ. This is a permanent test fixture (`tests/test_theorem2_counterexample.py`).
- **Where the bound holds.** Above the floor (δ ≥ 0.3) it holds in 98–100% of cases.
- **Property 1 has no δ in it,** so it cannot hold for attacks below the floor. With ε = 0 it fails even for δ = 0.3–1.0: the bound is 0.6–0.9 rounds, and detection cannot take less than one round. The ε "small constant" is never specified (under-specified).

### Property 2 / Eq. 7 (`property2_volatility_tolerance.csv`)

"FPR(γ) ≤ c/(1 + β·γ·σ_normal) for some constant c > 0" holds for any finite FPR curve once c is large enough, so as written it says nothing. The table gives the smallest c that works and the paired change from γ = 1 to γ = 5 (100 seeds).

| Profile | AEWMA D12a at γ = 1…5 (%) | Smallest c | Change, γ 5 minus 1 |
|---|---|---|---|
| paper_literal | 0, 0, 0, 0, 0 | 0 | 0 (no change) |
| paper_prose_gamma | 0, 0, 2.3, 37.4, 87.3 | 95.5 | +87.3 [85.8, 88.8]: **rises** |
| historical_v1 | 0, 0, 2.1, 32.4, 85.2 | 93.2 | +85.2 [83.5, 86.8]: **rises** |

The stated intent ("FPR decreases inversely with volatility") holds trivially under the variance reading, where FPR is 0 everywhere. Under the prose reading it is contradicted.

### Property 3 / Eq. 8 and Theorem 4 / Eq. 17 (`property3_theorem4_per_node_recovery.csv`, `property3_theorem4_summary.csv`)

**Setup.** Each honest node is compared with its own trust in round 74, the last round before the crash (Eq. 8 literally). The crash runs over rounds 75–85 (11 rounds) at γ = 50. Recovery is the first round from 86 on with |S − S_74| < 0.01. The Theorem 4 bound is ⌈ln 0.01 / ln 0.2⌉ = 3. The control rows run the same seeds with no crash.

| Run | Node-runs | Ever recovered | Within 3 rounds | Mean rounds (recovered) | Corrected prediction |
|---|---|---|---|---|---|
| paper_literal, crash | 600 | 97.2% | **39.3%** | 5.7 | 2.7 |
| paper_prose_gamma, crash | 600 | 96.8% | **8.7%** | 6.9 | 4.3 |
| no crash (control) | 600 | 97.5% | **55.2%** | 4.6 | 0.6 |

- **The averaged curve does reach the bound.** Averaged over 30 runs, the honest trust curve recovers in 3 rounds under `paper_literal` and 4 under the prose reading, inside the paper's "3–5 rounds" (Fig. 5).
- **The per-node statement fails.** Eq. 8 and Theorem 4 are written per node. Even with no crash, only 55% of nodes come back within 0.01 of their own round-74 trust within 3 rounds. At α ≈ 0.8 each node's trust moves by more than 0.01 from round to round from honest noise alone. The single-round reference in Eq. 8 makes ε = 0.01 unreachable.
- **The proof drops two factors.** It needs (1 − α)^R·E₀·S_pre/K < ε, where E₀ is the excess weight left by the crash. Dropping E₀·S_pre/K and the trust nonlinearity yields the bound. Putting them back (the "corrected prediction" column) predicts 2.7 rounds for the variance reading and 4.3 for the prose reading. The paper's own text also reports "3–5 rounds" against a bound of "≤ 3".

### Theorem 1 / Eqs. 13–14 (`eq14_unrolled_aewma.csv`, `theorem1_convergence.csv`)

**The expansion is exact once w₀ is included.** Unrolled with the initial-weight remainder Π(1−α)·w₀, Eq. 14 matches the recursion to 1e-16 for t = 1–100. The coefficients sum to 1 − Π(1 − α_k), which is below 1 at finite t (0.58 at t = 1). The proof's "proper probability distribution" holds only in the limit, and only if Σα_k diverges.

**Stationary Monte Carlo** (N = 20, 2,000 rounds, 50 seeds, the second half used for μ_d):

| Setting | Mean final weight [95% CI] | μ_d | α-weighted mean E[αd]/E[α] | Gap |
|---|---|---|---|---|
| constant α = 0.8, noise 1.0 | 1.121 [1.075, 1.166] | 1.127 | 1.127 | −0.6% (μ_d inside CI) |
| adaptive α, noise 0.02 | 0.0224 [0.0215, 0.0233] | 0.0225 | 0.0225 | −0.6% (inside) |
| adaptive α, noise 1.0 | 1.108 [1.081, 1.134] | 1.127 | 1.113 | −1.7% (inside) |
| adaptive α, stationary mixture of noise 0.5 / 3.0 | **1.290 [1.157, 1.423]** | **1.973** | 1.328 | **−34.6%** |

- **The claim needs an extra assumption.** α_t is computed from the same reports that produce d_t, so the fixed point is E[α·d]/E[α], not E[d]. The two coincide only when α_t and d_t are uncorrelated, for example with constant α or near-constant σ_t.
- **The mixture is a counterexample.** It is a stationary disagreement distribution with finite variance, which is the theorem's own hypothesis, and the weight converges 35% below μ_d.
- **The proof's α_min is not guaranteed.** It needs a deterministic α_min > 0, but Gaussian reports have unbounded σ_t, so α_t has no positive lower bound. "σ_t is finite" in each round is not enough.

### Theorem 3 / Eq. 16 (`theorem3_fpr_suppression.csv`, `theorem3_summary.csv`)

**Setup.** The check is FPR_AEWMA(γ) ≤ FPR_static(γ)/(1 + β·γ·σ_normal). It covers every γ = 1–5, all three FPR estimands, both static tracks and both readings of σ_normal: raw (0.0188) or normalized (1). "Violated" means AEWMA's lower 95% limit exceeds the bound computed from static's upper limit.

- **paper_literal:** holds in all 60 cases, trivially, because AEWMA's FPR is 0.
- **paper_prose_gamma and historical_v1, against time-averaged static:** violated at γ = 3, 4, 5 for D12a and D12c, because static flags no one and AEWMA flags 2–87% (D12a).
- **Against literal static:** holds, because static flags 95–100% of honest nodes at every γ, so the bound is close to 95%.

The proof's flaw: scaling the weight contribution by α_t does not scale the probability of crossing a nonlinear threshold by the same factor. A damping factor on weights is not a bound on a rate.

### Complexity and storage (`complexity.csv`, `halflife.csv`, `alpha_claims.csv`)

**Per-round cost:**

| N | Edges | AEWMA update (µs/round) | Exact MIS, calm (µs/round) |
|---|---|---|---|
| 10 | 45 | 6.7 | 50 |
| 20 | 190 | 7.5 | 117 |
| 50 | 1,225 | 11.7 | 549 |
| 100 | 4,950 | 26.6 | 2,036 |
| 200 | 19,900 | 92.6 | 7,873 |

**Storage.**
- AEWMA keeps 8 bytes per ordered pair, whatever t is.
- The Eq. 2 running sum also keeps O(1) per edge. With a pair counter for the time-averaged variant, that is 2 floats per pair.
- The paper's claim that the cumulative model "requires O(t) storage" (p. 9) holds only if the full history is stored, which Eq. 2 never needs.

**Exact MIS cost.** Maximum independent set is NP-hard in general. Our exact solver certified every round in every run (synthetic N ≤ 100, IoT N = 48). The slowest graphs, sparse random graphs with N = 100, are not the ones these runs produce.

## What this means for the paper's claims

- **The algorithm itself is fully specified.** All four definitions, Eqs. 1–2 and 9–12, and Algorithm 1 have exact implementations, with hand-calculated tests.
- **The formal guarantees in Section 5 need assumptions the paper does not state:**
  - Theorem 1 needs α_t independent of the current disagreement.
  - Theorem 2 needs δ − ε̄ > K·ln(1/τ).
  - Theorem 4 holds only for an averaged curve, and only by dropping the excess-weight factor.
- **Theorem 3's conclusion depends on how γ is read.**
- **None of these failures is fixed in code.** The implementation follows the equations; the failures are documented, with reproducible counterexamples.
