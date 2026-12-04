# Report generator checks (Phase 2)

**Generator:** `dtd/journal_reports.py` (SHA-256 `0225a294…227b`). Provenance of every input: `DATA_PROVENANCE.json`.

**Scope:** every check below runs on generated **inputs**, or on engine-vs-reference equality. None reports an E1–E6 outcome.

## Model under test

The generator implements the published report model (Sec. 3.2.1, Sec. 7.1, Table 3) with the frozen assumptions:

- **Honest reports:** x_i,t = y_t + σ_noise·factor_t·z_i,t, with σ_noise = 0.052.
- **Malicious reports:** x_a,t = y_t + δ **exactly** (δ = 3.0) from the first malicious round, round 100 (A-09, A-10).
- **Volatility:** applies to honest reports only (A-32). factor_t = γ under the std reading, √γ under the variance reading (A-03).
- **Truth:** a synthetic surrogate (A-11).
- **Randomness:** four named random streams per seed (A-16).

## Checks

| # | Property | How it is checked | Test(s) | Result |
|---|---|---|---|---|
| 1 | Attack reports are exactly y_t + δ from round 100 and honest before | Equality against truth + 3.0 at rounds 100, 101, 139; inequality at 0, 50, 99; 120 malicious entries (3 × 40) | `test_attack_reports_are_exact_from_the_first_malicious_round` | pass |
| 2 | First malicious round 101 (declared sensitivity) | Round 100 not malicious, round 101 malicious, 117 entries | `test_first_malicious_round_101_sensitivity` | pass |
| 3 | Noisy-attack sensitivity adds σ_noise noise only when declared | Residual SD > 0.03, mean ≈ 0 | `test_attack_noise_sensitivity_adds_noise_to_malicious_reports` | pass |
| 4 | γ readings use identical draws | Deviations in [100, 139] equal √5 × or 5 × the γ = 1 deviations (relative 1e-10); rounds 0–99 identical | `test_gamma_variance_vs_std_use_the_same_draws` | pass |
| 5 | Empirical variance ratio within sampling error | 5 seeds × 40 rounds × 20 nodes = 4,000 draws; variance ratio 5 (variance reading) and 25 (std reading) within ±10% (about 4.5 standard errors) | `test_gamma_empirical_variance_within_sampling_error` | pass |
| 6 | Volatility affects honest reports only | Malicious reports equal y_t + δ under both readings during the event | `test_volatility_applies_to_honest_reports_only` | pass |
| 7 | Schedules are validated; both endpoints included | 13 invalid schedules rejected (start > end, out of range, γ ≤ 0, NaN, ∞, string, bool, float index, missing or unknown key, non-dict); [100, 139] gives exactly 40 scaled rounds; [75, 85] gives 11; a single round is handled | `test_invalid_volatility_schedules_are_rejected`, `test_schedule_endpoints_are_both_included`, `test_every_registered_schedule_hits_exactly_its_rounds` | pass |
| 8 | Attacker states and denominators | active: 3 designated, 120 malicious entries, 17 honest counted; dormant: 3 designated, 0 malicious, 17 counted; none: 0 designated, 20 counted | `test_attacker_states_and_denominators[active/dormant/none]`, `test_dormant_and_none_states_and_static_alpha_label` | pass |
| 9 | Identity policies | highest = [17, 18, 19], lowest = [0, 1, 2], random is reproducible, sorted, in range, and varies across seeds | `test_identity_policies` | pass |
| 10 | Streams are independent | Changing the identity policy leaves the truth and every unaffected honest node's reports bit-identical | `test_identity_stream_does_not_disturb_honest_noise_or_truth` | pass |
| 11 | Matched inputs across methods and profiles | Report hash equal across the four profiles (no schedule); the engine never mutates its input | `test_identical_inputs_across_profiles_and_methods` | pass |
| 12 | Reproducibility | Same seed → same hash; a different seed → a different hash; engine logs identical on rerun | `test_reproducibility_of_reports_and_engine` | pass |
| 13 | Frozen report snapshots | SHA-256 of 7 seed-0 report matrices pinned (E1, E2 primary under both readings, E2 none 0–139, E3 crash, E5 N = 100, E6 \|A\| = 7 low IDs) | `test_frozen_report_streams` | pass |
| 14 | No calibration leakage | Calibration identical under 8 changes of trial-level settings (attacker state, identity, attack noise, first malicious round, γ reading, β reading, δ); calibration seed 900000 lies outside every trial-seed range; calibration values pinned | `test_calibration_ignores_trial_attack_and_volatility_settings`, `test_frozen_calibration_values_at_n20`, `test_calibration_median_recomputed_independently` | pass |
| 15 | No future data | Perturbing reports from round 18 leaves every logged field of rounds 0–17 identical (σ, σ_normal, β, α, θ, edges, density, \|C_t\|, order, consensus, averages, trust, flags, penalty, stake, weights), for all three methods with trial-prefix calibration | `test_no_future_data_every_logged_field_is_causal` | pass |
| 16 | Trial-prefix σ_normal is causal and frozen after round 29 | Matches the median of σ_0..σ_min(t, 29); unchanged by later reports; constant from round 29 | `test_trial_prefix_calibration_is_causal_and_frozen_after_window` | pass |
| 17 | Malformed engine input is rejected | Wrong T, wrong N, 1-D or 3-D input, NaN, ±∞ | `test_reports_must_match_the_horizon_exactly`, `test_reports_must_be_two_dimensional_and_finite` | pass |

## The common ground truth cancels (A-11)

The report model is additive: x_i,t = y_t + e_i,t. So:

- **Pairwise differences:** |x_i,t − x_j,t| = |e_i,t − e_j,t| exactly in real arithmetic.
- **Cross-sectional SD:** σ_t is translation invariant.
- **Downstream quantities:** weights, conflict graphs, consensus sets, trust, flags, TtD and FPR therefore do not depend on y_t. Only the consensus value ŷ_t does: it is shifted by y_t.

In floating point, values around 2,000 carry an absolute rounding error of about 2 × 10⁻¹³ per difference. `test_translation_invariance_of_the_common_truth` adds 1,000 to every report and finds:

- trust equal to 1e-9;
- identical flags and greedy orders;
- the consensus shifted by exactly 1,000 (to 1e-9).

**The invariance does not hold if the noise scales with the price** (multiplicative noise) or if the shock model is not additive. The paper states additive N(0, σ_noise) noise, so the surrogate is adequate for trust-based metrics. A historical-data replication is still not claimed.

## Sample inputs

The seed-0 report matrices (with truth) for five designs are in `results/published/phase2_samples/`, with their hashes in `SAMPLES_MANIFEST.csv` and `DATA_PROVENANCE.json`:

- E1;
- the E2 primary cell under both γ readings;
- the E3 crash under both readings.

They are inputs only.
