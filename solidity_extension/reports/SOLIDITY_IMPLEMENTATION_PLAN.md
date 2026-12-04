# Solidity implementation plan

**Extension:** an isolated Solidity implementation of the on-chain component of Ababneh et al., *Dynamic Trust Decay: Adaptive Profiling Mechanism for Blockchain Oracles*, *Cluster Computing* 29:725 (2026).

**Authority:** the journal PDF `dynamic_trust_final_paper.pdf`, SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`. The text layer was read for pp. 4–10. Algorithm 1 (p. 8), Table 2 (p. 8) and Listings 1–3 (p. 10) were read from page images rendered from the same PDF. The preprint and the authors' repository were not consulted.

**Baseline:** approved commit `b073cc1e9e2e17d7539baf91de336a780e499cb5` on `published-reproduction`. This extension works on branch `solidity-extension` in a separate worktree. It doesn't modify, rerun or reinterpret any approved file or result.

**Status:** written before the contract, the fixtures and any comparison run. The tolerances and the discrete-mismatch rule in Sec. 6 are fixed here, before testing.

## 1. What the paper specifies for the contract

| Item | Paper text | Location |
|---|---|---|
| Language and toolchain | "Solidity ≥ 0.8.19"; gas "measured … on a local Hardhat testnet (Solidity 0.8.19, optimizer enabled at 200 runs) with N = 20" | p. 10, Sec. 6, 6.2 |
| Arithmetic | "18-decimal fixed-point arithmetic (1e18 precision)" | p. 10, 6.1 |
| α | Listing 1: `denom = PRECISION + (beta * sigma) / PRECISION; return (alphaBase * PRECISION) / denom;` | p. 10 |
| Edge update | Listing 2: `term1 = (decay * oldWeight) / PRECISION; term2 = (alpha * diff) / PRECISION; return term1 + term2;`, with `decay = PRECISION - alpha` | p. 10 |
| Slashing | Listing 3: `expTerm = _expApprox((lambda * o.avgWeight) / PRECISION); penaltyFactor = PRECISION - expTerm; penalty = (o.stake * penaltyFactor) / PRECISION; o.stake -= penalty; emit OracleSlashed(oracleId, penalty);` | p. 10 |
| Exponential | "a Taylor series approximation of the exponential function (since the EVM lacks native e^x support)" | p. 10, 6.2 |
| Square root | "Newton's method for square root computation required by the volatility calculation" | p. 10, 6.2 |
| Storage | "Each edge weight is stored as a single uint256"; "packed edge weight keys using key = i × 10000 + j" | p. 10 |
| Stake | "Oracle nodes register by depositing a minimum stake (configurable, default 1 ETH)" | p. 10, 6.2 |
| Round flow | Algorithm 1, lines 1–11: mean, std-dev, α, pairwise update, GreedyMIS(G^θ_t), trust scores, slash S < τ, return median of the consensus reports | p. 8 |
| MIS | "greedy minimum-degree heuristic … Ties are broken deterministically by node index" | p. 8, Sec. 4.3 |
| Gas table | Table 2, nine operations, N = 20 | p. 8 |
| Recalibration | σ_normal recalibrated "through the contract's governance mechanism or an automated rolling-median update" | p. 7, 4.1.1 |

## 2. Components, equations, Python counterparts and Solidity functions

The Python counterparts are the frozen journal engine (`dtd/journal_engine.py`, `dtd/core.py`, `dtd/mis.py`, `dtd/journal_config.py`). They are read and called, never edited.

| Component | Paper | Frozen Python counterpart | Planned Solidity |
|---|---|---|---|
| Registration and stake | Sec. 6.2 | `initial_stake` = 1.0 (A-15) | `authorizeOracle`, `registerOracle() payable` |
| Report submission | Fig. 2 step 1; Algorithm 1 input X_t | rows of the report matrix | `submitReport(roundId, price)` |
| Network mean | Alg. 1 line 1 | inside `np.std` | inside `_calculateVolatility` |
| Volatility | Eq. 10; Alg. 1 line 2 | `core.compute_volatility` (`np.std`, population, 1/N) | `_calculateVolatility(prices)`, using `_sqrt` (Newton) |
| β, raw or normalized | Eq. 11–12; A-01 | `journal_engine.effective_beta` | `effectiveBeta()`: raw `betaValue`, or normalized `betaValue / sigmaNormal` |
| Adaptive α | Eq. 11; Listing 1 | `core.compute_alpha` | `_calculateAdaptiveAlpha(sigma)` |
| Edge update | Eq. 9; Listing 2; Alg. 1 lines 4–7 | `core.update_aewma_weights` | `_updateEdgeWeight(old, diff, alpha)`; stored in `mapping(uint256 => uint256)` keyed `i*10000+j`, i < j |
| Disagreement graph | Def. 2, w ≥ θ | `core.build_conflict_matrix` | `_buildAdjacency` (bitmask per node) |
| Consensus set | Sec. 4.3; Alg. 1 line 8 | `mis.greedy_mis_ordered` | `_extractMIS(adjacency, n)`: greedy minimum degree, lowest index on ties |
| Average weight | Eq. 1, w̄ = (1/\|C\|) Σ_{j∈C} w_ij | `core.average_weights_literal` (A-06 "literal") | inside `completeRound` |
| Trust score | Eq. 1; Alg. 1 line 9 | `np.exp(-averages / K)` | `_calculateTrustScore(avg)` = `_expNeg(avg·1e18/K)` |
| Slashing | Eq. 13; Listing 3; Alg. 1 line 10 | `journal_engine.apply_slashing`, policy `repeat`, λ = 1/K (A-15) | `_slashOracle(id)` |
| Consensus value | Alg. 1 line 11 | `core.consensus_value` (`np.median`) | `_median` (insertion sort; even count gives the floored mean of the two middle values) |
| Round orchestration | Algorithm 1 | `journal_engine.run_journal` loop body | `completeRound()` |

**Step order.** Fig. 2's caption lists trust scores (3) and slashing (4) before MIS extraction (5). Algorithm 1 extracts C_t (line 8) before trust scores (line 9), and Eq. 1 needs C_t. The frozen engine follows Algorithm 1, and so will the contract.

## 3. Unspecified parameters and contract design decisions

Each item below is a contract-level assumption (labelled C-xx). None is presented as the authors' choice.

| ID | Decision | Reason |
|---|---|---|
| C-01 | **Parameters come from the frozen register:** α_base 0.8, β 1.0, τ 0.4, K 1.19 (Table 3); θ = 0.1742574504243236 = 3μ_d (A-04, frozen calibration, equal to `JOURNAL_CONFIG_MANIFEST.json`); σ_normal = 0.05027744969074446 (A-02); λ = 1/K (A-15); minimum stake 1 ETH (p. 10; A-15). They are converted to 1e18 fixed point by rounding to the nearest integer. λ = floor(1e36/K). | Same configuration as the reference |
| C-02 | **β mode is a constructor parameter**, `Raw` or `Normalized`, set explicitly per deployment. Both are tested. Neither is chosen by closeness to the paper. | A-01 |
| C-03 | **σ_normal is stored on-chain.** It can be changed only by the owner, only between rounds, with an event. It is used only in normalized mode. | p. 7 mentions governance; the frozen reference uses a fixed independent calibration (A-02) |
| C-04 | **Registration is permissioned.** The owner authorizes an address, and the authorized address calls `registerOracle()` with at least the minimum stake. An identity registers once, and an index is assigned in registration order, matching Python node indices. | p. 8 refers to "small permissioned deployments" but doesn't specify the mechanism |
| C-05 | **Registration closes** once the first report of round 0 is submitted. The node set is then fixed. | The reference has fixed N. The paper is silent on joining mid-run, and a new node's zero weights would be indistinguishable from agreement. |
| C-06 | **Only the owner (operator) may call `completeRound()`**, and only when at least `minReports` reports exist for the current round. Fixtures use a majority quorum, floor(N/2) + 1. | Not specified |
| C-07 | **Missing reports.** An active oracle that didn't report in a round is left out of that round's volatility, graph, MIS, averages, median and slashing. Its stored weights to every other node are unchanged, and its trust score keeps its previous value. | Not specified. This mirrors frozen `core.keep_present_pairs`. The journal engine itself rejects missing reports. |
| C-08 | **Exponential.** e^(−x) is computed as e^(−⌊x⌋) × e^(−f), with f = x − ⌊x⌋ ∈ [0, 1). e^f comes from its Taylor series, summed until a term floors to zero; then e^(−f) = 1e36 / e^f. e^(−⌊x⌋) is repeated multiplication by the constant e^(−1) = 0.367879441171442321. For x ≥ 42 the result is 0, because e^(−42) < 1e-18. | The paper says "Taylor series" without order or range. A plain Taylor series of e^(−x) is inaccurate for the arguments that occur (attacker x ≈ 2–3, larger under volatility). |
| C-09 | **Square root** is Newton's method with integer floor. σ = isqrt(Σ(x − μ)²/n) in 1e18 units. μ is floored. | p. 10 says "Newton's method" |
| C-10 | **Slashed funds** are moved from the oracle's stake into `totalSlashed`, held in the contract, with no withdrawal path. Invariant: contract balance = Σ active stakes + totalSlashed. | Not specified |
| C-11 | **Exit.** `withdrawStake()` lets a registered oracle leave between rounds and recover its remaining stake. Its identity stays used and can't re-register, and from then on it counts as missing. It uses checks-effects-interactions and a reentrancy guard. | Not specified; needed for stake accounting and reentrancy tests |
| C-12 | **Slash policy `repeat`.** An oracle is slashed in every round in which S < τ, on its current stake, as in the frozen default. Penalty ≤ stake holds by construction, because expTerm ≤ 1e18. | A-15 |
| C-13 | **Bounds.** Price must satisfy 0 < price ≤ 1e30 (1e12 price units). MAX_ORACLES = 32. completeRound must fit the 30,000,000 block gas limit at N = 32; this is measured, not assumed. | Overflow safety and resource limits; not specified |
| C-14 | **Static baseline not implemented.** Only AEWMA is implemented on-chain; the static Eq. 2 baseline is not. | Sec. 6 describes the AEWMA contract only |
| C-15 | **Table 2 internal functions** (`_calculateVolatility`, …) can't be called directly. They are measured through a separate probe contract that inherits the main contract and exposes one external wrapper per internal function. The result is reported both raw and minus an empty-wrapper baseline. | The paper doesn't say how internal functions were measured |
| C-16 | **Chain configuration.** Hardhat network hardfork `shanghai`, compiler `evmVersion` `paris` (the solc 0.8.19 default), block gas limit 30M. | The paper gives only the compiler version and optimizer runs |

## 4. Expected precision differences

- **Inputs.** Fixture prices are decimal strings with at most 12 decimals. Solidity receives them exactly as integers × 1e18. Python receives the nearest double, so near 2000 the representation error is ≤ 2.3e-13.
- **Rounding.** Every fixed-point product and quotient floors, so each operation is off by at most 1e-18 relative. Weights accumulate this over rounds, but it stays ≪ 1e-12 over 40 rounds.
- **Exponential.** The C-08 error is expected below 1e-16 absolute. It is measured in the math tests against a high-precision reference.
- **Expected outcome.** The dominant discrepancy should be Python's own double rounding (≈1e-13), not the contract. Discrete outcomes should be identical except where a Python value lies within ≈1e-12 of θ or τ. The boundary fixtures keep a margin ≥ 1e-8 from both.

## 5. Comparison design (Phase E)

- **Python reference values:**
  - For every complete-report scenario, the reference is the frozen `dtd.journal_engine.run_journal` with `keep_weights=True`. It is called on the fixture matrix with the calibrated frozen parameters and T, N overridden.
  - Missing reports (scenario 7) can't run through the journal engine, which rejects missing values. Their reference is `harness/reference_model.py`, an extension-only model built solely from frozen functions (`core.compute_volatility`, `compute_alpha`, `update_aewma_weights`, `keep_present_pairs`, `build_conflict_matrix`, `average_weights_literal`, `compute_penalty`, `consensus_value`; `mis.greedy_mis_ordered`) and applying C-07.
  - Before use, that model must reproduce `run_journal` on every complete scenario within the tolerance in Sec. 6.
- **Fixtures** are deterministic: a seeded numpy generator in the harness, or explicit constructions. N = 20 unless stated, under both β modes.
  1. All honest oracles agree exactly.
  2. Small honest noise (SD 0.052, Table 3).
  3. One malicious oracle (index 19, δ = 3.0, from round 10).
  4. Three coordinated malicious oracles (17–19, identical value truth + 3.0).
  5. Whitewashing: index 19 honest for 20 rounds, then δ = 3.0.
  6. Flash crash: honest noise SD × 5 for rounds 15–24.
  7. Missing submissions, in a fixed pattern, including a missing attacker.
  8. Trust-threshold boundary (S = τ ± margin) and θ boundary (w = θ ± margin), built separately for each β mode.
  9. Zero volatility (identical reports) and near-zero volatility (spreads ~1e-9).
  10. Maximum network size, N = MAX_ORACLES = 32.
- **Quantities compared** every round:
  - σ_t, α_t, all pairwise weights;
  - graph edges (from the contract's own adjacency routine);
  - consensus set, average weights, trust scores, flagged set;
  - penalties, stakes, consensus price.

## 6. Tolerances and mismatch rule (fixed before testing)

| Quantity | Units | Tolerance \|Solidity − Python\| |
|---|---|---|
| σ_t, pairwise weights, average weights, consensus price | price units | ≤ 1e-9 |
| α_t, trust scores | dimensionless | ≤ 1e-9 |
| penalties, stakes | ETH | ≤ 1e-9 |
| edges, consensus set, flagged set, reporter set | discrete | exact |

- **Discrete mismatches.** A mismatch may be classified as **boundary-indeterminate** only if the Python value deciding it (w_ij versus θ, or S_i versus τ) lies within 1e-9 of the threshold. Any other discrete mismatch, and any continuous difference above tolerance, is a **failure**.
- **On failure:** the affected comparison stage stops, the evidence is preserved, and the Python output is not changed.
- **Reporting:** the maximum observed error is reported for every quantity.

## 7. Planned security tests (Phase F)

- **Access control:** unauthorized registration; duplicate registration; reports from unregistered or withdrawn oracles; non-owner `completeRound`, `authorizeOracle` and `setSigmaNormal`.
- **Submissions:** duplicate submission in a round; wrong round id; zero, negative-equivalent and above-bound prices.
- **Round lifecycle:** `completeRound` below quorum; registration after round 0 starts; σ_normal change during an open round.
- **Reentrancy:** a malicious oracle contract re-entering `withdrawStake` from its receive hook.
- **Overflow and underflow:** price bound; constructor parameter validation; repeated slashing to a tiny stake.
- **Fixed-point:** `_sqrt`, `_expNeg`, α, edge update and median against BigInt and high-precision references, with error bounds.
- **Stake accounting:** the C-10 invariant after every operation; penalty ≤ stake; repeated slashing never makes stake negative.
- **Consensus:**
  - an attacker can't submit for another oracle, finalize a round, change parameters or submit twice;
  - deterministic tie-breaking against an independent JS greedy implementation on random graphs;
  - Proposition 1 recovery.
- **Resources:** N = 32 fits the block gas limit; MAX_ORACLES + 1 registration is refused; `completeRound` with too little gas reverts atomically.

## 8. Planned gas measurements (Phase F)

- **Setup:** local Hardhat network, Solidity 0.8.19, optimizer 200 runs, N = 20.
- **Operations measured:** `registerOracle()`, `submitReport()`, `completeRound()`, and the probe wrappers for `_calculateVolatility`, `_calculateAdaptiveAlpha`, `_updateEdgeWeight`, `_calculateTrustScore`, `_slashOracle` and `extractMIS()`.
- **Conditions:** reported separately for the first round (zero-to-nonzero SSTOREs) and steady state.
- **Scaling:** `completeRound()` is also measured at N = 4…32.
- **Reporting:** deviations from Table 2 are reported, not tuned away. One internal inconsistency in the paper is recorded but not resolved: it states 2,900 gas per warm SSTORE, yet 12,350 per edge update and 190 × 12,350 ≈ 2.35M.
