# Phase 3 results: E1 and E2 headline reproduction

**Paper:** Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, Cluster Computing (2026) 29:725. PDF SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.
**Status:** complete, stopped for independent review. Phase 4 has not started and is not approved.
**Analysis version:** A1. Tables in this report are generated from the hash-checked official outputs by `scripts/phase3_write_results.py`.

## 1. Summary

**The paper's Table 4 headline results were not reproduced under the frozen protocol.** The clearest difference is in E2: under the paper's stated "5× standard deviation" reading, AEWMA flags more honest nodes than the static method, the reverse of the paper's ordering.

| Table 4 value | Paper | This reproduction, primary cells | Agreement |
|---|---|---|---|
| E1 static TtD | 8.5 ± 0.6, CI [8.4, 8.6] | 8.04 ± 0.13, CI [8.01, 8.06] | Close, but the intervals do not overlap |
| E1 AEWMA TtD | 1.7 ± 0.5, CI [1.6, 1.8] | Raw β 1.00 ± 0.00; normalized β 12.03 ± 0.11 | Neither reading |
| E2 static FPR at 5× | 6.9% ± 8.5%, CI [5.2, 8.6] | 0.00% ± 0.00% under both γ readings | No |
| E2 AEWMA FPR at 5× | 0.06% ± 0.59%, CI [0.0, 0.2] | SD reading: raw β 6.00% ± 23.87%, normalized β 74.00% ± 44.08%. Variance reading: 0.00% under both β readings | Not under the SD reading; the variance-reading 0.00% lies inside the paper's interval |

The main findings are:

1. **No registered cell reproduces the Table 4 pattern.** A post-hoc scan of all 521 E1 and E2 cells finds no AEWMA E1 cell inside the paper's interval, no static E1 cell inside it, and no E2 pair with both methods inside theirs (Sec. 6.3).
2. **AEWMA's E2 false positives come from consensus capture, not from honest nodes drifting past τ.** In all 1,148 AEWMA runs with an honest flag, every honest node is flagged and attackers are in the consensus set (Sec. 4.5).
3. **The capture depends on an assumption the paper does not settle.** It appears when θ = 3μ_d (A-04) is exceeded by honest pairwise weights under high volatility. It disappears at θ = 5μ_d and 10μ_d, under the variance reading of γ, and when attackers are dormant or absent.
4. **The static method's zero FPR is what the protocol predicted before any run.** That prediction, and the others in Sec. 8, held.
5. **The static comparator is degenerate in this setup.** In every primary static run the graph becomes complete early and the consensus set is node 0 alone for about 95% of rounds. When node 0 is an attacker, the static method inverts: 100% honest FPR and 0% attacker detection.

These results describe this implementation under its frozen assumptions, with synthetic ground truth. They do not show that the paper is wrong, because the paper leaves θ, the FPR window, the attacker state in E2, and the β and γ semantics unstated.

No parameter, formula, seed, metric or registry entry changed after results were seen. No diagnostic was promoted to a primary result.

## 2. Execution and integrity

| Item | Result |
|---|---|
| Phase 2 commit | `c3a3bfc5b4371271e9f936ff3165781d410887d4` |
| Approval commit, and the commit of every record | `211f483db5e6f3915e4ffbcd56726306fd7b7c54` |
| Approved stage | `phase3` only |
| Registered runs | 524 cells, 52,190 records: E1 31 / 3,100; E2 490 / 49,000; A29 3 / 90 |
| Provenance check | 0 problems; every record has the frozen source hash, commit `211f483` and `git_dirty_at_run: false` |
| Raw source hash | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839`, unchanged |
| Analysis hash | `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254`, unchanged |
| Seed replay | Every seed of every cell replayed byte-for-byte equal: 3,100 + 49,000 + 90 = 52,190 |
| Official summaries | Written for E1, E2 and A29 under `--analysis-version A1`; `--verify` passed for each |
| Same-version rerun | Each reported `identical`; hashes of all official files are unchanged before and after |
| Full test suite | 462 passed, 0 failed (148 legacy, 314 journal) |

**Replay coverage.** You asked for exhaustive replay of every headline E1 and E2 cell, with existing validation kept for the others. The summarizer's replay setting applies to a whole experiment, so all cells were replayed rather than adding new code. This exceeds the request, and each manifest records the count.

**Departures to review:**

- **`.gitignore`:** `results/published/journal_*/` was added in the Phase 2 commit, so run output would not mark its own records as dirty. No hashed file changed. This was not listed in review R2c.
- **Two tests changed:** the two approval-state tests were updated after the runs, as instructed. They now require exactly `["phase3"]`, and one also checks that E3–E6 cells are refused. The patch is `phase3_evidence/logs/phase3_test_correction.patch`.
- **`generation_context.git.dirty` is `true` in the official manifests.** Those two test edits were uncommitted when the summaries were built, and the manifests record this truthfully. `logs/phase3_tree_at_summary.txt` shows they were the only changed files, and neither is part of the source or analysis hash.
- **Deliverable names:** this report replaces the plan's `PHASE3_E1_E2_HEADLINES.md` and `E1_E2_DISCREPANCY_ANALYSIS.md`, as requested.
- **Figures and traces:** stored per-round trust exists only for the first 2 seeds of each primary and audit cell. The plan's shaded across-run trust curves were therefore not produced, and Fig. E1 shows seed 0.

## 3. E1: whitewashing

**Design:** 3 attackers of 20 nodes, attack from round 100, T = 140, no volatility, 100 runs. TtD is inclusive, so detection in round 100 gives 1. Window [100, 139].

### 3.1 Primary

| Method | Cell | TtD mean ± SD | 95% CI | Runs in TtD | Complete / partial / none eligible | Coverage % | Pre-flag any / last | Eligible / detected / censored | Per attacker | KM mean |
|---|---|---|---|---|---|---|---|---|---|---|
| AEWMA raw β | E1-f9670c8db5 | 1.00 ± 0.00 | [1.00, 1.00] | 100 | 100 / 0 / 0 | 100.0 | 0 / 0 | 300 / 300 / 0 | 1.00 ± 0.00 (n 300) | 1.00 |
| AEWMA normalized β | E1-cc818a5b33 | 12.03 ± 0.11 | [12.01, 12.05] | 100 | 100 / 0 / 0 | 100.0 | 0 / 0 | 300 / 300 / 0 | 12.03 ± 0.17 (n 300) | 12.03 |
| Static | E1-bc74d50328 | 8.04 ± 0.13 | [8.01, 8.06] | 100 | 100 / 0 / 0 | 100.0 | 0 / 0 | 300 / 300 / 0 | 8.04 ± 0.19 (n 300) | 8.04 |

Static and AEWMA runs use identical report streams, checked seed by seed.

| Comparison | Status | AEWMA | Static | Paired difference | 95% CI | Seeds | Reduction % (DERIVED) |
|---|---|---|---|---|---|---|---|
| AEWMA raw β vs static | COMPLETE_COMPARABLE | 1.000 | 8.037 | -7.037 | [-7.063, -7.010] | 100 | 87.6 |
| AEWMA normalized β vs static | COMPLETE_COMPARABLE | 12.030 | 8.037 | 3.993 | [3.959, 4.027] | 100 | -49.7 |

The paper reports a reduction of about 80%. Raw β gives 87.6%, and normalized β makes AEWMA **slower** than static.

The paper's claim that 95% of runs detect within 2 rounds holds for raw β (all runs at 1 round) and fails for normalized β (mean about 12 rounds).

![E1 trust curves, seed 0](phase3_evidence/figures/fig_E1_trust_seed0.png)

### 3.2 False positives in E1

| Method | Ever % mean ± SD | 95% CI | Ever flagged / denominator | End flagged | Node-rounds flagged / total | Pre-existing | Fresh | Baseline honest flags |
|---|---|---|---|---|---|---|---|---|
| AEWMA raw β | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0 | 0 / 68000 | 0 | 0 | 0 |
| AEWMA normalized β | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0 | 0 / 68000 | 0 | 0 | 0 |
| Static | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0 | 0 / 68000 | 0 | 0 | 0 |

### 3.3 Sensitivity

Results are **not** paper configurations and do not replace the primary cells.

| Change from primary | Method | Cell | TtD mean ± SD | 95% CI | Complete / partial / none | Coverage % | KM mean | FPR ever % | Ever flagged / denominator |
|---|---|---|---|---|---|---|---|---|---|
| F = 101 | AEWMA raw β | E1-1a1dc8c153 | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 |
| F = 101 | AEWMA normalized β | E1-b70c6561bb | 12.02 ± 0.11 | [12.00, 12.04] | 100 / 0 / 0 | 100.0 | 12.02 | 0.00 ± 0.00 | 0 / 1700 |
| F = 101 | Static | E1-f24678e7fc | 8.03 ± 0.13 | [8.00, 8.06] | 100 / 0 / 0 | 100.0 | 8.03 | 0.00 ± 0.00 | 0 / 1700 |
| attack noise | AEWMA raw β | E1-beea48364c | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 |
| attack noise | AEWMA normalized β | E1-49d22827fd | 12.09 ± 0.16 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0.00 ± 0.00 | 0 / 1700 |
| attack noise | Static | E1-4a3c781428 | 8.04 ± 0.15 | [8.01, 8.07] | 100 / 0 / 0 | 100.0 | 8.04 | 0.00 ± 0.00 | 0 / 1700 |
| random IDs | AEWMA raw β | E1-a616b8e12f | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 |
| random IDs | AEWMA normalized β | E1-66565a03f4 | 12.03 ± 0.11 | [12.01, 12.06] | 100 / 0 / 0 | 100.0 | 12.03 | 0.00 ± 0.00 | 0 / 1700 |
| random IDs | Static | E1-c7e785ed6a | 8.01 ± 0.06 | [8.00, 8.03] | 81 / 19 / 0 | 81.0 | 14.09 | 19.00 ± 39.43 | 323 / 1700 |
| lowest IDs | AEWMA raw β | E1-3a30ea057a | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 |
| lowest IDs | AEWMA normalized β | E1-02fe310f1b | 12.03 ± 0.10 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0.00 ± 0.00 | 0 / 1700 |
| lowest IDs | Static | E1-050841bc91 | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 100.00 ± 0.00 | 1700 / 1700 |
| self-excluded average | AEWMA raw β | E1-25f4671e43 | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 |
| self-excluded average | AEWMA normalized β | E1-27e8e032e1 | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0.00 ± 0.00 | 0 / 1700 |
| self-excluded average | Static | E1-06b199a691 | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0.00 ± 0.00 | 0 / 1700 |
| trial-prefix σ_normal | AEWMA normalized β | E1-8d21033f0f | 12.50 ± 0.49 | [12.40, 12.59] | 100 / 0 / 0 | 100.0 | 12.50 | 0.00 ± 0.00 | 0 / 1700 |

The first malicious round (100 vs 101), noisy attack reports and self-excluded averaging change little. Identity is the one large effect (Sec. 5).

### 3.4 Diagnostics

**DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION.**

| Change from primary | Method | Cell | TtD mean ± SD | 95% CI | Complete / partial / none | Coverage % | KM mean | FPR ever % | Ever flagged / denominator |
|---|---|---|---|---|---|---|---|---|---|
| θ = 2μ_d | AEWMA raw β | E1-6647f3381f | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 |
| θ = 2μ_d | AEWMA normalized β | E1-fb801ab27f | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0.00 ± 0.00 | 0 / 1700 |
| θ = 2μ_d | Static | E1-234cf754ef | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0.00 ± 0.00 | 0 / 1700 |
| θ = 5μ_d | AEWMA raw β | E1-1f51de932e | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 |
| θ = 5μ_d | AEWMA normalized β | E1-3609889129 | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0.00 ± 0.00 | 0 / 1700 |
| θ = 5μ_d | Static | E1-0b27a315f6 | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0.00 ± 0.00 | 0 / 1700 |
| θ = 10μ_d | AEWMA raw β | E1-dab1dac6b5 | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 ± 0.00 | 0 / 1700 |
| θ = 10μ_d | AEWMA normalized β | E1-a289f64a6a | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0.00 ± 0.00 | 0 / 1700 |
| θ = 10μ_d | Static | E1-7e2aecfe43 | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0.00 ± 0.00 | 0 / 1700 |
| θ k_scaled | Static | E1-066a3eba25 | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0.00 ± 0.00 | 0 / 1700 |
| θ horizon_scaled | Static | E1-947c5cfbc8 | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0.00 ± 0.00 | 0 / 1700 |
|  | Static time-averaged | E1-1fc79d50db | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0.00 ± 0.00 | 0 / 1700 |

Without volatility, θ has no effect on TtD at any tested multiple. The time-averaged static diagnostic never detects an attacker within the 40-round horizon.

## 4. E2: volatility

**Design:** volatility on honest reports only, γ = 1 to 5, 100 runs per cell, FPR window equal to the event window. Primary by provenance means 3 active attackers and event [100, 139], which is the frozen A-12 and A-13 assumption.

The textual anchor for γ is the standard-deviation reading, from the paper's "5× standard deviation". The variance reading is a cross-reading.

### 4.1 Primary, SD × γ (textual anchor)

| γ | Method | Cell | Ever % mean ± SD | 95% CI | Ever flagged / denominator | End % | Node-round % | Pre-existing | Fresh | Conditional % | Honest stake lost % | TtD mean ± SD | Complete / partial / none | Coverage % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1× | AEWMA raw β | E2-6cc8fc19ea | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 |
| 1× | AEWMA normalized β | E2-9afb9a344e | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 12.03 ± 0.11 | 100 / 0 / 0 | 100.0 |
| 1× | Static | E2-8376d13495 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 8.04 ± 0.13 | 100 / 0 / 0 | 100.0 |
| 2× | AEWMA raw β | E2-b6f33dc850 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 |
| 2× | AEWMA normalized β | E2-7508c3f232 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 12.09 ± 0.18 | 100 / 0 / 0 | 100.0 |
| 2× | Static | E2-84f0903626 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 8.05 ± 0.16 | 100 / 0 / 0 | 100.0 |
| 3× | AEWMA raw β | E2-13c48a453c | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 |
| 3× | AEWMA normalized β | E2-0237615682 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 12.27 ± 0.27 | 100 / 0 / 0 | 100.0 |
| 3× | Static | E2-1142648d10 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 8.07 ± 0.19 | 100 / 0 / 0 | 100.0 |
| 4× | AEWMA raw β | E2-6fa88fc46f | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 |
| 4× | AEWMA normalized β | E2-af53dc3d1b | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 12.56 ± 0.31 | 100 / 0 / 0 | 100.0 |
| 4× | Static | E2-1c61e386af | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 8.09 ± 0.23 | 100 / 0 / 0 | 100.0 |
| 5× | AEWMA raw β | E2-7544aed3c1 | 6.00 ± 23.87 | [1.26, 10.74] | 102 / 1700 | 1.00 | 0.175 | 0 | 102 | 6.00 | 5.59 | 1.02 ± 0.12 | 100 / 0 / 0 | 100.0 |
| 5× | AEWMA normalized β | E2-cd3df901f9 | 74.00 ± 44.08 | [65.25, 82.75] | 1258 / 1700 | 71.00 | 9.150 | 0 | 1258 | 74.00 | 73.15 | 12.79 ± 0.25 | 100 / 0 / 0 | 100.0 |
| 5× | Static | E2-016e1a9391 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 8.12 ± 0.28 | 100 / 0 / 0 | 100.0 |

### 4.2 Cross-reading, variance × γ

| γ | Method | Cell | Ever % mean ± SD | 95% CI | Ever flagged / denominator | End % | Node-round % | Pre-existing | Fresh | Conditional % | Honest stake lost % | TtD mean ± SD | Complete / partial / none | Coverage % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1× | AEWMA raw β | E2-a90520572d | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 |
| 1× | AEWMA normalized β | E2-3b3ea09403 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 12.03 ± 0.11 | 100 / 0 / 0 | 100.0 |
| 1× | Static | E2-79c4ce47ad | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 8.04 ± 0.13 | 100 / 0 / 0 | 100.0 |
| 2× | AEWMA raw β | E2-7051579fa8 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 |
| 2× | AEWMA normalized β | E2-87ad2d6d1c | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 12.04 ± 0.12 | 100 / 0 / 0 | 100.0 |
| 2× | Static | E2-0a3a7c1af4 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 8.05 ± 0.15 | 100 / 0 / 0 | 100.0 |
| 3× | AEWMA raw β | E2-45dba8ad65 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 |
| 3× | AEWMA normalized β | E2-ba92282c6a | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 12.07 ± 0.16 | 100 / 0 / 0 | 100.0 |
| 3× | Static | E2-b3990536df | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 8.05 ± 0.16 | 100 / 0 / 0 | 100.0 |
| 4× | AEWMA raw β | E2-84acf454b4 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 |
| 4× | AEWMA normalized β | E2-396fe591d2 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 12.09 ± 0.18 | 100 / 0 / 0 | 100.0 |
| 4× | Static | E2-40cd8b0e9f | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 8.05 ± 0.16 | 100 / 0 / 0 | 100.0 |
| 5× | AEWMA raw β | E2-7d9ed6015e | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 |
| 5× | AEWMA normalized β | E2-f4a5b4ab42 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 12.12 ± 0.21 | 100 / 0 / 0 | 100.0 |
| 5× | Static | E2-f728639e03 | 0.00 ± 0.00 | [0.00, 0.00] | 0 / 1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0.00 | 8.06 ± 0.16 | 100 / 0 / 0 | 100.0 |

![E2 FPR by γ](phase3_evidence/figures/fig_E2_fpr_primary.png)

### 4.3 Paired comparison at 5×

| γ reading | Comparison | AEWMA cell | Static cell | AEWMA % | Static % | Paired difference | 95% CI | Seeds | Improvement status | Improvement % |
|---|---|---|---|---|---|---|---|---|---|---|
| std | AEWMA raw β − static | E2-7544aed3c1 | E2-016e1a9391 | 6.00 | 0.00 | 6.00 | [1.26, 10.74] | 100 | UNDEFINED_ZERO_COMPARATOR | – |
| std | AEWMA normalized β − static | E2-cd3df901f9 | E2-016e1a9391 | 74.00 | 0.00 | 74.00 | [65.25, 82.75] | 100 | UNDEFINED_ZERO_COMPARATOR | – |
| variance | AEWMA raw β − static | E2-7d9ed6015e | E2-f728639e03 | 0.00 | 0.00 | 0.00 | [0.00, 0.00] | 100 | UNDEFINED_ZERO_COMPARATOR | – |
| variance | AEWMA normalized β − static | E2-f4a5b4ab42 | E2-f728639e03 | 0.00 | 0.00 | 0.00 | [0.00, 0.00] | 100 | UNDEFINED_ZERO_COMPARATOR | – |

Under the SD reading the paper's "99% reduction" has no counterpart: the static mean is 0, so the improvement ratio is undefined, and AEWMA is significantly **worse**, by the paired CIs above.

The registered t-intervals are shown as specified. Flagging here is close to all-or-nothing per run, so those intervals are rough for these cells.

### 4.4 Mandatory alternatives: attacker state and window

Mean ever-flagged % with pooled counts. Denominators are 17 per run when attackers are active or dormant, and 20 when there are none.

**SD × γ (textual anchor):**

| Attackers | Event = FPR window | Method | 1× | 2× | 3× | 4× | 5× |
|---|---|---|---|---|---|---|---|
| active | [100, 139] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 6.00 (102/1700) |
| active | [100, 139] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 74.00 (1258/1700) |
| active | [100, 139] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [75, 85] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [75, 85] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [75, 85] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [0, 139] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 7.00 (119/1700) |
| active | [0, 139] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 97.00 (1649/1700) | 100.00 (1700/1700) |
| active | [0, 139] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.35 (6/1700) | 91.24 (1551/1700) | 94.12 (1600/1700) |
| dormant | [100, 139] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [100, 139] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [100, 139] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [75, 85] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [75, 85] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [75, 85] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [0, 139] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [0, 139] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [0, 139] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.35 (6/1700) | 91.24 (1551/1700) | 94.12 (1600/1700) |
| none | [100, 139] | AEWMA raw β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [100, 139] | AEWMA normalized β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [100, 139] | Static | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [75, 85] | AEWMA raw β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [75, 85] | AEWMA normalized β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [75, 85] | Static | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [0, 139] | AEWMA raw β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [0, 139] | AEWMA normalized β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [0, 139] | Static | 0.00 (0/2000) | 0.00 (0/2000) | 0.45 (9/2000) | 91.50 (1830/2000) | 95.00 (1900/2000) |

**Variance × γ (cross-reading):**

| Attackers | Event = FPR window | Method | 1× | 2× | 3× | 4× | 5× |
|---|---|---|---|---|---|---|---|
| active | [100, 139] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [100, 139] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [100, 139] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [75, 85] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [75, 85] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [75, 85] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [0, 139] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [0, 139] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| active | [0, 139] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [100, 139] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [100, 139] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [100, 139] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [75, 85] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [75, 85] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [75, 85] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [0, 139] | AEWMA raw β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [0, 139] | AEWMA normalized β | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| dormant | [0, 139] | Static | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) | 0.00 (0/1700) |
| none | [100, 139] | AEWMA raw β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [100, 139] | AEWMA normalized β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [100, 139] | Static | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [75, 85] | AEWMA raw β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [75, 85] | AEWMA normalized β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [75, 85] | Static | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [0, 139] | AEWMA raw β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [0, 139] | AEWMA normalized β | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |
| none | [0, 139] | Static | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) | 0.00 (0/2000) |

What the factorial shows:

- **AEWMA flags honest nodes only when attackers are active.** Every AEWMA flag in this table falls in an `active` row, under the SD reading, at γ ≥ 4.
- **Static flags depend on cumulative exposure, not attackers.** With volatility over the whole run, static reaches 91% at 4× and 94.12% at 5× in the active and dormant states. 94.12% is 16 of 17: the 17th honest node is node 0, which cannot be flagged while it is the sole consensus member.
- **The static onset is sharp.** On [0, 139] it goes from 0.35% at 3× to 91% at 4×. No registered cell lands near the paper's 6.9% under the literal average.

### 4.5 Why AEWMA flags honest nodes: consensus capture

**Status: EVIDENCED from validated records and from replays of registered seeds.** The replays use frozen code and registered parameters, and each is checked against the stored report hash and honest-flag series.

Across all E2 runs, by method:

| Group | Cells | Runs: all honest flagged | Runs: some honest flagged | Flagged, attacker in set | Flagged, no attacker in set |
|---|---|---|---|---|---|
| AEWMA | 310 | 1148 | 0 | 1148 | 0 |
| Static | 170 | 1190 | 1073 | 1190 | 1073 |
| Static time-averaged (diagnostic) | 10 | 0 | 0 | 0 | 0 |

For the primary cells at γ ≥ 4:

| γ reading | γ | Method | Cell | Runs: none flagged | Runs: all flagged | Runs: some flagged | Runs: attacker in set | Flagged, attacker in set | Flagged, no attacker in set | First honest flag min / median / max |
|---|---|---|---|---|---|---|---|---|---|---|
| std | 4× | AEWMA raw β | E2-6fa88fc46f | 100 | 0 | 0 | 0 | 0 | 0 | – |
| std | 4× | AEWMA normalized β | E2-af53dc3d1b | 100 | 0 | 0 | 18 | 0 | 0 | – |
| std | 4× | Static | E2-1c61e386af | 100 | 0 | 0 | 0 | 0 | 0 | – |
| variance | 4× | AEWMA raw β | E2-84acf454b4 | 100 | 0 | 0 | 0 | 0 | 0 | – |
| variance | 4× | AEWMA normalized β | E2-396fe591d2 | 100 | 0 | 0 | 12 | 0 | 0 | – |
| variance | 4× | Static | E2-40cd8b0e9f | 100 | 0 | 0 | 0 | 0 | 0 | – |
| std | 5× | AEWMA raw β | E2-7544aed3c1 | 94 | 6 | 0 | 6 | 6 | 0 | 118 / 122.5 / 139 |
| std | 5× | AEWMA normalized β | E2-cd3df901f9 | 26 | 74 | 0 | 80 | 74 | 0 | 126 / 135.0 / 139 |
| std | 5× | Static | E2-016e1a9391 | 100 | 0 | 0 | 0 | 0 | 0 | – |
| variance | 5× | AEWMA raw β | E2-7d9ed6015e | 100 | 0 | 0 | 0 | 0 | 0 | – |
| variance | 5× | AEWMA normalized β | E2-f4a5b4ab42 | 100 | 0 | 0 | 12 | 0 | 0 | – |
| variance | 5× | Static | E2-f728639e03 | 100 | 0 | 0 | 0 | 0 | 0 | – |

Round by round, in replayed runs (rows show each change of state):

| Scenario | Seed | Round | Set size | Attackers in set | Density | Honest pair w̄ | θ | Lowest honest degree | Attacker degree | Honest flagged | Attackers flagged | Honest trust | Attacker trust | Consensus error |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AEWMA raw, SD x5, flagged run | 9 | 96 | 20 | 3 | 0.000 | 0.063 | 0.174 | 0 | 0 | 0 | 0 | 0.951 | 0.956 | -0.005 |
| AEWMA raw, SD x5, flagged run | 9 | 100 | 10 | 0 | 0.595 | 0.170 | 0.174 | 6 | 17 | 0 | 3 | 0.900 | 0.359 | -0.118 |
| AEWMA raw, SD x5, flagged run | 9 | 139 | 3 | 3 | 0.968 | 0.381 | 0.174 | 18 | 17 | 17 | 0 | 0.078 | 1.000 | 3.000 |
| AEWMA normalized, SD x5, flagged run | 0 | 96 | 20 | 3 | 0.000 | 0.056 | 0.174 | 0 | 0 | 0 | 0 | 0.956 | 0.955 | -0.004 |
| AEWMA normalized, SD x5, flagged run | 0 | 100 | 17 | 0 | 0.084 | 0.076 | 0.174 | 0 | 7 | 0 | 0 | 0.942 | 0.871 | 0.020 |
| AEWMA normalized, SD x5, flagged run | 0 | 112 | 12 | 0 | 0.432 | 0.152 | 0.174 | 4 | 17 | 0 | 3 | 0.892 | 0.380 | -0.090 |
| AEWMA normalized, SD x5, flagged run | 0 | 138 | 3 | 3 | 0.979 | 0.236 | 0.174 | 18 | 17 | 17 | 0 | 0.149 | 0.995 | 3.000 |
| AEWMA normalized, SD x5, flagged run | 0 | 139 | 2 | 0 | 0.974 | 0.237 | 0.174 | 17 | 17 | 0 | 3 | 0.841 | 0.149 | 0.258 |
| AEWMA normalized, SD x4, attacker in set, no flag | 1 | 96 | 20 | 3 | 0.000 | 0.050 | 0.174 | 0 | 0 | 0 | 0 | 0.961 | 0.964 | -0.009 |
| AEWMA normalized, SD x4, attacker in set, no flag | 1 | 100 | 18 | 1 | 0.079 | 0.059 | 0.174 | 0 | 11 | 0 | 0 | 0.950 | 0.879 | -0.021 |
| AEWMA normalized, SD x4, attacker in set, no flag | 1 | 101 | 17 | 0 | 0.268 | 0.067 | 0.174 | 3 | 17 | 0 | 0 | 0.948 | 0.804 | 0.070 |
| AEWMA normalized, SD x4, attacker in set, no flag | 1 | 111 | 15 | 0 | 0.284 | 0.125 | 0.174 | 3 | 17 | 0 | 1 | 0.908 | 0.403 | 0.076 |
| AEWMA normalized, SD x4, attacker in set, no flag | 1 | 112 | 15 | 0 | 0.295 | 0.128 | 0.174 | 3 | 17 | 0 | 3 | 0.906 | 0.380 | -0.033 |
| Static, SD x5, seed 0 | 0 | 96 | 1 | 0 | 1.000 | 5.641 | 0.174 | 19 | 19 | 0 | 0 | 0.842 | 0.829 | 0.001 |
| Static, SD x5, seed 0 | 0 | 107 | 1 | 0 | 1.000 | 8.159 | 0.174 | 19 | 19 | 0 | 3 | 0.778 | 0.384 | -0.262 |

![Consensus capture](phase3_evidence/figures/fig_E2_consensus_capture.png)

The sequence is:

1. **Attackers form a coalition with no internal conflict.** They send identical reports from round 100, so their mutual weights decay towards 0 and they have no edges with each other. Each attacker's degree is 17, one edge to every honest node.
2. **High volatility fills in the honest part of the graph.** The long-run mean honest-pair weight is γ·σ_noise·2/√π (DERIVED). Under the SD reading this is 0.176 at 3×, 0.235 at 4× and 0.293 at 5×, against θ = 0.174. Under the variance reading at 5× it is 0.131, below θ, which is consistent with no captures leading to flags under that reading.
3. **Greedy MIS selects the coalition.** Greedy picks the minimum-degree node. Once every honest node has degree 18 or more, attackers have the lowest degree and the consensus set becomes the attackers.
4. **Every honest node is flagged in the same round.** Consensus error jumps to +3.000 (δ), honest trust collapses, and attacker trust returns to about 1.

The consequences go beyond FPR:

- **Consensus integrity:** in those rounds the attackers set the consensus value.
- **Detection coverage overstates the outcome.** Coverage is 100% in these cells because it counts first detection. By round 139, attackers can already be unflagged again:

| γ reading | Method | Attackers flagged at round 139 (of 3) | Flagged rounds per attacker (of 40) | Honest mean trust, round 139 |
|---|---|---|---|---|
| std | AEWMA raw β | 2.97 | 39.91 | 0.814 |
| std | AEWMA normalized β | 0.87 | 24.55 | 0.348 |
| std | Static | 3.00 | 32.88 | 0.599 |
| variance | AEWMA raw β | 3.00 | 40.00 | 0.909 |
| variance | AEWMA normalized β | 3.00 | 28.88 | 0.913 |
| variance | Static | 3.00 | 32.94 | 0.721 |

- **Stake:** the honest stake lost in the primary cells is about 5.59% (raw β) and 73.15% (normalized β) across all runs. That is about 93% and 99% per flagged run (DERIVED from the table in Sec. 4.1). A single capture round can do most of that damage under the frozen A-15 slashing rule.

**The all-or-nothing pattern differs from the paper's.** The paper reads 0.06% as a single honest flag in 100 runs. Across 310 AEWMA cells and 31,000 runs here, no run flags only some honest nodes.

The paired-comparison status for TtD is reported in the official tables. Of 180 primary-rule E2 pairs, 136 are complete and comparable, 24 are conditional and 20 are not comparable. The pairs that are not complete are the identity-stress cells, the static [0, 139] cells at high γ, and one θ diagnostic. They are not reported as reductions.

### 4.6 Parameters

| γ reading | γ | Method | Effective β | β* | Mean σ_t in window | Mean α_t in window | α_t at round 100 |
|---|---|---|---|---|---|---|---|
| std | 1× | AEWMA raw β | 1.0000 | 0.0503 | 1.0723 | 0.3861 | 0.3860 |
| std | 1× | AEWMA normalized β | 19.8896 | 1.0000 | 1.0723 | 0.0358 | 0.0358 |
| variance | 1× | AEWMA raw β | 1.0000 | 0.0503 | 1.0723 | 0.3861 | 0.3860 |
| variance | 1× | AEWMA normalized β | 19.8896 | 1.0000 | 1.0723 | 0.0358 | 0.0358 |
| std | 5× | AEWMA raw β | 1.0000 | 0.0503 | 1.0965 | 0.3816 | 0.3816 |
| std | 5× | AEWMA normalized β | 19.8896 | 1.0000 | 1.0965 | 0.0351 | 0.0351 |
| variance | 5× | AEWMA raw β | 1.0000 | 0.0503 | 1.0764 | 0.3853 | 0.3853 |
| variance | 5× | AEWMA normalized β | 19.8896 | 1.0000 | 1.0764 | 0.0357 | 0.0357 |

α is not changed by volatility on this scale: at 5× the attack itself dominates σ_t, so raw β gives α ≈ 0.38 and normalized β gives α ≈ 0.035. Static α and β are `diagnostic_not_applied`.

### 4.7 Scoring-window sensitivity at 5×

Same report streams scored on other windows; these are not additional Monte Carlo runs.

| γ reading | Method | Window | Role | Rounds | Ever % mean ± SD | Ever flagged / denominator | End % | Node-round % | Pre-existing | Fresh |
|---|---|---|---|---|---|---|---|---|---|---|
| std | AEWMA raw β | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 1.00 ± 10.00 | 17 / 1700 | 1.00 | 1.000 | 0 | 17 |
| std | AEWMA raw β | event | PRIMARY | [100, 139] | 6.00 ± 23.87 | 102 / 1700 | 1.00 | 0.175 | 0 | 102 |
| std | AEWMA raw β | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 6.00 ± 23.87 | 102 / 1700 | 1.00 | 0.050 | 0 | 102 |
| std | AEWMA raw β | post_switch | SCORING-WINDOW-SENSITIVITY | [100, 139] | 6.00 ± 23.87 | 102 / 1700 | 1.00 | 0.175 | 0 | 102 |
| std | AEWMA raw β | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| std | AEWMA raw β | pre_switch | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| std | AEWMA normalized β | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 71.00 ± 45.60 | 1207 / 1700 | 71.00 | 71.000 | 1105 | 153 |
| std | AEWMA normalized β | event | PRIMARY | [100, 139] | 74.00 ± 44.08 | 1258 / 1700 | 71.00 | 9.150 | 0 | 1258 |
| std | AEWMA normalized β | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 74.00 ± 44.08 | 1258 / 1700 | 71.00 | 2.614 | 0 | 1258 |
| std | AEWMA normalized β | post_switch | SCORING-WINDOW-SENSITIVITY | [100, 139] | 74.00 ± 44.08 | 1258 / 1700 | 71.00 | 9.150 | 0 | 1258 |
| std | AEWMA normalized β | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| std | AEWMA normalized β | pre_switch | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| std | Static | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| std | Static | event | PRIMARY | [100, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| std | Static | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| std | Static | post_switch | SCORING-WINDOW-SENSITIVITY | [100, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| std | Static | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| std | Static | pre_switch | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA raw β | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA raw β | event | PRIMARY | [100, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA raw β | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA raw β | post_switch | SCORING-WINDOW-SENSITIVITY | [100, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA raw β | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA raw β | pre_switch | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | event | PRIMARY | [100, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | post_switch | SCORING-WINDOW-SENSITIVITY | [100, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | AEWMA normalized β | pre_switch | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | endpoint | SCORING-WINDOW-SENSITIVITY | [139, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | event | PRIMARY | [100, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | full_run | SCORING-WINDOW-SENSITIVITY | [0, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | post_switch | SCORING-WINDOW-SENSITIVITY | [100, 139] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | pre_event | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |
| variance | Static | pre_switch | SCORING-WINDOW-SENSITIVITY | [0, 99] | 0.00 ± 0.00 | 0 / 1700 | 0.00 | 0.000 | 0 | 0 |

### 4.8 Sensitivity at 5×

**Self-excluded trust average:**

| γ reading | γ | Method | trust_average | Cell | FPR ever % mean ± SD | Ever flagged / denominator | TtD mean ± SD | Complete / partial / none | Coverage % | KM mean | Attacker-in-set rounds after switch | Node 0 attacker runs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| std | 5× | AEWMA raw β | self_excluded | E2-0a3493efc2 | 6.00 ± 23.87 | 102 / 1700 | 1.02 ± 0.12 | 100 / 0 / 0 | 100.0 | 1.02 | 0.07 | 0 |
| std | 5× | AEWMA normalized β | self_excluded | E2-6770744da8 | 74.00 ± 44.08 | 1258 / 1700 | 12.79 ± 0.25 | 100 / 0 / 0 | 100.0 | 12.79 | 3.85 | 0 |
| std | 5× | Static | self_excluded | E2-69950ba532 | 5.88 ± 0.00 | 100 / 1700 | 8.12 ± 0.28 | 100 / 0 / 0 | 100.0 | 8.12 | 0.00 | 0 |
| variance | 5× | AEWMA raw β | self_excluded | E2-14291184ec | 0.00 ± 0.00 | 0 / 1700 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 | 0 |
| variance | 5× | AEWMA normalized β | self_excluded | E2-34052d34dc | 0.00 ± 0.00 | 0 / 1700 | 12.12 ± 0.21 | 100 / 0 / 0 | 100.0 | 12.12 | 0.12 | 0 |
| variance | 5× | Static | self_excluded | E2-67cb8c8788 | 4.47 ± 2.52 | 76 / 1700 | 8.06 ± 0.16 | 100 / 0 / 0 | 100.0 | 8.06 | 0.00 | 0 |

The 5.88% static value is the only E2 static cell inside the paper's interval, and it is an artefact. **Node 0 alone is flagged** in 100 of 100 runs, and in all 76 flagged runs under the variance reading (`mechanism/E2_static_self_excluded_flagged_nodes.csv`). With C_t = {0} and self-exclusion the reference set is empty, so `average_weight_to_set` falls back to averaging over all other nodes, including attackers. Its SD of 0.00 also does not match the paper's 8.5.

**Trial-prefix σ_normal:**

| γ reading | γ | Method | calibration_source | Cell | FPR ever % mean ± SD | Ever flagged / denominator | TtD mean ± SD | Complete / partial / none | Coverage % | KM mean | Attacker-in-set rounds after switch | Node 0 attacker runs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| std | 5× | AEWMA normalized β | trial_prefix | E2-a57fcf2eee | 73.00 ± 44.62 | 1241 / 1700 | 12.80 ± 0.46 | 100 / 0 / 0 | 100.0 | 12.80 | 3.72 | 0 |
| variance | 5× | AEWMA normalized β | trial_prefix | E2-c1bf95c520 | 0.00 ± 0.00 | 0 / 1700 | 12.55 ± 0.50 | 100 / 0 / 0 | 100.0 | 12.55 | 0.18 | 0 |

### 4.9 Diagnostics at 5×

**DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION.** These do not replace the shared θ = 3μ_d result, and none is adopted.

| γ reading | Method | θ | Cell | FPR ever % mean ± SD | Ever flagged / denominator | TtD mean ± SD | Complete / partial / none | Coverage % | Attacker-in-set rounds | Degenerate runs |
|---|---|---|---|---|---|---|---|---|---|---|
| std | AEWMA raw β | 2μ_d shared | E2-3c04001999 | 100.00 ± 0.00 | 1700 / 1700 | 1.02 ± 0.14 | 100 / 0 / 0 | 100.0 | 18.89 | 0 |
| std | AEWMA raw β | 5μ_d shared | E2-9d7746ca2f | 0.00 ± 0.00 | 0 / 1700 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 0.00 | 0 |
| std | AEWMA raw β | 10μ_d shared | E2-8216530931 | 0.00 ± 0.00 | 0 / 1700 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 0.00 | 0 |
| std | AEWMA normalized β | 2μ_d shared | E2-d0ee03aec8 | 100.00 ± 0.00 | 1700 / 1700 | 12.70 ± 0.33 | 99 / 1 / 0 | 99.0 | 22.67 | 0 |
| std | AEWMA normalized β | 5μ_d shared | E2-1e05dad4ef | 0.00 ± 0.00 | 0 / 1700 | 12.81 ± 0.23 | 100 / 0 / 0 | 100.0 | 1.71 | 0 |
| std | AEWMA normalized β | 10μ_d shared | E2-915c07a1e9 | 0.00 ± 0.00 | 0 / 1700 | 12.81 ± 0.23 | 100 / 0 / 0 | 100.0 | 4.93 | 0 |
| std | Static | 2μ_d shared | E2-5b059766f1 | 0.00 ± 0.00 | 0 / 1700 | 8.12 ± 0.28 | 100 / 0 / 0 | 100.0 | 0.00 | 100 |
| std | Static | 5μ_d shared | E2-beb512f8a5 | 0.00 ± 0.00 | 0 / 1700 | 8.12 ± 0.28 | 100 / 0 / 0 | 100.0 | 0.00 | 100 |
| std | Static | 10μ_d shared | E2-d540e79968 | 0.00 ± 0.00 | 0 / 1700 | 8.12 ± 0.28 | 100 / 0 / 0 | 100.0 | 0.00 | 100 |
| std | Static | k_scaled | E2-645cfa0c03 | 0.00 ± 0.00 | 0 / 1700 | 8.12 ± 0.28 | 100 / 0 / 0 | 100.0 | 0.00 | 82 |
| std | Static | horizon_scaled | E2-e6eb96b830 | 0.00 ± 0.00 | 0 / 1700 | 8.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 3.01 | 0 |
| std | Static time-averaged | 3μ_d shared | E2-4f1429833a | 0.00 ± 0.00 | 0 / 1700 | – | 0 / 100 / 0 | 0.0 | 3.01 | 0 |
| variance | AEWMA raw β | 2μ_d shared | E2-adea6f4cd5 | 0.00 ± 0.00 | 0 / 1700 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 0.00 | 0 |
| variance | AEWMA raw β | 5μ_d shared | E2-4cf9d61ba4 | 0.00 ± 0.00 | 0 / 1700 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 0.00 | 0 |
| variance | AEWMA raw β | 10μ_d shared | E2-cd11ab2c6f | 0.00 ± 0.00 | 0 / 1700 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 0.00 | 0 |
| variance | AEWMA normalized β | 2μ_d shared | E2-6beef1aed5 | 0.00 ± 0.00 | 0 / 1700 | 12.21 ± 0.27 | 100 / 0 / 0 | 100.0 | 0.00 | 0 |
| variance | AEWMA normalized β | 5μ_d shared | E2-6a62839f4c | 0.00 ± 0.00 | 0 / 1700 | 12.12 ± 0.21 | 100 / 0 / 0 | 100.0 | 1.69 | 0 |
| variance | AEWMA normalized β | 10μ_d shared | E2-3bbec1d379 | 0.00 ± 0.00 | 0 / 1700 | 12.12 ± 0.21 | 100 / 0 / 0 | 100.0 | 4.89 | 0 |
| variance | Static | 2μ_d shared | E2-87120c913d | 0.00 ± 0.00 | 0 / 1700 | 8.06 ± 0.16 | 100 / 0 / 0 | 100.0 | 0.00 | 100 |
| variance | Static | 5μ_d shared | E2-318dbcd5d0 | 0.00 ± 0.00 | 0 / 1700 | 8.06 ± 0.16 | 100 / 0 / 0 | 100.0 | 0.00 | 100 |
| variance | Static | 10μ_d shared | E2-1615022ef4 | 0.00 ± 0.00 | 0 / 1700 | 8.06 ± 0.16 | 100 / 0 / 0 | 100.0 | 0.00 | 100 |
| variance | Static | k_scaled | E2-7bd03381f8 | 0.00 ± 0.00 | 0 / 1700 | 8.06 ± 0.16 | 100 / 0 / 0 | 100.0 | 0.00 | 82 |
| variance | Static | horizon_scaled | E2-10683ff271 | 0.00 ± 0.00 | 0 / 1700 | 8.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 3.06 | 0 |
| variance | Static time-averaged | 3μ_d shared | E2-6a36987dac | 0.00 ± 0.00 | 0 / 1700 | – | 0 / 100 / 0 | 0.0 | 3.06 | 0 |

θ decides the AEWMA outcome: 100% FPR at 2μ_d, 6% or 74% at 3μ_d, and 0% at 5μ_d and 10μ_d. Static FPR stays at 0% at every θ tested with highest-ID attackers, so **no θ tested gives the paper's result for both methods**.

## 5. Static-graph degeneracy, MIS membership and oracle identity

### 5.1 Primary cells

| Exp. | Method | γ reading | γ | IDs | Baseline degenerate runs | Complete-graph rounds (fraction) | Singleton-set rounds (fraction) | Singleton node: runs | Node 0 attacker runs | Singleton-attacker rounds | Attacker-in-set rounds after switch | Baseline honest flags | Attacker pre-flags any / last |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | AEWMA raw β | – | – | highest | 0 / 100 | 0.000 | 0.000 | – | 0 | 0.0 | 0.00 | 0 | 0 / 0 |
| E1 | AEWMA normalized β | – | – | highest | 0 / 100 | 0.000 | 0.000 | – | 0 | 0.0 | 0.12 | 0 | 0 / 0 |
| E1 | Static | – | – | highest | 100 / 100 | 0.948 | 0.948 | 0:100 | 0 | 0.0 | 0.00 | 0 | 0 / 0 |
| E2 | AEWMA raw β | std | 1 | highest | 0 / 100 | 0.000 | 0.000 | – | 0 | 0.0 | 0.00 | 0 | 0 / 0 |
| E2 | AEWMA normalized β | std | 1 | highest | 0 / 100 | 0.000 | 0.000 | – | 0 | 0.0 | 0.12 | 0 | 0 / 0 |
| E2 | Static | std | 1 | highest | 100 / 100 | 0.948 | 0.948 | 0:100 | 0 | 0.0 | 0.00 | 0 | 0 / 0 |
| E2 | AEWMA raw β | var | 1 | highest | 0 / 100 | 0.000 | 0.000 | – | 0 | 0.0 | 0.00 | 0 | 0 / 0 |
| E2 | AEWMA normalized β | var | 1 | highest | 0 / 100 | 0.000 | 0.000 | – | 0 | 0.0 | 0.12 | 0 | 0 / 0 |
| E2 | Static | var | 1 | highest | 100 / 100 | 0.948 | 0.948 | 0:100 | 0 | 0.0 | 0.00 | 0 | 0 / 0 |
| E2 | AEWMA raw β | std | 5 | highest | 0 / 100 | 0.000 | 0.000 | – | 0 | 0.0 | 0.07 | 0 | 0 / 0 |
| E2 | AEWMA normalized β | std | 5 | highest | 0 / 100 | 0.000 | 0.000 | – | 0 | 0.0 | 3.85 | 0 | 0 / 0 |
| E2 | Static | std | 5 | highest | 100 / 100 | 0.948 | 0.948 | 0:100 | 0 | 0.0 | 0.00 | 0 | 0 / 0 |
| E2 | AEWMA raw β | var | 5 | highest | 0 / 100 | 0.000 | 0.000 | – | 0 | 0.0 | 0.00 | 0 | 0 / 0 |
| E2 | AEWMA normalized β | var | 5 | highest | 0 / 100 | 0.000 | 0.000 | – | 0 | 0.0 | 0.12 | 0 | 0 / 0 |
| E2 | Static | var | 5 | highest | 100 / 100 | 0.948 | 0.948 | 0:100 | 0 | 0.0 | 0.00 | 0 | 0 / 0 |

- **Static:** all 100 runs are degenerate at baseline. The consensus set is {node 0} for 94.8% of rounds, as the Phase 2 note predicted. Static trust is therefore measured against a single node.
- **AEWMA:** no baseline degeneracy. Under normalized β an attacker is briefly in the set just after the switch, for 0.12 rounds on average, which is why capture and no-flag can coexist in the run-level table.

`baseline_graph_degenerate` is a conservative sentinel. It does not by itself prove unsound consensus.

### 5.2 Identity stress

| γ reading | γ | Method | identity_policy | Cell | FPR ever % mean ± SD | Ever flagged / denominator | TtD mean ± SD | Complete / partial / none | Coverage % | KM mean | Attacker-in-set rounds after switch | Node 0 attacker runs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| std | 5× | AEWMA raw β | highest | E2-7544aed3c1 | 6.00 ± 23.87 | 102 / 1700 | 1.02 ± 0.12 | 100 / 0 / 0 | 100.0 | 1.02 | 0.07 | 0 |
| std | 5× | AEWMA raw β | random | E2-faa47fd978 | 40.00 ± 49.24 | 680 / 1700 | 1.01 ± 0.07 | 100 / 0 / 0 | 100.0 | 1.01 | 0.65 | 19 |
| std | 5× | AEWMA raw β | lowest | E2-2ffa2013c5 | 65.00 ± 47.94 | 1105 / 1700 | 1.01 ± 0.10 | 100 / 0 / 0 | 100.0 | 1.01 | 1.22 | 100 |
| std | 5× | AEWMA normalized β | highest | E2-cd3df901f9 | 74.00 ± 44.08 | 1258 / 1700 | 12.79 ± 0.25 | 100 / 0 / 0 | 100.0 | 12.79 | 3.85 | 0 |
| std | 5× | AEWMA normalized β | random | E2-5f5f79d9cd | 88.00 ± 32.66 | 1496 / 1700 | 12.86 ± 0.21 | 100 / 0 / 0 | 100.0 | 12.86 | 5.74 | 19 |
| std | 5× | AEWMA normalized β | lowest | E2-9fb89b1fc5 | 96.00 ± 19.69 | 1632 / 1700 | 12.87 ± 0.20 | 100 / 0 / 0 | 100.0 | 12.87 | 6.92 | 100 |
| std | 5× | Static | highest | E2-016e1a9391 | 0.00 ± 0.00 | 0 / 1700 | 8.12 ± 0.28 | 100 / 0 / 0 | 100.0 | 8.12 | 0.00 | 0 |
| std | 5× | Static | random | E2-1e8144e2ff | 19.00 ± 39.43 | 323 / 1700 | 8.10 ± 0.25 | 81 / 19 / 0 | 81.0 | 14.16 | 7.60 | 19 |
| std | 5× | Static | lowest | E2-26539e6936 | 100.00 ± 0.00 | 1700 / 1700 | – | 0 / 100 / 0 | 0.0 | 40.00 | 40.00 | 100 |
| variance | 5× | AEWMA raw β | highest | E2-7d9ed6015e | 0.00 ± 0.00 | 0 / 1700 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 | 0 |
| variance | 5× | AEWMA raw β | random | E2-7de4dbd01b | 0.00 ± 0.00 | 0 / 1700 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 | 19 |
| variance | 5× | AEWMA raw β | lowest | E2-32220aaf0f | 0.00 ± 0.00 | 0 / 1700 | 1.00 ± 0.00 | 100 / 0 / 0 | 100.0 | 1.00 | 0.00 | 100 |
| variance | 5× | AEWMA normalized β | highest | E2-f4a5b4ab42 | 0.00 ± 0.00 | 0 / 1700 | 12.12 ± 0.21 | 100 / 0 / 0 | 100.0 | 12.12 | 0.12 | 0 |
| variance | 5× | AEWMA normalized β | random | E2-755d3d02da | 0.00 ± 0.00 | 0 / 1700 | 12.12 ± 0.22 | 100 / 0 / 0 | 100.0 | 12.12 | 0.27 | 19 |
| variance | 5× | AEWMA normalized β | lowest | E2-60854d0ee2 | 0.00 ± 0.00 | 0 / 1700 | 12.11 ± 0.20 | 100 / 0 / 0 | 100.0 | 12.11 | 0.31 | 100 |
| variance | 5× | Static | highest | E2-f728639e03 | 0.00 ± 0.00 | 0 / 1700 | 8.06 ± 0.16 | 100 / 0 / 0 | 100.0 | 8.06 | 0.00 | 0 |
| variance | 5× | Static | random | E2-e6c2163d13 | 19.00 ± 39.43 | 323 / 1700 | 8.02 ± 0.07 | 81 / 19 / 0 | 81.0 | 14.09 | 7.60 | 19 |
| variance | 5× | Static | lowest | E2-b2fa34e2a7 | 100.00 ± 0.00 | 1700 / 1700 | – | 0 / 100 / 0 | 0.0 | 40.00 | 40.00 | 100 |

| Exp. | Method | γ reading | γ | IDs | Baseline degenerate runs | Complete-graph rounds (fraction) | Singleton-set rounds (fraction) | Singleton node: runs | Node 0 attacker runs | Singleton-attacker rounds | Attacker-in-set rounds after switch | Baseline honest flags | Attacker pre-flags any / last |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | AEWMA raw β | – | – | random | 0 / 100 | 0.000 | 0.000 | – | 19 | 0.0 | 0.00 | 0 | 0 / 0 |
| E1 | AEWMA normalized β | – | – | random | 0 / 100 | 0.000 | 0.000 | – | 19 | 0.0 | 0.28 | 0 | 0 / 0 |
| E1 | Static | – | – | random | 100 / 100 | 0.948 | 0.948 | 0:100 | 19 | 25.3 | 7.60 | 0 | 0 / 0 |
| E1 | AEWMA raw β | – | – | lowest | 0 / 100 | 0.000 | 0.000 | – | 100 | 0.0 | 0.00 | 0 | 0 / 0 |
| E1 | AEWMA normalized β | – | – | lowest | 0 / 100 | 0.000 | 0.000 | – | 100 | 0.0 | 0.30 | 0 | 0 / 0 |
| E1 | Static | – | – | lowest | 100 / 100 | 0.948 | 0.948 | 0:100 | 100 | 132.8 | 40.00 | 0 | 0 / 0 |
| E2 | AEWMA raw β | std | 5 | random | 0 / 100 | 0.000 | 0.000 | – | 19 | 0.0 | 0.65 | 0 | 0 / 0 |
| E2 | AEWMA raw β | std | 5 | lowest | 0 / 100 | 0.000 | 0.000 | – | 100 | 0.0 | 1.22 | 0 | 0 / 0 |
| E2 | AEWMA normalized β | std | 5 | random | 0 / 100 | 0.000 | 0.000 | – | 19 | 0.0 | 5.74 | 0 | 0 / 0 |
| E2 | AEWMA normalized β | std | 5 | lowest | 0 / 100 | 0.000 | 0.000 | – | 100 | 0.0 | 6.92 | 0 | 0 / 0 |
| E2 | Static | std | 5 | random | 100 / 100 | 0.948 | 0.948 | 0:100 | 19 | 25.3 | 7.60 | 0 | 0 / 0 |
| E2 | Static | std | 5 | lowest | 100 / 100 | 0.948 | 0.948 | 0:100 | 100 | 132.8 | 40.00 | 0 | 0 / 0 |
| E2 | AEWMA raw β | var | 5 | random | 0 / 100 | 0.000 | 0.000 | – | 19 | 0.0 | 0.00 | 0 | 0 / 0 |
| E2 | AEWMA raw β | var | 5 | lowest | 0 / 100 | 0.000 | 0.000 | – | 100 | 0.0 | 0.00 | 0 | 0 / 0 |
| E2 | AEWMA normalized β | var | 5 | random | 0 / 100 | 0.000 | 0.000 | – | 19 | 0.0 | 0.27 | 0 | 0 / 0 |
| E2 | AEWMA normalized β | var | 5 | lowest | 0 / 100 | 0.000 | 0.000 | – | 100 | 0.0 | 0.31 | 0 | 0 / 0 |
| E2 | Static | var | 5 | random | 100 / 100 | 0.948 | 0.948 | 0:100 | 19 | 25.3 | 7.60 | 0 | 0 / 0 |
| E2 | Static | var | 5 | lowest | 100 / 100 | 0.948 | 0.948 | 0:100 | 100 | 132.8 | 40.00 | 0 | 0 / 0 |

- **Static inverts when node 0 is an attacker.** With the lowest IDs, FPR is 100% and detection is 0%, with first honest flags at rounds 106–107, as predicted. With random IDs, node 0 is an attacker in 19 of 100 runs, and exactly those 19 runs flag all 17 honest nodes. The 19.0% FPR and 81.0% coverage follow directly.
- **Greedy's tie-break also favours attackers at low IDs under AEWMA.** At 5× SD, raw β rises from 6% (highest IDs) to 40% (random) and 65% (lowest), and normalized β from 74% to 88% and 96%. An honest degree of 17 ties with the attackers, and ties go to the lowest index, so low-ID attackers win ties that high-ID attackers lose (DERIVED from the tie-break rule, consistent with these results).
- **The paper's highest-ID default may therefore understate the capture rate**, under A-04. Both identity readings are preregistered sensitivities, so neither replaces the primary cell.

## 6. Comparison with the published values

### 6.1 E1

| Claim (paper) | Paper value | Ours | Same metric? | Status |
|---|---|---|---|---|
| Static TtD | 8.5 ± 0.6 [8.4, 8.6] | 8.04 ± 0.13 [8.01, 8.06] | Yes: inclusive, per-run mean | Not reproduced; difference −0.46, SD about 4.5 times smaller |
| AEWMA TtD | 1.7 ± 0.5 [1.6, 1.8] | Raw 1.00 ± 0.00; normalized 12.03 ± 0.11 | Yes | Not reproduced under either reading |
| Reduction | About 80% | Raw 87.6%; normalized −49.7% | Yes, DERIVED | Depends entirely on the β reading |
| Runs detected within 2 rounds | 95% | Raw 100%; normalized 0% | Yes | Depends on the β reading |
| Fig. 3 static honest trust, round 100 | About 0.80 (read from figure) | 0.841 at round 99 | Approximate | Differs |

### 6.2 E2

| Claim (paper) | Paper value | Ours, SD × γ | Ours, variance × γ | Same metric? | Status |
|---|---|---|---|---|---|
| Static FPR at 5× | 6.9% ± 8.5% [5.2, 8.6] | 0.00% ± 0.00% | 0.00% ± 0.00% | Assumed: A-14 distinct honest ever flagged, 17 denominator, A-12 window | Not reproduced |
| AEWMA FPR at 5× | 0.06% ± 0.59% [0.0, 0.2] | Raw 6.00% ± 23.87%; normalized 74.00% ± 44.08% | 0.00% ± 0.00% both | Assumed as above | SD: not reproduced. Variance: consistent with the interval, though no single flag occurs |
| FPR reduction at 5× | 99% | Undefined; AEWMA worse | Undefined; both 0 | DERIVED | Not reproduced |
| Both 0% at 1× | 0% | 0% | 0% | Assumed as above | Reproduced |
| Small AEWMA bar at 4× (Fig. 4) | Small, non-zero | 0% | 0% | Assumed as above | Not observed in primary cells |

The FPR comparison is conditional. The paper does not state its window or attacker state, so matching definitions here means the frozen preregistered choices.

### 6.3 Post-hoc scan

This scan looks across all registered cells for agreement. **It is reporting, not selection**, and no cell found here changes the primary result.

| Post-hoc scan, not a selection | Searched | Cells inside |
|---|---|---|
| E1 static TtD inside 8.38–8.62 | 31 cells | 0 |
| E1 AEWMA TtD inside 1.60–1.80 | 31 cells | 0 |
| E2 static FPR at 5× inside 5.21–8.59 | 34 static cells at 5× | 1: E2-69950ba532 (5.88 ± 0.00) |
| E2 AEWMA FPR at 5× inside 0–0.18 | 62 AEWMA cells at 5× | 49 |
| E2 pairs with both inside their paper intervals | all paired cells at 5× | 0 |

The 49 AEWMA cells near zero are those where capture is absent: the variance reading, θ ≥ 5μ_d and similar. In none of them does the paired static cell also fall inside the paper's interval.

## 7. Discrepancies and their explanations

Each entry is labelled:

- **EVIDENCED:** shown by validated records or replays.
- **DERIVED:** calculated from the model, not separately simulated.
- **HYPOTHESIS:** consistent with the evidence, untested.
- **UNRESOLVED:** no adequate explanation.

No hypothesis below was tested by changing a parameter, because that would be tuning. Any test needs a new preregistered decision.

| Method | Flag threshold on w̄ (K·ln 1/τ) | Attacker w̄, round 99 | Attacker w̄, round 100 | Run range, round 100 | α_100 | σ_100 | Honest trust, round 99 |
|---|---|---|---|---|---|---|---|
| AEWMA raw beta | 1.090 | 0.057 | 1.196 | [1.182, 1.213] | 0.3860 | 1.0724 | 0.954 |
| AEWMA normalized beta | 1.090 | 0.056 | 0.164 | [0.145, 0.183] | 0.0358 | 1.0724 | 0.954 |
| Static | 28.863 | 5.803 | 8.794 | [7.831, 9.585] | not applied | 1.0724 | 0.841 |

### D1. E1 AEWMA TtD: 1.00 or 12.03, against 1.7

- **EVIDENCED, raw β gives exactly 1.** α_100 = 0.386, so the attacker's average weight jumps from 0.057 to 1.196 in one round (run range 1.182–1.213), above the flag threshold of 1.090 in every run.
- **EVIDENCED, normalized β gives about 12.** Effective β is 19.89, so α_100 = 0.0358 and the weight grows slowly. It crosses the threshold at about the twelfth round.
- **DERIVED, what 1.7 would require.** Detection in round 1 needs α > about 0.351. At σ_100 = 1.072 that corresponds to raw β of about 1.19. Close to that value run-to-run differences would straddle the threshold, giving a mix of 1 and 2. A 30/70 mix of 1 and 2 has mean 1.7 and SD 0.46, close to the paper's 1.7 ± 0.5.
- **HYPOTHESIS.** The paper's effective configuration sits close to this threshold. This is not established, and the published β = 1.0 under the raw reading does not reach it. The registered E4 detection sweep (Phase 4) covers a β grid, but must not be used to pick a best-fitting value.
- **UNRESOLVED.** Which reading or additional detail produces 1.7.

### D2. E1 static TtD: 8.04 against 8.5

- **EVIDENCED.** With C_t = {0}, an attacker's average weight is its weight to node 0. It starts near 5.80 and grows by about 3 per round towards 28.86, so detection falls on the eighth round, occasionally the ninth. SD is small because the attack increments are nearly deterministic.
- **DERIVED.** The paper's Fig. 3 shows honest static trust near 0.80 at round 100, implying w̄ of about 7.0, higher than ours. A higher start with the same growth would detect **sooner**, not later. Reaching 8.5 from 7.0 needs growth of about 2.6 per round rather than 3.
- **HYPOTHESIS.** The paper's consensus set may not be a single honest node, so an attacker's average might be diluted or vary more between runs. That would also fit its SD being about 4.5 times ours. The θ diagnostics here do not reach 8.5 (range 8.00–8.04).
- **UNRESOLVED.** Figures are read approximately, and the paper does not state θ.

### D3. E2 static FPR: 0% against 6.9%

- **EVIDENCED.** Honest weight to node 0 reaches about 17.5 by round 139 at 5× SD (from honest mean trust excluding node 0), far below the flag threshold of 28.86. This matches the preregistered 17.6.
- **EVIDENCED.** Longer exposure crosses it: 91% at 4× and 94% at 5× on [0, 139].
- **HYPOTHESIS.** An exposure between 40 and 140 rounds could give a low, partial flag rate. A rough calculation suggests about 70 volatile rounds at 5× SD. No registered cell tests that, and it was not run.
- **UNRESOLVED.** The paper's event timing, and whether its graph is degenerate.

### D4. E2 AEWMA FPR: 6% or 74% against 0.06% under the SD reading

- **EVIDENCED.** Consensus capture, Sec. 4.5. It needs identical attacker reports, high SD volatility and θ below the honest pair weight.
- **HYPOTHESIS.** The paper may use a larger θ, the variance reading of γ, or attackers that are not simultaneously active. Each removes capture here. Each also leaves static at 0%, so none alone explains both Table 4 values.
- **UNRESOLVED.** Whether the paper's design has capture at all. No E2 cell tests noisy attacker reports (E1 only), so how much the identical-report assumption (A-10) contributes under volatility is not measured directly.

### D5. Ordering reversal

- **EVIDENCED, conditional.** Under the frozen primary assumptions with the SD reading, AEWMA has higher FPR than static at 5× (paired differences +6.00 and +74.00). Under the variance reading both are 0.
- **DERIVED.** The two methods fail differently under the frozen assumptions. Static needs long cumulative exposure and is insensitive to attackers. AEWMA stays calm until capture, then fails completely.
- This is reported as a substantive finding about the frozen configuration, not as a finding about the authors' experiment.

## 8. Preregistered predictions

These were recorded in Phase 2 Sec. 9 and the graph-degeneracy note before any E1–E6 run.

| Prediction | Expected | Observed | Held? |
|---|---|---|---|
| E1 AEWMA raw β TtD | About 1 | 1.00 | Yes |
| E1 AEWMA normalized β TtD | About 12 | 12.03 | Yes |
| E1 static TtD | About 8 | 8.04 | Yes |
| E2 static, [100, 139], SD × 5 honest w̄ | About 17.6, FPR about 0% | About 17.5, 0.00% | Yes |
| E2 static, [0, 139], SD × 5 | Near 100% | 94.12% (16 of 17; node 0 cannot be flagged) | Yes, with that exception |
| E2 static, [75, 85], SD × 5 | About 0% | 0.00% | Yes |
| Low-ID static stress | Honest FPR near 100% from about round 107; attackers never flagged | 100%, rounds 106–107, 0% coverage | Yes |
| Shared θ: complete graph by rounds 6–8 | Yes | 94.8% of 140 rounds complete, implying about round 7 | Yes |
| Elapsed-rounds θ never degenerates | Yes | 0 degenerate runs | Yes |

AEWMA consensus capture was **not** predicted in Phase 2. The Phase 2 note did describe greedy selecting attackers when only attacker pairs lack edges, for the K-scaled static diagnostic, but not this AEWMA outcome.

## 9. FPR, detection, censoring and pre-existing flags

**FPR definitions (Phase 2 Sec. 6.2).** For honest set H and window [s, e]:

| Estimand | Definition |
|---|---|
| `ever_pct` (**primary**, A-14) | Honest nodes flagged in any round of [s, e], over \|H\| |
| `end_pct` | Flagged in round e, over \|H\| |
| `node_round_pct` | Flagged (node, round) pairs, over \|H\| × window length |
| `preexisting_count` | Flagged in round s − 1 |
| `fresh_pct` | Flagged in [s, e] and not pre-existing, over \|H\| |
| `conditional_pct` | Fresh, over \|H\| − pre-existing |
| Stake lost | Honest stake lost, reported separately from FPR |

\|H\| is 17 with active or dormant attackers, and 20 with none. Pooled denominators are 1,700 and 2,000 per 100-run cell.

**Detection definitions.** An attacker is pre-flagged if flagged before round 100, and is eligible if not flagged in round 99. Fresh TtD is measured only for eligible attackers. Pre-flagged attackers are never counted as TtD = 1. Eligible attackers never detected are censored at 40 rounds. Run TtD exists only when every eligible attacker is detected; others are counted, not imputed.

| Exp. | Cells | Attacker-runs counted | Attackers pre-flagged (any round) | Attackers pre-flagged (last round) | Cells with any attacker pre-flag | Honest pre-existing flags at window start |
|---|---|---|---|---|---|---|
| E1 | 31 | 9300 | 0 | 0 | 0 | 0 |
| E2 | 490 | 93000 | 157 | 157 | 1 | 0 |

The only pre-flags are in `E2-c0df62f165` (static, [0, 139], SD × 5): 157 of 300 attacker-runs. In 22 runs no attacker was eligible, so fresh TtD is undefined there. Its TtD mean of 1.16 covers 78 of 100 runs, reflects cumulative volatility rather than the attack, and is not a detection result.

No attacker was censored in the primary E1 or E2 cells. Censoring appears in 33 E2 cells: static identity-stress, some diagnostics and some AEWMA mandatory alternatives, shown by the partial count and KM mean in the appendix.

## 10. A29: greedy versus exact MIS

**Scope:** 30 runs × 140 rounds per cell, with an exact solver under a 2,000,000-call budget. All rounds were certified.

| Role | Method | Cell | Runs | Rounds | Certified | Uncertified | Same size | Size differs | Same size, different members | TtD mean | FPR ever % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NAMED scenario | AEWMA raw β | A29-1c4b9f4633 | 30 | 4200 | 4200 | 0 | 4200 | 0 | 23 | 1.00 | 0.00 |
| Extra audit | AEWMA normalized β | A29-1fa9252dc5 | 30 | 4200 | 4200 | 0 | 4200 | 0 | 0 | 12.03 | 0.00 |
| Extra audit | Static | A29-14641afa4d | 30 | 4200 | 4200 | 0 | 4197 | 3 | 45 | 8.01 | 0.00 |

- **Named scenario (AEWMA raw β):** greedy matched the exact maximum size in all 4,200 of 4,200 certified rounds. The paper's Proposition 1 check holds in this one specified scenario.
- **Membership can still differ.** In 23 of those rounds greedy chose a different set of the same size, so the sets are not interchangeable.
- **Extra audits:** normalized β matched in all rounds with identical membership. Static had 3 size mismatches in 4,200 rounds and 45 membership differences, so greedy is **not** always optimal here.
- **Limit:** the audit covers no-volatility E1 settings only. It does not cover the E2 high-volatility rounds where capture occurs, which is where a greedy-versus-exact difference would matter most. Whether exact MIS would also select the coalition is untested.

## 11. Unresolved assumptions and limitations

**Assumptions the results depend on (`ASSUMPTION_REGISTER.md`):**

| ID | Assumption | Effect seen here |
|---|---|---|
| A-01 | β raw vs normalized | Decisive for E1 AEWMA: 1.00 vs 12.03 |
| A-03 | γ on SD vs variance | Decisive for E2 AEWMA: 6% or 74% vs 0% |
| A-04 | θ = 3μ_d shared; unspecified in the paper; provisional | Decisive for capture: 100%, 6–74%, 0% at 2, 3, 5μ_d |
| A-05, A-29 | Greedy MIS with lowest-index ties | Determines who wins degree ties; see Sec. 5.2 |
| A-06 | Literal average, with fallback when self-exclusion empties the set | Produces the 5.88% node 0 artefact |
| A-10 | Attacks are exactly y + δ | Creates the no-conflict coalition; noisy variant tested in E1 only |
| A-11 | Synthetic truth | Trust metrics are translation-invariant under additive noise; this is not a historical-data reproduction |
| A-12 | FPR window [100, 139] | Static FPR 0% vs 94% on [0, 139] |
| A-13 | 3 active attackers in E2 | AEWMA FPR occurs only with active attackers |
| A-14 | FPR = distinct honest ever flagged | Identified from the paper's 1/17 arithmetic, not stated |
| A-15 | Slashing rule | Sets the stake loss per flag |
| A-23 | Pre-flag eligibility | Matters only in the one [0, 139] cell |
| A-28 | Highest-ID attackers by default | Strong effect on both methods |

**Limitations:**

- **Not a full reproduction.** Simulation only, with synthetic truth; no historical ETH/USD data, no Solidity or gas results, and the authors' code was not consulted.
- **Phase 4 and 5 are not run.** E3, E4, E5 and E6 are out of scope, and Phase 4 needs separate approval.
- **Mechanism replays are examples.** Round-level detail comes from specific registered seeds. The run-level consistency covers all E2 runs, but "attacker in the set after the switch" counts rounds, including brief early presence, so it does not by itself prove the timing in every run.
- **Stored traces are limited.** Full per-round trust exists for 2 seeds per primary cell, so the plan's across-run trust and weight distributions are not available without replay.
- **Rough calculations.** Items marked DERIVED are hand or mean-field estimates, not simulations.
- **Figure-derived paper values.** Values read from the paper's figures are approximate.
- **CIs on all-or-nothing outcomes.** The registered t-interval is rough for near-binary per-run outcomes, and can extend below 0.
- **Integrity limits.** Manifests are hashed, not cryptographically signed. The raw archive has one copy on this machine, so it is not protected against disk loss until it is copied elsewhere.
- **Review scope.** The Phase 1 mutation check was not rerun, because no simulation code changed since it last passed. Results have not been independently re-executed.

## 12. Evidence

Under `reports/published/phase3_evidence/` (see `README.md` there for hashes and the archive location):

| Item | Path |
|---|---|
| Original release record, byte-identical | `RELEASE_RECORD.md` |
| Official tables and manifests, E1, E2, A29 | `official/` |
| Validation, verify and rerun logs; test results | `logs/` |
| Mechanism evidence | `mechanism/` |
| Figures | `figures/` |
| Generators | `reports/published/scripts/phase3_*.py` |

## Appendix: all E1 and E2 cells

C/P/N = runs complete / partial censored / none eligible. KM = Kaplan–Meier restricted mean TtD at the 40-round horizon. FPR columns use each cell's primary window. Labels keep their registered meaning: only PRIMARY-BY-PROVENANCE cells are primary, and DIAGNOSTIC cells are **not the paper's defined configuration**. The official CSVs hold every column, including all CIs.

#### E1: PRIMARY-BY-PROVENANCE (3 cells)

| Cell | Label | Method | Other factors | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Ever / denom | End % | Node-round % | Pre-exist | Fresh | Stake lost % | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1-f9670c8db5 | PRIMARY-BY-PROVENANCE | AEWMA raw β | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-cc818a5b33 | PRIMARY-BY-PROVENANCE | AEWMA normalized β | – | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-bc74d50328 | PRIMARY-BY-PROVENANCE | Static | – | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |

#### E1: SENSITIVITY (16 cells)

| Cell | Label | Method | Other factors | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Ever / denom | End % | Node-round % | Pre-exist | Fresh | Stake lost % | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1-1a1dc8c153 | SENSITIVITY | AEWMA raw β | F101 | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-b70c6561bb | SENSITIVITY | AEWMA normalized β | F101 | 12.02 ± 0.11 | [12.00, 12.04] | 100 / 0 / 0 | 100.0 | 12.02 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-f24678e7fc | SENSITIVITY | Static | F101 | 8.03 ± 0.13 | [8.00, 8.06] | 100 / 0 / 0 | 100.0 | 8.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E1-beea48364c | SENSITIVITY | AEWMA raw β | attack noise | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-49d22827fd | SENSITIVITY | AEWMA normalized β | attack noise | 12.09 ± 0.16 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-4a3c781428 | SENSITIVITY | Static | attack noise | 8.04 ± 0.15 | [8.01, 8.07] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E1-a616b8e12f | SENSITIVITY | AEWMA raw β | random IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-66565a03f4 | SENSITIVITY | AEWMA normalized β | random IDs | 12.03 ± 0.11 | [12.01, 12.06] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-c7e785ed6a | SENSITIVITY | Static | random IDs | 8.01 ± 0.06 | [8.00, 8.03] | 81 / 19 / 0 | 81.0 | 14.09 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.663 | 0 | 323 | 19.00 | 100/100 |
| E1-3a30ea057a | SENSITIVITY | AEWMA raw β | lowest IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-02fe310f1b | SENSITIVITY | AEWMA normalized β | lowest IDs | 12.03 ± 0.10 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-050841bc91 | SENSITIVITY | Static | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.462 | 0 | 1700 | 100.00 | 100/100 |
| E1-25f4671e43 | SENSITIVITY | AEWMA raw β | self-excl. | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-27e8e032e1 | SENSITIVITY | AEWMA normalized β | self-excl. | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-06b199a691 | SENSITIVITY | Static | self-excl. | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E1-8d21033f0f | SENSITIVITY | AEWMA normalized β | prefix σ | 12.50 ± 0.49 | [12.40, 12.59] | 100 / 0 / 0 | 100.0 | 12.50 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |

#### E1: DIAGNOSTIC (12 cells)

| Cell | Label | Method | Other factors | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Ever / denom | End % | Node-round % | Pre-exist | Fresh | Stake lost % | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1-6647f3381f | DIAGNOSTIC | AEWMA raw β | θ 2μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-fb801ab27f | DIAGNOSTIC | AEWMA normalized β | θ 2μ | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-234cf754ef | DIAGNOSTIC | Static | θ 2μ | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E1-1f51de932e | DIAGNOSTIC | AEWMA raw β | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-3609889129 | DIAGNOSTIC | AEWMA normalized β | θ 5μ | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-0b27a315f6 | DIAGNOSTIC | Static | θ 5μ | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E1-dab1dac6b5 | DIAGNOSTIC | AEWMA raw β | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-a289f64a6a | DIAGNOSTIC | AEWMA normalized β | θ 10μ | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-7e2aecfe43 | DIAGNOSTIC | Static | θ 10μ | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E1-066a3eba25 | DIAGNOSTIC | Static | θ k_scaled | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E1-947c5cfbc8 | DIAGNOSTIC | Static | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E1-1fc79d50db | DIAGNOSTIC | Static time-averaged | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |

#### E2: PRIMARY-BY-PROVENANCE (30 cells)

| Cell | Label | Method | γ reading | γ | Attackers | Window | Other factors | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Ever / denom | End % | Node-round % | Pre-exist | Fresh | Stake lost % | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E2-6cc8fc19ea | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | active | [100, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-9afb9a344e | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | active | [100, 139] | – | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-8376d13495 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | Static | std | 1 | active | [100, 139] | – | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-a90520572d | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA raw β | var | 1 | active | [100, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-3b3ea09403 | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA normalized β | var | 1 | active | [100, 139] | – | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-79c4ce47ad | PRIMARY-BY-PROVENANCE;CROSS-READING | Static | var | 1 | active | [100, 139] | – | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-b6f33dc850 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | active | [100, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-7508c3f232 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | active | [100, 139] | – | 12.09 ± 0.18 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-84f0903626 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | Static | std | 2 | active | [100, 139] | – | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-7051579fa8 | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA raw β | var | 2 | active | [100, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-87ad2d6d1c | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA normalized β | var | 2 | active | [100, 139] | – | 12.04 ± 0.12 | [12.02, 12.07] | 100 / 0 / 0 | 100.0 | 12.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-0a3a7c1af4 | PRIMARY-BY-PROVENANCE;CROSS-READING | Static | var | 2 | active | [100, 139] | – | 8.05 ± 0.15 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-13c48a453c | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | active | [100, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-0237615682 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | active | [100, 139] | – | 12.27 ± 0.27 | [12.21, 12.32] | 100 / 0 / 0 | 100.0 | 12.27 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-1142648d10 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | Static | std | 3 | active | [100, 139] | – | 8.07 ± 0.19 | [8.04, 8.11] | 100 / 0 / 0 | 100.0 | 8.07 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-45dba8ad65 | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA raw β | var | 3 | active | [100, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ba92282c6a | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA normalized β | var | 3 | active | [100, 139] | – | 12.07 ± 0.16 | [12.04, 12.10] | 100 / 0 / 0 | 100.0 | 12.07 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b3990536df | PRIMARY-BY-PROVENANCE;CROSS-READING | Static | var | 3 | active | [100, 139] | – | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-6fa88fc46f | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | active | [100, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-af53dc3d1b | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | active | [100, 139] | – | 12.56 ± 0.31 | [12.50, 12.62] | 100 / 0 / 0 | 100.0 | 12.56 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-1c61e386af | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | Static | std | 4 | active | [100, 139] | – | 8.09 ± 0.23 | [8.05, 8.14] | 100 / 0 / 0 | 100.0 | 8.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-84acf454b4 | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA raw β | var | 4 | active | [100, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-396fe591d2 | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA normalized β | var | 4 | active | [100, 139] | – | 12.09 ± 0.18 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-40cd8b0e9f | PRIMARY-BY-PROVENANCE;CROSS-READING | Static | var | 4 | active | [100, 139] | – | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-7544aed3c1 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | active | [100, 139] | – | 1.02 ± 0.12 | [1.00, 1.04] | 100 / 0 / 0 | 100.0 | 1.02 | 0/0 | 6.00 ± 23.87 | [1.26, 10.74] | 102/1700 | 1.00 | 0.175 | 0 | 102 | 5.59 | 0/100 |
| E2-cd3df901f9 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | active | [100, 139] | – | 12.79 ± 0.25 | [12.74, 12.84] | 100 / 0 / 0 | 100.0 | 12.79 | 0/0 | 74.00 ± 44.08 | [65.25, 82.75] | 1258/1700 | 71.00 | 9.150 | 0 | 1258 | 73.15 | 0/100 |
| E2-016e1a9391 | PRIMARY-BY-PROVENANCE;TEXTUAL-ANCHOR | Static | std | 5 | active | [100, 139] | – | 8.12 ± 0.28 | [8.06, 8.18] | 100 / 0 / 0 | 100.0 | 8.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-7d9ed6015e | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA raw β | var | 5 | active | [100, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-f4a5b4ab42 | PRIMARY-BY-PROVENANCE;CROSS-READING | AEWMA normalized β | var | 5 | active | [100, 139] | – | 12.12 ± 0.21 | [12.07, 12.16] | 100 / 0 / 0 | 100.0 | 12.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-f728639e03 | PRIMARY-BY-PROVENANCE;CROSS-READING | Static | var | 5 | active | [100, 139] | – | 8.06 ± 0.16 | [8.03, 8.09] | 100 / 0 / 0 | 100.0 | 8.06 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |

#### E2: MANDATORY-ALTERNATIVE (240 cells)

| Cell | Label | Method | γ reading | γ | Attackers | Window | Other factors | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Ever / denom | End % | Node-round % | Pre-exist | Fresh | Stake lost % | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E2-7228dd1664 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-7123df53fc | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2a04358e52 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 1 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-946e00bfe6 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 1 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a11b1d34ac | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 1 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-501f7a9055 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 1 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-3617d59927 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-303c910c5e | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-dc534540f6 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 1 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-e846d670f1 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 1 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-de1756480a | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 1 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-1014b4b80c | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 1 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-655327bb96 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | active | [75, 85] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-d78f7c559e | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | active | [75, 85] | – | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5bae3886aa | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 1 | active | [75, 85] | – | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-eb4d2bf096 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 1 | active | [75, 85] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-92cde94055 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 1 | active | [75, 85] | – | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-342e43cc9e | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 1 | active | [75, 85] | – | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-c2d3e49009 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-c44250c57b | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-c62aaf0254 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 1 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-811c5ee67b | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 1 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-351424a730 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 1 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-02dafed2bb | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 1 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-68b49bc6d5 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-9981c3ff19 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-8b5a515f7b | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 1 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-71769cfcbb | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 1 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-64c419010f | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 1 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ee5f7c00a1 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 1 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-815c956023 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | active | [0, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-690d4e80e2 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | active | [0, 139] | – | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-c0331b7944 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 1 | active | [0, 139] | – | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-b418176b9c | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 1 | active | [0, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-9a7cb45bff | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 1 | active | [0, 139] | – | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-aededae9db | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 1 | active | [0, 139] | – | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-1e22dfd784 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-f7a8aa535b | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-07a1fbb869 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 1 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-5deb767616 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 1 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-f24383b42a | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 1 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-08b072a7fc | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 1 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-707be8c6c1 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-9205e22ba0 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-42e27aeb0d | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 1 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-299d99a952 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 1 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-052c8c8196 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 1 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-6827d92b61 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 1 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-38b726ba87 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a90bc37239 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-9a8a454dc0 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 2 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-0054e43cf1 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 2 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5b0a4c39c5 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 2 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-716ef76f00 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 2 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-1e022cd994 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ef07452528 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-cfb5caa106 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 2 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-0a7ea34c22 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 2 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-f2f83ae336 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 2 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-330a01a12a | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 2 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-37dac944ed | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | active | [75, 85] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-6b8f556942 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | active | [75, 85] | – | 12.03 ± 0.10 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-7aacdfeecf | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 2 | active | [75, 85] | – | 8.00 ± 0.05 | [7.99, 8.01] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-7d505bac76 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 2 | active | [75, 85] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-94e1646da2 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 2 | active | [75, 85] | – | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-98e8d23e3f | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 2 | active | [75, 85] | – | 8.01 ± 0.06 | [8.00, 8.02] | 100 / 0 / 0 | 100.0 | 8.01 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-389994ee38 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-87b2606d90 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-17cf4d3b0d | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 2 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-8670331fa1 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 2 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-e64c686751 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 2 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-dc1ccefb14 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 2 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-430e0928ff | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ba536f0eaf | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a5316fe282 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 2 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-e0f2181d80 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 2 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-9b8ef8eba5 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 2 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ee58d8f49e | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 2 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-781febdfe3 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | active | [0, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-bfa92ee777 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | active | [0, 139] | – | 11.93 ± 0.15 | [11.90, 11.96] | 100 / 0 / 0 | 100.0 | 11.93 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-b48b02b5c5 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 2 | active | [0, 139] | – | 6.18 ± 0.28 | [6.13, 6.24] | 100 / 0 / 0 | 100.0 | 6.18 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-d4a6a31b4b | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 2 | active | [0, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-45fa598971 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 2 | active | [0, 139] | – | 12.00 ± 0.00 | [12.00, 12.00] | 100 / 0 / 0 | 100.0 | 12.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-6dad52cba9 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 2 | active | [0, 139] | – | 7.30 ± 0.34 | [7.24, 7.37] | 100 / 0 / 0 | 100.0 | 7.30 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-9987b1902d | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-5b5559a255 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-aeebeebccc | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 2 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-a639a74d41 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 2 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-a5baab6cb5 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 2 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-5f2cb694c9 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 2 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-b2a8de8be6 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-fdca585828 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-075cbb80d5 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 2 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-3b5865614a | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 2 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-15529edee9 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 2 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-5c4d5fd8b4 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 2 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-dc04d904e3 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a43b92a2ec | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-9cb397e230 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 3 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-e4ec2d8ecd | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 3 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-8f10ede47a | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 3 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a406a279da | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 3 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-b65e407965 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-da45929760 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-49a2428a76 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 3 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-a8c4a38900 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 3 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-584e3d0878 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 3 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-51d7a1bce5 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 3 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-653b77d9a0 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | active | [75, 85] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-3d45d64fd1 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | active | [75, 85] | – | 12.02 ± 0.10 | [12.00, 12.04] | 100 / 0 / 0 | 100.0 | 12.02 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-37f2469564 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 3 | active | [75, 85] | – | 7.87 ± 0.23 | [7.83, 7.91] | 100 / 0 / 0 | 100.0 | 7.87 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-3788273504 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 3 | active | [75, 85] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-bfb25ff439 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 3 | active | [75, 85] | – | 12.03 ± 0.10 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a2bc4f66ef | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 3 | active | [75, 85] | – | 8.00 ± 0.03 | [8.00, 8.01] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-a2f17b53f2 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-01ad42c535 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-852c040bf6 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 3 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-d4ac1c354a | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 3 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-e675d9bf89 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 3 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-f6451384b8 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 3 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-e63f3fe965 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-efa0ad5b55 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-e2b6dc7071 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 3 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-94e9997db3 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 3 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-53bb986467 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 3 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-7011e78cb3 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 3 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-275417259c | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | active | [0, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-81a002fbc1 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | active | [0, 139] | – | 11.46 ± 0.30 | [11.40, 11.52] | 100 / 0 / 0 | 100.0 | 11.46 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-dc6241816b | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 3 | active | [0, 139] | – | 4.33 ± 0.39 | [4.25, 4.41] | 100 / 0 / 0 | 100.0 | 4.33 | 0/0 | 0.35 ± 1.40 | [0.07, 0.63] | 6/1700 | 0.35 | 0.008 | 0 | 6 | 0.31 | 0/0 |
| E2-78e1bb5fdd | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 3 | active | [0, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-49d1f8fe01 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 3 | active | [0, 139] | – | 12.00 ± 0.03 | [11.99, 12.00] | 100 / 0 / 0 | 100.0 | 12.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-63d4db42bf | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 3 | active | [0, 139] | – | 6.82 ± 0.27 | [6.77, 6.88] | 100 / 0 / 0 | 100.0 | 6.82 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-3ad2c5a3c7 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-a07d761680 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-97c14a8ad1 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 3 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.35 ± 1.40 | [0.07, 0.63] | 6/1700 | 0.35 | 0.008 | 0 | 6 | 0.31 | 0/0 |
| E2-6afaf5de13 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 3 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-d2f94fff8c | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 3 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-73ea923bda | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 3 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-0b3ac187e6 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-8376051718 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-447499f937 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 3 | none | [0, 139] | – | – | – | – | – | – | – | 0.45 ± 1.44 | [0.16, 0.74] | 9/2000 | 0.45 | 0.009 | 0 | 9 | 0.39 | 0/0 |
| E2-960cc70283 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 3 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-5348fa3140 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 3 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-805015625a | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 3 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-8c4cd6d9a1 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b7a8babe4b | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ce0848fbcf | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 4 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-5b8cd0130a | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 4 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-3dddac5ac4 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 4 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b6b9dc9680 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 4 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-8ec4adf82a | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-13c43a0e70 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-7f21ba6720 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 4 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-a6b1fc246d | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 4 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-bbdf7d519d | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 4 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-41aaebe475 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 4 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-70b9f17bdd | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | active | [75, 85] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-f349b37312 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | active | [75, 85] | – | 12.02 ± 0.10 | [12.00, 12.04] | 100 / 0 / 0 | 100.0 | 12.02 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-1bede7835d | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 4 | active | [75, 85] | – | 7.59 ± 0.34 | [7.52, 7.66] | 100 / 0 / 0 | 100.0 | 7.59 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-7c2ec4fd6d | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 4 | active | [75, 85] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a3b7f3ddbb | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 4 | active | [75, 85] | – | 12.03 ± 0.10 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5a4c0ffdba | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 4 | active | [75, 85] | – | 8.00 ± 0.05 | [7.99, 8.01] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-637d735245 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-43e97451c4 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-34be754cd6 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 4 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-0114ad2b3e | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 4 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-21c95a59c9 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 4 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-f2926964cf | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 4 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-8163e1b7f3 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-c24c9fb1c5 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-356903a1a8 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 4 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-d420770b3b | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 4 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a55c173abb | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 4 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-9391f856c5 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 4 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-b029b98232 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | active | [0, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-73d81c7515 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | active | [0, 139] | – | 11.27 ± 1.39 | [10.99, 11.55] | 96 / 4 / 0 | 96.3 | 12.32 | 0/0 | 97.00 ± 17.14 | [93.60, 100.40] | 1649/1700 | 80.00 | 10.327 | 0 | 1649 | 96.00 | 0/0 |
| E2-24fbb257a8 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 4 | active | [0, 139] | – | 2.43 ± 0.48 | [2.33, 2.52] | 100 / 0 / 0 | 100.0 | 2.43 | 0/0 | 91.24 ± 4.77 | [90.29, 92.18] | 1551/1700 | 91.24 | 11.197 | 0 | 1551 | 90.72 | 0/0 |
| E2-6e62e1ddec | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 4 | active | [0, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-fc6b9b7146 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 4 | active | [0, 139] | – | 11.93 ± 0.15 | [11.90, 11.96] | 100 / 0 / 0 | 100.0 | 11.93 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-f8cee9c0d0 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 4 | active | [0, 139] | – | 6.18 ± 0.28 | [6.13, 6.24] | 100 / 0 / 0 | 100.0 | 6.18 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-3be43ce18e | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-c8d43d6d0c | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-2427bb902f | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 4 | dormant | [0, 139] | – | – | – | – | – | – | – | 91.24 ± 4.77 | [90.29, 92.18] | 1551/1700 | 91.24 | 11.197 | 0 | 1551 | 90.72 | 0/0 |
| E2-5eea0b360c | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 4 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-88d147ec5e | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 4 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-1489b56283 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 4 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-558c5810e4 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-39c43c0332 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-f5f7ea57a3 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 4 | none | [0, 139] | – | – | – | – | – | – | – | 91.50 ± 5.39 | [90.43, 92.57] | 1830/2000 | 91.50 | 11.256 | 0 | 1830 | 90.99 | 0/0 |
| E2-bf2facc47a | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 4 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-b6e1fd8de6 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 4 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-2538051f16 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 4 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-787123d424 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b6f14cce07 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ff3ea2ec54 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 5 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-868c0ed6a2 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 5 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-83fb352bea | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 5 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5d2f41ed1c | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 5 | dormant | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-45283719d7 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-4984073915 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-1d4b20927b | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 5 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-beef52b927 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 5 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-affa654cd4 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 5 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2b07aa5892 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 5 | none | [100, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-26e43e18f5 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | active | [75, 85] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-0e02d21a06 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | active | [75, 85] | – | 12.02 ± 0.10 | [12.00, 12.04] | 100 / 0 / 0 | 100.0 | 12.02 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2b25a66225 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 5 | active | [75, 85] | – | 7.31 ± 0.34 | [7.25, 7.38] | 100 / 0 / 0 | 100.0 | 7.31 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-c7caa49242 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 5 | active | [75, 85] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-023c7963de | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 5 | active | [75, 85] | – | 12.03 ± 0.10 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-7cd38b4974 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 5 | active | [75, 85] | – | 7.99 ± 0.06 | [7.98, 8.00] | 100 / 0 / 0 | 100.0 | 7.99 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-96b87720c6 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-08c1542148 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-95cd909e7b | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 5 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-80106168f0 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 5 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-677ce64f80 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 5 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ef432b81b3 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 5 | dormant | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-b2be5db396 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-4abf28a0e1 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2cdd5fdd57 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 5 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-ca58b956a7 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 5 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-149dc9cfb2 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 5 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-e0cad42aae | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 5 | none | [75, 85] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-eda406831f | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | active | [0, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 7.00 ± 25.64 | [1.91, 12.09] | 119/1700 | 1.00 | 0.057 | 0 | 119 | 6.50 | 0/0 |
| E2-2107608c72 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | active | [0, 139] | – | 10.18 ± 0.59 | [10.00, 10.36] | 44 / 56 / 0 | 51.0 | 24.77 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 20.409 | 0 | 1700 | 100.00 | 0/0 |
| E2-c0df62f165 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 5 | active | [0, 139] | – | 1.16 ± 0.29 | [1.10, 1.23] | 78 / 0 / 22 | 100.0 | 1.20 | 157/157 | 94.12 ± 0.00 | [94.12, 94.12] | 1600/1700 | 94.12 | 27.718 | 0 | 1600 | 94.12 | 0/0 |
| E2-8a7a856741 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 5 | active | [0, 139] | – | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-76f6dd4512 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 5 | active | [0, 139] | – | 11.84 ± 0.21 | [11.79, 11.88] | 100 / 0 / 0 | 100.0 | 11.84 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-5fc30d8be2 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 5 | active | [0, 139] | – | 5.83 ± 0.32 | [5.76, 5.89] | 100 / 0 / 0 | 100.0 | 5.83 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-0ae285bc14 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-3240db5f4b | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-d85a200169 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 5 | dormant | [0, 139] | – | – | – | – | – | – | – | 94.12 ± 0.00 | [94.12, 94.12] | 1600/1700 | 94.12 | 27.718 | 0 | 1600 | 94.12 | 0/0 |
| E2-4fb89bd78b | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 5 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-c8073661a9 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 5 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-b6b09be553 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 5 | dormant | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-bf98bbef0c | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-ea3887e1bc | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-785527ae11 | MANDATORY-ALTERNATIVE;TEXTUAL-ANCHOR | Static | std | 5 | none | [0, 139] | – | – | – | – | – | – | – | 95.00 ± 0.00 | [95.00, 95.00] | 1900/2000 | 95.00 | 27.912 | 0 | 1900 | 95.00 | 0/0 |
| E2-4660087ec7 | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA raw β | var | 5 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-0a79f3636e | MANDATORY-ALTERNATIVE;CROSS-READING | AEWMA normalized β | var | 5 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |
| E2-18de36d6a2 | MANDATORY-ALTERNATIVE;CROSS-READING | Static | var | 5 | none | [0, 139] | – | – | – | – | – | – | – | 0.00 ± 0.00 | [0.00, 0.00] | 0/2000 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/0 |

#### E2: SENSITIVITY (100 cells)

| Cell | Label | Method | γ reading | γ | Attackers | Window | Other factors | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Ever / denom | End % | Node-round % | Pre-exist | Fresh | Stake lost % | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E2-d0a838502a | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | active | [100, 139] | random IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-02d71f8309 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | active | [100, 139] | lowest IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-7f18d576ab | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 1 | active | [100, 139] | self-excl. | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-9217429cd8 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | active | [100, 139] | random IDs | 12.03 ± 0.11 | [12.01, 12.06] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b1b1f11abb | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | active | [100, 139] | lowest IDs | 12.03 ± 0.10 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a0ee2510d3 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | active | [100, 139] | self-excl. | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2f90838012 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 1 | active | [100, 139] | prefix σ | 12.50 ± 0.49 | [12.40, 12.59] | 100 / 0 / 0 | 100.0 | 12.50 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5e47bd544e | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 1 | active | [100, 139] | random IDs | 8.01 ± 0.06 | [8.00, 8.03] | 81 / 19 / 0 | 81.0 | 14.09 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.663 | 0 | 323 | 19.00 | 100/100 |
| E2-f82b5cc50c | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 1 | active | [100, 139] | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.462 | 0 | 1700 | 100.00 | 100/100 |
| E2-c6c2540b6e | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 1 | active | [100, 139] | self-excl. | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-c289c9899b | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 1 | active | [100, 139] | random IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5ee4cdfa70 | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 1 | active | [100, 139] | lowest IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ab8d056670 | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 1 | active | [100, 139] | self-excl. | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-24d7e0cb0c | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 1 | active | [100, 139] | random IDs | 12.03 ± 0.11 | [12.01, 12.06] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-1e20bc08d6 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 1 | active | [100, 139] | lowest IDs | 12.03 ± 0.10 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-33c625423c | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 1 | active | [100, 139] | self-excl. | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a6081d453a | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 1 | active | [100, 139] | prefix σ | 12.50 ± 0.49 | [12.40, 12.59] | 100 / 0 / 0 | 100.0 | 12.50 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-d5420cf1cb | SENSITIVITY;CROSS-READING | Static | var | 1 | active | [100, 139] | random IDs | 8.01 ± 0.06 | [8.00, 8.03] | 81 / 19 / 0 | 81.0 | 14.09 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.663 | 0 | 323 | 19.00 | 100/100 |
| E2-56e4d62328 | SENSITIVITY;CROSS-READING | Static | var | 1 | active | [100, 139] | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.462 | 0 | 1700 | 100.00 | 100/100 |
| E2-434491a7fc | SENSITIVITY;CROSS-READING | Static | var | 1 | active | [100, 139] | self-excl. | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-e534c1cadb | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | active | [100, 139] | random IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-29f544d068 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | active | [100, 139] | lowest IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-7c8ccf70f3 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 2 | active | [100, 139] | self-excl. | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5e4edf32c0 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | active | [100, 139] | random IDs | 12.09 ± 0.20 | [12.05, 12.13] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-3bd94b0250 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | active | [100, 139] | lowest IDs | 12.08 ± 0.17 | [12.04, 12.11] | 100 / 0 / 0 | 100.0 | 12.08 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ace7cf373b | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | active | [100, 139] | self-excl. | 12.09 ± 0.18 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b4787b6f72 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 2 | active | [100, 139] | prefix σ | 12.53 ± 0.50 | [12.43, 12.63] | 100 / 0 / 0 | 100.0 | 12.53 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-15337a8a02 | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 2 | active | [100, 139] | random IDs | 8.01 ± 0.06 | [8.00, 8.03] | 81 / 19 / 0 | 81.0 | 14.09 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.654 | 0 | 323 | 19.00 | 100/100 |
| E2-f4d3916800 | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 2 | active | [100, 139] | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.424 | 0 | 1700 | 100.00 | 100/100 |
| E2-648fabc648 | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 2 | active | [100, 139] | self-excl. | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 2.18 ± 2.85 | [1.61, 2.74] | 37/1700 | 2.18 | 0.059 | 0 | 37 | 1.35 | 100/100 |
| E2-cf53983037 | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 2 | active | [100, 139] | random IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-851610a43c | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 2 | active | [100, 139] | lowest IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-94bffd2f1d | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 2 | active | [100, 139] | self-excl. | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-4556cbd5d8 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 2 | active | [100, 139] | random IDs | 12.06 ± 0.15 | [12.03, 12.09] | 100 / 0 / 0 | 100.0 | 12.06 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-efabc5bc20 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 2 | active | [100, 139] | lowest IDs | 12.03 ± 0.11 | [12.01, 12.06] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-de925bd217 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 2 | active | [100, 139] | self-excl. | 12.04 ± 0.12 | [12.02, 12.07] | 100 / 0 / 0 | 100.0 | 12.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-3eae979e6f | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 2 | active | [100, 139] | prefix σ | 12.51 ± 0.49 | [12.41, 12.60] | 100 / 0 / 0 | 100.0 | 12.51 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-afa77ea776 | SENSITIVITY;CROSS-READING | Static | var | 2 | active | [100, 139] | random IDs | 8.02 ± 0.07 | [8.00, 8.03] | 81 / 19 / 0 | 81.0 | 14.09 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.660 | 0 | 323 | 19.00 | 100/100 |
| E2-449952900f | SENSITIVITY;CROSS-READING | Static | var | 2 | active | [100, 139] | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.443 | 0 | 1700 | 100.00 | 100/100 |
| E2-668fcfe9fe | SENSITIVITY;CROSS-READING | Static | var | 2 | active | [100, 139] | self-excl. | 8.05 ± 0.15 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-b5ed86d2ed | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | active | [100, 139] | random IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b7936944ce | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | active | [100, 139] | lowest IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-0da2dc97c5 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 3 | active | [100, 139] | self-excl. | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-033038aab4 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | active | [100, 139] | random IDs | 12.25 ± 0.28 | [12.20, 12.31] | 100 / 0 / 0 | 100.0 | 12.25 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-9e89b59e7e | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | active | [100, 139] | lowest IDs | 12.27 ± 0.31 | [12.21, 12.33] | 100 / 0 / 0 | 100.0 | 12.27 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a9e2b48714 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | active | [100, 139] | self-excl. | 12.27 ± 0.27 | [12.21, 12.32] | 100 / 0 / 0 | 100.0 | 12.27 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5c583fc3c3 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 3 | active | [100, 139] | prefix σ | 12.60 ± 0.50 | [12.50, 12.70] | 100 / 0 / 0 | 100.0 | 12.60 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-33f386edcb | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 3 | active | [100, 139] | random IDs | 8.05 ± 0.13 | [8.02, 8.08] | 81 / 19 / 0 | 81.0 | 14.12 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.643 | 0 | 323 | 19.00 | 100/100 |
| E2-f049031521 | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 3 | active | [100, 139] | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.360 | 0 | 1700 | 100.00 | 100/100 |
| E2-55e008756b | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 3 | active | [100, 139] | self-excl. | 8.07 ± 0.19 | [8.04, 8.11] | 100 / 0 / 0 | 100.0 | 8.07 | 0/0 | 5.88 ± 0.00 | [5.88, 5.88] | 100/1700 | 5.88 | 0.501 | 0 | 100 | 5.58 | 100/100 |
| E2-4293307b33 | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 3 | active | [100, 139] | random IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-75a08baba7 | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 3 | active | [100, 139] | lowest IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b266ae14a3 | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 3 | active | [100, 139] | self-excl. | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-236fe60c45 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 3 | active | [100, 139] | random IDs | 12.07 ± 0.16 | [12.04, 12.11] | 100 / 0 / 0 | 100.0 | 12.07 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-9056b49845 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 3 | active | [100, 139] | lowest IDs | 12.06 ± 0.15 | [12.03, 12.09] | 100 / 0 / 0 | 100.0 | 12.06 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-0bee846544 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 3 | active | [100, 139] | self-excl. | 12.07 ± 0.16 | [12.04, 12.10] | 100 / 0 / 0 | 100.0 | 12.07 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-6867abd744 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 3 | active | [100, 139] | prefix σ | 12.52 ± 0.50 | [12.43, 12.62] | 100 / 0 / 0 | 100.0 | 12.52 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-cc9316c303 | SENSITIVITY;CROSS-READING | Static | var | 3 | active | [100, 139] | random IDs | 8.01 ± 0.06 | [8.00, 8.03] | 81 / 19 / 0 | 81.0 | 14.09 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.659 | 0 | 323 | 19.00 | 100/100 |
| E2-e10ff273fe | SENSITIVITY;CROSS-READING | Static | var | 3 | active | [100, 139] | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.441 | 0 | 1700 | 100.00 | 100/100 |
| E2-9dc7fea192 | SENSITIVITY;CROSS-READING | Static | var | 3 | active | [100, 139] | self-excl. | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.12 ± 0.83 | [-0.05, 0.28] | 2/1700 | 0.12 | 0.003 | 0 | 2 | 0.07 | 100/100 |
| E2-99b20f83fe | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | active | [100, 139] | random IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-063a6c2d7e | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | active | [100, 139] | lowest IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2b986d690a | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 4 | active | [100, 139] | self-excl. | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-470e90e9ec | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | active | [100, 139] | random IDs | 12.61 ± 0.31 | [12.55, 12.67] | 100 / 0 / 0 | 100.0 | 12.61 | 0/0 | 1.00 ± 10.00 | [-0.98, 2.98] | 17/1700 | 1.00 | 0.025 | 0 | 17 | 0.86 | 0/100 |
| E2-056099ef9d | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | active | [100, 139] | lowest IDs | 12.60 ± 0.31 | [12.54, 12.66] | 100 / 0 / 0 | 100.0 | 12.60 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a9e69bf7ea | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | active | [100, 139] | self-excl. | 12.56 ± 0.31 | [12.50, 12.62] | 100 / 0 / 0 | 100.0 | 12.56 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-3284adbaf1 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 4 | active | [100, 139] | prefix σ | 12.68 ± 0.49 | [12.58, 12.78] | 100 / 0 / 0 | 100.0 | 12.68 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-56447f1848 | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 4 | active | [100, 139] | random IDs | 8.07 ± 0.17 | [8.03, 8.10] | 81 / 19 / 0 | 81.0 | 14.13 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.626 | 0 | 323 | 19.00 | 100/100 |
| E2-21ed42f65d | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 4 | active | [100, 139] | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.278 | 0 | 1700 | 100.00 | 100/100 |
| E2-001376737d | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 4 | active | [100, 139] | self-excl. | 8.09 ± 0.23 | [8.05, 8.14] | 100 / 0 / 0 | 100.0 | 8.09 | 0/0 | 5.88 ± 0.00 | [5.88, 5.88] | 100/1700 | 5.88 | 0.894 | 0 | 100 | 5.86 | 100/100 |
| E2-aeecc2663c | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 4 | active | [100, 139] | random IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-23ec60556c | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 4 | active | [100, 139] | lowest IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2b8209e0e3 | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 4 | active | [100, 139] | self-excl. | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-c9c5572b9e | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 4 | active | [100, 139] | random IDs | 12.09 ± 0.20 | [12.05, 12.13] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-8f7f85e10f | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 4 | active | [100, 139] | lowest IDs | 12.08 ± 0.17 | [12.04, 12.11] | 100 / 0 / 0 | 100.0 | 12.08 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-67ffe9ad40 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 4 | active | [100, 139] | self-excl. | 12.09 ± 0.18 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-124988ea77 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 4 | active | [100, 139] | prefix σ | 12.53 ± 0.50 | [12.43, 12.63] | 100 / 0 / 0 | 100.0 | 12.53 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-fa01f3f1cf | SENSITIVITY;CROSS-READING | Static | var | 4 | active | [100, 139] | random IDs | 8.01 ± 0.06 | [8.00, 8.03] | 81 / 19 / 0 | 81.0 | 14.09 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.654 | 0 | 323 | 19.00 | 100/100 |
| E2-4192dd62c7 | SENSITIVITY;CROSS-READING | Static | var | 4 | active | [100, 139] | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.424 | 0 | 1700 | 100.00 | 100/100 |
| E2-26fd45bd35 | SENSITIVITY;CROSS-READING | Static | var | 4 | active | [100, 139] | self-excl. | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 2.18 ± 2.85 | [1.61, 2.74] | 37/1700 | 2.18 | 0.059 | 0 | 37 | 1.35 | 100/100 |
| E2-faa47fd978 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | active | [100, 139] | random IDs | 1.01 ± 0.07 | [0.99, 1.02] | 100 / 0 / 0 | 100.0 | 1.01 | 0/0 | 40.00 ± 49.24 | [30.23, 49.77] | 680/1700 | 2.00 | 1.625 | 0 | 680 | 38.05 | 0/100 |
| E2-2ffa2013c5 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | active | [100, 139] | lowest IDs | 1.01 ± 0.10 | [0.99, 1.03] | 100 / 0 / 0 | 100.0 | 1.01 | 0/0 | 65.00 ± 47.94 | [55.49, 74.51] | 1105/1700 | 5.00 | 3.050 | 0 | 1105 | 62.27 | 0/100 |
| E2-0a3493efc2 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA raw β | std | 5 | active | [100, 139] | self-excl. | 1.02 ± 0.12 | [1.00, 1.04] | 100 / 0 / 0 | 100.0 | 1.02 | 0/0 | 6.00 ± 23.87 | [1.26, 10.74] | 102/1700 | 1.00 | 0.175 | 0 | 102 | 5.59 | 0/100 |
| E2-5f5f79d9cd | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | active | [100, 139] | random IDs | 12.86 ± 0.21 | [12.82, 12.90] | 100 / 0 / 0 | 100.0 | 12.86 | 0/0 | 88.00 ± 32.66 | [81.52, 94.48] | 1496/1700 | 83.00 | 13.650 | 0 | 1496 | 87.08 | 0/100 |
| E2-9fb89b1fc5 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | active | [100, 139] | lowest IDs | 12.87 ± 0.20 | [12.83, 12.91] | 100 / 0 / 0 | 100.0 | 12.87 | 0/0 | 96.00 ± 19.69 | [92.09, 99.91] | 1632/1700 | 94.00 | 16.475 | 0 | 1632 | 95.15 | 0/100 |
| E2-6770744da8 | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | active | [100, 139] | self-excl. | 12.79 ± 0.25 | [12.74, 12.84] | 100 / 0 / 0 | 100.0 | 12.79 | 0/0 | 74.00 ± 44.08 | [65.25, 82.75] | 1258/1700 | 71.00 | 9.150 | 0 | 1258 | 73.15 | 0/100 |
| E2-a57fcf2eee | SENSITIVITY;TEXTUAL-ANCHOR | AEWMA normalized β | std | 5 | active | [100, 139] | prefix σ | 12.80 ± 0.46 | [12.71, 12.89] | 100 / 0 / 0 | 100.0 | 12.80 | 0/0 | 73.00 ± 44.62 | [64.15, 81.85] | 1241/1700 | 71.00 | 8.850 | 0 | 1241 | 72.12 | 0/100 |
| E2-1e8144e2ff | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 5 | active | [100, 139] | random IDs | 8.10 ± 0.25 | [8.05, 8.16] | 81 / 19 / 0 | 81.0 | 14.16 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.607 | 0 | 323 | 19.00 | 100/100 |
| E2-26539e6936 | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 5 | active | [100, 139] | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.203 | 0 | 1700 | 100.00 | 100/100 |
| E2-69950ba532 | SENSITIVITY;TEXTUAL-ANCHOR | Static | std | 5 | active | [100, 139] | self-excl. | 8.12 ± 0.28 | [8.06, 8.18] | 100 / 0 / 0 | 100.0 | 8.12 | 0/0 | 5.88 ± 0.00 | [5.88, 5.88] | 100/1700 | 5.88 | 1.240 | 0 | 100 | 5.88 | 100/100 |
| E2-7de4dbd01b | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 5 | active | [100, 139] | random IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-32220aaf0f | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 5 | active | [100, 139] | lowest IDs | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-14291184ec | SENSITIVITY;CROSS-READING | AEWMA raw β | var | 5 | active | [100, 139] | self-excl. | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-755d3d02da | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 5 | active | [100, 139] | random IDs | 12.12 ± 0.22 | [12.07, 12.16] | 100 / 0 / 0 | 100.0 | 12.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-60854d0ee2 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 5 | active | [100, 139] | lowest IDs | 12.11 ± 0.20 | [12.07, 12.15] | 100 / 0 / 0 | 100.0 | 12.11 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-34052d34dc | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 5 | active | [100, 139] | self-excl. | 12.12 ± 0.21 | [12.07, 12.16] | 100 / 0 / 0 | 100.0 | 12.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-c1bf95c520 | SENSITIVITY;CROSS-READING | AEWMA normalized β | var | 5 | active | [100, 139] | prefix σ | 12.55 ± 0.50 | [12.45, 12.65] | 100 / 0 / 0 | 100.0 | 12.55 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-e6c2163d13 | SENSITIVITY;CROSS-READING | Static | var | 5 | active | [100, 139] | random IDs | 8.02 ± 0.07 | [8.00, 8.03] | 81 / 19 / 0 | 81.0 | 14.09 | 0/0 | 19.00 ± 39.43 | [11.18, 26.82] | 323/1700 | 19.00 | 15.653 | 0 | 323 | 19.00 | 100/100 |
| E2-b2fa34e2a7 | SENSITIVITY;CROSS-READING | Static | var | 5 | active | [100, 139] | lowest IDs | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 82.415 | 0 | 1700 | 100.00 | 100/100 |
| E2-67cb8c8788 | SENSITIVITY;CROSS-READING | Static | var | 5 | active | [100, 139] | self-excl. | 8.06 ± 0.16 | [8.03, 8.09] | 100 / 0 / 0 | 100.0 | 8.06 | 0/0 | 4.47 ± 2.52 | [3.97, 4.97] | 76/1700 | 4.47 | 0.150 | 0 | 76 | 3.06 | 100/100 |

#### E2: DIAGNOSTIC (120 cells)

| Cell | Label | Method | γ reading | γ | Attackers | Window | Other factors | TtD ± SD | 95% CI | C/P/N | Cov % | KM | Pre-flag any/last | FPR ever % ± SD | 95% CI | Ever / denom | End % | Node-round % | Pre-exist | Fresh | Stake lost % | Degenerate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E2-5d7122d45d | DIAGNOSTIC | AEWMA raw β | std | 1 | active | [100, 139] | θ 2μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-14831a8cdc | DIAGNOSTIC | AEWMA raw β | std | 1 | active | [100, 139] | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-dd3cd94ffc | DIAGNOSTIC | AEWMA raw β | std | 1 | active | [100, 139] | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-22883f51fe | DIAGNOSTIC | AEWMA normalized β | std | 1 | active | [100, 139] | θ 2μ | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b0431f3a75 | DIAGNOSTIC | AEWMA normalized β | std | 1 | active | [100, 139] | θ 5μ | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-4334cdfd56 | DIAGNOSTIC | AEWMA normalized β | std | 1 | active | [100, 139] | θ 10μ | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-f2497237c4 | DIAGNOSTIC | Static | std | 1 | active | [100, 139] | θ 2μ | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-9e7f45420b | DIAGNOSTIC | Static | std | 1 | active | [100, 139] | θ 5μ | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-42994cb57e | DIAGNOSTIC | Static | std | 1 | active | [100, 139] | θ 10μ | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-b07dfb9c18 | DIAGNOSTIC | Static | std | 1 | active | [100, 139] | θ k_scaled | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E2-141fd8405f | DIAGNOSTIC | Static | std | 1 | active | [100, 139] | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-e328d676e2 | DIAGNOSTIC | Static time-averaged | std | 1 | active | [100, 139] | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-cf2d62124a | DIAGNOSTIC | AEWMA raw β | var | 1 | active | [100, 139] | θ 2μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b6afc5270b | DIAGNOSTIC | AEWMA raw β | var | 1 | active | [100, 139] | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-0c4c0c3284 | DIAGNOSTIC | AEWMA raw β | var | 1 | active | [100, 139] | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5f1e22af55 | DIAGNOSTIC | AEWMA normalized β | var | 1 | active | [100, 139] | θ 2μ | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a4ac9c21b4 | DIAGNOSTIC | AEWMA normalized β | var | 1 | active | [100, 139] | θ 5μ | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b1bbe36725 | DIAGNOSTIC | AEWMA normalized β | var | 1 | active | [100, 139] | θ 10μ | 12.03 ± 0.11 | [12.01, 12.05] | 100 / 0 / 0 | 100.0 | 12.03 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-86c6e3b3a5 | DIAGNOSTIC | Static | var | 1 | active | [100, 139] | θ 2μ | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-dd1208ee77 | DIAGNOSTIC | Static | var | 1 | active | [100, 139] | θ 5μ | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-63ecfe2dd2 | DIAGNOSTIC | Static | var | 1 | active | [100, 139] | θ 10μ | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-726cebd35b | DIAGNOSTIC | Static | var | 1 | active | [100, 139] | θ k_scaled | 8.04 ± 0.13 | [8.01, 8.06] | 100 / 0 / 0 | 100.0 | 8.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E2-97db495f38 | DIAGNOSTIC | Static | var | 1 | active | [100, 139] | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5e09131708 | DIAGNOSTIC | Static time-averaged | var | 1 | active | [100, 139] | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-8d563f6af8 | DIAGNOSTIC | AEWMA raw β | std | 2 | active | [100, 139] | θ 2μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ca6c1a8c9a | DIAGNOSTIC | AEWMA raw β | std | 2 | active | [100, 139] | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2dc3acea03 | DIAGNOSTIC | AEWMA raw β | std | 2 | active | [100, 139] | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-feedf85308 | DIAGNOSTIC | AEWMA normalized β | std | 2 | active | [100, 139] | θ 2μ | 12.13 ± 0.22 | [12.09, 12.17] | 100 / 0 / 0 | 100.0 | 12.13 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-dd1ce7a43e | DIAGNOSTIC | AEWMA normalized β | std | 2 | active | [100, 139] | θ 5μ | 12.09 ± 0.18 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-0daf7c7be0 | DIAGNOSTIC | AEWMA normalized β | std | 2 | active | [100, 139] | θ 10μ | 12.09 ± 0.18 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-20d991f66a | DIAGNOSTIC | Static | std | 2 | active | [100, 139] | θ 2μ | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-0199a3a3cb | DIAGNOSTIC | Static | std | 2 | active | [100, 139] | θ 5μ | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-f43f806a96 | DIAGNOSTIC | Static | std | 2 | active | [100, 139] | θ 10μ | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-661219c3be | DIAGNOSTIC | Static | std | 2 | active | [100, 139] | θ k_scaled | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E2-db56312a55 | DIAGNOSTIC | Static | std | 2 | active | [100, 139] | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a6973a168e | DIAGNOSTIC | Static time-averaged | std | 2 | active | [100, 139] | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-d5606bb032 | DIAGNOSTIC | AEWMA raw β | var | 2 | active | [100, 139] | θ 2μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-7a797e7b95 | DIAGNOSTIC | AEWMA raw β | var | 2 | active | [100, 139] | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2373409716 | DIAGNOSTIC | AEWMA raw β | var | 2 | active | [100, 139] | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-dda272ea0b | DIAGNOSTIC | AEWMA normalized β | var | 2 | active | [100, 139] | θ 2μ | 12.04 ± 0.12 | [12.02, 12.07] | 100 / 0 / 0 | 100.0 | 12.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-1ca3660553 | DIAGNOSTIC | AEWMA normalized β | var | 2 | active | [100, 139] | θ 5μ | 12.04 ± 0.12 | [12.02, 12.07] | 100 / 0 / 0 | 100.0 | 12.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-95ebd0e124 | DIAGNOSTIC | AEWMA normalized β | var | 2 | active | [100, 139] | θ 10μ | 12.04 ± 0.12 | [12.02, 12.07] | 100 / 0 / 0 | 100.0 | 12.04 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-182504ddad | DIAGNOSTIC | Static | var | 2 | active | [100, 139] | θ 2μ | 8.05 ± 0.15 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-04c187d85d | DIAGNOSTIC | Static | var | 2 | active | [100, 139] | θ 5μ | 8.05 ± 0.15 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-f4dccc5e52 | DIAGNOSTIC | Static | var | 2 | active | [100, 139] | θ 10μ | 8.05 ± 0.15 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-b3bd3c8c28 | DIAGNOSTIC | Static | var | 2 | active | [100, 139] | θ k_scaled | 8.05 ± 0.15 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E2-af0e749b99 | DIAGNOSTIC | Static | var | 2 | active | [100, 139] | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-59491bdf4f | DIAGNOSTIC | Static time-averaged | var | 2 | active | [100, 139] | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-10bc26b14c | DIAGNOSTIC | AEWMA raw β | std | 3 | active | [100, 139] | θ 2μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-0c806d4380 | DIAGNOSTIC | AEWMA raw β | std | 3 | active | [100, 139] | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a50ff90be4 | DIAGNOSTIC | AEWMA raw β | std | 3 | active | [100, 139] | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-811bfa0d5a | DIAGNOSTIC | AEWMA normalized β | std | 3 | active | [100, 139] | θ 2μ | 12.43 ± 0.33 | [12.37, 12.50] | 100 / 0 / 0 | 100.0 | 12.43 | 0/0 | 40.00 ± 49.24 | [30.23, 49.77] | 680/1700 | 30.00 | 2.550 | 0 | 680 | 37.44 | 0/100 |
| E2-04a9a93107 | DIAGNOSTIC | AEWMA normalized β | std | 3 | active | [100, 139] | θ 5μ | 12.26 ± 0.27 | [12.21, 12.31] | 100 / 0 / 0 | 100.0 | 12.26 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-bc7a73a16b | DIAGNOSTIC | AEWMA normalized β | std | 3 | active | [100, 139] | θ 10μ | 12.26 ± 0.27 | [12.21, 12.31] | 100 / 0 / 0 | 100.0 | 12.26 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-dd6b08d3b0 | DIAGNOSTIC | Static | std | 3 | active | [100, 139] | θ 2μ | 8.07 ± 0.19 | [8.04, 8.11] | 100 / 0 / 0 | 100.0 | 8.07 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-b945f66c74 | DIAGNOSTIC | Static | std | 3 | active | [100, 139] | θ 5μ | 8.07 ± 0.19 | [8.04, 8.11] | 100 / 0 / 0 | 100.0 | 8.07 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-4279edb5b7 | DIAGNOSTIC | Static | std | 3 | active | [100, 139] | θ 10μ | 8.07 ± 0.19 | [8.04, 8.11] | 100 / 0 / 0 | 100.0 | 8.07 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-343b4ddb4c | DIAGNOSTIC | Static | std | 3 | active | [100, 139] | θ k_scaled | 8.07 ± 0.19 | [8.04, 8.11] | 100 / 0 / 0 | 100.0 | 8.07 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E2-84bc4829d7 | DIAGNOSTIC | Static | std | 3 | active | [100, 139] | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a5791242a7 | DIAGNOSTIC | Static time-averaged | std | 3 | active | [100, 139] | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2a250c3449 | DIAGNOSTIC | AEWMA raw β | var | 3 | active | [100, 139] | θ 2μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-6ce5204de8 | DIAGNOSTIC | AEWMA raw β | var | 3 | active | [100, 139] | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-353289f0bd | DIAGNOSTIC | AEWMA raw β | var | 3 | active | [100, 139] | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-1bd99ce22a | DIAGNOSTIC | AEWMA normalized β | var | 3 | active | [100, 139] | θ 2μ | 12.09 ± 0.17 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-0b00f8bf0c | DIAGNOSTIC | AEWMA normalized β | var | 3 | active | [100, 139] | θ 5μ | 12.07 ± 0.16 | [12.04, 12.10] | 100 / 0 / 0 | 100.0 | 12.07 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-2f6485342c | DIAGNOSTIC | AEWMA normalized β | var | 3 | active | [100, 139] | θ 10μ | 12.07 ± 0.16 | [12.04, 12.10] | 100 / 0 / 0 | 100.0 | 12.07 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-33f0d21e6e | DIAGNOSTIC | Static | var | 3 | active | [100, 139] | θ 2μ | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-51af5cbbdb | DIAGNOSTIC | Static | var | 3 | active | [100, 139] | θ 5μ | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-4601fc78ef | DIAGNOSTIC | Static | var | 3 | active | [100, 139] | θ 10μ | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-81af2ec8cb | DIAGNOSTIC | Static | var | 3 | active | [100, 139] | θ k_scaled | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E2-aae966693f | DIAGNOSTIC | Static | var | 3 | active | [100, 139] | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-ad2548a69e | DIAGNOSTIC | Static time-averaged | var | 3 | active | [100, 139] | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a381b4e210 | DIAGNOSTIC | AEWMA raw β | std | 4 | active | [100, 139] | θ 2μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 81.00 ± 39.43 | [73.18, 88.82] | 1377/1700 | 8.00 | 6.175 | 0 | 1377 | 79.46 | 0/100 |
| E2-641312682e | DIAGNOSTIC | AEWMA raw β | std | 4 | active | [100, 139] | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-bbfd4aeae0 | DIAGNOSTIC | AEWMA raw β | std | 4 | active | [100, 139] | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-28615b3e5b | DIAGNOSTIC | AEWMA normalized β | std | 4 | active | [100, 139] | θ 2μ | 12.63 ± 0.34 | [12.57, 12.70] | 100 / 0 / 0 | 100.0 | 12.63 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 39.725 | 0 | 1700 | 100.00 | 0/100 |
| E2-5ebc6283fa | DIAGNOSTIC | AEWMA normalized β | std | 4 | active | [100, 139] | θ 5μ | 12.56 ± 0.30 | [12.50, 12.62] | 100 / 0 / 0 | 100.0 | 12.56 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-957cdf650e | DIAGNOSTIC | AEWMA normalized β | std | 4 | active | [100, 139] | θ 10μ | 12.56 ± 0.30 | [12.50, 12.62] | 100 / 0 / 0 | 100.0 | 12.56 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-93269839f4 | DIAGNOSTIC | Static | std | 4 | active | [100, 139] | θ 2μ | 8.09 ± 0.23 | [8.05, 8.14] | 100 / 0 / 0 | 100.0 | 8.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-969aa3a36c | DIAGNOSTIC | Static | std | 4 | active | [100, 139] | θ 5μ | 8.09 ± 0.23 | [8.05, 8.14] | 100 / 0 / 0 | 100.0 | 8.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-9752dc37e9 | DIAGNOSTIC | Static | std | 4 | active | [100, 139] | θ 10μ | 8.09 ± 0.23 | [8.05, 8.14] | 100 / 0 / 0 | 100.0 | 8.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-538a6be51f | DIAGNOSTIC | Static | std | 4 | active | [100, 139] | θ k_scaled | 8.09 ± 0.23 | [8.05, 8.14] | 100 / 0 / 0 | 100.0 | 8.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E2-028fd44f2e | DIAGNOSTIC | Static | std | 4 | active | [100, 139] | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-1884049034 | DIAGNOSTIC | Static time-averaged | std | 4 | active | [100, 139] | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-32414d6e5e | DIAGNOSTIC | AEWMA raw β | var | 4 | active | [100, 139] | θ 2μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-eaecc8ff29 | DIAGNOSTIC | AEWMA raw β | var | 4 | active | [100, 139] | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-3b59e923d8 | DIAGNOSTIC | AEWMA raw β | var | 4 | active | [100, 139] | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-c088bbbd64 | DIAGNOSTIC | AEWMA normalized β | var | 4 | active | [100, 139] | θ 2μ | 12.13 ± 0.22 | [12.09, 12.17] | 100 / 0 / 0 | 100.0 | 12.13 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-a32a076834 | DIAGNOSTIC | AEWMA normalized β | var | 4 | active | [100, 139] | θ 5μ | 12.09 ± 0.18 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-3bef343f8f | DIAGNOSTIC | AEWMA normalized β | var | 4 | active | [100, 139] | θ 10μ | 12.09 ± 0.18 | [12.05, 12.12] | 100 / 0 / 0 | 100.0 | 12.09 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-37916e49eb | DIAGNOSTIC | Static | var | 4 | active | [100, 139] | θ 2μ | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-a7ca771fc2 | DIAGNOSTIC | Static | var | 4 | active | [100, 139] | θ 5μ | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-a94c105b5e | DIAGNOSTIC | Static | var | 4 | active | [100, 139] | θ 10μ | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-ba2dcdfbf8 | DIAGNOSTIC | Static | var | 4 | active | [100, 139] | θ k_scaled | 8.05 ± 0.16 | [8.02, 8.08] | 100 / 0 / 0 | 100.0 | 8.05 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E2-9df17d640d | DIAGNOSTIC | Static | var | 4 | active | [100, 139] | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-b2f4df6fa8 | DIAGNOSTIC | Static time-averaged | var | 4 | active | [100, 139] | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-3c04001999 | DIAGNOSTIC | AEWMA raw β | std | 5 | active | [100, 139] | θ 2μ | 1.02 ± 0.14 | [0.99, 1.05] | 100 / 0 / 0 | 100.0 | 1.02 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 60.00 | 47.225 | 0 | 1700 | 100.00 | 0/100 |
| E2-9d7746ca2f | DIAGNOSTIC | AEWMA raw β | std | 5 | active | [100, 139] | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-8216530931 | DIAGNOSTIC | AEWMA raw β | std | 5 | active | [100, 139] | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-d0ee03aec8 | DIAGNOSTIC | AEWMA normalized β | std | 5 | active | [100, 139] | θ 2μ | 12.70 ± 0.33 | [12.63, 12.77] | 99 / 1 / 0 | 99.0 | 12.97 | 0/0 | 100.00 ± 0.00 | [100.00, 100.00] | 1700/1700 | 100.00 | 56.656 | 0 | 1700 | 100.00 | 0/100 |
| E2-1e05dad4ef | DIAGNOSTIC | AEWMA normalized β | std | 5 | active | [100, 139] | θ 5μ | 12.81 ± 0.23 | [12.76, 12.85] | 100 / 0 / 0 | 100.0 | 12.81 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-915c07a1e9 | DIAGNOSTIC | AEWMA normalized β | std | 5 | active | [100, 139] | θ 10μ | 12.81 ± 0.23 | [12.76, 12.85] | 100 / 0 / 0 | 100.0 | 12.81 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-5b059766f1 | DIAGNOSTIC | Static | std | 5 | active | [100, 139] | θ 2μ | 8.12 ± 0.28 | [8.06, 8.18] | 100 / 0 / 0 | 100.0 | 8.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-beb512f8a5 | DIAGNOSTIC | Static | std | 5 | active | [100, 139] | θ 5μ | 8.12 ± 0.28 | [8.06, 8.18] | 100 / 0 / 0 | 100.0 | 8.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-d540e79968 | DIAGNOSTIC | Static | std | 5 | active | [100, 139] | θ 10μ | 8.12 ± 0.28 | [8.06, 8.18] | 100 / 0 / 0 | 100.0 | 8.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-645cfa0c03 | DIAGNOSTIC | Static | std | 5 | active | [100, 139] | θ k_scaled | 8.12 ± 0.28 | [8.06, 8.18] | 100 / 0 / 0 | 100.0 | 8.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E2-e6eb96b830 | DIAGNOSTIC | Static | std | 5 | active | [100, 139] | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-4f1429833a | DIAGNOSTIC | Static time-averaged | std | 5 | active | [100, 139] | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-adea6f4cd5 | DIAGNOSTIC | AEWMA raw β | var | 5 | active | [100, 139] | θ 2μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-4cf9d61ba4 | DIAGNOSTIC | AEWMA raw β | var | 5 | active | [100, 139] | θ 5μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-cd11ab2c6f | DIAGNOSTIC | AEWMA raw β | var | 5 | active | [100, 139] | θ 10μ | 1.00 ± 0.00 | [1.00, 1.00] | 100 / 0 / 0 | 100.0 | 1.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-6beef1aed5 | DIAGNOSTIC | AEWMA normalized β | var | 5 | active | [100, 139] | θ 2μ | 12.21 ± 0.27 | [12.16, 12.27] | 100 / 0 / 0 | 100.0 | 12.21 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-6a62839f4c | DIAGNOSTIC | AEWMA normalized β | var | 5 | active | [100, 139] | θ 5μ | 12.12 ± 0.21 | [12.07, 12.16] | 100 / 0 / 0 | 100.0 | 12.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-3bbec1d379 | DIAGNOSTIC | AEWMA normalized β | var | 5 | active | [100, 139] | θ 10μ | 12.12 ± 0.21 | [12.07, 12.16] | 100 / 0 / 0 | 100.0 | 12.12 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-87120c913d | DIAGNOSTIC | Static | var | 5 | active | [100, 139] | θ 2μ | 8.06 ± 0.16 | [8.03, 8.09] | 100 / 0 / 0 | 100.0 | 8.06 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-318dbcd5d0 | DIAGNOSTIC | Static | var | 5 | active | [100, 139] | θ 5μ | 8.06 ± 0.16 | [8.03, 8.09] | 100 / 0 / 0 | 100.0 | 8.06 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-1615022ef4 | DIAGNOSTIC | Static | var | 5 | active | [100, 139] | θ 10μ | 8.06 ± 0.16 | [8.03, 8.09] | 100 / 0 / 0 | 100.0 | 8.06 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 100/100 |
| E2-7bd03381f8 | DIAGNOSTIC | Static | var | 5 | active | [100, 139] | θ k_scaled | 8.06 ± 0.16 | [8.03, 8.09] | 100 / 0 / 0 | 100.0 | 8.06 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 82/100 |
| E2-10683ff271 | DIAGNOSTIC | Static | var | 5 | active | [100, 139] | θ horizon_scaled | 8.00 ± 0.00 | [8.00, 8.00] | 100 / 0 / 0 | 100.0 | 8.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
| E2-6a36987dac | DIAGNOSTIC | Static time-averaged | var | 5 | active | [100, 139] | – | – | – | 0 / 100 / 0 | 0.0 | 40.00 | 0/0 | 0.00 ± 0.00 | [0.00, 0.00] | 0/1700 | 0.00 | 0.000 | 0 | 0 | 0.00 | 0/100 |
