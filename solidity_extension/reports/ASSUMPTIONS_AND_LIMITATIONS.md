# Solidity extension: assumptions and limitations

Written for: you and your independent reviewer.

The journal PDF (SHA-256 `7d9b05be…c7de`) is the only authority. Where it is silent, the contract makes a labelled assumption, C-xx. None of these is presented as the authors' choice. The register below is the one fixed in `SOLIDITY_IMPLEMENTATION_PLAN.md` before implementation. Additions made during implementation are marked **(added)**.

## 1. Assumption register

| ID | Assumption | Where implemented / tested |
|---|---|---|
| C-01 | **Parameters:** the frozen parameters converted to 1e18 fixed point by rounding to the nearest integer (α_base 0.8, β 1.0, τ 0.4, K 1.19, θ = 0.1742574504243236, σ_normal = 0.05027744969074446). λ = floor(1e36/K) = 840336134453781512, stake 1 ETH. | Constructor; `fixtures/inputs/*.json` `contract_params` |
| C-02 | **β mode** (`Raw` or `Normalized`) is a constructor parameter. Both modes are run for every fixture, and neither is preferred. | `effectiveBeta()`; 13 scenarios × 2 modes |
| C-03 | **σ_normal** is stored on-chain and set by the owner, only when no report is pending. It emits an event. | `setSigmaNormal`; security test "refuses a sigma_normal change…" |
| C-04 | **Registration is permissioned:** the owner authorizes, the oracle registers with stake ≥ minimum, once per address. Indices follow registration order. | `authorizeOracle`, `registerOracle`; access-control tests |
| C-05 | **Registration closes** at the first report of round 0. | `submitReport`; test "closes registration…" |
| C-06 | **Only the owner calls `completeRound`**, and only with at least `minReports` reports. Fixtures use ⌊N/2⌋ + 1. | `completeRound`; quorum test |
| C-07 | **Missing oracle:** left out of that round's σ, graph, MIS, averages, median and slashing. Its stored weights and its trust score are unchanged. This mirrors frozen `core.keep_present_pairs`. | `_loadReports`; s07 fixtures; test "missing oracles keep…" |
| C-08 | **e^(−x)** = e^(−⌊x⌋) × 1e36 / Taylor(e^f), with the Taylor series summed until a term floors to 0. Returns 0 for x ≥ 42. Measured error ≤ 3 wei (3e-18) on 321 cases against an 80-digit reference; the test bound is 64 wei. | `_expNeg`; `results/tests/math_error_bounds.txt` |
| C-09 | **Square root:** Newton's method, integer floor. The mean is floored. Exact on 1,794 test values. | `_sqrt` |
| C-10 | **Slashed funds** go to `totalSlashed` and stay in the contract, with no withdrawal path. Invariant: balance = totalStaked + totalSlashed. | `_slashOracle`; checked after every round in all 26 fixtures and in the tests |
| C-11 | **Exit:** `withdrawStake()` uses checks-effects-interactions and a reentrancy guard. The identity can't re-register. **(added)** Withdrawal is refused while that oracle's report for the open round is pending, so a report can't be submitted and then left behind unslashed. | `withdrawStake`; reentrancy and pending-withdrawal tests |
| C-12 | **Slash policy `repeat`:** slashed every round with S < τ, on the current stake. Penalty ≤ stake by construction. | `_scoreAndSlash`; repeated-slashing test |
| C-13 | **Bounds:** 0 < price ≤ 1e30; MAX_ORACLES = 32. The N = 32 round is measured against the 30M block gas limit. **(added)** Constructor bounds: β, λ ≤ 1e24; trustScale ≤ 1e30; θ ≤ 1e30. | `submitReport`, constructor; validation test |
| C-14 | **No static baseline:** only AEWMA is on-chain. | — |
| C-15 | **Internal functions** are measured through a probe contract. Each probe is reported raw and net of an empty wrapper: a scalar no-op, or an array no-op with identical calldata for the array probes. | `DynamicTrustDecayProbe.sol`; `results/gas/gas_benchmark.json` |
| C-16 | **Chain:** Hardhat, hardfork `shanghai`, `evmVersion` `paris`, 30M gas limit. | `hardhat.config.ts` |
| C-17 **(added)** | **Median of an even-sized consensus set** = floor of the mean of the two middle values (np.median takes the exact mean). The difference is ≤ 5e-19. | `_median`; median test |
| C-18 **(added)** | **Step order follows Algorithm 1** (MIS before trust and slashing), not the Fig. 2 caption order. This is the same choice the frozen engine makes. | `completeRound` |

## 2. Limitations

1. **Not audited, not production secure.** The automated tests pass, which shows only that the tested properties hold on the tested inputs. No external audit was done. No static analyser (e.g. Slither) or fuzzer was run. Nothing has been deployed beyond the in-process Hardhat network.
2. **Trusted operator.** The owner alone authorizes oracles, finalizes rounds and sets σ_normal. A malicious or absent owner can censor, stall rounds or change normalized-mode behaviour between rounds. The paper doesn't specify a governance mechanism, so none is added.
3. **No commit–reveal.** Reports are public in the mempool before a round completes, so an oracle can copy others' reports instead of measuring. The paper doesn't specify a submission scheme.
4. **No round timeout.** If quorum is never reached, the round stays open.
5. **Majority assumption.** The MIS-based consensus inherits the paper's Proposition 1 conditions. A coordinated majority, or attackers whose disagreement with honest nodes stays below θ, is not excluded. The tests confirm only the Proposition 1 regime.
6. **O(N²) cost.** `completeRound` costs about 5.0M gas in steady state at N = 32, and about 14.3M in the first round. N is capped at 32.
7. **Slashed funds are locked** (C-10). There is no redistribution or burn policy, because the paper specifies none.
8. **Forced ETH.** ETH forced in with `selfdestruct` would make the balance exceed totalStaked + totalSlashed. The contract's logic uses its own accounting, never `address(this).balance`, so only the monitoring invariant would be affected.
9. **Gas figures are environment-specific:** Hardhat in-process EVM, `shanghai` rules, this storage layout and this probe method. The paper's measurement method for internal functions is not stated, so the per-operation comparison with Table 2 is indicative only.
10. **Parity is with the frozen Python configuration.** Agreement with Python shows the contract computes the same mechanism under the same frozen assumptions (A-01 … A-15, C-01 … C-18). It is not evidence about the authors' undisclosed configuration. It doesn't change any E1–E6, theorem or Phase 8 verdict.
