# Baseline summary: "Dynamic Trust Decay" reimplemented and tested on real IoT data

Kashvi Gupta, B.Tech CSE, MNIT Jaipur. Prepared as the baseline and motivation for VAD-Trust (volatility-adaptive decay for IoT trust management). October 2026.

---

## 1. The paper in one paragraph

Ababneh, Almi'ani, Abasi and Kumar, *"Dynamic Trust Decay: Adaptive Profiling Mechanism for Blockchain Oracles"* (Research Square preprint, March 2026; published in Cluster Computing 29, article 725, 2026), addresses a weakness of trust systems that add up disagreement forever.

**The problem.** A node that behaves well for a long time builds up an "honesty buffer". If it then starts lying (a *whitewashing* or *sleeper* attack), it takes a long time to catch.

**The proposal.** The paper replaces the running sum of pairwise disagreement with an exponentially weighted moving average (AEWMA). Its forgetting rate α = α_base / (1 + β·σ_t) falls when the reports are spread out (high volatility σ_t). The intent is to forget quickly in calm periods, so liars are caught fast, and slowly in volatile periods, so honest nodes are not punished for market turbulence.

**The rest of the method.**
- Trust is S = exp(−w̄/K), where w̄ is a node's average disagreement with a *consensus set*: the largest group of nodes that all agree with each other (a maximum independent set of the conflict graph).
- Nodes below τ = 0.4 are flagged and lose stake.

**The paper's claims, against a cumulative ("static") baseline** (N = 20, 3 attackers, 100 runs):

| Claim | Static | AEWMA |
|---|---|---|
| Rounds to detect a whitewashing attacker | 9.0 | 1.7 (81% faster) |
| Honest nodes wrongly flagged at 5× volatility | 7.1% | 0.4% |
| After a flash crash | stays at trust ≈ 0.78 | recovers in 3–5 rounds |

The published version reports 8.5 vs 1.7 rounds and 6.9% vs < 0.1%.

---

## 2. What we did

- **Reimplemented the method from the paper's equations,** in plain Python with numpy, not from the authors' code. Their public repository differs from the paper in places: for example, it has no consensus-set step, and it sets K separately for each method.
- **Wrote down every gap.** Where the paper is silent we made one documented decision, with an ID and a reason. Nothing was tuned to match the paper's numbers. The full log is in [narrative.md](narrative.md), Section 4; the 15 main decisions are:

| ID | Paper is silent on | Our choice |
|---|---|---|
| D1 | the trust scale K | one shared K for both methods, set so an honest node's calm trust ≈ 0.9 |
| D2 | static baseline with a fixed K | time-averaged cumulative weights (the raw sum would push every node to 0) |
| D3 | consensus-set algorithm | greedy minimum-degree independent set |
| D4 | conflict threshold θ | 3 × the calm mean disagreement |
| D5 | a node's own edge in its average | excluded |
| D6 | units of σ_t | raw report units (normalized kept as an alternative) |
| D7 | how volatility γ is injected | scales the standard deviation (the text) rather than the variance (Eq. 5) |
| D8 | attack size and noise | δ = 3, noise 0.02 (as in the authors' code) |
| D9 | how detection time is counted | first flagged round − attack start + 1 |
| D10 | λ in the penalty | 1/K |
| D11 | are slashed nodes removed | no (kept reporting; switch available) |
| D12 | when the false-positive rate is measured | three definitions reported (ever / at end / per round) |
| D13–D15 | data, noise, randomness | synthetic data for the paper's experiments; equal honest noise; explicit seeds |

- **Phase 1 (engine):** all equations, the consensus set, calibration and tests.
- **Phase 2 (reproduction):** the paper's six experiments with Monte Carlo runs (8,260 runs).
- **Phase 3 (ablations):** for every result that differed, we varied the decisions above one at a time to find out which one drives it (17,140 runs).
- **Phase 4 (real IoT data):** the Intel Berkeley Research Lab dataset (54 indoor sensors, 2004). We used 7 days and 48 sensors, with temperature and humidity and IoT-style attacks: bias, drift, on-off, collusion, and physical events (1,806 runs).
- **Phase 5 (freeze and benchmark):**
  - the baseline is frozen (git tag `baseline-v1`, with a test that fails if any result changes)
  - a second, held-out 7-day window was added (Window B)
  - a benchmark harness was built for comparing VAD-Trust (7,348 runs)
- **Variants compared on IoT data:** AEWMA with raw σ (the default), AEWMA with normalized σ, and the static baseline.

---

## 3. What holds, what depends on interpretation, what we could not reproduce

### Holds (under every interpretation we tested)

- **AEWMA catches a whitewashing attacker much faster than the static baseline.** It takes 1.0 rounds against 6.6 (Figure 1).
- **Neither method flags honest nodes in calm conditions** (0% at 1× volatility).
- **The consensus set is what protects honest nodes during an attack.** If trust is computed against all nodes instead, 100% of honest nodes are flagged.
- **The static baseline never recovers after a flash crash** (0 of 30 runs in every configuration).
- **AEWMA recovers from a flash crash in about 5 rounds,** within the paper's 3–5. But under the literal reading it slashes 100% of honest stake on the way (Figure 3).

![Figure 1](results/summary_figures/1_synthetic_whitewashing.png)

*Figure 1. Trust of an attacker that was honest for 100 rounds and then lies. AEWMA (blue) drops below τ in the first lying round; static (orange) takes about 7 rounds.*

### Depends on how the paper is read

- **AEWMA's false-flag rate at 5× volatility** is 85% of honest nodes (flagged at least once) under the literal text, but 0% under three other readings: γ applied to the variance, σ normalized, or a larger K (Figure 2).
- **The paper's trends** (detection slows as β or the number of attackers grows) appear only with normalized σ. There, detection time grows from 1 to 9 rounds as β goes from 0.1 to 2.0, and above β = 1.5 AEWMA becomes *slower* than static.
- **The static baseline's 9.0 rounds** is reproduced exactly with the authors' per-method K (0.47 and 30). With one shared K it is 6.6.

![Figure 2](results/summary_figures/2_synthetic_fpr_vs_gamma.png)

*Figure 2. Honest nodes flagged at least once as volatility grows. Under the literal reading (solid), AEWMA flags 85% at 5×. Under the paper-favourable reading (dashed), both methods flag 0%. The paper's values are the diamonds.*

### Could not reproduce under any reading

- **The static baseline flagging 7.1% of honest nodes at 5×.** We get 0%, or 100% if raw sums are used, in calm conditions too.
- **AEWMA detection times of 1.7, 2.3 and 3.1 rounds.** We get 1.0 (raw σ) or about 5 (normalized σ).
- **Fast and cheap flash-crash recovery at the same time.** Every reading either recovers in 5 rounds or less and loses 74–100% of honest stake, or keeps the stake and needs 8–9 rounds (Figure 3).
- **The paper's Theorem 2 (a bound on detection time)** assumes the attack is larger than the trust threshold. Below it (δ = 0.1 here), neither method ever detects the attacker, while the bound promises about 3 rounds.

![Figure 3](results/summary_figures/3_synthetic_recovery_vs_stake.png)

*Figure 3. Each point is one interpretation of the paper. None reaches the bottom-left corner (fast recovery and little honest stake lost).*

---

## 4. What happens on real IoT data

**Setup.**
- Two 7-day windows from the Intel lab. Window A (29 Feb – 7 Mar 2004, 48 sensors) is for development. Window B (8–15 Mar 2004, 39 sensors) is held out.
- Window B was chosen by the same rule at 80% data presence instead of 90%, because only 9 sensors reach 90% after Window A. It includes a 24-hour network-wide outage.
- Each window is calibrated on its own first 2 days.
- Attack sizes are in units of s, the typical honest pairwise disagreement: 1.76 °C in Window A, 1.41 °C in Window B. By the calibration rule, the trust threshold is always 8.7 s.
- 30 seeds per setting.

The "Window B" column checks whether each finding holds on the held-out window. Numbers are for AEWMA with raw σ unless stated.

| Finding | Synthetic | Window A | Window B: holds? |
|---|---|---|---|
| AEWMA detects a sudden bias faster than static | 1.0 vs 6.6 rounds | bias 20 s: 33 min vs 51 h (static catches 50%); 10 s: 79 min vs never | **Yes**: 30 min vs 43 h (59%); 10 s: 74 min vs never |
| Nothing below about 8.7 s is reliably caught | δ = 0.1: never | 5 s bias: 21% caught; 10 s: 100% | **Yes**: 21% and 100% |
| A slow drift is caught only when it reaches the threshold | – | caught at 9.2 s (12 h ramp) / 8.3 s (48 h ramp); static 59 s / 33 s | **Yes**: 9.4 s / 8.5 s; static 53 s / 29 s |
| An attacker lying 1 round in 11 is never caught | – | 1% caught; inside the consensus set 96% of attack rounds | **Yes**: 1%; 95% |
| More colluders slow AEWMA down (attackers raise σ_t) | only with normalized σ | 1.3 → 2.1 h (3 → 16 colluders) | **Yes**: 1.2 → 2.0 h (3 → 13) |
| The sign of a bias matters (sensors have built-in offsets) | – (no offsets) | +5 s: 21% caught, −5 s: 3% | **Yes**: 21% vs 6% |
| No honest sensor is flagged in normal operation | 0% at 1× | 0% (closest: trust 0.45 vs τ 0.4) | **No**: 0.2% of sensor-rounds. Honest sensors 21, 24 and 25 (the warm west wall) cross τ on one warm afternoon. Static: 0% |
| A real local warm spot gets honest sensors flagged | – | 11% of sensors flagged; 9.6% of their stake lost | **Yes**: 12% |
| Static is not hurt by short events | no (never recovers from a crash) | no flags, recovers within 2 rounds | **Partly**: no flags, but its trust takes 27 rounds to return |

![Figure 4](results/summary_figures/4_iot_detection_vs_bias.png)

*Figure 4. Share of attackers caught against bias size, for both signs (solid +, dashed −) and both windows. The dotted line is the 8.7 s threshold set by the calibration.*

![Figure 5](results/summary_figures/5_iot_drift_bias_at_detection.png)

*Figure 5. For a drift that grows to 20 s, the bias already injected when the attacker is first caught. AEWMA catches every drift right at the threshold. Static catches far fewer, and much later.*

---

## 5. The gaps that motivate VAD-Trust

These are measured weaknesses of the baseline. They are stated as gaps, not as solutions.

1. **The volatility signal can be inflated by the attackers, and it depends on units.**
   - σ_t is the spread of *all* reports, including the liars'. On real data, three attackers push α from 0.38 down to 0.036, so detection takes 5–16 rounds instead of the synthetic 1, and more colluders slow it further (both windows).
   - Because α uses σ in raw units, the same method on humidity takes twice as long with raw σ as with normalized σ (1.1 h vs 0.6 h at a 20 s bias).
2. **Sensors have persistent offsets that the method treats as disagreement.**
   - Honest sensors differ by up to 4.5 °C on average, depending on where they sit in the room.
   - Some honest sensors come within 13% of the flag threshold on Window A and cross it on Window B.
   - Below the threshold, whether an attacker is caught depends on its own offset and the sign of its bias (21% vs 3% caught).
3. **There is a detection floor, and moving it costs false flags (Figure 6).**
   - Biases below about 8.7 s (15 °C in Window A) are not reliably caught. Drifts are trusted until they cross it (5.6–20 h), and intermittent liars stay below it.
   - Lowering the threshold, by calibrating to a lower target trust, catches 90% of 5 s attacks. But it then flags 0.45% of honest sensor-rounds in normal operation and 39% of sensors during a warm-spot event.
   - No setting of the baseline catches most 5 s attacks without false flags.
4. **Real physical events and attacks look the same.**
   - A 2-hour local warm spot gets about 11% of honest sensors flagged.
   - Surprisingly, a sensor that did *not* see the warm spot is flagged far more often (58%) than one that did (9%). The consensus set follows the shifted majority, so the unshifted sensors look like the outliers.
5. **Time of day is ignored.**
   - K, θ and the calm reference are single numbers, but the spread across sensors changes 9× between night and afternoon.
   - The consensus set shrinks from 48 to 28 sensors every afternoon with no attack at all (Figure 7).
6. **The static baseline gets worse the longer it runs.**
   - Its detection time grows with the amount of honest history, so a 10 s bias is never caught within the 3–4 days of a run.
   - Undetected colluders stay in its consensus set, moving its output 9× further at a third of the network.

![Figure 6](results/summary_figures/6_iot_operating_curve.png)

*Figure 6. Operating curves on Window A. Each point is one calibration target (0.80–0.97). Left: catching a 5 s bias costs false flags during a warm-spot event. Right: a drift is caught earlier only at the cost of more false flags. Static (orange) never raises a false flag but catches almost nothing.*

![Figure 7](results/summary_figures/7_iot_normal_operation_timeline.png)

*Figure 7. Normal operation on real data, with no attack. The spread across sensors rises every afternoon, the forgetting rate α falls with it, and AEWMA's consensus set shrinks from 48 to about 28 sensors.*

---

## 6. The benchmark: how VAD-Trust will be compared

**Interface.** A new method is one Python class with two functions:
- `calibrate(train_reports, train_available)` sees only the first 2 days.
- `step(reports_t, available_t)` is called once per round with that round only, and returns trust, flags, the consensus set and the consensus value.

The harness enforces that a method never sees future data.

**Scenarios** (each on both windows, 30 seeds):

| ID | Scenario |
|---|---|
| B0 | no attack |
| B1 | constant bias ±2, 5, 10, 20 s |
| B2 | drift reaching ±20 s in 12 h or 48 h |
| B3 | on-off liars |
| B4 | collusion up to a third of the network |
| B5 | physical events (common shift, local warm spot, noise burst) |

**Scorecard.** For every scenario setting it reports, with 95% intervals:
- detection rate and detection time
- bias at detection (drifts)
- honest false-flag rate, and share of rounds an honest sensor is flagged. This replaces "stake lost", because stake depends on each method's own K.
- attackers inside the consensus set
- how far the attack moved the method's own output (consensus shift)
- for events: sensors flagged (all, and only those the event did not touch) and recovery time

**Comparison rules.**
1. **Strongest baseline per metric.** For each scenario and metric, VAD-Trust is compared with whichever of the three baseline variants is best on that metric. The verdict is better, worse or no clear difference (non-overlapping 95% intervals).
2. **Operating curves, not one setting.** VAD-Trust must be shown on the same axes as Figure 6, across a range of its own settings, because the floor and the false flags move together.
3. **Window B is used once.** Every design choice is made on Window A only. Window B is used a single time, for the final comparison. Its baseline numbers are already computed and must not be used for tuning.

**How to run.**
- `benchmark/run_benchmark.py --methods=vad_trust --windows=A`, then `scorecard.py`, then `compare.py --method vad_trust`.
- The tool was demonstrated with a trivial method that trusts everyone and reports the median. It is worse than the strongest baseline in 79 comparisons, better in 1, and not clearly different in 84 (`results/benchmark/compare_median_only_A.md`).
- Details are in [README.md](README.md).

---

## 7. Limitations

- **Synthetic oracle setting.** The paper's own experiments (Phases 2–3) use synthetic price reports, as the authors' code does. No real price data was used.
- **One building, two weeks.** All real-data results come from one indoor lab and two 7-day windows in March 2004. Window B has 15% missing data and a 24-hour outage.
- **Our decisions where the paper is silent.** Every number depends on the 15 documented decisions, and where they matter, Phase 3 shows how much.
- **Temperature and humidity only.** Most experiments use temperature; humidity is used for bias, drift and normal operation.
- **Synthetic attacks and events.** They are injected into real data. Real faults (for example, failing batteries) were removed by cleaning, not studied.
- **No on-chain part.** Excluded on purpose: the Solidity contract (Sec. 6), Ethereum / on-chain execution, the Table 2 gas-cost benchmarks and the historical ETH/USD ingestion pipeline (Sec. 7.1). What is evaluated instead: reproducible synthetic oracle reports, plus a separately labelled extension on the Intel Berkeley Lab IoT data. PAPER_COVERAGE.md lists every paper element, including these exclusions with their reasons.
- **Phase 6 addendum (after this summary was written).** A literal-equation profile (`paper_literal`) was added. It uses an exact maximum independent set, Eq. 1 with denominator |C_t| and raw Eq. 2 sums. It comes with formal checks of every theorem and property (THEORY_VALIDATION.md) and a new versioned baseline-v2 (FROZEN_V2.json). Everything in this summary describes baseline-v1, which is unchanged. PHASE6_REPORT.md gives the differences.
- **Fixed parameters.** α_base = 0.8, β = 1 and τ = 0.4 were fixed as in the paper. Only the calibration target was swept (Figure 6).

---

## 8. Talking points (2 minutes)

- I reimplemented a 2026 trust-decay method for blockchain oracles from its equations and recorded every choice the paper leaves open (15 decisions).
- Its main claim holds: forgetting old behaviour catches a sleeper attacker in 1 round instead of about 7, and on real sensor data in 30 minutes instead of 2 days.
- Its volatility claims depend on interpretation. Read literally, it wrongly flags 85% of honest nodes in a volatile period; read another way, 0%. Several of its numbers could not be reproduced under any reading.
- On real IoT data from the Intel Berkeley lab, the attackers themselves make the method slower, because they inflate the volatility measure that controls forgetting.
- Anything smaller than about 8.7 times the normal sensor disagreement (about 15 °C) slips through, including slow drifts and attackers who lie only occasionally.
- Making it more sensitive immediately flags honest sensors, especially during real local events like a warm spot near a window.
- Real sensors have permanent offsets and daily cycles that the method treats as suspicious behaviour, and these decide who gets flagged.
- VAD-Trust targets exactly these gaps. I built a frozen baseline and a fair benchmark, with a held-out data window, so the improvement can be measured honestly.
