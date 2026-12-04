# Phase 5 results: E5 scalability and E6 coordinated attacks

**Paper:** Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, Cluster Computing (2026) 29:725. PDF SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.
**Status:** complete, stopped for independent review. Phase 6 has not started.
**Analysis version:** A1. Tables are generated from the hash-checked official outputs by `scripts/phase5_write_results.py`. Items from `phase5_evidence/derived/` are labelled DERIVED and are not official tables.

## 1. Summary

**The paper's E5 false-positive claims were not reproduced. Its E5 and E6 detection claims were reproduced only in part, and mainly under raw β.** E6 under raw β is the closest agreement in this reproduction so far, for AEWMA only.

| Paper claim | Paper | Raw β | Normalized β | Static |
|---|---|---|---|---|
| E5 TtD, N = 10 / 20 / 50 / 100 | 1.0 / 1.8 / 1.7 / 1.9 | 1.00 / 1.00 / 1.00 / 1.00 | 14.65 / 12.03 / 12.00 / 12.00 | 8.05 / 8.02 / 8.01 / 8.01 (paper gives no E5 static TtD) |
| E5 FPR at 5×, SD reading | AEWMA < 0.15% at every N; static 5.4–8.7% | **66% / 2% / 0% / 0%** | **64% / 76% / 96% / 98%** | 0% at every N |
| E5 FPR at 5×, variance reading | As above | 0% at every N | 0% at every N | 0% at every N |
| E6 TtD, \|A\| = 3 / 5 / 7 | AEWMA 1.7 / 2.0 / 2.0; static 8.4 to 10.7 | 1.00 / 1.78 / 2.00 | 12.03 / 14.96 / 16.00 | 8.04 / 8.04 / 8.03 |
| Reduction at \|A\| = 7 | 81% | 75.1% | −99.2% (slower than static) | – |

The main findings are:

1. **Raw-β detection doesn't change with N, in line with the paper's claim, but at 1.00 rather than about 1.8.** Under normalized β, TtD follows the attacker fraction rather than N: 14.65 at N = 10, where 2 attackers make 20%, and 12.0 elsewhere.
2. **FPR moves in opposite directions with N under the SD reading.** Raw β falls from 66% to 0%. Normalized β rises from 64% to 98%. Static is 0% throughout, against the paper's 5.4–8.7%.
3. **A false-positive claim of "well below static" can't hold where static is 0%.** All 320 E5 paired improvements are `UNDEFINED_ZERO_COMPARATOR`.
4. **All 338 flagged E5 runs follow the attackers-only pattern seen in E2 and E4** (PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED). With a single attacker at N = 10 there are no honest flags under either β reading, which is what the degree rule in Sec. 3.5 implies.
5. **Static is flat in E6, contrary to the paper.** TtD stays near 8.03 as |A| rises. In the identity-stress cells, a run flags honest nodes exactly when node 0 is an attacker, so random-ID FPR rises to 19%, 29% and 42%, and low-ID FPR is 100% with 0% detection.
6. **Pairwise-update counts are exactly as the paper states** (4,950 at N = 100). Measured time over N = 10–100 grows about linearly for AEWMA, and **greedy MIS, not edge updates, takes 88% of AEWMA round time at N = 100**.

These results describe this implementation under its frozen assumptions, with synthetic ground truth. They do not show the paper is wrong: θ, the integer attacker counts, the slashing rule and other details are unstated or assumed.

No parameter, formula, seed, metric or registry entry changed after earlier results were seen. Agreement with the paper was not a criterion for any choice.

## 2. Execution and integrity

| Item | Result |
|---|---|
| Phase 4 closing commit | `307c069cd7eb17403064ff497d2919cbeec36ce5` |
| Approval commit, and the commit of every record | `e5e63b24ae3e83a84b75b7bc7e5522835c3ac1ae` |
| Approved stage | `phase5` only; earlier stages are refused |
| Release check | READY, 11 of 11 checks, clean tree (`logs/release_check_phase5.txt`) |
| Registered runs | 147 cells, 8,700 records: E5 120 / 6,000; E6 27 / 2,700. Frozen JSON equals the live registry for these cells |
| Provenance check | 0 problems; every record has the frozen source hash, commit `e5e63b2` and `git_dirty_at_run: false` |
| Raw source hash | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839`, unchanged |
| Analysis hash | `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254`, unchanged |
| Seed replay | Every seed of every cell replayed and matched: 6,000 + 2,700 = 8,700 |
| Official summaries | E5 and E6 under `--analysis-version A1`, built on a clean tree; `--verify` passed for each |
| Same-version rerun | Each reported `identical`; all official file hashes unchanged |
| Full test suite | 462 passed, 0 failed (`logs/pytest_final.txt`) |

**These are project-reported.** No reviewer has rerun them.

Cells that repeat a Phase 3 design match it seed by seed (DERIVED, project-generated):

| Phase 5 cells with a Phase 3 partner | Seed records equal | Seed records different |
|---|---|---|
| 12 | 750 | 0 |

**Departures to review:**

- **New run folder:** `results/published/journal_R2_phase5`, so earlier read-only folders aren't touched.
- **Replay beyond the default:** every seed was replayed.
- **Plan items not run or only partly met:**
  - **Exact MIS at other N:** E5 and E6 have no registered exact-MIS audit, so greedy optimality is only audited at N = 20 (A29).
  - **Component timing:** not in the runner. Sec. 5 uses a separate post-hoc profile.
  - **Deliverable name:** this report replaces the plan's `PHASE5_E5_E6.md`.
- **Backups:** the Phase 5 archive has one copy on this Mac (Sec. 9).

## 3. E5: scalability

**Design:** N ∈ {10, 20, 50, 100} at |A|/N ≈ 0.15, 50 runs per cell. The paper doesn't give integer attacker counts: half-up rounding gives 2, 3, 8, 15 (A-19, primary), floor rounding at N = 10 and 50 gives 1 and 7 (sensitivity), and N = 40 and 60 are an extension outside the headline table. TtD uses the E1 design without volatility. FPR uses volatility on honest reports at [100, 139] with γ = 5.

### 3.1 Detection time

| N | |A| | Method | Cell | Paper TtD | Ours, mean ± SD | 95% CI | Runs in TtD | Complete / partial / none | Coverage % | Pre-flag any / last | α at round 100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 2 | AEWMA raw β | E5-3b60640786 | 1.0 ± 0.0 | 1.00 ± 0.00 | [1.00, 1.00] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | 0.3640 |
| 10 | 2 | AEWMA normalized β | E5-d1cb59e91e | 1.0 ± 0.0 | 14.65 ± 0.38 | [14.54, 14.76] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | 0.0304 |
| 10 | 2 | Static | E5-53bbcf282c | – | 8.05 ± 0.15 | [8.01, 8.09] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | – |
| 20 | 3 | AEWMA raw β | E5-02588ec9ec | 1.8 ± 0.4 | 1.00 ± 0.00 | [1.00, 1.00] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | 0.3859 |
| 20 | 3 | AEWMA normalized β | E5-1a69092a06 | 1.8 ± 0.4 | 12.03 ± 0.10 | [12.00, 12.06] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | 0.0358 |
| 20 | 3 | Static | E5-c9bd3d4d5e | – | 8.02 ± 0.08 | [8.00, 8.04] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | – |
| 50 | 8 | AEWMA raw β | E5-6f0089acfa | 1.7 ± 0.5 | 1.00 ± 0.00 | [1.00, 1.00] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | 0.3807 |
| 50 | 8 | AEWMA normalized β | E5-e5f0b6808f | 1.7 ± 0.5 | 12.00 ± 0.00 | [12.00, 12.00] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | 0.0360 |
| 50 | 8 | Static | E5-5f7d228b59 | – | 8.01 ± 0.02 | [8.00, 8.01] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | – |
| 100 | 15 | AEWMA raw β | E5-ac96b3a5a8 | 1.9 ± 0.3 | 1.00 ± 0.00 | [1.00, 1.00] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | 0.3860 |
| 100 | 15 | AEWMA normalized β | E5-cba86c2ff6 | 1.9 ± 0.3 | 12.00 ± 0.00 | [12.00, 12.00] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | 0.0360 |
| 100 | 15 | Static | E5-a4a57db505 | – | 8.01 ± 0.04 | [8.00, 8.03] | 50 | 50 / 0 / 0 | 100.0 | 0 / 0 | – |

No attacker is pre-flagged or censored in any E5 cell. All paired TtD rows (96) are `COMPLETE_COMPARABLE`.

![E5 TtD and FPR against N](phase5_evidence/figures/fig_E5_scaling_ttd_fpr.png)

### 3.2 False positives at 5×, SD reading (textual anchor)

"Post-hoc exact" is a supplementary interval on the chance of a run having any honest flag. It does not replace the registered t-interval, and the pooled denominators are not independent trials.

| N | |A| | Method | Cell | Ever % ± SD | Frozen 95% t-CI | Flagged / denominator | Runs all / some / none flagged | Post-hoc exact, affected runs % | End % | Node-round % | Pre-existing | Honest stake lost % | TtD ± SD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 2 | AEWMA raw β | E5-ba4f26d737 | 66.00 ± 47.85 | [52.40, 79.60] | 264 / 400 | 33 / 0 / 17 | [51.23, 78.79] | 2.00 | 4.650 | 0 | 63.96 | 1.29 ± 0.43 |
| 10 | 2 | AEWMA normalized β | E5-a9beb68e17 | 64.00 ± 48.49 | [50.22, 77.78] | 256 / 400 | 32 / 0 / 18 | [49.19, 77.08] | 54.00 | 7.600 | 0 | 61.66 | 14.86 ± 0.25 |
| 10 | 2 | Static | E5-e1208bf02d | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 400 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 8.21 ± 0.37 |
| 20 | 3 | AEWMA raw β | E5-f660393051 | 2.00 ± 14.14 | [-2.02, 6.02] | 17 / 850 | 1 / 0 / 49 | [0.05, 10.65] | 2.00 | 0.050 | 0 | 1.84 | 1.01 ± 0.05 |
| 20 | 3 | AEWMA normalized β | E5-59c1ad793a | 76.00 ± 43.14 | [63.74, 88.26] | 646 / 850 | 38 / 0 / 12 | [61.83, 86.94] | 70.00 | 8.400 | 0 | 74.76 | 12.79 ± 0.25 |
| 20 | 3 | Static | E5-f932eb2d78 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 8.15 ± 0.34 |
| 50 | 8 | AEWMA raw β | E5-b5acbdbe26 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 2100 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 1.00 ± 0.00 |
| 50 | 8 | AEWMA normalized β | E5-38c434315b | 96.00 ± 19.79 | [90.37, 101.63] | 2016 / 2100 | 48 / 0 / 2 | [86.29, 99.51] | 94.00 | 11.050 | 0 | 93.69 | 12.71 ± 0.18 |
| 50 | 8 | Static | E5-5eb38ca4fa | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 2100 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 8.11 ± 0.28 |
| 100 | 15 | AEWMA raw β | E5-65395ddf02 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 4250 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 1.00 ± 0.00 |
| 100 | 15 | AEWMA normalized β | E5-7a60383681 | 98.00 ± 14.14 | [93.98, 102.02] | 4165 / 4250 | 49 / 0 / 1 | [89.35, 99.95] | 98.00 | 12.350 | 0 | 97.62 | 12.75 ± 0.11 |
| 100 | 15 | Static | E5-1606532614 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 4250 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 8.15 ± 0.28 |

### 3.3 False positives at 5×, variance reading (cross-reading)

| N | |A| | Method | Cell | Ever % ± SD | Frozen 95% t-CI | Flagged / denominator | Runs all / some / none flagged | Post-hoc exact, affected runs % | End % | Node-round % | Pre-existing | Honest stake lost % | TtD ± SD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 2 | AEWMA raw β | E5-836278b749 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 400 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 1.08 ± 0.27 |
| 10 | 2 | AEWMA normalized β | E5-259ad53f84 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 400 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 14.71 ± 0.35 |
| 10 | 2 | Static | E5-875fa72329 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 400 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 8.08 ± 0.23 |
| 20 | 3 | AEWMA raw β | E5-7a8016b66d | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 1.00 ± 0.00 |
| 20 | 3 | AEWMA normalized β | E5-39e8775bde | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 12.12 ± 0.21 |
| 20 | 3 | Static | E5-7f1cae206a | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 850 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 8.05 ± 0.13 |
| 50 | 8 | AEWMA raw β | E5-d52043ad04 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 2100 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 1.00 ± 0.00 |
| 50 | 8 | AEWMA normalized β | E5-b0b0a9b27e | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 2100 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 12.00 ± 0.00 |
| 50 | 8 | Static | E5-3d16092af7 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 2100 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 8.02 ± 0.07 |
| 100 | 15 | AEWMA raw β | E5-0f13f7749b | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 4250 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 1.00 ± 0.00 |
| 100 | 15 | AEWMA normalized β | E5-09de07583e | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 4250 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 12.00 ± 0.00 |
| 100 | 15 | Static | E5-0977da4a98 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 4250 | 0 / 0 / 50 | [0.0, 7.11] | 0.00 | 0.000 | 0 | 0.00 | 8.04 ± 0.11 |

**A zero is not proof of zero.** With 0 of 50 affected runs, the exact 95% upper limit on the chance of a run being affected is 7.11%.

### 3.4 Attacker state

Mean ever-flagged %, with pooled flags over pooled denominators:

| Attackers | γ reading | Method | N = 10 | N = 20 | N = 50 | N = 100 |
|---|---|---|---|---|---|---|
| active | std | AEWMA raw β | 66.00 (264/400) | 2.00 (17/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| active | std | AEWMA normalized β | 64.00 (256/400) | 76.00 (646/850) | 96.00 (2016/2100) | 98.00 (4165/4250) |
| active | std | Static | 0.00 (0/400) | 0.00 (0/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| active | variance | AEWMA raw β | 0.00 (0/400) | 0.00 (0/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| active | variance | AEWMA normalized β | 0.00 (0/400) | 0.00 (0/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| active | variance | Static | 0.00 (0/400) | 0.00 (0/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| dormant | std | AEWMA raw β | 0.00 (0/400) | 0.00 (0/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| dormant | std | AEWMA normalized β | 0.00 (0/400) | 0.00 (0/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| dormant | std | Static | 0.00 (0/400) | 0.00 (0/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| dormant | variance | AEWMA raw β | 0.00 (0/400) | 0.00 (0/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| dormant | variance | AEWMA normalized β | 0.00 (0/400) | 0.00 (0/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| dormant | variance | Static | 0.00 (0/400) | 0.00 (0/850) | 0.00 (0/2100) | 0.00 (0/4250) |
| none | std | AEWMA raw β | 0.00 (0/500) | 0.00 (0/1000) | 0.00 (0/2500) | 0.00 (0/5000) |
| none | std | AEWMA normalized β | 0.00 (0/500) | 0.00 (0/1000) | 0.00 (0/2500) | 0.00 (0/5000) |
| none | std | Static | 0.00 (0/500) | 0.00 (0/1000) | 0.00 (0/2500) | 0.00 (0/5000) |
| none | variance | AEWMA raw β | 0.00 (0/500) | 0.00 (0/1000) | 0.00 (0/2500) | 0.00 (0/5000) |
| none | variance | AEWMA normalized β | 0.00 (0/500) | 0.00 (0/1000) | 0.00 (0/2500) | 0.00 (0/5000) |
| none | variance | Static | 0.00 (0/500) | 0.00 (0/1000) | 0.00 (0/2500) | 0.00 (0/5000) |

All honest flags in the primary cells occur with active attackers under the SD reading. Dormant and no-attacker cells have none, at any N, for any method.

### 3.5 Why FPR moves with N

**Audit: PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED.** Replays of registered seeds, each required to equal its stored record (`derived/E5_capture_audit_summary.txt`):

| Result, E5 AEWMA active-attacker FPR cells | Count |
|---|---|
| Runs with an honest flag in the primary window | 338 |
| Of those: every honest-flag round has an attackers-only set | 338 |
| Of those: all honest nodes flagged in the first flag round | 338 |
| Of those: consensus error at first flag within 0.5 of +3 | 338 |
| Runs with an attacker in the set and no honest flag | 65 |
| Of those: runs with an attackers-only round | 0 |

So attacker presence is again not sufficient. This describes this configuration only, not the authors' implementation.

**DERIVED, a degree rule for the frozen tie-break, with highest-ID attackers.** Identical attackers have no edges with each other once their mutual weights fall below θ, so each has degree up to N − |A|. Greedy selects them first only if **every** honest node has a strictly higher degree, which means each honest node may miss at most |A| − 2 edges to other honest nodes:

| N, \|A\| | Honest neighbours | May miss at most | Share needed | Raw β | Normalized β |
|---|---|---|---|---|---|
| 10, 1 | 8 | Impossible: attacker's degree 9 is the maximum, and ties go to honest nodes | – | 0% | 0% |
| 10, 2 | 7 | 0 | 100% | 66% | 64% |
| 20, 3 | 16 | 1 | 94% | 2% | 76% |
| 40, 6 | 33 | 4 | 88% | 0% | 84% |
| 50, 7 | 42 | 5 | 88% | 0% | 96% |
| 50, 8 | 41 | 6 | 85% | 0% | 96% |
| 60, 9 | 50 | 7 | 86% | 0% | 94% |
| 100, 15 | 84 | 13 | 85% | 0% | 98% |

**HYPOTHESIS, not separately tested.**

- **Raw β:** α ≈ 0.38 keeps individual honest weights noisy. As N grows, more nodes must all clear a high neighbour share at once, which noisy weights rarely do, so capture vanishes.
- **Normalized β:** α ≈ 0.035 makes weights rise smoothly and reach the same side of θ together late in the event. That fits first flags at rounds 125–139 under normalized β, and larger N doesn't hinder it.
- **N = 10:** only 28 honest pairs have to be above θ at once, which is achievable even with noisy weights.

### 3.6 Graph degeneracy

| N | Method | Baseline degenerate runs | Complete-graph rounds (fraction) | Singleton-set rounds (fraction) | Singleton node: runs | Attacker-in-set rounds, no volatility | Attacker-in-set rounds, SD × 5 | Baseline honest flags |
|---|---|---|---|---|---|---|---|---|
| 10 | AEWMA raw β | 0 / 50 | 0.000 | 0.000 | – | 0.00 | 1.86 | 0 |
| 10 | AEWMA normalized β | 0 / 50 | 0.000 | 0.000 | – | 0.72 | 3.80 | 0 |
| 10 | Static | 50 / 50 | 0.956 | 0.956 | 0:50 | 0.00 | 0.00 | 0 |
| 20 | AEWMA raw β | 0 / 50 | 0.000 | 0.000 | – | 0.00 | 0.02 | 0 |
| 20 | AEWMA normalized β | 0 / 50 | 0.000 | 0.000 | – | 0.12 | 3.52 | 0 |
| 20 | Static | 50 / 50 | 0.948 | 0.948 | 0:50 | 0.00 | 0.00 | 0 |
| 50 | AEWMA raw β | 0 / 50 | 0.000 | 0.000 | – | 0.00 | 0.00 | 0 |
| 50 | AEWMA normalized β | 0 / 50 | 0.000 | 0.000 | – | 0.02 | 4.44 | 0 |
| 50 | Static | 50 / 50 | 0.939 | 0.939 | 0:50 | 0.00 | 0.00 | 0 |
| 100 | AEWMA raw β | 0 / 50 | 0.000 | 0.000 | – | 0.00 | 0.00 | 0 |
| 100 | AEWMA normalized β | 0 / 50 | 0.000 | 0.000 | – | 0.00 | 4.94 | 0 |
| 100 | Static | 50 / 50 | 0.933 | 0.933 | 0:50 | 0.00 | 0.00 | 0 |

All static runs are degenerate at baseline at every N, with node 0 alone in the consensus set for 93–96% of rounds. **Static's 0% FPR is therefore not evidence of sound multi-oracle consensus.** It depends on the frozen θ = 3μ_d and lowest-index tie-breaking, neither established as the authors' setting. E5 has no identity-stress cells, so static's node-0 dependence at other N is not measured directly.

### 3.7 Rounding sensitivity (A-19)

| N | |A| | Design | γ reading | Method | Cell | TtD ± SD | FPR ever % | Flagged / denominator | Runs all / some / none flagged | Degenerate runs |
|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 1 | TtD | – | AEWMA raw β | E5-0c849cd853 | 1.00 ± 0.00 | 0.00 | – | 0 / 0 / 50 | 0 |
| 10 | 1 | TtD | – | AEWMA normalized β | E5-ecd13e3878 | 11.00 ± 0.00 | 0.00 | – | 0 / 0 / 50 | 0 |
| 10 | 1 | TtD | – | Static | E5-0dee1c655c | 8.10 ± 0.30 | 0.00 | – | 0 / 0 / 50 | 50 |
| 10 | 1 | FPR at 5× | std | AEWMA raw β | E5-b0836aec31 | 1.02 ± 0.14 | 0.00 | 0 / 450 | 0 / 0 / 50 | 0 |
| 10 | 1 | FPR at 5× | std | AEWMA normalized β | E5-d755bec9d2 | 11.36 ± 0.48 | 0.00 | 0 / 450 | 0 / 0 / 50 | 0 |
| 10 | 1 | FPR at 5× | std | Static | E5-4f65c60842 | 8.24 ± 0.43 | 0.00 | 0 / 450 | 0 / 0 / 50 | 50 |
| 10 | 1 | FPR at 5× | variance | AEWMA raw β | E5-b615b2b89a | 1.00 ± 0.00 | 0.00 | 0 / 450 | 0 / 0 / 50 | 0 |
| 10 | 1 | FPR at 5× | variance | AEWMA normalized β | E5-dd287d4d0e | 11.00 ± 0.00 | 0.00 | 0 / 450 | 0 / 0 / 50 | 0 |
| 10 | 1 | FPR at 5× | variance | Static | E5-fd135d8766 | 8.08 ± 0.27 | 0.00 | 0 / 450 | 0 / 0 / 50 | 50 |
| 50 | 7 | TtD | – | AEWMA raw β | E5-f88a5a3eab | 1.00 ± 0.00 | 0.00 | – | 0 / 0 / 50 | 0 |
| 50 | 7 | TtD | – | AEWMA normalized β | E5-f16ba97128 | 11.95 ± 0.08 | 0.00 | – | 0 / 0 / 50 | 0 |
| 50 | 7 | TtD | – | Static | E5-45ed45725f | 8.01 ± 0.03 | 0.00 | – | 0 / 0 / 50 | 50 |
| 50 | 7 | FPR at 5× | std | AEWMA raw β | E5-f428bc585a | 1.00 ± 0.00 | 0.00 | 0 / 2150 | 0 / 0 / 50 | 0 |
| 50 | 7 | FPR at 5× | std | AEWMA normalized β | E5-39efb49ca1 | 11.99 ± 0.03 | 96.00 | 2064 / 2150 | 48 / 0 / 2 | 0 |
| 50 | 7 | FPR at 5× | std | Static | E5-b338cddaea | 8.10 ± 0.28 | 0.00 | 0 / 2150 | 0 / 0 / 50 | 50 |
| 50 | 7 | FPR at 5× | variance | AEWMA raw β | E5-391afeab34 | 1.00 ± 0.00 | 0.00 | 0 / 2150 | 0 / 0 / 50 | 0 |
| 50 | 7 | FPR at 5× | variance | AEWMA normalized β | E5-67c1b3f89e | 11.96 ± 0.08 | 0.00 | 0 / 2150 | 0 / 0 / 50 | 0 |
| 50 | 7 | FPR at 5× | variance | Static | E5-c9e7df2d36 | 8.02 ± 0.06 | 0.00 | 0 / 2150 | 0 / 0 / 50 | 50 |

Floor rounding matters at N = 10: one attacker has no coalition and raises α. At N = 50, 7 versus 8 attackers changes little.

### 3.8 Extension: N = 40 and 60

**EXTENSION, outside the paper's headline table.**

| N | |A| | Design | γ reading | Method | Cell | TtD ± SD | FPR ever % | Flagged / denominator | Runs all / some / none flagged | Degenerate runs |
|---|---|---|---|---|---|---|---|---|---|---|
| 40 | 6 | TtD | – | AEWMA raw β | E5-6db932c204 | 1.00 ± 0.00 | 0.00 | – | 0 / 0 / 50 | 0 |
| 40 | 6 | TtD | – | AEWMA normalized β | E5-54106d95e3 | 12.00 ± 0.00 | 0.00 | – | 0 / 0 / 50 | 0 |
| 40 | 6 | TtD | – | Static | E5-240b700193 | 8.01 ± 0.06 | 0.00 | – | 0 / 0 / 50 | 50 |
| 40 | 6 | FPR at 5× | std | AEWMA raw β | E5-bf437f9313 | 1.00 ± 0.00 | 0.00 | 0 / 1700 | 0 / 0 / 50 | 0 |
| 40 | 6 | FPR at 5× | std | AEWMA normalized β | E5-07e38207c8 | 12.67 ± 0.21 | 84.00 | 1428 / 1700 | 42 / 0 / 8 | 0 |
| 40 | 6 | FPR at 5× | std | Static | E5-7be2cffe24 | 8.10 ± 0.23 | 0.00 | 0 / 1700 | 0 / 0 / 50 | 50 |
| 40 | 6 | FPR at 5× | variance | AEWMA raw β | E5-764376a3a8 | 1.00 ± 0.00 | 0.00 | 0 / 1700 | 0 / 0 / 50 | 0 |
| 40 | 6 | FPR at 5× | variance | AEWMA normalized β | E5-eaa78976b5 | 12.00 ± 0.00 | 0.00 | 0 / 1700 | 0 / 0 / 50 | 0 |
| 40 | 6 | FPR at 5× | variance | Static | E5-e582cba940 | 8.03 ± 0.13 | 0.00 | 0 / 1700 | 0 / 0 / 50 | 50 |
| 60 | 9 | TtD | – | AEWMA raw β | E5-0bdcfcfe45 | 1.00 ± 0.00 | 0.00 | – | 0 / 0 / 50 | 0 |
| 60 | 9 | TtD | – | AEWMA normalized β | E5-ee755c4243 | 12.00 ± 0.00 | 0.00 | – | 0 / 0 / 50 | 0 |
| 60 | 9 | TtD | – | Static | E5-985902e1f5 | 8.01 ± 0.03 | 0.00 | – | 0 / 0 / 50 | 50 |
| 60 | 9 | FPR at 5× | std | AEWMA raw β | E5-8cb0f02fd9 | 1.00 ± 0.00 | 0.00 | 0 / 2550 | 0 / 0 / 50 | 0 |
| 60 | 9 | FPR at 5× | std | AEWMA normalized β | E5-617642adad | 12.84 ± 0.13 | 94.00 | 2397 / 2550 | 47 / 0 / 3 | 0 |
| 60 | 9 | FPR at 5× | std | Static | E5-76c786ef15 | 8.14 ± 0.31 | 0.00 | 0 / 2550 | 0 / 0 / 50 | 50 |
| 60 | 9 | FPR at 5× | variance | AEWMA raw β | E5-9b29e7e9ca | 1.00 ± 0.00 | 0.00 | 0 / 2550 | 0 / 0 / 50 | 0 |
| 60 | 9 | FPR at 5× | variance | AEWMA normalized β | E5-09f197b275 | 12.02 ± 0.05 | 0.00 | 0 / 2550 | 0 / 0 / 50 | 0 |
| 60 | 9 | FPR at 5× | variance | Static | E5-21ef6d57eb | 8.05 ± 0.12 | 0.00 | 0 / 2550 | 0 / 0 / 50 | 50 |

## 4. E6: coordinated attackers

**Design:** N = 20, |A| ∈ {3, 5, 7}, attack from round 100, no volatility, 100 runs. Primary cells use highest-ID attackers (A-28, our frozen assumption). Random and lowest IDs are sensitivities.

### 4.1 Primary

| |A| | Method | Cell | Paper TtD | Ours, mean ± SD | 95% CI | Runs in TtD | Complete / partial / none | Coverage % | FPR ever % ± SD | Flagged / denominator | Pre-flagged |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | AEWMA raw β | E6-c1e9e5419d | 1.7 ± 0.5 | 1.00 ± 0.00 | [1.00, 1.00] | 100 | 100 / 0 / 0 | 100.0 | 0.00 ± 0.00 | 0 / 1700 | 0 |
| 3 | AEWMA normalized β | E6-4d2c7d79f2 | 1.7 ± 0.5 | 12.03 ± 0.11 | [12.01, 12.05] | 100 | 100 / 0 / 0 | 100.0 | 0.00 ± 0.00 | 0 / 1700 | 0 |
| 3 | Static | E6-20c2903d22 | 8.4 | 8.04 ± 0.13 | [8.01, 8.06] | 100 | 100 / 0 / 0 | 100.0 | 0.00 ± 0.00 | 0 / 1700 | 0 |
| 5 | AEWMA raw β | E6-74816f2264 | 2.0 | 1.78 ± 0.21 | [1.73, 1.82] | 100 | 100 / 0 / 0 | 100.0 | 0.00 ± 0.00 | 0 / 1500 | 0 |
| 5 | AEWMA normalized β | E6-d5bf1eb62d | 2.0 | 14.96 ± 0.09 | [14.94, 14.98] | 100 | 100 / 0 / 0 | 100.0 | 0.00 ± 0.00 | 0 / 1500 | 0 |
| 5 | Static | E6-78c2ed2ecc | not stated | 8.04 ± 0.12 | [8.01, 8.06] | 100 | 100 / 0 / 0 | 100.0 | 0.00 ± 0.00 | 0 / 1500 | 0 |
| 7 | AEWMA raw β | E6-844c64792c | 2.0 | 2.00 ± 0.00 | [2.00, 2.00] | 100 | 100 / 0 / 0 | 100.0 | 0.00 ± 0.00 | 0 / 1300 | 0 |
| 7 | AEWMA normalized β | E6-2c411ec7b4 | 2.0 | 16.00 ± 0.00 | [16.00, 16.00] | 100 | 100 / 0 / 0 | 100.0 | 0.00 ± 0.00 | 0 / 1300 | 0 |
| 7 | Static | E6-9a64a01135 | 10.7 | 8.03 ± 0.09 | [8.01, 8.05] | 100 | 100 / 0 / 0 | 100.0 | 0.00 ± 0.00 | 0 / 1300 | 0 |

![E6 TtD against attackers](phase5_evidence/figures/fig_E6_coordinated_ttd.png)

Paired comparisons, same reports:

| Attacker-runs counted | Comparison | Status | AEWMA | Static | Paired difference | 95% CI | Seeds | Reduction % (DERIVED) |
|---|---|---|---|---|---|---|---|---|
| 300 | AEWMA raw β vs static | COMPLETE_COMPARABLE | 1.000 | 8.037 | -7.037 | [-7.063, -7.010] | 100 | 87.6 |
| 300 | AEWMA normalized β vs static | COMPLETE_COMPARABLE | 12.030 | 8.037 | 3.993 | [3.959, 4.027] | 100 | -49.7 |
| 500 | AEWMA raw β vs static | COMPLETE_COMPARABLE | 1.776 | 8.036 | -6.260 | [-6.306, -6.214] | 100 | 77.9 |
| 500 | AEWMA normalized β vs static | COMPLETE_COMPARABLE | 14.960 | 8.036 | 6.924 | [6.895, 6.953] | 100 | -86.2 |
| 700 | AEWMA raw β vs static | COMPLETE_COMPARABLE | 2.000 | 8.030 | -6.030 | [-6.047, -6.013] | 100 | 75.1 |
| 700 | AEWMA normalized β vs static | COMPLETE_COMPARABLE | 16.000 | 8.030 | 7.970 | [7.953, 7.987] | 100 | -99.3 |

### 4.2 σ, α and consensus membership

| |A| | Method | Mean σ_t, rounds 100–139 | α_t at round 100 | TtD | Attacker-in-set rounds |
|---|---|---|---|---|---|
| 3 | AEWMA raw β | 1.0723 | 0.3860 | 1.000 | 0.00 |
| 3 | AEWMA normalized β | 1.0723 | 0.0358 | 12.030 | 0.12 |
| 5 | AEWMA raw β | 1.2998 | 0.3478 | 1.776 | 0.00 |
| 5 | AEWMA normalized β | 1.2998 | 0.0298 | 14.960 | 0.92 |
| 7 | AEWMA raw β | 1.4316 | 0.3290 | 2.000 | 0.00 |
| 7 | AEWMA normalized β | 1.4316 | 0.0271 | 16.000 | 1.00 |

The paper says σ_t rises and α_t "decreases slightly" with |A|. Both hold: under raw β, α goes from 0.386 to 0.329. Raw β crosses the flag threshold at α ≈ 0.35 (Phase 3 D1, E4 D6): 0.348 at |A| = 5 gives the mixed 1.78, and 0.329 at |A| = 7 gives 2.00.

### 4.3 Attacker identity

| |A| | IDs | Method | Cell | TtD ± SD | Complete / partial / none | Coverage % | KM mean | FPR ever % ± SD | Flagged / denominator | Node 0 attacker runs | Flagged runs: node 0 attacker / honest | Singleton-set rounds | Attacker-in-set rounds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | highest | AEWMA raw β | E6-c1e9e5419d | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 | 0 | 0 / 0 | 0.000 | 0.00 |
| 3 | highest | AEWMA normalized β | E6-4d2c7d79f2 | 12.03 ± 0.11 | 100 / 0 / 0 | 100.0 | 12.03 | 0.00 ± 0.00 | 0 / 1700 | 0 | 0 / 0 | 0.000 | 0.12 |
| 3 | highest | Static | E6-20c2903d22 | 8.04 ± 0.13 | 100 / 0 / 0 | 100.0 | 8.04 | 0.00 ± 0.00 | 0 / 1700 | 0 | 0 / 0 | 0.948 | 0.00 |
| 3 | random | AEWMA raw β | E6-5d0fb87bee | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 | 19 | 0 / 0 | 0.000 | 0.00 |
| 3 | random | AEWMA normalized β | E6-772bc51a23 | 12.03 ± 0.11 | 100 / 0 / 0 | 100.0 | 12.03 | 0.00 ± 0.00 | 0 / 1700 | 19 | 0 / 0 | 0.000 | 0.28 |
| 3 | random | Static | E6-2bea00bee9 | 8.01 ± 0.06 | 81 / 19 / 0 | 81.0 | 14.09 | 19.00 ± 39.43 | 323 / 1700 | 19 | 19 / 0 | 0.948 | 7.60 |
| 3 | lowest | AEWMA raw β | E6-1bbca782df | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 | 100 | 0 / 0 | 0.000 | 0.00 |
| 3 | lowest | AEWMA normalized β | E6-d87dda8507 | 12.03 ± 0.10 | 100 / 0 / 0 | 100.0 | 12.03 | 0.00 ± 0.00 | 0 / 1700 | 100 | 0 / 0 | 0.000 | 0.30 |
| 3 | lowest | Static | E6-57bd24809c | – | 0 / 100 / 0 | 0.0 | 40.00 | 100.00 ± 0.00 | 1700 / 1700 | 100 | 100 / 0 | 0.948 | 40.00 |
| 5 | highest | AEWMA raw β | E6-74816f2264 | 1.78 ± 0.21 | 100 / 0 / 0 | 100.0 | 1.78 | 0.00 ± 0.00 | 0 / 1500 | 0 | 0 / 0 | 0.000 | 0.00 |
| 5 | highest | AEWMA normalized β | E6-d5bf1eb62d | 14.96 ± 0.09 | 100 / 0 / 0 | 100.0 | 14.96 | 0.00 ± 0.00 | 0 / 1500 | 0 | 0 / 0 | 0.000 | 0.92 |
| 5 | highest | Static | E6-78c2ed2ecc | 8.04 ± 0.12 | 100 / 0 / 0 | 100.0 | 8.04 | 0.00 ± 0.00 | 0 / 1500 | 0 | 0 / 0 | 0.948 | 0.00 |
| 5 | random | AEWMA raw β | E6-c444bda1e7 | 1.78 ± 0.20 | 100 / 0 / 0 | 100.0 | 1.78 | 0.00 ± 0.00 | 0 / 1500 | 29 | 0 / 0 | 0.000 | 0.00 |
| 5 | random | AEWMA normalized β | E6-595710b17d | 14.97 ± 0.09 | 100 / 0 / 0 | 100.0 | 14.97 | 0.00 ± 0.00 | 0 / 1500 | 29 | 0 / 0 | 0.000 | 0.97 |
| 5 | random | Static | E6-579d9daa8d | 8.03 ± 0.09 | 71 / 29 / 0 | 71.0 | 17.30 | 29.00 ± 45.60 | 435 / 1500 | 29 | 29 / 0 | 0.948 | 11.60 |
| 5 | lowest | AEWMA raw β | E6-b1f5bf04f8 | 1.81 ± 0.21 | 100 / 0 / 0 | 100.0 | 1.81 | 0.00 ± 0.00 | 0 / 1500 | 100 | 0 / 0 | 0.000 | 0.00 |
| 5 | lowest | AEWMA normalized β | E6-8a19545832 | 14.97 ± 0.07 | 100 / 0 / 0 | 100.0 | 14.97 | 0.00 ± 0.00 | 0 / 1500 | 100 | 0 / 0 | 0.000 | 1.00 |
| 5 | lowest | Static | E6-96ad36f35c | – | 0 / 100 / 0 | 0.0 | 40.00 | 100.00 ± 0.00 | 1500 / 1500 | 100 | 100 / 0 | 0.948 | 40.00 |
| 7 | highest | AEWMA raw β | E6-844c64792c | 2.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 2.00 | 0.00 ± 0.00 | 0 / 1300 | 0 | 0 / 0 | 0.000 | 0.00 |
| 7 | highest | AEWMA normalized β | E6-2c411ec7b4 | 16.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 16.00 | 0.00 ± 0.00 | 0 / 1300 | 0 | 0 / 0 | 0.000 | 1.00 |
| 7 | highest | Static | E6-9a64a01135 | 8.03 ± 0.09 | 100 / 0 / 0 | 100.0 | 8.03 | 0.00 ± 0.00 | 0 / 1300 | 0 | 0 / 0 | 0.948 | 0.00 |
| 7 | random | AEWMA raw β | E6-e5c992de2d | 2.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 2.00 | 0.00 ± 0.00 | 0 / 1300 | 42 | 0 / 0 | 0.000 | 0.00 |
| 7 | random | AEWMA normalized β | E6-87346246ad | 16.00 ± 0.01 | 100 / 0 / 0 | 100.0 | 16.00 | 0.00 ± 0.00 | 0 / 1300 | 42 | 0 / 0 | 0.000 | 1.00 |
| 7 | random | Static | E6-5002a18a26 | 8.02 ± 0.05 | 58 / 42 / 0 | 58.0 | 21.45 | 42.00 ± 49.60 | 546 / 1300 | 42 | 42 / 0 | 0.948 | 16.80 |
| 7 | lowest | AEWMA raw β | E6-87db57a811 | 2.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 2.00 | 0.00 ± 0.00 | 0 / 1300 | 100 | 0 / 0 | 0.000 | 0.00 |
| 7 | lowest | AEWMA normalized β | E6-672b8c3347 | 16.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 16.00 | 0.00 ± 0.00 | 0 / 1300 | 100 | 0 / 0 | 0.000 | 1.00 |
| 7 | lowest | Static | E6-a60b6eaf7e | – | 0 / 100 / 0 | 0.0 | 40.00 | 100.00 ± 0.00 | 1300 / 1300 | 100 | 100 / 0 | 0.948 | 40.00 |

- **Static:** across all random-ID and low-ID cells, a run has honest flags if and only if node 0 is an attacker. Random IDs give node 0 as an attacker in 19, 29 and 42 of 100 runs, matching FPR of 19%, 29% and 42%. Low IDs give 100% FPR and 0% detection at every |A|, with first flags at round 107. Censoring is high in those cells, so the static TtD means cover only the complete runs.
- **AEWMA:** identity barely changes TtD here, and no honest flags occur without volatility.
- **Paired status:** of 36 paired TtD rows, 12 are complete, 12 conditional and 12 not comparable. No reduction is reported for the last two groups.

**Not a Byzantine-tolerance result.** Detection at |A| = 7 (35%) under raw β doesn't establish tolerance of coalitions in general. E6 has no volatility, and Phase 3 and E5 show attacker coalitions can capture the consensus set under volatility in this setup.

## 5. Computational scaling

The paper claims O(N²) per round because of pairwise updates, with 4,950 updates at N = 100. The count N(N − 1)/2 is exact.

**Official run timing,** from `timing.csv`, including metrics and gzip writes, single process on an Apple M2 with 8 GB:

| N | Method | Pairwise updates per round | Cells | Seconds per run, mean | Lowest cell | Highest cell |
|---|---|---|---|---|---|---|
| 10 | aewma | 45 | 20 | 0.0216 | 0.0196 | 0.0241 |
| 10 | static | 45 | 10 | 0.0135 | 0.0124 | 0.0160 |
| 20 | aewma | 190 | 32 | 0.0361 | 0.0316 | 0.0395 |
| 20 | static | 190 | 16 | 0.0186 | 0.0170 | 0.0199 |
| 40 | aewma | 780 | 6 | 0.0641 | 0.0589 | 0.0684 |
| 40 | static | 780 | 3 | 0.0247 | 0.0229 | 0.0256 |
| 50 | aewma | 1225 | 20 | 0.0850 | 0.0743 | 0.1017 |
| 50 | static | 1225 | 10 | 0.0326 | 0.0267 | 0.0528 |
| 60 | aewma | 1770 | 6 | 0.1072 | 0.0927 | 0.1181 |
| 60 | static | 1770 | 3 | 0.0352 | 0.0324 | 0.0368 |
| 100 | aewma | 4950 | 14 | 0.2051 | 0.1817 | 0.2437 |
| 100 | static | 4950 | 7 | 0.0549 | 0.0494 | 0.0644 |

**Component profile.** DERIVED, post-hoc, not official: 5 registered seeds, E5 TtD design, one warm-up pass then 3 timed passes, 140 rounds. Timing wrappers add small overhead. See `derived/timing_environment.json`.

| N | Method | Pairs | Whole round, µs | Edge update | Graph threshold | Greedy MIS | Trust | Slashing | Consensus | Other | Peak MiB, one run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | aewma | 45 | 126.4 | 6.8 | 2.3 | 72.0 | 8.1 | 3.7 | 14.4 | 19.2 | 0.11 |
| 20 | aewma | 190 | 206.0 | 7.5 | 2.5 | 144.3 | 10.9 | 5.3 | 15.8 | 19.6 | 0.19 |
| 40 | aewma | 780 | 433.7 | 10.9 | 3.2 | 337.1 | 27.7 | 9.6 | 21.6 | 23.7 | 0.37 |
| 50 | aewma | 1225 | 499.4 | 11.0 | 3.3 | 410.7 | 22.9 | 10.4 | 20.3 | 20.8 | 0.48 |
| 60 | aewma | 1770 | 636.6 | 12.9 | 3.5 | 535.2 | 28.8 | 12.2 | 22.3 | 21.7 | 0.59 |
| 100 | aewma | 4950 | 1360.6 | 25.0 | 4.9 | 1198.9 | 59.7 | 19.0 | 29.6 | 23.6 | 1.16 |
| 10 | static | 45 | 64.5 | 5.2 | 2.3 | 15.2 | 6.7 | 3.7 | 12.5 | 18.9 | 0.09 |
| 20 | static | 190 | 68.6 | 5.4 | 2.5 | 17.4 | 6.8 | 5.1 | 12.5 | 18.9 | 0.15 |
| 40 | static | 780 | 84.1 | 7.4 | 3.1 | 23.7 | 7.5 | 8.6 | 13.4 | 20.4 | 0.28 |
| 50 | static | 1225 | 85.9 | 7.9 | 3.1 | 25.9 | 7.3 | 9.9 | 12.6 | 19.4 | 0.36 |
| 60 | static | 1770 | 95.9 | 9.3 | 3.5 | 30.2 | 7.7 | 11.7 | 13.1 | 20.3 | 0.45 |
| 100 | static | 4950 | 136.5 | 18.4 | 4.9 | 51.2 | 8.9 | 18.0 | 13.7 | 21.5 | 0.85 |

![Round time against N](phase5_evidence/figures/fig_timing_vs_N.png)

Log-log slopes across N = 10–100:

| Method | Quantity | N values | Log-log slope on N |
|---|---|---|---|
| aewma | seconds per run | 6 | 1.01 |
| aewma | edge weight update | 6 | 0.52 |
| aewma | graph thresholding | 6 | 0.31 |
| aewma | greedy MIS | 6 | 1.20 |
| aewma | trust averages | 6 | 0.85 |
| aewma | slashing | 6 | 0.71 |
| aewma | consensus value | 6 | 0.30 |
| aewma | other | 6 | 0.09 |
| static | seconds per run | 6 | 0.30 |
| static | edge weight update | 6 | 0.50 |
| static | graph thresholding | 6 | 0.30 |
| static | greedy MIS | 6 | 0.49 |
| static | trust averages | 6 | 0.11 |
| static | slashing | 6 | 0.69 |
| static | consensus value | 6 | 0.04 |
| static | other | 6 | 0.05 |

**Reading these results:**

- **The measured slope is not a complexity result.** AEWMA whole-round slope is about 1.0 and static about 0.3, below 2. Over this small range, vectorized NumPy and constant per-round overhead hide the N² growth. Nothing here contradicts the O(N²) operation count, and it doesn't verify asymptotic behaviour either.
- **Edge updates aren't the main cost in this implementation.** Greedy MIS takes 88% of AEWMA round time at N = 100, against about 2% for edge updates. Its slope is the steepest, about 1.2.
- **The two methods differ because of their graphs.** Static's complete graph ends greedy after one pick, while AEWMA's sparse graph needs many.
- **Scope:** this is greedy only. Exact MIS isn't timed at any N in this phase. Hardware, and the implementation language, set these absolute times, and they say nothing about on-chain cost.

## 6. Comparison with the published values

`phase5_evidence/published_target_comparison.csv` holds every comparison.

| Claim | Paper | Ours | Same metric? | Status |
|---|---|---|---|---|
| TtD N = 10 | 1.0 ± 0.0 | Raw 1.00 ± 0.00; normalized 14.65 ± 0.38 | Yes, with A-19's 2 attackers; integer unknown | Raw matches |
| TtD N = 20 | 1.8 ± 0.4 | Raw 1.00 ± 0.00; normalized 12.03 ± 0.10 | Yes | Not reproduced |
| TtD N = 50 | 1.7 ± 0.5 | Raw 1.00 ± 0.00; normalized 12.00 ± 0.00 | Yes | Not reproduced |
| TtD N = 100 | 1.9 ± 0.3 | Raw 1.00 ± 0.00; normalized 12.00 ± 0.00 | Yes | Not reproduced |
| Mean TtD ≤ 1.9 at every N | Yes | Raw yes; normalized no | Yes | Raw holds |
| Detection independent of scale | Yes | Raw yes; normalized yes at fixed fraction | Yes | Holds at fixed attacker fraction |
| AEWMA FPR at 5× < 0.15% | Every N | SD: raw 66, 2, 0, 0%; normalized 64, 76, 96, 98%. Variance: 0% | Assumed: A-14, A-12, A-13 | SD: no. Variance: consistent, but no flag occurs |
| AEWMA FPR at N = 100 | 0.12% | SD: raw 0%; normalized 98%. Variance: 0% | Assumed | Not reproduced |
| Static FPR at 5× | 5.4–8.7% | 0% at every N, both readings | Assumed | Not reproduced |
| O(N²) from pairwise updates; 4,950 at N = 100 | Yes | Count exact; greedy MIS dominates measured time | Count yes; time no | Count holds |
| E6 AEWMA \|A\| = 3 | 1.7 ± 0.5 | Raw 1.00 ± 0.00; normalized 12.03 ± 0.11 | Yes | Not reproduced |
| E6 AEWMA \|A\| = 5 | 2.0 | Raw 1.78 ± 0.21; normalized 14.96 ± 0.09 | Yes | Raw close, not equal |
| E6 AEWMA \|A\| = 7 | 2.0 | Raw 2.00 ± 0.00; normalized 16.00 ± 0.00 | Yes | **Raw matches** |
| E6 static \|A\| = 3 → 7 | 8.4 → 10.7 | 8.04 → 8.03 | Yes | Not reproduced; flat |
| Reduction at \|A\| = 7 | 81% | Raw 75.1%; normalized −99.2% | Yes, DERIVED | Not reproduced |
| Detection within 2 rounds at \|A\| = 7 | Yes | Raw yes; normalized no | Yes | Raw holds |

**Arithmetic on the paper's values (DERIVED):** 0.12% at N = 100 equals about 5 honest flags across the 4,250 pooled node-runs, which implies some partial flagging. All 338 flagged runs here flag every honest node, so that pattern never occurs in E5.

## 7. Discrepancies and their explanations

Labels are as before: **EVIDENCED** (validated records or project replays), **DERIVED** (calculated, not separately simulated), **HYPOTHESIS** (consistent, untested) and **UNRESOLVED**. No hypothesis was tested by changing a parameter.

### D1. E5 TtD: 1.00 against 1.7–1.9

- **EVIDENCED.** Raw α at round 100 is 0.364–0.386 at all primary N, above the flag threshold of about 0.351, so all attackers cross in round 1.
- **HYPOTHESIS.** The paper's configuration may sit nearer the threshold. Phase 4's raw β = 1.2 observation gave 1.59. Nothing is adopted from that.
- **UNRESOLVED.** Why the paper's N = 10 alone is 1.0. Its attacker count there isn't stated, and in this reproduction both 1 and 2 attackers give 1.00 under raw β.

### D2. E5 FPR: AEWMA

- **EVIDENCED (project-generated).** Attackers-only rounds in every flag round.
- **DERIVED and HYPOTHESIS.** Sec. 3.5.
- **HYPOTHESIS.** A larger θ or non-identical attacker reports would change the rule, as Phase 3 showed for θ at N = 20. E5 has no θ or attack-noise factor.
- **UNRESOLVED.** Whether the paper's setup has this failure mode at all.

### D3. E5 FPR: static, 0% against 5.4–8.7%

- **EVIDENCED.** The 40-round exposure leaves honest weight below the flag threshold, as Phase 3 D3 showed at N = 20. This holds at every N here, because C_t = {0} makes each node's weight a single pair's.
- **HYPOTHESIS.** The paper's exposure or graph may differ. Unresolved, as in Phase 3.

### D4. E6 static: flat against 8.4 → 10.7

- **DERIVED and EVIDENCED.** With C_t = {0}, an attacker's average weight is its weight to node 0, growing by about δ per round whatever |A| is. Eq. 2 has no volatility term, and TtD stays at 8.03–8.04.
- **UNRESOLVED.** The paper attributes the rise to "the volatility normalization", which Eq. 2 doesn't contain (A-27, recorded as not identifiable). A non-degenerate consensus set could produce a dependence on |A|, but this is untested.

### D5. E6 raw β: 1.00 / 1.78 / 2.00 against 1.7 / 2.0 / 2.0

- **EVIDENCED.** The shape agrees at |A| = 5 and 7, driven by α falling past about 0.35.
- **HYPOTHESIS.** The paper's curve looks like ours shifted to reach the threshold at a smaller |A|. This fits D1, and doesn't identify a cause. **Agreement at |A| = 7 alone doesn't validate the raw-β reading:** the same reading's E5 and E2 FPR results disagree with the paper.

## 8. Limitations and unresolved assumptions

| ID | Assumption | Effect seen here |
|---|---|---|
| A-01 | β raw vs normalized | Decisive: E5 and E6 TtD differ by about 10 rounds; FPR moves in opposite directions with N |
| A-03 | γ on SD vs variance | Decisive: all FPR is 0% under variance |
| A-04 | θ = 3μ_d, unspecified in the paper, provisional | Sets the capture condition and static degeneracy. **E5 and E6 have no θ factor** |
| A-05 | Greedy, lowest-index ties | Sets who wins degree ties, and the rule in Sec. 3.5 |
| A-10 | Exact y + δ attacks | Creates the coalition |
| A-11 | Synthetic truth | Not a historical-data reproduction |
| A-12, A-13, A-31 | FPR window, active attackers, inherited E2 design | FPR occurs only with active attackers |
| A-15 | Slashing rule | All stake figures hold only under this assumption, and it is not a property of the authors' contract |
| A-19 | Integer attacker counts | Large at N = 10 |
| A-27 | Static "volatility normalization" | Can't be identified; see D4 |
| A-28 | Highest-ID attackers | Strong effect on static; no E5 identity cells |

**Statistical limits:**

- **Bounded outcomes.** Frozen t-intervals are correct as registered but can leave 0–100%. **A negative bound is not a possible FPR.** Five cells do so here, with supplementary post-hoc intervals below.
- **Run-level clustering.** Flags are all-or-none per run, so pooled denominators are not independent trials.
- **Sample size.** E5 uses 50 runs per cell, so a zero still allows up to 7.11% of runs at the exact 95% limit.
- **Multiplicity.** E5 and E6 compare many correlated cells on shared seeds without adjustment. Patterns across N and |A| are descriptive.
- **Zero comparator.** All 320 E5 improvement ratios are undefined and aren't reported as reductions.

| Cell | Setting | FPR % | Frozen t-interval % | Affected runs | Post-hoc exact % |
|---|---|---|---|---|---|
| E5-f660393051 | N = 20, AEWMA raw β, std | 2 | [-2.02, 6.02] | 1 of 50 | [0.05, 10.65] |
| E5-38c434315b | N = 50, AEWMA normalized β, std | 96 | [90.37, 101.63] | 48 of 50 | [86.29, 99.51] |
| E5-7a60383681 | N = 100, AEWMA normalized β, std | 98 | [93.98, 102.02] | 49 of 50 | [89.35, 99.95] |
| E5-39efb49ca1 | N = 50, AEWMA normalized β, std | 96 | [90.37, 101.63] | 48 of 50 | [86.29, 99.51] |
| E5-617642adad | N = 60, AEWMA normalized β, std | 94 | [87.18, 100.82] | 47 of 50 | [83.45, 98.75] |

**Other limits:**

- **Project-generated evidence.** The audit, degree checks, timing profile, seed agreement and all replays come from this project's code and have not been independently executed.
- **Stake figures** depend on A-15.
- **Full traces are limited** to 2 seeds of primary cells.
- **Timing** covers one machine and one small range, under an implementation not optimized for this.
- **Exact MIS** is not audited outside N = 20.
- **Paper values** in E5 and E6 are stated in text. Implementation details aren't given, and the authors' code wasn't consulted.
- **Not a full reproduction:** simulation only, no Solidity.
- **Phase 6 not started.**

## 9. Evidence

Under `reports/published/phase5_evidence/`; see its `README.md` for hashes and the archive location. Backup status for all three archives is in `reports/published/RAW_ARCHIVE_STATUS.md`. **The Phase 5 archive has one copy on this Mac; further backups were deferred by the user.**

| Item | Path |
|---|---|
| Official tables and manifests | `official/` |
| Published-target comparison | `published_target_comparison.csv` |
| Release, validation, verify and rerun logs; test results | `logs/` |
| DERIVED evidence | `derived/` |
| Figures | `figures/` |
| Sample traces | `sample_traces/` |
| Frozen configuration | `frozen_config_hashes.txt` |
| Generators | `reports/published/scripts/phase5_*` |

## Appendix: all E5 and E6 cells

C/P/N = runs complete / partial censored / none eligible. FPR columns use each cell's primary window. Only PRIMARY-BY-PROVENANCE cells are primary. In E5, dormant and no-attacker cells also carry the MANDATORY-ALTERNATIVE label, shown in the official tables. EXTENSION cells are outside the paper's headline table. The official CSVs hold every column.

#### E5: PRIMARY-BY-PROVENANCE (84 cells)

| Cell | Label | Method | N | |A| | Attackers | IDs | γ reading | γ | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Flag/denom | End % | Node-round % | Pre-exist | Stake lost % | Degenerate | Singleton |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E5-3b60640786 | PRIMARY-BY-PROVENANCE | AEWMA raw β | 10 | 2 | active | highest | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-d1cb59e91e | PRIMARY-BY-PROVENANCE | AEWMA normalized β | 10 | 2 | active | highest | – | – | 14.65 ± 0.38 | [14.54, 14.76] | 50/0/0 | 100.0 | 14.65 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-53bbcf282c | PRIMARY-BY-PROVENANCE | Static | 10 | 2 | active | highest | – | – | 8.05 ± 0.15 | [8.01, 8.09] | 50/0/0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.956 |
| E5-ba4f26d737 | TEXTUAL-ANCHOR | AEWMA raw β | 10 | 2 | active | highest | std | 5 | 1.29 ± 0.43 | [1.17, 1.41] | 50/0/0 | 100.0 | 1.29 | 0/0 | 66.00 ± 47.85 | [52.40, 79.60] | 264/400 | 2.00 | 4.650 | 0 | 63.96 | 0/50 | 0.000 |
| E5-a9beb68e17 | TEXTUAL-ANCHOR | AEWMA normalized β | 10 | 2 | active | highest | std | 5 | 14.86 ± 0.25 | [14.79, 14.93] | 50/0/0 | 100.0 | 14.86 | 0/0 | 64.00 ± 48.49 | [50.22, 77.78] | 256/400 | 54.00 | 7.600 | 0 | 61.66 | 0/50 | 0.000 |
| E5-e1208bf02d | TEXTUAL-ANCHOR | Static | 10 | 2 | active | highest | std | 5 | 8.21 ± 0.37 | [8.11, 8.31] | 50/0/0 | 100.0 | 8.21 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.956 |
| E5-836278b749 | CROSS-READING | AEWMA raw β | 10 | 2 | active | highest | var | 5 | 1.08 ± 0.27 | [1.00, 1.16] | 50/0/0 | 100.0 | 1.08 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-259ad53f84 | CROSS-READING | AEWMA normalized β | 10 | 2 | active | highest | var | 5 | 14.71 ± 0.35 | [14.61, 14.81] | 50/0/0 | 100.0 | 14.71 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-875fa72329 | CROSS-READING | Static | 10 | 2 | active | highest | var | 5 | 8.08 ± 0.23 | [8.01, 8.15] | 50/0/0 | 100.0 | 8.08 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.956 |
| E5-d37dd10395 | TEXTUAL-ANCHOR | AEWMA raw β | 10 | 2 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-62b1f6bc77 | TEXTUAL-ANCHOR | AEWMA normalized β | 10 | 2 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.078 |
| E5-ce17ff15c0 | TEXTUAL-ANCHOR | Static | 10 | 2 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.956 |
| E5-f512502df0 | CROSS-READING | AEWMA raw β | 10 | 2 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-237472af14 | CROSS-READING | AEWMA normalized β | 10 | 2 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-e0bbd71100 | CROSS-READING | Static | 10 | 2 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/400 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.956 |
| E5-f26c536c92 | TEXTUAL-ANCHOR | AEWMA raw β | 10 | 2 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/500 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-31e4bbda39 | TEXTUAL-ANCHOR | AEWMA normalized β | 10 | 2 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/500 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.078 |
| E5-a7f941f2ce | TEXTUAL-ANCHOR | Static | 10 | 2 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/500 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.956 |
| E5-a0d740dad9 | CROSS-READING | AEWMA raw β | 10 | 2 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/500 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-3cbd409424 | CROSS-READING | AEWMA normalized β | 10 | 2 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/500 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-1fe3191c77 | CROSS-READING | Static | 10 | 2 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/500 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.956 |
| E5-02588ec9ec | PRIMARY-BY-PROVENANCE | AEWMA raw β | 20 | 3 | active | highest | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-1a69092a06 | PRIMARY-BY-PROVENANCE | AEWMA normalized β | 20 | 3 | active | highest | – | – | 12.03 ± 0.10 | [12.00, 12.06] | 50/0/0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-c9bd3d4d5e | PRIMARY-BY-PROVENANCE | Static | 20 | 3 | active | highest | – | – | 8.02 ± 0.08 | [8.00, 8.04] | 50/0/0 | 100.0 | 8.02 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.948 |
| E5-f660393051 | TEXTUAL-ANCHOR | AEWMA raw β | 20 | 3 | active | highest | std | 5 | 1.01 ± 0.05 | [0.99, 1.02] | 50/0/0 | 100.0 | 1.01 | 0/0 | 2.00 ± 14.14 | [-2.02, 6.02] | 17/850 | 2.00 | 0.050 | 0 | 1.84 | 0/50 | 0.000 |
| E5-59c1ad793a | TEXTUAL-ANCHOR | AEWMA normalized β | 20 | 3 | active | highest | std | 5 | 12.79 ± 0.25 | [12.72, 12.86] | 50/0/0 | 100.0 | 12.79 | 0/0 | 76.00 ± 43.14 | [63.74, 88.26] | 646/850 | 70.00 | 8.400 | 0 | 74.76 | 0/50 | 0.000 |
| E5-f932eb2d78 | TEXTUAL-ANCHOR | Static | 20 | 3 | active | highest | std | 5 | 8.15 ± 0.34 | [8.06, 8.25] | 50/0/0 | 100.0 | 8.15 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.948 |
| E5-7a8016b66d | CROSS-READING | AEWMA raw β | 20 | 3 | active | highest | var | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-39e8775bde | CROSS-READING | AEWMA normalized β | 20 | 3 | active | highest | var | 5 | 12.12 ± 0.21 | [12.06, 12.18] | 50/0/0 | 100.0 | 12.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-7f1cae206a | CROSS-READING | Static | 20 | 3 | active | highest | var | 5 | 8.05 ± 0.13 | [8.01, 8.08] | 50/0/0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.948 |
| E5-26598f7ca4 | TEXTUAL-ANCHOR | AEWMA raw β | 20 | 3 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-2db5026660 | TEXTUAL-ANCHOR | AEWMA normalized β | 20 | 3 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.011 |
| E5-ccfd44a3d6 | TEXTUAL-ANCHOR | Static | 20 | 3 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.948 |
| E5-0486c89858 | CROSS-READING | AEWMA raw β | 20 | 3 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-f46f7d0392 | CROSS-READING | AEWMA normalized β | 20 | 3 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-96c8ec2ea5 | CROSS-READING | Static | 20 | 3 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/850 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.948 |
| E5-ebef0300d3 | TEXTUAL-ANCHOR | AEWMA raw β | 20 | 3 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1000 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-7a25df40ce | TEXTUAL-ANCHOR | AEWMA normalized β | 20 | 3 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1000 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.011 |
| E5-7efdda1a62 | TEXTUAL-ANCHOR | Static | 20 | 3 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1000 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.948 |
| E5-ef9bd510de | CROSS-READING | AEWMA raw β | 20 | 3 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1000 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-1123e704ee | CROSS-READING | AEWMA normalized β | 20 | 3 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1000 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-b9f28549af | CROSS-READING | Static | 20 | 3 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1000 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.948 |
| E5-6f0089acfa | PRIMARY-BY-PROVENANCE | AEWMA raw β | 50 | 8 | active | highest | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-e5f0b6808f | PRIMARY-BY-PROVENANCE | AEWMA normalized β | 50 | 8 | active | highest | – | – | 12.00 ± 0.00 | [12.00, 12.00] | 50/0/0 | 100.0 | 12.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-5f7d228b59 | PRIMARY-BY-PROVENANCE | Static | 50 | 8 | active | highest | – | – | 8.01 ± 0.02 | [8.00, 8.01] | 50/0/0 | 100.0 | 8.01 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.939 |
| E5-b5acbdbe26 | TEXTUAL-ANCHOR | AEWMA raw β | 50 | 8 | active | highest | std | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-38c434315b | TEXTUAL-ANCHOR | AEWMA normalized β | 50 | 8 | active | highest | std | 5 | 12.71 ± 0.18 | [12.66, 12.76] | 50/0/0 | 100.0 | 12.71 | 0/0 | 96.00 ± 19.79 | [90.37, 101.63] | 2016/2100 | 94.00 | 11.050 | 0 | 93.69 | 0/50 | 0.000 |
| E5-5eb38ca4fa | TEXTUAL-ANCHOR | Static | 50 | 8 | active | highest | std | 5 | 8.11 ± 0.28 | [8.03, 8.19] | 50/0/0 | 100.0 | 8.11 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.939 |
| E5-d52043ad04 | CROSS-READING | AEWMA raw β | 50 | 8 | active | highest | var | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-b0b0a9b27e | CROSS-READING | AEWMA normalized β | 50 | 8 | active | highest | var | 5 | 12.00 ± 0.00 | [12.00, 12.00] | 50/0/0 | 100.0 | 12.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-3d16092af7 | CROSS-READING | Static | 50 | 8 | active | highest | var | 5 | 8.02 ± 0.07 | [8.00, 8.04] | 50/0/0 | 100.0 | 8.02 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.939 |
| E5-1081a90d49 | TEXTUAL-ANCHOR | AEWMA raw β | 50 | 8 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-9a31114790 | TEXTUAL-ANCHOR | AEWMA normalized β | 50 | 8 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-215ace1f89 | TEXTUAL-ANCHOR | Static | 50 | 8 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.939 |
| E5-c415327e5b | CROSS-READING | AEWMA raw β | 50 | 8 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-a6a74dd64e | CROSS-READING | AEWMA normalized β | 50 | 8 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-a9e703ec6c | CROSS-READING | Static | 50 | 8 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2100 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.939 |
| E5-7034355eac | TEXTUAL-ANCHOR | AEWMA raw β | 50 | 8 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2500 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-3f45e55291 | TEXTUAL-ANCHOR | AEWMA normalized β | 50 | 8 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2500 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-d0efff74e8 | TEXTUAL-ANCHOR | Static | 50 | 8 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2500 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.939 |
| E5-c36d02c100 | CROSS-READING | AEWMA raw β | 50 | 8 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2500 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-ee9cf0dd6d | CROSS-READING | AEWMA normalized β | 50 | 8 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2500 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-77af42168c | CROSS-READING | Static | 50 | 8 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2500 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.939 |
| E5-ac96b3a5a8 | PRIMARY-BY-PROVENANCE | AEWMA raw β | 100 | 15 | active | highest | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-cba86c2ff6 | PRIMARY-BY-PROVENANCE | AEWMA normalized β | 100 | 15 | active | highest | – | – | 12.00 ± 0.00 | [12.00, 12.00] | 50/0/0 | 100.0 | 12.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-a4a57db505 | PRIMARY-BY-PROVENANCE | Static | 100 | 15 | active | highest | – | – | 8.01 ± 0.04 | [8.00, 8.03] | 50/0/0 | 100.0 | 8.01 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.933 |
| E5-65395ddf02 | TEXTUAL-ANCHOR | AEWMA raw β | 100 | 15 | active | highest | std | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-7a60383681 | TEXTUAL-ANCHOR | AEWMA normalized β | 100 | 15 | active | highest | std | 5 | 12.75 ± 0.11 | [12.72, 12.79] | 50/0/0 | 100.0 | 12.75 | 0/0 | 98.00 ± 14.14 | [93.98, 102.02] | 4165/4250 | 98.00 | 12.350 | 0 | 97.62 | 0/50 | 0.000 |
| E5-1606532614 | TEXTUAL-ANCHOR | Static | 100 | 15 | active | highest | std | 5 | 8.15 ± 0.28 | [8.07, 8.23] | 50/0/0 | 100.0 | 8.15 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.933 |
| E5-0f13f7749b | CROSS-READING | AEWMA raw β | 100 | 15 | active | highest | var | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-09de07583e | CROSS-READING | AEWMA normalized β | 100 | 15 | active | highest | var | 5 | 12.00 ± 0.00 | [12.00, 12.00] | 50/0/0 | 100.0 | 12.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-0977da4a98 | CROSS-READING | Static | 100 | 15 | active | highest | var | 5 | 8.04 ± 0.11 | [8.00, 8.07] | 50/0/0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.933 |
| E5-affd677724 | TEXTUAL-ANCHOR | AEWMA raw β | 100 | 15 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-eafcff4278 | TEXTUAL-ANCHOR | AEWMA normalized β | 100 | 15 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-5110172f27 | TEXTUAL-ANCHOR | Static | 100 | 15 | dormant | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.933 |
| E5-2fefafb732 | CROSS-READING | AEWMA raw β | 100 | 15 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-04f95e646f | CROSS-READING | AEWMA normalized β | 100 | 15 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-ad24e15ad4 | CROSS-READING | Static | 100 | 15 | dormant | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/4250 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.933 |
| E5-8e3336ed8f | TEXTUAL-ANCHOR | AEWMA raw β | 100 | 15 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/5000 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-ab535fb92c | TEXTUAL-ANCHOR | AEWMA normalized β | 100 | 15 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/5000 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-3bb5168ec7 | TEXTUAL-ANCHOR | Static | 100 | 15 | none | highest | std | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/5000 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.933 |
| E5-3124af6d3f | CROSS-READING | AEWMA raw β | 100 | 15 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/5000 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-d147704c56 | CROSS-READING | AEWMA normalized β | 100 | 15 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/5000 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-7c4c265b02 | CROSS-READING | Static | 100 | 15 | none | highest | var | 5 | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/5000 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.933 |

#### E5: SENSITIVITY (18 cells)

| Cell | Label | Method | N | |A| | Attackers | IDs | γ reading | γ | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Flag/denom | End % | Node-round % | Pre-exist | Stake lost % | Degenerate | Singleton |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E5-0c849cd853 | SENSITIVITY | AEWMA raw β | 10 | 1 | active | highest | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/450 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-ecd13e3878 | SENSITIVITY | AEWMA normalized β | 10 | 1 | active | highest | – | – | 11.00 ± 0.00 | [11.00, 11.00] | 50/0/0 | 100.0 | 11.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/450 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-0dee1c655c | SENSITIVITY | Static | 10 | 1 | active | highest | – | – | 8.10 ± 0.30 | [8.01, 8.19] | 50/0/0 | 100.0 | 8.10 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/450 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.956 |
| E5-b0836aec31 | TEXTUAL-ANCHOR | AEWMA raw β | 10 | 1 | active | highest | std | 5 | 1.02 ± 0.14 | [0.98, 1.06] | 50/0/0 | 100.0 | 1.02 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/450 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.003 |
| E5-d755bec9d2 | TEXTUAL-ANCHOR | AEWMA normalized β | 10 | 1 | active | highest | std | 5 | 11.36 ± 0.48 | [11.22, 11.50] | 50/0/0 | 100.0 | 11.36 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/450 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.053 |
| E5-4f65c60842 | TEXTUAL-ANCHOR | Static | 10 | 1 | active | highest | std | 5 | 8.24 ± 0.43 | [8.12, 8.36] | 50/0/0 | 100.0 | 8.24 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/450 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.956 |
| E5-b615b2b89a | CROSS-READING | AEWMA raw β | 10 | 1 | active | highest | var | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/450 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-dd287d4d0e | CROSS-READING | AEWMA normalized β | 10 | 1 | active | highest | var | 5 | 11.00 ± 0.00 | [11.00, 11.00] | 50/0/0 | 100.0 | 11.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/450 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-fd135d8766 | CROSS-READING | Static | 10 | 1 | active | highest | var | 5 | 8.08 ± 0.27 | [8.00, 8.16] | 50/0/0 | 100.0 | 8.08 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/450 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.956 |
| E5-f88a5a3eab | SENSITIVITY | AEWMA raw β | 50 | 7 | active | highest | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2150 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-f16ba97128 | SENSITIVITY | AEWMA normalized β | 50 | 7 | active | highest | – | – | 11.95 ± 0.08 | [11.92, 11.97] | 50/0/0 | 100.0 | 11.95 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2150 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-45ed45725f | SENSITIVITY | Static | 50 | 7 | active | highest | – | – | 8.01 ± 0.03 | [8.00, 8.01] | 50/0/0 | 100.0 | 8.01 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2150 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.939 |
| E5-f428bc585a | TEXTUAL-ANCHOR | AEWMA raw β | 50 | 7 | active | highest | std | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2150 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-39efb49ca1 | TEXTUAL-ANCHOR | AEWMA normalized β | 50 | 7 | active | highest | std | 5 | 11.99 ± 0.03 | [11.99, 12.00] | 50/0/0 | 100.0 | 11.99 | 0/0 | 96.00 ± 19.79 | [90.37, 101.63] | 2064/2150 | 92.00 | 10.650 | 0 | 93.34 | 0/50 | 0.000 |
| E5-b338cddaea | TEXTUAL-ANCHOR | Static | 50 | 7 | active | highest | std | 5 | 8.10 ± 0.28 | [8.02, 8.18] | 50/0/0 | 100.0 | 8.10 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2150 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.939 |
| E5-391afeab34 | CROSS-READING | AEWMA raw β | 50 | 7 | active | highest | var | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2150 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-67c1b3f89e | CROSS-READING | AEWMA normalized β | 50 | 7 | active | highest | var | 5 | 11.96 ± 0.08 | [11.94, 11.98] | 50/0/0 | 100.0 | 11.96 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2150 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-c9e7df2d36 | CROSS-READING | Static | 50 | 7 | active | highest | var | 5 | 8.02 ± 0.06 | [8.00, 8.03] | 50/0/0 | 100.0 | 8.02 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2150 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.939 |

#### E5: EXTENSION (18 cells)

| Cell | Label | Method | N | |A| | Attackers | IDs | γ reading | γ | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Flag/denom | End % | Node-round % | Pre-exist | Stake lost % | Degenerate | Singleton |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E5-6db932c204 | EXTENSION | AEWMA raw β | 40 | 6 | active | highest | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-54106d95e3 | EXTENSION | AEWMA normalized β | 40 | 6 | active | highest | – | – | 12.00 ± 0.00 | [12.00, 12.00] | 50/0/0 | 100.0 | 12.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-240b700193 | EXTENSION | Static | 40 | 6 | active | highest | – | – | 8.01 ± 0.06 | [8.00, 8.03] | 50/0/0 | 100.0 | 8.01 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.941 |
| E5-bf437f9313 | TEXTUAL-ANCHOR | AEWMA raw β | 40 | 6 | active | highest | std | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-07e38207c8 | TEXTUAL-ANCHOR | AEWMA normalized β | 40 | 6 | active | highest | std | 5 | 12.67 ± 0.21 | [12.61, 12.73] | 50/0/0 | 100.0 | 12.67 | 0/0 | 84.00 ± 37.03 | [73.48, 94.52] | 1428/1700 | 84.00 | 10.700 | 0 | 82.98 | 0/50 | 0.000 |
| E5-7be2cffe24 | TEXTUAL-ANCHOR | Static | 40 | 6 | active | highest | std | 5 | 8.10 ± 0.23 | [8.03, 8.16] | 50/0/0 | 100.0 | 8.10 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.941 |
| E5-764376a3a8 | CROSS-READING | AEWMA raw β | 40 | 6 | active | highest | var | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-eaa78976b5 | CROSS-READING | AEWMA normalized β | 40 | 6 | active | highest | var | 5 | 12.00 ± 0.00 | [12.00, 12.00] | 50/0/0 | 100.0 | 12.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-e582cba940 | CROSS-READING | Static | 40 | 6 | active | highest | var | 5 | 8.03 ± 0.13 | [7.99, 8.07] | 50/0/0 | 100.0 | 8.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.941 |
| E5-0bdcfcfe45 | EXTENSION | AEWMA raw β | 60 | 9 | active | highest | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2550 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-ee755c4243 | EXTENSION | AEWMA normalized β | 60 | 9 | active | highest | – | – | 12.00 ± 0.00 | [12.00, 12.00] | 50/0/0 | 100.0 | 12.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2550 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-985902e1f5 | EXTENSION | Static | 60 | 9 | active | highest | – | – | 8.01 ± 0.03 | [8.00, 8.02] | 50/0/0 | 100.0 | 8.01 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2550 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.936 |
| E5-8cb0f02fd9 | TEXTUAL-ANCHOR | AEWMA raw β | 60 | 9 | active | highest | std | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2550 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-617642adad | TEXTUAL-ANCHOR | AEWMA normalized β | 60 | 9 | active | highest | std | 5 | 12.84 ± 0.13 | [12.80, 12.87] | 50/0/0 | 100.0 | 12.84 | 0/0 | 94.00 ± 23.99 | [87.18, 100.82] | 2397/2550 | 90.00 | 9.050 | 0 | 92.81 | 0/50 | 0.000 |
| E5-76c786ef15 | TEXTUAL-ANCHOR | Static | 60 | 9 | active | highest | std | 5 | 8.14 ± 0.31 | [8.05, 8.23] | 50/0/0 | 100.0 | 8.14 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2550 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.936 |
| E5-9b29e7e9ca | CROSS-READING | AEWMA raw β | 60 | 9 | active | highest | var | 5 | 1.00 ± 0.00 | [1.00, 1.00] | 50/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2550 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-09f197b275 | CROSS-READING | AEWMA normalized β | 60 | 9 | active | highest | var | 5 | 12.02 ± 0.05 | [12.00, 12.03] | 50/0/0 | 100.0 | 12.02 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2550 | 0.00 | 0.000 | 0 | 0.00 | 0/50 | 0.000 |
| E5-21ef6d57eb | CROSS-READING | Static | 60 | 9 | active | highest | var | 5 | 8.05 ± 0.12 | [8.01, 8.08] | 50/0/0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/2550 | 0.00 | 0.000 | 0 | 0.00 | 50/50 | 0.936 |

#### E6: PRIMARY-BY-PROVENANCE (9 cells)

| Cell | Label | Method | N | |A| | Attackers | IDs | γ reading | γ | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Flag/denom | End % | Node-round % | Pre-exist | Stake lost % | Degenerate | Singleton |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E6-c1e9e5419d | PRIMARY-BY-PROVENANCE | AEWMA raw β | 20 | 3 | active | highest | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 100/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-4d2c7d79f2 | PRIMARY-BY-PROVENANCE | AEWMA normalized β | 20 | 3 | active | highest | – | – | 12.03 ± 0.11 | [12.01, 12.05] | 100/0/0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-20c2903d22 | PRIMARY-BY-PROVENANCE | Static | 20 | 3 | active | highest | – | – | 8.04 ± 0.13 | [8.01, 8.06] | 100/0/0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 100/100 | 0.948 |
| E6-74816f2264 | PRIMARY-BY-PROVENANCE | AEWMA raw β | 20 | 5 | active | highest | – | – | 1.78 ± 0.21 | [1.73, 1.82] | 100/0/0 | 100.0 | 1.78 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1500 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-d5bf1eb62d | PRIMARY-BY-PROVENANCE | AEWMA normalized β | 20 | 5 | active | highest | – | – | 14.96 ± 0.09 | [14.94, 14.98] | 100/0/0 | 100.0 | 14.96 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1500 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-78c2ed2ecc | PRIMARY-BY-PROVENANCE | Static | 20 | 5 | active | highest | – | – | 8.04 ± 0.12 | [8.01, 8.06] | 100/0/0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1500 | 0.00 | 0.000 | 0 | 0.00 | 100/100 | 0.948 |
| E6-844c64792c | PRIMARY-BY-PROVENANCE | AEWMA raw β | 20 | 7 | active | highest | – | – | 2.00 ± 0.00 | [2.00, 2.00] | 100/0/0 | 100.0 | 2.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1300 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-2c411ec7b4 | PRIMARY-BY-PROVENANCE | AEWMA normalized β | 20 | 7 | active | highest | – | – | 16.00 ± 0.00 | [16.00, 16.00] | 100/0/0 | 100.0 | 16.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1300 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-9a64a01135 | PRIMARY-BY-PROVENANCE | Static | 20 | 7 | active | highest | – | – | 8.03 ± 0.09 | [8.01, 8.05] | 100/0/0 | 100.0 | 8.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1300 | 0.00 | 0.000 | 0 | 0.00 | 100/100 | 0.948 |

#### E6: SENSITIVITY (18 cells)

| Cell | Label | Method | N | |A| | Attackers | IDs | γ reading | γ | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Flag/denom | End % | Node-round % | Pre-exist | Stake lost % | Degenerate | Singleton |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E6-5d0fb87bee | SENSITIVITY | AEWMA raw β | 20 | 3 | active | random | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 100/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-1bbca782df | SENSITIVITY | AEWMA raw β | 20 | 3 | active | lowest | – | – | 1.00 ± 0.00 | [1.00, 1.00] | 100/0/0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-772bc51a23 | SENSITIVITY | AEWMA normalized β | 20 | 3 | active | random | – | – | 12.03 ± 0.11 | [12.01, 12.06] | 100/0/0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-d87dda8507 | SENSITIVITY | AEWMA normalized β | 20 | 3 | active | lowest | – | – | 12.03 ± 0.10 | [12.01, 12.05] | 100/0/0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-2bea00bee9 | SENSITIVITY | Static | 20 | 3 | active | random | – | – | 8.01 ± 0.06 | [8.00, 8.03] | 81/19/0 | 81.0 | 14.09 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.663 | 0 | 19.00 | 100/100 | 0.948 |
| E6-57bd24809c | SENSITIVITY | Static | 20 | 3 | active | lowest | – | – | – | – | 0/100/0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.462 | 0 | 100.00 | 100/100 | 0.948 |
| E6-c444bda1e7 | SENSITIVITY | AEWMA raw β | 20 | 5 | active | random | – | – | 1.78 ± 0.20 | [1.74, 1.82] | 100/0/0 | 100.0 | 1.78 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1500 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-b1f5bf04f8 | SENSITIVITY | AEWMA raw β | 20 | 5 | active | lowest | – | – | 1.81 ± 0.21 | [1.77, 1.85] | 100/0/0 | 100.0 | 1.81 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1500 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-595710b17d | SENSITIVITY | AEWMA normalized β | 20 | 5 | active | random | – | – | 14.97 ± 0.09 | [14.95, 14.98] | 100/0/0 | 100.0 | 14.97 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1500 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-8a19545832 | SENSITIVITY | AEWMA normalized β | 20 | 5 | active | lowest | – | – | 14.97 ± 0.07 | [14.96, 14.98] | 100/0/0 | 100.0 | 14.97 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1500 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-579d9daa8d | SENSITIVITY | Static | 20 | 5 | active | random | – | – | 8.03 ± 0.09 | [8.01, 8.05] | 71/29/0 | 71.0 | 17.30 | 0/0 | 29.00 ± 45.60 | [19.95, 38.05] | 435/1500 | 29.00 | 23.913 | 0 | 29.00 | 100/100 | 0.948 |
| E6-96ad36f35c | SENSITIVITY | Static | 20 | 5 | active | lowest | – | – | – | – | 0/100/0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1500/1500 | 100.00 | 82.460 | 0 | 100.00 | 100/100 | 0.948 |
| E6-e5c992de2d | SENSITIVITY | AEWMA raw β | 20 | 7 | active | random | – | – | 2.00 ± 0.00 | [2.00, 2.00] | 100/0/0 | 100.0 | 2.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1300 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-87db57a811 | SENSITIVITY | AEWMA raw β | 20 | 7 | active | lowest | – | – | 2.00 ± 0.00 | [2.00, 2.00] | 100/0/0 | 100.0 | 2.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1300 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-87346246ad | SENSITIVITY | AEWMA normalized β | 20 | 7 | active | random | – | – | 16.00 ± 0.01 | [16.00, 16.00] | 100/0/0 | 100.0 | 16.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1300 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-672b8c3347 | SENSITIVITY | AEWMA normalized β | 20 | 7 | active | lowest | – | – | 16.00 ± 0.00 | [16.00, 16.00] | 100/0/0 | 100.0 | 16.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1300 | 0.00 | 0.000 | 0 | 0.00 | 0/100 | 0.000 |
| E6-5002a18a26 | SENSITIVITY | Static | 20 | 7 | active | random | – | – | 8.02 ± 0.05 | [8.00, 8.03] | 58/42/0 | 58.0 | 21.45 | 0/0 | 42.00 ± 49.60 | [32.16, 51.84] | 546/1300 | 42.00 | 34.623 | 0 | 42.00 | 100/100 | 0.948 |
| E6-a60b6eaf7e | SENSITIVITY | Static | 20 | 7 | active | lowest | – | – | – | – | 0/100/0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1300/1300 | 100.00 | 82.454 | 0 | 100.00 | 100/100 | 0.948 |
