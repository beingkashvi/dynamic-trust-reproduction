# Solidity extension: running it

Written for: you and your independent reviewer.

This folder is an isolated extension on branch `solidity-extension`. It adds a Solidity implementation of the paper's on-chain component (Sec. 6, Listings 1–3, Algorithm 1). It does not change, rerun or reinterpret the approved Python reproduction at `b073cc1e9e2e17d7539baf91de336a780e499cb5`. Everything runs on Hardhat's in-process local network with simulated ETH. No script connects to a testnet or mainnet, and the gas and demo scripts refuse to run on any network other than `hardhat`.

## Toolchain (pinned)

| Component | Version |
|---|---|
| Node.js | v20.16.0 (npm 10.8.1) |
| Hardhat | 2.28.6 |
| @nomicfoundation/hardhat-ethers | 3.1.3 |
| ethers | 6.16.0 |
| TypeScript / ts-node | 5.9.3 / 10.9.2 |
| solc | 0.8.19+commit.7dd6d404, optimizer enabled, 200 runs, evmVersion `paris` |
| Network | Hardhat, chainId 31337, hardfork `shanghai`, block gas limit 30,000,000, 70 accounts × 100 ETH |
| Python (reference only) | the approved project's `.venv` interpreter, used read-only |

Exact dependency versions are in `package.json` and `package-lock.json`.

## Commands

Run from `solidity_extension/`:

```sh
npm ci                     # install the pinned toolchain
npx hardhat compile        # compile contracts/
npx hardhat test           # 37 tests: arithmetic, MIS, security, in-suite parity
npm run demo               # deploy, register and fund 20 oracles, run 30 rounds, print results
npm run gas                # gas benchmark -> results/gas/
npm run compare            # run all 26 fixtures on the contract -> results/solidity_outputs/
/Users/kashvi/Desktop/dtd/.venv/bin/python -I harness/compare.py   # compare with the Python reference
```

You only need to regenerate the Python reference values if the fixtures change. The command does not write into the original project:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/kashvi/Desktop/dtd-solidity-extension \
  /Users/kashvi/Desktop/dtd/.venv/bin/python harness/make_fixtures.py
```

It imports the frozen `dtd` package from this worktree's unchanged copy at the approved commit. It writes only into `fixtures/` and `results/python_reference/`.

## Layout

| Path | Contents |
|---|---|
| `contracts/DynamicTrustDecay.sol` | The contract |
| `contracts/test/DynamicTrustDecayProbe.sol` | Test-only contract that exposes internal functions for arithmetic tests and per-operation gas (C-15) |
| `contracts/test/ReentrantOracle.sol` | Test-only malicious oracle for the reentrancy test |
| `scripts/` | `lib.ts`, `run_fixtures.ts`, `gas_benchmark.ts`, `demo_round.ts` |
| `test/` | Mocha tests (`math`, `mis`, `security`, `parity`) |
| `harness/` | Python fixture generator, reference model for missing reports, comparison, high-precision e^(−x) reference |
| `fixtures/` | `TOLERANCES.json` (committed before any comparison), fixture inputs, `math_reference.json` |
| `results/` | Python reference outputs, Solidity outputs, comparison, test logs, gas, demo log |
| `evidence/` | Phase A preservation scripts and log; Phase G integrity scripts and logs |
| `reports/` | Plan, implementation, comparison, gas, security, assumptions and integrity reports |
