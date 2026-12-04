# Phase 3 report: ablations, or what drives each result

Date: 2026-10-30. Status: done. `pytest` passes 49 tests: the Phase 1 regression test, the new Phase 2 equality test, and the new switch and metric tests. All 17,140 ablation runs completed at the run counts in PHASE3.md.

All numbers are **mean [95% interval]** over runs, using the P2-5 statistics. The verdicts use the Phase 2 rules (P2-6), applied in code (`results/phase3/summary/verdicts.csv`). "Default" means D1–D15 + P1 + P2, rerun through the Phase 3 path with the same seeds as every ablation: seeds 0–49, and 0–29 for E3.

---

## 1. What was run

**Step 0 (plumbing, no change to defaults).**
- E1, E2, E3, E4-detection and E6 can each be called as `run(overrides, label, R, output_dir, base_params)`.
- A rerun of E1 with R = 10 through this path reproduces the Phase 2 rows for seeds 0–9 column by column (`tests/test_phase2_equality.py`). Rerunning `summarize.py` after the refactor gives byte-identical Phase 2 summaries.
- New engine switches: `gamma_mode` ("std" / "variance"), `trust_reference` ("consensus" / "all") and `K_by_method`.
- New metrics in every Phase 3 row: FPR D12c (the per-round rate), honest stake lost, FPR during the attack, and the window means of α, σ_t, MIS size and consensus error. Attack runs also get the Theorem 2 bound.
- Unit tests for each of these are in `tests/test_phase3_switches.py`.

**Configurations** (`experiments/ablations/configs.py`):

| ID | Configuration | Experiments | Calibration (K / θ) |
|---|---|---|---|
| default | D1–D15 | E1, E2, E3, E4d, E6 | 0.2089 / 0.0660 (μ = 0.02201) |
| A1 | gamma_mode = variance | E2, E3 | default |
| A2 | sigma_mode = normalized (σ_calm = 0.0188) | E1, E2, E3, E4d, E6 | default |
| A3 | θ = 2μ, 5μ, 10μ | E1, E2, E3 | K default; θ = 0.044 / 0.110 / 0.220 |
| A4 | trust_reference = all | E1, E2, E3 | default |
| A5a | trust_target = 0.8 / 0.95 (recalibrated) | E1, E2 | K = 0.0986 / 0.4290; θ 0.066 |
| A5b | K_by_method = {aewma 0.47, static 30}, static_mode = raw ("authors' K, not a fair comparison") | E1, E2, E6 | per method; θ 0.066 |
| A6 | static_mode = raw (shared K) | E1, E2 | default |
| A7 | heterogeneous noise (recalibrated) | E1, E2 | 0.2762 / 0.0873 (μ = 0.0291) |
| A8 | remove_slashed = True | E2, E3 | default |
| A9 | δ = 0.1, 0.3, 1.0 | E1, E4d, E6 | default |
| A10 | FPR definitions D12a / D12b / D12c (metric only) | all E2/E3 configurations | – |
| A11 | **paper-favourable reading:** A1 + A2 together, nothing else changed | E1, E2, E3, E4d, E6 | default |

**Run counts.** R = 50 per configuration and method, and R = 30 for E3. E4d is AEWMA only, with 20 β values. Total: 17,140 runs.

**Runtime.** 1,617.6 s of compute (27 minutes). Seven parallel processes took about 7 minutes of wall-clock time; the longest group, A9, took 415 s. Command: `.venv/bin/python experiments/ablations/run_ablations.py [IDs]`. The script can resume, and with no IDs it runs everything. Then run `summarize_ablations.py` and `make_ablation_figures.py`.

---

## 2. Ablations

The verdict codes below use the Phase 2 rules: **M** = matches, **SD** = same direction, **NCD** = no clear difference, **C** = contradicts.

### A1. D7: does γ scale the std or the variance?

![FPR vs gamma](results/phase3/figures/a1_a2_a11_fpr_vs_gamma.png)

| Metric | Default (std ×γ) | A1 (std ×√γ) |
|---|---|---|
| E2 5×: AEWMA FPR D12a / D12b / D12c | 85.9 [83.6, 88.2] / 4.6 / 4.9 | **0.0 / 0.0 / 0.0** |
| E2 5×: AEWMA honest stake lost | 72.2% | 0.0% |
| E2 5×: AEWMA mean MIS / α | 6.1 / 0.730 | 12.9 / 0.767 |
| E2 5×: static FPR (all three definitions) | 0.0 | 0.0 |
| E3: AEWMA minimum during the crash / recovery (per run; averaged curve) | 0.009 / 5.2; 4 | 0.516 / **3.8; 3** |
| E3: AEWMA FPR D12a during the crash / D12c during the crash / stake lost | 100% / 95.5% / 100% | 86.2% / 18.3% / 74.3% |
| E3: static at round 119 / mean post-crash MIS | 0.568 / 1.11 | **0.846 / 20.0** |

- **Mechanism.** At "5×" the honest std is only 2.24× larger. The honest pairwise weight is then about 0.051, well below the trust threshold K · ln(1/τ) = 0.191, so per-round noise never reaches it.
- **Flash crash.** The crash is 7.1× in std instead of 50×. AEWMA's dip is milder (0.52) but still flags 86% of honest nodes. Static no longer collapses (MIS stays at 20) and ends at 0.846.
- **Verdict changes.** The four "FPR at 5×" rows go from **C → NCD**: both methods flag 0%, so the paper's 0.4% vs 7.1% *gap* is still not reproduced. Recovery stays **M**. Static at round 119 stays **SD**.

### A2. D6: σ in normalized units

![alpha trace](results/phase3/figures/a2_alpha_trace.png)

| Metric | Default (raw σ) | A2 (σ / σ_calm) |
|---|---|---|
| α in calm rounds (E2 γ = 1) | 0.785 | **0.398** |
| E1: α during the attack / AEWMA TtD / static TtD | 0.386 / 1.00 / 6.67 | **0.014 / 4.95 [4.92, 4.99]** / 6.67 |
| E6: AEWMA TtD at \|A\| = 3 / 5 / 7 | 1.00 / 1.00 / 1.00 | **4.95 / 5.81 / 6.00** (static 6.67 / 6.66 / 6.64) |
| E4d: AEWMA TtD at β = 0.1 / 1.0 / 1.5 / 2.0 | 1.0 / 1.0 / 1.0 / 1.0 | **1.0 / 4.95 / 6.95 / 8.95** |
| E2 5×: AEWMA FPR D12a / D12c / mean α / mean MIS | 85.9 / 4.9 / 0.730 / 6.1 | **0.0 / 0.0** / 0.133 / **3.9** |
| E2 5×: AEWMA consensus error | 0.044 | 0.053 |
| E3: AEWMA minimum / recovery (per run; averaged curve) / FPR during the crash / stake lost | 0.009 / 5.2; 4 / 100% / 100% | 0.402 / **9.3; 9** / 52% / 43% |

- **Mechanism.** In normalized mode α reacts strongly to volatility. At 5×, α = 0.13, so the weights average over about 7 rounds and the per-round dips that caused all the false positives disappear. This happens **even though the MIS is smaller (3.9) than in the default (6.1)**, which is strong evidence that the consensus-set breakup was not the driver of FPR.
- **Side effects.**
  - Calm α is 0.40, not ≈ α_base = 0.8 as the paper's text says (the D6 contradiction).
  - The attackers' own lies raise σ_t to 57 × σ_calm, so α falls to 0.014 and AEWMA's TtD rises from 1 to 5.
  - More attackers or a higher β make detection slower still. For **β ≥ 1.5, AEWMA is slower than static** (6.95 and 8.95 vs 6.67).
  - Flash-crash recovery slows to 9 rounds.
- **Verdict changes.**
  - "FPR at 5×" rows: C → **NCD**.
  - "Higher β slows detection": NCD → **SD**.
  - "AEWMA TtD rises with |A|": NCD → **SD**.
  - AEWMA recovery: M → **SD** (9.3 is outside 3–5).
  - The TtD rows stay SD, but the improvement falls from 85% to 26%.

### A3. D4: the θ multiplier

![theta](results/phase3/figures/a3_theta_mis_fpr.png)

| Metric | θ = 2μ | 3μ (default) | 5μ | 10μ |
|---|---|---|---|---|
| E2 5×: AEWMA mean MIS | 4.1 | 6.1 | 10.1 | 17.1 |
| E2 5×: AEWMA FPR D12a | 86.3 [84.3, 88.3] | 85.9 [83.6, 88.2] | 82.6 [80.3, 84.9] | 72.7 [69.6, 75.8] |
| E2 5×: AEWMA FPR D12c | 5.3 | 4.9 | 4.4 | 3.4 |
| E2 5×: static mean MIS / FPR | 14.1 / 0 | 20 / 0 | 20 / 0 | 20 / 0 |
| E1: static TtD / rounds with an attacker in C_t | 6.67 / 0 | 6.67 / 1 | 6.67 / 2.1 | 7.00 / 7.0 |
| E3: static mean post-crash MIS / single-node rounds (of 34) / value at round 119 | 1.0 / 34 / 0.558 | 1.11 / 30.1 / 0.568 | 3.6 / 0 / 0.582 | 19.2 / 0 / 0.554 |
| E3: AEWMA recovery / stake lost | 5.0 / 100% | 5.2 / 100% | 5.2 / 100% | 5.2 / 100% |

- **The breakup barely matters for FPR.** A 5× larger θ nearly mends the AEWMA consensus set (MIS 17.1) but only lowers D12a FPR from 86% to 73%.
- **θ decides static's post-crash collapse.** At 5μ the set shrinks to about 3.6 nodes without ever reaching one, and at 10μ it stays nearly full. Static still never recovers its trust, because its trust is below the pre-crash level for arithmetic reasons, not because of the MIS.
- **There is a cost to a larger θ.** At θ = 10μ, static keeps the attackers inside C_t for 7 rounds instead of 1.
- **Verdicts:** none change.

### A4. D5/D3: trust against the consensus set vs against all nodes

| Metric | Default (consensus) | A4 (all other nodes) |
|---|---|---|
| E1: AEWMA honest FPR during the attack / honest stake lost | 0% / 0% | **100% / 100%** |
| E1: AEWMA TtD / static TtD | 1.00 / 6.67 | 1.00 / 7.00 |
| E2 5×: AEWMA FPR D12a / D12c / stake lost | 85.9 / 4.9 / 72% | 69.6 [66.8, 72.4] / 3.2 / 54% |
| E3: AEWMA FPR after the crash (D12a) / static FPR during the crash | 70.8% / 17.7% | 98.8% / 4.8% |

- **Settles Phase 2 open question 1.** Without the consensus set, AEWMA's 5× FPR drops by 16 points (D12a) or 35% (D12c), but most of it remains. So the breakup contributes, while the per-round weight noise is the main driver.
- **The MIS is what protects honest nodes during attacks.** With "all", every honest node's average includes edges to the attackers (about 1.17 each), so all honest nodes are flagged and fully slashed. This matches the behaviour of the authors' repository (narrative.md Section 5).
- **Verdicts:** none change. Under this reading the paper's whitewashing experiment would need an extra row, "honest FPR during the attack = 100%", which the paper does not report.

### A5a. D1: the calm trust target, which sets the scale of K

| Metric | Target 0.8 (K = 0.099) | 0.9 (default, K = 0.209) | 0.95 (K = 0.429) |
|---|---|---|---|
| E1: AEWMA TtD / static TtD | 1.00 / **3.00** | 1.00 / 6.67 | 1.00 / **15.00** |
| E2 5×: AEWMA FPR D12a / D12b / D12c | **100 / 38.6 / 40.5** | 85.9 / 4.6 / 4.9 | **0 / 0 / 0** |
| E2 5×: AEWMA honest stake lost | 100% | 72% | 0% |

- **K sets two thresholds.** It sets both the trust threshold K · ln(1/τ) and static's inertia. A larger K lifts the threshold above the 5× honest weight (0.113 < 0.39), so AEWMA's FPR vanishes, and static becomes slower. A smaller K does the opposite.
- **AEWMA's TtD is 1 at every K** (δ = 3 is far above any of these thresholds).
- **Verdict changes.** At target 0.95, the "FPR at 5×" rows go C → NCD. At 0.8 they stay C, with D12b rising to 38.6%. Static TtD stays SD at both targets (3 and 15).

### A5b. D1: the authors' per-method K (0.47 / 30, static on raw sums). Not a fair comparison.

| Metric | Default | A5b |
|---|---|---|
| E1: static TtD | 6.67 | **9.00 [9.00, 9.00]** (paper: 9.0; published 8.5 ± 0.6) |
| E1: AEWMA TtD | 1.00 | 1.00 (paper 1.7) |
| E6: AEWMA TtD at \|A\| = 3 / 5 / 7; static | 1 / 1 / 1; 6.6 | 1 / 1 / 1; **9.0 / 9.0 / 9.0** (paper: static 9.2 at \|A\| = 7) |
| E6: static honest FPR during the attack at \|A\| = 5 / 7 | 0 / 0 | 6.7% / 7.7% (one honest node per run) |
| E2 5×: FPR AEWMA / static (all definitions) | 85.9 / 0 | **0 / 0** |
| Static mean MIS (E1, E2) | 17–20 | **1.0** |

- **The authors' K reproduces the paper's static TtD of 9.0 exactly**, and AEWMA's FPR at 5× falls to 0 because K = 0.47 lifts the threshold to 0.43.
- **It does not reproduce AEWMA's 1.7.** One attacked round still lifts the weight to about 1.16 > 0.43.
- **The shared θ (P3-1) collapses static's consensus set.** Against raw sums, θ is crossed within a few rounds, so static's MIS is the single node 0. With five or more attackers, node 0's fallback average (D5) includes the attackers, and exactly that one honest node gets flagged.
- **Verdict changes.** "TtD, static" becomes **M** (9.0). The "FPR at 5×" rows go C → NCD. Everything else is unchanged.

### A6. D2: static on literal Eq. 2 sums with the shared K

| Metric | Static, mean mode (default) | Static, raw mode |
|---|---|---|
| E2 FPR at 1× and 5× (all definitions) | 0% | **100%** |
| E1: honest FPR during the attack / static TtD | 0% / 6.67 | 100% / 1.00 (all nodes are already below τ before the attack) |
| Static mean MIS | 17–20 | 1.0 |

- **Raw sums with a K that is calibrated for averages make every honest node untrusted** within a few rounds: w̄ ≈ 0.022 · t exceeds 0.191 by about round 9. This confirms D2.
- **The verdict changes are artefacts.** "FPR at 1×, static" goes M → SD (static flags 100%). "TtD, static" becomes NCD, because everyone is "detected" in the first attacked round. These changes say nothing about volatility tolerance.

### A7. D14: heterogeneous honest noise (recalibrated: K 0.276, θ 0.087)

| Metric | Default | A7 |
|---|---|---|
| E1: AEWMA TtD / static TtD | 1.00 / 6.67 | 1.00 / **8.77 [8.70, 8.84]** |
| E2 5×: AEWMA FPR D12a / D12b / D12c / stake lost | 85.9 / 4.6 / 4.9 / 72% | 54.1 [50.4, 57.8] / 3.9 / 4.9 / 48% |
| E2 5×: static FPR | 0 | 0 |

- **Static's TtD moves close to the paper's numbers (8.77).** This happens because K and θ scale with the larger mean noise (μ = 0.029) while δ stays 3.
- **AEWMA's ever-flagged rate falls to 54%,** but the per-round rate (D12c) is unchanged at 4.9%. The flags concentrate on the noisiest nodes, so fewer distinct nodes are hit.
- **Verdicts:** none change. Static TtD stays SD, because 8.5 and 9.0 are both outside [8.70, 8.84].

### A8. D11: removing slashed nodes

| Metric | Default | A8 (remove) |
|---|---|---|
| E2 5×: AEWMA FPR D12a / D12b / D12c | 85.9 / 4.6 / 4.9 | 89.7 / 7.4 / 7.4 |
| E2 5×: AEWMA mean MIS / consensus error | 6.1 / 0.044 | 3.4 / 0.059 |
| E3: AEWMA mean MIS after the crash / consensus after the crash | 18.6 / normal | **0.0 / none (all 20 nodes removed)** |
| E3: static | unchanged (17.7% flagged during the crash, MIS 1.1 after) | about the same |

- **Removal cascades.** At 5×, flagged nodes leave, the MIS shrinks and the consensus error rises.
- **In a flash crash, AEWMA flags every honest node, so removal empties the network.** No node is left to report and no consensus exists for the rest of the run (P3-3). Trust values still "recover" (5.1 rounds), because removed nodes' weights keep updating, but the oracle is dead.
- **Verdicts:** none change. Under this reading, though, the recovery claim holds only on paper.

### A9. D8: attack size δ, plus the Theorem 2 check

![delta](results/phase3/figures/a9_delta_ttd.png)

| δ | AEWMA TtD | Static TtD | AEWMA TtD at \|A\| = 3 / 5 / 7 | AEWMA TtD at β = 0.1 / 1 / 2 | Theorem 2 bound | Runs with TtD ≤ bound (E1 / E4d β = 2 / E6 \|A\| = 7) |
|---|---|---|---|---|---|---|
| 0.1 | **41 (never)** | **41 (never)** | 41 / 41 / 41 | 41 / 41 / 41 | 3.1 | **0% / 0% / 0%** |
| 0.3 | 1.02 [1.00, 1.04] | **41 (never)** | 1.02 / 1.02 / 1.03 | 1.00 / 1.02 / 1.15 | 1.0 | 94% / 58% / 80% |
| 1.0 | 1.00 | 21.3 [21.2, 21.3] | 1 / 1 / 1 | 1 / 1 / 1 | 1.0 | 100% / 100% / 100% |
| 3.0 (default) | 1.00 | 6.67 | 1 / 1 / 1 | 1 / 1 / 1 | 1.0 | 100% / 100% / 100% |

- **Small attacks are never detected.** AEWMA's weight converges to roughly δ, so an attack is detectable only if δ exceeds about K · ln(1/τ) = 0.191 (≈ 9.5 σ_noise). At δ = 0.1 neither method ever detects the attacker. At δ = 0.3, AEWMA still catches it in about 1 round while static never does.
- **The paper's trends need detection to be non-instant.** Even at δ = 0.3 they barely appear (β: 1.00 → 1.15; |A|: 1.02 → 1.03). In this study they appear clearly only under normalized σ (A2), as the dashed line in the figure shows.
- **Theorem 2 lacks a precondition.** The bound assumes the attacker's weight grows by at least α_min(δ − ε̄) every round, but an EWMA saturates at δ. When δ < K · ln(1/τ) the bound (≈ 3 rounds) is violated in 100% of runs.
- **When detection is possible, the bound is approximately right.** TtD exceeds it by at most one round in 6–42% of runs at δ = 0.3, and in 6–66% of runs under normalized σ (`theorem2_check.csv`).
- **Verdicts.** At δ = 0.1, the TtD rows and the improvement row go SD → **NCD** (neither method detects). At δ = 0.3 they stay SD, and "higher β slows detection" becomes SD (1.00 vs 1.15).

### A10. D12: three FPR definitions side by side

E2 at 5×, AEWMA (D12a ever / D12b at the end / D12c per-round rate, %). Static is 0 / 0 / 0 everywhere except A6 (100 / 100 / 100).

| Default | A1 | A2 | A3 2μ | A3 5μ | A3 10μ | A4 | A5a 0.8 | A5a 0.95 | A5b | A7 | A8 | A11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 85.9 / 4.6 / 4.9 | 0 / 0 / 0 | 0 / 0 / 0 | 86.3 / 4.0 / 5.3 | 82.6 / 4.4 / 4.4 | 72.7 / 3.9 / 3.4 | 69.6 / 3.0 / 3.2 | 100 / 38.6 / 40.5 | 0 / 0 / 0 | 0 / 0 / 0 | 54.1 / 3.9 / 4.9 | 89.7 / 7.4 / 7.4 | 0 / 0 / 0 |

E3 flash crash, AEWMA: D12a during / after the crash, D12b at round 119, and D12c during / after the crash (%).

| Default | A1 | A2 | A3 2μ / 5μ / 10μ | A4 | A8 | A11 |
|---|---|---|---|---|---|---|
| 100 / 70.8, 0, 95.5 / 2.1 | 86.2 / 0, 0, 18.3 / 0 | 52.0 / 0.2, 0, 10.4 / 0.0 | 100 / 74–62, 0, 94–96 / 1.8–2.2 | 100 / 98.8, 0, 100 / 2.9 | 100 / 83.3, 0, 95.6 / 2.5 | 0 / 0, 0, 0 / 0 |

Static in E3 (same columns): default 17.7 / 15.5, 0, 2.8 / 4.3. A1 and A11 are 0 everywhere. A3 at 10μ is 4.3 / 3.2, 0, 0.5 / 0.5.

- **Under the default reading, D12c ≈ D12b and D12a ≈ 1 − (1 − D12c)^40.** This holds across all E2 readings. The definitions are consistent with one another but differ in scale by about 18×.
- **D12b (flagged at the end) hides the flash crash completely:** it is 0 in every configuration.
- **The verdicts don't depend on the definition.** Whenever one definition gives C or NCD, all three do.

### A11. Paper-favourable reading: γ on the variance + normalized σ

| Claim | Paper | Default | A11 | Verdict (default → A11) |
|---|---|---|---|---|
| TtD AEWMA / static | 1.7 / 9.0 | 1.00 / 6.67 | 4.95 / 6.67 | SD → SD (improvement 85% → 26%) |
| FPR at 5×, AEWMA / static (all definitions) | 0.4 / 7.1 | 85.9 / 0 | **0 / 0** | C → **NCD** |
| FPR at 1× (both methods) | 0 | 0 | 0 | M → M |
| AEWMA recovery (per run; averaged curve) | 3–5 | 5.2; 4 | **7.9; 7** | M → **SD** (outside 3–5) |
| AEWMA flags during the crash / stake lost | not reported | 100% / 100% | **0% / 0%** (minimum trust 0.618) | – |
| Static at round 119 / post-crash MIS | 0.78 | 0.568 / 1.1 | 0.846 / 20 | SD → SD |
| Higher β slows detection | yes | NCD | **SD** (1.0 → 8.95) | NCD → SD |
| AEWMA TtD at \|A\| = 3 / 5 / 7 | 1.7 / 2.3 / 3.1 | 1 / 1 / 1 | **4.95 / 5.81 / 6.00** | trend NCD → **SD** |

- **This is the reading closest to the paper's narrative.** No honest node is flagged at 5× or in a flash crash, the β and |A| trends appear, and AEWMA is still faster than static at β = 1.
- **What still does not match:**
  - Static never flags honest nodes under volatility (the paper says 7.1%).
  - AEWMA's TtD values are about 3× the paper's.
  - Recovery takes about 8 rounds.
  - For β ≥ 1.5, AEWMA detects more slowly than static.

---

## 3. Attribution table

These are the Phase 2 verdicts that differed from the paper, and what each ablation did to them.

| Phase 2 verdict | Flipped by | Left unchanged by | Conclusion |
|---|---|---|---|
| **FPR at 5× (AEWMA vs static): contradicts** (E2; E4 safe zone and E5 share the mechanism) | A1 variance γ, A2 normalized σ, A11, A5a target 0.95, A5b authors' K: all → NCD (both methods 0%) | A3 (any θ), A4, A5a target 0.8, A7, A8, all three FPR definitions (A10) | **Reading-dependent** (D7, D6, D1). AEWMA's ≈ 0% is reached under any reading that weakens the 5× effect or smooths the weights more. **No reading** produces the paper's static 7.1%: static is 0% everywhere except raw mode (A6), where it flags 100% even in calm conditions. |
| **AEWMA TtD 1.0 vs 1.7–3.1; no trend in β or \|A\|** (SD / NCD) | A2 and A11: TtD 4.95, rising with \|A\| (6.00) and β (8.95); the trend rows become SD | A3, A4, A5a, A5b, A7; A9 at δ ≥ 0.3 (trend tiny at 0.3) | **Reading-dependent** (D6). The trends appear only with normalized σ, where the attackers' own σ_t suppresses α. No reading reproduces the paper's values (we get 1.0 or ≈ 5). |
| **Static TtD 6.6 vs 9.0 / 8.5** (SD) | A5b → **matches** (9.0) | A3, A4, A2, A11; A7 moves it to 8.77, still SD | **Reading-dependent** (D1, D2, D14). Static TtD is set by the scale of K relative to δ and T_switch: 3.0, 6.7 or 15.0 for targets 0.8 / 0.9 / 0.95. |
| **E3 static at round 119: 0.57 vs 0.78** (SD) | none flips the verdict. A1 and A11 change the level to 0.846 and stop the MIS collapse | default, A2, A3, A4, A8 | **Robust:** static never recovers in any reading (0 of 30 runs everywhere). **Reading-dependent:** the level and the MIS collapse depend on D7 and D4. |
| **E3 pre-crash trust 0.90 vs 0.92** (differs) | not tested in E3 (A5a ran E1/E2 only) | all E3 readings (0.898–0.908) | **By construction** of D1. Not informative. |
| **E3 AEWMA recovery 3–5** (matches) | A2 → SD (9.3), A11 → SD (7.9) | A1 (3.8), A3, A4, A8 | **Reading-dependent** (D6). Fast recovery and smoothing that suppresses false positives pull in opposite directions. |
| **E5 AEWMA FPR at 5× falls with N** (contradicts) | not ablated (E5 is not in the Phase 3 list) | – | Mechanism is consistent with A3: a larger C_t gives lower D12a (86 → 73% for MIS 6 → 17). Open. |

---

## 4. Robustness matrix

Each cell says whether the row's statement **holds** or **fails** under that reading. Bold marks an outcome that **flips** relative to the default reading (raw σ, std γ, θ = 3μ, consensus, target 0.9, D12a). "n/r" means not run. "=" means the reading cannot affect that result by construction.

| Finding | D6 raw / normalized | D7 std / variance | θ 3μ / 5μ / 10μ (2μ) | Trust ref. consensus / all | Target 0.8 / 0.9 / 0.95 | FPR D12a / b / c | Also tested |
|---|---|---|---|---|---|---|---|
| 1. AEWMA detects whitewashing faster than static | holds (1 vs 6.7) / holds at β ≤ 1.4, **fails at β ≥ 1.5** (8.95 vs 6.67) | holds / = (no volatility in E1) | holds / holds / holds (holds) | holds / holds (but 100% honest FPR) | holds (1 vs 3) / holds / holds (1 vs 15) | = | δ 0.1: **fails** (neither detects); δ 0.3, 1.0: holds. Authors' K: holds (1 vs 9). Heterogeneous noise: holds |
| 2. AEWMA keeps honest FPR near 0 under volatility (paper's claim; 5×) | fails (85.9%) / **holds (0%)** | fails / **holds (0%)** | fails / fails / fails (fails) | fails / fails (69.6%) | fails (100%) / fails / **holds (0%)** | fails (85.9) / fails (4.6) / fails (4.9) | Authors' K: **holds**. A11: **holds**. Heterogeneous: fails (54%). Remove: fails (90%) |
| 3. Static flags more honest nodes than AEWMA under volatility (paper's claim) | fails / fails (0 vs 0) | fails / fails (0 vs 0) | fails / fails / fails (fails) | fails / fails | fails / fails / fails | fails / fails / fails | Static raw (A6): "holds" only because static flags 100% even in calm conditions. Authors' K: fails |
| 4. AEWMA recovers from a flash crash within about 5 rounds | holds (5.2; averaged 4) / **fails (9.3; averaged 9)** | holds / holds (3.8; averaged 3) | holds / holds / holds (holds) | holds / holds | n/r | = | A11: **fails** (7.9). Remove: trust recovers, but no node is left |
| 5. AEWMA flags or slashes most honest nodes during a flash crash | holds (100% / 100% stake) / holds, weaker (52% / 43%) | holds / holds (86% / 74%) | holds / holds / holds (holds) | holds / holds | n/r | holds (100) / **fails (0 at round 119)** / holds (95.5 during the crash) | A11: **fails** (0%). Remove: holds, and the network empties |
| 6. Attackers can lower α by raising σ_t | holds, weakly (α 0.79 → 0.39, TtD unchanged) / holds, strongly (α 0.40 → 0.014, TtD 1 → 5) | = | = | = | = | = | δ 0.3: α 0.79 → 0.72. α falls further with \|A\| (0.33 raw, 0.010 normalized at \|A\| = 7) |
| 7. Static's consensus set collapses after a flash crash | holds / holds (= static ignores σ) | holds / **fails (MIS 20)** | holds / **fails, partly (3.6)** / **fails (19.2)** (holds) | holds / holds | n/r | = | A11: **fails** |
| 8. Static never recovers after a flash crash | holds / holds | holds / holds (0.846) | holds / holds / holds | holds / holds | n/r | = | All configurations: 0 of 30 runs recover |
| 9. Theorem 2's bound holds | holds (trivially, TtD = 1) / holds approximately (exceeded in 6–66% of runs) | = | holds | holds | holds | = | δ 0.1: **fails in 100% of runs** |

---

## 5. Conclusions

**Robust: holds under every plausible reading tested.**
- At 1×, neither method flags honest nodes, in every reading except literal raw sums (A6).
- AEWMA detects a large whitewashing attack (δ ≥ 0.3) faster than static at the default β, under every reading. Under normalized σ the margin shrinks to about 1.7 rounds.
- Static never recovers after a flash crash within the 34 post-crash rounds.
- **There is a trade-off between flash-crash recovery speed and honest stake lost.** Across readings: default 5.2 rounds / 100% stake lost; variance γ 3.8 / 74%; normalized σ 9.3 / 43%; A11 7.9 / 0%. No reading gives both recovery within 5 rounds and little stake lost.
- **Theorem 2 needs a precondition it does not state** (δ − ε̄ > K · ln(1/τ)). Below that, attackers are never detected by either method.
- The MIS step is essential to protect honest nodes during attacks: without it, 100% of honest nodes are flagged (A4).

**Reading-dependent: depends on a decision the paper leaves open.**
- **"AEWMA keeps FPR near 0 at 5×."** Under readings D7-variance, D6-normalized, a larger K (target 0.95), or the authors' K, AEWMA flags no honest nodes at 5×. Under the literal-text reading (std ×γ, raw σ) it flags 86% at least once and about 5% per round. The consensus-set breakup accounts for only a minority of this (A3, A4).
- **"Higher β slows detection" and "TtD rises with |A|."** These are observed only with normalized σ. Under that reading AEWMA becomes slower than static for β ≥ 1.5.
- **Static's TtD value (6.7 vs 9.0)** is set by the scale of K. The authors' per-method K reproduces 9.0 exactly.
- **Static's post-crash consensus collapse** depends on θ (D4) and on how γ is applied (D7).

**Not observed under any reading tested.**
- Static flagging 7.1% of honest nodes at 5× while AEWMA flags about 0.4%. Under readings X and Y we observe either 0% vs 0% or 0% vs 85%. The only static FPR above 0 comes from raw mode, where static flags 100% in all conditions.
- AEWMA TtD values of 1.7 / 2.3 / 3.1. We observe 1.0 under every raw-σ reading, and 4.95–6.00 under normalized σ.
- AEWMA's FPR at 5× rising with N (E5) was not re-ablated. Under the default reading it falls with N.

---

## 6. Implications for VAD-Trust

These are measured gaps a volatility-adaptive method could target. They describe problems, not solutions.

1. **How σ_t is measured decides whether the adaptive α does anything.**
   - In raw units α barely moves: 0.785 → 0.730 from 1× to 5× (E2, A2).
   - Normalized by a calm baseline, α reacts (0.40 → 0.13), and that alone removes the false positives at 5×.
   - But normalized α is 0.40 even in calm conditions. Detection then depends on an α that **the attackers control**: σ_t over all reports includes the attackers' own deviation (1.07 vs σ_calm 0.019), driving α to 0.014 and TtD from 1 to 5 (and to 9 at β = 2).
   - Gap: a volatility signal that tells honest dispersion apart from attacker deviation.
2. **What α can and cannot do.**
   - At 5× under raw σ, the false positives come from **per-round noise in the weights** (D12c 4.9%, D12a ≈ 1 − (1 − D12c)^40), not from the average weight level (0.113 < 0.191). Smoothing removes them (A2).
   - But any EWMA converges to the new disagreement level. If honest disagreement rises above K · ln(1/τ), no α prevents flags. With our K that happens at about 8.5× std (2σ_noise · γ/√π > 0.191). This is an arithmetic prediction; it was not tested.
   - Gap: the trust threshold (K) and the conflict threshold (θ) are fixed in calm-condition units, while disagreement scales with volatility.
3. **The cost of fast recovery.**
   - Fast-forgetting AEWMA flags and slashes honest nodes during a crash: 100% of stake lost by default, 74% with variance γ, and in a 40-round 5× episode 72% stake lost under default readings.
   - Readings that avoid this recover more slowly (8–9 rounds).
   - With node removal (A8), one crash removes every node.
   - Gap: keeping honest stake through transient volatility without slowing recovery or detection.
4. **There is a detection floor.**
   - Attacks smaller than about K · ln(1/τ) ≈ 9.5 σ_noise (δ ≤ 0.1 here) are never caught by either method.
   - The paper's Theorem 2 does not state this limit.
   - Gap: detecting small persistent biases, which are likely the realistic IoT case.
5. **The fixed θ breaks up the consensus set under volatility** (MIS 6.1 at 5×, about 1 node in a crash). It also degrades consensus accuracy (0.044 vs static's 0.022 at 5×) and makes static's post-crash consensus depend on a single node.

---

## 7. Open questions for Phase 4 (IoT)

1. **Small biases and drifts.** IoT attacks are usually a small bias (δ of a few σ) or a slow drift. A9 shows both methods are blind below about 9.5 σ_noise. What is the detection floor with real sensor noise, and does a drift attack stay under it?
2. **On-off attacks.** AEWMA forgets within about 2 rounds at α ≈ 0.78. Can an attacker that alternates honest and malicious rounds stay above τ? Static, by contrast, is vulnerable to whitewashing.
3. **Heterogeneous and correlated noise.** Real sensors differ in noise level (A7 changes static TtD to 8.8 and AEWMA's FPR at 5× to 54%), and nearby sensors are correlated. Should K and θ be calibrated per node or per cluster?
4. **What "volatility" means for sensors.** A common-mode environmental change (all sensors shift together) doesn't change pairwise differences. Spatial gradients do. Which dispersion measure should drive α? And how should σ_calm be defined when there is no calm period?
5. **Missing data and packet loss.** How should a round be handled when only some nodes report?
6. **Scale.** The greedy MIS is O(N³) in plain loops (about 5 s per run at N = 100). IoT deployments are larger, so the MIS degree counting needs a fast vectorized version with fast-vs-reference tests (as PHASE2.md describes) before Phase 4.
7. **FPR definition for IoT.** D12c (the share of sensor-rounds wrongly flagged) may be the most natural choice. D12b hides transient events completely.
