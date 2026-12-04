# Paper coverage matrix

Every element of the preprint (Ababneh et al., Research Square v1, DOI 10.21203/rs.3.rs-9152119/v1), with its location, status, code, tests, deviation and evidence. This file is generated from `audit/paper_coverage.csv` by `audit/coverage_table.py`; edit the CSV, not this file.

**Scope.** This is a complete implementation of the specified simulation logic, with documented interpretation variants. It is not a verified reproduction of every number in the paper. Four things are excluded:

- the Solidity contract (Sec. 6)
- Ethereum / on-chain execution
- the Table 2 gas benchmarks
- the historical ETH/USD ingestion pipeline (Sec. 7.1)

They are listed below as OUT OF SCOPE, with reasons. What is evaluated instead:

- reproducible synthetic oracle reports, under the profiles `paper_literal` (primary), `paper_prose_gamma` and `historical_v1`
- a separately labelled extension on Intel Berkeley Lab IoT data

**Status values.**

| Status | Meaning |
|---|---|
| IMPLEMENTED | code plus hand-calculated or reference tests |
| CHECKED - ... | a formal statement evaluated against runs (see THEORY_VALIDATION.md) |
| REPRODUCED - ... | a paper experiment rerun from code; the suffix says how our result relates to the paper |
| AMBIGUOUS | the paper contradicts itself; the choice is recorded |
| OUT OF SCOPE | deliberately not implemented |
| EXTENSION | beyond the paper |


**Counts:** 54 elements
- IMPLEMENTED: 25
- CHECKED - COUNTEREXAMPLE: 4
- CHECKED - HOLDS WITH ADDED ASSUMPTIONS: 3
- CHECKED - UNDER-SPECIFIED: 2
- CHECKED - COUNTEREXAMPLE (READING-DEPENDENT): 1
- CHECKED - PARTLY: 2
- OUT OF SCOPE: 5
- CHECKED - HOLDS: 1
- AMBIGUOUS: 1
- REPRODUCED - DIFFERENT LEVEL: 3
- REPRODUCED - READING-DEPENDENT: 3
- REPRODUCED: 1
- REPRODUCED - MATCHES: 2
- EXTENSION: 1

| Element | Location | Status | Source | Tests | Deviation / assumption | Evidence |
|---|---|---|---|---|---|---|
| Definition 1 (oracle network graph) | Sec. 3.1 p. 6 | IMPLEMENTED | dtd/core.py update_aewma_weights update_static_sums check_weight_invariants | tests/test_graph_spec.py::test_weight_invariants_hold_every_round_in_both_engines | none | THEORY_VALIDATION.md summary row |
| Definition 2 (consensus set = maximum independent set) | Sec. 3.1 p. 6 | IMPLEMENTED | dtd/mis.py exact_mis_search; dtd/simulation.py consensus_selection | tests/test_graph_spec.py (brute force on 400 graphs and all 1024 five-node graphs; audit counterexample) | tie-break not given: lexicographically smallest maximum set (assumption); greedy kept only in historical_v1 | results/v2/sensitivity_influence.csv row mis_greedy |
| Definition 3 / Eq. 1 (trust score) | Sec. 3.1 p. 6 | IMPLEMENTED | dtd/core.py average_weights_literal trust_averages | tests/test_trust_spec.py; tests/test_algorithm_round.py | none in paper_literal; D5 self-excluded average is the historical_v1 alternative | results/v2/sensitivity_influence.csv row average_self_excluded |
| Eq. 2 (static cumulative update) | Sec. 3.1 p. 7 | IMPLEMENTED | dtd/core.py update_static_sums static_pair_weights (raw) | tests/test_trust_spec.py::test_literal_static_uses_raw_sums_in_graph_and_trust | literal raw sums are track A; time-averaged sums are track B and labelled not literal | results/v2/paper_literal (method static_raw) |
| Definition 4 / Eq. 3 (reputation inertia) | Sec. 3.1 p. 7 | CHECKED - COUNTEREXAMPLE | theory/checks.py eq3_rows | tests/test_theory_checks.py::test_eq3_literal_eq2_change_does_not_shrink_with_history | 1/t holds only for time-averaged weights; Eq. 3 not dimensionless | results/theory/eq3_reputation_inertia.csv |
| Eq. 4 (static detection delay bound) | Sec. 3.2.1 p. 8 | CHECKED - HOLDS WITH ADDED ASSUMPTIONS | theory/checks.py eq4_rows | run output only | bound loose by 2-7x; fails when attacker is already flagged (literal Eq. 2) | results/theory/eq4_static_lower_bound.csv |
| Eq. 5 (flash crash variance multiplier) | Sec. 3.2.2 p. 8 | IMPLEMENTED | dtd/simulation.py gamma_factor (variance) | tests/test_theory_checks.py::test_eq5_variance_reading_multiplies_variance | paper_literal uses variance x gamma; paper_prose_gamma uses std x gamma (Sec. 7.1 prose) | results/theory/eq5_volatility_injection.csv |
| Property 1 / Eq. 6 (responsiveness) | Sec. 3.2.2 p. 8 | CHECKED - COUNTEREXAMPLE | theory/checks.py attack_bound_rows | tests/test_theory_checks.py::test_property1_bound_uses_alpha_of_the_switch_round | bound independent of delta; epsilon unspecified | results/theory/theorem2_property1_summary.csv |
| Property 2 / Eq. 7 (volatility tolerance) | Sec. 3.2.2 p. 9 | CHECKED - UNDER-SPECIFIED | theory/checks.py property2_rows | run output only | existential c makes the inequality vacuous; intent contradicted under prose gamma | results/theory/property2_volatility_tolerance.csv |
| Property 3 / Eq. 8 (self-healing) | Sec. 3.2.2 p. 9 | CHECKED - COUNTEREXAMPLE | theory/checks.py recovery_rows; dtd/metrics.py node_recovery | tests/test_metrics_contract.py | per-node criterion fails even with no crash (55% within 3 rounds) | results/theory/property3_theorem4_summary.csv |
| Eq. 9 (AEWMA update) | Sec. 4.1 p. 9 | IMPLEMENTED | dtd/core.py update_aewma_weights | tests/test_core.py; tests/test_algorithm_round.py; tests/test_phase4_engine.py | none | tests |
| Eq. 10 (population sigma) | Sec. 4.1 p. 10 | IMPLEMENTED | dtd/core.py compute_volatility | tests/test_algorithm_round.py::test_population_std_examples | sigma over active (present and not removed) nodes | tests |
| Eq. 11 (adaptive alpha) | Sec. 4.1 p. 10 | IMPLEMENTED | dtd/core.py compute_alpha effective_sigma | tests/test_core.py; tests/test_algorithm_round.py | raw sigma in paper_literal; normalized sigma is an ablation (D6) | results/v2/sensitivity_influence.csv row sigma_normalized |
| Eq. 12 (slashing penalty) | Sec. 4.2 p. 10 | IMPLEMENTED | dtd/core.py compute_penalty; dtd/simulation.py run_engine | tests/test_algorithm_round.py (strict threshold; repeat slashing) | lambda = 1/K and initial stake 1 are assumptions (D10) | results/v2/sensitivity_influence.csv rows lambda_half lambda_double |
| Theorem 1 / Eq. 13 (convergence) | Sec. 5.1 p. 11 | CHECKED - HOLDS WITH ADDED ASSUMPTIONS | theory/checks.py theorem1_rows | tests/test_theory_checks.py::test_theorem1_constant_alpha_converges_but_adaptive_mixture_does_not | converges to E[alpha d]/E[alpha]; -35% in a stationary mixture | results/theory/theorem1_convergence.csv |
| Eq. 14 (unrolled AEWMA) | Sec. 5.1 p. 11 | CHECKED - HOLDS WITH ADDED ASSUMPTIONS | theory/checks.py unrolled_weight | tests/test_theory_checks.py::test_eq14_unrolled_expansion_equals_recursion | needs the initial-weight remainder; coefficients sum below 1 at finite t | results/theory/eq14_unrolled_aewma.csv |
| Theorem 2 / Eq. 15 (detection delay bound) | Sec. 5.1 p. 11 | CHECKED - COUNTEREXAMPLE | theory/checks.py attack_bound_rows | tests/test_theorem2_counterexample.py | missing precondition delta - eps > K ln(1/tau); delta = 0.1 never detected | results/theory/theorem2_property1_summary.csv |
| Theorem 3 / Eq. 16 (FPR suppression) | Sec. 5.2 p. 12 | CHECKED - COUNTEREXAMPLE (READING-DEPENDENT) | theory/checks.py theorem3_rows | run output only | holds trivially under paper_literal; violated at gamma 3-5 under prose gamma | results/theory/theorem3_summary.csv |
| Theorem 4 / Eq. 17 (trust recovery bound) | Sec. 5.2 p. 12 | CHECKED - PARTLY | theory/checks.py recovery_rows | run output only | holds for the averaged curve (3 rounds); 39% of nodes within 3 rounds | results/theory/property3_theorem4_summary.csv |
| Eq. 18 (alpha in Solidity) | Sec. 6.1 p. 12 | OUT OF SCOPE | - | - | same formula as Eq. 11 in fixed point; on-chain code not reproduced | - |
| Eq. 19 (O(1) storage per edge) | Sec. 8.1 p. 19 | CHECKED - PARTLY | theory/checks.py complexity_rows | tests/test_theory_checks.py::test_complexity_state_is_one_float_per_ordered_pair | static running sums are also O(1) per edge (paper says O(t)) | results/theory/complexity.csv |
| Half-life formula | Sec. 4.1 pp. 9-10 | CHECKED - HOLDS | theory/checks.py halflife_rows | tests/test_theory_checks.py::test_half_life_formula_matches_decay_trace | none | results/theory/halflife.csv |
| alpha below 0.1 only above 7 sigma_normal | Sec. 7.4 p. 19 | CHECKED - UNDER-SPECIFIED | theory/checks.py alpha_claim_rows | run output only | true only with normalized sigma (D6) | results/theory/alpha_claims.csv |
| Algorithm 1 line 1 (mean) | Alg. 1 p. 11 | IMPLEMENTED | dtd/core.py compute_volatility (mean inside np.std) | tests/test_algorithm_round.py | none | tests |
| Algorithm 1 line 2 (std dev) | Alg. 1 p. 11 | IMPLEMENTED | dtd/core.py compute_volatility | tests/test_algorithm_round.py | population std (Eq. 10) | tests |
| Algorithm 1 line 3 (alpha) | Alg. 1 p. 11 | IMPLEMENTED | dtd/core.py compute_alpha | tests/test_algorithm_round.py | none | tests |
| Algorithm 1 lines 4-7 (pair loop and update) | Alg. 1 p. 11 | IMPLEMENTED | dtd/core.py update_aewma_weights | tests/test_algorithm_round.py; tests/test_core.py | vectorized; reference loop version tested equal | tests/test_phase4_engine.py |
| Algorithm 1 line 8 (MIS) | Alg. 1 p. 11 | IMPLEMENTED | dtd/simulation.py consensus_selection | tests/test_algorithm_round.py; tests/test_graph_spec.py::test_selected_consensus_set_is_independent_in_current_graph | uses this round's updated weights | tests |
| Algorithm 1 line 9 (trust for all i) | Alg. 1 p. 11 | IMPLEMENTED | dtd/core.py trust_averages | tests/test_algorithm_round.py::test_trust_uses_new_weights_and_new_consensus_set_in_same_round | Fig. 2 orders trust before MIS; Algorithm 1 order is used | tests |
| Algorithm 1 line 10 (slash S < tau) | Alg. 1 p. 11 | IMPLEMENTED | dtd/simulation.py run_engine | tests/test_algorithm_round.py::test_flag_threshold_is_strict | strict inequality; slashed every flagged round (P1-6); no removal by default | tests |
| Algorithm 1 line 11 (median of C_t) | Alg. 1 p. 11 | IMPLEMENTED | dtd/core.py consensus_value | tests/test_algorithm_round.py::test_median_of_even_consensus_set | none | tests |
| Fig. 2 sequence (trust before MIS) | Sec. 3.1 p. 7 | AMBIGUOUS | - | - | conflicts with Algorithm 1 order; Algorithm 1 and Eq. 1 (which need C_t) are followed | narrative.md decision P6-10 |
| Table 3: N = 20 | Sec. 7.1 p. 15 | IMPLEMENTED | dtd/config.py default_params | tests/test_trust_spec.py::test_table3_values_in_every_profile | none | - |
| Table 3: \|A\| = 3 | Sec. 7.1 p. 15 | IMPLEMENTED | dtd/config.py | tests/test_trust_spec.py::test_table3_values_in_every_profile | attackers are the last \|A\| node ids | - |
| Table 3: alpha_base = 0.8 | Sec. 7.1 p. 15 | IMPLEMENTED | dtd/config.py | tests/test_trust_spec.py::test_table3_values_in_every_profile | none | - |
| Table 3: beta = 1.0 | Sec. 7.1 p. 15 | IMPLEMENTED | dtd/config.py | tests/test_trust_spec.py::test_table3_values_in_every_profile | none | - |
| Table 3: tau = 0.4 | Sec. 7.1 p. 15 | IMPLEMENTED | dtd/config.py | tests/test_trust_spec.py::test_table3_values_in_every_profile | none | - |
| Table 3: T_switch = 100 | Sec. 7.1 p. 15 | IMPLEMENTED | dtd/config.py | tests/test_trust_spec.py::test_attack_boundary_is_round_100 | rounds start at 0; attack from round 100 (Sec. 3.2.1 says T_switch + 1 with rounds from 1) | tests |
| Table 3: T = 140 | Sec. 7.1 p. 15 | IMPLEMENTED | dtd/config.py | tests/test_trust_spec.py::test_table3_values_in_every_profile | none | - |
| Table 3: 100 Monte Carlo runs | Sec. 7.1 p. 15 | IMPLEMENTED | experiments/v2/paper_experiments.py RUNS | audit/recompute_stats.py schema checks | 100 independent seeds per configuration and method (E1 E2 E6); paper's own 30/50 for E3 E4 E5 | results/audit/recompute_check.csv |
| Table 4: TtD 9.0 vs 1.7 (81%) | Sec. 7.2 p. 16 | REPRODUCED - DIFFERENT LEVEL | experiments/v2/paper_experiments.py run_e1 | tests/test_verdicts_v2.py | AEWMA 1.0; static 1.0 (track A) or 6.6 (track B); 85% improvement on track B | results/v2/paper_vs_ours_primary.csv |
| Table 4: FPR 7.1% vs 0.4% at 5x (94%) | Sec. 7.2 p. 16 | REPRODUCED - READING-DEPENDENT | experiments/v2/paper_experiments.py run_e2 | tests/test_verdicts_v2.py | paper estimand undefined; 0% vs 0% (track B) under variance gamma; 87% vs 0% under prose gamma | results/v2/paper_vs_ours_primary.csv; results/v2/paper_vs_ours_sensitivity.csv |
| Fig. 3 (whitewashing trust curves) | Sec. 7.2 p. 16 | REPRODUCED | experiments/v2/figures_v2.py fig3 | - | seed 0 and attacker 17 disclosed; same reports for all methods | results/v2/paper_literal/figures/fig3_whitewashing.png |
| Fig. 4 (FPR vs gamma) | Sec. 7.3 p. 17 | REPRODUCED - READING-DEPENDENT | experiments/v2/figures_v2.py fig4 | - | axis labelled variance or std multiplier; D12a and D12c shown | results/v2/*/figures/fig4_fpr_vs_gamma.png |
| Fig. 5 (flash crash recovery) | Sec. 7.3 pp. 16-18 | REPRODUCED - MATCHES | experiments/v2/figures_v2.py fig5 | - | averaged curve recovers in 3 (variance) or 4 (prose) rounds; static track B ends at 0.85 or 0.59 (paper 0.78) | results/v2/*/summary/e3_averaged_curve.csv |
| Fig. 6 (beta x gamma heatmap) | Sec. 7.4 pp. 17-19 | REPRODUCED - READING-DEPENDENT | experiments/v2/figures_v2.py fig6 | - | all 100 cells x 50 seeds saved; detection latency does not rise with beta (TtD 1 everywhere) | results/v2/*/raw/e4.csv |
| E5 scalability (N = 10 20 50 100; 15% attackers) | Sec. 7.4 pp. 17-18 | REPRODUCED - DIFFERENT LEVEL | experiments/v2/paper_experiments.py run_e5 | tests/test_verdicts_v2.py::test_n10_has_no_paper_fpr_target_and_n20_carries_it | integer attackers 2/3/8/15 (20/15/16/15%); N = 40 and 60 added for exact 15%; FPR targets at N = 20 and N = 100 only | results/v2/paper_vs_ours_primary.csv |
| E6 coordinated attack (\|A\| = 3 5 7) | Sec. 7.4 p. 18 | REPRODUCED - DIFFERENT LEVEL | experiments/v2/paper_experiments.py run_e6 | - | attackers share one offset with independent noise; sigma rises and alpha falls with \|A\| but TtD stays 1 | results/v2/paper_vs_ours_primary.csv |
| Edge count 4950 at N = 100 | Sec. 7.4 p. 18 | REPRODUCED - MATCHES | experiments/v2/paper_experiments.py run_e5 | - | none | results/v2/paper_vs_ours_primary.csv |
| Sec. 6 Solidity contract and Listings 1-3 | Sec. 6 pp. 12-14 | OUT OF SCOPE | - | - | simulation-only project; the authors' contract does not compile (narrative.md Sec. 5) | - |
| Table 2 gas costs | Sec. 6.2 p. 14 | OUT OF SCOPE | - | - | needs an EVM testnet; not part of the simulated mechanism | - |
| Historical ETH/USD ground truth (Chainlink / CoinGecko) | Sec. 7.1 pp. 14-15 | OUT OF SCOPE | - | - | no date range given; trust depends only on pairwise differences (D13); synthetic N(2000 5) truth instead | narrative.md D13 |
| Fig. 1 architecture and Sec. 8.1 hybrid on-chain verification | Sec. 3 p. 6 and Sec. 8.1 p. 20 | OUT OF SCOPE | - | - | deployment architecture; the off-chain computation is fully simulated | - |
| Intel Berkeley Lab IoT evaluation (extension) | not in paper | EXTENSION | iot/ and benchmark/ | tests/test_phase4_engine.py; tests/test_benchmark.py; tests/test_benchmark_v2.py | not a paper experiment | PHASE4_REPORT.md; BASELINE_SUMMARY.md |

## Change-impact log

Which outputs must be regenerated when a core component changes. A change to anything in `dtd/` must leave `tests/test_frozen.py` (baseline-v1) passing; if it changes v2 behaviour, `baseline/make_frozen_v2.py` is rerun and the version is bumped.

| Component changed | Rerun |
|---|---|
| MIS solver (dtd/mis.py) | experiments/v2 (all profiles), sensitivity, theory (complexity, Theorem 2), benchmark v2 variants, FROZEN_V2 |
| trust averaging (core.trust_averages) | experiments/v2, sensitivity, theory (recovery, Theorem 2), benchmark v2 variants, FROZEN_V2 |
| static weights (core.static_pair_weights) | experiments/v2 static_raw / static_mean rows, theory Eq. 3 / Eq. 4, benchmark static variants |
| sigma / alpha (core.compute_volatility, compute_alpha) | everything: Phases 1-5 (v1 frozen tests will fail by design), v2, theory, benchmark |
| metrics (dtd/metrics.py new functions) | experiments/v2 summaries, theory summaries, audit/recompute_stats.py |
| verdict rules (experiments/v2/verdicts_v2.py) | summarize_v2.py only (raw runs unchanged) |
| calibration (dtd/calibration.py, iot/calibrate_real.py) | everything; both frozen records |
