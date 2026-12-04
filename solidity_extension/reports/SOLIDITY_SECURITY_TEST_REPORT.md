# Solidity security test report (Phase F)

Written for: you and your independent reviewer.

**Result: 37 of 37 automated tests pass** (`npx hardhat test`, log in `results/tests/hardhat_test_log.txt`). The first run found one real contract defect, `_sqrt(2)`, which was fixed (Sec. 3). Passing tests do not make the contract production secure. It has not been audited, statically analysed or fuzzed, and it has only run on a local in-process network. See `ASSUMPTIONS_AND_LIMITATIONS.md` Sec. 2.

## 1. Coverage of the requested categories

| Category | Tests (file) | What is asserted |
|---|---|---|
| Unauthorized registration and reporting | security: "rejects registration by an unauthorized address", "rejects reports from unregistered addresses", "only the owner may authorize, complete rounds or change sigma_normal", "an attacker cannot report for another oracle, finalize rounds or alter parameters" | Custom errors `NotAuthorized`, `NotRegistered`, `NotOwner` |
| Duplicate submissions and registrations | "rejects duplicate submissions in the same round", "rejects duplicate registration and keeps identities unique" | `DuplicateReport`, `AlreadyRegistered`; oracle count unchanged |
| Incorrect round transitions | "rejects reports for past or future rounds", "refuses completeRound below quorum and resets round state after completion", "closes registration once round 0 receives its first report", "refuses a sigma_normal change while a round has reports" | `WrongRound`, `QuorumNotReached`, `RegistrationClosed`, `RoundInProgress`; round counter, mask and count after completion |
| Reentrancy | "blocks reentrancy into withdrawStake and submitReport; the attacker receives its stake exactly once" (malicious `ReentrantOracle`), "refuses withdrawal while the oracle's report for the open round is pending" | The attacker's receive hook re-enters `withdrawStake` (blocked by the guard) and `submitReport` (blocked: the oracle is already inactive). It is paid exactly once (3 ETH). Stake 0, inactive, invariant holds, later calls revert `OracleInactive`. `completeRound` and `registerOracle` make no external calls |
| Overflow and underflow | "rejects zero and out-of-range prices", "validates constructor parameters" (10 invalid configurations), "a penalty never exceeds the available stake, even at extreme average weight" (prices 1 and 1e12), "_sqrt … exact" including 2^256 − 1 | `InvalidPrice`, `InvalidParameter`; no checked-arithmetic revert at the bounds |
| Fixed-point rounding | math: `_expNeg` vs an 80-digit reference (321 cases, max error **3 wei**, bound 64); monotonicity and endpoints; `_sqrt` exact on 1,794 values; volatility, α (Listing 1), edge update (Listing 2) and median against BigInt references | `results/tests/math_error_bounds.txt` |
| Stake accounting | "keeps contract balance = active stakes + slashed funds through repeated slashing…" (25 rounds, N = 20), plus the invariant in every round of all 26 fixtures | balance = totalStaked + totalSlashed; Σ stakes = totalStaked |
| Repeated slashing | same test (≥ 20 slashes of one oracle), "trust recovery does not restore previously slashed stake" | Stake is non-increasing and never negative. After trust recovers above τ, stake stays at its slashed value |
| Missing oracles | "missing oracles keep their weights and trust score (C-07)"; fixtures s07 × 2 against the Python reference | Weights to an absent oracle and its trust score unchanged; reporter mask = present set |
| Malicious consensus manipulation | "a separated attacker minority is excluded from the consensus set and the consensus price"; mis: Proposition 1 on 100 random graphs; parity test on s03 (both modes) | Consensus set = honest set; consensus price = median of honest reports |
| Deterministic tie-breaking | mis: 400 random graphs (N 1–32, density 0–100%) against an independent JS greedy implementation; edgeless graph; single edge; complete graph returns node 0; repeated calls identical | Equal to the reference, independent and maximal |
| Resource exhaustion and gas limits | "refuses the 33rd oracle", "completeRound at N = 32 fits within the 30M block gas limit in the first (cold-storage) round", "completeRound with too little gas reverts atomically and leaves the round open" | `TooManyOracles`; cold N = 32 round 14.25M gas; an out-of-gas `completeRound` leaves round, reports and weights untouched and can be retried |
| Parity inside the suite | parity: s03_one_malicious raw and normalized, 30 rounds each | Consensus and flagged sets exact; trust, stake and price within 1e-9 every round |

## 2. Test inventory

| File | Tests |
|---|---|
| `test/math.test.ts` | 7 |
| `test/mis.test.ts` | 5 |
| `test/security.test.ts` | 23 |
| `test/parity.test.ts` | 2 |
| **Total** | **37 passing, 0 failing, 0 pending** |

## 3. Defects found and fixed during testing

| # | Finding | Severity | Fix | Effect on results |
|---|---|---|---|---|
| F-1 | `_sqrt(2)` returned 2, not 1. Newton started at z = x with y = x/2 + 1, and for x = 2 these are equal, so the loop never ran. Inputs 0, 1, 3 and all x ≥ 4 were correct | Low: affects σ only when Σ(x − μ)²/n is exactly 2e-36 | `if (x < 4) return 1;` after the zero check | All 26 fixtures rerun: the comparison summary is byte-identical to the pre-fix run. The failing log is preserved as `results/tests/hardhat_test_log_run1_before_sqrt_fix.txt` |
| T-1 | Test setup: the σ_normal test deployed with the fixture quorum (11) but registered 2 oracles | Test error, not a contract defect | Test now deploys with `minReports: 2` | — |

The `_sqrt` test now checks every integer 0–1,100 and every k² − 1, k², k² + 1 for k < 128. A gas-benchmark artifact, the first-ever write to `sink`, was also found and corrected before any figure was reported (`SOLIDITY_GAS_BENCHMARK.md`).

## 4. Known residual risks (not mitigated by this implementation)

1. **Trusted owner.** The owner authorizes oracles, finalizes rounds and sets σ_normal.
2. **No commit–reveal.** Reports are visible before the round closes, so copying is possible.
3. **No round timeout.** A round that never reaches quorum stays open.
4. **Majority and below-θ attacks.** Attackers who are a coordinated majority, or who stay below θ, are not excluded. This is a property of the paper's mechanism (Proposition 1 conditions).
5. **Slashed funds are locked in the contract.**
6. **Forced ETH** would break only the monitoring equality, not the logic.
7. **Gas grows as O(N²).** N is capped at 32.

## 5. What this report does not claim

It doesn't claim the contract is secure for deployment. It doesn't claim the tests are exhaustive, or that the paper's own contract behaves the same way. The paper's contract source is not in the PDF beyond Listings 1–3.
