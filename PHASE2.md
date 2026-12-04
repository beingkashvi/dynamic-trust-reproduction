# Phase 2 brief for Claude Code: Monte Carlo reproduction of the paper's experiments

## Before you start

1. Read `narrative.md` in full, including the Phase 1 rows of the decision log (P1-1 … P1-9 and the three "1→2" rows). Read `PHASE1_REPORT.md`, especially Section 5 (Surprises).
2. Follow the code style rules in narrative.md Section 10 strictly.
3. Reuse the Phase 1 `dtd/` package. Do not reimplement the engine inside the experiment scripts.
4. If you need to change any D- or P1- decision, stop and ask me first. New gaps you fill go into the decision log with IDs P2-1, P2-2, …
5. Do not look at or copy the authors' repository.

## Goal of Phase 2

Run the paper's six experiments (E1–E6 in narrative.md Section 8) with fixed seeds, save every run's metrics to CSV, make the figures, and write a report that puts our numbers next to the paper's, with an honest verdict for each claim.

Out of scope: ablations (changing θ, K, σ mode, FPR definitions, static raw mode, heterogeneous noise, removing slashed nodes). Those belong to Phase 3. Phase 2 runs only the default configuration from narrative.md, except for the parameters each experiment sweeps.

## Step 0: protect Phase 1 and check speed

1. Add `tests/test_regression.py`. It reruns the Phase 1 seed-42 whitewashing setup and asserts the values from PHASE1_REPORT.md Section 2: static TtD per attacker [7, 7, 6], AEWMA TtD [1, 1, 1], attacker 17's AEWMA trust at round 100 ≈ 0.0037 (to 4 decimals), and K ≈ 0.2089. This test must keep passing after any change in this phase.
2. Time one run of each method at N = 20 and at N = 100 (T = 140, attack on). Print the times.
3. If a single N = 100 run takes more than 5 seconds, speed up only the hot spots (the pairwise edge update and the MIS degree counting) using numpy array operations. Keep the original loop versions as reference functions, and add tests showing that the fast and reference versions give identical matrices and identical MIS results on random inputs. Explain any speed-up in the report. Readability still matters, so keep each fast function short and plain.

## Seeds and calibration

- Calibrate once: seed 1000 at the default N = 20, T = 140. Reuse K, θ, λ and σ_calm for every experiment (decision-log row "1→2", calibration).
- Run r uses seed r, for r = 0 … R−1. Both methods use the same seeds (common random numbers).
- Print K and θ at the start of every experiment script, and store them in each CSV row.

## Experiments

For every experiment, write one raw CSV with one row per (configuration, method, seed). Columns: experiment, method, every swept parameter, seed, K, theta, then the metrics listed. Then write a summary CSV with, for each (configuration, method): number of runs, mean, standard deviation, and a 95% interval (mean ± 1.96 × std / √runs) for each metric.

Scripts must be resumable: if a raw CSV already holds a row for a (configuration, method, seed), skip it. Print progress every 10% of the runs.

### E1: Whitewashing attack (Fig. 3, Table 4)
- Defaults (N = 20, |A| = 3, T = 140, T_switch = 100), attack on, R = 100, both methods.
- Per run: mean TtD over the attackers (D9), max TtD, honest FPR during the attack (D12a over rounds 100–139), MIS size at round 99 and the mean over rounds 100–139, whether the MIS in rounds 100–139 ever contained an attacker (MIS purity: count of rounds with an attacker inside C_t), mean consensus error over rounds 100–139, attacker 17's trust at rounds 99, 100, 101, 105, 110.
- Figure `fig3_whitewashing.png`: attacker 17's mean trust over rounds 80–139 across runs, with a band of ±1 std, for both methods, plus τ and T_switch lines.

### E2: FPR vs volatility (Fig. 4, Table 4)
- γ ∈ {1, 2, 3, 4, 5}, applied to rounds 100–139 (from T_switch to T−1), no attack (P1-4: every node is honest), R = 100, both methods.
- Per run: FPR D12a (rounds 100–139) and D12b (round 139), mean honest trust at round 139, mean and minimum MIS size over rounds 100–139, mean α over rounds 100–139, mean consensus error over rounds 100–139.
- Figure `fig4_fpr_vs_volatility.png`: grouped bars of D12a FPR by γ for both methods, with 95% interval error bars. Make a second panel or a second figure for D12b.
- Required diagnostic: also plot the mean MIS size by γ for both methods (`fig4b_mis_size.png`). The Phase 1 seed-42 run suggests AEWMA's FPR at 5× is driven by the consensus set breaking apart (honest weights rise above the fixed θ). The report must say whether this holds across all 100 runs.

### E3: Flash crash (Fig. 5)
- 50× volatility in rounds 75–85, no attackers (n_attackers = 0), T = 120, R = 30, both methods.
- Per run: mean honest trust over rounds 65–74 (pre-crash), minimum during rounds 75–85, value at round 119, recovery rounds for that run (Section 7 metric), honest FPR D12a over rounds 75–85 and over rounds 86–119 separately, mean MIS size over rounds 75–85 and 86–119, mean consensus error over 65–74, 75–85 and 86–119.
- Recovery is also computed once on the run-averaged curve (decision-log row "1→2", recovery). Report both: the averaged-curve value, and the per-run mean over the runs that recover plus the count that never recover.
- Figure `fig5_flash_crash.png`: mean honest trust over all rounds for both methods, with a ±1 std band, the crash window shaded, and the τ line.
- Note from PHASE1_REPORT Surprise 1: under the static method, the consensus set collapses to a single node after the crash. Check whether this happens in all 30 runs and report it, together with consensus error.

### E4: β sensitivity (Fig. 6)
- β ∈ {0.1, 0.2, …, 2.0} (20 values; build them as k / 10 for k = 1 … 20, so there's no floating-point drift) × γ ∈ {1, 2, 3, 4, 5}, AEWMA only, no attack, γ applied to rounds 100–139, R = 50. That is 5,000 runs, the same count as the paper.
- Per run: FPR D12a and D12b, mean α over rounds 100–139, mean MIS size over rounds 100–139.
- Also run a detection sweep, because the paper claims high β slows detection: β over the same 20 values, γ = 1, attack on, R = 50, AEWMA only. Per run: mean TtD.
- Figures `fig6_beta_heatmap_fpr_ever.png` and `fig6_beta_heatmap_fpr_end.png` (β on the y-axis, γ on the x-axis, values printed in each cell), plus `fig6b_beta_vs_ttd.png` (mean TtD against β with 95% interval bars).
- Static reference row: for each γ, the static method's FPR from E2 (no extra runs needed). Show it in the report table, not in the heatmap.

### E5: Scalability
- N ∈ {10, 20, 50, 100}, with attackers fixed at {10: 2, 20: 3, 50: 8, 100: 15} (15% rounded; the paper's 15% of 50 is not a whole number, so log this as a P2 decision). R = 50, both methods.
- Two runs per seed: (a) attack on, default volatility, giving mean TtD, honest FPR during the attack, and MIS purity; (b) no attack, γ = 5 on rounds 100–139, giving FPR D12a and D12b and mean MIS size.
- Report the time per run for each N.
- Figure `fig_e5_scalability.png`: two panels, TtD against N and FPR at 5× against N, both methods.

### E6: Coordinated attack
- |A| ∈ {3, 5, 7}, N = 20, attack on, R = 100 (the paper doesn't give R; log this as a P2 decision), both methods.
- Per run: mean TtD, max TtD, σ_t and α_t at round 100, mean MIS size over rounds 100–139, MIS purity, honest FPR during the attack, mean consensus error over rounds 100–139.
- Figure `fig_e6_coordinated.png`: TtD against |A| for both methods with 95% interval bars.

## Comparison with the paper

Make `results/phase2/summary/paper_vs_ours.csv` and the same table in the report, with one row per claim:

| claim | paper (preprint) | paper (published, if different) | ours (mean, 95% interval) | verdict |

Rows to include, at minimum:
- TtD static, TtD AEWMA, % improvement (E1)
- FPR at 1× and at 5× for both methods, using D12a and D12b as separate rows (E2)
- pre-crash trust, AEWMA recovery rounds, static's final level (E3)
- β = 1.0 as the "safe zone", and high β slowing detection (E4)
- TtD across N, and FPR at 5× across N for both methods (E5)
- TtD at |A| = 3, 5, 7, and static at |A| = 7 (E6)

The published numbers are TtD 8.5 ± 0.6 vs 1.7 ± 0.5 and FPR 6.9% vs < 0.1%. All other targets are in narrative.md Section 8.

Verdict rules (apply mechanically, don't soften):
- **matches**: the paper's value lies inside our 95% interval
- **same direction**: not inside the interval, but the method the paper says is better is also better in ours (for that metric, by more than both intervals' half-widths)
- **no clear difference**: the two methods' intervals overlap
- **contradicts**: the other method is clearly better in ours
- **not comparable**: the paper's metric definition is too unclear to compare (say why)

## Folder layout

```
experiments/
  common.py
  e1_whitewashing.py
  e2_fpr_volatility.py
  e3_flash_crash.py
  e4_beta_sensitivity.py
  e5_scalability.py
  e6_coordinated.py
  summarize.py
  make_figures.py
  run_all.py
results/phase2/
  raw/        one CSV per experiment
  summary/    one summary CSV per experiment + paper_vs_ours.csv
  figures/
PHASE2_REPORT.md
```

`run_all.py` runs E1–E6, then `summarize.py`, then `make_figures.py`, and prints the total time. If the full run would take over 45 minutes, report that before running everything, and propose to me which R to lower. Never change R silently.

## Writing PHASE2_REPORT.md

1. What was run: the configurations, R, seeds, K and θ, and the total runtime.
2. The paper_vs_ours table with verdicts.
3. One section per experiment, with its figure, its summary table and 3–5 plain sentences on what happened and why. Point to the mechanism in the numbers (α, σ_t, MIS size, consensus error), not just the outcome.
4. A section titled "What these results depend on", which lists, for each verdict that differs from the paper, which D- or P-decisions could be driving it (e.g. D4 fixed θ, D6 raw σ, D12 FPR definition). These are the questions Phase 3 will test. Do not claim the paper is wrong in this phase; say what we observed and under which decisions.
5. Surprises, and open questions for Phase 3.

## Rules

- Do not tune any parameter to match the paper. Do not add per-method parameters.
- Do not change a test so that it passes. If a result looks like a bug, investigate, and explain in the report what you checked.
- Keep `pytest` passing, including the regression test.

## Definition of done

- [ ] `pytest` passes, including `test_regression.py` and any fast-vs-reference tests
- [ ] All six raw CSVs and summary CSVs exist, with the exact run counts listed above (or the counts I approved)
- [ ] All figures exist in `results/phase2/figures/`
- [ ] `paper_vs_ours.csv` exists, and every row has a verdict under the rules above
- [ ] `PHASE2_REPORT.md` follows the five-part structure above
- [ ] Code follows narrative.md Section 10
- [ ] narrative.md updated: Phase 2 status set to "done" with a one-line note; P2 decisions added to the decision log; Section 6 gets a short note saying which prototype-preview numbers Phase 2 confirmed or changed
