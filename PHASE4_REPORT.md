# Phase 4 report: the baseline on real IoT sensor data

Date: 2026-10-30. Status: done. `pytest` passes 61 tests: all 49 earlier tests (including the Phase 1 regression and Phase 2 equality tests) plus 12 new Phase 4 engine tests. All 1,800 attack and event runs completed at R = 30, plus the 6 deterministic I0 runs.

This phase tests the **paper's method as it stands** on real data. No method was changed and nothing was tuned: K, θ and σ_calm come only from the training window. Fixes that suggest themselves are listed as gaps in Section 5, not implemented.

All numbers are **mean [95% interval]** over 30 seeds (P2-5 statistics), unless a single deterministic run is stated. Three variants are compared, all with the same K, θ and σ_calm:

- **AEWMA-raw** (default)
- **AEWMA-norm** (σ normalized by σ_calm, i.e. A2)
- **Static** (mean mode)

---

## 0. Step 0: engineering (no change to existing results)

**Speed.**
- `dtd/mis.py` keeps the loop MIS as `greedy_mis_reference` and adds `greedy_mis_fast`. The fast version counts degrees with numpy and takes all nodes without live conflicts in one step. This is exact: such a node is always picked eventually and never changes another node's degree.
- The pairwise weight update was already vectorized (`np.subtract.outer`). Loop versions `update_aewma_weights_reference` and `update_static_sums_reference` were added as references.
- Two more loops got fast versions with the loops kept as references:
  - the consensus sub-matrix (`np.ix_`)
  - the D5 trust average (`average_weights_fast`). It sums with `np.cumsum` in the same order as the loop, so results are bit-identical rather than merely close.
- One switch, `ENGINE["fast"]` in `dtd/config.py`, selects fast (the default) or reference.
- Tests (`tests/test_phase4_engine.py`): fast and reference give identical weights, static sums, sub-matrices, MIS (including asymmetric matrices) and trust averages on 50 random inputs with N from 5 to 60.
- As an extra check, 148 Phase 3 rows rerun through the new engine are identical column by column. They cover default E2/E3, A8 (including the emptied network), A2 E6 and A5b E1.

**Time per run** (E1 setting, T = 140, mean of 3 seeds; `iot/benchmark_engine.py`, log in `results/phase4/logs/benchmark_engine.txt`):

| N | Before (loop reference) | After (fast) | Speed-up |
|---|---|---|---|
| 20 | 0.08 s | 0.021 s | 3.7× |
| 50 | 0.74 s | 0.04 s | 18–20× |
| 100 | 5.06 s | 0.08 s | 62–70× |

A real-data run (48 sensors × 2,016 rounds) takes about 0.5 s.

**Engine on external reports.**
- `run_engine(reports, available, params, method)` runs Algorithm 1 on a T × N report matrix.
- `run_simulation` now draws its reports in exactly the old order (P1-3: noise scales, then per round y_t followed by N normals) and then calls `run_engine`.
- Test: for seeds 0–4, both methods, with attack and with 5× volatility, `run_engine` on the generated matrix (fast mode) equals `run_simulation` in reference mode on every output. The same holds with `remove_slashed`.

**Missing data (P4-1).** Values are carried forward for up to 3 rounds. After that the node is absent:
- excluded from σ_t, the MIS and the consensus
- weights for its pairs are frozen
- its trust and stake are frozen, and it is never flagged

Tests cover the 3-round boundary, a node missing from the start, frozen weights, frozen trust and stake, and no flags while absent. With `available` all True the engine is unchanged (the equality test above).

---

## 1. Data

**Source.** Intel Berkeley Research Lab, https://db.csail.mit.edu/labdata/labdata.html, downloaded 2026-10-30 into `data/raw/` (which is git-ignored).

| File | Bytes | SHA-256 |
|---|---|---|
| `data.txt.gz` | 34,422,518 | `d99288c8f406ca6604d359ceaa0d8adfffa79e7095061a1e27dc4399f48c7225` |
| `mote_locs.txt` | 552 | `3865c0263110c24c40e3377690cecaa552e0575cf56cdb9f5f8bd17130b6bf04` |

**Cleaning** (`iot/prepare_data.py`; rows removed by each rule, applied in order):

| Rule | Temperature | Humidity (P4-7) |
|---|---|---|
| Rows read | 2,313,682 | 2,313,682 |
| Missing or unreadable values | 93,879 | 93,879 |
| moteid outside 1–54 | 9,719 | 9,719 |
| Value outside range (temperature [5, 50] °C; humidity [0, 100] %) | 400,683 | 289,176 |
| Voltage < 2.3 V | 23,395 | 102,948 |
| More than 5 units from the sensor's ±15-min rolling median | 28 | 371 |
| **Rows kept** | **1,785,978** | **1,817,589** |

Most out-of-range temperatures are failing-battery readings, for example 122 °C at 2.0 V.

**Rounds and window.**
- Readings are put into 5-minute rounds (the median of a sensor's cleaned readings in each clock-aligned bin).
- The 7-day span with the most sensors at ≥ 90% presence starts **2004-02-29 08:50** and ends **2004-03-07 08:45** (2,016 rounds).
- **48 sensors** qualify. This is more than the brief's "roughly 20–40", because early March is when the batteries were fresh. The selection rule was applied as written (P4-8, P4-9).
- Training window: days 1–2 (rounds 0–575). Evaluation window: days 3–7 (rounds 576–2015).
- Humidity uses the same window and sensors.
- Sensor list and positions: `data/prepared/DATA_NOTES.md`.

**Missing share.**
- 1.92% of node-rounds are missing in the window, for both variables.
- The longest gap is 70 rounds (5.8 h), and the median longest gap per sensor is 1 round.
- After 3-round carry-forward, **1.06%** of evaluation node-rounds are absent. This is the same in every experiment because attacks never change availability.

![data](results/phase4/figures/data_overview.png)

**Calibration on the training window** (P4-2; `iot/calibrate_real.py`; `results/phase4/summary/calibration.csv`):

| | μ = s | K | θ | λ | σ_calm (median σ_t) | Trust threshold K·ln(1/τ) | α in training (raw σ, median) |
|---|---|---|---|---|---|---|---|
| Temperature | 1.758 °C | 16.68 °C | 5.27 °C | 0.060 | 0.896 °C | 15.29 °C = **8.7 s** | 0.42 |
| Humidity | 3.870 % | 36.73 % | 11.61 % | 0.027 | 2.162 % | 33.66 % = **8.7 s** | 0.25 |

By construction (D1, τ = 0.4, target 0.9) the threshold is always ln(1/τ)/ln(1/0.9) = **8.7 μ**, as in the synthetic setting (≈ 9.5 σ_noise there).

**Honest pairwise offsets** (training window, mean |x_i − x_j| per pair; measured, not corrected):

| Variable | Pair min | Median | 95th pct | Max | Correlation with distance |
|---|---|---|---|---|---|
| Temperature (°C) | 0.18 | 1.29 | 2.54 | 4.52 | 0.52 |
| Humidity (%) | 0.39 | 2.96 | 6.07 | 10.18 | 0.46 |

The 5 most-disagreeing pairs:

| Variable | Pair | Mean \|diff\| | In units of s | Distance |
|---|---|---|---|---|
| Temperature | 21–50 | 4.52 °C | 2.57 s | 38.0 m |
| Temperature | 25–50 | 4.00 °C | 2.27 s | 44.7 m |
| Temperature | 23–50 | 3.97 °C | 2.26 s | 39.8 m |
| Temperature | 21–49 | 3.95 °C | 2.25 s | 37.0 m |
| Temperature | 22–50 | 3.91 °C | 2.22 s | 43.0 m |
| Humidity | 21–50 | 10.18 % | 2.63 s | 38.0 m |
| Humidity | 23–50 | 9.32 % | 2.41 s | 39.8 m |
| Humidity | 25–50 | 9.31 % | 2.41 s | 44.7 m |
| Humidity | 22–50 | 9.21 % | 2.38 s | 43.0 m |
| Humidity | 24–50 | 9.03 % | 2.33 s | 47.0 m |

- The extremes are always the same two groups: the warm, dry west wall (sensors 21–25, at x ≤ 6 m) and the cold, humid south-east corner (49–50).
- Persistent sensor offsets of ±2 °C exist, and the paper's model (identical honest nodes) has no place for them.
- All pairs: `honest_pair_offsets.csv`. Per sensor: `honest_sensor_offsets.csv`.

**Reference value (P4-3).** r_t is the median of all clean available readings in round t, computed before any injection. Consensus error = |ŷ_t − r_t|.

**Run counts.**

| Experiment | Runs | Compute |
|---|---|---|
| I0 | 6 | ~5 s |
| I1 | 630 | 378 s |
| I2 | 180 | 124 s |
| I3 | 360 | 239 s |
| I4 | 360 | 246 s |
| I5 | 270 | 178 s |
| **Total** | **1,806** | **≈ 19.5 min** |

The work ran as 5 parallel processes (6.5 min wall-clock). The pre-run estimate was 15 min, below the 45-min limit, so R stayed at 30.

---

## 2. Experiments

### I0. No attack, real data

| Variable | Method | FPR D12c (eval) | FPR D12a (eval) | FPR D12c (training) | Mean α | Mean σ_t | Mean \|C_t\| (of 48) | Consensus error |
|---|---|---|---|---|---|---|---|---|
| Temperature | AEWMA-raw | 0 | 0 | 0 | 0.378 | 1.51 °C | 43.1 (min 28) | 0.140 °C |
| Temperature | AEWMA-norm | 0 | 0 | 0 | 0.359 | 1.51 °C | 43.1 (min 28) | 0.145 °C |
| Temperature | Static | 0 | 0 | 0 | – | 1.51 °C | 47.2 (min 42) | 0.020 °C |
| Humidity | AEWMA-raw | 0 | 0 | 0 | 0.238 | 2.87 % | 44.5 (min 31) | 0.236 % |
| Humidity | AEWMA-norm | 0 | 0 | 0 | 0.374 | 2.87 % | 44.4 (min 29) | 0.246 % |
| Humidity | Static | 0 | 0 | 0 | – | 2.87 % | 47.5 (min 42) | 0.029 % |

![i0](results/phase4/figures/i0_timeline.png)

**Sensors closest to τ** (`i0_closest_to_tau.csv`):

| Variable | Method | Sensor | Min trust | Training offset |
|---|---|---|---|---|
| Temperature | AEWMA (both) | 25 | 0.453 | +1.5 °C |
| Temperature | AEWMA (both) | 21 | 0.458 | +2.0 °C |
| Temperature | AEWMA (both) | 24 | 0.471 | +1.3 °C |
| Temperature | Static | 21 (lowest) | 0.817 | +2.0 °C |
| Humidity | AEWMA (both) | 21 | 0.62–0.63 | −4.4 % |

- **No method flags any real sensor in normal operation,** in either variable or window.
- **Sensors 21–25 come closest to τ under AEWMA.** These are the west-wall sensors (x ≤ 6 m), whose afternoon peaks run 5–10 °C above the rest (see the data overview figure). Sensor 25's minimum trust of 0.453 leaves only 13% of headroom above τ.
- **The largest mean offset does not mean the lowest trust.** Sensor 50 has the largest mean offset (−1.8 °C, 2.5 °C mean disagreement), but its trust stays higher. AEWMA trust follows the *current* disagreement, so a sensor with large daily swings comes closer to τ than one with a large but constant offset.

**Mechanism.**
- Honest disagreement on real data is mostly persistent offsets and daily gradients. K is calibrated on that total level, so per-round fluctuations are small next to the threshold (pair weights ≈ 1.3 °C vs 15.3 °C). That is why the synthetic 86% FPR at 5× has no counterpart here.
- **σ_t has a strong daily cycle,** from 0.5 °C at night to 4.6 °C in the afternoon. α follows it inversely (0.14–0.55).
- **Every afternoon the AEWMA consensus set shrinks from 48 to as few as 28** as the fixed θ = 5.3 °C is crossed. Static's averaged weights hardly react (minimum 42).
- **Raw and normalized σ give nearly the same α for temperature,** because σ_calm = 0.90 ≈ 1 °C. For humidity they differ (0.24 vs 0.37) only because humidity's unit is a different size.
- **Static has a much lower consensus error** (0.020 vs 0.140 °C) because its C_t is almost all sensors. Its median is therefore almost exactly the reference median. This metric favours a large C_t by construction (P4-3).

### I1. Constant bias (whitewashing: attackers are honest before the start)

Temperature, |A| = 3. s = 1.758 °C. Detection rate and TtD (D9 means include censored "never detected" values, so they mostly reflect the start round when detection is rare):

| δ/s (°C) | AEWMA-raw: detected / TtD of detected | AEWMA-norm: detected / TtD of detected | Static: detected / TtD of detected | Attackers inside C_t (raw / norm / static, % of attack rounds) | α during the attack (raw) | σ_t during the attack |
|---|---|---|---|---|---|---|
| 2 (3.5 °C) | 6.7% [1.8, 11.5] / 109 rounds | 6.7% / 110 | **0%** | 84.6 / 84.5 / 100 | 0.336 | 1.56 °C |
| 5 (8.8 °C) | 21.1% [10.0, 32.2] / 111 | 21.1% / 131 | **0%** | 0.7 / 0.7 / 87.6 | 0.229 | 2.57 |
| 10 (17.6 °C) | 100% / **15.9 [13.3, 18.5] rounds = 79 min** | 100% / 16.9 [14.5, 19.4] | **0%** | 0.14 / 0.15 / 39.0 | 0.146 | 4.53 |
| 20 (35.2 °C) | 100% / **6.7 [6.5, 6.9] = 33 min** | 100% / 7.2 [7.0, 7.4] | 50% [32, 68] / **689 [657, 721] rounds = 57 h** | 0.11 / 0.11 / 15.3 | 0.083 | 8.67 |
| 50 (87.9 °C) | 100% / **5.2 [5.0, 5.5] = 26 min** | 100% / 5.8 [5.6, 5.9] | 97.8% [93, 100] / 234 [219, 249] = 19.5 h | 0.09 / 0.10 / 5.5 | 0.036 | 21.3 |

Humidity (s = 3.870 %):

| δ/s (%) | AEWMA-raw | AEWMA-norm | Static |
|---|---|---|---|
| 5 (19.4 %) | 0% detected | 0% detected | 0% detected |
| 20 (77.4 %) | 100%, TtD **13.6 [13.4, 13.8]** (α 0.040) | 100%, TtD **6.9 [6.8, 7.0]** (α 0.082) | 46.7%, TtD 709 |

Honest FPR (D12c and D12a) and honest stake lost are **0 in every I1 configuration**.

![i1](results/phase4/figures/i1_detection_vs_delta.png)
![inertia](results/phase4/figures/i1_static_inertia.png)

**Static TtD against the start round** (`i1_static_inertia.csv`):

| δ | Correlation | Slope | Note |
|---|---|---|---|
| 20 s | 0.77 | 0.53 rounds of TtD per round of later start | runs with all attackers detected; 15 of 30 runs |
| 50 s | 0.97 | 0.17 | 29 of 30 runs |
| AEWMA (all δ) | 0.0–0.6 | ≤ 0.0016 | flat |

- **Detection floor.**
  - Nothing below about 8.7 s is reliably detected (the D1 threshold).
  - The few sub-floor detections (6.7% at 2 s, 21% at 5 s) are all on sensors 21–32, whose natural offset is already positive (mean +1.6 °C at 2 s, against −0.1 °C for undetected attackers). The +δ bias stacks on the offset during warm afternoons.
  - A positive bias on a cold sensor (49, 50) moves it *toward* the median.
  - So below the floor, *which* sensor is the attacker matters more than how large δ is.
- **Attackers lower α.**
  - With raw σ in °C, the attackers' own deviation dominates σ_t (1.6 → 21 °C), so α falls from 0.38 to 0.036.
  - AEWMA's TtD is therefore 5–16 rounds, not the synthetic 1. For large δ it levels off near a constant number of rounds, roughly K·ln(1/τ) · β·√(p(1−p)) / α_base ≈ 4.6 rounds for p = 3/48. This is an approximation; we observe 5.2.
  - That constant is measured in data units. Humidity's larger units give TtD 13.6 (raw) against 6.9 (normalized) at the same δ/s.
- **Static inertia.**
  - Static detects a bias only after its long-run mean weight crosses 8.7 s, which takes roughly t₀ · 8.7/(δ/s − 8.7) rounds for t₀ rounds of honest history.
  - That is 0 detections at 10 s (impossible within the run), 57 h at 20 s and 19.5 h at 50 s.
  - TtD grows with the start round: the later the attack, the longer the history to overcome. This is the reputation inertia the paper describes, measured on real data.
  - The same formula gives 6.85 rounds for the synthetic E1 setting (observed 6.67).

### I2. Slow drift (|A| = 3, temperature)

| Ramp | Method | Detected | TtD of detected | Bias at first detection |
|---|---|---|---|---|
| 20 s after 12 h (0.24 °C per 5 min) | AEWMA-raw | 100% | 66.9 [64.5, 69.3] rounds = 5.6 h | **9.15 s [8.82, 9.48] = 16.1 °C** |
| | AEWMA-norm | 100% | 67.4 | 9.22 s = 16.2 °C |
| | Static | 82.2% [68.7, 95.8] | 426 = 35.5 h | **59.1 s = 104 °C** |
| 20 s after 48 h (0.061 °C per 5 min) | AEWMA-raw | 100% | 240.7 [228, 253] = 20.1 h | **8.32 s [7.88, 8.77] = 14.6 °C** |
| | AEWMA-norm | 100% | 241.0 | 8.33 s = 14.6 °C |
| | Static | 32.2% [15.8, 48.6] | 938 = 78 h | 32.5 s = 57 °C |

The attacker is inside C_t in this share of attack rounds:

| Ramp | AEWMA-raw | Static |
|---|---|---|
| 12 h | 3.2% | 26.8% |
| 48 h | 11.5% | 59.7% |

![i2](results/phase4/figures/i2_bias_at_detection.png)

- **AEWMA catches a drift at the floor itself.** A drift is caught exactly when the bias reaches the D1 threshold (8.3–9.2 s ≈ 8.7 s). Before that, the drifting sensor is trusted for 5.6 h (fast ramp) or 20 h (slow ramp).
- **The slow ramp is caught slightly *below* the floor.** The bias is smaller, but more afternoon peaks fall inside the ramp, and they add to the deviation.
- **Static is far worse.** It needs the bias to exceed the floor long enough to shift its all-time mean. It detects only a third of slow drifts within the run, and only after the bias reaches 57 °C.

### I3. On-off (δ = 10 s = 17.6 °C, |A| = 3, temperature)

| (k on, m off) | Method | Attackers ever detected | On-rounds below τ | On-rounds inside C_t | Consensus error on / off | Attacker stake lost |
|---|---|---|---|---|---|---|
| (1, 1) | AEWMA-raw | 23.3% [12.4, 34.3] | 1.0% [0.4, 1.5] | 4.8% | 0.118 / 0.105 °C | 22.7% |
| | AEWMA-norm | 22.2% | 0.9% | 10.5% | 0.121 / 0.106 | 21.7% |
| | Static | 0% | 0% | 64.8% [55.9, 73.7] | 0.086 / 0.033 | 0% |
| (1, 3) | AEWMA-raw | 6.7% | 0.2% | **55.7%** | 0.132 / 0.100 | 6.7% |
| | AEWMA-norm | 6.7% | 0.2% | 59.4% | 0.133 / 0.101 | 6.7% |
| | Static | 0% | 0% | 92.9% | 0.100 / 0.021 | 0% |
| (3, 3) | AEWMA-raw | 22.2% | 1.0% | 14.3% | 0.122 / 0.107 | 22.2% |
| | AEWMA-norm | 22.2% | 0.9% | 15.6% | 0.123 / 0.107 | 22.2% |
| | Static | 0% | 0% | 64.7% | 0.086 / 0.033 | 0% |
| (1, 10) | AEWMA-raw | 1.1% | 0.01% | **70.0%** | 0.135 / 0.094 | 0.7% |
| | AEWMA-norm | 0% | 0% | 73.2% | 0.135 / 0.096 | 0% |
| | Static | 0% | 0% | 98.1% | 0.102 / 0.016 | 0% |

![i3](results/phase4/figures/i3_on_off.png)

- **Yes: an on-off attacker stays trusted while lying part of the time.**
  - No method catches it in more than about 1% of its "on" rounds.
  - With a duty cycle of 25% or less (1, 3) and (1, 10), it is almost never detected and sits inside the consensus set in 56–70% of its lying rounds under AEWMA, and 93–98% under static.
- **Why.** With α ≈ 0.28–0.38, the AEWMA weight averages over the cycle, and its level is roughly duty × δ = 2.5–5 s, below the 8.7 s floor. The ≈ 22% "ever detected" at 50% duty matches I1's 21% at 5 s (same effective bias), on the same warm-offset sensors.
- **Little damage to the consensus value.** With 3 liars among about 45 trusted sensors, the median moves only 0.01–0.08 °C. That matters for value integrity but not for the oracle's reported value.

### I4. Collusion (δ = 10 s, temperature)

| \|A\| | AEWMA-raw TtD (all detected) | AEWMA-norm TtD | Static detected | α during the attack (raw) | Attackers inside C_t (AEWMA-raw / static, % of rounds) | Consensus error during the attack (AEWMA-raw / static) | Mean \|C_t\| (AEWMA-raw) |
|---|---|---|---|---|---|---|---|
| 3 | 15.9 [13.3, 18.5] | 16.9 | 0% | 0.146 | 0.14 / 39.0 | 0.121 / 0.071 °C | 41.7 |
| 5 | 18.8 [16.9, 20.7] | 20.5 | 0% | 0.123 | 0.25 / 46.5 | 0.131 / 0.116 | 40.8 |
| 8 | 21.5 [19.0, 24.0] | 23.5 | 0% | 0.104 | 0.30 / 48.5 | 0.141 / 0.187 | 39.2 |
| 16 (⌊N/3⌋) | **25.2 [23.6, 26.9]** | 27.5 | 0% | 0.085 | 0.51 / **61.2** | 0.163 / **0.643 [0.49, 0.80]** | 36.2 |

Honest FPR and honest stake lost are 0 in every configuration.

- **The paper's |A| trend appears here under raw σ.** More colluders raise σ_t (4.5 → 8.4 °C) and lower α (0.146 → 0.085), so AEWMA's TtD rises 59% from |A| = 3 to 16. In the synthetic setting this trend appeared only with normalized σ (A2). On real data raw σ is already large, because it is measured in °C rather than in 0.02-unit noise.
- **AEWMA keeps colluders out of C_t** (≤ 0.5% of rounds), even at a third of the network.
- **Static never detects a 10 s bias within the run** (I1 inertia), so its consensus set keeps colluders in 39–61% of rounds. At |A| = 16 that moves its consensus value 9× further from the reference (0.64 °C vs 0.07 °C).

### I5. Volatility events on real data (no attackers)

Event start is uniform over evaluation days 2–4. "After" is the 12 h (144 rounds) after the event. Baselines are the same rounds in the same method's event-free run (P4-12).

| Event | Method | FPR D12c during | Sensors flagged at least once (event + 12 h) | Honest stake lost (event + 12 h) | Largest drop in mean trust vs no event | Recovery (rounds after the event) | \|C_t\| during | α during | Consensus error during (event / no event) |
|---|---|---|---|---|---|---|---|---|---|
| (a) common mode, +3 s (5.3 °C), 2 h | AEWMA-raw | 0 | 0 | 0 | 0.003 | 1.1 | 44.2 | 0.41 | 5.14 / 0.14 °C |
| | AEWMA-norm | 0 | 0 | 0 | 0.002 | 1.0 | 44.2 | 0.39 | 5.13 / 0.15 |
| | Static | 0 | 0 | 0 | 0.000 | 1.0 | 47.6 | 0.41 | 5.28 / 0.02 |
| (b) spatial gradient, g = 20 s (35 °C), 2 h | AEWMA-raw | **2.33 [1.59, 3.07]** | **10.6% [7.8, 13.3]** | **9.6% [6.9, 12.3]** | 0.252 | 9.0 [7.3, 10.7] | **20.1** | 0.085 | 16.0 / 0.14 |
| | AEWMA-norm | 1.77 [1.17, 2.36] | 9.4% | 8.4% | 0.246 | 9.4 | 20.8 | 0.077 | 15.8 / 0.15 |
| | Static | 0 | 0 | 0 | 0.008 | 1.6 | 47.4 | 0.085 | 16.0 / 0.02 |
| (c) noise burst, N(0, (5 s)²), 1 h | AEWMA-raw | 0 | 0 | 0 | 0.226 | 8.3 [6.7, 9.8] | **21.6** | 0.082 | **2.36** / 0.14 |
| | AEWMA-norm | 0 | 0 | 0 | 0.216 | 8.8 | 23.5 | 0.075 | 2.14 / 0.14 |
| | Static | 0 | 0 | 0 | 0.004 | 1.0 | 47.5 | 0.082 | **1.39** / 0.02 |

In every case the false flags stop when the event ends (FPR after ≤ 0.008%), and every run recovers.

![i5](results/phase4/figures/i5_events.png)

- **(a) Sanity check passes.** A common shift leaves pairwise differences unchanged, so nothing happens. The tiny AEWMA trust gap (0.003) comes from carried-forward values. Sensors missing at the event's edges keep a stale, unshifted value for up to 3 rounds (P4-1). The consensus "error" of 5.3 °C is exactly the shift, because r_t is the event-free median by definition (P4-3).
- **(b) A real spatial event looks like an attack to AEWMA.**
  - Sensors near the hot spot are shifted by up to 35 °C, far above the 15.3 °C threshold, so about 10% of honest sensors are flagged and lose 9.6% of their stake.
  - This happens even though α falls to 0.085. That is the paper's intended volatility response, and it is not enough because the shift lasts 24 rounds.
  - The consensus set halves (48 → 20).
  - Static's averaged history absorbs a 2-hour event completely.
- **(c) A noise burst causes no flags, but a deep trust dip.**
  - Mean trust falls by 0.23, and the consensus set halves.
  - The smaller C_t makes AEWMA's consensus value 70% less accurate than static's (2.36 vs 1.39 °C).
  - Recovery takes 8–9 rounds (40–45 min).

---

## 3. Carry-over table

| # | Finding (synthetic) | Synthetic result | IoT result | Carries over? | Why |
|---|---|---|---|---|---|
| S1 | AEWMA detects whitewashing faster than static | TtD 1 vs 6.7 (δ = 3 = 136 μ) | 10 s: 16 rounds vs never; 20 s: 6.7 rounds (33 min) vs 57 h (50% detected); 50 s: 5.2 vs 234 rounds | **Yes, stronger** | Static's inertia grows with history length (1,000+ rounds here vs 100) |
| S2 | Static never recovers after a flash crash | 0 of 30 recover, 50× for 11 rounds | Static is barely affected by 1–2 h events (trust drop ≤ 0.008, recovers within 2 rounds) | **No** | A 12–24-round event is small next to static's long-run mean. The synthetic crash was 50× the calm level relative to a 75-round history |
| S3 | Recovery speed vs honest stake lost trade off | default 5.2 rounds / 100% lost | AEWMA: gradient 9.0 rounds / 9.6% lost; noise burst 8.3 rounds / 0%. Static: no dip, no loss | **Partly** | AEWMA still pays the cost, and only when the event exceeds the threshold. Static pays nothing for short events, so there is no trade-off to make |
| S4 | Attacks below K·ln(1/τ) are never detected; Theorem 2 lacks this precondition | δ ≤ 0.1 (≤ 5 σ_noise): never | 2 s: 6.7%, 5 s: 21% (only on positively offset sensors); drift caught exactly at 8.3–9.2 s; on-off with duty × δ < 8.7 s evades | **Yes** | Same D1 arithmetic (threshold = 8.7 μ). Persistent offsets add or subtract from the bias, so the floor is not sharp |
| S5 | AEWMA's 5× FPR is reading-dependent (86% literal) | 86% D12a at 5× (raw σ, std γ) | 0% in normal operation (σ_t swings 9× daily); 0% in a noise burst; 2.3% D12c / 10.6% of sensors in a gradient event | **Partly** | Real honest disagreement is mostly persistent offsets, which are built into K, so per-round fluctuations are small next to the threshold. False flags appear only for spatially structured events above the threshold |
| S6 | TtD trends (with β, \|A\|) appear only with normalized σ | 1.0 flat with raw σ; 4.95 → 6.00 with normalized | Raw σ: TtD 15.9 → 25.2 rounds for \|A\| 3 → 16, and it depends on δ | **No (reverses)** | The raw/normalized distinction is a units question. In °C, raw σ is already large (σ_calm ≈ 0.9), so raw ≈ normalized |
| S7 | Static TtD is set by the scale of K (9.0 with the authors' K) | 3 / 6.7 / 15 for targets 0.8 / 0.9 / 0.95 | Hours to days; grows with the start round (slope 0.17–0.53) | **Partly** | Still set by threshold ÷ δ, but also by history length, which the synthetic setup held fixed at T_switch = 100 |
| S8 | The MIS consensus set protects honest nodes during attacks | Without it, 100% flagged | Honest FPR 0 in all 1,530 attack runs (\|A\| up to 16) | **Yes**, with a caveat | Undetected attackers stay inside C_t: static 39–100% of attack rounds, AEWMA 85% at 2 s and 56–70% of on-rounds in on-off. Static's consensus error is 9× at \|A\| = 16 |
| G1 | σ_t includes the attackers, so they control α | α 0.40 → 0.014 (normalized), TtD 1 → 5 | Raw σ: α 0.38 → 0.036 at 50 s; TtD 5–16 rounds; rises with \|A\| | **Yes, stronger** | In real units the attackers' deviation dominates σ_t even without normalization |
| G2 | K and θ are fixed in calm-condition units while disagreement scales with volatility | MIS 6.1 at 5× | Daily σ_t cycle 0.5–4.6 °C; AEWMA's C_t shrinks from 48 to 28 every afternoon; to 20 in events | **Yes** | θ = 5.3 °C is crossed by normal afternoon gradients |
| G3 | Fast recovery costs honest stake | 72–100% lost | 9.6% lost in a gradient event; 0 otherwise | **Partly** | Real 2-hour events are milder relative to K than a 50× crash |
| G4 | Detection floor; small persistent biases are invisible | δ ≤ 0.1 never | 2 s (3.5 °C) bias: 93% never detected; slow drift trusted for 20 h; low-duty on-off never | **Yes** | Same as S4 |
| G5 | A fixed θ breaks up the consensus set and degrades consensus accuracy | MIS 6.1, error 0.044 vs 0.022 | Noise burst: \|C_t\| 21.6, consensus error 2.36 vs static 1.39 °C | **Yes** | Same mechanism |

---

## 4. New IoT-specific problems

These are things the synthetic oracle setting could not show.

1. **Persistent sensor offsets decide who gets caught.**
   - Honest sensors differ by up to 4.5 °C on average (2.6 s) for a whole week, and the differences follow the room layout (correlation 0.52 with distance).
   - Below the floor, detection depends on the sign and size of the attacker's own offset: every sub-floor detection was on a warm-side sensor.
   - An honest warm-side sensor already comes within 13% of τ in normal operation (sensor 25, minimum trust 0.453).
   - The paper's model assumes identical honest noise, which is what the synthetic setting gave.
2. **Daily cycles.**
   - σ_t varies 9× within a day.
   - α swings between 0.14 and 0.55 with no attacker present.
   - AEWMA's consensus set shrinks to 28 of 48 every afternoon.
   - Mean honest trust dips to 0.80 at the same times.
   - The calibration window (two days) contains both regimes, and σ_calm = median σ_t mixes night and day.
3. **The raw-σ α depends on the unit of measurement.**
   - β is in units of 1/σ, so the same method behaves differently in °C, %, or (by arithmetic) °F.
   - Humidity: raw α 0.24 vs normalized 0.37; TtD at 20 s is 13.6 vs 6.9 rounds.
   - Temperature: raw ≈ normalized only because σ_calm happens to be ≈ 1 °C.
   - For large attacks, AEWMA's TtD levels off at a number of rounds proportional to the threshold *in data units* (I1).
4. **Missing data.**
   - Small here: 1.06% of node-rounds absent after carry-forward; the longest gap is 5.8 h.
   - Carry-forward can produce false disagreement. Stale values break the common-mode invariance slightly (trust drop 0.003).
   - Not tested: long outages, or attackers who drop out on purpose. Trust is frozen while a node is absent (P4-1), so an attacker could go silent while its weights are high and return later.
5. **Drift stays under the floor for hours to days.**
   - A drift reaching 20 s over 48 h is trusted for 20 h, until it has injected 14.6 °C.
   - Static misses two-thirds of such drifts within the 1–4 days left in the run.
6. **Intermittent lying is cheap.** An on-off attacker with a duty cycle of 25% or less and δ = 10 s is essentially never flagged, and sits in the consensus set for 56–98% of its lying rounds.
7. **Real physical events and attacks look the same.** A localized warm spot (gradient event) flags about 10% of honest sensors and costs them 9.6% of their stake. The baseline cannot tell a real local event from a faulty or malicious sensor, because both are "disagreement with the consensus set".
8. **Detection is gated by a large absolute threshold.**
   - The floor is 15.3 °C (temperature) and 33.7 % (humidity).
   - Every attack the baseline detects reliably is larger than what a simple plausibility check (a range or rate-of-change rule) would catch.
   - Realistic subtle attacks of a few °C go unnoticed: a 3.5 °C bias is missed 93% of the time.
9. **Static lets colluders into the consensus.** Static detects nothing below about 20 s within days, so colluders stay inside C_t and pull the consensus value (0.64 °C off at |A| = N/3).
10. **The consensus-error metric favours large consensus sets.** The reference is the median of all sensors (P4-3), so static's near-complete C_t scores well by construction. This should be kept in mind when comparing methods on consensus error.

---

## 5. Gaps for VAD-Trust (updated with real-data evidence)

These are gaps only. No solutions are proposed.

1. **A volatility signal that attackers cannot inflate and that does not depend on units.**
   - With raw σ in °C, three attackers drive α from 0.38 to 0.036, slowing detection 5–16×. TtD rises with the number of colluders (15.9 → 25.2 rounds).
   - The same method gives TtD 13.6 or 6.9 depending only on the unit and σ mode (humidity).
2. **Persistent per-sensor offsets.**
   - The baseline measures all disagreement against one network-wide scale (K, θ).
   - Honest offsets of up to 2.6 s bring honest sensors to within 13% of τ.
   - Below the floor they decide which attackers are caught (I1, I3).
3. **The detection floor.**
   - Biases below about 8.7 μ (15 °C here) are invisible apart from offset-assisted exceptions.
   - Drifts are caught only once they cross it (5.6–20 h later).
   - On-off attacks whose average stays below it are never caught.
4. **Telling physical events from attacks.** A spatially coherent 2-hour event flags about 10% of honest sensors (9.6% stake lost), while static, which ignores short events, is blind to sub-day attacks.
5. **Time-of-day structure.** K, θ and σ_calm are single numbers, but σ_t has a 9× daily range. The consensus set breaks up every afternoon (48 → 28), and during events (→ 20). This degrades consensus accuracy (noise burst: 2.36 vs 1.39 °C).
6. **Static's inertia grows with deployment age.** Static's TtD grows with the amount of honest history (slope 0.17–0.53 rounds per round of earlier honest operation). This is the paper's motivating weakness, now quantified on real data. It means the static baseline gets worse the longer a sensor network runs.

---

## 6. Open questions for Phase 5

1. **Which baseline to freeze.** AEWMA-raw and AEWMA-norm are statistically close on temperature (σ_calm ≈ 1 °C) but differ on humidity. Freeze both plus static, or pick one and state the units?
2. **The floor is a consequence of D1 (trust target 0.9).** Should VAD-Trust be compared at the same calibration rule, so that any floor improvement is not just a different K (Phase 3 A5a showed K moves both the floor and static's TtD)?
3. **One window, one building.** All results come from a single 7-day window of one lab. Are the daily-cycle and offset findings stable across other windows (for example, later in March, when more motes fail and missing data grows)?
4. **Negative biases were not tested.** Offsets make the sign of the bias matter (a +bias hides on cold sensors). A −δ experiment would confirm the asymmetry.
5. **Humidity was used only in I0 and I1.** Whether the drift, on-off and event results carry over to humidity is untested.
6. **Should a real physical event count as a false positive?** I5 treats every flag during a no-attack event as false. Whether a sensor reading a real local hot spot "should" lose trust is a design question for VAD-Trust's objectives.
7. **A consensus-error reference that does not favour large C_t** (Section 4.10) would make comparisons between methods fairer.
8. **"I6".** The brief's "Runs and seeds" section mentions I6, but no I6 is defined. Nothing was run under that name (P4-14).

---

## Decisions made in this phase (also in narrative.md)

P4-1 to P4-15 are listed in the narrative.md decision log. The ones that affect numbers most:

- **P4-1:** missing data (3-round carry-forward, then absent; removed nodes under `remove_slashed` keep updating as before)
- **P4-4:** static mean over co-present rounds only
- **P4-10:** honest stake lost is measured relative to the stake held at the start of the evaluation window; D12c excludes absent node-rounds
- **P4-12:** I5 recovery is measured against the same method's event-free run (within 0.01 mean trust), not against a pre-event level

## Files

- **Code:** `iot/prepare_data.py`, `calibrate_real.py`, `attacks.py`, `experiments.py`, `summarize.py`, `make_figures.py`, `run_all.py`, `benchmark_engine.py`; engine changes in `dtd/`; tests in `tests/test_phase4_engine.py`
- **Data:** `data/prepared/temperature.npz`, `humidity.npz`, `DATA_NOTES.md`
- **Results:** `results/phase4/raw/` (i0_no_attack, i0_sensors, i0_curves, i1_bias … i5_events), `results/phase4/summary/` (calibration, honest offsets, per-experiment long summaries, key_i*.csv, i0_summary, i0_closest_to_tau, i1_static_inertia, run_counts), `results/phase4/figures/` (7 figures), `results/phase4/logs/`
- **Reproduce:** `.venv/bin/python iot/run_all.py`. It skips data preparation if the prepared files exist, and resumes any experiment rows already written.
