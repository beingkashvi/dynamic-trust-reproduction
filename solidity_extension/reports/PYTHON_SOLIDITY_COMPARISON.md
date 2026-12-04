# Python–Solidity numerical comparison (Phase E)

Written for: you and your independent reviewer.

**Result: 26 of 26 fixtures agree within the tolerances fixed before testing. There were 0 failures and 0 boundary-indeterminate cases, and the balance invariant held after every round.** 212,640 continuous values and 3,700 discrete sets were compared.

## 1. What was compared

- **Reference.** The frozen Python, used read-only. For complete-report fixtures this is `dtd.journal_engine.run_journal` with `keep_weights=True`, method `aewma`, trust averaging `literal`, slash policy `repeat`, λ = 1/K, and the calibrated θ and σ_normal from the frozen calibration (report hash `dfcd450e…c563`).
- **Missing reports.** The journal engine rejects missing values. For s07 the reference is `harness/reference_model.py`, built only from frozen `dtd.core` and `dtd.mis` functions and applying C-07. Before use it was checked against `run_journal` on all 24 complete fixtures: maximum absolute difference 0.0, identical sets (`results/python_reference_log.txt`).
- **Python not edited.** No Python file under `dtd/`, `experiments/` or `tests/` was edited or rerun as an experiment. The fixture generator imports the frozen package and calls it on new, extension-only inputs.
- **Contract runs.** Each fixture is run on a freshly deployed `DynamicTrustDecay`, with N oracles registered at 1 ETH (`scripts/run_fixtures.ts`). Outputs are in `results/solidity_outputs/`. The comparison (`harness/compare.py`) uses exact rationals: Solidity values are integer/1e18, Python values are the exact value of the stored double.
- **Quantities compared every round:**
  - σ_t, α_t and all N(N−1)/2 weights;
  - graph edges;
  - the reporter set, consensus set and flagged set;
  - average weights, trust scores, penalties and stakes for every oracle;
  - the consensus price.

## 2. Tolerances (from `fixtures/TOLERANCES.json`, committed in `5900371` before any comparison)

| Quantity | Tolerance |
|---|---|
| σ, α, weights, averages, trust, consensus price | absolute 1e-9 |
| penalty, stake | absolute 1e-9 ETH |
| edges, consensus set, flagged set, reporters | exact |
| boundary-indeterminate band | Python deciding value within 1e-9 of θ or τ |

## 3. Fixtures

13 scenarios, each run in raw and normalized β mode, give 26 fixtures. N = 20 unless stated.

| Scenario | Content | Rounds |
|---|---|---|
| s01_all_agree | every oracle reports the same value | 15 |
| s02_small_noise | honest noise SD 0.052 | 30 |
| s03_one_malicious | oracle 19 at truth + 3.0 from round 10 | 30 |
| s04_three_coordinated | oracles 17–19 identical at truth + 3.0 from round 10 | 30 |
| s05_whitewashing | oracle 19 honest 20 rounds, then + 3.0 | 40 |
| s06_flash_crash | honest; noise SD × 5 in rounds 15–24 | 40 |
| s07_missing_submissions | attacker + fixed missing pattern; round 25 at exactly quorum (11/20) | 30 |
| s08a / s08b | final S of oracle 19 = τ + 1e-7 / τ − 1e-7 (built by bisection on frozen output) | 30 |
| s08c / s08d | final w(0,19) = θ − 1e-7 / θ + 1e-7 | 30 |
| s09_zero_and_near_zero_volatility | identical reports (σ = 0), then spreads of 1e-9 | 20 |
| s10_max_network_32 | N = 32 = MAX_ORACLES, three attackers | 15 |

The boundary fixtures keep a 1e-7 margin from the thresholds, above the planned 1e-8 minimum. They show that the contract decides each threshold on the same side as Python: flagged in s08b and not in s08a; edge present in s08d and absent in s08c.

## 4. Maximum absolute difference, all fixtures

| Quantity | Max \|Solidity − Python\| | Tolerance | Worst fixture |
|---|---|---|---|
| σ | 6.8e-13 | 1e-9 | s01 (both modes) |
| α | 1.09e-11 | 1e-9 | s01_all_agree__normalized |
| weights | 2.2e-13 | 1e-9 | s09 |
| averages | 1.1e-13 | 1e-9 | s06 raw |
| trust | 8.0e-14 | 1e-9 | s02 raw |
| penalty | 2.1e-14 ETH | 1e-9 | s08b raw |
| stake | 2.1e-14 ETH | 1e-9 | s08b raw |
| consensus price | 2.1e-13 | 1e-9 | s06 raw |

Per-fixture maxima are in `results/comparison/comparison_summary.csv`. `failures.csv` and `boundary_indeterminate.csv` contain headers only.

**Largest difference explained.** In s01 every report is identical. The contract computes σ = 0 exactly. Frozen `np.std` returns up to 6.8e-13, because the float mean of 20 identical doubles near 2000 is not exactly that double. Normalized β = 1/σ_normal ≈ 19.9 amplifies this into α (1.09e-11). The difference therefore comes from Python's double rounding, not the contract. It is about 90 times below tolerance, and nothing was adjusted to reduce it.

## 5. Contract change during verification

The first full test run found that `_sqrt(2)` returned 2 instead of 1 (Sec. 3 of `SOLIDITY_SECURITY_TEST_REPORT.md`). After the fix:

- all 26 fixtures were rerun on the corrected contract;
- `comparison_overall.json` is byte-identical to the pre-fix run, preserved in `results/superseded_pre_sqrt_fix/`;
- the bug could affect only σ² = 2e-36, which no fixture reaches.

The fixture generator was then restyled to the project's Python style rule (no tuple unpacking). Regenerated fixtures, Python references and comparison outputs were byte-identical to the previous ones.

## 6. Scope

This comparison shows that the contract and the frozen Python compute the same quantities on the same inputs under the same frozen assumptions. It does not reproduce any number in the paper. It does not change any E1–E6 result, theorem verdict, Phase 8 table or the project's stated conclusion.
