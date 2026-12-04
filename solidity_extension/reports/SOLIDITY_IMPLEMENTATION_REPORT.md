# Solidity implementation report

Written for: you and your independent reviewer.

**Status: implemented and verified, not independently reviewed.** This is an isolated extension on branch `solidity-extension`. It is ready for a separate independent review and makes no claim of approval.

## 1. Summary

| Item | Result |
|---|---|
| Contract | `contracts/DynamicTrustDecay.sol`: 564 lines, solc 0.8.19, optimizer 200 runs; 11,035 bytes deployed |
| Paper coverage | Eq. 1, 9, 10, 11 (both β modes), 13; Listings 1–3; Algorithm 1; Sec. 4.3 MIS; Sec. 6.2 staking, packed keys, Newton square root, Taylor exponential |
| Python parity (Phase E) | 26/26 fixtures within pre-declared tolerance (1e-9); 0 failures, 0 boundary-indeterminate; max difference 1.09e-11 (α), all others ≤ 6.8e-13 |
| Tests (Phase F) | 37/37 passing; one contract defect found (`_sqrt(2)`) and fixed |
| Gas (Table 2) | Measured and reported without tuning. `completeRound` at N = 20 in steady state is 2,218,697 (paper 2,847,000). Other rows range from 0.11× to 1.46× the paper's figures |
| Original project | Unchanged. Phase G passed; see `ORIGINAL_PROJECT_INTEGRITY_REPORT.md` |

## 2. Authority and baseline

- **Paper:** the journal PDF, `dynamic_trust_final_paper.pdf`, SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`. Algorithm 1, Table 2 and Listings 1–3 were read from page images rendered from it. The preprint and the authors' repository were not used.
- **Baseline:** approved commit `b073cc1e9e2e17d7539baf91de336a780e499cb5` on `published-reproduction`, which contains the package commit `6379196b085af170ec39b5b45fa629586df232b0`.
- **Branch:** `solidity-extension` was created from the baseline in its own worktree, `/Users/kashvi/Desktop/dtd-solidity-extension`. Every new file is under `solidity_extension/`.
- **Preservation (Phase A):** done before any work began. A git bundle of all refs, the tracked-file manifest, both PDFs, `data/raw` and every raw archive were copied to the write-protected folder `/Users/kashvi/Desktop/dtd_preservation_20261204`. Recovery from the bundle was demonstrated. Log: `evidence/phase_a/phase_a_log.txt`.

## 3. Contract design

| Paper element | Contract | Notes |
|---|---|---|
| Registration and stake (Sec. 6.2) | `authorizeOracle`, `registerOracle() payable` | Permissioned (C-04); min stake 1 ETH; ≤ 32 oracles; registration closes at the first report (C-05) |
| Reports (Fig. 2 step 1) | `submitReport(roundId, price)` | One per oracle per round; round id must match; 0 < price ≤ 1e30 |
| Eq. 10 volatility | `_calculateVolatility` | Population SD; mean floored; Newton integer square root (C-09) |
| Eq. 11 α, Listing 1 | `_calculateAdaptiveAlpha`, `effectiveBeta` | β mode fixed at deployment: raw β, or β / σ_normal (C-02); σ_normal owner-set between rounds (C-03) |
| Eq. 9 AEWMA, Listing 2 | `_updateEdgeWeight` | One `uint256` per pair, key i·10000 + j with i < j; O(1) storage per pair |
| Def. 2 graph, θ | `_buildAdjacency` | Edge iff w ≥ θ. θ is the edge threshold and is kept separate from τ |
| Sec. 4.3 MIS | `_extractMIS` | Greedy minimum degree; ties go to the lowest index; bitmask implementation |
| Eq. 1 trust | `_averageWeight`, `_calculateTrustScore` | Literal average over the consensus set C (excluding self, divided by \|C\|); S = e^(−w̄/K) (C-08) |
| Eq. 13 slashing, Listing 3 | `_slashOracle` | Exactly Listing 3; S < τ; `repeat` policy (C-12); penalty ≤ stake; `OracleSlashed` event; funds to `totalSlashed` (C-10) |
| Recovery | — | Trust recovers through decaying weights. Slashed stake is never restored (tested) |
| Algorithm 1 | `completeRound()` | Order: σ → α → weights → graph → MIS → trust → slashing → median of the consensus set. Owner only, quorum ⌊N/2⌋+1 (C-06); missing oracles left out (C-07) |
| Exit | `withdrawStake()` | Checks-effects-interactions plus a reentrancy guard. Refused while that oracle's report is pending (C-11) |

All unspecified choices are in `ASSUMPTIONS_AND_LIMITATIONS.md`: C-01 to C-16 as planned, plus C-17 and C-18 added during implementation. None was chosen by closeness to the paper's numbers.

## 4. Verification

1. **Parity with the frozen Python (Phase E).** See `PYTHON_SOLIDITY_COMPARISON.md`.
   - Fixtures: 13 scenarios × 2 β modes, covering all ten requested scenario types, with four boundary fixtures at ±1e-7 from τ and θ.
   - Every per-round quantity was compared exactly or within 1e-9, as fixed in `fixtures/TOLERANCES.json` before testing (commit `5900371`).
2. **Security and arithmetic tests (Phase F).** See `SOLIDITY_SECURITY_TEST_REPORT.md`.
3. **Gas (Phase F).** See `SOLIDITY_GAS_BENCHMARK.md`.
4. **Demonstration.** `npm run demo` (`results/demo_round_log.txt`):
   - deploys the contract, then registers and funds 20 oracles with 1 ETH each;
   - runs the 30 rounds of s03;
   - oracle 19 is excluded and slashed in every round from round 10, down to 1 wei;
   - final balance 20 ETH = 19.000000000000000001 staked + 0.999999999999999999 slashed.

## 5. Changes made during verification (all inside `solidity_extension/`)

| Change | Why | Evidence |
|---|---|---|
| `_sqrt`: `if (x < 4) return 1;` | Defect F-1 found by tests | Pre-fix log kept; fixtures rerun; comparison byte-identical |
| Security test quorum override | Test setup error T-1 | — |
| Probe `probeNoopArray` added; benchmark primes `sink`; raw and net figures both recorded | Fair array baseline; remove the zero-slot first-write artifact; C-15 asks for both figures | `results/gas/` |
| `make_fixtures.py`, `compare.py`: tuple unpacking replaced by indexing | Project Python style rule | Regenerated outputs byte-identical |
| Stray `dtd/__pycache__/` removed from the **extension worktree** | Created by one early exploratory import without `PYTHONDONTWRITEBYTECODE`. Bytecode only, git-ignored, never in the main checkout | `evidence/phase_g/removed_worktree_pycache.txt` |

## 6. Deliverables

| Deliverable | Path (under `solidity_extension/`) |
|---|---|
| Contract | `contracts/DynamicTrustDecay.sol` |
| Hardhat project and run documentation | `package.json`, `package-lock.json`, `hardhat.config.ts`, `tsconfig.json`, `README.md` |
| Scripts | `scripts/run_fixtures.ts`, `scripts/gas_benchmark.ts`, `scripts/demo_round.ts`, `scripts/lib.ts` |
| Tests | `test/*.test.ts`, `contracts/test/*.sol` |
| Comparison results | `results/python_reference/`, `results/solidity_outputs/`, `results/comparison/` |
| Gas comparison | `results/gas/`, `reports/SOLIDITY_GAS_BENCHMARK.md` |
| Security report | `reports/SOLIDITY_SECURITY_TEST_REPORT.md` |
| Assumptions and limitations | `reports/ASSUMPTIONS_AND_LIMITATIONS.md` |
| Plan, written before implementation | `reports/SOLIDITY_IMPLEMENTATION_PLAN.md` |
| Integrity proof | `reports/ORIGINAL_PROJECT_INTEGRITY_REPORT.md`, `evidence/` |

## 7. Relation to the approved reproduction

- **Nothing is folded in.** No Solidity result is added to the E1–E6 tables, the theorem verdicts or the Phase 8 package.
- **The Phase 7 record is not overwritten.** It still describes the approved package, in which Table 2 and Listings 1–3 are NOT EVALUATED / OUT OF SCOPE. This extension is separate, unreviewed work on another branch.
- **The approved conclusion stands unchanged:** *"The published paper is not reproduced as a whole under the frozen simulation assumptions."*
- **What parity shows, and what it doesn't.** Parity shows that the contract computes the same mechanism as the frozen Python under the same frozen assumptions. It doesn't reproduce the paper's numerical results. The Table 2 comparison is indicative only, because the paper's measurement method is unstated.
