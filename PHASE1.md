# Phase 1 brief for Claude Code: Core engine of Dynamic Trust Decay

## Before you start

1. Read `narrative.md` in full. It explains the paper, the equations, and decisions D1–D15. This brief assumes you have read it.
2. The paper PDF is `Dynamic_Trust_Decay_Adaptive_Profiling_Mechanism_f.pdf` in this folder. Use it to check equations if anything is unclear.
3. Follow the code style rules in narrative.md Section 10 strictly.
4. Do not look at or copy the authors' repository (oracleA). We are writing the method from the paper.
5. If you need to change any decision D1–D15, stop and ask me first. If I agree, add a row to the decision log in narrative.md.

## Goal of Phase 1

Build a small, tested Python package that implements one round of the paper's algorithm and a full single-run simulation for both methods (AEWMA and the static baseline). Calibrate K and θ. Produce two sanity plots and a short report.

Out of scope for this phase: Monte Carlo experiments, parameter sweeps, the β heatmap, scalability, real data, and anything Solidity. Those belong to later phases.

## Project layout to create

```
dtd/
  __init__.py
  config.py
  core.py
  mis.py
  simulation.py
  calibration.py
  metrics.py
tests/
  test_core.py
  test_mis.py
  test_simulation.py
run_phase1.py
requirements.txt
results/
PHASE1_REPORT.md
narrative.md
```

requirements.txt: numpy, matplotlib, pytest. Python 3.10+.

## Specifications

### config.py

A function `default_params()` that returns a new dict each time with:

| key | value | source |
|---|---|---|
| N | 20 | paper |
| n_attackers | 3 | paper |
| alpha_base | 0.8 | paper |
| beta | 1.0 | paper |
| tau | 0.4 | paper |
| T_switch | 100 | paper |
| T | 140 | paper |
| sigma_noise | 0.02 | D8 |
| delta | 3.0 | D8 |
| ground_truth_mean | 2000.0 | D8 |
| ground_truth_std | 5.0 | D8 |
| trust_target | 0.9 | D1 |
| theta_multiplier | 3.0 | D4 |
| static_mode | "mean" | D2 (also allow "raw") |
| sigma_mode | "raw" | D6 (also allow "normalized") |
| sigma_calm | None | filled by calibration, used only in normalized mode |
| remove_slashed | False | D11 |
| heterogeneous_noise | False | D14 |
| initial_stake | 1.0 | |
| K | None | filled by calibration |
| theta | None | filled by calibration |
| lambda_penalty | None | set to 1/K after calibration (D10) |
| calibration_seed | 1000 | D15 |

Attackers are the last `n_attackers` node ids (N − n_attackers … N − 1).

### core.py (pure functions, no randomness)

- `compute_volatility(reports)`: population standard deviation (divide by N), Eq. 10.
- `compute_alpha(sigma, alpha_base, beta)`: Eq. 11.
- `effective_sigma(sigma, params)`: returns sigma in raw mode, or sigma / sigma_calm in normalized mode.
- `update_aewma_weights(weights, reports, alpha)`: Eq. 9 for every pair i < j. Keep the matrix symmetric with a zero diagonal. Return a new matrix.
- `update_static_sums(sums, reports)`: Eq. 2 for every pair. Return a new matrix.
- `static_effective_weights(sums, rounds_done, mode)`: "mean" returns sums / rounds_done (D2); "raw" returns sums.
- `build_conflict_matrix(weights, theta)`: boolean matrix, True where i ≠ j and w_ij ≥ θ.
- `average_weight_to_set(weights, node, node_set)`: D5 (exclude the node itself; fall back to all other nodes if the set is empty after excluding it).
- `compute_trust_scores(weights, consensus_set, K)`: Eq. 1 for every node; returns a numpy array.
- `compute_penalty(stake, avg_weight, lambda_penalty)`: Eq. 12.
- `consensus_value(reports, consensus_set)`: median of the reports from nodes in the set.

### mis.py

- `greedy_mis(conflict)`: D3. Repeatedly pick the alive node with the fewest alive conflict neighbours (ties go to the lowest id), add it to the set, then remove it and its neighbours. Return a sorted list of node ids.
- `is_independent_set(conflict, node_set)`: True if no two nodes in the set conflict.
- `exact_mis_size(conflict)`: brute force over all subsets, used only in tests for graphs with ≤ 12 nodes.

### simulation.py

- `make_volatility_schedule(T, start, end, gamma)`: dict round → multiplier for rounds start..end inclusive. Rounds not in the dict use 1.0.
- `generate_reports(rng, params, round_index, ground_truth, gamma, attack_on, noise_scales)`: honest node i reports ground_truth + N(0, sigma_noise × noise_scale_i × gamma). An attacker reports exactly like an honest node before T_switch; from T_switch on (when attack_on is True) it reports ground_truth + delta + N(0, sigma_noise), so volatility does not change the attacker's noise.
- `run_simulation(params, method, seed, volatility_schedule, attack_on)`: method is "aewma" or "static". Create `rng = np.random.default_rng(seed)`. For each round, follow Algorithm 1 in the order given in narrative.md Section 3. Do the slashing (D10, D11): when S < τ, mark the node as flagged in that round, reduce its stake by the penalty, and record it. Return a dict with:
  - `trust` (T × N), `flagged` (T × N bool), `stake` (T × N)
  - `alpha` (T), `sigma` (T), `mis_size` (T), `consensus` (T), `ground_truth` (T)
  - `attackers` (list), `honest` (list), `method`, `seed`
- If params["heterogeneous_noise"] is True, draw per-node scales from U(0.5, 2.0) using the run's rng. Otherwise use 1.0 for every node.
- Both methods must use the same random draws for the same seed. Generate the reports for a round before doing any method-specific work, so that rng consumption is identical across methods.

### calibration.py

- `calibrate(params)`: run AEWMA with no attack and no volatility for T rounds using `calibration_seed`. Collect the mean honest-honest edge weight over the second half of the run; call it μ. Set K = μ / (−ln(trust_target)), θ = theta_multiplier × μ, lambda_penalty = 1 / K, and sigma_calm = the mean σ_t over the same window. Return a new params dict with these filled in, plus `mu`.
- For calibration only, compute trust over all nodes. K and θ don't exist yet, and calibration has no attackers, so this doesn't matter.
- The same calibrated K and θ are used for both methods (D1). Never calibrate per method.

### metrics.py

- `time_to_detection(trust, node, T_switch, tau)`: D9.
- `fpr_ever(trust, honest, tau, start, end)` and `fpr_end(trust, honest, tau, round_index)`: D12. Return a percentage.
- `recovery_rounds(mean_trust, crash_start, crash_end, tolerance)`: narrative.md Section 7.

## Tests (pytest, all must pass)

test_core.py:
- volatility of [1, 2, 3, 4] equals sqrt(1.25) ≈ 1.118034
- alpha(σ = 0, 0.8, 1.0) = 0.8; alpha(σ = 1, 0.8, 1.0) = 0.4
- AEWMA, 2 nodes, starting at 0, α = 0.8: reports [100, 105] give w = 4.0; then [100, 103] give 0.2 × 4 + 0.8 × 3 = 3.2
- static sums: reports [100, 105] then [100, 103] give sum 8; mean mode after 2 rounds gives 4; raw mode gives 8
- weight matrices stay symmetric with a zero diagonal
- trust: average weight 0 gives 1.0; average weight K gives exp(−1) ≈ 0.367879
- average_weight_to_set excludes the node itself and falls back correctly
- penalty: avg weight 0 gives 0; with λ = 1/K the penalty equals stake × (1 − trust)
- consensus median of selected nodes is correct on a hand example

test_mis.py:
- path graph 0–1–2–3 gives [0, 2]
- complete bipartite graph with sides {0, 1, 2} and {3, 4} gives [0, 1, 2]
- no conflicts gives every node; a complete graph gives a single node [0]
- on 30 random graphs with 8–12 nodes (fixed seed), the greedy result is always an independent set and its size is ≤ the exact MIS size

test_simulation.py:
- the same seed gives identical results; different seeds give different results
- AEWMA and static runs with the same seed see identical reports (check `ground_truth`, and check that sigma matches)
- calibration: μ is within 10% of 2 × sigma_noise / sqrt(pi) ≈ 0.02257
- calm run (no attack, no volatility), both methods: no honest node is flagged in any round
- whitewashing run, both methods: every attacker is eventually flagged, and no honest node is flagged during the attack

## run_phase1.py

1. Calibrate and print μ, K, θ, sigma_calm.
2. Whitewashing run with seed 42 for both methods. Print per method: TtD for each attacker, mean TtD, attacker 17's trust at rounds 99, 100, 101, 105, mean honest trust at round 99, α at rounds 50 and 110, and MIS size at rounds 50 and 110.
3. Plot attacker 17's trust over rounds 80–140 for both methods, with τ as a horizontal line and T_switch as a vertical line. Save to `results/phase1_whitewashing.png`.
4. Flash crash run with seed 42: 50× volatility in rounds 75–85, no attackers (n_attackers = 0), T = 120, both methods. Print the mean honest trust at rounds 70, 80, 85, 90, 100, 119 and the recovery rounds. Plot the mean honest trust for both methods with the crash window shaded. Save to `results/phase1_flash_crash.png`.
5. One 5× volatility run (γ = 5 from T_switch, no attack, seed 42). Print both FPR definitions for both methods.
6. Print the paper's targets next to ours for information only (TtD 9.0 vs 1.7).

It must finish in under 1 minute.

## Sanity ranges (if you are far outside these, investigate before reporting)

From a prototype using the same decisions:
- μ ≈ 0.022, K ≈ 0.21, θ ≈ 0.067
- calm honest trust ≈ 0.88–0.91 for both methods
- AEWMA TtD ≈ 1; static TtD roughly 5–10
- α ≈ 0.78 in calm rounds; ≈ 0.39 during the attack (the attackers raise σ_t)
- MIS size 17 during the attack (all honest nodes)
- At 5×, AEWMA may flag many honest nodes while static flags none. This is a known, expected finding (narrative.md Section 6). Do not "fix" it by tuning.

## Rules

- Do not tune K, θ, δ, σ_noise or any other parameter to match the paper.
- Do not add per-method parameters.
- If a test fails because the spec seems wrong, stop and explain rather than changing the test to pass.

## Deliverables and definition of done

- [ ] All files in the layout exist; `pytest` passes with no failures
- [ ] `python run_phase1.py` runs in under 1 minute and creates both PNGs
- [ ] Code follows narrative.md Section 10 (no comprehensions, no lambdas, no unpacking tricks, plain print, no comments)
- [ ] `PHASE1_REPORT.md` contains: what was built, the full output of run_phase1.py, both plots embedded, a comparison with the sanity ranges, any surprises, and open questions for Phase 2
- [ ] narrative.md updated: Phase 1 status set to "done" with a one-line note, and decision-log rows added for anything decided during this phase
