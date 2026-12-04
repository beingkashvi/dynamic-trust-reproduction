# Phase 6 evidence index

**Status:** complete, stopped for independent review. **Phase 6 work is uncommitted** at the time of hand-over, on top of authorization commit `2181fe4`. Hashes below are the first 16 characters of SHA-256.

## References

| Item | Value |
|---|---|
| Published journal | Ababneh et al., Cluster Computing (2026) 29:725, DOI 10.1007/s10586-026-06529-4 |
| PDF SHA-256 | `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de` |
| Phase 5 execution commit | `e5e63b24ae3e83a84b75b7bc7e5522835c3ac1ae` (unchanged) |
| Phase 5 closing commit | `3d7c1b0232ee66600959dae878d1675bbf583c89` |
| Phase 6 authorization commit | `2181fe420940bad6bc1e15b6ec7b351238f2d157` |
| Phase 5 archive SHA-256 | `0c7e458325c225958c4f6d5fc4237172747947e92d4a4b1418a738546d54fdbe`; rechecked by the gate |
| Off-device backup, Phases 4 and 5 | **None.** See `RAW_ARCHIVE_STATUS.md` |

## Authorization and release gate

1. **The simulation gate can't recognize Phase 6.** `python -m experiments.published.release_check --stage phase6` reports **NOT READY** on 3 checks: stage not registered, approvals file invalid for the runner, stage not approved. Its other 8 checks pass.
2. **That refusal was kept.** `runner.py` is hash-frozen, and neither it nor `release_check.py` was edited. `APPROVALS.json` is `["phase6"]`, so the runner refuses every E1–E6 and A29 cell.
3. **A separate versioned gate was added:** `python -m theory_published.release_gate --stage phase6`, record version 1. It reports **READY, 17 of 17 checks, clean tree, at `2181fe4`**, before any theorem-validation work. It fails if the simulation refusals stop holding. This is documented as J6-1 in `DECISIONS.md`.
4. **Approval tests were updated without weakening them.** They now also require refusal of E5 and E6. New tests cover malformed, unregistered and over-broad approvals, dirty trees, an unclosed Phase 5, and changed frozen hashes.
5. **Frozen state.** No file under `dtd/` or `experiments/` differs from `2181fe4`. Raw source, analysis and registry hashes equal the baseline.

**One sequence detail:** the journal theorem pages were read before the gate, as Step 3 asks. Derivations, scripts and verdicts came after it.

## Test results

| Run | Result |
|---|---|
| Full suite at authorization | 487 passed |
| Full suite at hand-over | 523 passed, 0 failed |
| Phase 6 and gate tests | 61 listed by name |
| Determinism | Monte Carlo log and CSVs, and the deterministic log, identical on rerun |

These are project-reported. No reviewer has rerun them.

**To rerun:** `.venv/bin/python -m theory_published.run_phase6 --part deterministic --max-graph-n 7` and `--part monte_carlo --out <folder>`. Both refuse unless `phase6` is the only approved stage.

## Files

| Path | What it is | SHA-256 prefix |
|---|---|---|
| `reports/published/PHASE6_THEORY.md` | Full analysis | `8ce2e75312682ee1` |
| `reports/published/PHASE6_SUMMARY.md` | Summary | `5c3e6e041720287b` |
| `reports/published/THEOREM_VERDICT_MATRIX.csv` | One row per claim; 34 rows | `e6b33b76a735fee1` |
| `reports/published/scripts/phase6_write_matrix.py` | Generates the matrix | `e43ef379a79191e5` |
| `reports/published/THEORY_STAGE_GATE.json` | Versioned gate record | `0023494c36582be0` |
| `theory_published/release_gate.py` | Theory-stage gate | `98c14d47e40c8b95` |
| `theory_published/model.py` | Independent model, separate from the frozen engine | `f580b82e263677c8` |
| `theory_published/claims.py` | Deterministic proofs checks and counterexamples, printed values | `483fc5363d70981b` |
| `theory_published/monte_carlo.py` | Seeded observations | `f8ec77c57ef3b0f9` |
| `theory_published/run_phase6.py` | Entry point; refuses unless phase6 is the only approved stage | `d430a9b89311d15a` |
| `tests/published/test_theory_gate.py` | Gate tests, including negative cases | `13deaa3a19f2910e` |
| `tests/published/test_phase6_theory.py` | Regression tests for every proof check and counterexample | `e33b49a043d1ed3a` |
| `reports/published/phase6_evidence/logs/deterministic_claims.txt` | Printed intermediate values | `46def9fe3d058fc9` |
| `reports/published/phase6_evidence/logs/monte_carlo.txt` | Monte Carlo log, seed 20261106 | `3dcc7bbb87346865` |
| `reports/published/phase6_evidence/logs/determinism_rerun.txt` | Rerun comparison | `8e3f97a174cf66e6` |
| `reports/published/phase6_evidence/logs/pytest_final.txt` | Full suite | `e34c3e5ed85a393a` |
| `reports/published/phase6_evidence/logs/pytest_phase6_verbose.txt` | Phase 6 and gate tests by name | `c084f0355d283d4d` |
| `reports/published/phase6_evidence/logs/pytest_phase6_gate.txt` | Full suite at the authorization commit | `e94313021b15973f` |
| `reports/published/phase6_evidence/logs/release_check_phase6.txt` | Simulation gate: NOT READY, as required | `4cfefc5ef76288c6` |
| `reports/published/phase6_evidence/logs/theory_gate_phase6.txt` | Theory gate: READY on a clean tree | `f039f6800fd25dd9` |
| `reports/published/phase6_evidence/derived/mc_t1_pair_bias.csv` | Theorem 1 bias | `8035afdf896d66d6` |
| `reports/published/phase6_evidence/derived/mc_p3_no_crash_control.csv` | No-crash control | `92f9611b12e4c593` |
| `reports/published/phase6_evidence/derived/mc_t4_recovery.csv` | Recovery | `1d1b97535443217e` |
| `reports/published/phase6_evidence/derived/mc_p2_t3_fpr_by_gamma.csv` | FPR by γ | `da91052ecc0f9d61` |

## Where each counterexample lives

| Claim | Function in `theory_published/claims.py` | Test |
|---|---|---|
| Eq. 3 | `definition4` | `test_eq3_literal_relative_change_is_constant_in_t` |
| Eq. 4 | `equation4` | `test_eq4_fails_at_400_rounds_with_fixed_k` |
| Eq. 6 | `property1` | `test_eq6_rhs_below_one_at_alpha_base_and_true_trust_is_not_geometric` |
| Eq. 7 | `property2` | `test_eq7_vacuous_on_bounded_range`, `test_eq7_fixed_c_fails_for_unbounded_gamma` |
| Eq. 8 | `property3` | `test_eq8_breaks_after_one_later_honest_deviation` |
| Theorem 1 | `theorem1` | `test_theorem1_two_point_counterexample_is_exact`, `test_theorem1_no_uniform_alpha_min_freezes_a_stationary_pair` |
| Theorem 2 | `theorem2`, `eq16_grid`, `capture_example`, `corrected_grid` | `test_theorem2_counterexamples`, `test_eq16_never_exceeds_true_ttd_under_constant_alpha`, `test_attackers_only_set_keeps_attackers_unflagged_with_honest_majority` |
| New attack vector | `freeze_attack` | `test_volatility_freeze_blocks_detection_that_static_makes` |
| Theorem 3 | `theorem3` | `test_theorem3_counterexamples` |
| Theorem 4 | `theorem4`, `recovery_grid` | `test_theorem4_fails_when_alpha_is_below_base`, `test_theorem4_domain_boundaries` |
| Proposition 1 boundary, greedy shortfall | `proposition1`, `greedy_guarantees` | `test_proposition1_exhaustive_and_boundary`, `test_smallest_greedy_shortfall_example` |
| Frozen-core replay of four counterexamples | – | `test_counterexamples_replay_through_frozen_core` |

## Known gaps

- All evidence is project-generated, and no reviewer has rerun it.
- Prop. C1–C3 and the conditional Theorem 1 are new and unreviewed.
- Monte Carlo results are observations under frozen assumptions, not proofs.
- Exhaustive checks stop at N = 7 or 8; grids are finite.
- The Fig. 4 reading at 4× is visual.
- The cited (Δ + 2)/3 source was not audited.
- Table 2 gas is not verifiable until Phase 7, which is deferred.
- The legacy `theory/` scripts stay in the repository, unused here and unchanged.
