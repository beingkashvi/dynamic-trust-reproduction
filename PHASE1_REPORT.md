# Phase 1 report: core engine of Dynamic Trust Decay

Date: 2026-10-29. Status: done. All 29 tests pass, and `run_phase1.py` runs in about 2 seconds.

Everything here is a **single run with seed 42** unless stated otherwise. Phase 1 checks that the engine behaves sensibly. It is not the Monte Carlo reproduction; that is Phase 2.

---

## 1. What was built

```
dtd/
  __init__.py
  config.py        default_params(), attacker_ids()
  core.py          Eqs. 1, 2, 9, 10, 11, 12, D2, D5, D6, conflict graph, median consensus
  mis.py           greedy minimum-degree MIS (D3), independence check, brute-force exact MIS for tests
  simulation.py    volatility schedule, report generation, run_simulation() for "aewma" and "static"
  calibration.py   calibrate(): mu, K, theta, lambda_penalty, sigma_calm (D1, D4, D10)
  metrics.py       TtD (D9), FPR ever / at end (D12), recovery rounds, mean trust over a node list
tests/
  test_core.py        11 tests
  test_mis.py          5 tests
  test_simulation.py  13 tests (two are parametrized over method and seed)
run_phase1.py
requirements.txt     numpy, matplotlib, pytest
pytest.ini           lets a plain `pytest` find the dtd package
results/phase1_whitewashing.png
results/phase1_flash_crash.png
```

How to run:

```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/pytest
.venv/bin/python run_phase1.py
```

### How one round works in `run_simulation`

Each round follows Algorithm 1 (paper p. 12, and narrative.md Section 3) in this order:

1. Draw the ground truth y_t, then draw one standard normal per node. Reports are built from these draws. This happens before any method-specific work, so AEWMA and static see exactly the same reports for the same seed. A test checks this.
2. σ_t = population std of the reports, then α_t = α_base / (1 + β σ_t).
3. AEWMA updates w_ij with Eq. 9. Static adds |x_i − x_j| to a running sum (Eq. 2), and trust is computed from sum / rounds_done (D2 "mean" mode).
4. Conflict graph: edge where w_ij ≥ θ. C_t = greedy MIS of that graph.
5. w̄_i = average weight to C_t, excluding i itself (D5). S_i = exp(−w̄_i / K).
6. Every node with S_i < τ is flagged for that round and slashed by Stake · (1 − exp(−λ w̄_i)), with λ = 1/K (D10). Nodes keep reporting (D11).
7. Consensus = median of the reports from C_t.

Note: the paper's sequence diagram (Fig. 2) computes trust before the MIS, while Algorithm 1 extracts the MIS first. We follow Algorithm 1, because trust is defined relative to C_t (Eq. 1).

---

## 2. Full output of `run_phase1.py`

```

==== 1. Calibration (D1, D4) ====
mu (mean honest-honest AEWMA weight): 0.022
expected mu = 2 * sigma_noise / sqrt(pi): 0.0226
K: 0.2089
theta: 0.066
lambda_penalty = 1/K: 4.7877
sigma_calm: 0.0188

==== 2. Whitewashing run (seed 42) ====

Method: AEWMA
  attackers: [17, 18, 19]
  TtD per attacker: [1, 1, 1]
  mean TtD: 1.0
  attacker 17 trust at round 99 : 0.901
  attacker 17 trust at round 100 : 0.0037
  attacker 17 trust at round 101 : 0.0001
  attacker 17 trust at round 105 : 0.0
  mean honest trust at round 99: 0.9207
  alpha at round 50: 0.7857  alpha at round 110: 0.3865
  sigma at round 50: 0.0182  sigma at round 110: 1.07
  MIS size at round 50: 20  MIS size at round 110: 17
  honest nodes flagged during the attack: 0 of 17
  final stake of attacker 17: 0.0

Method: Static (mean)
  attackers: [17, 18, 19]
  TtD per attacker: [7, 7, 6]
  mean TtD: 6.6667
  attacker 17 trust at round 99 : 0.8977
  attacker 17 trust at round 100 : 0.7911
  attacker 17 trust at round 101 : 0.6776
  attacker 17 trust at round 105 : 0.4002
  mean honest trust at round 99: 0.898
  alpha at round 50: 0.7857  alpha at round 110: 0.3865
  sigma at round 50: 0.0182  sigma at round 110: 1.07
  MIS size at round 50: 20  MIS size at round 110: 17
  honest nodes flagged during the attack: 0 of 17
  final stake of attacker 17: 0.0

==== 3. Flash crash (50x in rounds 75-85, no attackers, T = 120, seed 42) ====

Method: AEWMA
  mean honest trust at round 70 : 0.8945
  mean honest trust at round 80 : 0.0063
  mean honest trust at round 85 : 0.006
  mean honest trust at round 90 : 0.9057
  mean honest trust at round 100 : 0.9202
  mean honest trust at round 119 : 0.9111
  min mean honest trust during crash: 0.0015
  MIS size at rounds 70, 80, 90: 19 1 20
  alpha at round 80: 0.3992
  recovery rounds: 7

Method: Static (mean)
  mean honest trust at round 70 : 0.8983
  mean honest trust at round 80 : 0.649
  mean honest trust at round 85 : 0.4324
  mean honest trust at round 90 : 0.4505
  mean honest trust at round 100 : 0.4819
  mean honest trust at round 119 : 0.5329
  min mean honest trust during crash: 0.4324
  MIS size at rounds 70, 80, 90: 20 2 1
  alpha at round 80: 0.3992
  recovery rounds: not recovered

==== 4. 5x volatility from T_switch, no attack (seed 42) ====

Method: AEWMA
  FPR ever flagged (D12a), rounds 100-139: 90.0 %
  FPR flagged at end (D12b), round 139: 5.0 %
  mean honest trust at rounds 99 and 139: 0.9128 0.6531
  alpha at round 120: 0.7302  sigma at round 120: 0.0955
  MIS size during window: min 4  mean 6.4  max 12

Method: Static (mean)
  FPR ever flagged (D12a), rounds 100-139: 0.0 %
  FPR flagged at end (D12b), round 139: 0.0 %
  mean honest trust at rounds 99 and 139: 0.8981 0.7921
  alpha at round 120: 0.7302  sigma at round 120: 0.0955
  MIS size during window: min 20  mean 20.0  max 20

==== 5. Paper targets (for information only, single seed, not a reproduction) ====
AEWMA  ours TtD: 1.0  paper TtD: 1.7
Static (mean)  ours TtD: 6.6667  paper TtD: 9.0

Saved results/phase1_whitewashing.png and results/phase1_flash_crash.png
Total time (s): 2.1
```

---

## 3. Plots

### Whitewashing: attacker 17's trust, rounds 80–139

![Whitewashing](results/phase1_whitewashing.png)

AEWMA drops attacker 17 from 0.90 to 0.004 in the first attacked round (TtD 1). Static (mean mode) declines smoothly and crosses τ at round 106 (TtD 7). Before the attack, AEWMA trust jitters by about ±0.05 from round to round. Static trust is almost flat, because it is a 100-round average.

### Flash crash: mean honest trust, 50× volatility in rounds 75–85

![Flash crash](results/phase1_flash_crash.png)

AEWMA collapses to almost 0 during the crash and is back near 0.87 within 3 rounds after it ends. Static drops to 0.43, never goes below τ on average, and climbs back only slowly (0.53 at round 119).

---

## 4. Comparison with the sanity ranges in PHASE1.md

| Quantity | Expected (prototype) | Ours (seed 42) | OK? |
|---|---|---|---|
| μ | ≈ 0.022 (theory 0.0226) | 0.0220 (2.6% below theory) | yes |
| K | ≈ 0.21 (narrative: ≈ 9.5 × σ_noise × 1.128 = 0.214) | 0.2089 | yes |
| θ | ≈ 0.067 | 0.0660 | yes |
| Calm honest trust | 0.88–0.91 for both | static 0.898; AEWMA 0.92 at round 99, ranging 0.88–0.91 in rounds 60–74 | yes (AEWMA's single-round value is noisy) |
| AEWMA TtD | ≈ 1 | 1, 1, 1 | yes |
| Static TtD | roughly 5–10 | 7, 7, 6 (mean 6.67) | yes |
| α calm | ≈ 0.78 | 0.786 | yes |
| α during attack | ≈ 0.39 | 0.387 (σ_t = 1.07, raised by the attackers) | yes |
| MIS size during attack | 17 (all honest) | 17 for both methods | yes |
| 5×: AEWMA flags many honest nodes, static none | prototype 86% vs 0% | 90% vs 0% (D12a) | yes, expected finding |
| Flash crash AEWMA | dips to ≈ 0.02, recovers in ≈ 3 rounds | dips to 0.0015–0.006; back near 0.87 in 3 rounds; the formal recovery metric gives 7 | see Surprise 3 |
| Flash crash static | ≈ 0.48, slowly climbs to ≈ 0.57 | min 0.43, 0.53 at round 119, not recovered | yes |

No parameter was tuned. K and θ come from the calm calibration run (seed 1000) and are shared by both methods.

---

## 5. Surprises and things worth knowing

1. **After the flash crash, static's consensus set collapses to a single node and stays there.** Static's time-averaged weights for every honest pair jump above θ during the crash: (75 × 0.0226 + 11 × 1.13) / 86 ≈ 0.16, against θ = 0.066. They only fall back below θ around round 280. Until then the conflict graph is complete, the greedy MIS returns [0] (lowest id wins the tie, D3), and the "consensus" is node 0's report. Static's mean honest trust of about 0.45–0.53 is measured against this one node (the D5 fallback). So static's "stuck" trust in the flash-crash experiment comes partly from the MIS collapsing, not only from reputation inertia. Phase 2 should log MIS size and consensus error for E3.

2. **At 5× volatility, AEWMA's consensus set fractures.** The honest-honest AEWMA weight rises to ≈ 0.113 (= 2 × 0.1 / √π), which is above the fixed θ = 0.066 (D4). The MIS falls to 4–12 nodes (mean 6.4). Averaging over a small, random C_t makes w̄_i noisy, and most honest nodes dip below τ at least once (90% ever-flagged). But only 5% are below τ in the final round. **The two FPR definitions (D12) differ by a factor of 18 on the same run.** The paper's 0.4% vs 7.1% can only be compared once we know which definition it used. α only falls from 0.79 to 0.73, as narrative.md Section 6 predicted.

3. **The recovery metric is sensitive to round-to-round noise in a single run.** AEWMA's mean honest trust is back to 0.87 three rounds after the crash. But in one run that mean wobbles by about ±0.012 around 0.89, and the tolerance is 0.01, so the metric reports 7. Over seeds 0–19 (AEWMA, same setup), recovery was 4–10 rounds, mostly 4–5. This is close to the paper's "3–5 rounds" once the noise is taken into account. See open question 1.

4. **The attackers raise σ_t themselves.** Three attackers at +3.0 push σ_t from 0.02 to 1.07, which halves α to 0.39. In raw mode (D6) AEWMA still catches them in one round. A quick smoke test of the ablation switches (not part of the Phase 1 deliverables, seed 42 only) showed this changes in **normalized** mode: σ_t / σ_calm ≈ 57, so α ≈ 0.014, and AEWMA's TtD rises from 1 to 5. Volatility measured over all reports includes the attackers' own lies, so an attacker can lower α simply by attacking. This matters for VAD-Trust's choice of volatility measure. The same smoke test confirmed that static "raw" mode flags all 17 honest nodes, as D2 predicts, and that the heterogeneous-noise and remove-slashed switches run.

5. **Slashing repeats every round a node stays below τ.** The penalty is applied again in each flagged round, so an attacker's stake shrinks geometrically to ≈ 0 by round 139 under both methods. This follows Algorithm 1 line 10 literally ("slash nodes where S < τ" in every round). See decision log P1-6.

---

## 6. Gaps filled during Phase 1 (added to the narrative.md decision log)

None of D1–D15 was changed. These choices fill gaps that D1–D15 do not cover:

| ID | Gap | Choice |
|---|---|---|
| P1-1 | Initial edge weights | w_ij,0 = 0 for both methods (paper is silent) |
| P1-2 | Ground-truth process | y_t drawn i.i.d. each round: 2000 + N(0, 5) |
| P1-3 | Random draw order | Per round: y_t first, then exactly N standard normals (one per node), whatever the attack state. An attacker's noise reuses its own draw. So for a given seed, honest reports are identical with or without an attack. |
| P1-4 | Who is "honest" when `attack_on` is False | Every node. The attacker list is empty, so the FPR denominator is N. |
| P1-5 | α during calibration in normalized mode | Calibration always uses raw σ for α, because σ_calm does not exist yet. μ barely depends on α, since an EWMA of a stationary series has the same mean. |
| P1-6 | Repeated slashing | Stake is slashed in every round the node is below τ, not only the first |
| P1-7 | `remove_slashed = True` | From the next round, a flagged node is excluded from σ_t, the MIS and the consensus. Its weights and trust are still computed, so its history is complete. Not used in Phase 1. |
| P1-8 | Calibration for other configurations | The flash-crash run (T = 120, no attackers) reuses K and θ from the default calibration (N = 20, T = 140). It is not recalibrated. |
| P1-9 | α for the static method | Computed and recorded (unused by the static update) so both methods log the same quantities |

---

## 7. Open questions for Phase 2

Questions 1–3 were settled after this report was written. The decisions are in the narrative.md decision log.

1. **Recovery metric (E3). Settled: report both.** We report recovery on the run-averaged curve, and per run (the mean over runs that recover, plus how many never recover).
2. **FPR (E2). Settled: the headline is D12a (ever flagged, rounds T_switch … T−1), with D12b always reported next to it.** Each flagged round slashes stake, so "ever flagged" measures how many honest nodes lost stake.
3. **Calibration per configuration (E5, E6). Settled: keep the N = 20 calibration for every N, |A| and T.** We recalibrate only when the honest noise model changes. A check gave K = 0.209 / 0.209 / 0.214 / 0.213 at N = 10 / 20 / 50 / 100, a spread of at most 2.4%.
4. **Seeds.** I propose seeds 0…R−1 for R Monte Carlo runs, the same seeds for both methods, and calibration seed 1000 throughout.
5. **Attacker-inflated σ (Surprise 4).** This becomes important in E4 (β sweep) and E6 (more attackers mean a larger σ_t and a smaller α). E6 in raw mode should show it: with |A| = 7, σ_t ≈ 1.43 and α ≈ 0.33.
