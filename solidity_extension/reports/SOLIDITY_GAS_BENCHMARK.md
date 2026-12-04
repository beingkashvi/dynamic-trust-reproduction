# Solidity gas benchmark (Table 2 comparison)

Written for: you and your independent reviewer.

**Setup.** Local Hardhat in-process network (chainId 31337, hardfork `shanghai`, block gas limit 30M) with simulated ETH only. solc 0.8.19+commit.7dd6d404, optimizer enabled at 200 runs, `evmVersion` `paris`. N = 20. The workload is fixture `s03_one_malicious__raw` for 30 rounds (oracle 19 attacks from round 10). The script is `scripts/gas_benchmark.ts`. Outputs are in `results/gas/`: `gas_benchmark.json`, `table2_comparison.csv`, `completeRound_scaling.csv`, plus the log. Two runs gave identical numbers.

**Nothing was tuned toward Table 2.** The contract was written from Listings 1–3 and Algorithm 1. It was not changed after these figures were measured.

## 1. Method

- **Public functions** (`registerOracle`, `submitReport`, `completeRound`) are measured by transaction receipt `gasUsed`. That figure includes the 21,000 intrinsic cost and calldata.
- **Internal functions** (C-15) can't be called directly. They are measured through `DynamicTrustDecayProbe`, which inherits the contract and adds one external wrapper per function. Each wrapper stores its result in `sink`, so the work can't be optimized away.
  - The **net** figure is the probe transaction minus an empty wrapper with the same calldata. Scalar probes use `probeNoop(uint256)`; array probes use `probeNoopArray(uint256[], uint256)` with the identical array.
  - Before each probe, `sink` is set to a fresh non-zero value so the probe and the baseline pay the same SSTORE cost.
  - Raw probe figures are recorded alongside the net figures in `gas_benchmark.json`.
- **Storage state** is reported separately for steady state and first write wherever that matters:
  - writing a zero slot costs 22,100 gas;
  - rewriting a non-zero slot costs 2,900, plus 2,100 for a cold read.

## 2. Table 2 comparison (N = 20)

| Operation | Paper (Table 2) | Measured (median) | Measured / paper | What is measured |
|---|---|---|---|---|
| `registerOracle` | 112,450 | 155,628 | 1.38 | tx gas; first registration 189,828 |
| `submitReport` | 64,830 | 66,969 | 1.03 | tx gas, rounds 1–29; the first report of a round costs up to 101,169 |
| `_calculateVolatility` | 48,200 | 31,162 | 0.65 | net; 20 prices in memory, mean, squares, Newton square root |
| `_calculateAdaptiveAlpha` | 5,120 | 585 | 0.11 | net; arithmetic and immutable reads only |
| `_updateEdgeWeight` | 12,350 | 6,471 | 0.52 | net, steady state: cold read and rewrite of one weight slot. First write is 23,583 |
| `_calculateTrustScore` | 8,740 | 11,565 | 1.32 | net; reads avgWeight, computes `_expNeg`, stores trustScore (range 11,108–15,304) |
| `_slashOracle` | 21,600 | 31,541 | 1.46 | net; updates stake, lastPenalty, timesSlashed, totalStaked, totalSlashed and emits an event. First slash of an oracle is 73,190 |
| `completeRound` | 2,847,000 | 2,218,697 | 0.78 | tx gas, rounds 5–29 (range 2,170,591–2,306,997); round 0 is 5,878,323 |
| `extractMIS` | 186,500 | 103,756 | 0.56 | net; greedy MIS on a supplied 20-node adjacency, no storage |

There is one more measured figure, not in Table 2: `extractMIS` including loading 190 weights from storage and thresholding at θ costs 748,691 net.

**Reading the differences.** These are observations, not corrections.

- **Storage layout.** The `Oracle` struct has seven fields. Registration also writes an index mapping and `totalStaked`. A larger struct explains a higher `registerOracle` cost. The paper doesn't give its struct.
- **Slashing bookkeeping.** `_slashOracle` maintains two global totals, the C-10 invariant, and two per-oracle counters. Listing 3 shows only the stake update and the event.
- **Measurement method unknown.** The paper doesn't say how internal functions were measured: call overhead, calldata, storage state, or with/without the SSTORE of the result. Probe figures from different methods can differ by tens of thousands of gas. The internal-function rows are therefore indicative only.
- **completeRound per pair.** Steady state is 2,218,697 / 190 ≈ 11,700 gas per pair, all-inclusive.
- **Paper inconsistency, recorded and not resolved.** The paper states 2,900 gas per warm SSTORE, yet costs `_updateEdgeWeight` at 12,350 and gives `completeRound` as 190 × 12,350 ≈ 2.35M, while Table 2 lists 2,847,000. Here the measured steady-state edge update is 6,471 net: cold SLOAD 2,100 + SSTORE 2,900 + arithmetic.

## 3. completeRound scaling (honest prices plus one attacker; 6 rounds each)

| N | Pairs | Round 0 (zero slots) | Round 5 (steady state) |
|---|---|---|---|
| 4 | 6 | 611,401 | 251,379 |
| 8 | 28 | 1,326,936 | 522,108 |
| 12 | 66 | 2,454,998 | 930,348 |
| 16 | 120 | 3,990,801 | 1,478,007 |
| 20 | 190 | 5,936,680 | 2,161,685 |
| 24 | 276 | 8,297,263 | 2,981,440 |
| 28 | 378 | 11,068,053 | 3,931,030 |
| 32 | 496 | 14,252,790 | 5,029,316 |

Growth is roughly linear in the number of pairs, which is O(N²). At MAX_ORACLES = 32 the first round uses 48% of the 30M block gas limit. The security suite also asserts that a cold N = 32 round fits under 30M.

## 4. Other transactions

| Operation | Gas |
|---|---|
| `authorizeOracle` (owner, C-04) | 45,196 |
| Scalar empty probe transaction (baseline) | 26,538 |
| Deployed bytecode, `DynamicTrustDecay` | 11,035 bytes (limit 24,576) |

## 5. Scope

These figures come from one local EVM configuration. They are not mainnet costs and include no gas-price or fee model. They were measured without forcing a match to Table 2. Table 2 remains **NOT EVALUATED / OUT OF SCOPE** in the approved reproduction (Phase 7 record), and this extension doesn't change that record.
