# Phase 6 evidence index

**Status:** R6 review received; R6b corrections applied and awaiting final independent approval. Phase 7 and Phase 8 have not started. **Phase 6 work is still uncommitted**, on top of authorization commit `2181fe4`. Hashes below are the first 16 characters of SHA-256 and describe the current files. The first hand-over's hashes are in `phase6_evidence/r6b/pre_correction/PHASE6_EVIDENCE_INDEX.md`.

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

**What the gate evidence does and doesn't show.** The READY transcript is a point-in-time attestation at `2181fe4`. At run time, `require_theory_stage` checks only the approved stage and gate record; it doesn't rerun the 17 checks or revalidate frozen hashes. A fresh run during R6b reports **NOT READY on one check, the clean tree**, because Phase 6 is uncommitted; the other 16 pass, including all frozen hashes (`r6b/frozen_state.txt`).

## Test results

| Run | Result |
|---|---|
| Full suite at authorization | 487 passed |
| Full suite at first hand-over | 523 passed, 0 failed |
| **Full suite after R6b** | **534 passed, 0 failed** |
| Phase 6 and gate tests after R6b | 72 listed by name |
| Determinism | First hand-over: Monte Carlo log and CSVs, and the deterministic log, identical on rerun. After R6b: Monte Carlo log and all four CSVs byte-identical; the deterministic log only gains lines |

These are project-reported. The R6 reviewer recalculated central counterexamples and spot-ran eight functions, but did not rerun the full suite, the Monte Carlo or the graph enumeration.

**To rerun:** `.venv/bin/python -m theory_published.run_phase6 --part deterministic --max-graph-n 7` and `--part monte_carlo --out <folder>`. Both refuse unless `phase6` is the only approved stage. Reproducer for the two boundary cases, standard library only: `.venv/bin/python -I reports/published/scripts/phase6_r6b_reproduce.py`.

## Files

| Path | What it is | SHA-256 prefix |
|---|---|---|
| `reports/published/PHASE6_R6B_CORRECTIONS.md` | Response to R6b-1 and R6b-2, with proofs | `a3f7f14cd20eee66` |
| `reports/published/PHASE6_THEORY.md` | Full analysis, corrected | `864d57b9c7893793` |
| `reports/published/PHASE6_SUMMARY.md` | Summary, corrected | `47df5c4033a583e6` |
| `reports/published/THEOREM_VERDICT_MATRIX.csv` | One row per claim; 34 rows; two changed | `2a4ec6d563f23239` |
| `reports/published/scripts/phase6_write_matrix.py` | Generates the matrix | `40040f5ba4f13cb3` |
| `reports/published/scripts/phase6_r6b_reproduce.py` | **New.** Stand-alone reproduction of both boundary cases | `32e1aded42c5b9a0` |
| `reports/published/THEORY_STAGE_GATE.json` | Versioned gate record | `0023494c36582be0` |
| `theory_published/release_gate.py` | Theory-stage gate; unchanged | `98c14d47e40c8b95` |
| `theory_published/model.py` | Independent model, separate from the frozen engine; corrected | `09d776559a738dbe` |
| `theory_published/claims.py` | Deterministic proof checks and counterexamples; corrected | `8d9c2e695f24fbb7` |
| `theory_published/monte_carlo.py` | Seeded observations; unchanged | `f8ec77c57ef3b0f9` |
| `theory_published/run_phase6.py` | Entry point; unchanged | `d430a9b89311d15a` |
| `tests/published/test_theory_gate.py` | Gate tests; unchanged | `13deaa3a19f2910e` |
| `tests/published/test_phase6_theory.py` | Regression tests; 11 added | `6592be17550d4242` |
| `reports/published/phase6_evidence/r6b/PHASE6_INDEPENDENT_REVIEW.md` | Copy of the R6 review | `f8dc14e5494433ed` |
| `reports/published/phase6_evidence/r6b/independent_reproduction.txt` | Output of the stand-alone reproducer | `060ca3986aad9aee` |
| `reports/published/phase6_evidence/r6b/deterministic_claims_r6b.txt` | Deterministic log after R6b | `44d2d6fff71071d8` |
| `reports/published/phase6_evidence/r6b/deterministic_log_diff.txt` | Diff against the original log; additions only | `0d14d2c319f36239` |
| `reports/published/phase6_evidence/r6b/monte_carlo_rerun.txt` | Byte comparison of the Monte Carlo rerun | `3309e388638b5492` |
| `reports/published/phase6_evidence/r6b/pytest_full_r6b.txt` | Full suite after R6b | `f6f540b34521d165` |
| `reports/published/phase6_evidence/r6b/pytest_phase6_verbose_r6b.txt` | Phase 6 and gate tests by name | `24035dda77de9e15` |
| `reports/published/phase6_evidence/r6b/code_test.diff` | Targeted code and test diff | `9cbf6ea040a1bb3d` |
| `reports/published/phase6_evidence/r6b/reports_matrix.diff` | Report and matrix diff | `cc7f942990f5b9b4` |
| `reports/published/phase6_evidence/r6b/frozen_state.txt` | Frozen paths, approvals, both gates | `ea5e46dddcbcf115` |
| `reports/published/phase6_evidence/r6b/pre_correction/PHASE6_THEORY.md` | Pre-correction snapshot | `8ce2e75312682ee1` |
| `reports/published/phase6_evidence/r6b/pre_correction/PHASE6_SUMMARY.md` | Pre-correction snapshot | `5c3e6e041720287b` |
| `reports/published/phase6_evidence/r6b/pre_correction/PHASE6_EVIDENCE_INDEX.md` | Pre-correction snapshot | `f0d3ef786067b9a7` |
| `reports/published/phase6_evidence/r6b/pre_correction/THEOREM_VERDICT_MATRIX.csv` | Pre-correction snapshot | `e6b33b76a735fee1` |
| `reports/published/phase6_evidence/r6b/pre_correction/phase6_write_matrix.py` | Pre-correction snapshot | `e43ef379a79191e5` |
| `reports/published/phase6_evidence/r6b/pre_correction/model.py` | Pre-correction snapshot | `f580b82e263677c8` |
| `reports/published/phase6_evidence/r6b/pre_correction/claims.py` | Pre-correction snapshot | `483fc5363d70981b` |
| `reports/published/phase6_evidence/r6b/pre_correction/test_phase6_theory.py` | Pre-correction snapshot | `e33b49a043d1ed3a` |
| `reports/published/phase6_evidence/r6b/pre_correction/DECISIONS.md` | Pre-correction snapshot | `42daed3c47aeaba2` |
| `reports/published/phase6_evidence/logs/deterministic_claims.txt` | Original printed values; preserved | `46def9fe3d058fc9` |
| `reports/published/phase6_evidence/logs/monte_carlo.txt` | Monte Carlo log, seed 20261106; preserved | `3dcc7bbb87346865` |
| `reports/published/phase6_evidence/logs/determinism_rerun.txt` | Original rerun comparison; preserved | `8e3f97a174cf66e6` |
| `reports/published/phase6_evidence/logs/pytest_final.txt` | Full suite at first hand-over; preserved | `e34c3e5ed85a393a` |
| `reports/published/phase6_evidence/logs/pytest_phase6_verbose.txt` | Tests by name at first hand-over; preserved | `c084f0355d283d4d` |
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
| Prop. C2 exact-equality boundary (R6b-1, this project's statement) | `corrected_boundary`, `exact_crossing_family`, `corrected_grid` | `test_corrected_bound_exact_equality_needs_one_more_round`, `test_exact_crossing_family_breaks_the_ceiling_only`, `test_exact_equality_boundary_replays_through_frozen_core` |
| Conditional Theorem 1 (R6b-2, this project's statement) | `conditional_theorem1` | `test_conditional_theorem1_quantifiers` |
| Theorem 2 | `theorem2`, `eq16_grid`, `capture_example`, `corrected_grid` | `test_theorem2_counterexamples`, `test_eq16_never_exceeds_true_ttd_under_constant_alpha`, `test_attackers_only_set_keeps_attackers_unflagged_with_honest_majority` |
| New attack vector | `freeze_attack` | `test_volatility_freeze_blocks_detection_that_static_makes` |
| Theorem 3 | `theorem3` | `test_theorem3_counterexamples` |
| Theorem 4 | `theorem4`, `recovery_grid` | `test_theorem4_fails_when_alpha_is_below_base`, `test_theorem4_domain_boundaries` |
| Proposition 1 boundary, greedy shortfall | `proposition1`, `greedy_guarantees` | `test_proposition1_exhaustive_and_boundary`, `test_smallest_greedy_shortfall_example` |
| Frozen-core replay of four counterexamples | – | `test_counterexamples_replay_through_frozen_core` |

## Known gaps

- All evidence is project-generated. Reviewer checks were limited to the spot checks above; the reviewer's own check script isn't in this repository, so it wasn't rerun here.
- The corrected Prop. C2 and conditional Theorem 1 await final independent approval. Prop. C1 and C3 have been re-examined for the same fault only by me.
- The R6b reproducer doesn't import project code, but I wrote it alongside the corrections, so it isn't independent in the reviewer's sense.
- Monte Carlo results are observations under frozen assumptions, not proofs.
- Exhaustive checks stop at N = 7 or 8; grids are finite.
- The Fig. 4 reading at 4× is visual.
- The cited (Δ + 2)/3 source was not audited.
- Table 2 gas is not verifiable until Phase 7, which is deferred.
- The legacy `theory/` scripts stay in the repository, unused here and unchanged.
