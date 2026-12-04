# Phase 4 results: E3 recovery and E4 β sensitivity

**Paper:** Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, Cluster Computing (2026) 29:725. PDF SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.
**Status:** complete, stopped for independent review. Phase 5 (E5, E6) has not started and is not approved.
**Analysis version:** A1. Tables are generated from the hash-checked official outputs by `scripts/phase4_write_results.py`. Items from `phase4_evidence/derived/` are labelled DERIVED and are not official tables.

## 1. Summary

**The paper's E3 and E4 claims were not reproduced as a set under the frozen protocol.** Several individual claims hold under one reading or another, but no single profile delivers them together, and the most favourable recovery result comes with almost complete honest stake loss.

| Paper claim | Paper value | Variance × 50 (textual anchor) | SD × 50 (cross-reading) |
|---|---|---|---|
| AEWMA recovery, per run | 4.7 ± 0.8 [4.5, 4.9] | Raw β 3.14 ± 2.54; normalized β 6.49 ± 2.27 | Raw β 4.76 ± 2.95; normalized β 7.78 ± 2.42 |
| Static trust after the crash | About 0.22 ± 0.03, below τ | 0.72 at round 119, above τ | 0.34 at round 119, below τ |
| Honest flags in the crash, AEWMA | Not reported | Raw β 0.25%; normalized β 0% | Raw β **97.35%**; normalized β 0% |
| Honest stake lost by round 139, AEWMA | Not reported | Raw β 0.15%; normalized β 0% | Raw β **96.74%**; normalized β 0% |

| E4 claim (Fig. 6, Sec. 7.4) | What was found |
|---|---|
| β ≈ 1.0 is a safe zone across all γ with rapid detection | **Not under SD × γ:** FPR at 5× is 2% with TtD 1.01 (raw β), and 76% with TtD 12.8 (β*). Under variance × γ all FPR is 0%, so no zone is distinguished |
| β < 0.5 is under-damped with elevated FPR | **Opposite under raw β** (0% everywhere). Holds at 5× under β* (68–100%), but these are consensus-capture failures, not static-like behaviour, and static FPR is 0% |
| β > 1.5 suppresses false positives universally, with slower detection | **Holds only under β*:** 0% FPR with TtD 19–24. **Fails under raw β:** 38–68% at 5× SD, with TtD only 2.0 |

The main findings are:

1. **Trust recovery and stake recovery are different things.** Under SD × 50 with raw β, honest trust returns to its pre-crash level within about 4 rounds, but honest nodes have already lost 96.74% of their stake, which never returns. On average 19.3 of 20 nodes end with trust recovered and stake not restored.
2. **No single profile reproduces the paper's E3 story.** SD × 50 with raw β comes closest on recovery time, mean-trajectory recovery and the crash dip, but has a 97% flag rate. SD × 50 with normalized β has no flags but recovers in 7.78 rounds with a much shallower dip. The variance reading the paper's text states leaves static well above τ, contradicting the paper's "permanent degradation below τ".
3. **Raw β and β* behave as one effective-β axis in E4.** FPR at 5× SD rises from 0% to 100% and falls back to 0% across effective β. A rough calculation based on the 40-round event explains the direction of the fall, but not its exact position (Sec. 5.5, DERIVED).
4. **All E4 flags show the same pattern as E2.** In all 713 flagged runs, every honest-flag round has an attackers-only consensus set (project-generated audit, not independent verification).
5. **A post-hoc observation, not a selected setting:** raw β = 1.2 gives TtD 1.59 ± 0.28, near the paper's 1.7 ± 0.5, confirming the threshold calculated in Phase 3. At that β, FPR at 5× SD is 12%, not 0.06%. The paper states β = 1.0, and nothing is adopted from this.

These results describe this implementation under its frozen assumptions, with synthetic ground truth. They do not show the paper is wrong, because it leaves θ, the slashing rule and other details unstated.

No parameter, formula, seed, metric or registry entry changed after Phase 3 or Phase 4 results were seen. No diagnostic was promoted to a primary result.

## 2. Execution and integrity

| Item | Result |
|---|---|
| Phase 3 closing commit | `a367021f076df0a6845e0793583c63f63f9ef884` |
| Approval commit, and the commit of every record | `1d91c8f8dc8991e6a83b67ea5a3cbeeffdc94450` |
| Approved stage | `phase4` only. Phase 5 and Phase 3 cells are refused |
| Release check | READY, 11 of 11 checks, clean tree (`logs/release_check_phase4.txt`) |
| Registered runs | 500 cells, 27,500 records: E3 50 / 5,000; E4 450 / 22,500. Frozen JSON equals the live registry for these cells |
| Provenance check | 0 problems; every record has the frozen source hash, commit `1d91c8f` and `git_dirty_at_run: false` |
| Raw source hash | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839`, unchanged |
| Analysis hash | `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254`, unchanged |
| Seed replay | Every seed of every cell replayed and matched: 5,000 + 22,500 = 27,500 |
| Official summaries | E3 and E4 under `--analysis-version A1`, built on a clean tree (`generation_context.git.dirty` is `false`); `--verify` passed for each |
| Same-version rerun | Each reported `identical`; all 11 official files have unchanged hashes |
| Cross-phase check | Every E4 cell at β = 1.0 with a Phase 3 partner matches it, seed by seed (below) |
| Full test suite | 462 passed, 0 failed (`logs/pytest_final.txt`) |

| E4 cells with a Phase 3 partner (β = 1.0) | Seed records equal | Seed records different |
|---|---|---|
| 22 | 1100 | 0 |

**Departures to review:**

- **New run folder:** Phase 4 writes to `results/published/journal_R2_phase4`, so the read-only Phase 3 folder and its `timing.csv` are untouched. The run id is not part of the record key.
- **Replay beyond the default:** every seed was replayed, not just one per cell.
- **macOS `.DS_Store` files** appeared in the run folder after Finder opened it. The validator ignores them, they are not records, and the archive excludes them.
- **Plan items not run:** the plan mentions a smaller-attack-magnitude extension for E4 and an attackers-present stress test for E3. Neither is in the frozen registry, so neither was run. This report replaces the plan's `PHASE4_E3_E4.md`.
- **Further backups deferred by the user.** The Phase 4 archive is on this Mac only (Sec. 9).

## 3. E3: flash crash and recovery

**Design:** N = 20, no attackers, γ = 50 on honest reports at rounds 75–85 inclusive, T = 140, 100 runs, ε = 0.01. The paper's text says "variance spikes by 50×", so the variance reading is the textual anchor. The SD reading is a cross-reading.

**Recovery definitions (A-26):**

- **Per run:** the run's honest-mean trust against its own round-74 value, strict < ε, first crossing, round 86 = 1.
- **Sustained:** within ε for 3 consecutive rounds.
- **Mean trajectory:** the same rule applied to the curve averaged across runs.
- **Per node (Eq. 8):** each node's own trust against its own round-74 value.
- **Never recovered:** no crossing by round 139. These are counted, never imputed.

**Trust recovery, flagging and stake loss are reported separately, because they measure different things.**

### 3.1 Trust recovery

| γ reading | Method | Cell | Per-run recovery, mean ± SD | 95% CI | Runs recovered / never | Sustained 3 rounds | Mean-trajectory recovery | Reference trust, round 74 |
|---|---|---|---|---|---|---|---|---|
| variance | AEWMA raw β | E3-08b8edf6bd | 3.14 ± 2.54 | [2.64, 3.64] | 100 / 0 | 4.32 ± 3.72 | 3 | 0.9547 |
| variance | AEWMA normalized β | E3-82124cd3d3 | 6.49 ± 2.27 | [6.04, 6.94] | 100 / 0 | 6.93 ± 3.48 | 6 | 0.9546 |
| variance | Static | E3-c083c56f82 | – | – | 0 / 100 | – | – | 0.8775 |
| SD | AEWMA raw β | E3-c5ab4e42f9 | 4.76 ± 2.95 | [4.17, 5.35] | 100 / 0 | 6.19 ± 3.79 | 4 | 0.9547 |
| SD | AEWMA normalized β | E3-9598282076 | 7.78 ± 2.42 | [7.30, 8.26] | 100 / 0 | 8.28 ± 3.38 | 7 | 0.9546 |
| SD | Static | E3-6a4b92eb9f | – | – | 0 / 100 | – | – | 0.8775 |

Per-node recovery:

| γ reading | Method | Within 3 rounds, % | Within 4, % | Within 5, % | Within 10, % | Never (node-runs) | Never, sustained 3 | Median rounds | 95th percentile |
|---|---|---|---|---|---|---|---|---|---|
| variance | AEWMA raw β | 65.5 | 79.4 | 86.7 | 95.5 | 16 / 2000 | 317 | 3.0 | 9.0 |
| variance | AEWMA normalized β | 2.2 | 15.2 | 40.1 | 93.4 | 2 / 2000 | 74 | 6.0 | 12.0 |
| variance | Static | 5.0 | 5.0 | 5.0 | 5.0 | 1900 / 2000 | 1900 | 1.0 | 1.0 |
| SD | AEWMA raw β | 15.6 | 53.5 | 76.0 | 95.2 | 18 / 2000 | 320 | 4.0 | 9.0 |
| SD | AEWMA normalized β | 0.6 | 1.6 | 10.9 | 89.0 | 2 / 2000 | 75 | 7.0 | 13.0 |
| SD | Static | 5.0 | 5.0 | 5.0 | 5.0 | 1900 / 2000 | 1900 | 1.0 | 1.0 |

**Static shows 5% recovered because node 0 is 1 of 20 honest nodes:** with C_t = {0} its trust is always 1. The other 1,900 node-runs never recover.

A mean recovery does not imply each node recovers by then. Under the variance reading with raw β, only 65.55% of node-runs are back within 3 rounds and 86.65% within 5.

### 3.2 Trust levels

Honest mean trust, mean ± SD over 100 runs (DERIVED from stored per-round curves in every record):

| γ reading | Method | Round 74 | Trough 75–85 | Round 85 | Round 86 | Round 90 | Round 119 | Round 139 |
|---|---|---|---|---|---|---|---|---|
| variance × 50 (anchor) | AEWMA raw β | 0.955 ± 0.005 | 0.728 ± 0.025 | 0.772 ± 0.028 | 0.904 ± 0.009 | 0.955 ± 0.005 | 0.955 ± 0.005 | 0.955 ± 0.005 |
| variance × 50 (anchor) | AEWMA normalized β | 0.955 ± 0.004 | 0.808 ± 0.013 | 0.809 ± 0.012 | 0.865 ± 0.009 | 0.941 ± 0.005 | 0.955 ± 0.004 | 0.955 ± 0.004 |
| variance × 50 (anchor) | Static | 0.878 ± 0.005 | 0.766 ± 0.014 | 0.766 ± 0.014 | 0.765 ± 0.014 | 0.759 ± 0.014 | 0.722 ± 0.014 | 0.698 ± 0.014 |
| SD × 50 (cross) | AEWMA raw β | 0.955 ± 0.005 | 0.153 ± 0.037 | 0.168 ± 0.036 | 0.588 ± 0.046 | 0.954 ± 0.005 | 0.955 ± 0.005 | 0.955 ± 0.005 |
| SD × 50 (cross) | AEWMA normalized β | 0.955 ± 0.004 | 0.668 ± 0.028 | 0.668 ± 0.028 | 0.777 ± 0.024 | 0.929 ± 0.006 | 0.955 ± 0.004 | 0.955 ± 0.004 |
| SD × 50 (cross) | Static | 0.878 ± 0.005 | 0.355 ± 0.037 | 0.355 ± 0.037 | 0.354 ± 0.037 | 0.352 ± 0.037 | 0.336 ± 0.035 | 0.326 ± 0.034 |

![E3 trust curves](phase4_evidence/figures/fig_E3_trust_recovery.png)

Static with and without node 0, whose trust is fixed at 1:

| γ reading | Round | All 20 honest nodes | Excluding node 0 |
|---|---|---|---|
| variance × 50 (anchor) | 74 | 0.878 ± 0.005 | 0.871 ± 0.005 |
| variance × 50 (anchor) | 86 | 0.765 ± 0.014 | 0.752 ± 0.015 |
| variance × 50 (anchor) | 119 | 0.722 ± 0.014 | 0.707 ± 0.014 |
| variance × 50 (anchor) | 139 | 0.698 ± 0.014 | 0.682 ± 0.014 |
| SD × 50 (cross) | 74 | 0.878 ± 0.005 | 0.871 ± 0.005 |
| SD × 50 (cross) | 86 | 0.354 ± 0.037 | 0.320 ± 0.039 |
| SD × 50 (cross) | 119 | 0.336 ± 0.035 | 0.301 ± 0.037 |
| SD × 50 (cross) | 139 | 0.326 ± 0.034 | 0.290 ± 0.035 |

### 3.3 Honest-node flagging and economic consequences

| γ reading | Method | FPR ever % ± SD | 95% CI | Flagged / denominator | Flag node-rounds | Max penalties per node | Lowest honest trust | Lowest mean trust | Stake lost by crash end % | Stake lost by round 139 % | Nodes: trust recovered, stake not |
|---|---|---|---|---|---|---|---|---|---|---|---|
| variance | AEWMA raw β | 0.25 ± 1.10 | [0.03, 0.47] | 5 / 2000 | 0.05 | 0.05 | 0.467 | 0.728 | 0.15 | 0.15 | 0.05 |
| variance | AEWMA normalized β | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 2000 | 0.00 | 0.00 | 0.722 | 0.808 | 0.00 | 0.00 | 0.00 |
| variance | Static | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 2000 | 0.00 | 0.00 | 0.710 | 0.766 | 0.00 | 0.00 | 0.00 |
| SD | AEWMA raw β | 97.35 ± 2.51 | [96.85, 97.85] | 1947 / 2000 | 171.32 | 10.83 | 0.027 | 0.153 | 96.74 | 96.74 | 19.30 |
| SD | AEWMA normalized β | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 2000 | 0.00 | 0.00 | 0.556 | 0.668 | 0.00 | 0.00 | 0.00 |
| SD | Static | 81.95 ± 12.93 | [79.38, 84.52] | 1639 / 2000 | 56.92 | 6.14 | 0.214 | 0.355 | 74.87 | 89.90 | 0.00 |

Number of honest nodes flagged during the crash, and afterwards (DERIVED):

| γ reading | Method | Nodes flagged in crash : runs | Flagged at round 85, mean | Flagged ever after crash, mean | Flagged at round 139, mean |
|---|---|---|---|---|---|
| std | AEWMA raw β | 19:53; 20:47 | 18.89 | 0.51 | 0.00 |
| std | AEWMA normalized β | 0:100 | 0.00 | 0.00 | 0.00 |
| std | Static | 7:1; 8:1; 9:1; 10:1; 11:1; 12:2; 13:6; 14:6; 15:11; 16:14; 17:11; 18:23; 19:22 | 16.39 | 17.99 | 17.99 |
| variance | AEWMA raw β | 0:95; 1:5 | 0.01 | 0.00 | 0.00 |
| variance | AEWMA normalized β | 0:100 | 0.00 | 0.00 | 0.00 |
| variance | Static | 0:100 | 0.00 | 0.00 | 0.00 |

- **AEWMA raw β, SD × 50:** every run flags 19 or 20 of 20 honest nodes during the crash. Flags are gone by round 139, but stake is not restored: 96.74% is lost by the end of the crash.
- **AEWMA normalized β:** no honest flags under either reading. Lowest honest trust stays above τ. It gets this by moving slowly: recovery takes 6.49 or 7.78 rounds, and E4 shows the same setting detects attackers after about 12 rounds.
- **Static, SD × 50:** 16.39 nodes flagged during the crash, and 17.99 still flagged at round 139, so stake keeps falling after the crash: 74.87% at crash end, 89.90% at round 139.
- **A single flag is costly under A-15.** In the variance-reading raw-β cell, 5 flagged node-runs of 2,000 (0.25%) cost 0.15% of all honest stake, so about 61% of a node's stake per flag (DERIVED).

Paired comparison, same reports:

| γ reading | Comparison | Metric | AEWMA | Static | Paired difference | 95% CI | Seeds | Status | Improvement % |
|---|---|---|---|---|---|---|---|---|---|
| std | AEWMA raw β − static | ever_pct | 97.35 | 81.95 | 15.40 | [12.87, 17.93] | 100 | DEFINED | -18.8 |
| std | AEWMA raw β − static | honest_stake_lost_cumulative_pct | 96.74 | 74.87 | 21.86 | [19.11, 24.62] | 100 | DEFINED | -29.2 |
| std | AEWMA normalized β − static | ever_pct | 0.00 | 81.95 | -81.95 | [-84.52, -79.38] | 100 | DEFINED | 100.0 |
| std | AEWMA normalized β − static | honest_stake_lost_cumulative_pct | 0.00 | 74.87 | -74.87 | [-77.71, -72.04] | 100 | DEFINED | 100.0 |
| variance | AEWMA raw β − static | ever_pct | 0.25 | 0.00 | 0.25 | [0.03, 0.47] | 100 | UNDEFINED_ZERO_COMPARATOR | – |
| variance | AEWMA raw β − static | honest_stake_lost_cumulative_pct | 0.15 | 0.00 | 0.15 | [0.02, 0.29] | 100 | UNDEFINED_ZERO_COMPARATOR | – |
| variance | AEWMA normalized β − static | ever_pct | 0.00 | 0.00 | 0.00 | [0.00, 0.00] | 100 | UNDEFINED_ZERO_COMPARATOR | – |
| variance | AEWMA normalized β − static | honest_stake_lost_cumulative_pct | 0.00 | 0.00 | 0.00 | [0.00, 0.00] | 100 | UNDEFINED_ZERO_COMPARATOR | – |

The result depends on the profile. Under SD × 50, raw β is **worse** than static on both flags and stake at crash end, while normalized β is better on both. The improvement ratio is undefined under the variance reading, because static's value is 0.

### 3.4 α and σ during the crash

DERIVED from stored per-round values:

| γ reading | Method | σ_t in crash | α_t in crash | σ_t, rounds 100–139 | α_t, rounds 100–139 |
|---|---|---|---|---|---|
| std | AEWMA raw β | 2.4990 | 0.2319 | 0.0502 | 0.7618 |
| std | AEWMA normalized β | 2.4990 | 0.0162 | 0.0502 | 0.4031 |
| variance | AEWMA raw β | 0.3534 | 0.5922 | 0.0502 | 0.7618 |
| variance | AEWMA normalized β | 0.3534 | 0.1018 | 0.0502 | 0.4031 |

The paper says α_t "returns to α_base" after the crash. Here it returns to about 0.76 with raw β, close to 0.8, and to about 0.40 with normalized β, which is not α_base. Both are the Eq. value at calm σ, so this difference follows from the β reading.

### 3.5 Scoring windows

Same report streams scored on other windows; these are not additional runs.

| γ reading | Method | Window | Role | Rounds | Ever % ± SD | Flagged / denominator | End % | Node-round % | Pre-existing | Fresh |
|---|---|---|---|---|---|---|---|---|---|---|
| variance | AEWMA raw β | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA raw β | event | PRIMARY | [75, 85] | 0.25 ± 1.10 | 5 / 2000 | 0.05 | 0.023 | 0 | 5 |
| variance | AEWMA raw β | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 0.25 ± 1.10 | 5 / 2000 | 0.00 | 0.002 | 0 | 5 |
| variance | AEWMA raw β | post_event | SCORING-WINDOW-SENSITIVITY | [86, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 1 | 0 |
| variance | AEWMA raw β | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 74] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | event | PRIMARY | [75, 85] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | post_event | SCORING-WINDOW-SENSITIVITY | [86, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 74] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | event | PRIMARY | [75, 85] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | post_event | SCORING-WINDOW-SENSITIVITY | [86, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 74] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| SD | AEWMA raw β | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| SD | AEWMA raw β | event | PRIMARY | [75, 85] | 97.35 ± 2.51 | 1947 / 2000 | 94.45 | 77.873 | 0 | 1947 |
| SD | AEWMA raw β | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 97.35 ± 2.51 | 1947 / 2000 | 0.00 | 6.137 | 0 | 1947 |
| SD | AEWMA raw β | post_event | SCORING-WINDOW-SENSITIVITY | [86, 139] | 2.55 ± 5.75 | 51 / 2000 | 0.00 | 0.047 | 1889 | 0 |
| SD | AEWMA raw β | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 74] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| SD | AEWMA normalized β | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| SD | AEWMA normalized β | event | PRIMARY | [75, 85] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| SD | AEWMA normalized β | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| SD | AEWMA normalized β | post_event | SCORING-WINDOW-SENSITIVITY | [86, 139] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| SD | AEWMA normalized β | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 74] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |
| SD | Static | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 89.95 ± 7.54 | 1799 / 2000 | 89.95 | 89.950 | 1799 | 0 |
| SD | Static | event | PRIMARY | [75, 85] | 81.95 ± 12.93 | 1639 / 2000 | 81.95 | 25.873 | 0 | 1639 |
| SD | Static | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 89.95 ± 7.54 | 1799 / 2000 | 89.95 | 35.331 | 0 | 1799 |
| SD | Static | post_event | SCORING-WINDOW-SENSITIVITY | [86, 139] | 89.95 ± 7.54 | 1799 / 2000 | 89.95 | 86.330 | 1639 | 160 |
| SD | Static | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 74] | 0.00 ± 0.00 | 0 / 2000 | 0.00 | 0.000 | 0 | 0 |

### 3.6 Sensitivity

These are **not** paper configurations and do not replace the primary cells.

| Change from primary | γ reading | Method | Cell | Recovery ± SD | Recovered / never | Mean trajectory | Nodes within 5, % | FPR ever % | Stake lost, crash end % | Stake lost, round 139 % | Singleton-set rounds | Degenerate runs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| λ = 1 | SD | AEWMA raw β | E3-ca66279e6e | 4.76 ± 2.95 | 100 / 0 | 4 | 76.0 | 97.35 | 96.87 | 96.87 | 0.071 | 0 |
| slash once | SD | AEWMA raw β | E3-4e37358429 | 4.76 ± 2.95 | 100 / 0 | 4 | 76.0 | 97.35 | 70.65 | 70.65 | 0.071 | 0 |
| crash 75–84 | SD | AEWMA raw β | E3-586a8e310b | 4.55 ± 2.48 | 100 / 0 | 4 | 75.1 | 97.30 | 96.67 | 96.67 | 0.064 | 0 |
| λ = 1 | SD | AEWMA normalized β | E3-265916bc0e | 7.78 ± 2.42 | 100 / 0 | 7 | 10.9 | 0.00 | 0.00 | 0.00 | 0.032 | 0 |
| slash once | SD | AEWMA normalized β | E3-78d98b053f | 7.78 ± 2.42 | 100 / 0 | 7 | 10.9 | 0.00 | 0.00 | 0.00 | 0.032 | 0 |
| crash 75–84 | SD | AEWMA normalized β | E3-9490078394 | 7.56 ± 2.27 | 100 / 0 | 7 | 14.2 | 0.00 | 0.00 | 0.00 | 0.022 | 0 |
| trial-prefix σ_normal | SD | AEWMA normalized β | E3-bf73a1fe05 | 7.86 ± 2.41 | 100 / 0 | 7 | 10.8 | 0.00 | 0.00 | 0.00 | 0.031 | 0 |
| λ = 1 | SD | Static | E3-af04943df1 | – | 0 / 100 | – | 5.0 | 81.95 | 81.95 | 89.95 | 0.948 | 100 |
| slash once | SD | Static | E3-4ea67b12a7 | – | 0 / 100 | – | 5.0 | 81.95 | 51.36 | 56.16 | 0.948 | 100 |
| crash 75–84 | SD | Static | E3-15725e7c52 | – | 0 / 100 | – | 5.0 | 70.25 | 61.96 | 83.54 | 0.948 | 100 |
| λ = 1 | variance | AEWMA raw β | E3-dcdbffd2bf | 3.14 ± 2.54 | 100 / 0 | 3 | 86.7 | 0.25 | 0.17 | 0.17 | 0.000 | 0 |
| slash once | variance | AEWMA raw β | E3-69e5b70e93 | 3.14 ± 2.54 | 100 / 0 | 3 | 86.7 | 0.25 | 0.15 | 0.15 | 0.000 | 0 |
| crash 75–84 | variance | AEWMA raw β | E3-6f36378870 | 3.38 ± 2.84 | 100 / 0 | 3 | 87.5 | 0.20 | 0.12 | 0.12 | 0.000 | 0 |
| λ = 1 | variance | AEWMA normalized β | E3-cfd53b6daa | 6.49 ± 2.27 | 100 / 0 | 6 | 40.1 | 0.00 | 0.00 | 0.00 | 0.000 | 0 |
| slash once | variance | AEWMA normalized β | E3-eb3b3fd0d3 | 6.49 ± 2.27 | 100 / 0 | 6 | 40.1 | 0.00 | 0.00 | 0.00 | 0.000 | 0 |
| crash 75–84 | variance | AEWMA normalized β | E3-154135bf58 | 6.51 ± 2.46 | 100 / 0 | 6 | 41.9 | 0.00 | 0.00 | 0.00 | 0.000 | 0 |
| trial-prefix σ_normal | variance | AEWMA normalized β | E3-583516b58d | 6.54 ± 2.29 | 100 / 0 | 6 | 39.7 | 0.00 | 0.00 | 0.00 | 0.000 | 0 |
| λ = 1 | variance | Static | E3-d69dff4675 | – | 0 / 100 | – | 5.0 | 0.00 | 0.00 | 0.00 | 0.948 | 100 |
| slash once | variance | Static | E3-637ab70ddb | – | 0 / 100 | – | 5.0 | 0.00 | 0.00 | 0.00 | 0.948 | 100 |
| crash 75–84 | variance | Static | E3-beac4e6cfb | – | 0 / 100 | – | 5.0 | 0.00 | 0.00 | 0.00 | 0.948 | 100 |

λ and slash policy change stake only, as registered. Ending the crash at round 84 changes little. Slash-once reduces but does not remove stake loss: 70.65% (raw β, SD × 50) and 56.16% (static, SD × 50).

### 3.7 Diagnostics

**DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION.**

| Change from primary | γ reading | Method | Cell | Recovery ± SD | Recovered / never | Mean trajectory | Nodes within 5, % | FPR ever % | Stake lost, crash end % | Stake lost, round 139 % | Singleton-set rounds | Degenerate runs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| θ = 2μ_d | SD | AEWMA raw β | E3-96e905436b | 4.54 ± 2.38 | 100 / 0 | 4 | 72.5 | 96.50 | 96.06 | 96.06 | 0.074 | 0 |
| θ = 5μ_d | SD | AEWMA raw β | E3-dc05f73054 | 4.92 ± 3.01 | 100 / 0 | 4 | 72.9 | 97.85 | 97.35 | 97.35 | 0.062 | 0 |
| θ = 10μ_d | SD | AEWMA raw β | E3-4a23626ba3 | 4.92 ± 3.01 | 100 / 0 | 4 | 72.8 | 99.20 | 98.88 | 98.88 | 0.045 | 0 |
| θ = 2μ_d | SD | AEWMA normalized β | E3-03c01def00 | 7.38 ± 1.41 | 100 / 0 | 7 | 24.2 | 0.00 | 0.00 | 0.00 | 0.054 | 0 |
| θ = 5μ_d | SD | AEWMA normalized β | E3-628f7e4713 | 7.78 ± 2.42 | 100 / 0 | 7 | 10.4 | 0.00 | 0.00 | 0.00 | 0.002 | 0 |
| θ = 10μ_d | SD | AEWMA normalized β | E3-9217e38298 | 7.78 ± 2.42 | 100 / 0 | 7 | 10.4 | 0.00 | 0.00 | 0.00 | 0.000 | 0 |
| θ = 2μ_d | SD | Static | E3-5c098c8cdc | – | 0 / 100 | – | 5.0 | 81.95 | 74.87 | 89.90 | 0.960 | 100 |
| θ = 5μ_d | SD | Static | E3-3eabba7dc3 | – | 0 / 100 | – | 5.0 | 81.95 | 74.87 | 89.90 | 0.927 | 100 |
| θ = 10μ_d | SD | Static | E3-72c82d548b | – | 0 / 100 | – | 5.0 | 81.95 | 74.87 | 89.90 | 0.879 | 100 |
| θ k_scaled | SD | Static | E3-c69f6c7763 | – | 0 / 100 | – | 0.0 | 81.95 | 74.87 | 89.90 | 0.453 | 0 |
| θ horizon_scaled | SD | Static | E3-cc662a4ce3 | – | 0 / 100 | – | 0.0 | 84.50 | 76.33 | 95.44 | 0.288 | 0 |
|  | SD | Static time-averaged | E3-dd7b1cdfb3 | – | 0 / 100 | – | 0.0 | 0.00 | 0.00 | 0.00 | 0.288 | 0 |
| θ = 2μ_d | variance | AEWMA raw β | E3-08e884bfc0 | 3.10 ± 2.56 | 100 / 0 | 3 | 83.0 | 0.40 | 0.25 | 0.25 | 0.001 | 0 |
| θ = 5μ_d | variance | AEWMA raw β | E3-48e9a48c12 | 3.28 ± 2.57 | 100 / 0 | 3 | 84.0 | 0.10 | 0.06 | 0.06 | 0.000 | 0 |
| θ = 10μ_d | variance | AEWMA raw β | E3-1d9629e4fd | 3.28 ± 2.57 | 100 / 0 | 3 | 83.8 | 0.00 | 0.00 | 0.00 | 0.000 | 0 |
| θ = 2μ_d | variance | AEWMA normalized β | E3-40c128cdd7 | 6.21 ± 1.55 | 100 / 0 | 6 | 51.4 | 0.00 | 0.00 | 0.00 | 0.023 | 0 |
| θ = 5μ_d | variance | AEWMA normalized β | E3-d7a414cfc1 | 6.49 ± 2.27 | 100 / 0 | 6 | 39.9 | 0.00 | 0.00 | 0.00 | 0.000 | 0 |
| θ = 10μ_d | variance | AEWMA normalized β | E3-bf20228a2a | 6.49 ± 2.27 | 100 / 0 | 6 | 39.9 | 0.00 | 0.00 | 0.00 | 0.000 | 0 |
| θ = 2μ_d | variance | Static | E3-3fc881136e | – | 0 / 100 | – | 5.0 | 0.00 | 0.00 | 0.00 | 0.960 | 100 |
| θ = 5μ_d | variance | Static | E3-21f3f0f552 | – | 0 / 100 | – | 5.0 | 0.00 | 0.00 | 0.00 | 0.927 | 100 |
| θ = 10μ_d | variance | Static | E3-ea3ab59143 | – | 0 / 100 | – | 5.0 | 0.00 | 0.00 | 0.00 | 0.879 | 100 |
| θ k_scaled | variance | Static | E3-d85de3050c | – | 0 / 100 | – | 0.0 | 0.00 | 0.00 | 0.00 | 0.432 | 0 |
| θ horizon_scaled | variance | Static | E3-b8b40adec0 | – | 0 / 100 | – | 0.0 | 0.00 | 0.00 | 0.00 | 0.000 | 0 |
|  | variance | Static time-averaged | E3-4492e1a0ee | – | 0 / 100 | – | 0.0 | 0.00 | 0.00 | 0.00 | 0.000 | 0 |

θ has little effect on E3 outcomes, unlike E2, because there are no attackers to select. No θ tested removes the raw-β SD × 50 flags: they are 96.5–99.2% at every multiple. Time-averaged static has no flags, and its trust does not return to reference by the registered rule.

### 3.8 Graph state

| γ reading | Method | Baseline degenerate runs | Complete-graph rounds (fraction) | Singleton-set rounds (fraction) | Singleton node: runs | Baseline honest flags |
|---|---|---|---|---|---|---|
| variance | AEWMA raw β | 0 / 100 | 0.000 | 0.000 | – | 0 |
| variance | AEWMA normalized β | 0 / 100 | 0.000 | 0.000 | 0:3 | 0 |
| variance | Static | 100 / 100 | 0.948 | 0.948 | 0:100 | 0 |
| SD | AEWMA raw β | 0 / 100 | 0.071 | 0.071 | 0:100 | 0 |
| SD | AEWMA normalized β | 0 / 100 | 0.032 | 0.032 | 0:99 | 0 |
| SD | Static | 100 / 100 | 0.948 | 0.948 | 0:100 | 0 |

Primary static cells are degenerate at baseline in all runs, as in Phase 3. Static trust therefore reflects each node's weight against node 0 alone.

## 4. E3 comparison with the paper

Each row reports one claim under all four AEWMA profiles. "Close" means within the paper's interval or, for values read from figures, within about 0.03. Values marked "approx." were read from the paper's figures.

| Paper claim | Paper | Variance, raw β | Variance, normalized β | SD, raw β | SD, normalized β |
|---|---|---|---|---|---|
| Pre-crash AEWMA trust | About 0.94 | 0.955 | 0.955 | 0.955 | 0.955 |
| Per-run recovery, mean | 4.7 [4.5, 4.9] | 3.14 [2.64, 3.64] | 6.49 [6.04, 6.94] | **4.76 [4.17, 5.35], close** | 7.78 [7.30, 8.26] |
| Per-run recovery, SD | 0.8 | 2.54 | 2.27 | 2.95 | 2.42 |
| Theorem 4: mean trajectory within 4 rounds | ≤ 4 | **3, holds** | 6, fails | **4, holds** | 7, fails |
| Crash dip, AEWMA mean trust | About 0.08, approx. | 0.73 | 0.81 | 0.15, nearest | 0.67 |
| Trust returns to pre-crash level | Yes | **Yes** | **Yes** | **Yes** | **Yes** |
| Honest flags in the crash | Not stated in text | 0.25% | 0% | 97.35% | 0% |
| Honest stake lost by round 139 | Not stated | 0.15% | 0% | 96.74% | 0% |

| Static claim | Paper | Variance × 50 | SD × 50 |
|---|---|---|---|
| Pre-crash trust | About 0.85 | 0.878 | 0.878 |
| Post-crash trust | 0.22 ± 0.03 | 0.72 ± 0.01 (round 119) | 0.34 ± 0.03; excluding node 0, 0.30 ± 0.04 |
| Below τ = 0.4 | Yes | **No** | **Yes** |
| "Every honest node would be slashed" | Yes | **No**, 0 flags | **Nearly:** 19 of 20 at most, because node 0 cannot be flagged |
| Never recovers | Yes | Yes, except node 0 | Yes, except node 0 |

The paper's Fig. 5 shows AEWMA mean trust dipping below τ during the crash. Under the slashing rule that implies flags during the crash, though the paper's text does not discuss this for AEWMA.

## 5. E4: β sensitivity

**Design:** β or β* in 0.1–2.0 × γ 1–5 × β reading × γ reading, E2 primary design, 3 active attackers, 50 runs per cell. **The horizontal axis means different things by reading:** raw β under the raw profile, β* (so effective β = β* / σ_normal ≈ 19.9 β*) under the normalized one. These are never mixed (A-30). The SD reading is the textual anchor for E4. Detection cells use the E1 design without volatility.

### 5.1 FPR grids

Mean % of honest nodes ever flagged. 50 runs, 17 honest nodes per run. SD and CI for every cell are in the appendix.

**SD × γ, raw β (textual anchor):**

| γ \ β | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 1.9 | 2.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 4 | 12 | 14 | 18 | 24 | 38 | 50 | 56 | 64 | 68 |
| 4× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

**SD × γ, β* (textual anchor):**

| γ \ β* | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 1.9 | 2.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5× | 68 | 100 | 100 | 100 | 100 | 98 | 98 | 90 | 84 | 76 | 60 | 30 | 8 | 6 | 4 | 0 | 0 | 0 | 0 | 0 |
| 4× | 0 | 4 | 18 | 14 | 10 | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

**Variance × γ, raw β (cross-reading):**

| γ \ β | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 1.9 | 2.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 4× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

**Variance × γ, β* (cross-reading):**

| γ \ β* | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 1.9 | 2.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 4× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1× | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

![E4 FPR heatmaps](phase4_evidence/figures/fig_E4_fpr_heatmaps.png)

### 5.2 Full values at 5× SD

| Axis | Value | Cell | FPR ever % ± SD | 95% CI | Flagged / denominator | Honest stake lost % | TtD ± SD | Coverage % |
|---|---|---|---|---|---|---|---|---|
| raw β | 0.1 | E4-2307cc3826 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 1.00 ± 0.00 | 100.0 |
| raw β | 0.2 | E4-b705be0b7d | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 1.00 ± 0.00 | 100.0 |
| raw β | 0.3 | E4-dbc571ba5a | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 1.00 ± 0.00 | 100.0 |
| raw β | 0.4 | E4-f007bbf1e3 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 1.00 ± 0.00 | 100.0 |
| raw β | 0.5 | E4-81afb94064 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 1.00 ± 0.00 | 100.0 |
| raw β | 0.6 | E4-49916ab232 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 1.00 ± 0.00 | 100.0 |
| raw β | 0.7 | E4-c72ef7c827 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 1.00 ± 0.00 | 100.0 |
| raw β | 0.8 | E4-86e9c9104a | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 1.00 ± 0.00 | 100.0 |
| raw β | 0.9 | E4-e784b16abe | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 1.00 ± 0.00 | 100.0 |
| raw β | 1.0 | E4-a079f14d3d | 2.00 ± 14.14 | [-2.02, 6.02] | 17 / 850 | 1.84 | 1.01 ± 0.05 | 100.0 |
| raw β | 1.1 | E4-90ea276177 | 4.00 ± 19.79 | [-1.63, 9.63] | 34 / 850 | 3.66 | 1.17 ± 0.35 | 100.0 |
| raw β | 1.2 | E4-396df878a3 | 12.00 ± 32.83 | [2.67, 21.33] | 102 / 850 | 11.16 | 1.57 ± 0.44 | 100.0 |
| raw β | 1.3 | E4-6a074036c0 | 14.00 ± 35.05 | [4.04, 23.96] | 119 / 850 | 13.29 | 1.93 ± 0.17 | 100.0 |
| raw β | 1.4 | E4-7405db03b2 | 18.00 ± 38.81 | [6.97, 29.03] | 153 / 850 | 17.13 | 2.00 ± 0.00 | 100.0 |
| raw β | 1.5 | E4-35023eee0a | 24.00 ± 43.14 | [11.74, 36.26] | 204 / 850 | 22.83 | 2.00 ± 0.00 | 100.0 |
| raw β | 1.6 | E4-fe2f6db6cc | 38.00 ± 49.03 | [24.07, 51.93] | 323 / 850 | 36.16 | 2.00 ± 0.00 | 100.0 |
| raw β | 1.7 | E4-36dc572f24 | 50.00 ± 50.51 | [35.65, 64.35] | 425 / 850 | 47.80 | 2.00 ± 0.00 | 100.0 |
| raw β | 1.8 | E4-c9365aae76 | 56.00 ± 50.14 | [41.75, 70.25] | 476 / 850 | 53.62 | 2.00 ± 0.00 | 100.0 |
| raw β | 1.9 | E4-11aeef3d3b | 64.00 ± 48.49 | [50.22, 77.78] | 544 / 850 | 61.59 | 2.00 ± 0.00 | 100.0 |
| raw β | 2.0 | E4-d4ee92ab3d | 68.00 ± 47.12 | [54.61, 81.39] | 578 / 850 | 65.62 | 2.00 ± 0.00 | 100.0 |
| β* | 0.1 | E4-59c1fd3fb3 | 68.00 ± 47.12 | [54.61, 81.39] | 578 / 850 | 65.62 | 2.00 ± 0.00 | 100.0 |
| β* | 0.2 | E4-44e1b2e5bb | 100.00 ± 0.00 | [100.00, 100.00] | 850 / 850 | 99.99 | 3.00 ± 0.00 | 100.0 |
| β* | 0.3 | E4-fb9ed91bea | 100.00 ± 0.00 | [100.00, 100.00] | 850 / 850 | 99.99 | 4.05 ± 0.17 | 100.0 |
| β* | 0.4 | E4-9c074e2c25 | 100.00 ± 0.00 | [100.00, 100.00] | 850 / 850 | 100.00 | 5.67 ± 0.31 | 100.0 |
| β* | 0.5 | E4-08ca216a86 | 100.00 ± 0.00 | [100.00, 100.00] | 850 / 850 | 99.98 | 6.97 ± 0.09 | 100.0 |
| β* | 0.6 | E4-ccd998d943 | 98.00 ± 14.14 | [93.98, 102.02] | 833 / 850 | 98.00 | 8.00 ± 0.00 | 100.0 |
| β* | 0.7 | E4-60d96c9356 | 98.00 ± 14.14 | [93.98, 102.02] | 833 / 850 | 97.63 | 9.00 ± 0.00 | 100.0 |
| β* | 0.8 | E4-81418cbf3b | 90.00 ± 30.30 | [81.39, 98.61] | 765 / 850 | 89.41 | 10.03 ± 0.15 | 100.0 |
| β* | 0.9 | E4-98ec90e9b3 | 84.00 ± 37.03 | [73.48, 94.52] | 714 / 850 | 83.42 | 11.36 ± 0.34 | 100.0 |
| β* | 1.0 | E4-6e87390846 | 76.00 ± 43.14 | [63.74, 88.26] | 646 / 850 | 74.76 | 12.79 ± 0.25 | 100.0 |
| β* | 1.1 | E4-b99017c926 | 60.00 ± 49.49 | [45.94, 74.06] | 510 / 850 | 57.03 | 13.96 ± 0.11 | 100.0 |
| β* | 1.2 | E4-eba2c29948 | 30.00 ± 46.29 | [16.84, 43.16] | 255 / 850 | 27.02 | 14.99 ± 0.05 | 100.0 |
| β* | 1.3 | E4-3ac0062dd6 | 8.00 ± 27.40 | [0.21, 15.79] | 68 / 850 | 7.60 | 16.00 ± 0.00 | 100.0 |
| β* | 1.4 | E4-eb3fff7352 | 6.00 ± 23.99 | [-0.82, 12.82] | 51 / 850 | 5.50 | 17.13 ± 0.25 | 100.0 |
| β* | 1.5 | E4-c48ab7c145 | 4.00 ± 19.79 | [-1.63, 9.63] | 34 / 850 | 3.50 | 18.53 ± 0.32 | 100.0 |
| β* | 1.6 | E4-768b704527 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 19.79 ± 0.25 | 100.0 |
| β* | 1.7 | E4-d62aa395a8 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 20.96 ± 0.13 | 100.0 |
| β* | 1.8 | E4-cbe0a4b8f5 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 21.99 ± 0.05 | 100.0 |
| β* | 1.9 | E4-ac42c9963b | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 23.03 ± 0.10 | 100.0 |
| β* | 2.0 | E4-52d3512d38 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0.00 | 24.33 ± 0.29 | 100.0 |

### 5.3 Paper's three regimes

| γ reading | Axis | Paper's regime | Highest cell FPR % | Pooled flagged / denominator | TtD at γ = 1 |
|---|---|---|---|---|---|
| std | raw β | β < 0.5 (0.1–0.4) | 0.0 | 0 / 17000 | 1.00–1.00 |
| std | raw β | β = 1.0 | 2.0 | 17 / 4250 | 1.00–1.00 |
| std | raw β | β > 1.5 (1.6–2.0) | 68.0 | 2346 / 21250 | 2.00–2.00 |
| std | β* | β < 0.5 (0.1–0.4) | 100.0 | 3434 / 17000 | 2.00–5.03 |
| std | β* | β = 1.0 | 76.0 | 646 / 4250 | 12.03–12.03 |
| std | β* | β > 1.5 (1.6–2.0) | 0.0 | 0 / 21250 | 19.01–23.97 |
| variance | raw β | β < 0.5 (0.1–0.4) | 0.0 | 0 / 17000 | 1.00–1.00 |
| variance | raw β | β = 1.0 | 0.0 | 0 / 4250 | 1.00–1.00 |
| variance | raw β | β > 1.5 (1.6–2.0) | 0.0 | 0 / 21250 | 2.00–2.00 |
| variance | β* | β < 0.5 (0.1–0.4) | 0.0 | 0 / 17000 | 2.00–5.03 |
| variance | β* | β = 1.0 | 0.0 | 0 / 4250 | 12.03–12.03 |
| variance | β* | β > 1.5 (1.6–2.0) | 0.0 | 0 / 21250 | 19.01–23.97 |

Sec. 4.1.1 of the paper places the plateau at β* in [0.8, 1.3]. At 5× SD, β* across that range gives 90%, 84%, 76%, 60%, 30% and 8%.

**Does low FPR near β ≈ 1 come with acceptable detection?**

- **Raw β:** at 1.0, FPR is 2% at 5× SD and TtD 1.01. Raw β from 0.1 to 0.9 gives 0% and TtD 1.00, so the frozen data do not favour β = 1.0 over lower values.
- **β*:** the only zero-FPR region under SD × γ is β* ≥ 1.6, with TtD 19–24 rounds. The trade-off there is real, but it is not at β* ≈ 1.

**TtD saturation:** raw-β TtD is pinned at 1.0 for β up to 1.1 and at 2.0 from 1.3, so these grids can't show a finer speed trade-off under raw β. The plan's smaller-attack extension was the proposed test, and it is unregistered and not run.

### 5.4 Detection time against β

Per-run TtD at γ = 1 without volatility, 50 runs. Uses the same seeds as E1.

| Axis | Value | Cell | Effective β | α at round 100 | TtD ± SD | 95% CI | Complete / partial / none | Coverage % | FPR % |
|---|---|---|---|---|---|---|---|---|---|
| raw β | 0.1 | E4-524fe52833 | 0.100 | 0.7225 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 0.2 | E4-213afd47eb | 0.200 | 0.6587 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 0.3 | E4-a0bd055ef9 | 0.300 | 0.6052 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 0.4 | E4-114ce692b9 | 0.400 | 0.5598 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 0.5 | E4-94b12bc6a5 | 0.500 | 0.5207 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 0.6 | E4-422a18588c | 0.600 | 0.4867 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 0.7 | E4-d055f7d1ea | 0.700 | 0.4569 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 0.8 | E4-c8e111ca8d | 0.800 | 0.4305 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 0.9 | E4-8413ba006b | 0.900 | 0.4070 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 1.0 | E4-a86d42f3fa | 1.000 | 0.3859 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 1.1 | E4-5e2784ca96 | 1.100 | 0.3670 | 1.000 ± 0.000 | [1.000, 1.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 1.2 | E4-26520c6277 | 1.200 | 0.3497 | 1.587 ± 0.282 | [1.506, 1.667] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 1.3 | E4-9a32d1e19c | 1.300 | 0.3341 | 2.000 ± 0.000 | [2.000, 2.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 1.4 | E4-ba17423197 | 1.400 | 0.3198 | 2.000 ± 0.000 | [2.000, 2.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 1.5 | E4-64e9909f8d | 1.500 | 0.3066 | 2.000 ± 0.000 | [2.000, 2.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 1.6 | E4-8d7ae90452 | 1.600 | 0.2945 | 2.000 ± 0.000 | [2.000, 2.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 1.7 | E4-416d3a5fef | 1.700 | 0.2833 | 2.000 ± 0.000 | [2.000, 2.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 1.8 | E4-c684d74570 | 1.800 | 0.2729 | 2.000 ± 0.000 | [2.000, 2.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 1.9 | E4-79057006aa | 1.900 | 0.2633 | 2.000 ± 0.000 | [2.000, 2.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| raw β | 2.0 | E4-40fd69e084 | 2.000 | 0.2543 | 2.000 ± 0.000 | [2.000, 2.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 0.1 | E4-5b3699c892 | 1.989 | 0.2553 | 2.000 ± 0.000 | [2.000, 2.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 0.2 | E4-0374512d4b | 3.978 | 0.1519 | 3.000 ± 0.000 | [3.000, 3.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 0.3 | E4-a1fe064d53 | 5.967 | 0.1081 | 4.000 ± 0.000 | [4.000, 4.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 0.4 | E4-145b18bacd | 7.956 | 0.0839 | 5.033 ± 0.101 | [5.005, 5.062] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 0.5 | E4-b3f88aff7a | 9.945 | 0.0686 | 6.840 ± 0.181 | [6.789, 6.891] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 0.6 | E4-e71173e300 | 11.934 | 0.0580 | 7.993 ± 0.047 | [7.980, 8.007] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 0.7 | E4-4015d61641 | 13.923 | 0.0502 | 9.000 ± 0.000 | [9.000, 9.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 0.8 | E4-277457f2e5 | 15.912 | 0.0443 | 10.000 ± 0.000 | [10.000, 10.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 0.9 | E4-c51bb6016d | 17.901 | 0.0396 | 11.000 ± 0.000 | [11.000, 11.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 1.0 | E4-459ccc5c41 | 19.890 | 0.0358 | 12.033 ± 0.101 | [12.005, 12.062] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 1.1 | E4-d529557036 | 21.879 | 0.0327 | 13.507 ± 0.288 | [13.425, 13.588] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 1.2 | E4-280d461fe9 | 23.868 | 0.0301 | 14.833 ± 0.181 | [14.782, 14.885] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 1.3 | E4-e94474cab8 | 25.857 | 0.0278 | 15.980 ± 0.080 | [15.957, 16.003] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 1.4 | E4-8248b9a63c | 27.845 | 0.0259 | 17.000 ± 0.000 | [17.000, 17.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 1.5 | E4-d2a20d3069 | 29.834 | 0.0242 | 18.000 ± 0.000 | [18.000, 18.000] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 1.6 | E4-cea1620585 | 31.823 | 0.0228 | 19.007 ± 0.047 | [18.993, 19.020] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 1.7 | E4-a046d109a1 | 33.812 | 0.0215 | 20.273 ± 0.258 | [20.200, 20.347] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 1.8 | E4-b0b9f8ee72 | 35.801 | 0.0203 | 21.660 ± 0.282 | [21.580, 21.740] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 1.9 | E4-bf3b3dc4a1 | 37.790 | 0.0193 | 22.853 ± 0.180 | [22.802, 22.905] | 50 / 0 / 0 | 100.0 | 0.00 |
| β* | 2.0 | E4-3113c8dcc0 | 39.779 | 0.0183 | 23.967 ± 0.101 | [23.938, 23.995] | 50 / 0 / 0 | 100.0 | 0.00 |

![TtD against β](phase4_evidence/figures/fig_E4_detection_vs_beta.png)

TtD inside the grid at γ = 1 and 5 is close to this. TtD grids:

**SD × γ, raw β:**

| γ \ β | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 1.9 | 2.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5× | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.01 | 1.17 | 1.57 | 1.93 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| 4× | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.05 | 1.63 | 1.96 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| 3× | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.68 | 1.99 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| 2× | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.62 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| 1× | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.59 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |

**SD × γ, β*:**

| γ \ β* | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 1.9 | 2.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5× | 2.00 | 3.00 | 4.05 | 5.67 | 6.97 | 8.00 | 9.00 | 10.03 | 11.36 | 12.79 | 13.96 | 14.99 | 16.00 | 17.13 | 18.53 | 19.79 | 20.96 | 21.99 | 23.03 | 24.33 |
| 4× | 2.00 | 3.00 | 4.00 | 5.49 | 6.95 | 8.00 | 9.00 | 10.00 | 11.05 | 12.52 | 13.89 | 14.99 | 16.00 | 17.00 | 18.13 | 19.57 | 20.85 | 21.96 | 23.00 | 24.01 |
| 3× | 2.00 | 3.00 | 4.00 | 5.29 | 6.93 | 8.00 | 9.00 | 10.00 | 11.00 | 12.27 | 13.76 | 14.96 | 16.00 | 17.00 | 18.00 | 19.22 | 20.65 | 21.87 | 22.98 | 24.00 |
| 2× | 2.00 | 3.00 | 4.00 | 5.11 | 6.89 | 8.00 | 9.00 | 10.00 | 11.00 | 12.09 | 13.62 | 14.89 | 15.99 | 17.00 | 18.00 | 19.06 | 20.42 | 21.78 | 22.93 | 23.99 |
| 1× | 2.00 | 3.00 | 4.00 | 5.03 | 6.84 | 7.99 | 9.00 | 10.00 | 11.00 | 12.03 | 13.51 | 14.83 | 15.98 | 17.00 | 18.00 | 19.01 | 20.27 | 21.66 | 22.85 | 23.97 |

**Variance × γ, raw β:**

| γ \ β | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 1.9 | 2.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5× | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.65 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| 4× | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.62 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| 3× | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.61 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| 2× | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.60 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| 1× | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.59 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |

**Variance × γ, β*:**

| γ \ β* | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 1.9 | 2.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5× | 2.00 | 3.00 | 4.00 | 5.15 | 6.89 | 8.00 | 9.00 | 10.00 | 11.00 | 12.12 | 13.67 | 14.91 | 15.99 | 17.00 | 18.00 | 19.09 | 20.49 | 21.79 | 22.94 | 23.99 |
| 4× | 2.00 | 3.00 | 4.00 | 5.11 | 6.89 | 8.00 | 9.00 | 10.00 | 11.00 | 12.09 | 13.62 | 14.89 | 15.99 | 17.00 | 18.00 | 19.06 | 20.42 | 21.78 | 22.93 | 23.99 |
| 3× | 2.00 | 3.00 | 4.00 | 5.07 | 6.87 | 8.00 | 9.00 | 10.00 | 11.00 | 12.07 | 13.56 | 14.87 | 15.99 | 17.00 | 18.00 | 19.03 | 20.37 | 21.73 | 22.91 | 23.99 |
| 2× | 2.00 | 3.00 | 4.00 | 5.05 | 6.85 | 8.00 | 9.00 | 10.00 | 11.00 | 12.03 | 13.53 | 14.85 | 15.99 | 17.00 | 18.00 | 19.01 | 20.32 | 21.71 | 22.88 | 23.97 |
| 1× | 2.00 | 3.00 | 4.00 | 5.03 | 6.84 | 7.99 | 9.00 | 10.00 | 11.00 | 12.03 | 13.51 | 14.83 | 15.98 | 17.00 | 18.00 | 19.01 | 20.27 | 21.66 | 22.85 | 23.97 |

### 5.5 Why FPR moves with β

**EVIDENCED, project-generated, not independent verification.** Replays of registered seeds, each required to equal its stored record (`derived/E4_capture_audit_summary.txt`):

| Result, 20,000 AEWMA E4 grid runs | Count |
|---|---|
| Runs with an honest flag in the primary window | 713 |
| Of those: every honest-flag round has an attackers-only set | 713 |
| Of those: all honest nodes flagged in the first flag round | 713 |
| Of those: consensus error at first flag within 0.5 of +3 | 713 |
| Runs with an attacker in the set and no honest flag | 4,604 |
| Of those: runs with an attackers-only round | 0 |

| γ reading | Axis | Cells | Runs: all honest flagged | Runs: some honest flagged | Runs: attacker in set after switch |
|---|---|---|---|---|---|
| std | raw β | 100 | 175 | 0 | 175 |
| std | β* | 100 | 538 | 0 | 2819 |
| variance | raw β | 100 | 0 | 0 | 0 |
| variance | β* | 100 | 0 | 0 | 2323 |

So attacker presence alone is again not sufficient, and no partial flagging occurs in these cells. This describes this configuration only, not the authors' implementation.

**DERIVED, rough, not separately simulated.** Raw β and β* lie on one effective-β axis: raw β = 2.0 and β* = 0.1 have effective β of 2.0 and 1.99, and both give 68% at 5× SD. Along that axis FPR rises to about 100% and then falls to 0%.

- **The fall:** with small α, honest weights may not reach θ within the event. Starting from about 0.057 with mean pair disagreement 0.293 at 5× SD, the **mean** honest weight reaches θ = 0.174 by the end of 40 rounds only if α is above about 0.017. At σ_t ≈ 1.1 that is effective β of about 42, or β* ≈ 2.1. This checks out against a replay: at α = 0.0351 the formula gives 0.232 at round 138, and seed 0 shows 0.236. FPR actually reaches 0% earlier, from β* = 1.6. That direction is expected, because capture needs nearly all honest pairs above θ, not just the mean, but **this calculation does not predict 1.6**.
- **The rise:** with larger α, individual honest weights are noisy, so fewer nodes are above θ together. Smaller α steadies them above θ, making a dense honest graph more likely. This part is a hypothesis.

Because this depends on event length, a longer event could produce flags at higher β*. E4 has no such cell.

### 5.6 Static reference

| γ reading | γ | Cell | FPR ever % ± SD | Flagged / denominator | TtD ± SD | Coverage % | Degenerate runs | Singleton-set rounds |
|---|---|---|---|---|---|---|---|---|
| std | 1× | E4-93247a8b04 | 0.00 ± 0.00 | 0 / 850 | 8.02 ± 0.08 | 100.0 | 50 / 50 | 0.948 |
| std | 2× | E4-aee9dc4630 | 0.00 ± 0.00 | 0 / 850 | 8.04 ± 0.13 | 100.0 | 50 / 50 | 0.948 |
| std | 3× | E4-aefe24d501 | 0.00 ± 0.00 | 0 / 850 | 8.09 ± 0.21 | 100.0 | 50 / 50 | 0.948 |
| std | 4× | E4-8db7461b83 | 0.00 ± 0.00 | 0 / 850 | 8.11 ± 0.26 | 100.0 | 50 / 50 | 0.948 |
| std | 5× | E4-e6f1b0cd9c | 0.00 ± 0.00 | 0 / 850 | 8.15 ± 0.34 | 100.0 | 50 / 50 | 0.948 |
| variance | 1× | E4-9750fe2abc | 0.00 ± 0.00 | 0 / 850 | 8.02 ± 0.08 | 100.0 | 50 / 50 | 0.948 |
| variance | 2× | E4-9e5b7d67fa | 0.00 ± 0.00 | 0 / 850 | 8.03 ± 0.10 | 100.0 | 50 / 50 | 0.948 |
| variance | 3× | E4-1e45092b48 | 0.00 ± 0.00 | 0 / 850 | 8.04 ± 0.13 | 100.0 | 50 / 50 | 0.948 |
| variance | 4× | E4-e8acfc1798 | 0.00 ± 0.00 | 0 / 850 | 8.04 ± 0.13 | 100.0 | 50 / 50 | 0.948 |
| variance | 5× | E4-08614d55e3 | 0.00 ± 0.00 | 0 / 850 | 8.05 ± 0.13 | 100.0 | 50 / 50 | 0.948 |

Static FPR is 0% at every γ, so paired improvements in `E4_paired_fpr.csv` are undefined at every γ. The paper's Fig. 6 statement that low β "mirrors static" can't be tested as a match to an elevated static FPR, because that elevated value did not occur here. All static reference runs are degenerate at baseline, with the singleton fraction about 0.948, as in E1 and E2.

## 6. Discrepancies and their explanations

Each entry is labelled:

- **EVIDENCED:** shown by validated records or project replays.
- **DERIVED:** calculated from the model, not separately simulated.
- **HYPOTHESIS:** consistent with the evidence, untested.
- **UNRESOLVED:** no adequate explanation.

No hypothesis below was tested by changing a parameter, because that would be tuning.

### D1. Recovery time

- **EVIDENCED, SD reading closest.** SD × 50 with raw β gives 4.76, with an interval containing 4.7, and mean-trajectory recovery of 4 rounds. The stated variance reading gives 3.14 and 3.
- **EVIDENCED, why SD is much larger than 0.8.** Medians are near the means, but maxima reach 27 rounds. Trust noise between runs at round 74 has SD 0.005, half of ε, so a run whose round-74 value is unusually high can take a long time to return to within ε.
- **DERIVED, predeclared alternative.** A-26 lists a reference of the mean of rounds 65–74 with ≤ ε. Computed afterwards from stored curves, not official:

| γ reading | Method | Min / Q1 / median / Q3 / max | Registered mean ± SD | Alternative reference, mean ± SD | Alternative 95% CI |
|---|---|---|---|---|---|
| variance | AEWMA raw β | 2 / 2.0 / 3.0 / 3.0 / 27 | 3.14 ± 2.54 | 2.92 ± 0.63 | [2.79, 3.05] |
| variance | AEWMA normalized β | 4 / 5.0 / 6.0 / 7.0 / 22 | 6.49 ± 2.27 | 6.39 ± 1.34 | [6.12, 6.66] |
| SD | AEWMA raw β | 3 / 4.0 / 4.0 / 5.0 / 27 | 4.76 ± 2.95 | 4.26 ± 0.48 | [4.16, 4.36] |
| SD | AEWMA normalized β | 5 / 7.0 / 7.0 / 8.0 / 22 | 7.78 ± 2.42 | 7.57 ± 1.27 | [7.32, 7.82] |

- SD falls to 0.48–0.63 under raw β, comparable to the paper's 0.8, while the SD × 50 mean falls to 4.26, below the paper's interval. So no recovery definition tested here matches both the paper's mean and SD. **This is not adopted.** The registered primary definition stands.
- **UNRESOLVED.** Which definition and reading the paper used.

### D2. Which γ reading fits Fig. 5

- **EVIDENCED.** Dip depth, static level and static crossing of τ are all much closer under SD × 50 than under the stated variance × 50.
- **HYPOTHESIS.** The paper's simulation may scale SD by 50 despite its text saying variance. The same text-versus-figure tension was registered in A-03 and A-25 before any run.
- **Not acted on.** The textual anchor stays variance × 50, and nothing is relabelled. Nor does SD × 50 reproduce everything: static stays at 0.34, and the SD of recovery is 2.95.

### D3. Static level: 0.34 or 0.30, against 0.22

- **EVIDENCED.** With C_t = {0} a node's average weight is its weight to node 0. Excluding node 0, trust at round 119 is 0.301 under SD × 50.
- **DERIVED.** Mean disagreement of about 2.93 per crash round over 11 rounds adds about 32 to a pre-crash weight of 4.35. With calm growth afterwards this gives about 38.6, or trust of about 0.29, close to what was observed. Trust of 0.22 needs weight of about 47.7.
- **UNRESOLVED.** Where the extra weight would come from.

### D4. Baseline trust levels are consistently higher here

**HYPOTHESIS, figure-based.** Converting trust to average weight with each method's K:

| Quantity | Paper trust | Implied w̄ | Our trust | Our w̄ | Ratio |
|---|---|---|---|---|---|
| AEWMA, calm | About 0.94 | 0.074 | 0.955 | 0.055 | 1.34 |
| Static, round 75 (excl. node 0) | About 0.85 | 5.12 | 0.871 | 4.35 | 1.18 |
| Static, round 100 (Fig. 3; excl. node 0) | About 0.80 | 7.03 | 0.831 (round 99) | 5.83 | 1.21 |
| Static, after crash, SD × 50 (excl. node 0) | 0.22 | 47.7 | 0.301 | 37.8 | 1.26 |

The paper's implied weights run about 1.2–1.3 times ours. That could reflect a different averaging, membership or disagreement scale. It is a pattern in approximate values, not a measurement. **σ_noise = 0.052 and K are published values and were not changed or tested.**

### D5. E4 regimes

- **EVIDENCED.** The paper's three regimes do not appear under raw β. Under β* the high-β regime holds, and the safe zone does not sit at β* ≈ 1 under the SD reading.
- **EVIDENCED, conditional.** The flags are attackers-only rounds, as in E2, so θ matters. E2's diagnostics (Phase 3) show AEWMA's flags vanish at θ ≥ 5μ_d at β = 1. E4 has no θ factor, so that isn't known across β.
- **HYPOTHESIS.** The paper may use a higher θ or different attacker behaviour, which could remove these failures and leave a different shape. This is untested and would need a new preregistered design.

### D6. Raw β near 1.2

- **DERIVED in Phase 3, confirmed.** Phase 3 calculated that TtD = 1 needs α above about 0.351, or raw β below about 1.19. Observed: TtD 1.00 at β = 1.1, 1.59 ± 0.28 at β = 1.2, and 2.00 at β = 1.3.
- **Not a reproduction.** This value was seen after the fact, the paper states β = 1.0, its SD of 0.28 is below the paper's 0.5, and FPR at 5× SD is 12% against the paper's 0.06%.
- **HYPOTHESIS.** The paper's effective configuration may lie near this threshold. The D4 pattern could contribute, because a larger effective disagreement scale would also shift it. Untested.

### D7. AEWMA flags in the crash

- **EVIDENCED.** α falls to 0.232 under raw β at SD × 50, but disagreement of about 2.93 per round is far larger than the flag threshold of 1.09 on weight, so weight passes it within about two rounds. Reducing α doesn't "freeze" updates at this scale under raw β. Under normalized β, α is 0.016, which does.
- **DERIVED.** So the paper's "effectively freezing reputation updates" fits normalized β, while its recovery time and dip fit raw β. No single β reading fits both.

## 7. Phase 0 hand calculations

Recorded in `PHASE0_AUDIT.md` before any run, as approximations.

| Quantity | Phase 0 | Observed |
|---|---|---|
| AEWMA trust at crash end, raw β, SD × 50 | 0.11 | 0.17 (trough 0.15) |
| AEWMA trust at crash end, other three profiles | 0.66–0.79 | 0.67, 0.77, 0.81 |
| Static trust at round 85, SD × 50 | 0.33 | 0.355 |
| Static trust at round 85, variance × 50 | 0.75 | 0.766 |

These are all near but not exact, as expected from approximations. The 0.81 is slightly outside the stated range.

## 8. Definitions

**FPR (Phase 2 Sec. 6.2).** `ever_pct` (primary, A-14) is honest nodes flagged in any round of the window, over the honest denominator: 20 per run in E3 (no attackers) and 17 per run in E4 (3 active attackers). `end_pct` is flagged at the window's last round. `node_round_pct` is flagged pairs over total pairs. Pre-existing is flagged at s − 1, and fresh is flagged and not pre-existing. Stake loss is reported separately.

**Detection (Sec. 6.1).** Eligible attackers are those not flagged in round 99. Pre-flagged attackers are never counted as TtD = 1. No attacker is pre-flagged or censored in any of the 450 E4 cells, so every run with attackers is complete. Censored attackers would be counted at the 40-round horizon. See the C/P/N and coverage columns in the appendix.

**Recovery eligibility.** All honest nodes are eligible. A run counts as recovered at its first registered crossing. Static's never-recovered runs are counted in the "never" columns and excluded from the mean, so **a mean recovery is defined only for AEWMA**.

## 9. Unresolved assumptions and limitations

| ID | Assumption | Effect seen here |
|---|---|---|
| A-01 | β raw vs normalized | Decisive: E3 recovery 3–5 vs 6–8 rounds; E4 axis meaning; raw-β flags vs none in E3 |
| A-03 | γ on SD vs variance | Decisive: E3 static above or below τ; E4 grids all-zero or not |
| A-04 | θ = 3μ_d, unspecified in the paper, provisional | Decisive for E4 capture under E2's evidence; little effect on E3 |
| A-11 | Synthetic truth | Not a historical-data reproduction |
| A-15 | λ = 1/K, repeated slashing, no removal | Sets all stake figures. **The paper does not specify enough to confirm these stake numbers** |
| A-24, A-25 | T = 140, crash 75–85 inclusive, no attackers | Round-84 end changes little |
| A-26 | Recovery definition | Large effect on SD, smaller on mean |
| A-28 | Highest-ID attackers in E4 | Phase 3 showed this matters; E4 has no identity factor |
| A-30 | Each β reading sweeps its own axis | Paper's axis is labelled only β |

**Limitations:**

- **Not a full reproduction.** Simulation only, with synthetic truth; no Solidity, no authors' code.
- **Phase 5 not run.**
- **The audit and derived tables are project-generated.** No independent reviewer has re-executed them.
- **E4 uses 50 runs per cell, as the paper does.** Near-binary FPR makes cell estimates coarse (steps of 2%), and many cells are compared without multiplicity control.
- **Figure-derived values are approximate,** and D4 depends on them.
- **Single-round reference.** The registered recovery reference is noisy relative to ε (Sec. 6, D1).
- **Stored traces are limited.** E4 has no full traces and E3 has 2 seeds per primary cell. Stored curves cover honest mean trust in E3 only.
- **Unregistered items not tested:** smaller attacks, E3 with attackers, E4 at other θ or event lengths.
- **Further backups deferred by the user.** The Phase 4 archive is on this Mac's disk only, so a disk failure would lose its only byte-identical raw records. The Phase 3 archive also has a copy in iCloud Drive, made before that decision, which macOS reports as uploaded; it has not been downloaded elsewhere to confirm it.

## 10. Evidence

Under `reports/published/phase4_evidence/` (see its `README.md` for hashes and the archive location).

| Item | Path |
|---|---|
| Official tables and manifests, E3 and E4 | `official/` |
| Release, validation, verify and rerun logs; test results | `logs/` |
| DERIVED evidence: per-node recovery, trust curves, capture audit | `derived/` |
| Figures | `figures/` |
| Sample traces | `sample_traces/` |
| Frozen configuration | `frozen_config_hashes.txt` |
| Generators | `reports/published/scripts/phase4_*` |

## Appendix: all E3 and E4 cells

Labels keep their registered meaning. Only PRIMARY-BY-PROVENANCE cells are primary in E3. E4's labels are E4-GRID, E4-DETECTION and E4-STATIC-REFERENCE. DIAGNOSTIC cells are **not the paper's defined configuration**. The official CSVs hold every column.

#### E3: PRIMARY-BY-PROVENANCE (6 cells)

| Cell | Label | Method | γ reading | Change | Recovery ± SD | 95% CI | Rec/never | Sustained ± SD | Traj. | Nodes ≤3 % | ≤5 % | ≤10 % | Never | FPR ever % ± SD | 95% CI | Flag/denom | Node-round % | Min trust | Stake end % | Stake 139 % | Trust back, stake not | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E3-c5ab4e42f9 | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA raw β | SD | – | 4.76 ± 2.95 | [4.17, 5.35] | 100 / 0 | 6.19 ± 3.79 | 4 | 15.6 | 76.0 | 95.2 | 18 | 97.35 ± 2.51 | [96.85, 97.85] | 1947/2000 | 77.873 | 0.027 | 96.74 | 96.74 | 19.30 | 0/100 |
| E3-9598282076 | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA normalized β | SD | – | 7.78 ± 2.42 | [7.30, 8.26] | 100 / 0 | 8.28 ± 3.38 | 7 | 0.6 | 10.9 | 89.0 | 2 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.556 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-6a4b92eb9f | PRIMARY-BY-PROVENANCE;CROSS-READING | Static | SD | – | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 81.95 ± 12.93 | [79.38, 84.52] | 1639/2000 | 25.873 | 0.214 | 74.87 | 89.90 | 0.00 | 100/100 |
| E3-08b8edf6bd | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA raw β | variance | – | 3.14 ± 2.54 | [2.64, 3.64] | 100 / 0 | 4.32 ± 3.72 | 3 | 65.5 | 86.7 | 95.5 | 16 | 0.25 ± 1.10 | [0.03, 0.47] | 5/2000 | 0.023 | 0.467 | 0.15 | 0.15 | 0.05 | 0/100 |
| E3-82124cd3d3 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA normalized β | variance | – | 6.49 ± 2.27 | [6.04, 6.94] | 100 / 0 | 6.93 ± 3.48 | 6 | 2.2 | 40.1 | 93.4 | 2 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.722 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-c083c56f82 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | Static | variance | – | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.710 | 0.00 | 0.00 | 0.00 | 100/100 |

#### E3: SENSITIVITY (20 cells)

| Cell | Label | Method | γ reading | Change | Recovery ± SD | 95% CI | Rec/never | Sustained ± SD | Traj. | Nodes ≤3 % | ≤5 % | ≤10 % | Never | FPR ever % ± SD | 95% CI | Flag/denom | Node-round % | Min trust | Stake end % | Stake 139 % | Trust back, stake not | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E3-ca66279e6e | SENSITIVITY;CROSS-READING | AEWMA raw β | SD | λ = 1 | 4.76 ± 2.95 | [4.17, 5.35] | 100 / 0 | 6.19 ± 3.79 | 4 | 15.6 | 76.0 | 95.2 | 18 | 97.35 ± 2.51 | [96.85, 97.85] | 1947/2000 | 77.873 | 0.027 | 96.87 | 96.87 | 19.30 | 0/100 |
| E3-4e37358429 | SENSITIVITY;CROSS-READING | AEWMA raw β | SD | slash once | 4.76 ± 2.95 | [4.17, 5.35] | 100 / 0 | 6.19 ± 3.79 | 4 | 15.6 | 76.0 | 95.2 | 18 | 97.35 ± 2.51 | [96.85, 97.85] | 1947/2000 | 77.873 | 0.027 | 70.65 | 70.65 | 19.30 | 0/100 |
| E3-586a8e310b | SENSITIVITY;CROSS-READING | AEWMA raw β | SD | crash 75–84 | 4.55 ± 2.48 | [4.06, 5.04] | 100 / 0 | 5.84 ± 3.60 | 4 | 17.5 | 75.1 | 94.8 | 15 | 97.30 ± 2.60 | [96.78, 97.82] | 1946/2000 | 76.215 | 0.029 | 96.67 | 96.67 | 19.32 | 0/100 |
| E3-265916bc0e | SENSITIVITY;CROSS-READING | AEWMA normalized β | SD | λ = 1 | 7.78 ± 2.42 | [7.30, 8.26] | 100 / 0 | 8.28 ± 3.38 | 7 | 0.6 | 10.9 | 89.0 | 2 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.556 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-78d98b053f | SENSITIVITY;CROSS-READING | AEWMA normalized β | SD | slash once | 7.78 ± 2.42 | [7.30, 8.26] | 100 / 0 | 8.28 ± 3.38 | 7 | 0.6 | 10.9 | 89.0 | 2 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.556 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-9490078394 | SENSITIVITY;CROSS-READING | AEWMA normalized β | SD | crash 75–84 | 7.56 ± 2.27 | [7.11, 8.01] | 100 / 0 | 7.97 ± 3.46 | 7 | 1.4 | 14.2 | 90.6 | 2 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.577 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-bf73a1fe05 | SENSITIVITY;CROSS-READING | AEWMA normalized β | SD | trial-prefix σ_normal | 7.86 ± 2.41 | [7.38, 8.34] | 100 / 0 | 8.42 ± 3.42 | 7 | 0.6 | 10.8 | 88.8 | 1 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.560 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-af04943df1 | SENSITIVITY;CROSS-READING | Static | SD | λ = 1 | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 81.95 ± 12.93 | [79.38, 84.52] | 1639/2000 | 25.873 | 0.214 | 81.95 | 89.95 | 0.00 | 100/100 |
| E3-4ea67b12a7 | SENSITIVITY;CROSS-READING | Static | SD | slash once | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 81.95 ± 12.93 | [79.38, 84.52] | 1639/2000 | 25.873 | 0.214 | 51.36 | 56.16 | 0.00 | 100/100 |
| E3-15725e7c52 | SENSITIVITY;CROSS-READING | Static | SD | crash 75–84 | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 70.25 ± 18.11 | [66.66, 73.84] | 1405/2000 | 20.265 | 0.237 | 61.96 | 83.54 | 0.00 | 100/100 |
| E3-dcdbffd2bf | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | variance | λ = 1 | 3.14 ± 2.54 | [2.64, 3.64] | 100 / 0 | 4.32 ± 3.72 | 3 | 65.5 | 86.7 | 95.5 | 16 | 0.25 ± 1.10 | [0.03, 0.47] | 5/2000 | 0.023 | 0.467 | 0.17 | 0.17 | 0.05 | 0/100 |
| E3-69e5b70e93 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | variance | slash once | 3.14 ± 2.54 | [2.64, 3.64] | 100 / 0 | 4.32 ± 3.72 | 3 | 65.5 | 86.7 | 95.5 | 16 | 0.25 ± 1.10 | [0.03, 0.47] | 5/2000 | 0.023 | 0.467 | 0.15 | 0.15 | 0.05 | 0/100 |
| E3-6f36378870 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | variance | crash 75–84 | 3.38 ± 2.84 | [2.82, 3.94] | 100 / 0 | 4.56 ± 3.84 | 3 | 65.0 | 87.5 | 96.1 | 14 | 0.20 ± 0.98 | [0.00, 0.40] | 4/2000 | 0.020 | 0.471 | 0.12 | 0.12 | 0.04 | 0/100 |
| E3-cfd53b6daa | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | variance | λ = 1 | 6.49 ± 2.27 | [6.04, 6.94] | 100 / 0 | 6.93 ± 3.48 | 6 | 2.2 | 40.1 | 93.4 | 2 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.722 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-eb3b3fd0d3 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | variance | slash once | 6.49 ± 2.27 | [6.04, 6.94] | 100 / 0 | 6.93 ± 3.48 | 6 | 2.2 | 40.1 | 93.4 | 2 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.722 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-154135bf58 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | variance | crash 75–84 | 6.51 ± 2.46 | [6.02, 7.00] | 100 / 0 | 6.80 ± 3.40 | 6 | 3.0 | 41.9 | 93.8 | 0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.731 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-583516b58d | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | variance | trial-prefix σ_normal | 6.54 ± 2.29 | [6.08, 7.00] | 100 / 0 | 7.01 ± 3.61 | 6 | 2.1 | 39.7 | 93.3 | 2 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.723 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-d69dff4675 | SENSITIVITY;TEXTUAL-ANCHOR | Static | variance | λ = 1 | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.710 | 0.00 | 0.00 | 0.00 | 100/100 |
| E3-637ab70ddb | SENSITIVITY;TEXTUAL-ANCHOR | Static | variance | slash once | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.710 | 0.00 | 0.00 | 0.00 | 100/100 |
| E3-beac4e6cfb | SENSITIVITY;TEXTUAL-ANCHOR | Static | variance | crash 75–84 | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.721 | 0.00 | 0.00 | 0.00 | 100/100 |

#### E3: DIAGNOSTIC (24 cells)

| Cell | Label | Method | γ reading | Change | Recovery ± SD | 95% CI | Rec/never | Sustained ± SD | Traj. | Nodes ≤3 % | ≤5 % | ≤10 % | Never | FPR ever % ± SD | 95% CI | Flag/denom | Node-round % | Min trust | Stake end % | Stake 139 % | Trust back, stake not | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E3-96e905436b | DIAGNOSTIC | AEWMA raw β | SD | θ = 2μ_d | 4.54 ± 2.38 | [4.07, 5.01] | 100 / 0 | 5.45 ± 3.92 | 4 | 19.6 | 72.5 | 91.9 | 19 | 96.50 ± 2.30 | [96.04, 96.96] | 1930/2000 | 78.436 | 0.027 | 96.06 | 96.06 | 19.12 | 0/100 |
| E3-dc05f73054 | DIAGNOSTIC | AEWMA raw β | SD | θ = 5μ_d | 4.92 ± 3.01 | [4.32, 5.52] | 100 / 0 | 6.96 ± 4.93 | 4 | 12.7 | 72.9 | 93.8 | 15 | 97.85 ± 2.49 | [97.36, 98.34] | 1957/2000 | 76.891 | 0.027 | 97.35 | 97.35 | 19.42 | 0/100 |
| E3-4a23626ba3 | DIAGNOSTIC | AEWMA raw β | SD | θ = 10μ_d | 4.92 ± 3.01 | [4.32, 5.52] | 100 / 0 | 6.96 ± 4.93 | 4 | 12.6 | 72.8 | 93.8 | 15 | 99.20 ± 1.84 | [98.83, 99.57] | 1984/2000 | 74.977 | 0.027 | 98.88 | 98.88 | 19.69 | 0/100 |
| E3-03c01def00 | DIAGNOSTIC | AEWMA normalized β | SD | θ = 2μ_d | 7.38 ± 1.41 | [7.10, 7.66] | 100 / 0 | 7.74 ± 2.74 | 7 | 8.5 | 24.2 | 91.0 | 4 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.557 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-628f7e4713 | DIAGNOSTIC | AEWMA normalized β | SD | θ = 5μ_d | 7.78 ± 2.42 | [7.30, 8.26] | 100 / 0 | 8.28 ± 3.38 | 7 | 0.0 | 10.4 | 89.0 | 3 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.577 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-9217e38298 | DIAGNOSTIC | AEWMA normalized β | SD | θ = 10μ_d | 7.78 ± 2.42 | [7.30, 8.26] | 100 / 0 | 8.28 ± 3.38 | 7 | 0.0 | 10.4 | 89.0 | 3 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.597 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-5c098c8cdc | DIAGNOSTIC | Static | SD | θ = 2μ_d | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 81.95 ± 12.93 | [79.38, 84.52] | 1639/2000 | 25.873 | 0.214 | 74.87 | 89.90 | 0.00 | 100/100 |
| E3-3eabba7dc3 | DIAGNOSTIC | Static | SD | θ = 5μ_d | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 81.95 ± 12.93 | [79.38, 84.52] | 1639/2000 | 25.873 | 0.214 | 74.87 | 89.90 | 0.00 | 100/100 |
| E3-72c82d548b | DIAGNOSTIC | Static | SD | θ = 10μ_d | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 81.95 ± 12.93 | [79.38, 84.52] | 1639/2000 | 25.873 | 0.214 | 74.87 | 89.90 | 0.00 | 100/100 |
| E3-c69f6c7763 | DIAGNOSTIC | Static | SD | θ k_scaled | – | – | 0 / 100 | – | – | 0.0 | 0.0 | 0.0 | 2000 | 81.95 ± 12.93 | [79.38, 84.52] | 1639/2000 | 25.873 | 0.214 | 74.87 | 89.90 | 0.00 | 0/100 |
| E3-cc662a4ce3 | DIAGNOSTIC | Static | SD | θ horizon_scaled | – | – | 0 / 100 | – | – | 0.0 | 0.0 | 0.0 | 2000 | 84.50 ± 13.68 | [81.79, 87.21] | 1690/2000 | 21.982 | 0.214 | 76.33 | 95.44 | 0.00 | 0/100 |
| E3-dd7b1cdfb3 | DIAGNOSTIC | Static time-averaged | SD | – | – | – | 0 / 100 | – | – | 0.0 | 0.0 | 0.0 | 1992 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.619 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-08e884bfc0 | DIAGNOSTIC | AEWMA raw β | variance | θ = 2μ_d | 3.10 ± 2.56 | [2.59, 3.61] | 100 / 0 | 3.59 ± 2.88 | 3 | 63.0 | 83.0 | 93.2 | 21 | 0.40 ± 1.54 | [0.09, 0.71] | 8/2000 | 0.036 | 0.460 | 0.25 | 0.25 | 0.08 | 0/100 |
| E3-48e9a48c12 | DIAGNOSTIC | AEWMA raw β | variance | θ = 5μ_d | 3.28 ± 2.57 | [2.77, 3.79] | 100 / 0 | 5.46 ± 5.21 | 3 | 61.5 | 84.0 | 94.3 | 10 | 0.10 ± 0.70 | [-0.04, 0.24] | 2/2000 | 0.009 | 0.478 | 0.06 | 0.06 | 0.02 | 0/100 |
| E3-1d9629e4fd | DIAGNOSTIC | AEWMA raw β | variance | θ = 10μ_d | 3.28 ± 2.57 | [2.77, 3.79] | 100 / 0 | 5.46 ± 5.21 | 3 | 61.3 | 83.8 | 94.2 | 9 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.495 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-40c128cdd7 | DIAGNOSTIC | AEWMA normalized β | variance | θ = 2μ_d | 6.21 ± 1.55 | [5.90, 6.52] | 100 / 0 | 6.58 ± 2.96 | 6 | 16.0 | 51.4 | 94.0 | 6 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.703 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-d7a414cfc1 | DIAGNOSTIC | AEWMA normalized β | variance | θ = 5μ_d | 6.49 ± 2.27 | [6.04, 6.94] | 100 / 0 | 6.93 ± 3.48 | 6 | 2.0 | 39.9 | 93.4 | 2 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.734 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-bf20228a2a | DIAGNOSTIC | AEWMA normalized β | variance | θ = 10μ_d | 6.49 ± 2.27 | [6.04, 6.94] | 100 / 0 | 6.93 ± 3.48 | 6 | 2.0 | 39.9 | 93.4 | 2 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.743 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-3fc881136e | DIAGNOSTIC | Static | variance | θ = 2μ_d | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.710 | 0.00 | 0.00 | 0.00 | 100/100 |
| E3-21f3f0f552 | DIAGNOSTIC | Static | variance | θ = 5μ_d | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.710 | 0.00 | 0.00 | 0.00 | 100/100 |
| E3-ea3ab59143 | DIAGNOSTIC | Static | variance | θ = 10μ_d | – | – | 0 / 100 | – | – | 5.0 | 5.0 | 5.0 | 1900 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.710 | 0.00 | 0.00 | 0.00 | 100/100 |
| E3-d85de3050c | DIAGNOSTIC | Static | variance | θ k_scaled | – | – | 0 / 100 | – | – | 0.0 | 0.0 | 0.0 | 2000 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.710 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-b8b40adec0 | DIAGNOSTIC | Static | variance | θ horizon_scaled | – | – | 0 / 100 | – | – | 0.0 | 0.0 | 0.0 | 2000 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.738 | 0.00 | 0.00 | 0.00 | 0/100 |
| E3-4492e1a0ee | DIAGNOSTIC | Static time-averaged | variance | – | – | – | 0 / 100 | – | – | 0.0 | 0.0 | 0.0 | 2000 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.000 | 0.911 | 0.00 | 0.00 | 0.00 | 0/100 |

#### E4: AEWMA grid (400 cells)

| Cell | Method | γ reading | β value | γ | TtD ± SD | 95% CI | C/P/N | Cov % | FPR ever % ± SD | 95% CI | Flag/denom | End % | Node-round % | Pre-exist | Stake lost % | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E4-28701bc8d6 | AEWMA raw β | std | 0.1 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b3e405133c | AEWMA raw β | std | 0.2 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-45aa667364 | AEWMA raw β | std | 0.3 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8b92586826 | AEWMA raw β | std | 0.4 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3afa8e7b7d | AEWMA raw β | std | 0.5 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-47f1ef4e4c | AEWMA raw β | std | 0.6 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-0cd271f575 | AEWMA raw β | std | 0.7 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1d88ae429c | AEWMA raw β | std | 0.8 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-860e15014c | AEWMA raw β | std | 0.9 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d10a10d034 | AEWMA raw β | std | 1.0 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5dca9c1429 | AEWMA raw β | std | 1.1 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5e8df5fcfc | AEWMA raw β | std | 1.2 | 1 | 1.587 ± 0.282 | [1.506, 1.667] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-745f0ef1b6 | AEWMA raw β | std | 1.3 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f3a721f672 | AEWMA raw β | std | 1.4 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-0cc1b1633d | AEWMA raw β | std | 1.5 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-77494a070d | AEWMA raw β | std | 1.6 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-88d5661208 | AEWMA raw β | std | 1.7 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-80ba6655ae | AEWMA raw β | std | 1.8 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8005e029af | AEWMA raw β | std | 1.9 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-154609ef76 | AEWMA raw β | std | 2.0 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-51d90e608e | AEWMA normalized β | std | 0.1 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4596a0beda | AEWMA normalized β | std | 0.2 | 1 | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5ab0da45bc | AEWMA normalized β | std | 0.3 | 1 | 4.000 ± 0.000 | [4.000, 4.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-efa90a58c1 | AEWMA normalized β | std | 0.4 | 1 | 5.033 ± 0.101 | [5.005, 5.062] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-250d4350da | AEWMA normalized β | std | 0.5 | 1 | 6.840 ± 0.181 | [6.789, 6.891] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-533f2bfee7 | AEWMA normalized β | std | 0.6 | 1 | 7.993 ± 0.047 | [7.980, 8.007] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-45dcfd2baa | AEWMA normalized β | std | 0.7 | 1 | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-28f3d01bbe | AEWMA normalized β | std | 0.8 | 1 | 10.000 ± 0.000 | [10.000, 10.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f72f89257f | AEWMA normalized β | std | 0.9 | 1 | 11.000 ± 0.000 | [11.000, 11.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8b5811bd90 | AEWMA normalized β | std | 1.0 | 1 | 12.033 ± 0.101 | [12.005, 12.062] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6c1efff40c | AEWMA normalized β | std | 1.1 | 1 | 13.507 ± 0.288 | [13.425, 13.588] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-75d3edb623 | AEWMA normalized β | std | 1.2 | 1 | 14.833 ± 0.181 | [14.782, 14.885] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-eb816abe3c | AEWMA normalized β | std | 1.3 | 1 | 15.980 ± 0.080 | [15.957, 16.003] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-364cd5810a | AEWMA normalized β | std | 1.4 | 1 | 17.000 ± 0.000 | [17.000, 17.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2148eac42c | AEWMA normalized β | std | 1.5 | 1 | 18.000 ± 0.000 | [18.000, 18.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f8b1b844c3 | AEWMA normalized β | std | 1.6 | 1 | 19.007 ± 0.047 | [18.993, 19.020] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d95ea94f8c | AEWMA normalized β | std | 1.7 | 1 | 20.273 ± 0.258 | [20.200, 20.347] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4465616e52 | AEWMA normalized β | std | 1.8 | 1 | 21.660 ± 0.282 | [21.580, 21.740] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b2d9afb78a | AEWMA normalized β | std | 1.9 | 1 | 22.853 ± 0.180 | [22.802, 22.905] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f61b77e9f4 | AEWMA normalized β | std | 2.0 | 1 | 23.967 ± 0.101 | [23.938, 23.995] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-382be78d50 | AEWMA raw β | std | 0.1 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2e7bfe11e1 | AEWMA raw β | std | 0.2 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-589a8ca75b | AEWMA raw β | std | 0.3 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b1758c6a17 | AEWMA raw β | std | 0.4 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d585c1da3e | AEWMA raw β | std | 0.5 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-df6dedb51a | AEWMA raw β | std | 0.6 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-74dc7fd764 | AEWMA raw β | std | 0.7 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6f15fcf3b0 | AEWMA raw β | std | 0.8 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3da4ac12b4 | AEWMA raw β | std | 0.9 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d6438f8aa9 | AEWMA raw β | std | 1.0 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3987b82371 | AEWMA raw β | std | 1.1 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-38201a0328 | AEWMA raw β | std | 1.2 | 2 | 1.620 ± 0.278 | [1.541, 1.699] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ff82de48c3 | AEWMA raw β | std | 1.3 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-24a4479e54 | AEWMA raw β | std | 1.4 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-de7844bc8f | AEWMA raw β | std | 1.5 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9b430ff467 | AEWMA raw β | std | 1.6 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f95fb1e47f | AEWMA raw β | std | 1.7 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f354250c61 | AEWMA raw β | std | 1.8 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-96c99950d4 | AEWMA raw β | std | 1.9 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2069689be1 | AEWMA raw β | std | 2.0 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-cdcadad9a5 | AEWMA normalized β | std | 0.1 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9a2a407fd1 | AEWMA normalized β | std | 0.2 | 2 | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-02cf31a931 | AEWMA normalized β | std | 0.3 | 2 | 4.000 ± 0.000 | [4.000, 4.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-264ab7cb30 | AEWMA normalized β | std | 0.4 | 2 | 5.107 ± 0.184 | [5.054, 5.159] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ac7649f3f0 | AEWMA normalized β | std | 0.5 | 2 | 6.887 ± 0.173 | [6.837, 6.936] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-290ebbcd46 | AEWMA normalized β | std | 0.6 | 2 | 8.000 ± 0.000 | [8.000, 8.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9a5b260873 | AEWMA normalized β | std | 0.7 | 2 | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c97954fff3 | AEWMA normalized β | std | 0.8 | 2 | 10.000 ± 0.000 | [10.000, 10.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a7f0569e71 | AEWMA normalized β | std | 0.9 | 2 | 11.000 ± 0.000 | [11.000, 11.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3c8ebefd76 | AEWMA normalized β | std | 1.0 | 2 | 12.093 ± 0.191 | [12.039, 12.148] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e8fe2838e7 | AEWMA normalized β | std | 1.1 | 2 | 13.620 ± 0.286 | [13.539, 13.701] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4d6cbddf31 | AEWMA normalized β | std | 1.2 | 2 | 14.893 ± 0.171 | [14.845, 14.942] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9a99f0f31b | AEWMA normalized β | std | 1.3 | 2 | 15.993 ± 0.047 | [15.980, 16.007] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e7b68d285c | AEWMA normalized β | std | 1.4 | 2 | 17.000 ± 0.000 | [17.000, 17.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-94214bf710 | AEWMA normalized β | std | 1.5 | 2 | 18.000 ± 0.000 | [18.000, 18.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-fd34067f67 | AEWMA normalized β | std | 1.6 | 2 | 19.060 ± 0.161 | [19.014, 19.106] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9fb91fe268 | AEWMA normalized β | std | 1.7 | 2 | 20.420 ± 0.284 | [20.339, 20.501] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-39c2678f4f | AEWMA normalized β | std | 1.8 | 2 | 21.780 ± 0.209 | [21.721, 21.839] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-377f1cb240 | AEWMA normalized β | std | 1.9 | 2 | 22.927 ± 0.155 | [22.883, 22.971] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7c8dd3a583 | AEWMA normalized β | std | 2.0 | 2 | 23.987 ± 0.066 | [23.968, 24.005] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-943c6ffb7a | AEWMA raw β | std | 0.1 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1a9e3aeba4 | AEWMA raw β | std | 0.2 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-da12c24583 | AEWMA raw β | std | 0.3 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-12561235f9 | AEWMA raw β | std | 0.4 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e65913ad4b | AEWMA raw β | std | 0.5 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b30253f0cd | AEWMA raw β | std | 0.6 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6f717dfd02 | AEWMA raw β | std | 0.7 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9ec529ee65 | AEWMA raw β | std | 0.8 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ce69f1a1db | AEWMA raw β | std | 0.9 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-11a762232d | AEWMA raw β | std | 1.0 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7cbb72971e | AEWMA raw β | std | 1.1 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7895c2ac5b | AEWMA raw β | std | 1.2 | 3 | 1.680 ± 0.323 | [1.588, 1.772] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-dcda9c23de | AEWMA raw β | std | 1.3 | 3 | 1.993 ± 0.047 | [1.980, 2.007] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-466f8c5412 | AEWMA raw β | std | 1.4 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-945b65a571 | AEWMA raw β | std | 1.5 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5e73aed54f | AEWMA raw β | std | 1.6 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-38fc25aeed | AEWMA raw β | std | 1.7 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-21744f5127 | AEWMA raw β | std | 1.8 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-cb7521049c | AEWMA raw β | std | 1.9 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-677beb2ca9 | AEWMA raw β | std | 2.0 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d747786555 | AEWMA normalized β | std | 0.1 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e96c1286d6 | AEWMA normalized β | std | 0.2 | 3 | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-63bfedec11 | AEWMA normalized β | std | 0.3 | 3 | 4.000 ± 0.000 | [4.000, 4.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-638d9982c0 | AEWMA normalized β | std | 0.4 | 3 | 5.293 ± 0.306 | [5.206, 5.380] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7a418dbfb5 | AEWMA normalized β | std | 0.5 | 3 | 6.933 ± 0.135 | [6.895, 6.972] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-25b3f45144 | AEWMA normalized β | std | 0.6 | 3 | 8.000 ± 0.000 | [8.000, 8.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-82f29e7846 | AEWMA normalized β | std | 0.7 | 3 | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3a467b2851 | AEWMA normalized β | std | 0.8 | 3 | 10.000 ± 0.000 | [10.000, 10.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b53fe14391 | AEWMA normalized β | std | 0.9 | 3 | 11.000 ± 0.000 | [11.000, 11.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-be6dcad45d | AEWMA normalized β | std | 1.0 | 3 | 12.267 ± 0.294 | [12.183, 12.350] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a2374d4306 | AEWMA normalized β | std | 1.1 | 3 | 13.760 ± 0.224 | [13.696, 13.824] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-052fff8e32 | AEWMA normalized β | std | 1.2 | 3 | 14.960 ± 0.109 | [14.929, 14.991] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-cc37407202 | AEWMA normalized β | std | 1.3 | 3 | 16.000 ± 0.000 | [16.000, 16.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-52ded3f288 | AEWMA normalized β | std | 1.4 | 3 | 17.000 ± 0.000 | [17.000, 17.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1b53e71dab | AEWMA normalized β | std | 1.5 | 3 | 18.000 ± 0.000 | [18.000, 18.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2200c99b88 | AEWMA normalized β | std | 1.6 | 3 | 19.220 ± 0.239 | [19.152, 19.288] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-52106e75eb | AEWMA normalized β | std | 1.7 | 3 | 20.653 ± 0.277 | [20.575, 20.732] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e30c3f145a | AEWMA normalized β | std | 1.8 | 3 | 21.867 ± 0.178 | [21.816, 21.917] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-bb1531826b | AEWMA normalized β | std | 1.9 | 3 | 22.980 ± 0.080 | [22.957, 23.003] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d52b76cc66 | AEWMA normalized β | std | 2.0 | 3 | 24.000 ± 0.000 | [24.000, 24.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e67a4e6eb7 | AEWMA raw β | std | 0.1 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e4295795d3 | AEWMA raw β | std | 0.2 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2740cb51aa | AEWMA raw β | std | 0.3 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-bef6e5f65d | AEWMA raw β | std | 0.4 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-725732a106 | AEWMA raw β | std | 0.5 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5954b2b151 | AEWMA raw β | std | 0.6 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a043a1ca55 | AEWMA raw β | std | 0.7 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5be6f28b17 | AEWMA raw β | std | 0.8 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9332019197 | AEWMA raw β | std | 0.9 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4821a2940b | AEWMA raw β | std | 1.0 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-939b03e928 | AEWMA raw β | std | 1.1 | 4 | 1.053 ± 0.206 | [0.995, 1.112] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6b654fce4e | AEWMA raw β | std | 1.2 | 4 | 1.627 ± 0.445 | [1.500, 1.753] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-573d488966 | AEWMA raw β | std | 1.3 | 4 | 1.960 ± 0.145 | [1.919, 2.001] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1146ca45de | AEWMA raw β | std | 1.4 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-096de984e9 | AEWMA raw β | std | 1.5 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-341501c7f2 | AEWMA raw β | std | 1.6 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b2533f4cd4 | AEWMA raw β | std | 1.7 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7b8cfb0ccb | AEWMA raw β | std | 1.8 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-838039b311 | AEWMA raw β | std | 1.9 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3d49cbcd1a | AEWMA raw β | std | 2.0 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d3fd8c98cc | AEWMA normalized β | std | 0.1 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-bb3349102c | AEWMA normalized β | std | 0.2 | 4 | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 4.00 ± 19.79 | [-1.63, 9.63] | 34/850 | 2.00 | 0.250 | 0 | 3.84 | 0/50 |
| E4-9f618d5026 | AEWMA normalized β | std | 0.3 | 4 | 4.000 ± 0.000 | [4.000, 4.000] | 50/0/0 | 100.0 | 18.00 ± 38.81 | [6.97, 29.03] | 153/850 | 6.00 | 1.000 | 0 | 17.08 | 0/50 |
| E4-6f5257927a | AEWMA normalized β | std | 0.4 | 4 | 5.493 ± 0.345 | [5.395, 5.591] | 50/0/0 | 100.0 | 14.00 ± 35.05 | [4.04, 23.96] | 119/850 | 6.00 | 0.800 | 0 | 13.08 | 0/50 |
| E4-faf4104619 | AEWMA normalized β | std | 0.5 | 4 | 6.953 ± 0.117 | [6.920, 6.987] | 50/0/0 | 100.0 | 10.00 ± 30.30 | [1.39, 18.61] | 85/850 | 4.00 | 0.500 | 0 | 9.23 | 0/50 |
| E4-ae86ea7038 | AEWMA normalized β | std | 0.6 | 4 | 8.000 ± 0.000 | [8.000, 8.000] | 50/0/0 | 100.0 | 4.00 ± 19.79 | [-1.63, 9.63] | 34/850 | 4.00 | 0.200 | 0 | 3.80 | 0/50 |
| E4-bff85ab178 | AEWMA normalized β | std | 0.7 | 4 | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 4.00 ± 19.79 | [-1.63, 9.63] | 34/850 | 2.00 | 0.100 | 0 | 3.55 | 0/50 |
| E4-3f0cf3f500 | AEWMA normalized β | std | 0.8 | 4 | 10.000 ± 0.000 | [10.000, 10.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6cf9dad07e | AEWMA normalized β | std | 0.9 | 4 | 11.047 ± 0.165 | [11.000, 11.094] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5982197a39 | AEWMA normalized β | std | 1.0 | 4 | 12.520 ± 0.295 | [12.436, 12.604] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f50e9a5a3d | AEWMA normalized β | std | 1.1 | 4 | 13.893 ± 0.171 | [13.845, 13.942] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-50084ff5ff | AEWMA normalized β | std | 1.2 | 4 | 14.987 ± 0.066 | [14.968, 15.005] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-31ff0dd192 | AEWMA normalized β | std | 1.3 | 4 | 16.000 ± 0.000 | [16.000, 16.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-67c8ca0c72 | AEWMA normalized β | std | 1.4 | 4 | 17.000 ± 0.000 | [17.000, 17.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-518e67ac70 | AEWMA normalized β | std | 1.5 | 4 | 18.133 ± 0.223 | [18.070, 18.197] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-83c41601b5 | AEWMA normalized β | std | 1.6 | 4 | 19.573 ± 0.286 | [19.492, 19.655] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-bc0b3aaa10 | AEWMA normalized β | std | 1.7 | 4 | 20.853 ± 0.192 | [20.799, 20.908] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-89a93606ef | AEWMA normalized β | std | 1.8 | 4 | 21.960 ± 0.128 | [21.923, 21.997] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-cabd7844d3 | AEWMA normalized β | std | 1.9 | 4 | 23.000 ± 0.000 | [23.000, 23.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4945d04ed7 | AEWMA normalized β | std | 2.0 | 4 | 24.013 ± 0.066 | [23.995, 24.032] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2307cc3826 | AEWMA raw β | std | 0.1 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b705be0b7d | AEWMA raw β | std | 0.2 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-dbc571ba5a | AEWMA raw β | std | 0.3 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f007bbf1e3 | AEWMA raw β | std | 0.4 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-81afb94064 | AEWMA raw β | std | 0.5 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-49916ab232 | AEWMA raw β | std | 0.6 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c72ef7c827 | AEWMA raw β | std | 0.7 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-86e9c9104a | AEWMA raw β | std | 0.8 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e784b16abe | AEWMA raw β | std | 0.9 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a079f14d3d | AEWMA raw β | std | 1.0 | 5 | 1.007 ± 0.047 | [0.993, 1.020] | 50/0/0 | 100.0 | 2.00 ± 14.14 | [-2.02, 6.02] | 17/850 | 2.00 | 0.050 | 0 | 1.84 | 0/50 |
| E4-90ea276177 | AEWMA raw β | std | 1.1 | 5 | 1.167 ± 0.345 | [1.069, 1.265] | 50/0/0 | 100.0 | 4.00 ± 19.79 | [-1.63, 9.63] | 34/850 | 2.00 | 0.100 | 0 | 3.66 | 0/50 |
| E4-396df878a3 | AEWMA raw β | std | 1.2 | 5 | 1.573 ± 0.437 | [1.449, 1.697] | 50/0/0 | 100.0 | 12.00 ± 32.83 | [2.67, 21.33] | 102/850 | 4.00 | 0.350 | 0 | 11.16 | 0/50 |
| E4-6a074036c0 | AEWMA raw β | std | 1.3 | 5 | 1.927 ± 0.169 | [1.879, 1.975] | 50/0/0 | 100.0 | 14.00 ± 35.05 | [4.04, 23.96] | 119/850 | 4.00 | 0.500 | 0 | 13.29 | 0/50 |
| E4-7405db03b2 | AEWMA raw β | std | 1.4 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 18.00 ± 38.81 | [6.97, 29.03] | 153/850 | 4.00 | 0.750 | 0 | 17.13 | 0/50 |
| E4-35023eee0a | AEWMA raw β | std | 1.5 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 24.00 ± 43.14 | [11.74, 36.26] | 204/850 | 4.00 | 1.000 | 0 | 22.83 | 0/50 |
| E4-fe2f6db6cc | AEWMA raw β | std | 1.6 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 38.00 ± 49.03 | [24.07, 51.93] | 323/850 | 6.00 | 1.650 | 0 | 36.16 | 0/50 |
| E4-36dc572f24 | AEWMA raw β | std | 1.7 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 50.00 ± 50.51 | [35.65, 64.35] | 425/850 | 6.00 | 2.550 | 0 | 47.80 | 0/50 |
| E4-c9365aae76 | AEWMA raw β | std | 1.8 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 56.00 ± 50.14 | [41.75, 70.25] | 476/850 | 6.00 | 3.050 | 0 | 53.62 | 0/50 |
| E4-11aeef3d3b | AEWMA raw β | std | 1.9 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 64.00 ± 48.49 | [50.22, 77.78] | 544/850 | 6.00 | 4.000 | 0 | 61.59 | 0/50 |
| E4-d4ee92ab3d | AEWMA raw β | std | 2.0 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 68.00 ± 47.12 | [54.61, 81.39] | 578/850 | 6.00 | 4.750 | 0 | 65.62 | 0/50 |
| E4-59c1fd3fb3 | AEWMA normalized β | std | 0.1 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 68.00 ± 47.12 | [54.61, 81.39] | 578/850 | 6.00 | 4.650 | 0 | 65.62 | 0/50 |
| E4-44e1b2e5bb | AEWMA normalized β | std | 0.2 | 5 | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 100.00 ± 0.00 | [100.00, 100.00] | 850/850 | 58.00 | 30.150 | 0 | 99.99 | 0/50 |
| E4-fb9ed91bea | AEWMA normalized β | std | 0.3 | 5 | 4.053 ± 0.170 | [4.005, 4.102] | 50/0/0 | 100.0 | 100.00 ± 0.00 | [100.00, 100.00] | 850/850 | 82.00 | 41.250 | 0 | 99.99 | 0/50 |
| E4-9c074e2c25 | AEWMA normalized β | std | 0.4 | 5 | 5.667 ± 0.309 | [5.579, 5.754] | 50/0/0 | 100.0 | 100.00 ± 0.00 | [100.00, 100.00] | 850/850 | 94.00 | 40.150 | 0 | 100.00 | 0/50 |
| E4-08ca216a86 | AEWMA normalized β | std | 0.5 | 5 | 6.973 ± 0.091 | [6.947, 6.999] | 50/0/0 | 100.0 | 100.00 ± 0.00 | [100.00, 100.00] | 850/850 | 96.00 | 34.800 | 0 | 99.98 | 0/50 |
| E4-ccd998d943 | AEWMA normalized β | std | 0.6 | 5 | 8.000 ± 0.000 | [8.000, 8.000] | 50/0/0 | 100.0 | 98.00 ± 14.14 | [93.98, 102.02] | 833/850 | 94.00 | 29.100 | 0 | 98.00 | 0/50 |
| E4-60d96c9356 | AEWMA normalized β | std | 0.7 | 5 | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 98.00 ± 14.14 | [93.98, 102.02] | 833/850 | 92.00 | 23.250 | 0 | 97.63 | 0/50 |
| E4-81418cbf3b | AEWMA normalized β | std | 0.8 | 5 | 10.033 ± 0.154 | [9.989, 10.077] | 50/0/0 | 100.0 | 90.00 ± 30.30 | [81.39, 98.61] | 765/850 | 86.00 | 18.050 | 0 | 89.41 | 0/50 |
| E4-98ec90e9b3 | AEWMA normalized β | std | 0.9 | 5 | 11.360 ± 0.336 | [11.265, 11.455] | 50/0/0 | 100.0 | 84.00 ± 37.03 | [73.48, 94.52] | 714/850 | 82.00 | 13.700 | 0 | 83.42 | 0/50 |
| E4-6e87390846 | AEWMA normalized β | std | 1.0 | 5 | 12.793 ± 0.251 | [12.722, 12.865] | 50/0/0 | 100.0 | 76.00 ± 43.14 | [63.74, 88.26] | 646/850 | 70.00 | 8.400 | 0 | 74.76 | 0/50 |
| E4-b99017c926 | AEWMA normalized β | std | 1.1 | 5 | 13.960 ± 0.109 | [13.929, 13.991] | 50/0/0 | 100.0 | 60.00 ± 49.49 | [45.94, 74.06] | 510/850 | 54.00 | 4.600 | 0 | 57.03 | 0/50 |
| E4-eba2c29948 | AEWMA normalized β | std | 1.2 | 5 | 14.993 ± 0.047 | [14.980, 15.007] | 50/0/0 | 100.0 | 30.00 ± 46.29 | [16.84, 43.16] | 255/850 | 26.00 | 1.650 | 0 | 27.02 | 0/50 |
| E4-3ac0062dd6 | AEWMA normalized β | std | 1.3 | 5 | 16.000 ± 0.000 | [16.000, 16.000] | 50/0/0 | 100.0 | 8.00 ± 27.40 | [0.21, 15.79] | 68/850 | 8.00 | 0.500 | 0 | 7.60 | 0/50 |
| E4-eb3fff7352 | AEWMA normalized β | std | 1.4 | 5 | 17.133 ± 0.252 | [17.062, 17.205] | 50/0/0 | 100.0 | 6.00 ± 23.99 | [-0.82, 12.82] | 51/850 | 4.00 | 0.300 | 0 | 5.50 | 0/50 |
| E4-c48ab7c145 | AEWMA normalized β | std | 1.5 | 5 | 18.527 ± 0.324 | [18.435, 18.619] | 50/0/0 | 100.0 | 4.00 ± 19.79 | [-1.63, 9.63] | 34/850 | 4.00 | 0.150 | 0 | 3.50 | 0/50 |
| E4-768b704527 | AEWMA normalized β | std | 1.6 | 5 | 19.793 ± 0.251 | [19.722, 19.865] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d62aa395a8 | AEWMA normalized β | std | 1.7 | 5 | 20.960 ± 0.128 | [20.923, 20.997] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-cbe0a4b8f5 | AEWMA normalized β | std | 1.8 | 5 | 21.993 ± 0.047 | [21.980, 22.007] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ac42c9963b | AEWMA normalized β | std | 1.9 | 5 | 23.033 ± 0.101 | [23.005, 23.062] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-52d3512d38 | AEWMA normalized β | std | 2.0 | 5 | 24.327 ± 0.290 | [24.244, 24.409] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-01b57af01b | AEWMA raw β | var | 0.1 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d328cf7ea1 | AEWMA raw β | var | 0.2 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-89ebf8d9e3 | AEWMA raw β | var | 0.3 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2fac2d8799 | AEWMA raw β | var | 0.4 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-055e99fdbc | AEWMA raw β | var | 0.5 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3bd01b3a00 | AEWMA raw β | var | 0.6 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-57aae4c502 | AEWMA raw β | var | 0.7 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3e536004da | AEWMA raw β | var | 0.8 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5e52cb38a3 | AEWMA raw β | var | 0.9 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-db1aaeed16 | AEWMA raw β | var | 1.0 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9f11b81be7 | AEWMA raw β | var | 1.1 | 1 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8ce5749cb2 | AEWMA raw β | var | 1.2 | 1 | 1.587 ± 0.282 | [1.506, 1.667] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ed6c7da456 | AEWMA raw β | var | 1.3 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-0625b9b4fc | AEWMA raw β | var | 1.4 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-050767e27c | AEWMA raw β | var | 1.5 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e0898dd214 | AEWMA raw β | var | 1.6 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c89b7fd161 | AEWMA raw β | var | 1.7 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-dab254a528 | AEWMA raw β | var | 1.8 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-adc850e18c | AEWMA raw β | var | 1.9 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-085759347c | AEWMA raw β | var | 2.0 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c8b842e4f7 | AEWMA normalized β | var | 0.1 | 1 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1bf1b9a8fe | AEWMA normalized β | var | 0.2 | 1 | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e673d69f2f | AEWMA normalized β | var | 0.3 | 1 | 4.000 ± 0.000 | [4.000, 4.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b43a42b0e6 | AEWMA normalized β | var | 0.4 | 1 | 5.033 ± 0.101 | [5.005, 5.062] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-58994fd139 | AEWMA normalized β | var | 0.5 | 1 | 6.840 ± 0.181 | [6.789, 6.891] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-788c32729c | AEWMA normalized β | var | 0.6 | 1 | 7.993 ± 0.047 | [7.980, 8.007] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-65cc4d91a0 | AEWMA normalized β | var | 0.7 | 1 | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-35c34f0fd7 | AEWMA normalized β | var | 0.8 | 1 | 10.000 ± 0.000 | [10.000, 10.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-18d75e161f | AEWMA normalized β | var | 0.9 | 1 | 11.000 ± 0.000 | [11.000, 11.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9c6559c9a7 | AEWMA normalized β | var | 1.0 | 1 | 12.033 ± 0.101 | [12.005, 12.062] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3a12b51eb6 | AEWMA normalized β | var | 1.1 | 1 | 13.507 ± 0.288 | [13.425, 13.588] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ece0560b8f | AEWMA normalized β | var | 1.2 | 1 | 14.833 ± 0.181 | [14.782, 14.885] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-0cf86fe4e5 | AEWMA normalized β | var | 1.3 | 1 | 15.980 ± 0.080 | [15.957, 16.003] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c3b5d26907 | AEWMA normalized β | var | 1.4 | 1 | 17.000 ± 0.000 | [17.000, 17.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-96da7b0940 | AEWMA normalized β | var | 1.5 | 1 | 18.000 ± 0.000 | [18.000, 18.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c44f7e5c37 | AEWMA normalized β | var | 1.6 | 1 | 19.007 ± 0.047 | [18.993, 19.020] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-40f177a5ce | AEWMA normalized β | var | 1.7 | 1 | 20.273 ± 0.258 | [20.200, 20.347] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-0afd9b7439 | AEWMA normalized β | var | 1.8 | 1 | 21.660 ± 0.282 | [21.580, 21.740] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-20c84d09e6 | AEWMA normalized β | var | 1.9 | 1 | 22.853 ± 0.180 | [22.802, 22.905] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7e51fb29b1 | AEWMA normalized β | var | 2.0 | 1 | 23.967 ± 0.101 | [23.938, 23.995] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ff373036b8 | AEWMA raw β | var | 0.1 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-696fb827b3 | AEWMA raw β | var | 0.2 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3e57279850 | AEWMA raw β | var | 0.3 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-66ef3c48d3 | AEWMA raw β | var | 0.4 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-33acb69625 | AEWMA raw β | var | 0.5 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-646a7e24a4 | AEWMA raw β | var | 0.6 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-87e2bcf53d | AEWMA raw β | var | 0.7 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-05ba8df6e6 | AEWMA raw β | var | 0.8 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-05a4c6f785 | AEWMA raw β | var | 0.9 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2636369d86 | AEWMA raw β | var | 1.0 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-736bb082d1 | AEWMA raw β | var | 1.1 | 2 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ec40d09bf5 | AEWMA raw β | var | 1.2 | 2 | 1.600 ± 0.301 | [1.514, 1.686] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-0a34c3ecf5 | AEWMA raw β | var | 1.3 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ee03648541 | AEWMA raw β | var | 1.4 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8ac8faf517 | AEWMA raw β | var | 1.5 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c2176abaf0 | AEWMA raw β | var | 1.6 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-082c5d7bca | AEWMA raw β | var | 1.7 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8243d2a24d | AEWMA raw β | var | 1.8 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1e423ab762 | AEWMA raw β | var | 1.9 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8df572a1bf | AEWMA raw β | var | 2.0 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8abdf9fbd1 | AEWMA normalized β | var | 0.1 | 2 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-73830f315c | AEWMA normalized β | var | 0.2 | 2 | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-bbc36e7055 | AEWMA normalized β | var | 0.3 | 2 | 4.000 ± 0.000 | [4.000, 4.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-11e8a33fc9 | AEWMA normalized β | var | 0.4 | 2 | 5.053 ± 0.123 | [5.018, 5.088] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b822e66949 | AEWMA normalized β | var | 0.5 | 2 | 6.853 ± 0.180 | [6.802, 6.905] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4c304ab853 | AEWMA normalized β | var | 0.6 | 2 | 8.000 ± 0.000 | [8.000, 8.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f60c59b8b1 | AEWMA normalized β | var | 0.7 | 2 | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e2915c3464 | AEWMA normalized β | var | 0.8 | 2 | 10.000 ± 0.000 | [10.000, 10.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7ad57036d8 | AEWMA normalized β | var | 0.9 | 2 | 11.000 ± 0.000 | [11.000, 11.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-387280744a | AEWMA normalized β | var | 1.0 | 2 | 12.033 ± 0.101 | [12.005, 12.062] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-01dc2635e1 | AEWMA normalized β | var | 1.1 | 2 | 13.533 ± 0.286 | [13.452, 13.615] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-04ff0c97e7 | AEWMA normalized β | var | 1.2 | 2 | 14.853 ± 0.180 | [14.802, 14.905] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-aacb0b2446 | AEWMA normalized β | var | 1.3 | 2 | 15.987 ± 0.066 | [15.968, 16.005] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f0335b12e3 | AEWMA normalized β | var | 1.4 | 2 | 17.000 ± 0.000 | [17.000, 17.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-73028d61d7 | AEWMA normalized β | var | 1.5 | 2 | 18.000 ± 0.000 | [18.000, 18.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1180636f25 | AEWMA normalized β | var | 1.6 | 2 | 19.013 ± 0.066 | [18.995, 19.032] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4b4731152e | AEWMA normalized β | var | 1.7 | 2 | 20.320 ± 0.260 | [20.246, 20.394] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7141867ed3 | AEWMA normalized β | var | 1.8 | 2 | 21.707 ± 0.266 | [21.631, 21.782] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-475420f83a | AEWMA normalized β | var | 1.9 | 2 | 22.880 ± 0.175 | [22.830, 22.930] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e0b01365e2 | AEWMA normalized β | var | 2.0 | 2 | 23.967 ± 0.101 | [23.938, 23.995] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a41dd06728 | AEWMA raw β | var | 0.1 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-91bb261c93 | AEWMA raw β | var | 0.2 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-748937da94 | AEWMA raw β | var | 0.3 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-07d7554b57 | AEWMA raw β | var | 0.4 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5169fb36ba | AEWMA raw β | var | 0.5 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d128b328d0 | AEWMA raw β | var | 0.6 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-bfa2caeed6 | AEWMA raw β | var | 0.7 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-899c654e3c | AEWMA raw β | var | 0.8 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d52eff6f6f | AEWMA raw β | var | 0.9 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c50e256460 | AEWMA raw β | var | 1.0 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-eec70c7217 | AEWMA raw β | var | 1.1 | 3 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-836f30d3b1 | AEWMA raw β | var | 1.2 | 3 | 1.613 ± 0.272 | [1.536, 1.691] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-15010b5f92 | AEWMA raw β | var | 1.3 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-cec0147982 | AEWMA raw β | var | 1.4 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-920f46c94d | AEWMA raw β | var | 1.5 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-785e9f1c81 | AEWMA raw β | var | 1.6 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-0265145861 | AEWMA raw β | var | 1.7 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6a6c9fc265 | AEWMA raw β | var | 1.8 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8c8996101a | AEWMA raw β | var | 1.9 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7a91c29021 | AEWMA raw β | var | 2.0 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-374619020b | AEWMA normalized β | var | 0.1 | 3 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f5ad0b8b35 | AEWMA normalized β | var | 0.2 | 3 | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5d11c826a8 | AEWMA normalized β | var | 0.3 | 3 | 4.000 ± 0.000 | [4.000, 4.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6c5f6c3d96 | AEWMA normalized β | var | 0.4 | 3 | 5.067 ± 0.135 | [5.028, 5.105] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4fcdbc18e3 | AEWMA normalized β | var | 0.5 | 3 | 6.867 ± 0.178 | [6.816, 6.917] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-bebf90233b | AEWMA normalized β | var | 0.6 | 3 | 8.000 ± 0.000 | [8.000, 8.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-13a67f3a40 | AEWMA normalized β | var | 0.7 | 3 | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-55440466a3 | AEWMA normalized β | var | 0.8 | 3 | 10.000 ± 0.000 | [10.000, 10.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a82077edab | AEWMA normalized β | var | 0.9 | 3 | 11.000 ± 0.000 | [11.000, 11.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-85de0b8612 | AEWMA normalized β | var | 1.0 | 3 | 12.073 ± 0.169 | [12.025, 12.121] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6d56a6be96 | AEWMA normalized β | var | 1.1 | 3 | 13.560 ± 0.273 | [13.482, 13.638] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f49f5c4905 | AEWMA normalized β | var | 1.2 | 3 | 14.873 ± 0.177 | [14.823, 14.924] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-50483f33ce | AEWMA normalized β | var | 1.3 | 3 | 15.987 ± 0.066 | [15.968, 16.005] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d7f8cb974e | AEWMA normalized β | var | 1.4 | 3 | 17.000 ± 0.000 | [17.000, 17.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1f0c1af522 | AEWMA normalized β | var | 1.5 | 3 | 18.000 ± 0.000 | [18.000, 18.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-0bfc1abf15 | AEWMA normalized β | var | 1.6 | 3 | 19.027 ± 0.091 | [19.001, 19.053] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c9ccf4ff2b | AEWMA normalized β | var | 1.7 | 3 | 20.367 ± 0.288 | [20.285, 20.448] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5afb50d6ad | AEWMA normalized β | var | 1.8 | 3 | 21.733 ± 0.261 | [21.659, 21.807] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c02cc13b67 | AEWMA normalized β | var | 1.9 | 3 | 22.907 ± 0.166 | [22.860, 22.954] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ca4c5e729d | AEWMA normalized β | var | 2.0 | 3 | 23.987 ± 0.066 | [23.968, 24.005] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2f0be097e4 | AEWMA raw β | var | 0.1 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4b25ecfc62 | AEWMA raw β | var | 0.2 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5eedeb0eb4 | AEWMA raw β | var | 0.3 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ad200b4fe1 | AEWMA raw β | var | 0.4 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2c6329b19e | AEWMA raw β | var | 0.5 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b5680d9d82 | AEWMA raw β | var | 0.6 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f6d9d8695f | AEWMA raw β | var | 0.7 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8222522047 | AEWMA raw β | var | 0.8 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a097ba4523 | AEWMA raw β | var | 0.9 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5d78085121 | AEWMA raw β | var | 1.0 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8384c13438 | AEWMA raw β | var | 1.1 | 4 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b3cfccd07f | AEWMA raw β | var | 1.2 | 4 | 1.620 ± 0.278 | [1.541, 1.699] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c1d1b2f86b | AEWMA raw β | var | 1.3 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-13143b2cca | AEWMA raw β | var | 1.4 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5eb7bc3c34 | AEWMA raw β | var | 1.5 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-949207cd94 | AEWMA raw β | var | 1.6 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5c563c0f60 | AEWMA raw β | var | 1.7 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d25a97d980 | AEWMA raw β | var | 1.8 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b902c6611c | AEWMA raw β | var | 1.9 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1da0dc1a9e | AEWMA raw β | var | 2.0 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e1306a15e4 | AEWMA normalized β | var | 0.1 | 4 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-47291fa9ba | AEWMA normalized β | var | 0.2 | 4 | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ed98427c15 | AEWMA normalized β | var | 0.3 | 4 | 4.000 ± 0.000 | [4.000, 4.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-13f1932fed | AEWMA normalized β | var | 0.4 | 4 | 5.107 ± 0.184 | [5.054, 5.159] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2fcb205542 | AEWMA normalized β | var | 0.5 | 4 | 6.887 ± 0.173 | [6.837, 6.936] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-640b945245 | AEWMA normalized β | var | 0.6 | 4 | 8.000 ± 0.000 | [8.000, 8.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-036544f854 | AEWMA normalized β | var | 0.7 | 4 | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1dd18552fc | AEWMA normalized β | var | 0.8 | 4 | 10.000 ± 0.000 | [10.000, 10.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-bac7a4ea99 | AEWMA normalized β | var | 0.9 | 4 | 11.000 ± 0.000 | [11.000, 11.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-87ebf3d2ca | AEWMA normalized β | var | 1.0 | 4 | 12.093 ± 0.191 | [12.039, 12.148] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a707656e97 | AEWMA normalized β | var | 1.1 | 4 | 13.620 ± 0.286 | [13.539, 13.701] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-254a9c19dd | AEWMA normalized β | var | 1.2 | 4 | 14.893 ± 0.171 | [14.845, 14.942] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c14069f410 | AEWMA normalized β | var | 1.3 | 4 | 15.993 ± 0.047 | [15.980, 16.007] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3d28ac4eaa | AEWMA normalized β | var | 1.4 | 4 | 17.000 ± 0.000 | [17.000, 17.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f51e2e13ae | AEWMA normalized β | var | 1.5 | 4 | 18.000 ± 0.000 | [18.000, 18.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a78c2bd094 | AEWMA normalized β | var | 1.6 | 4 | 19.060 ± 0.161 | [19.014, 19.106] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d218165376 | AEWMA normalized β | var | 1.7 | 4 | 20.420 ± 0.284 | [20.339, 20.501] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-60606202c9 | AEWMA normalized β | var | 1.8 | 4 | 21.780 ± 0.209 | [21.721, 21.839] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a30bdaa140 | AEWMA normalized β | var | 1.9 | 4 | 22.927 ± 0.155 | [22.883, 22.971] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-72e1d70aad | AEWMA normalized β | var | 2.0 | 4 | 23.987 ± 0.066 | [23.968, 24.005] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6457062796 | AEWMA raw β | var | 0.1 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-03ebbc42c2 | AEWMA raw β | var | 0.2 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7402e81b30 | AEWMA raw β | var | 0.3 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-cbbc74548b | AEWMA raw β | var | 0.4 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7313b3ad8e | AEWMA raw β | var | 0.5 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d01a358dfe | AEWMA raw β | var | 0.6 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8286441c03 | AEWMA raw β | var | 0.7 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a62ef8029d | AEWMA raw β | var | 0.8 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-cb3bdd2901 | AEWMA raw β | var | 0.9 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6add2ee32d | AEWMA raw β | var | 1.0 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f503547bf2 | AEWMA raw β | var | 1.1 | 5 | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4a34414807 | AEWMA raw β | var | 1.2 | 5 | 1.653 ± 0.316 | [1.564, 1.743] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6b99b7b8ca | AEWMA raw β | var | 1.3 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c71ff2df72 | AEWMA raw β | var | 1.4 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-aac71a313a | AEWMA raw β | var | 1.5 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9a29857156 | AEWMA raw β | var | 1.6 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4c2392fc26 | AEWMA raw β | var | 1.7 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-edcd22c462 | AEWMA raw β | var | 1.8 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5e753e0a74 | AEWMA raw β | var | 1.9 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-49c0013838 | AEWMA raw β | var | 2.0 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-297aa717ae | AEWMA normalized β | var | 0.1 | 5 | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-1874ac346d | AEWMA normalized β | var | 0.2 | 5 | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-7477dd3d16 | AEWMA normalized β | var | 0.3 | 5 | 4.000 ± 0.000 | [4.000, 4.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5224aba0bb | AEWMA normalized β | var | 0.4 | 5 | 5.147 ± 0.235 | [5.080, 5.213] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c85957a189 | AEWMA normalized β | var | 0.5 | 5 | 6.893 ± 0.171 | [6.845, 6.942] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-49129b2e3b | AEWMA normalized β | var | 0.6 | 5 | 8.000 ± 0.000 | [8.000, 8.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-fdfacad9d4 | AEWMA normalized β | var | 0.7 | 5 | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-2c52740499 | AEWMA normalized β | var | 0.8 | 5 | 10.000 ± 0.000 | [10.000, 10.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-fc4e5a04a5 | AEWMA normalized β | var | 0.9 | 5 | 11.000 ± 0.000 | [11.000, 11.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-16590b8cee | AEWMA normalized β | var | 1.0 | 5 | 12.120 ± 0.210 | [12.060, 12.180] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6e12158843 | AEWMA normalized β | var | 1.1 | 5 | 13.667 ± 0.286 | [13.585, 13.748] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-0a37bf3ea4 | AEWMA normalized β | var | 1.2 | 5 | 14.913 ± 0.162 | [14.867, 14.959] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9720e18d9b | AEWMA normalized β | var | 1.3 | 5 | 15.993 ± 0.047 | [15.980, 16.007] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9fd31b3dbb | AEWMA normalized β | var | 1.4 | 5 | 17.000 ± 0.000 | [17.000, 17.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ed52e539d6 | AEWMA normalized β | var | 1.5 | 5 | 18.000 ± 0.000 | [18.000, 18.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9d3dcb2120 | AEWMA normalized β | var | 1.6 | 5 | 19.093 ± 0.191 | [19.039, 19.148] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e80e48ed85 | AEWMA normalized β | var | 1.7 | 5 | 20.487 ± 0.295 | [20.403, 20.571] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-f1f144d781 | AEWMA normalized β | var | 1.8 | 5 | 21.793 ± 0.201 | [21.736, 21.850] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-65133c803e | AEWMA normalized β | var | 1.9 | 5 | 22.940 ± 0.146 | [22.899, 22.981] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-6d513a7e83 | AEWMA normalized β | var | 2.0 | 5 | 23.987 ± 0.066 | [23.968, 24.005] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |

#### E4: Detection sweep, no volatility (40 cells)

| Cell | Method | γ reading | β value | γ | TtD ± SD | 95% CI | C/P/N | Cov % | FPR ever % ± SD | 95% CI | Flag/denom | End % | Node-round % | Pre-exist | Stake lost % | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E4-524fe52833 | AEWMA raw β | – | 0.1 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-213afd47eb | AEWMA raw β | – | 0.2 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a0bd055ef9 | AEWMA raw β | – | 0.3 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-114ce692b9 | AEWMA raw β | – | 0.4 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-94b12bc6a5 | AEWMA raw β | – | 0.5 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-422a18588c | AEWMA raw β | – | 0.6 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d055f7d1ea | AEWMA raw β | – | 0.7 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c8e111ca8d | AEWMA raw β | – | 0.8 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8413ba006b | AEWMA raw β | – | 0.9 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a86d42f3fa | AEWMA raw β | – | 1.0 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5e2784ca96 | AEWMA raw β | – | 1.1 | – | 1.000 ± 0.000 | [1.000, 1.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-26520c6277 | AEWMA raw β | – | 1.2 | – | 1.587 ± 0.282 | [1.506, 1.667] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-9a32d1e19c | AEWMA raw β | – | 1.3 | – | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-ba17423197 | AEWMA raw β | – | 1.4 | – | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-64e9909f8d | AEWMA raw β | – | 1.5 | – | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8d7ae90452 | AEWMA raw β | – | 1.6 | – | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-416d3a5fef | AEWMA raw β | – | 1.7 | – | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c684d74570 | AEWMA raw β | – | 1.8 | – | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-79057006aa | AEWMA raw β | – | 1.9 | – | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-40fd69e084 | AEWMA raw β | – | 2.0 | – | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-5b3699c892 | AEWMA normalized β | – | 0.1 | – | 2.000 ± 0.000 | [2.000, 2.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-0374512d4b | AEWMA normalized β | – | 0.2 | – | 3.000 ± 0.000 | [3.000, 3.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a1fe064d53 | AEWMA normalized β | – | 0.3 | – | 4.000 ± 0.000 | [4.000, 4.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-145b18bacd | AEWMA normalized β | – | 0.4 | – | 5.033 ± 0.101 | [5.005, 5.062] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b3f88aff7a | AEWMA normalized β | – | 0.5 | – | 6.840 ± 0.181 | [6.789, 6.891] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e71173e300 | AEWMA normalized β | – | 0.6 | – | 7.993 ± 0.047 | [7.980, 8.007] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-4015d61641 | AEWMA normalized β | – | 0.7 | – | 9.000 ± 0.000 | [9.000, 9.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-277457f2e5 | AEWMA normalized β | – | 0.8 | – | 10.000 ± 0.000 | [10.000, 10.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-c51bb6016d | AEWMA normalized β | – | 0.9 | – | 11.000 ± 0.000 | [11.000, 11.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-459ccc5c41 | AEWMA normalized β | – | 1.0 | – | 12.033 ± 0.101 | [12.005, 12.062] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d529557036 | AEWMA normalized β | – | 1.1 | – | 13.507 ± 0.288 | [13.425, 13.588] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-280d461fe9 | AEWMA normalized β | – | 1.2 | – | 14.833 ± 0.181 | [14.782, 14.885] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-e94474cab8 | AEWMA normalized β | – | 1.3 | – | 15.980 ± 0.080 | [15.957, 16.003] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-8248b9a63c | AEWMA normalized β | – | 1.4 | – | 17.000 ± 0.000 | [17.000, 17.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-d2a20d3069 | AEWMA normalized β | – | 1.5 | – | 18.000 ± 0.000 | [18.000, 18.000] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-cea1620585 | AEWMA normalized β | – | 1.6 | – | 19.007 ± 0.047 | [18.993, 19.020] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-a046d109a1 | AEWMA normalized β | – | 1.7 | – | 20.273 ± 0.258 | [20.200, 20.347] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-b0b9f8ee72 | AEWMA normalized β | – | 1.8 | – | 21.660 ± 0.282 | [21.580, 21.740] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-bf3b3dc4a1 | AEWMA normalized β | – | 1.9 | – | 22.853 ± 0.180 | [22.802, 22.905] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |
| E4-3113c8dcc0 | AEWMA normalized β | – | 2.0 | – | 23.967 ± 0.101 | [23.938, 23.995] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 |

#### E4: Static reference (10 cells)

| Cell | Method | γ reading | β value | γ | TtD ± SD | 95% CI | C/P/N | Cov % | FPR ever % ± SD | 95% CI | Flag/denom | End % | Node-round % | Pre-exist | Stake lost % | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E4-93247a8b04 | Static | std | 1.0 | 1 | 8.020 ± 0.080 | [7.997, 8.043] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 |
| E4-aee9dc4630 | Static | std | 1.0 | 2 | 8.040 ± 0.128 | [8.003, 8.077] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 |
| E4-aefe24d501 | Static | std | 1.0 | 3 | 8.087 ± 0.211 | [8.027, 8.147] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 |
| E4-8db7461b83 | Static | std | 1.0 | 4 | 8.107 ± 0.256 | [8.034, 8.179] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 |
| E4-e6f1b0cd9c | Static | std | 1.0 | 5 | 8.153 ± 0.345 | [8.055, 8.251] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 |
| E4-9750fe2abc | Static | var | 1.0 | 1 | 8.020 ± 0.080 | [7.997, 8.043] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 |
| E4-9e5b7d67fa | Static | var | 1.0 | 2 | 8.033 ± 0.101 | [8.005, 8.062] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 |
| E4-1e45092b48 | Static | var | 1.0 | 3 | 8.040 ± 0.128 | [8.003, 8.077] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 |
| E4-e8acfc1798 | Static | var | 1.0 | 4 | 8.040 ± 0.128 | [8.003, 8.077] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 |
| E4-08614d55e3 | Static | var | 1.0 | 5 | 8.047 ± 0.135 | [8.008, 8.085] | 50/0/0 | 100.0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 |
