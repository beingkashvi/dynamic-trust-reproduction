# Published paper to code matrix (Phase 0)

**Reference:** Ababneh, Almi'ani, Abasi, Kumar, *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, Cluster Computing (2026) 29:725, DOI 10.1007/s10586-026-06529-4.
`dynamic_trust_final_paper.pdf`, SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`, 17 pages.
Page numbers below are the journal's printed "Page N of 17". Equation numbers are the **journal's**.

**Scope of this matrix.** One row per published equation, definition, algorithm line, table entry, figure, experiment, theorem, quantitative claim and stated limitation. "Legacy code" is what exists in the repository today (built against an earlier version of the paper). This phase changes no code. Status says how the *existing* code relates to the *journal* text; it is not a verdict on whether the paper's claims hold.

**Labels** (from the task brief): PUBLISHED = stated in the PDF; ASSUMPTION = needed but not determined (see `ASSUMPTION_REGISTER.md`); DERIVED = follows from published equations; EXTENSION = not claimed by the paper.

**Legacy vs journal findings.** This matrix is a Phase 0 snapshot, updated after review R0 (2026-11-05).

- **Status and "Legacy code / tests":** these describe the *legacy* code, built against the earlier paper version.
- **Legacy observations:** any observation about results here comes from legacy runs under legacy settings (σ_noise = 0.02, one shared K). It is marked "Legacy" and is never evidence about the journal.
- **Journal findings:** none exist yet. From Phase 1 on, journal implementation status is tracked in the phase reports (`PHASE1_ENGINE.md`, …), and every journal result is marked "Journal".

**Status vocabulary**

| Status | Meaning |
|---|---|
| MATCHES | Legacy code implements the item as the journal states it (in at least one legacy mode); reusable as is |
| NEEDS JOURNAL CONFIG | The mechanism exists, but legacy defaults or values differ from the journal; a journal profile must set them |
| PARTIAL | Part of the item is implemented, part is missing |
| MISMATCH | Legacy behaviour contradicts the journal text |
| MISSING | Nothing implements or tests it yet |
| CLAIM | A theorem, property or experimental result to be tested, not "implemented"; legacy checks exist only where noted, and they used legacy settings and the earlier numbering |
| DEFERRED (J1-4) | Phase 7 (Solidity, gas) deferred until after the Phase 6 review (user J0-3, reviewer answer 7, `DECISIONS.md`); without it no full system-level reproduction can be claimed |
| NOT COMPUTATIONAL | Prose or literature claim with nothing to execute |

---

## 1. System model, definitions and threat model (Sec. 3)

| ID | Published item | Where | Label | Legacy code / tests | Expected behaviour or output | Status | Discrepancy / note | Phase |
|---|---|---|---|---|---|---|---|---|
| M-01 | N oracles O_1..O_N; rounds t ∈ {1,…,T}; reports x_i,t ∈ ℝ; consensus ŷ_t approximates unknown truth y_t | p. 4, Sec. 3.1 | PUBLISHED | `dtd/simulation.py::run_simulation` (rounds indexed 0..T−1) | Engine processes T rounds of N reports | NEEDS JOURNAL CONFIG | Sec. 3.1 counts rounds from 1; Sec. 7.3 and Figs. 3 and 5 count from 0 (A-09) | 1–2 |
| M-02 | Def. 1: G_t = (O, E_t, W_t); E_t = {e_ij : i ≠ j} (complete); W_t: E_t → ℝ≥0, w_ij,t = dissimilarity up to round t | pp. 4–5 | PUBLISHED | `dtd/core.py::update_aewma_weights`, `update_static_sums`, `check_weight_invariants`; `tests/test_graph_spec.py::test_weight_invariants_hold_every_round_in_both_engines` | Symmetric, finite, nonnegative weights, zero diagonal | MATCHES | – | 1 |
| M-03 | Def. 2: C_t = maximum independent set of G_t^θ; edge iff w_ij,t ≥ θ; ∀ i,j ∈ C_t: w_ij,t < θ; "C_t is obtained in practice via the greedy approximation algorithm analyzed in Sect. 4.3" | p. 5 | PUBLISHED (θ value: ASSUMPTION A-04) | `core.build_conflict_matrix` (≥ θ, no self-edge); `mis.greedy_mis`, `mis.exact_mis_search`; `tests/test_graph_spec.py::test_threshold_equality_is_a_conflict_and_no_self_conflict` | Conflict iff w ≥ θ; C_t independent | NEEDS JOURNAL CONFIG | Legacy `paper_literal` profile uses the **exact** solver; the journal makes greedy the operative algorithm (A-05). θ is not published | 1 |
| M-04 | Def. 3 / Eq. 1: S_i,t = exp(−w̄_i,t / K), w̄_i,t = (1/\|C_t\|) Σ_{j∈C_t} w_ij,t, K > 0, S ∈ [0,1] | p. 5 | PUBLISHED | `core.average_weights_literal` (literal, w_ii = 0 counted in \|C_t\|), `core.average_weights` (self-excluded, v1); `tests/test_trust_spec.py::test_literal_eq1_member_uses_denominator_c` | Literal denominator \|C_t\| | MATCHES (literal mode) | K per method is now published (Table 3); legacy calibrates one shared K (A-06, Table 3 rows) | 1 |
| M-05 | Eq. 2: w_ij,t = w_ij,t−1 + \|x_i,t − x_j,t\| (cumulative static of ref. [7]) | p. 5 | PUBLISHED | `core.update_static_sums`, `static_mode` "raw" (literal) or "mean" (time-averaged, v1 default); `tests/test_trust_spec.py::test_literal_static_uses_raw_sums_in_graph_and_trust` | Running sum, no division by t | MATCHES (raw mode) | v1 default "mean" is not Eq. 2 (A-17) | 1 |
| M-06 | Def. 4 / Eq. 3: w_ij,t ≈ t·μ_d; ΔS_i,t / S_i,t ≈ Δ / (t·μ_d·K) ∝ 1/t | p. 5 | CLAIM | `theory/checks.py::eq3_rows`; `tests/test_theory_checks.py::test_eq3_literal_eq2_change_does_not_shrink_with_history` | Measure relative trust change from one deviation vs history length | CLAIM | Legacy check used legacy K and noise | 6 |
| M-07 | Honest majority \|H\| > \|A\| | p. 5, Sec. 3.2 | PUBLISHED | none | Config validation | MISSING | E6 uses up to 7 of 20 (still a majority) | 1 |
| M-08 | Sec. 3.2.1: adversary honest for t ∈ [0, T_switch]; at t = T_switch + 1 reports x_adv = y_t + δ | p. 5 | PUBLISHED | `simulation.generate_reports`: attack from round index ≥ T_switch, report = truth + δ + σ_noise·z | Exact y_t + δ from the first malicious round | MISMATCH | Legacy adds honest-size noise to attack reports (A-10); switch-round convention differs between Sec. 3.2.1 and Sec. 7.1 (A-09) | 2 |
| M-09 | Eq. 4: Δ_d ≥ ⌈w_adv / (δ − ε̄)⌉, w_adv = Σ_{t=1}^{T_switch} ε_t | p. 5 | CLAIM | `theory/checks.py::eq4_rows` | Static delay vs bound per attacker | CLAIM | Legacy settings | 6 |
| M-10 | Sec. 3.2.2: flash crash has **no malicious actors**; variance of honest reports increases; Eq. 5: σ²_{t_c} = γ·σ²_normal, γ ≫ 1 | p. 5 | PUBLISHED | `simulation.gamma_factor` ("variance" → SD × √γ; "std" → SD × γ); `tests/test_theory_checks.py::test_eq5_variance_reading_multiplies_variance` | Both readings available | MATCHES (both modes) | Conflicts with Sec. 7.1 "standard deviation … increases by factor γ" (A-03); E2 uses 17 honest nodes, so attackers are present there (A-13) | 1–2 |
| M-11 | Property 1 / Eq. 6: TtD(δ) ≤ ln(τ / S_i,t0) / ln(1 − α_t) + ε | pp. 5–6 | CLAIM | `theory/checks.py::attack_bound_rows`; `tests/test_theory_checks.py::test_property1_bound_uses_alpha_of_the_switch_round` | Bound vs measured TtD; small-δ case | CLAIM | Bound has no δ; ε unspecified | 6 |
| M-12 | Property 2 / Eq. 7: FPR(γ) ≤ c / (1 + β·γ·σ_normal), some c > 0 | p. 6 | CLAIM | `theory/checks.py::property2_rows` | Fully specified versions only | CLAIM | Existential c | 6 |
| M-13 | Property 3 / Eq. 8: \|S_i,t_end+R − S_i,t_start−1\| < ε | p. 6 | CLAIM | `dtd/metrics.py::node_recovery`; `theory/checks.py::recovery_rows` | Per-node and mean-trajectory recovery | CLAIM | – | 4, 6 |

## 2. Mechanism (Sec. 4)

| ID | Published item | Where | Label | Legacy code / tests | Expected behaviour or output | Status | Discrepancy / note | Phase |
|---|---|---|---|---|---|---|---|---|
| M-14 | Eq. 9: w_ij,t = (1 − α_t)·w_ij,t−1 + α_t·\|x_i,t − x_j,t\| | p. 6 | PUBLISHED | `core.update_aewma_weights` (+ `_reference`); `tests/test_core.py::test_aewma_two_nodes` | Exact recursion | MATCHES | – | 1 |
| M-15 | α_t ∈ (0, 1] | p. 6 | PUBLISHED | none | Reject α_base ∉ (0,1], β < 0 | MISSING | Validation only | 1 |
| M-16 | "the cumulative model … requires O(t) storage"; AEWMA keeps one scalar, O(1) | p. 6 | CLAIM | `theory/checks.py::complexity_rows` | Storage per edge for both | CLAIM | Table 1 (p. 2) lists static storage as O(N²); Eq. 2 also admits a running sum | 6 |
| M-17 | Half-life τ½ = −ln 2 / ln(1 − α_t); ≈ 0.43 rounds at α = 0.8 | p. 6 | DERIVED check | `theory/checks.py::halflife_rows`; `tests/test_theory_checks.py::test_half_life_formula_matches_decay_trace` | 0.4307 | MATCHES (checked) | Recomputed in Phase 0: 0.430677 | 6 |
| M-18 | Eq. 10: σ_t = sqrt((1/N) Σ_k (x_k,t − μ_t)²), μ_t = (1/N) Σ_k x_k,t | p. 6 | PUBLISHED | `core.compute_volatility` (`np.std`, ddof = 0); `tests/test_core.py::test_volatility_is_population_std` | Population SD about the mean, all N reports | MATCHES | Legacy computes over "active" nodes; identical when nobody is removed (journal: no removal) | 1 |
| M-19 | Eq. 11: α_t = α_base / (1 + β·σ_t) | p. 6 | PUBLISHED | `core.compute_alpha` | – | MATCHES | β semantics (A-01) | 1 |
| M-20 | σ_t → 0 ⇒ α_t ≈ α_base; σ_t → ∞ ⇒ α_t → 0 | p. 6 | DERIVED | none explicit | Monotone decreasing α in σ | MISSING (test) | – | 1 |
| M-21 | Sec. 4.1.1 / Eq. 12: β = β* / σ_normal, β* ≈ 1.0; σ_normal = **median** of per-round report SDs over a trailing calibration window (e.g. 30 days of rounds); then α_t = α_base / (1 + β*γ); halved at γ = 1; < 0.1 only when γ > 7 | p. 7 | PUBLISHED (window: ASSUMPTION A-02) | `core.effective_sigma` "normalized" with `sigma_calm` = **mean** σ over rounds T/2..T−1 of a calibration run (`dtd/calibration.py`) | σ_normal from median over a declared window | MISMATCH | Mean vs median; window not the journal's (A-01, A-02) | 1–2 |
| M-22 | Recalibrate σ_normal periodically (weekly) or by rolling median | p. 7 | PUBLISHED (deployment advice) | none | Not used in the paper's experiments as far as the text says | NOT COMPUTATIONAL | Could be an EXTENSION | – |
| M-23 | Eq. 13: if S_i,t < τ, Penalty_i,t = Stake_i × (1 − exp(−λ·w̄_i,t)) | p. 8 | PUBLISHED (λ: ASSUMPTION A-15) | `core.compute_penalty`; repeated each flagged round in `simulation.run_engine`; `tests/test_algorithm_round.py::test_repeat_slashing_uses_current_stake` | Penalty on current stake, every flagged round | MATCHES | λ value not published; Listing 3 also subtracts each time (supports repeated slashing) | 1 |
| M-24 | Alg. 1 line 1: μ_t ← **mean**(X_t) | p. 8 | PUBLISHED | `core.compute_volatility` | Mean-centred | MATCHES | The brief said "median"; the PDF says mean (see manifest) | 1 |
| M-25 | Alg. 1 line 2: σ_t ← std_dev(X_t) | p. 8 | PUBLISHED (estimator fixed by Eq. 10) | `core.compute_volatility` | Population SD | MATCHES | – | 1 |
| M-26 | Alg. 1 line 3: α_t ← α_base / (1 + βσ_t) | p. 8 | PUBLISHED | `core.compute_alpha` | – | MATCHES | – | 1 |
| M-27 | Alg. 1 lines 4–7: for each pair, diff ← \|x_i − x_j\|; w_ij,t ← (1 − α_t) w_ij,t−1 + α_t·diff | p. 8 | PUBLISHED | `core.update_aewma_weights` | – | MATCHES | Static baseline replaces line 6 with Eq. 2 (Sec. 7.2) | 1 |
| M-28 | Alg. 1 line 8: C_t ← GreedyMIS(G_t^θ) | p. 8 | PUBLISHED | `mis.greedy_mis` (v1 profile); `simulation.consensus_set_among` | Greedy on current thresholded graph, selection order logged | NEEDS JOURNAL CONFIG | Legacy `paper_literal` / `paper_prose_gamma` use the exact solver; selection order is not logged | 1 |
| M-29 | Alg. 1 line 9: S_i,t ← exp(−w̄_i,t / K) for all i (uses C_t from line 8) | p. 8 | PUBLISHED | `simulation.run_engine`; `tests/test_algorithm_round.py::test_trust_uses_new_weights_and_new_consensus_set_in_same_round` | – | MATCHES | – | 1 |
| M-30 | Alg. 1 line 10: slash nodes where S_i,t < τ (strict) | p. 8 | PUBLISHED | `tests/test_algorithm_round.py::test_flag_threshold_is_strict` | S = τ not slashed | MATCHES | – | 1 |
| M-31 | Alg. 1 line 11: ŷ_t ← median({x_i,t : O_i ∈ C_t}) | p. 8 | PUBLISHED | `core.consensus_value` (`np.median`); `tests/test_algorithm_round.py::test_median_of_even_consensus_set` | Even size: mean of the two middle values (A-21) | MATCHES | – | 1 |
| M-32 | Fig. 2 order: volatility → α → edge weights → trust → slash → extractMIS → median | p. 7 | PUBLISHED | Legacy follows Alg. 1 (MIS before trust) | – | MATCHES (Alg. 1) | Fig. 2 contradicts Alg. 1 (A-07) | 1 |
| M-33 | Fig. 1: N = 20, \|A\| = 3; oracles 1, 2, 3 and 17 drawn honest (green), oracle 20 drawn adversarial (red); MIS module produces C_t and ŷ_t = median(C_t) | p. 4 | PUBLISHED (figure) | `dtd/config.py::attacker_ids` (last \|A\| indices) | Weak evidence for attacker identities at the highest indices | MATCHES (weakly) | A-28 | 2 |
| M-34 | Sec. 4.3: greedy minimum-degree: repeatedly add the min-degree vertex of the current thresholded graph, remove it and its neighbours; ties by node index; O(N²) | p. 8 | PUBLISHED | `mis.greedy_mis_reference` (one vertex at a time), `mis.greedy_mis_fast` (adds all isolated vertices in one batch; same set); `tests/test_mis.py`, `tests/test_graph_spec.py::test_greedy_variants_agree_and_stay_approximations` | Same set as reference; order log | PARTIAL | Selection order is not recorded; output is sorted. Fast path's internal order differs from the textbook order (set identical) | 1 |
| M-35 | Caro–Wei: \|C_t\| ≥ Σ_v 1/(d(v)+1) ≥ N/(Δ+1) | p. 8 | PUBLISHED (cited theorem) | none | Holds for every greedy output | MISSING (test) | – | 1 |
| M-36 | (Δ+2)/3 approximation ratio on degree-bounded graphs [31]; O(N/log²N) needs other algorithms [32] | p. 8 | PUBLISHED (cited) | none | Optional small-graph check | MISSING | Literature result; low priority | 6 |
| M-37 | Proposition 1: if honest pairs have w < θ and every adversary–honest pair has w ≥ θ, greedy returns C_t = H exactly | p. 8 | CLAIM (with proof) | `tests/test_graph_spec.py::test_audit_counterexample_greedy_is_not_maximum` (general case) | Deterministic tests inside and outside the conditions | CLAIM | – | 6 |
| M-38 | "across 4,200 simulated rounds of the whitewashing scenario (30 runs × 140 rounds, N = 20), greedy extraction returned an independent set of optimal size in every round" | pp. 8–9 | CLAIM | `mis.exact_mis_search` (audit solver exists) | Per-round greedy size vs exact size, both methods | CLAIM | Method and θ not stated | 3, 5 |

## 3. Theory (Sec. 5)

| ID | Published item | Where | Label | Legacy code / tests | Expected behaviour or output | Status | Discrepancy / note | Phase |
|---|---|---|---|---|---|---|---|---|
| M-39 | Theorem 1 / Eq. 14: lim_{t→∞} E[w_ij,t] = μ_d for stationary disagreement with finite variance | p. 9 | CLAIM | `theory/checks.py::theorem1_rows`; `tests/test_theory_checks.py::test_theorem1_constant_alpha_converges_but_adaptive_mixture_does_not` | Constant α vs adaptive α correlated with d | CLAIM | Legacy calls this "Theorem 1 / Eq. 13" | 6 |
| M-40 | Eq. 15: w_ij,t = α_t d_t + (1 − α_t) α_{t−1} d_{t−1} + …; Σ_k α_{t−k} Π_{l<k}(1 − α_{t−l}) = 1; α_t ≥ α_min > 0 | p. 9 | CLAIM | `theory/checks.py::eq14_rows`; `tests/test_theory_checks.py::test_eq14_unrolled_expansion_equals_recursion` | Finite-horizon expansion needs the initial-state term | CLAIM | Legacy calls this "Eq. 14" | 6 |
| M-41 | Theorem 2 / Eq. 16: TtD ≤ ⌈(−ln τ − w̄_pre/K) / ((δ − ε̄)·α_min/K)⌉; proof: weight rises by ≥ α_min(δ − ε̄) per round | p. 9 | CLAIM | `theory/checks.py::attack_bound_rows`; `tests/test_theorem2_counterexample.py` | Low-δ counterexample | CLAIM | Legacy calls this "Eq. 15" | 6 |
| M-42 | Theorem 3 / Eq. 17: FPR_AEWMA(γ) ≤ FPR_static · 1/(1 + βγσ_normal); proof treats static as α = 1 | p. 9 | CLAIM | `theory/checks.py::theorem3_rows` | Proof audit; counterexample against the cumulative comparator | CLAIM | Legacy calls this "Eq. 16" and tested it against the time-averaged and raw static tracks with legacy settings | 6 |
| M-43 | Theorem 4 / Eq. 18: R_recover ≤ ⌈ln(K·ε / (S_i,pre·E_0)) / ln(1 − α_base)⌉, E_0 = w̄_i,t_end − w̄_i,pre; example α_base = 0.8, E_0 ≈ 2.9, K = 1.19, S_pre ≈ 0.94, ε = 0.01 ⇒ 4 rounds; measured 4.7 ± 0.8 | pp. 9–10 | CLAIM | `theory/run_theory.py` and `experiments/v2/paper_experiments.py::THEOREM4_BOUND` hard-code **3**; `theory/checks.py::recovery_rows` has a "corrected_prediction" close to Eq. 18 but with α_post instead of α_base | Eq. 18 bound = 4 for the paper's example (recomputed: 3.376 → 4) | MISMATCH | Legacy bound and label come from the earlier formula | 4, 6 |

## 4. Smart contract (Sec. 6, Table 2)

| ID | Published item | Where | Label | Legacy code / tests | Expected behaviour or output | Status | Discrepancy / note | Phase |
|---|---|---|---|---|---|---|---|---|
| M-44 | Eq. 19 / Listing 1: α(σ) = α_base/(1 + βσ) in 1e18 fixed point (`denom = PRECISION + beta*sigma/PRECISION`) | p. 10 | PUBLISHED | none | – | DEFERRED (J1-4) | Phase 7 | 7 |
| M-45 | Listing 2: `_updateEdgeWeight` fixed-point AEWMA | p. 10 | PUBLISHED | none | – | DEFERRED (J1-4) | – | 7 |
| M-46 | Listing 3: `_applySlashing`: `expTerm = _expApprox(lambda*avgWeight/PRECISION)`, `penalty = stake*(PRECISION − expTerm)/PRECISION`, `stake -= penalty`, event | p. 10 | PUBLISHED | none (Python Eq. 13 only) | – | DEFERRED (J1-4) | Listing has no `S < τ` guard inside; the caller is not shown | 7 |
| M-47 | Sec. 6.2: registration with stake (default minimum 1 ETH), Taylor-series exp, packed keys key = i × 10000 + j, Newton square root, batch trust updates in `completeRound()`, deterministic greedy `extractMIS()` | p. 10 | PUBLISHED | none | – | DEFERRED (J1-4) | Initial stake 1.0 in simulation is consistent with the 1 ETH default (A-15) | 7 |
| M-48 | Table 2 gas (N = 20, Hardhat, Solidity 0.8.19, optimizer 200): registerOracle 112,450; submitReport 64,830; _calculateVolatility 48,200; _calculateAdaptiveAlpha 5,120; _updateEdgeWeight 12,350; _calculateTrustScore 8,740; _slashOracle 21,600; completeRound 2,847,000; extractMIS 186,500 | p. 8 | PUBLISHED | none | – | DEFERRED (J1-4) | – | 7 |
| M-49 | completeRound performs C(20,2) = 190 edge updates; "190 × 12,350 ≈ 2.35M" | p. 10 | DERIVED check | none | 190 × 12,350 = 2,346,500 | MATCHES (arithmetic) | Text says each update is one 2,900-gas SSTORE but multiplies by the 12,350 per-update figure | 7 |

## 5. Experiments (Sec. 7, Tables 3–4, Figs. 3–6)

| ID | Published item | Where | Label | Legacy code / tests | Expected behaviour or output | Status | Discrepancy / note | Phase |
|---|---|---|---|---|---|---|---|---|
| M-50 | Simulator: Python with NetworkX and NumPy; ground truth y_t from historical ETH/USD (Chainlink, CoinGecko) | p. 11, Sec. 7.1 | PUBLISHED | NumPy only; y_t ~ N(2000, 5) i.i.d. (legacy D8/D13) | – | NEEDS JOURNAL CONFIG | No dates, cadence or preprocessing given (A-11, A-20) | 2 |
| M-51 | Volatility events: "standard deviation of honest reports increases by factor γ ∈ [1, 5]" | p. 11 | PUBLISHED | `gamma_mode` "std" | – | MATCHES (std mode) | Conflicts with Eq. 5 (A-03) | 2 |
| M-52 | Honest: N(0, σ_noise) noise; attackers honest for t < T_switch, bias δ for t ≥ T_switch | p. 11 | PUBLISHED | `generate_reports` | First malicious round = T_switch | PARTIAL | Attack noise (A-10); round base (A-09) | 2 |
| M-53a | Table 3: N = 20 | p. 11 | PUBLISHED | `default_params` | – | MATCHES | – | 2 |
| M-53b | Table 3: \|A\| = 3 | p. 11 | PUBLISHED | `default_params` | – | MATCHES | – | 2 |
| M-53c | Table 3: α_base = 0.8 | p. 11 | PUBLISHED | `default_params` | – | MATCHES | – | 2 |
| M-53d | Table 3: β = 1.0 | p. 11 | PUBLISHED (raw vs β*: A-01) | `default_params` (raw) | – | NEEDS JOURNAL CONFIG | Two predeclared profiles | 2 |
| M-53e | Table 3: τ = 0.4 | p. 11 | PUBLISHED | `default_params` | – | MATCHES | – | 2 |
| M-53f | Table 3: σ_noise = 0.052 | p. 11 | PUBLISHED | `default_params` = **0.02** | – | MISMATCH | Legacy value came from the authors' code (D8) | 2 |
| M-53g | Table 3: δ = 3.0 | p. 11 | PUBLISHED | `default_params` = 3.0 | – | MATCHES | Legacy provenance was the authors' code; now published | 2 |
| M-53h | Table 3: K = 1.19 (AEWMA) / 31.5 (static), footnote 1: calibrated per method for comparable honest steady-state trust | p. 11 | PUBLISHED | `calibration.calibrate` shared K = μ/(−ln 0.9) ≈ 0.2089; `K_by_method` hook exists (λ = 1/K_method) | Use published constants directly | MISMATCH | Legacy D1 explicitly rejected per-method K | 2 |
| M-53i | Table 3: attack start round 100 | p. 11 | PUBLISHED | `T_switch` = 100 (first malicious index 100) | – | MATCHES | Indexing (A-09) | 2 |
| M-53j | Table 3: T = 140 | p. 11 | PUBLISHED | `default_params` | – | MATCHES | – | 2 |
| M-53k | Table 3: 100 Monte Carlo runs | p. 11 | PUBLISHED | E1/E2/E6 100; E3 **30** | – | PARTIAL | E3 published with 100 runs | 2–4 |
| M-54 | Results reported as mean ± 1 SD over 100 runs with 95% CI of the mean | p. 11 | PUBLISHED | legacy summaries (mean, CI) | Mean, sample SD, t-CI (A-22) | PARTIAL | Table 4's CIs equal mean ± t·SD/√100, but at one decimal a per-attacker unit (n = 300) rounds to the same intervals, so the unit is not identifiable from the CIs; only the wording "over 100 independent Monte Carlo runs" supports the run as the unit (A-22) | 2 |
| M-55 | TtD: rounds of malicious behaviour until trust < τ, inclusive (first post-switch round = 1) | p. 11; Table 4 footnote p. 12 | PUBLISHED | `metrics.detection_record` (inclusive); `tests/test_metrics_contract.py::test_detection_in_first_attacked_round_is_one` | Pre-flagged attackers not credited (A-23) | PARTIAL | No check whether the attacker was already flagged before the switch | 2 |
| M-56 | FPR: % of honest nodes incorrectly flagged as malicious during high-volatility events | p. 11 | PUBLISHED (window, timing: A-12, A-14) | `metrics.fpr_ever_flagged` (D12a), `fpr_end_flagged` (D12b), `fpr_node_rounds` (D12c) | Per-trial distinct honest nodes | PARTIAL | Window and attacker presence unresolved | 2 |
| M-57 | Comparison: same graph architecture and MIS logic; only the edge update differs | p. 11 | PUBLISHED | one engine, `method` switch | Shared θ and solver; method-specific K | MATCHES | θ meaning under cumulative weights (A-04, A-17) | 1–2 |
| M-58 | E1 / Fig. 3 / Table 4: whitewashing at t = 100; static 8.5 ± 0.6 [8.4, 8.6]; AEWMA 1.7 ± 0.5 [1.6, 1.8]; 80%; "95% of runs detect within 2 rounds"; caption: AEWMA crosses τ within 2 rounds, static 9 | pp. 11–12 | CLAIM | `experiments/v2/paper_experiments.py::run_e1` (legacy settings) | 100 trials, both methods, same reports | CLAIM | Legacy targets were 9.0 vs 1.7 (stale) | 3 |
| M-59 | FPR granularity: 17 honest nodes, one flag = 1/17 ≈ 5.9% in that run; AEWMA 0.06% = a single honest flag across 100 runs | p. 11 | PUBLISHED + DERIVED | none | 1 flag in 1 of 100 runs: mean 0.0588%, sample SD 0.588% (recomputed) | MISSING (test) | Rules out node-round FPR as the Table 4 metric (A-14) | 2 |
| M-60 | E2 / Fig. 4 / Table 4: γ = 1×…5×, 100 runs, 95% CI bars; both 0% at 1×; static 6.9% ± 8.5% [5.2, 8.6] at 5×; AEWMA 0.06% ± 0.59% [0.0, 0.2]; 99% reduction; Fig. 4 shows a small AEWMA bar at 4× as well | pp. 11–12 | CLAIM | `run_e2` (legacy: **A = 0**, 20 honest; window 100–139) | 17-honest primary design (A-13) | CLAIM | Legacy targets were 7.1% vs 0.4% (stale) | 3 |
| M-61 | "At 5× volatility, α_t drops from α_base = 0.8 to approximately 0.8/(1 + 5σ_base) ≪ α_base" | p. 12 | CLAIM | `theory/checks.py::alpha_claim_rows` | Raw β = 1, σ_base = 0.052 gives 0.635 (not ≪ 0.8); normalized gives 0.133 | CLAIM | Evidence for A-01 and A-03 | 3 |
| M-62 | E3 / Fig. 5: flash crash rounds 75–85; "honest report variance spikes by 50×" (text) / "50× volatility" (figure); 100 runs; 95% CI bands; AEWMA ≈ 0.94 before; recovers to within ε = 0.01 in 4.7 ± 0.8 rounds [4.5, 4.9]; static ≈ 0.85 before, ≈ 0.22 ± 0.03 after, "every honest node would be slashed"; plot shows rounds 0–~120 and AEWMA mean trust dipping to ≈ 0.08 (below τ) during the crash | pp. 12–13 | CLAIM | `run_e3` (legacy: **30** runs, T = 120, A = 0) | 100 runs; per-node and mean recovery; harm during crash | CLAIM | Legacy targets 0.92 / 0.78 / "3–5" (stale); horizon A-24; window A-25 | 4 |
| M-63 | E4 / Fig. 6: β ∈ [0.1, 2.0] × γ ∈ [1×, 5×]; 100 configurations, 50 runs each (5,000); regimes: β < 0.5 under-damped, β ≈ 1.0 optimal, β > 1.5 over-damped with slower detection | p. 13 | CLAIM | `run_e4` (grid 0.1..2.0 step 0.1 × γ 1..5, 50 runs ✓, plus a detection sweep) | Grid, axis semantics declared | CLAIM | Axis is labelled β; Sec. 4.1.1 calls the plateau β* ∈ [0.8, 1.3] (A-01, A-30) | 4 |
| M-64 | E5: N ∈ {10, 20, 50, 100}, \|A\|/N = 0.15, 50 runs each; AEWMA TtD 1.0 ± 0.0, 1.8 ± 0.4, 1.7 ± 0.5, 1.9 ± 0.3; FPR at 5× < 0.15% (0.12% at N = 100); static 5.4%–8.7%; O(N²); 4,950 edge updates at N = 100 | pp. 13–14 | CLAIM | `run_e5` (grid adds N = 40, 60; 2 and 8 attackers at N = 10, 50) | 4,950 recomputed ✓ | CLAIM | Legacy targets 0.4 / 0.8 / 7.1 / 11.3 and TtD range 1.7–2.1 (stale); A-19, A-31 | 5 |
| M-65 | E6: \|A\| ∈ {3, 5, 7} of N = 20, switch at 100; AEWMA 1.7 ± 0.5, 2.0, 2.0; static 8.4 (\|A\| = 3) → 10.7 (\|A\| = 7); 81% at 7; σ_t at the attack round rises and α_t "decreases slightly via Eq. 19"; static degrades because "the larger coordinated deviation also inflates the volatility normalization" | p. 14 | CLAIM | `run_e6` | Coalition traces | CLAIM | Legacy targets 1.7 / 2.3 / 3.1 and 9.2 (stale); static has no volatility term in Eq. 2 (A-27); E6 static 8.4 at \|A\| = 3 vs Table 4 8.5 | 5 |
| M-66 | Sec. 7.4 summary: half-life 0.43 at α ≈ 0.8; detection within 2 rounds; Theorem 4 ≈ 4 rounds at ε = 0.01; self-healing ≈ 5 rounds (4.7 ± 0.8 measured); "β = 1.0 … α_t drops below 0.1 only when volatility exceeds 7σ_normal" | p. 14 | CLAIM | – | – | CLAIM | 7σ_normal statement holds only under normalized β (A-01) | 3–6 |

## 6. Discussion, limitations and front matter (Secs. 1–2, 8–9, Table 1)

| ID | Published item | Where | Label | Legacy code / tests | Expected behaviour or output | Status | Discrepancy / note | Phase |
|---|---|---|---|---|---|---|---|---|
| M-67 | Eq. 20: Storage(AEWMA) ~ O(1) per edge; only w_ij,t−1 and the current volatility are stored; total SSTORE O(N²) per round; static "requires storing entire interaction histories or computing cumulative sums, risking integer overflow"; SSTORE 22,100 cold / 2,900 warm (EIP-2929) | p. 14 | CLAIM | `theory/checks.py::complexity_rows`; `tests/test_theory_checks.py::test_complexity_state_is_one_float_per_ordered_pair` | Running-sum static is also O(1) per edge | CLAIM | – | 5–6 |
| M-68 | Hybrid architecture: graph and MIS off-chain with cryptographic proofs; trust decay as on-chain verification | pp. 14–15 | PUBLISHED (proposal, not evaluated) | none | – | DEFERRED (J1-4) | Not evaluated in the paper either | – |
| M-69 | "it assumes the MIS consists of honest nodes"; staking as Sybil barrier | p. 15 | CLAIM | legacy `mis_attacker_rounds` diagnostic | Measure MIS composition | CLAIM | – | 3, 5 |
| M-70 | Limitations: O(N²) limits on-chain to moderate N (≤ 20); all oracles report every round; β must be matched to the asset; auto-tuning and ZKPs are future work | p. 15 | PUBLISHED | IoT carry-forward handles missing reports (EXTENSION, P4-1) | – | NOT COMPUTATIONAL | – | – |
| M-71 | Conclusion: 80% TtD and 99% FPR reductions; consistent across sizes and adversary ratios; "formal proofs of convergence, bounded detection delay, FPR suppression, and self-healing" | pp. 15–16 | CLAIM | – | Summarised from E1–E6 and Phase 6 | CLAIM | – | 8 |
| M-72 | Abstract: TtD 8.5 ± 0.6 → 1.7 ± 0.5 (≈ 80%); FPR < 0.1% at "5× standard deviation" vs 6.9% static; O(1) storage per edge; validated on historical cryptocurrency data | p. 1 | CLAIM | – | – | CLAIM | "5× standard deviation" supports the SD reading of γ (A-03) | 3 |
| M-73 | Contributions and novelty: 100-run Monte Carlo; Theorems 3 and 4 "formally" dissolve the trade-off; first formalization of Reputation Inertia with O(1/t) decay; "prove that the adaptation itself does not open a new attack vector (Sect. 7.4, coordinated attacks)" | p. 2 | CLAIM | – | – | CLAIM | Sec. 7.4 is an experiment, not a proof | 6, 8 |
| M-74 | Table 1: static graph memory infinite (cumulative), storage O(N²); AEWMA adaptive, O(1) (recursive); Sybil resistance "High (graph-based)" for both graph methods | p. 2 | PUBLISHED (comparison) | – | – | NOT COMPUTATIONAL | Conflicts with Sec. 4.1 "O(t)" for static | 6 |
| M-75 | Sec. 2.3: "mean TtD of 1.7 rounds" | p. 4 | CLAIM | – | Same as M-58 | CLAIM | – | 3 |

---

## 7. Coverage summary

| Group | Rows | MATCHES | NEEDS JOURNAL CONFIG | PARTIAL | MISMATCH | MISSING | CLAIM | DEFERRED | NOT COMPUTATIONAL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1. Model and definitions | 13 | 4 | 2 | 0 | 1 | 1 | 5 | 0 | 0 |
| 2. Mechanism | 25 | 14 | 1 | 1 | 1 | 4 | 3 | 0 | 1 |
| 3. Theory | 5 | 0 | 0 | 0 | 1 | 0 | 4 | 0 | 0 |
| 4. Smart contract | 6 | 1 | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| 5. Experiments | 27 | 9 | 2 | 5 | 2 | 1 | 8 | 0 | 0 |
| 6. Discussion and front matter | 9 | 0 | 0 | 0 | 0 | 0 | 6 | 1 | 2 |
| **Total** | **85** | **28** | **5** | **6** | **5** | **6** | **26** | **6** | **3** |

(M-53 is split into eleven rows, a–k. Rows marked "MATCHES (checked)", "MATCHES (arithmetic)", "MATCHES (both modes)", "MATCHES (weakly)" and similar count as MATCHES; "MISSING (test)" counts as MISSING.)

**Mismatches that must be fixed or isolated before any journal-profile run:** M-08 (attack reports carry noise), M-21 (σ_normal is a mean over a different window), M-43 (Theorem 4 bound hard-coded to the earlier formula), M-53f (σ_noise 0.02), M-53h (shared calibrated K). None of these will be "fixed" by editing legacy defaults: the journal profiles will be separate, and the legacy defaults stay frozen (`tests/test_frozen.py` pins them).

**Stale earlier-version references** in code defaults, tests, plots, report labels, equation names, figure names and CI expectations are inventoried in `LEGACY_TO_JOURNAL_DIFF.md`, Sec. 6.
