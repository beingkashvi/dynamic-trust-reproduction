# Phase 7 scope exclusion: Solidity and on-chain reproduction

**Date:** 2026-11-07. **Decision:** **Phase 7 is OUT OF SCOPE** for this project, by the user's final scope decision. This reproduction is **simulation-only**. Phase 7 is not approved, and nothing in it was attempted.

## What was excluded

The reproduction plan lists Phase 7 as optional, needed only for complete system-level coverage. It was deliberately excluded:

- **No Solidity implementation.** The paper's contract (Sec. 6, Listings 1–3, Eq. 19) was not written, compiled or tested. That covers fixed-point `computeAlpha`, `_updateEdgeWeight`, `_applySlashing` with Taylor-series `exp`, registration and staking, `completeRound()` and `extractMIS()`.
- **No contract execution.** Nothing ran on Hardhat, a testnet or any EVM, and no Solidity/Python numerical-parity tests exist.
- **No gas measurements and no on-chain benchmarks.** No figure was measured for registration, reporting, volatility, adaptive α, edge updates, trust, slashing, `completeRound()` or `extractMIS()`.
- **No Phase 7 work of any kind.** No Phase 7 experiment, implementation, test or result exists in this repository. No artificial PASS or placeholder result was created.

## What this means for the paper's claims

| Paper item | Status |
|---|---|
| Table 2 gas costs (N = 20, Hardhat, Solidity 0.8.19, optimizer 200 runs; p. 8) | **NOT EVALUATED / OUT OF SCOPE**; not independently reproduced |
| Eq. 19 and Listings 1–3 (p. 10) | **NOT EVALUATED / OUT OF SCOPE** |
| Sec. 6.2 contract design: packed keys, Newton square root, batch updates, deterministic on-chain greedy | **NOT EVALUATED / OUT OF SCOPE** |
| "190 × 12,350 ≈ 2.35M" for `completeRound()` (p. 10) | The arithmetic alone was checked in Phase 0 (`PAPER_TO_CODE_MATRIX.md` M-49: 2,346,500). **No gas figure was measured** |
| Practicality and deployability on-chain | **NOT EVALUATED / OUT OF SCOPE** |

**This is a scope limitation, not evidence either way.** It doesn't show that the paper's on-chain claims are correct, and it doesn't show they are wrong. No contract-specific claim can be called independently reproduced.

**Related simulation results aren't substitutes:**

- The Phase 5 timing figures are CPU time for a Python implementation on one machine. They say nothing about gas.
- The Phase 6 operation-count and storage results are mathematical statements about the update rule, not about the contract's gas or storage layout.
- Stake and slashing figures in Phases 3–5 depend on the frozen economic assumption A-15. They are not a verified reproduction of the authors' contract.

## Integrity

- **Engine unchanged.** The frozen simulation engine was not modified to compensate for the excluded contract (`dtd/`, `experiments/` and the registry are unchanged).
- **Phase 7 remains unapproved.** `APPROVALS.json` never lists `phase7`, and the Phase 8 gate requires this record and refuses while any stage other than `phase8` is approved.
- **Expanding scope later** would need explicit user authorization, its own release gate and independent review.
