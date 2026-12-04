# Phase 2 report: Monte Carlo reproduction of E1–E6

Date: 2026-10-29. Status: done. All six experiments ran with the exact run counts in PHASE2.md, and `pytest` passes (40 tests, including the Phase 1 regression test).

All numbers below are **mean [95% interval]** over runs, where the interval is mean ± 1.96 · std / √runs. All settings are the default configuration of narrative.md unless the experiment sweeps them. No parameter was tuned, and nothing is set per method.

---

## 1. What was run

| | |
|---|---|
| Calibration | Once, seed 1000, N = 20, T = 140 → **K = 0.2089, θ = 0.0660**, λ = 1/K, σ_calm = 0.0188. Reused by every experiment and stored in every CSV row. |
| Seeds | Run r uses seed r (r = 0 … R−1). Both methods use the same seeds, so they see identical reports (common random numbers). |
| E1 whitewashing | defaults, attack on, R = 100, both methods → 200 runs |
| E2 FPR vs volatility | γ ∈ {1…5} on rounds 100–139, no attack, R = 100, both methods → 1,000 runs |
| E3 flash crash | 50× on rounds 75–85, n_attackers = 0, T = 120, R = 30, both methods → 60 runs |
| E4 β sensitivity | AEWMA only. FPR sweep: β ∈ {0.1 … 2.0} × γ ∈ {1…5}, R = 50 → 5,000 runs. Detection sweep: same 20 values of β, γ = 1, attack on, R = 50 → 1,000 runs |
| E5 scalability | N ∈ {10, 20, 50, 100} with {2, 3, 8, 15} attackers, R = 50, both methods. Two runs per seed (attack; and 5× with no attack) → 400 rows, 800 simulations |
| E6 coordinated | \|A\| ∈ {3, 5, 7}, N = 20, R = 100, both methods → 600 runs |

**Speed check (Step 0).** One run at N = 20 takes 0.08 s, and at N = 100 it takes 4.65 s. That's under the 5 s threshold, so no speed-up was made and the engine is unchanged. During E5, with other experiments running at the same time, N = 100 runs averaged 4.2–5.4 s. See Surprise 7.

**Runtime.** E1 14.8 s, E2 79.4 s, E3 3.3 s, E4 463.4 s, E5 1,148.5 s, E6 49.6 s. That's **29.3 minutes of compute** in total, well inside the 45-minute budget. E2, E4, E5 and E6 ran as four parallel processes, so wall-clock time was about 20 minutes. Afterwards, `run_all.py` resumed, skipped all 8,260 existing rows, and rebuilt the summaries and figures in 1.7 s.

**How to rerun:** `.venv/bin/python experiments/run_all.py`. It can resume, so delete `results/phase2/raw/` to start from scratch.

**Outputs:** `results/phase2/raw/*.csv` has one row per (configuration, method, seed). E1 and E3 also have `*_curves.csv` with every run's per-round trust. `results/phase2/summary/*_summary.csv` has one row per (configuration, method, metric) with runs, n, mean, std and the 95% interval. Also in `summary/` are `e3_flash_crash_averaged_curve.csv` and `paper_vs_ours.csv`. The figures are in `results/phase2/figures/`.

---

## 2. Paper vs ours

The verdicts are computed in code (`experiments/summarize.py`, tested in `tests/test_verdicts.py`) using the PHASE2.md rules:
- **matches**: the paper's value is inside our 95% interval.
- **same direction**: the method the paper says is better is clearly better in ours (the intervals don't overlap).
- **no clear difference**: the two intervals overlap.
- **contradicts**: the other method is clearly better.

The rules don't cover every kind of claim, so I added these, logged as P2-6:
- A paper range (for example 3–5) "matches" if our interval overlaps it.
- "< 0.1" matches if our lower bound is below 0.1.
- A claim about a level where no method is said to be better gets either "matches" or "differs (level claim)".
- Trend claims (β, N, |A|) compare the two end settings with the same interval rules.

| Claim | Paper (preprint) | Paper (published) | Ours | Compared with | Verdict (preprint / published) |
|---|---|---|---|---|---|
| E1 TtD, static | 9.0 | 8.5 ± 0.6 | 6.62 [6.56, 6.67] | AEWMA 1.00 | same direction / same direction |
| E1 TtD, AEWMA | 1.7 | 1.7 ± 0.5 | 1.00 [1.00, 1.00] | static 6.62 | same direction / same direction |
| E1 TtD improvement (%) | 81 | 80 | 84.9 [84.7, 85.0] | – | same direction / same direction |
| E2 FPR 1×, AEWMA, D12a | 0 | – | 0.0 [0.0, 0.0] | static 0.0 | **matches** |
| E2 FPR 1×, static, D12a | 0 | – | 0.0 [0.0, 0.0] | AEWMA 0.0 | **matches** |
| E2 FPR 1×, AEWMA, D12b | 0 | – | 0.0 [0.0, 0.0] | static 0.0 | **matches** |
| E2 FPR 1×, static, D12b | 0 | – | 0.0 [0.0, 0.0] | AEWMA 0.0 | **matches** |
| E2 FPR 5×, AEWMA, D12a (%) | 0.4 | < 0.1 | 85.2 [83.5, 86.8] | static 0.0 | **contradicts** / contradicts |
| E2 FPR 5×, static, D12a (%) | 7.1 | 6.9 | 0.0 [0.0, 0.0] | AEWMA 85.2 | **contradicts** / contradicts |
| E2 FPR 5×, AEWMA, D12b (%) | 0.4 | < 0.1 | 4.4 [3.4, 5.4] | static 0.0 | **contradicts** / contradicts |
| E2 FPR 5×, static, D12b (%) | 7.1 | 6.9 | 0.0 [0.0, 0.0] | AEWMA 4.4 | **contradicts** / contradicts |
| E3 pre-crash honest trust, AEWMA | 0.92 | – | 0.901 [0.899, 0.902] | – | differs (level claim) |
| E3 pre-crash honest trust, static | 0.92 | – | 0.898 [0.898, 0.899] | – | differs (level claim) |
| E3 AEWMA recovery rounds | 3–5 | – | 5.2 [4.7, 5.7] per run; **4** on the averaged curve | static: 0 of 30 runs recover | **matches** |
| E3 static honest trust at round 119 | 0.78 | – | 0.568 [0.558, 0.579] | AEWMA 0.898 | same direction |
| E4 β = 1.0 "safe zone": AEWMA FPR 5×, D12a (%) | 0.4 | < 0.1 | 85.9 [83.6, 88.2] | static 0.0 | **contradicts** / contradicts |
| E4 higher β lowers FPR 5× (β 2.0 vs 0.1) | lower at high β | – | 77.5 [74.5, 80.5] | β 0.1: 91.7 | same direction |
| E4 higher β slows detection (β 2.0 vs 0.1) | slower at high β | – | TtD 1.00 [1.00, 1.00] | β 0.1: 1.00 | **no clear difference** |
| E5 TtD AEWMA, N = 10 / 20 / 50 / 100 | 1.7–2.1 | – | 1.00 at every N | static 6.53–6.67 | same direction (all four) |
| E5 FPR 5×, AEWMA, N = 10 (D12a, %) | not given (erratum) | – | 92.6 [90.3, 94.9] | static 0.0 | – |
| E5 FPR 5×, static, N = 10 (D12a, %) | not given (erratum) | – | 0.0 [0.0, 0.0] | AEWMA 92.6 | – |
| E5 FPR 5×, AEWMA, N = 20 (D12a, %) | 0.4 | – | 85.9 [83.6, 88.2] | static 0.0 | **contradicts** |
| E5 FPR 5×, static, N = 20 (D12a, %) | 7.1 | – | 0.0 [0.0, 0.0] | AEWMA 85.9 | **contradicts** |
| E5 FPR 5×, AEWMA, N = 100 (D12a, %) | 0.8 | – | 72.6 [71.2, 73.9] | static 0.0 | **contradicts** |
| E5 FPR 5×, static, N = 100 (D12a, %) | 11.3 | – | 0.0 [0.0, 0.0] | AEWMA 72.6 | **contradicts** |
| E5 AEWMA FPR 5× rises with N (100 vs 20) | 0.4 → 0.8 | – | 72.6 [71.2, 73.9] | N = 20: 85.9 | **contradicts** (it falls) |

**Erratum (Phase 6, decision P6-9).** This table first assigned the paper's E5 start values (0.4% AEWMA, 7.1% static) to N = 10, under decision P2-7 ("the paper does not say which N"). That was wrong: the paper says "from 0.4% (N = 20) to 0.8% (N = 100)" and "7.1% at N = 20, increasing to 11.3% at N = 100" (pp. 17–18). The rows above now use N = 20, and N = 10 has no paper value. The simulation results did not change, and neither did any verdict: both N = 20 rows and the trend still contradict the paper. `results/phase2/summary/paper_vs_ours.csv` was regenerated from the unchanged raw files.
| E6 TtD AEWMA, \|A\| = 3 / 5 / 7 | 1.7 / 2.3 / 3.1 | – | 1.00 / 1.00 / 1.00 | static 6.62 / 6.62 / 6.63 | same direction (all three) |
| E6 TtD static, \|A\| = 7 | 9.2 | – | 6.63 [6.59, 6.66] | AEWMA 1.00 | same direction |
| E6 AEWMA TtD rises with \|A\| (7 vs 3) | 1.7 → 3.1 | – | 1.00 | \|A\| = 3: 1.00 | **no clear difference** |

**In short:**
- **Detection speed (E1, E5, E6): holds, and is even stronger in ours.** AEWMA catches every attacker in the first attacked round (TtD = 1 in all 1,600 attack runs across E1, E4, E5 and E6). Static takes 6–7 rounds. The paper's specific values (1.7, 2.3, 3.1; 9.0) are not inside our intervals, and the trends the paper reports with |A| and β do not appear.
- **Calm-condition FPR (1×): matches.**
- **Volatility tolerance (E2, E4 "safe zone", E5 FPR): contradicted under our decisions, and under both FPR definitions.** At 5×, AEWMA flags many honest nodes and static flags none.
- **Flash-crash recovery (E3): matches** (3–5 rounds), and static stays low (0.57; the paper says 0.78).

---

## 3. Experiments

### E1 Whitewashing (Fig. 3)

![E1](results/phase2/figures/fig3_whitewashing.png)

| Metric (100 runs) | AEWMA | Static (mean) |
|---|---|---|
| Mean TtD | 1.00 [1.00, 1.00] | 6.62 [6.56, 6.67] |
| Max TtD per run | 1.00 | 6.95 [6.91, 6.99] |
| Honest FPR during attack (D12a, rounds 100–139) | 0.0% | 0.0% |
| MIS size at round 99 / mean over 100–139 | 19.6 / 16.99 | 20.0 / 17.08 |
| Rounds with an attacker inside C_t (of 40) | 0.0 | 1.0 (always round 100) |
| Consensus error, rounds 100–139 | 0.0048 | 0.0049 |
| Attacker 17's trust at rounds 99 / 100 / 101 / 105 / 110 | 0.902 / 0.004 / 0.000 / 0.000 / 0.000 | 0.898 / 0.792 / 0.679 / 0.401 / 0.219 |

What happened and why:
- **AEWMA.** When the attack starts, the three attackers push σ_t from 0.02 to 1.07, so α falls to 0.386. Even then, one attacked round lifts an attacker's weights to about 0.386 × 3 ≈ 1.16. That is far above the trust threshold w̄ > K · ln(1/τ) = 0.191, so trust drops to 0.004 at once.
- **Static.** In mean mode, static needs k rounds with (100 × 0.022 + 3k)/(100 + k) > 0.191, i.e. k ≈ 6–7. This is the reputation inertia the paper describes, and it scales with T_switch.
- **Consensus.** Static keeps the attackers inside C_t for exactly one round (round 100), because their time-averaged weight (≈ 0.052) is still below θ. The median absorbs this: consensus error is the same for both methods. No honest node is flagged under either method.

### E2 FPR vs volatility (Fig. 4)

![E2 FPR](results/phase2/figures/fig4_fpr_vs_volatility.png)
![E2 MIS](results/phase2/figures/fig4b_mis_size.png)

| γ | AEWMA FPR D12a | AEWMA FPR D12b | AEWMA mean / min MIS | AEWMA mean α | AEWMA consensus error | Static FPR (both) | Static MIS | Static consensus error |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.0 | 0.0 | 19.5 / 17.7 | 0.785 | 0.004 | 0.0 | 20 | 0.004 |
| 2 | 0.0 | 0.0 | 14.1 / 10.2 | 0.770 | 0.012 | 0.0 | 20 | 0.009 |
| 3 | 2.1 [1.5, 2.7] | 0.0 | 10.2 / 6.7 | 0.756 | 0.022 | 0.0 | 20 | 0.013 |
| 4 | 32.4 [30.5, 34.3] | 0.6 [0.2, 0.9] | 7.7 / 4.9 | 0.743 | 0.032 | 0.0 | 20 | 0.017 |
| 5 | 85.2 [83.5, 86.8] | 4.4 [3.4, 5.4] | 6.1 / 3.8 | 0.730 | 0.043 | 0.0 | 20 | 0.022 |

What happened and why:
- **Why AEWMA flags honest nodes.** With σ in raw units (D6), α hardly moves: it goes from 0.785 to 0.730 at 5×. So AEWMA weights follow the new disagreement level almost immediately. At 5× the honest pairwise weight is about 2 × 0.1/√π ≈ 0.113. That is close enough to the trust threshold of 0.191 that a node's noisy w̄ crosses it in about 4.4% of node-rounds. Over 40 rounds, 1 − (1 − 0.044)^40 = 83.5% of nodes cross at least once, almost exactly the D12a value of 85.2%. The two FPR definitions differ about 19-fold because D12a accumulates those independent dips.
- **Why static flags none.** Static's 100-round average absorbs the volatility: (100 × 0.022 + 40 × 0.113)/140 ≈ 0.048, below both θ and the trust threshold.
- **Does the MIS breakup cause the FPR (the required diagnostic)?** The breakup itself happens in **all 100 runs** at 5×: no run's smallest MIS is above 5 nodes (range 3–5), and the mean MIS per run is 5.6–6.6. But **in Phase 2 data it does not look like the main driver.**
  - Within γ = 5, a run's MIS size barely predicts its FPR (correlation −0.26).
  - In E4, raising β makes the MIS slightly *smaller* (6.5 → 5.7) while FPR *falls* (91.7% → 77.5%). If the breakup drove FPR, these would move together.
  - In E5, larger networks have larger consensus sets (3.8 → 20.5 nodes) and lower FPR.
  - The data are most consistent with the overall weight level relative to K driving the flags, with the breakup as a parallel symptom of the same weight level crossing the fixed θ. Phase 3's "MIS vs all-nodes" ablation is the direct test.
- **Consensus quality.** AEWMA's consensus error doubles relative to static at 5× (0.043 vs 0.022), because its median is taken over about 6 nodes instead of 20.

### E3 Flash crash (Fig. 5)

![E3](results/phase2/figures/fig5_flash_crash.png)

| Metric (30 runs) | AEWMA | Static (mean) |
|---|---|---|
| Pre-crash mean honest trust (65–74) | 0.901 [0.899, 0.902] | 0.898 [0.898, 0.899] |
| Minimum during crash (75–85) | 0.009 [0.007, 0.011] | 0.464 [0.452, 0.476] |
| Value at round 119 | 0.898 [0.893, 0.903] | 0.568 [0.558, 0.579] |
| Recovery, per run | 5.2 [4.7, 5.7]; 30 of 30 recover (range 4–10, 20 of 30 within 4–5) | 0 of 30 recover |
| Recovery, run-averaged curve | **4 rounds** | not recovered |
| Honest FPR D12a, crash (75–85) / after (86–119) | 100% / 70.8% | 17.7% / 15.5% |
| Mean MIS size, crash / after | 1.27 / 18.6 | 5.6 / **1.11** |
| Consensus error, before / crash / after | 0.005 / 0.76 / 0.005 | 0.004 / 0.53 / **0.015** |

What happened and why:
- **AEWMA collapses, then recovers fast.** During the crash, α ≈ 0.40 and the honest weights jump to ≈ 1.1. Every edge crosses θ, the MIS shrinks to about one node, and **every honest node is flagged (and slashed, P1-6)**. Once the crash ends, α returns to 0.78 and the excess weight shrinks by a factor of 0.22 per round. The averaged curve reads 0.34, 0.74, 0.86, 0.89 in rounds 86–89. The 70.8% post-crash FPR comes almost entirely from those first two rounds.
- **Static never recovers.** Its time-averaged weights stay above θ for every pair. The **consensus set collapses in all 30 runs**: the mean post-crash MIS per run is between 1.0 and 2.0. In 21 of the 30 runs it is a single node for all 34 post-crash rounds, and in 29 of the 30 at least one post-crash round has a single-node consensus set. So static's "consensus" after the crash is one node's report, and its consensus error is 3× AEWMA's (0.015 vs 0.005). Its trust climbs only slowly (0.46 → 0.57).
- **Pre-crash trust.** Both methods sit at 0.90 by construction, because D1 calibrates K for a calm trust of 0.9. That's why the paper's 0.92 shows up as "differs".

### E4 β sensitivity (Fig. 6)

![E4 D12a](results/phase2/figures/fig6_beta_heatmap_fpr_ever.png)
![E4 D12b](results/phase2/figures/fig6_beta_heatmap_fpr_end.png)
![E4 TtD](results/phase2/figures/fig6b_beta_vs_ttd.png)

| γ | AEWMA D12a, β = 0.1 | β = 1.0 | β = 2.0 | Static reference (E2, D12a / D12b) |
|---|---|---|---|---|
| 1 | 0.0 | 0.0 | 0.0 | 0.0 / 0.0 |
| 2 | 0.0 | 0.0 | 0.0 | 0.0 / 0.0 |
| 3 | 3.7 | 2.4 | 1.3 | 0.0 / 0.0 |
| 4 | 44.4 | 34.2 | 25.7 | 0.0 / 0.0 |
| 5 | 91.7 | 85.9 | 77.5 | 0.0 / 0.0 |

At 5×, D12b (flagged at round 139) falls from 5.6% to 3.4% across the β range. Mean α at 5× falls from 0.792 (β = 0.1) to 0.671 (β = 2.0). TtD is **1.00 at every β** (50 runs each).

What happened and why:
- **β has little effect.** Raw σ at 5× is only about 0.1, so even β = 2 changes α by just 0.12. Higher β lowers FPR steadily but modestly, as the paper's mechanism predicts. But no β in the range gives a low FPR, so there is no "safe zone" around β = 1.
- **β doesn't slow detection here.** The attack itself raises σ_t to 1.07, so β = 2 gives α = 0.8/(1 + 2.14) = 0.255. One attacked round still lifts the weight to about 0.255 × 3 ≈ 0.78 ≫ 0.191. TtD would stay 1 for any β below about 10.

### E5 Scalability

![E5](results/phase2/figures/fig_e5_scalability.png)

| N (attackers) | TtD AEWMA / static | FPR during attack | FPR 5× D12a AEWMA | FPR 5× D12b AEWMA | Mean MIS at 5× AEWMA / static | Static FPR 5× | Seconds per run |
|---|---|---|---|---|---|---|---|
| 10 (2) | 1.00 / 6.53 | 0 / 0 | 92.6 [90.3, 94.9] | 3.8 | 3.8 / 10.0 | 0.0 | 0.02 |
| 20 (3) | 1.00 / 6.67 | 0 / 0 | 85.9 [83.6, 88.2] | 4.6 | 6.1 / 20.0 | 0.0 | 0.08 |
| 50 (8) | 1.00 / 6.64 | 0 / 0 | 75.4 [73.4, 77.3] | 3.6 | 12.0 / 50.0 | 0.0 | 0.7 |
| 100 (15) | 1.00 / 6.64 | 0 / 0 | 72.6 [71.2, 73.9] | 3.8 | 20.5 / 99.99 | 0.0 | 4.2–5.4 |

What happened and why:
- **TtD doesn't depend on N for either method.** The detection condition only involves δ, α, K and (for static) T_switch.
- **AEWMA's FPR at 5× falls as N grows**, which is the opposite of the paper's trend. At 5× the AEWMA consensus set is still broken up, but its absolute size grows with N (3.8 → 20.5 nodes). An honest node's w̄ is then averaged over more nodes and dips below τ less often. D12b stays about 4% at every N.
- **Static's consensus set stays essentially complete**, and its FPR is 0 at every N.
- Run time grows roughly with N³ (0.02 s → about 5 s), dominated by the loop-based greedy MIS.

### E6 Coordinated attack

![E6](results/phase2/figures/fig_e6_coordinated.png)

| \|A\| | σ_100 | α_100 | TtD AEWMA | TtD static | Mean MIS (100–139) AEWMA / static | Rounds with attacker in C_t AEWMA / static | Honest FPR | Consensus error |
|---|---|---|---|---|---|---|---|---|
| 3 | 1.07 | 0.386 | 1.00 | 6.62 [6.56, 6.67] | 17.0 / 17.1 | 0 / 1 | 0 / 0 | 0.005 |
| 5 | 1.30 | 0.348 | 1.00 | 6.62 [6.57, 6.66] | 15.0 / 15.1 | 0 / 1 | 0 / 0 | 0.005 |
| 7 | 1.43 | 0.329 | 1.00 | 6.63 [6.59, 6.66] | 13.0 / 13.2 | 0 / 1 | 0 / 0 | 0.006 |

What happened and why:
- **More attackers do lower α** (0.386 → 0.329), as predicted in PHASE1_REPORT Surprise 4. But α stays far above the ≈ 0.064 needed for a one-round catch, so AEWMA's TtD stays at 1.
- **Static's TtD doesn't change with |A|.** From round 101 on, the attackers are outside C_t, so w̄ for an attacker averages only its edges to honest nodes. The number of colluders doesn't enter.
- **The consensus set never contains an attacker under AEWMA, and only round 100 under static.** Even at |A| = 7 (35% of nodes), each attacker conflicts with all 13 honest nodes, so the greedy MIS never picks one.

---

## 4. What these results depend on

These are the D-/P-decisions that could explain each verdict that differs from the paper. They are the questions for Phase 3. This phase does not claim the paper is wrong. It reports what we observed under these decisions.

| Verdict that differs | Decisions that could be driving it | Why |
|---|---|---|
| **FPR at 5× contradicts** (E2, E4 safe zone, E5) | **D7** (γ multiplies std, not variance) | If the paper's γ multiplies the *variance* (as its Eq. 5 says), "5×" means a std only √5 ≈ 2.24× larger. Our AEWMA FPR at γ = 2 and γ = 3 is 0% and 2.1%, which brackets the paper's 0.4%. This may be the single biggest factor. |
| | **D6** (raw σ) | α barely responds to volatility (0.785 → 0.730), so the adaptive part of AEWMA is almost inactive. Normalized σ would make α fall sharply at 5×. |
| | **D1** (shared K for a calm trust of 0.9) and **D4** (fixed θ = 3μ) | Both are set for calm conditions. At 5× the honest weight (0.113) is above θ and close to K · ln(1/τ) = 0.191. |
| | **D12** (FPR definition) | D12a vs D12b differ about 19-fold. The verdict is "contradicts" under both, but the size of the gap depends on the definition. |
| | **D2** (static in mean mode) | Static's 100-round average absorbs any 40-round event. In raw mode (Eq. 2 with the shared K), static flags every honest node even in calm conditions (PHASE1_REPORT Surprise 4). |
| | **D5** and **D3** (averaging over C_t, greedy MIS) | Averaging over a broken-up C_t of about 6 nodes makes w̄ noisier. Whether this or the weight level dominates is the open MIS vs all-nodes question. |
| **AEWMA TtD 1.0 vs 1.7–3.1; no trend with β or \|A\|** | **D1** (K = 0.209) and **D8** (δ = 3.0) | TtD = 1 whenever α · (δ − ε) > K · ln(1/τ). With δ/K ≈ 14, that holds for any α > 0.064. The authors' code uses K = 0.47 for AEWMA (narrative.md Section 5), which would give TtD > 1 for some draws. |
| | **D6** (raw σ) | In normalized mode, the attackers' own σ_t would push α to about 0.014. The Phase 1 smoke test then gave TtD = 5, and the |A| and β trends would likely appear. |
| | **D9** (TtD counting) | Our first attacked round counts as TtD = 1. A different counting convention could shift values by one round, though not create a trend. |
| **Static TtD 6.6 vs 9.0 (8.5); flat in \|A\|** | **D1/D2** (shared K, mean mode), **D8** (δ), T_switch | Under mean mode, static's TtD ≈ T_switch · (K · ln(1/τ) − μ)/(δ − K · ln(1/τ)) ≈ 6–7. The paper's static setup (K = 30 on raw sums in the authors' code) is a different scale. |
| **Static trust at round 119: 0.57 vs 0.78** | **D2**, **D4**, **D5**, **D3** | The mean-mode weights stay above the fixed θ, so the MIS collapses to about 1 node. With the D5 fallback, trust is measured against that single node. |
| **Pre-crash trust 0.90 vs 0.92** | **D1** | K is calibrated so that calm trust is 0.9. This difference is there by construction. |
| **AEWMA FPR 5× falls with N (paper: rises)** | **D4**, **D5**, **D3** | A larger N gives a larger broken-up C_t, so w̄ is less noisy. |

---

## 5. Surprises and open questions for Phase 3

### Surprises

1. **AEWMA slashes every honest node during a flash crash.** The paper describes AEWMA's flash-crash behaviour as a "temporary dip", and the recovery claim holds (4 rounds on the averaged curve). But during rounds 75–85 all 20 honest nodes are below τ, and under P1-6 they are slashed in every one of those rounds. Static flags only 17.7%. The paper doesn't discuss this cost of fast recovery. A "stake lost by honest nodes" metric would make it visible.
2. **TtD is exactly 1 in all 1,600 AEWMA attack runs, for every N, |A| and β.** Under our K and δ, detection is saturated. None of the paper's trends in TtD (with |A|, N or β) can appear in this regime.
3. **D12a behaves like 1 − (1 − D12b)^40.** At 5×, AEWMA's flags behave like independent per-round dips: 4.4% per node-round gives 83.5% ever-flagged, against 85.2% observed. A per-round FPR (the share of honest node-rounds flagged) may be the fairest single number, and it is close to D12b.
4. **The MIS breakup is universal at 5×, but does not look like the main cause of FPR** (E2 diagnostic: weak per-run correlation; β and N move MIS size and FPR in directions the "breakup causes FPR" story doesn't predict).
5. **Static briefly trusts attackers in round 100 of every run.** Their time-averaged weight (0.052) is below θ, so they stay in C_t for one round. The median absorbs it, and consensus error is unchanged.
6. **Interpreting γ as multiplying the variance (D7) would bring our AEWMA FPR near the paper's 0.4%.** The γ = 2 and γ = 3 rows (std ×2 and ×3) give 0% and 2.1%. This is the cheapest reconciliation to test.
7. **N = 100 runs sit right at the 5 s threshold.** Step 0 measured 4.65 s, below it, so nothing was optimized. Under parallel load during E5, runs took up to 5.4 s. If Phase 3 or 4 needs many N = 100 runs, the greedy MIS degree counting is the hot spot to vectorize, with fast-vs-reference tests as PHASE2.md describes.

### Open questions for Phase 3

1. **MIS vs all-nodes averaging at 5×.** Does the FPR stay high without the consensus set? This settles the E2 diagnostic.
2. **D7: does γ multiply the variance or the std?** Rerun E2 with the std multiplied by √γ.
3. **D6: raw vs normalized σ.** What are FPR at 5× and TtD (including the |A| and β trends) in normalized mode?
4. **Shared vs per-method K.** With the authors' K = 0.47 / 30 (narrative.md Section 5), do we get TtD ≈ 1.7 / 9?
5. **FPR definition.** Should we add a per-round FPR (honest node-rounds flagged / total) next to D12a and D12b?
6. **Honest stake lost.** Add it as a metric for E2 and E3. It is already computable from the `stake` output.
7. **Static raw mode, heterogeneous noise, removing slashed nodes**, as planned for Phase 3.
