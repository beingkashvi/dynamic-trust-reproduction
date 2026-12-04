# Phase 3 brief for Claude Code: Ablations — what drives each result

## Before you start

1. Read `narrative.md` in full (including every row of the decision log), then `PHASE2_REPORT.md`, especially Section 4 "What these results depend on" and Section 5.
2. Follow narrative.md Section 10 (code style) strictly.
3. Reuse `dtd/` and the Phase 2 experiment code. Do not fork the engine.
4. Decisions D1–D15 and P1/P2 stay the defaults. Phase 3 only changes them inside clearly labelled ablation configurations. New gaps you fill get IDs P3-1, P3-2, …
5. If something in this brief conflicts with the code as it is, stop and ask me.

## Goal of Phase 3

For every Phase 2 verdict that differs from the paper, find out which decision(s) cause the difference. Then sort our findings into:
- **robust**: holds under every plausible reading of the paper, so it is a real property of the method, and
- **reading-dependent**: changes with a decision the paper leaves open.

This is not a search for parameters that reproduce the paper. Each ablation changes one decision to another reading that is justified by the paper's text, by the authors' code, or by a standard alternative. The only exception is the single "paper-favourable reading" combination in A11, which is labelled as such.

## Step 0: plumbing (no behaviour change for defaults)

1. Make each Phase 2 experiment function (E1, E2, E3, E4-detection, E6) callable with: a params override dict, a label, a run count R, and an output folder. The Phase 2 scripts must still produce the same results: rerun E1 with R = 10 through the new path and check its rows equal the Phase 2 rows for seeds 0–9. Add this as a test.
2. Add these engine switches. Every default must keep the current behaviour, and the regression test must still pass.
   - `gamma_mode`: "std" (default, D7) or "variance" (honest noise std multiplied by √γ)
   - `trust_reference`: "consensus" (default, D5) or "all" (w̄ over all other nodes; the MIS is still computed for consensus)
   - `K_by_method`: None (default). For ablation A5b only, a dict such as {"aewma": 0.47, "static": 30.0}. Calibration must not overwrite it.
   - `calm_trust_target` is already `trust_target`. Make sure calibration uses it.
3. Add metrics to the run summaries, and include them in every Phase 3 CSV row:
   - **FPR D12c** (per-round rate): honest node-rounds with S < τ ÷ all honest node-rounds in the window, as a percentage
   - **Honest stake lost**: mean over honest nodes of (initial stake − stake at the window end) ÷ initial stake, as a percentage
   - **Honest FPR during the attack** (D12a over rounds T_switch … T−1) for attack runs
   - mean α, mean σ_t, mean MIS size and mean consensus error over the window
4. Unit tests for: γ variance mode (the honest std is multiplied by √γ), trust_reference "all", D12c, and stake lost on a hand-made example.

## Ablation settings

- N = 20 unless stated. R = 50 per configuration and method (seeds 0–49), unless stated. The default configuration is also rerun with R = 50 through the same path, so every comparison uses the same seeds.
- Recalibrate K and θ only when the honest noise model changes (heterogeneous noise), or when the ablation is about calibration itself (A5a). Otherwise reuse the default calibration. Print K and θ for every configuration.
- Experiments in the table: E1 = whitewashing, E2 = FPR vs γ ∈ {1, 2, 3, 4, 5}, E3 = flash crash (R = 30), E4d = detection vs β (γ = 1, attack on), E6 = coordinated attack with |A| ∈ {3, 5, 7}.

| ID | Decision tested | Configurations (in addition to the default) | Experiments | Why |
|---|---|---|---|---|
| A1 | D7: does γ scale the std or the variance? | gamma_mode = "variance" | E2, E3 | Paper Eq. 5 says the variance. Phase 2 suggests this may reconcile E2 (Surprise 6). |
| A2 | D6: σ units | sigma_mode = "normalized" | E1, E2, E3, E4d, E6 | The paper's "α < 0.1 only when σ > 7σ_normal" implies normalized units. Expect α to react to volatility, and also to attackers (Phase 1 Surprise 4). |
| A3 | D4: θ | theta_multiplier ∈ {2, 5, 10} | E1, E2, E3 | Does the fixed θ cause the MIS breakup, the static single-node consensus after the crash, or the FPR? |
| A4 | D5/D3: trust reference | trust_reference = "all" | E1, E2, E3 | Settles Phase 2 open question 1. Expect honest nodes to be flagged during attacks (the authors' repo behaviour). |
| A5a | D1: calm trust target | trust_target ∈ {0.8, 0.95} (recalibrate) | E1, E2 | How sensitive are FPR and TtD to the scale of K? |
| A5b | D1: per-method K (the authors' setting) | K_by_method = {aewma: 0.47, static: 30.0}, with static_mode = "raw" | E1, E2, E6 | Does the authors' tuning produce the paper's TtD of 1.7 / 9 and the \|A\| trend? Label as "authors' K, not a fair comparison". |
| A6 | D2: static mode | static_mode = "raw" (shared K) | E1, E2 | Literal Eq. 2. Expect static to flag honest nodes even in calm conditions. |
| A7 | D14: noise per node | heterogeneous_noise = True (recalibrate) | E1, E2 | The authors' code uses heterogeneous noise |
| A8 | D11: slashed nodes | remove_slashed = True | E2, E3 | Do removals cascade (smaller σ_t, MIS changes)? |
| A9 | D8: δ (attack size) | δ ∈ {0.1, 0.3, 1.0} | E1, E4d, E6 | TtD = 1 is saturated at δ = 3 (Phase 2 Surprise 2). The paper's trends in β and \|A\| can only appear when detection is not instant. |
| A10 | D12: FPR definition | none (metric only) | — | Report D12a, D12b and D12c side by side for every E2/E3 configuration above |
| A11 | Paper-favourable reading (combination) | gamma_mode = "variance" + sigma_mode = "normalized", reported with D12a, D12b and D12c | E1, E2, E3, E4d, E6 | The most favourable reading of the paper's own text. Clearly labelled. Not tuned beyond those two switches. |

For A9, also report the paper's whitewashing bound (Theorem 2) next to our TtD, computed from the observed α_min, w̄_pre, ε̄ and K, as a check of the theory.

If the estimated total runtime is above 45 minutes, tell me before running everything and propose which R to lower. Never change R silently.

## Outputs

```
experiments/ablations/
  configs.py          every ablation as a named params override, built with plain loops
  run_ablations.py    resumable, with progress prints, like Phase 2
  summarize_ablations.py
  make_ablation_figures.py
results/phase3/
  raw/ summary/ figures/
PHASE3_REPORT.md
```

Summary CSV: one row per (ablation, configuration, experiment setting, method, metric), with n, mean, std and the 95% interval, as in P2-5.

Figures (keep them few and readable):
- `a1_a2_a11_fpr_vs_gamma.png`: AEWMA and static FPR (D12a and D12c) against γ under the default, A1, A2 and A11
- `a3_theta_mis_fpr.png`: MIS size and FPR at 5× against θ multiplier
- `a9_delta_ttd.png`: TtD against δ for both methods, plus AEWMA TtD against |A| and β at the smallest δ
- `a2_alpha_trace.png`: one seed's α_t over rounds in E1 and E2 (5×), raw vs normalized

## PHASE3_REPORT.md structure

1. **What was run**: configurations, R, calibrations, runtime.
2. **One section per ablation (A1–A11)**: a table comparing default and ablated for the key metrics (with intervals), 2–4 sentences on the mechanism, and whether the Phase 2 verdict changes (use the same verdict rules as Phase 2).
3. **Attribution table**: one row per Phase 2 verdict that differed from the paper, with columns: verdict, which ablations flip it, which leave it unchanged, conclusion.
4. **Robustness matrix**: rows are our main findings. Columns are the plausible readings: D6 raw/normalized; D7 std/variance; θ multiplier 3/5/10; trust reference consensus/all; trust target 0.8/0.9/0.95; FPR D12a/b/c. Each cell says "holds" or "flips". Main findings to include at least:
   - AEWMA detects whitewashing faster than static
   - AEWMA keeps honest FPR near 0 under volatility (the paper's claim)
   - static flags more honest nodes under volatility than AEWMA (the paper's claim)
   - AEWMA recovers from a flash crash within about 5 rounds
   - AEWMA flags or slashes most honest nodes during a flash crash
   - attackers can lower α by raising σ_t (normalized mode)
   - static's consensus set collapses after a flash crash
5. **Conclusions**: which paper claims are robust, which are reading-dependent (and under which reading they hold), and which fail under every plausible reading. Use neutral wording ("under readings X and Y we observe …"). Do not accuse the authors of anything.
6. **Implications for VAD-Trust**: the measured gaps that a volatility-adaptive method could target, with the evidence for each. For example: how σ is measured (raw vs normalized; attacker-inflated σ), what α can and cannot do (any EWMA converges to the new disagreement level), and the cost of fast recovery (honest stake lost during crashes). Describe gaps, not solutions. Kashvi designs VAD-Trust.
7. **Open questions for Phase 4 (IoT)**.

## Rules

- No tuning to match the paper. The only combination is A11, and it uses only switches that come from the paper's own text.
- Never change a test to make it pass. Keep the regression test and the Phase 2 equality test passing.
- Report negative or boring results as plainly as interesting ones.

## Definition of done

- [ ] `pytest` passes (regression, Phase 2 equality, and the new unit tests)
- [ ] Every ablation in the table has raw and summary CSVs with the stated run counts (or counts I approved)
- [ ] The four figures exist
- [ ] PHASE3_REPORT.md follows the 7-part structure, including the attribution table and the robustness matrix
- [ ] narrative.md updated: Phase 3 status with a one-line note; P3 decisions in the decision log; a new short Section 14 "Findings so far" (5–8 bullets, each marked robust or reading-dependent), which will feed Phase 5
