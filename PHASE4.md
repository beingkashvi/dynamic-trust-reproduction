# Phase 4 brief for Claude Code: The baseline on real IoT sensor data

## Before you start

1. Read `narrative.md` in full, especially Section 14 (Findings so far) and the decision log. Then read `PHASE3_REPORT.md` Sections 5–7.
2. Follow narrative.md Section 10 (code style) strictly.
3. Reuse `dtd/`. Phase 4 adds a data layer and an attack layer; it does not change the method.
4. Defaults D1–D15, P1–P3 stay as they are for the synthetic experiments. New decisions for the IoT setting get IDs P4-1, P4-2, …
5. This phase tests the **paper's method (the baseline)** on IoT data. Do not add any fix or new method. VAD-Trust is Kashvi's design and comes after Phase 5. If you see an obvious fix, write it in the report as a gap, not as code.
6. If anything in this brief conflicts with the code, or the data looks very different from what's described here, stop and ask me.

## Goal of Phase 4

Answer two questions:
1. On real sensor data with IoT-style attacks, how do the three baseline variants behave: AEWMA with raw σ (default), AEWMA with normalized σ (A2), and static in mean mode?
2. Which Phase 3 findings carry over from the synthetic oracle setting to IoT, and which new problems appear?

## Step 0: engineering (no change to existing results)

1. **Speed.** Add numpy-vectorized versions of the pairwise weight update and the greedy MIS degree counting. Keep the loop versions as reference functions. Add tests showing the fast and reference versions give identical weights and identical MIS on 50 random inputs, with N between 5 and 60. Use the fast versions by default only once all tests pass, including the Phase 1 regression test and the Phase 2 equality test. Report the time per run at N = 20, 50 and 100, before and after.
2. **Engine on external reports.** Add `run_engine(reports, available, params, method)`. `reports` is a T × N float array and `available` is a T × N bool array. It returns the same output dict as `run_simulation`. Add a test: feed it the report matrix that `run_simulation` generates for seeds 0–4, and check all outputs are identical. `run_simulation` must keep its exact random-draw order (P1-3).
3. **Missing data** (P4-1). If node i has no reading in round t:
   - Carry its last value forward for up to 3 rounds.
   - After that, the node is absent: it is excluded from σ_t, the MIS and the consensus; weight updates for its pairs are skipped (weights stay frozen); its trust stays at its last value; and it is never flagged while absent.
   - Report the share of absent node-rounds for every experiment.
   - With `available` all True, behaviour must equal the current engine (covered by the test in item 2).

## Data: Intel Berkeley Research Lab

Source: https://db.csail.mit.edu/labdata/labdata.html
- `data.txt.gz` (34 MB): columns are date, time, epoch, moteid, temperature (°C), humidity (%), light (lux), voltage (V)
- `mote_locs.txt`: moteid, x, y (metres)
- 54 sensors, one reading about every 31 s, 28 Feb – 5 Apr 2004. The site warns about missing epochs, truncated motes, and no quality guarantees.

If the download fails, stop and tell me. Do not switch to a synthetic substitute without asking.

Write `iot/prepare_data.py`, which:
1. Downloads both files into `data/raw/` (add `data/raw/` to .gitignore) and records their SHA-256 hashes in the report.
2. Cleans temperature:
   - drop rows with missing values, moteid outside 1–54, temperature outside [5, 50] °C, or voltage below 2.3 V
   - then drop, per sensor, any reading more than 5 °C away from that sensor's rolling median over the surrounding 30 minutes
   - Report how many rows each rule removed.
3. Resamples to **5-minute rounds**: the median of a sensor's cleaned readings in each bin, or missing if there are none.
4. Chooses a window and sensors automatically:
   - Find the contiguous 7-day span where the most sensors have at least 90% of rounds present.
   - Keep those sensors (expect roughly 20–40). Log which ones, and their positions.
   - Days 1–2 are the **training window** (used only for calibration). Days 3–7 are the **evaluation window**.
5. Saves `data/prepared/temperature.npz` (reports, available, round timestamps, sensor ids, positions). Also writes `data/prepared/DATA_NOTES.md` with the window dates, sensor count, missing share, and basic statistics.
6. Does the same for humidity, as a second variable used in I0 and I1 only.

### Calibration on real data (P4-2)

There is no "calm" period in real data. Use the training window:
- Run AEWMA (raw σ) with no attack.
- μ = the mean of all pairwise weights over the second half of the training window, among sensors present.
- K = μ / (−ln 0.9), θ = 3μ, λ = 1/K, as in D1/D4/D10.
- σ_calm = the **median** of σ_t over the training window (P4-2; median because real σ_t has daily cycles and spikes).
- **s = μ** is the unit for attack sizes.
- Calibrate temperature and humidity separately. Print K, θ, σ_calm and s.
- Also report the spread of honest pairwise disagreement: for each pair, the mean |x_i − x_j| over the training window. List the 5 most-disagreeing pairs with their distance in metres. Real sensors have persistent offsets, which the paper's model ignores. **Measure this; do not correct it.**

### Reference value (P4-3)

The ground truth is unknown. In each round the reference r_t = the median of all **clean** available sensor readings, computed before any attack is injected. Consensus error = |ŷ_t − r_t|.

## Methods compared (all with the same K, θ and σ_calm)

| Label | Settings |
|---|---|
| AEWMA-raw | method "aewma", sigma_mode "raw" (default) |
| AEWMA-norm | method "aewma", sigma_mode "normalized" (A2) |
| Static | method "static", static_mode "mean" (default) |

## Attack layer

Write `iot/attacks.py`. It takes the clean reports, a list of attacker ids, a start round and an attack spec, and returns modified reports. Attackers' honest-period readings are their real readings. Attacks start inside the evaluation window, and an attack only changes a reading the sensor actually reported.

- **bias**: add δ from the start round on
- **drift**: add r × (t − start), with r ≥ 0
- **on_off**: add δ for k rounds, then nothing for m rounds, repeating
- **collusion**: every attacker uses the same bias δ (the same as bias with |A| > 1; kept as a separate label for reporting)

Attack sizes are always given in units of s (P4-2). Report results in units of s, and also in °C or %.

## Runs and seeds

- For I1–I4 and I6, a seed picks which sensors are attackers (uniformly from the selected sensors) and the start round (uniformly within evaluation days 2–4, so there are at least 24 h before and after). R = 30 seeds (0–29), with the same seeds for all three methods.
- I0 is deterministic (one run per method).
- Each run covers the training window plus the evaluation window. Metrics are computed on the evaluation window only.
- Estimate the total runtime first. If it's over 45 minutes, tell me before running everything and propose lower R. Never change R silently.

## Metrics (in every row)

- Detection rate: the share of attackers ever below τ after the attack starts
- TtD (D9), in rounds and in minutes; never detected = rounds remaining until the end
- FPR D12c (the per-round rate, **headline for IoT**), plus D12a over the evaluation window
- Honest stake lost (%)
- Mean consensus error; MIS purity (rounds with an attacker inside C_t ÷ attack rounds)
- Mean α, σ_t and MIS size; the share of absent node-rounds

## Experiments

| ID | What | Settings | Main question |
|---|---|---|---|
| I0 | No attack, real data | temperature and humidity, all three methods | Do the methods wrongly flag real honest sensors in normal operation? Plot σ_t, α, mean honest trust and MIS size over time, with day/night shading. Name any sensor that is flagged often, and check it against its pairwise offsets and its position. |
| I1 | Constant bias (includes whitewashing: attackers are honest before the start) | δ/s ∈ {2, 5, 10, 20, 50}, \|A\| = 3, temperature; humidity at δ/s ∈ {5, 20} only | Where is the detection floor on real data? Does static's TtD grow with the start round (inertia)? Plot static TtD against the start round. |
| I2 | Slow drift | r chosen so the bias reaches 20s after 12 h, and after 48 h; \|A\| = 3 | How large is the bias (in units of s) when the attacker is first detected? |
| I3 | On-off | δ = 10s; (k, m) ∈ {(1, 1), (1, 3), (3, 3), (1, 10)}; \|A\| = 3 | Can an attacker stay trusted while lying part of the time? Report the share of "on" rounds in which the attacker is below τ, the share of "on" rounds in which it is inside C_t, consensus error during "on" rounds, and the attacker's stake lost. |
| I4 | Collusion | δ = 10s; \|A\| ∈ {3, 5, 8, ⌊N/3⌋} | MIS purity and consensus error as colluders approach a third of the network |
| I5 | Volatility events on real data (IoT flash crash) | (a) common mode: all sensors +3s for 2 h; (b) spatial gradient: each sensor +g · (1 − d/d_max) for 2 h, where d is its distance to a random point and g = 20s; (c) noise burst: extra N(0, (5s)²) noise on every sensor for 1 h. No attackers. R = 30 seeds over event time and location. | False flags and honest stake lost during and after the event; recovery rounds. (a) is a sanity check, because pairwise differences don't change, so nothing should happen. |

## Outputs

```
iot/
  prepare_data.py  attacks.py  calibrate_real.py  experiments.py  summarize.py  make_figures.py  run_all.py
data/prepared/      temperature.npz  humidity.npz  DATA_NOTES.md
results/phase4/     raw/  summary/  figures/
PHASE4_REPORT.md
```

Figures (keep them few):
- `data_overview.png`: the selected sensors' temperature over the 7 days, plus a map of sensor positions (attack-free)
- `i0_timeline.png`: σ_t, α, mean honest trust and MIS size over the evaluation window, for the three methods
- `i1_detection_vs_delta.png`: detection rate and TtD against δ/s, three methods
- `i1_static_inertia.png`: static TtD against the start round
- `i2_bias_at_detection.png`
- `i3_on_off.png`: share of on-rounds caught, and share of on-rounds inside C_t, for each (k, m)
- `i5_events.png`: FPR D12c and honest stake lost for each event type

## PHASE4_REPORT.md structure

1. **Data**: source, hashes, cleaning counts, chosen window and sensors, missing share, calibration values, and the honest-offset table.
2. **One section per experiment (I0–I5)**: table with 95% intervals, figure, and 3–5 sentences on the mechanism (α, σ_t, MIS, weights).
3. **Carry-over table**: rows are the Section 14 findings plus Phase 3 Section 6 gaps. Columns: synthetic result, IoT result, carries over (yes / partly / no), and why.
4. **New IoT-specific problems**: things the synthetic setting couldn't show, such as persistent sensor offsets, daily cycles in σ_t, missing data, and drift staying under the floor.
5. **Gaps for VAD-Trust (updated)**: the measured gaps with evidence from real data. Gaps only; do not propose solutions.
6. **Open questions for Phase 5.**

## Rules

- No tuning to make any method look good or bad. K, θ and σ_calm come only from the training window.
- The evaluation window is never used for calibration or for choosing settings.
- Never change a test to make it pass. Keep all earlier tests passing.
- Report negative and unexpected results plainly.

## Definition of done

- [ ] `pytest` passes, including the fast-vs-reference tests, the run_engine equality test and all earlier tests
- [ ] Both prepared datasets and DATA_NOTES.md exist; the report records the raw data hashes
- [ ] I0–I5 raw and summary CSVs exist with the stated run counts (or counts I approved)
- [ ] All listed figures exist
- [ ] PHASE4_REPORT.md follows the 6-part structure, including the carry-over table
- [ ] narrative.md updated: Phase 4 status with a one-line note; P4 decisions in the decision log; Section 14 gets an "IoT" sub-list (3–6 bullets, each marked carries over / partly / new)
