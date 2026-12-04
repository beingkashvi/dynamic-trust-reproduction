# Phase 1 — Published-compliant numerical engine and deterministic tests

**Status:** complete in execution; **review packet ready** (review R0 asked for one before Phase 2). No E1–E6 experiment has been run. The only journal-setting simulation run is the pre-attack diagnostic in Sec. 9 (rounds 0–99, no malicious reports), which the review asked for.

## Published-paper reference

- `dynamic_trust_final_paper.pdf`, SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`, Cluster Computing (2026) 29:725, DOI 10.1007/s10586-026-06529-4.
- Addressed: Def. 1–3, Eqs. 1, 2, 5, 9, 10, 11, 12, 13; Algorithm 1 lines 1–11; Sec. 4.3 (greedy MIS, tie-break, Caro–Wei); Table 3; Sec. 7.1 (report model).
- Theorems and experiments are untouched (Phases 3–6).

## 1. Preconditions from review R0

| R0 condition | Done | Where |
|---|---|---|
| (a) Register and YAML updated for C1–C8 | Rewritten as frozen v1 with every R0 decision; cross-cutting rules C1–C8; experiment design grid v1; parity check 33/33, 0 mismatches | `ASSUMPTION_REGISTER.md`, `assumptions.yaml`, `PRE_REGISTERED_EXPERIMENTS.yaml`, `logs/phase1_register_parity.txt` |
| (b) Frozen choices with revision/hash and timestamp | Freeze F1, 2026-11-04T19:05:42Z, base commit `080b5c6`, SHA-256 of every frozen file | `FREEZE_LOG.md` |
| (c) Legacy work committed and preserved | Commit `080b5c68d643cd7b7a02bd542fff91b628c05bc5` on `legacy-prejournal-snapshot`, verified file by file against the Phase 0 tarball | Sec. 2 |
| (d) No journal outcome consulted | Stated in the register, the YAML and `FREEZE_LOG.md`; no E1–E6 run exists | – |

## 2. Legacy artifacts (the user's instructions, items 1–5)

| Instruction | What was done | Evidence |
|---|---|---|
| 1. Legacy artifacts immutable | No legacy report, result, log or frozen record was modified. The 19 LEGACY banners added under J0-2 were removed again (J1-2); every file is byte-identical to the Phase 0 snapshot. | `reports/legacy/LEGACY_MANIFEST.json` (783 files); `tests/published/test_journal_legacy_immutable.py` passes after the full suite has run |
| 2. Verifiable git snapshot before moving files or changing code | Before committing: tarball hash re-verified; all 885 tarball files compared with the worktree (0 differences); secret scan clean; contents listed (610 entries, ~36 MB, largest file 1.9 MB). Then committed on new branch `legacy-prejournal-snapshot` as `080b5c6`; new branch `published-reproduction` created from it; `main` untouched at `ff20166`. Journal files were kept out of that commit. | `DECISIONS.md` J1-1; `logs/phase1_git_state_before_code.txt` |
| 3. Organize under `reports/legacy/` where safe | Reference scan: every legacy report is referenced by other (immutable) legacy reports, several by code or data (`audit/coverage_table.py` writes `PAPER_COVERAGE.md` at the root; `results/audit/AUDIT_MANIFEST.json`, `audit/paper_coverage.csv`), and 8 contain relative links to `results/` figures. **No file could move without breaking a reference, so none was moved.** `reports/legacy/README.md` indexes them in place. | `logs/phase1_legacy_reference_scan.txt` ("files that could move without breaking any reference: []"); `DECISIONS.md` J1-3 |
| 4. New reports under `reports/published/` | All journal reports are there; `reports/published/README.md` explains the legacy status | – |
| 5. Separate filenames and output directories | Journal code uses new modules (`dtd/journal_*.py`), tests are under `tests/published/`, outputs go to `results/published/`, which the legacy manifest excludes | – |

## 2a. Reused, modified, reorganized (instruction 8)

| Category | Files | Notes |
|---|---|---|
| **Reused unchanged** (called by the journal engine) | `dtd/core.py`: `compute_volatility` (Eq. 10), `compute_alpha` (Eq. 11), `update_aewma_weights` (Eq. 9), `update_static_sums` (Eq. 2), `build_conflict_matrix` (Def. 2, w ≥ θ), `trust_averages` / `average_weights_literal` (Eq. 1), `compute_penalty` (Eq. 13), `consensus_value` (Alg. 1 line 11). `dtd/mis.py`: `exact_mis_search` (audit only). | These were checked against the journal in Phase 0 (matrix rows M-04, M-05, M-14, M-18, M-19, M-23–M-31) and are now also checked by the independent reference and the hand-derived golden traces |
| **Reused as tests** | All 148 legacy tests (regression); the legacy greedy-vs-exact counterexample graph | Unchanged |
| **Modified** (additive only) | `dtd/mis.py` (+23 lines: new `greedy_mis_ordered`; existing functions untouched); `Makefile` (+`test-published` target); `.gitignore` (+ journal PDF, J1-7) | `git diff --stat`: 3 files, 28 insertions, 1 deletion (the `.PHONY` line) |
| **New** | `dtd/journal_config.py`, `dtd/journal_reports.py`, `dtd/journal_calibration.py`, `dtd/journal_engine.py`; `tests/published/` (reference implementation, 6 test files, 6 golden traces); `reports/published/scripts/phase1_*.py`, `legacy_reference_scan.py`, `make_legacy_manifest.py`, `check_register_parity.py` | 1,705 lines of journal code and tests |
| **Deliberately not reused** | `dtd/simulation.run_engine` and `generate_reports`; `dtd/calibration.calibrate`; `dtd/config.py` profiles | The legacy engine has one shared K, carry-forward of missing reports, no θ policies and no greedy-order log. The legacy generator adds noise to attack reports from one RNG stream. Legacy calibration uses a shared K and a mean σ_calm. All three are pinned by the frozen tests and used by the IoT and benchmark code, so they stay as they are. |
| **Reorganized historical files** | None moved (J1-3) | Index in `reports/legacy/README.md` |
| **Legacy regression** | **148 of 148 legacy tests pass** (same count as Phase 0); legacy artifact hashes unchanged (783 files) | `logs/phase1_pytest_full.txt` |

## 3. Published equation → code mapping

| Journal item | Label | Code | Tests |
|---|---|---|---|
| Table 3 constants | PUBLISHED | `journal_config.PUBLISHED` (each with its source) | `test_published_table3_defaults` |
| Profiles: β raw/normalized × γ variance/SD | ASSUMPTION A-01, A-03 | `journal_config.PROFILES` | `test_four_profiles_cross_beta_and_gamma` |
| Eq. 10 σ_t, population SD about the mean (Alg. 1 lines 1–2) | PUBLISHED | `core.compute_volatility` (called for all N reports each round) | `test_population_volatility_uses_mean_and_denominator_n`, reference |
| Eq. 11 α_t = α_base/(1 + βσ_t) | PUBLISHED | `journal_engine.effective_beta` + `core.compute_alpha` | `test_alpha_raw_vs_normalized_without_mixing`, `test_alpha_decreases_…` |
| Eq. 12 β = β*/σ_normal, σ_normal = median of per-round SDs | PUBLISHED formula; window ASSUMPTION A-02 | `journal_calibration.calibrate` (independent run), `journal_engine.sigma_normal_for_round` (trial-prefix alternative) | `test_normalized_alpha_is_halved_at_baseline_volatility`, `test_calibration_median_recomputed_independently`, `test_trial_prefix_calibration_is_causal_and_frozen_after_window`, `test_calibration_ignores_trial_attack_and_volatility_settings` |
| Eq. 9 AEWMA (Alg. 1 lines 4–7) | PUBLISHED | `core.update_aewma_weights` | `test_constant_alpha_ewma_closed_form`, golden A and B |
| Eq. 2 cumulative static | PUBLISHED | `core.update_static_sums`, `method = static`, K = 31.5 | `test_static_is_cumulative_and_time_average_is_a_separate_diagnostic`, golden S |
| Time-averaged static | DIAGNOSTIC (A-17) | `method = static_time_averaged`, K = 1.19 | same test, golden S_static_time_averaged |
| Def. 2 conflict edge iff w ≥ θ; θ = 3·μ_d shared | PUBLISHED rule; θ ASSUMPTION A-04 | `core.build_conflict_matrix`, `journal_config.theta_for` (shared, k_scaled, horizon_scaled) | `test_conflict_boundary_is_inclusive`, `test_theta_policies` |
| Alg. 1 line 8, Sec. 4.3 greedy minimum degree, ties by index | PUBLISHED; tie direction A-05 | `mis.greedy_mis_ordered` (one vertex at a time, order logged) | `test_greedy_min_degree_tie_break_by_lowest_index`, `test_selection_order_is_logged_separately_from_the_set`, `test_ordered_greedy_matches_legacy_greedy_sets` |
| Caro–Wei bound | PUBLISHED (cited) | – | `test_caro_wei_bound_holds_for_every_greedy_output` |
| Exact maximum MIS | audit only | `run_journal(..., {"audit_exact": True})` logs the exact size without changing the selection | `test_exact_audit_does_not_change_the_greedy_selection`, `test_greedy_is_not_exact_in_general` |
| Eq. 1 literal average, w_ii = 0, denominator \|C_t\| (Alg. 1 line 9) | PUBLISHED; self-term A-06 | `core.trust_averages(…, "literal")` | `test_trust_consensus_average_is_literal`, golden traces |
| Alg. 1 line 10, strict S < τ; Eq. 13 penalty on current stake, repeated | PUBLISHED; λ = 1/K A-15 | `journal_engine.apply_slashing` | `test_slashing_boundary_…`, `test_engine_does_not_slash_at_exactly_tau`, `test_repeat_and_once_slashing` |
| Alg. 1 line 11, median of C_t | PUBLISHED | `core.consensus_value` | `test_even_and_odd_consensus_median` |
| Alg. 1 order (MIS before trust) | A-07 | `run_journal` loop | golden traces |
| Empty C_t → error | A-06 | `journal_engine.require_consensus` | `test_empty_consensus_set_is_an_error` |
| Reports: honest y + σ_noise·z, attack y + δ exactly from round 100, γ on honest only | PUBLISHED model; A-09, A-10, A-32 | `journal_reports.generate_reports` | `test_attack_reports_are_exact_…`, `test_first_malicious_round_101_sensitivity`, `test_volatility_applies_to_honest_reports_only` |
| Eq. 5 vs Sec. 7.1 γ | A-03 | `journal_reports.gamma_multiplier` | `test_gamma_variance_vs_std_use_the_same_draws`, `test_gamma_empirical_variance_within_sampling_error` |
| Attacker states active / dormant / none | A-13 | `attacker_state` | `test_attacker_states_and_denominators` (17 / 17 / 20 honest) |
| Identities highest / random / lowest | A-28 | `identity_policy`, `identity` stream | `test_identity_policies` |
| Named RNG streams, matched inputs | A-16 | `journal_reports.stream_generators` | `test_identical_inputs_across_profiles_and_methods`, `test_reproducibility_of_reports_and_engine` |
| Synthetic truth surrogate | A-11 | `truth` stream | `test_translation_invariance_of_the_common_truth` |
| Config validation | A-21 | `journal_config.validate` | 15 invalid configurations rejected; unknown keys, profiles, methods and missing calibration rejected |
| Edge count N(N − 1)/2 | DERIVED | `journal_config.edge_count` | `test_complexity_edges` (190, 4,950) |

**Logged per round** (C2, C6): σ_t, σ_normal, raw effective β, β* (= β·σ_normal), α_t, θ_t, conflict edges and density, \|C_t\|, members, greedy order, averages, trust, flags, penalty, stake, consensus; optionally the full weight matrix and the exact-MIS audit.

## 4. Configuration and calibration (frozen v1)

Calibration (A-02, A-04): independent calm run, seed 900000, 30 rounds, median of per-round population SD. These are calibration constants, not outcomes. `JOURNAL_CONFIG_MANIFEST.json` holds the full record.

| N | Attackers (half up) | Edges | σ_normal | μ_d | θ = 3μ_d |
|---|---:|---:|---:|---:|---:|
| 10 | 2 | 45 | 0.047339 | 0.057032 | 0.171096 |
| 20 | 3 | 190 | 0.050277 | 0.058086 | 0.174257 |
| 50 | 8 | 1,225 | 0.051867 | 0.058953 | 0.176859 |
| 100 | 15 | 4,950 | 0.050532 | 0.058225 | 0.174675 |

Config hashes (N = 20, calibrated):

| Profile | Hash |
|---|---|
| `journal_raw_beta__variance_gamma` | `31a65078d5669cfc` |
| `journal_raw_beta__std_gamma` | `ea5555cc82bf2b46` |
| `journal_normalized_beta__variance_gamma` | `c7339ba341786d0a` |
| `journal_normalized_beta__std_gamma` | `bc62ff467a1dcbb4` |

## 5. Hand-calculated rounds (golden traces)

Six golden traces were derived by hand, two per β mode plus two for the static forms:

- **Values:** closed-form expressions in `scripts/phase1_golden_hand_calc.py`. Each greedy order and consensus set was worked out by reasoning and written in, not computed by an algorithm.
- **Storage:** `tests/published/golden/*.json`.
- **Agreement:** both the engine and the independent reference reproduce every value to 1e-12.

Shared settings: α_base 0.8, τ 0.4, θ 0.25 (shared), K_aewma 0.5, K_static 2.0, λ = 1/K, stake 1, literal Eq. 1, greedy.

**Trace B, raw β: full hand calculation.** N = 4, both rounds x = [0.0, 0.1, 1.0, 1.1].

| Step | Value |
|---|---|
| Mean, Eq. 10 | 0.55; squared deviations 0.3025, 0.2025, 0.2025, 0.3025; σ = √(1.01/4) = √0.2525 = 0.50249378 |
| Eq. 11, β = 1 | α = 0.8 / 1.50249378 = 0.53244813 |
| Eq. 9 from w = 0 | w = α·d: (0,1) 0.05324481, (0,2) 0.53244813, (0,3) 0.58569294, (1,2) 0.47920331, (1,3) 0.53244813, (2,3) 0.05324481 |
| Def. 2, θ = 0.25 | edges (0,2), (0,3), (1,2), (1,3) → complete bipartite K(2,2); 4 edges |
| Greedy | all degrees 2 → take 0 (lowest index); drop 0 and neighbours 2, 3; node 1 isolated → take 1. **Order [0, 1]**, C = {0, 1} |
| Eq. 1, \|C\| = 2 | w̄_0 = (0 + 0.05324481)/2 = 0.02662241 (same for node 1); w̄_2 = (0.53244813 + 0.47920331)/2 = 0.95α = 0.50582572; w̄_3 = (0.58569294 + 0.53244813)/2 = 1.05α = 0.55907053 |
| Trust, K = 0.5 | S = exp(−2w̄): 0.94814787, 0.94814787, **0.36361799**, **0.32688689** |
| Alg. 1 line 10 | nodes 2 and 3 have S < 0.4 → flagged |
| Eq. 13, λ = 2 | penalty = 1 − exp(−2w̄) = 1 − S: node 2 0.63638201, node 3 0.67311311; stake 0.36361799 and 0.32688689 |
| Line 11 | ŷ = median(0.0, 0.1) = 0.05 (even-size median) |
| Round 1 | same σ and α; w = (1 − α)αd + αd = α(2 − α)d = 0.78139525·d; same K(2,2), order [0, 1]; w̄_2 = 0.74232548, w̄_3 = 0.82046501; S = 0.22658141, 0.19379972, flagged again; **repeated slashing** on the current stake: stake 0.36361799 × 0.22658141 = 0.08238908, 0.32688689 × 0.19379972 = 0.06335059 |

All values above are rounded to 8 decimals from exact expressions (`logs/phase1_golden_hand_calc.txt`).

**Trace B, normalized β (σ_normal = 0.25, so β = 4): the order differs from the sorted set.**

- α = 0.8 / (1 + 4 × 0.50249378) = 0.26578293.
- The (1,2) weight is 0.9α = 0.23920463 < 0.25, so that edge is absent. Edges: (0,2), (0,3), (1,3); degrees 2, 1, 1, 2.
- Greedy takes 1 (lowest of the degree-1 nodes 1 and 2) and drops 1 and 3. Then 0 and 2 (one edge) remain; it takes 0. **Order [1, 0]**, C = {0, 1}.
- No flags in round 0 (S = 0.6035, 0.5723).
- Round 1: all cross weights pass θ, order [0, 1]. Node 3 is flagged (S = 0.37986); node 2 is not (S = 0.41655).

**The other traces:**

- **A, raw:** an outlier is flagged in round 0 (S = exp(−8/7) = 0.31891), then recovers when σ = 0 sets α = 0.8. The stake loss persists: it stays at 0.31891, an example of C5.
- **A, normalized:** α_0 = 0.8/3, so no flag.
- **S_static:** cumulative weight 1, S = exp(−0.5).
- **S_static_time_averaged:** weights 1 then ½ with K = 0.5, so S = exp(−2) then exp(−1); stake exp(−3).

Each JSON file stores the derivation text.

## 6. Greedy vs exact counterexample and order logging

- **Counterexample (9 nodes):** reports [−0.9689, −0.0156, 0.2113, −0.4419, 1.4617, 2.4561, −0.4636, 0.0993, −0.9095] with θ = 0.532745. Greedy minimum degree returns **{1, 2, 7}**, size 3; the exact maximum independent set is **{0, 3, 6, 8}**, size 4.
  - Test: `test_greedy_is_not_exact_in_general`.
  - The engine always uses greedy; the exact solver only logs sizes in audit mode.
- **Tie-break follows labels:**
  - A triangle {0, 1, 2} with tail 2–3 gives order [3, 0].
  - Relabelling i → 3 − i gives order [0, 2], not the image [0, 3], because the last tie goes to the lowest label.

  This is why attacker identities (A-28) matter.

## 7. Verification

**Commands** (working directory `/Users/kashvi/Desktop/dtd`, branch `published-reproduction`):

```bash
.venv/bin/python -m pytest -q -rA -p no:cacheprovider          # full suite: legacy + journal
make test-published                                             # journal tests only
.venv/bin/python reports/published/scripts/phase1_golden_hand_calc.py
.venv/bin/python reports/published/scripts/phase1_mutation_check.py
.venv/bin/python reports/published/scripts/phase1_write_config_manifest.py
.venv/bin/python reports/published/scripts/phase1_static_graph_diagnostic.py
.venv/bin/python reports/published/scripts/make_legacy_manifest.py      # only to regenerate; the test checks the stored manifest
python reports/published/scripts/check_register_parity.py              # needs PyYAML (not a project dependency)
```

**Environment:** Python 3.13.5, NumPy 2.5.4, Matplotlib 3.11.2, pytest 9.2.0, Apple M2, macOS 26.5.2.

**Results:**

| Check | Result | Log |
|---|---|---|
| Full suite (legacy + journal) | **272 passed** in 68.04 s, 0 failed, 0 skipped, exit 0 | `logs/phase1_pytest_full.txt` |
| Legacy regression | **148 / 148 pass** (Phase 0: 148 / 148) | same |
| Journal tests | **124 pass**: config 27, reports 16, MIS 7, engine 18, reference agreement 54, legacy immutability 2 | same |
| Independent reference vs engine | Pure-Python reference with its own greedy and no `dtd` imports. Agrees on every per-round value across 4 profiles × 3 methods × 2 seeds, θ diagnostics × 4 profiles, and 10 declared alternatives (trial-prefix σ_normal, self-excluded average, noisy attacks, random/low IDs, slash once, λ = 1, θ × 10, N = 7, first malicious round 101). | `test_journal_reference_agreement.py` |
| Golden traces | Engine and reference both reproduce all 6 hand-derived traces to 1e-12 | same |
| Mutation check | **First run caught 8 of 9.** The missed mutation, slashing at S ≤ τ, exposed a test gap: the strict boundary was checked only on the slashing function, never in an engine run. I added an engine-level boundary test (τ set to an observed trust value, then to the next float above it); no engine code changed. **Second run caught 9 of 9.** | `logs/phase1_mutation_check_first_run.txt`, `logs/phase1_mutation_check.txt` |
| Register / YAML parity | 33 / 33 / 33, 0 mismatches | `logs/phase1_register_parity.txt` |
| Legacy immutability | 783 files unchanged, checked after the legacy suite ran | `test_journal_legacy_immutable.py` |
| Timing (calm reports, no outcome) | 140 rounds: N = 20 AEWMA 0.025 s, static 0.009 s; N = 100 AEWMA 0.15 s, static 0.017 s | `logs/phase1_timing.txt` |

**Code diff:** `logs/phase1_code_diff.patch` (1,834 lines, SHA-256 `5c552a60…1e41`). It holds the tracked changes to `dtd/mis.py`, `Makefile` and `.gitignore`, and every new code and test file in full.

## 8. Golden-trace and config files for the review packet

| File | SHA-256 (first 16) |
|---|---|
| `tests/published/golden/golden_A_raw.json` | `26b283079f58b330` |
| `tests/published/golden/golden_A_normalized.json` | `a22aeb746ce917ba` |
| `tests/published/golden/golden_B_raw.json` | `a409768399b226af` |
| `tests/published/golden/golden_B_normalized.json` | `4214b5b64f9ecd48` |
| `tests/published/golden/golden_S_static.json` | `acbdf9929527cf9a` |
| `tests/published/golden/golden_S_static_time_averaged.json` | `84798adfd23716df` |
| `reports/published/JOURNAL_CONFIG_MANIFEST.json` | see `FREEZE_LOG.md` once frozen for Phase 2 |

## 9. Diagnostic: cumulative static graph density, MIS membership, pre-attack flags (C2)

**Scope:**

- E1 design with N = 20, attackers at IDs 17–19.
- Truncated at **T = 100**, so no malicious report exists: the generator asserts zero malicious entries.
- Seeds 0–4.
- No detection or FPR outcome is computed.
- No comparison with paper values is made in this phase.

Outputs: `results/published/phase1_diagnostics/` (summary CSV, per-round trace for seed 0, figure `pre_attack_graph_density.png`).

| Case (run label) | First round with density ≥ 0.99, seeds 0–4 | \|C_t\| at round 5 | \|C_t\| at round 99 | Rounds with a designated attacker in C_t | Honest / attackers ever flagged, rounds 0–99 | Honest trust at round 99, min–mean |
|---|---|---|---|---|---|---|
| Static, shared θ (assumption A-04) | 6, 8, 6, 7, 6 | 2–3 | **1 (node 0, every seed)** | 3–7 | 0 / 0 | 0.805–0.814 / 0.832–0.841 |
| Static, K-scaled θ (DIAGNOSTIC) | 91, 92, 94, 98, 94 | 20 | **1 (node 0, every seed)** | 72–85 | 0 / 0 | same as shared |
| Static, elapsed-rounds-scaled θ (DIAGNOSTIC) | never | 20 | 20 | 100 | 0 / 0 | 0.823–0.832 / 0.835–0.842 |
| AEWMA, raw β, shared θ | never | 19–20 | 18–20 | 100 | 0 / 0 | 0.898–0.949 / 0.948–0.966 |
| AEWMA, normalized β, shared θ | never | 20 | 20 | 100 | 0 / 0 | 0.914–0.946 / 0.947–0.960 |

What this shows (descriptive, pre-attack only):

- **Shared θ:** the static conflict graph is complete by round 6–8, and from about round 8 on the static consensus set is the single node 0. The degeneracy predicted in A-04 is real and starts long before the attack.
- **K-scaled θ:** it only delays the collapse, to round 91–98; at round 99 it too is node 0 only.
- **Elapsed-rounds-scaled θ:** it keeps the full set.
- **Consequences:**
  - Under the shared-θ primary assumption, every static trust value from about round 8 on is measured against node 0 alone.
  - The static consensus report is node 0's own report.
  - Phase 3 must report static results with this caveat attached, as C2 requires.
- **No flags:** no node was flagged in any case before the attack.

## 10. Comparison with the journal

None. No E1–E6 outcome has been run, and the diagnostic above is not compared with any published value. The DERIVED expectations of Phase 0 stay untested until Phase 3.

## 11. Unresolved items and notes for review

| Item | Note | Priority |
|---|---|---|
| A-29 scenario | One scenario for the 4,200-round claim: E1 design, AEWMA, **raw β**, seeds 0–29. The raw reading was picked from Sec. 7.2's α description; this does not change A-01. Please confirm or choose another single scenario. | Medium |
| A-04 degeneracy | Shown in Sec. 9, before any attack. The shared-θ result stays primary by the frozen register; the diagnostics will be reported beside it. | High (for Phase 3 interpretation) |
| Mutation-check gap | Fixed by a new test, not by changing code (Sec. 7) | Closed |
| Self-excluded sensitivity | When i is the only member of C_t, the legacy D5 rule averages over all other nodes; the reference mirrors it. This only affects the sensitivity, not the primary literal average. | Low |
| Missing-report handling | Not supported in the journal engine (A-06); the legacy IoT carry-forward is a separate EXTENSION | Low |

## 12. Scientific integrity checks

| Check | Answer |
|---|---|
| Were paper values used for fitting? | **No.** No E1–E6 run exists; the published K, σ_noise and δ are used as constants. |
| Did any code or metric definition change after inspecting outcomes? | **No.** The only post-test change was a stronger *test* (mutation check). The diagnostic in Sec. 9 led to no change. |
| Were failures retained? | Yes: the first mutation-check result is kept in its own log. |
| Were legacy artifacts modified? | No; enforced by the hash manifest test. |
| Was the earlier preprint or the authors' code consulted? | No. |

## 13. Requested review

**Phase 1 is complete.** Please share these with your independent reviewer before I start Phase 2:

- `reports/published/PHASE1_ENGINE.md`
- `logs/phase1_code_diff.patch`
- `ASSUMPTION_REGISTER.md`, `assumptions.yaml`, `PRE_REGISTERED_EXPERIMENTS.yaml`
- `PUBLISHED_PAPER_MANIFEST.json`, `JOURNAL_CONFIG_MANIFEST.json`, `FREEZE_LOG.md`
- `logs/phase1_pytest_full.txt`
- the golden traces in `tests/published/golden/`
- the diagnostic in `results/published/phase1_diagnostics/`

In particular, please review:

1. **Independence of the reference and golden traces.** Are the hand-derived golden traces and the pure-Python reference independent enough of the engine? The engine reuses `dtd/core.py` for the formulas.
2. **A-29 scenario.** Is the choice (AEWMA, raw β, from Sec. 7.2) acceptable as the single scenario for the 4,200-round greedy claim?
3. **Static degeneracy reporting.** How should the pre-attack collapse under shared θ (and K-scaled θ) be carried into the Phase 3 headline tables? It stays primary per the frozen register, with the diagnostics beside it.

**What Phase 2 depends on:**

- the reviewer's acceptance of the engine;
- the protocol details still open in `PRE_REGISTERED_EXPERIMENTS.yaml`: seeds per cell, metric contracts, aggregation, storage;
- a run budget: the full declared grid in `PRE_REGISTERED_EXPERIMENTS.yaml` sums to roughly 110,000 short runs (E2 alone is about 64,000 with its diagnostics), about 45–60 minutes on this machine at the measured speeds.
