# Narrative: Reimplementing "Dynamic Trust Decay" (Ababneh et al., 2026)

This file is the single source of truth for the project. Read it before starting any phase, and come back to it whenever something looks wrong. Every phase updates the "Status" and "Decision log" sections at the bottom.

Paper: Ababneh, Almi'ani, Abasi, Kumar. "Dynamic Trust Decay: Adaptive Profiling Mechanism for Blockchain Oracles." Research Square preprint (Mar 2026), DOI 10.21203/rs.3.rs-9152119/v1. Published in Cluster Computing 29, article 725 (Sep 2026). The published version reports slightly different numbers (TtD 8.5 ± 0.6 vs 1.7 ± 0.5; FPR 6.9% vs < 0.1%).

Owner: Kashvi Gupta (B.Tech CSE, MNIT Jaipur), B.Tech project in trust management for IoT. This reimplementation is the baseline for her own idea, VAD-Trust (volatility-adaptive decay, where the decay rate is a measured variable rather than a hand-tuned constant).

---

## 1. Why we are doing this

We want a clean, honest, reproducible implementation of the paper's method, written from the paper's equations rather than from the authors' repository, so that:

1. we can check which of the paper's claims hold up,
2. we have a fair baseline to compare VAD-Trust against later, and
3. every choice the paper leaves open is written down and justified.

Reproducing the paper's exact numbers is not the goal. If our numbers differ, we report that honestly.

---

## 2. The idea in plain words

A group of N oracles (later: IoT sensors) report a value every round. Some of them may be attackers. We keep a "disagreement score" for every pair of nodes. A node that disagrees a lot with the trusted group gets a low trust score and is punished.

The old method (Almi'ani et al., 2023) adds up disagreement forever. A node that was honest for 100 rounds builds a huge "honesty buffer", so when it suddenly starts lying (a whitewashing or sleeper-cell attack), it takes many rounds to catch it. The paper calls this reputation inertia.

The new method replaces the running sum with a moving average that forgets old data (an EWMA). The forgetting speed α changes every round:
- calm market (low spread between reports) → α is high → forget fast → catch attackers quickly
- volatile market (high spread) → α is low → rely on history → don't punish honest nodes for normal turbulence

---

## 3. The equations, exactly as in the paper

| Eq. | Meaning | Formula |
|---|---|---|
| 1 | Trust score | S_i,t = exp(−w̄_i,t / K), where w̄_i,t is node i's average edge weight with the consensus set C_t |
| 2 | Static baseline update | w_ij,t = w_ij,t−1 + \|x_i,t − x_j,t\| |
| 9 | AEWMA update | w_ij,t = (1 − α_t) · w_ij,t−1 + α_t · \|x_i,t − x_j,t\| |
| 10 | Volatility | σ_t = population standard deviation of all N reports in round t |
| 11 | Adaptive α | α_t = α_base / (1 + β · σ_t) |
| 12 | Slashing penalty | Penalty_i,t = Stake_i · (1 − exp(−λ · w̄_i,t)) |
| Def. 2 | Consensus set | C_t = Maximum Independent Set of the graph whose edges are pairs with w_ij,t ≥ θ (i.e. the largest group whose members all mutually agree) |

Algorithm 1 (one round):
1. σ_t ← std(reports)
2. α_t ← α_base / (1 + β σ_t)
3. for every pair (i, j): update w_ij
4. C_t ← MIS(conflict graph)
5. S_i ← exp(−w̄_i / K) for all i, with w̄_i averaged over C_t
6. slash nodes with S_i < τ
7. consensus ŷ_t ← median of reports from nodes in C_t

Paper parameters (Table 3): N = 20, |A| = 3, α_base = 0.8, β = 1.0, τ = 0.4, T_switch = 100, T = 140, 100 Monte Carlo runs.

---

## 4. What the paper does not specify, and what we decided

Each decision has an ID. Code and reports refer to these IDs. Never change a decision silently. If a phase needs to change one, add a row to the decision log.

| ID | Gap in the paper | Our decision | Why |
|---|---|---|---|
| D1 | Value of K | One shared K for both methods, calibrated so an honest node's trust in calm conditions is about 0.9: K = μ / (−ln 0.9), where μ is the mean honest-honest AEWMA weight in a calm warm-up run | The authors' code uses K = 0.47 for AEWMA and K = 30 for static, tuned per method to hit the target TtDs. That isn't a fair comparison. |
| D2 | Static baseline with a fixed K: raw Eq. 2 grows without limit, so every honest node's trust decays to 0 over time | The static baseline uses the time-averaged weight w_ij,t / t ("mean" mode) for trust. Raw Eq. 2 is kept as a "raw" mode for ablations. | The mean mode keeps the cumulative, infinite-memory behaviour the paper criticises, and it sits on the same scale as AEWMA, so one K works for both. |
| D3 | MIS algorithm | Greedy minimum-degree MIS, written by hand. Ties go to the lowest node id. | The paper's references (Halldórsson & Radhakrishnan 1997) point to this. It's deterministic and easy to explain. |
| D4 | Dissimilarity threshold θ | θ = 3 · μ (μ from the same calm calibration as K), fixed for the whole run | A threshold based on a median breaks when many attackers coordinate (cross edges become the majority). A fixed θ lets volatility fracture the graph, which is the failure the paper describes. |
| D5 | w̄_i when i is inside C_t | Average over j in C_t with j ≠ i. If that set is empty, use all other nodes. | Avoids a self-edge of 0 pulling the average down |
| D6 | Units of σ_t | "raw" mode: σ in the same units as the reports (this matches the paper's text that α ≈ α_base in calm conditions). A "normalized" mode (σ_t / σ_calm) is kept for ablations. | The paper contradicts itself: "α drops below 0.1 only when volatility exceeds 7σ_normal" implies normalized units, but "α ≈ 0.8 when calm" implies raw units. |
| D7 | Volatility injection | Honest noise standard deviation multiplied by γ | The text says "standard deviation increases by γ", while Eq. 5 says the variance does. We follow the text. |
| D8 | Attack magnitude δ and honest noise σ_noise | δ = 3.0, σ_noise = 0.02, ground truth ≈ 2000 + N(0, 5) | Not in the paper. Taken from the authors' repo so our setting is comparable. |
| D9 | When the attack starts and how TtD is counted | Attackers lie in every round t ≥ T_switch (rounds start at 0). TtD = (first round t ≥ T_switch with S < τ) − T_switch + 1, so catching it in the first attacked round gives TtD = 1. If never detected, TtD = T − T_switch + 1. | The authors' code counts that case as 0, which is why it printed TtD = 0.0 |
| D10 | λ in Eq. 12 | λ = 1 / K, so Penalty = Stake · (1 − S) | Not given in the paper. This choice links the penalty directly to trust. |
| D11 | Are slashed nodes removed? | No by default: slashing is recorded (flag + stake reduction) but the node keeps reporting. A config switch can remove them. | TtD and FPR need every node's trust history |
| D12 | FPR definition | Report both: (a) "ever flagged" = share of honest nodes with S < τ in at least one round of the evaluation window; (b) "flagged at end" = share below τ in the final round | The paper never defines when FPR is measured, and the two definitions give very different numbers |
| D13 | Ground truth data | Synthetic for Phases 1–3. Pairwise differences and σ_t don't depend on the ground truth, so ETH/USD data would only change the consensus error. | No date range is given in the paper. The authors' code is also synthetic. |
| D14 | Honest noise per node | Homogeneous: every honest node uses σ_noise. A heterogeneous switch (per-node scale in [0.5, 2.0], as in the authors' code) is kept for ablations. | The paper states N(0, σ_noise) for all honest nodes |
| D15 | Randomness | Every run takes an explicit seed and uses its own numpy Generator. No global seeding. | Reproducibility |

---

## 5. What we learned from the authors' repository (github.com/papersC/oracleA)

Use it only as a reference. Do not copy its logic.

- It contains one Python script, one Solidity contract, one Foundry test file and requirements.txt. There is no README, license, data, MIS code or Hardhat project.
- The Python code has no MIS step: trust is averaged over all nodes. As a result, under AEWMA 100% of honest nodes fall below τ during the attack, because their averages include edges to the attackers.
- K is set separately per method (0.47 vs 30), tuned to produce TtD ≈ 2 and ≈ 9.
- Running it gave TtD 8.8 (static) vs 0.0 (AEWMA), FPR at 5× of 0.0% (static) vs 0.1% (AEWMA), and a flash-crash dip to 0.07 under AEWMA.
- The Solidity contract does not compile (extractMIS() is declared view but emits an event). Its σ is off by a factor of 10⁹, its exp() Taylor terms are broken, and its defaults differ from Table 3.

---

## 6. Preview from a quick prototype (to be confirmed in Phase 2)

A rough prototype using decisions D1–D15 (20 seeds, not the full experiment) gave:

| Check | AEWMA | Static (mean mode) | Paper |
|---|---|---|---|
| TtD (rounds) | 1.0 | 7.0 | 1.7 vs 9.0 |
| Honest nodes flagged during the attack | 0% | 0% | not reported |
| Honest trust in calm conditions | ≈ 0.89 | ≈ 0.90 | ≈ 0.92 |
| FPR at 5× volatility (ever flagged, D12a) | **86%** | **0%** | 0.4% vs 7.1% |
| Flash crash (50×, rounds 75–85) | dips to ≈ 0.02, recovers in ≈ 3 rounds | drops to ≈ 0.48, slowly climbs to ≈ 0.57 | AEWMA "temporary dip", static ≈ 0.78 |

What this suggests:
- The detection-speed claim appears to hold.
- The volatility-tolerance claim does not hold as the paper states it. With σ in raw units, β·σ is tiny (σ ≈ 0.1 at 5×), so α barely drops (0.8 → 0.73). And any EWMA eventually converges to the new, higher disagreement level whatever α is; a lower α only slows that down.
- This is the gap VAD-Trust can address: how volatility is measured and normalized decides whether the adaptive decay does anything at all.

Do not tune parameters to make these numbers match the paper. If Phase 2 confirms them, they become a finding.

**Phase 2 check of this preview (full Monte Carlo, see PHASE2_REPORT.md):**
- **Confirmed:** AEWMA TtD 1.0 (all 1,600 attack runs). 0% of honest nodes flagged during the attack. Calm honest trust about 0.90 for both methods. AEWMA's flash-crash dip (minimum 0.009) and recovery (4 rounds on the averaged curve, 5.2 per run).
- **Changed slightly:** static TtD is 6.6, not 7.0. AEWMA FPR at 5× (D12a) is 85.2%, not 86%. Static's flash-crash level is a minimum of 0.46 rising to 0.57 at round 119 (the preview said ≈ 0.48 → 0.57).
- **New:** at 5×, D12b (flagged at the end) is only 4.4%. The MIS breaks up in every run but does not look like the main driver of FPR. Static's consensus set collapses to about 1 node after the crash in all 30 runs.

---

## 7. Metrics

- **TtD**: per attacker, as in D9. We report the mean over attackers and runs, plus the standard deviation.
- **FPR**: both definitions in D12, as a percentage of honest nodes, averaged over runs.
- **Recovery rounds (flash crash)**: rounds after the crash ends until the mean honest trust is within 0.01 of its pre-crash mean (the average of the 10 rounds before the crash). If it never recovers, report "not recovered".
- **Consensus error**: |ŷ_t − y_t|, mean over the rounds of interest.
- **MIS size**: per round, to show when the graph fractures.

---

## 8. The paper's experiments (targets to compare against, not to force)

| Experiment | Setup | Paper result |
|---|---|---|
| E1 Whitewashing (Fig. 3, Table 4) | defaults, 100 runs | TtD 9.0 vs 1.7 (81% faster) |
| E2 FPR vs volatility (Fig. 4, Table 4) | γ ∈ {1, 2, 3, 4, 5} applied from T_switch onwards, no attack, 100 runs | 0% at 1× for both; 7.1% vs 0.4% at 5× |
| E3 Flash crash (Fig. 5) | 50× in rounds 75–85, no attackers, T = 120, 30 runs | both ≈ 0.92 before; AEWMA recovers in 3–5 rounds; static stuck at ≈ 0.78 |
| E4 β sensitivity (Fig. 6) | β ∈ {0.1, …, 2.0} × γ ∈ {1, …, 5}, 50 runs each | safe zone near β = 1 |
| E5 Scalability | N ∈ {10, 20, 50, 100}, 15% attackers, 50 runs | TtD 1.7–2.1; FPR at 5× 0.4% → 0.8% (static 7.1% → 11.3%) |
| E6 Coordinated attack | \|A\| ∈ {3, 5, 7}, N = 20 | TtD 1.7, 2.3, 3.1 (static 9.2 at \|A\| = 7) |

---

## 9. Phase plan

| Phase | Goal | Output |
|---|---|---|
| 1 | Core engine: all equations, MIS, calibration, a single-run simulation, unit tests, sanity plots | `dtd/` package, tests passing, `results/phase1_*`, `PHASE1_REPORT.md` |
| 2 | Reproduce E1–E6 with Monte Carlo runs, fixed seeds and CSV results; compare with the paper | `experiments/`, `results/phase2/*.csv` + figures, `PHASE2_REPORT.md` (reproduction table: paper vs ours) |
| 3 | Ablations: find out what drives each result (shared vs per-method K, MIS vs all-nodes, σ raw vs normalized, both FPR definitions, static raw vs mean, heterogeneous noise, removing slashed nodes) | `PHASE3_REPORT.md` with one table per ablation |
| 4 | Move to IoT: a real sensor dataset (e.g. the Intel Berkeley Lab data) or a realistic synthetic sensor model; IoT attacks (bias, drift, on-off, collusion); same metrics | `PHASE4_REPORT.md` |
| 5 | Handoff to VAD-Trust: freeze the baseline, summarise the gaps found, prepare an explanation for the project guide | `BASELINE_SUMMARY.md` |
| 6 | Paper-fidelity completion (DTD_FULL_IMPLEMENTATION_CHECKLIST.md): exact MIS, literal Eq. 1/Eq. 2, interpretation profiles, censoring-aware metrics, theory checks, E1–E6 rerun, baseline-v2, audit | `PHASE6_REPORT.md`, `PAPER_COVERAGE.md`, `THEORY_VALIDATION.md` |

**Out of scope (the project is simulation-only):** the Solidity contract and Listings 1–3 (Sec. 6), Ethereum / on-chain execution, the Table 2 gas-cost benchmarks, and the historical ETH/USD ingestion pipeline (Sec. 7.1). They are listed as OUT OF SCOPE in PAPER_COVERAGE.md, with reasons. What is evaluated instead: reproducible synthetic oracle reports (Phases 1–3 and 6), plus a separately labelled extension on Intel Berkeley Lab IoT data (Phases 4–5).

---

## 10. Code style rules (apply in every phase)

- Simple, beginner-readable Python.
- Use plain for-loops. No list, dict or set comprehensions and no generator expressions.
- Use named functions. No lambdas.
- No unpacking tricks: no `*args` / `**kwargs` unpacking, no `a, b = b, a` swaps, no functions returning tuples to unpack. Return a dict instead.
- Output uses plain `print()`. No f-string padding or alignment specifiers, no `%` formatting, no `.format` alignment.
- No comments in code files (docstrings included). Explanations go in the reports and in this file.
- numpy and matplotlib are fine. pytest for tests. Avoid other dependencies unless a phase says otherwise.

---

## 11. If something goes wrong

| Symptom | Likely cause | Where to look |
|---|---|---|
| Honest nodes' trust collapses during an attack | Trust averaged over all nodes instead of C_t, or MIS returning the attacker group | D5, D3, MIS tests |
| Static honest trust slowly drifts to 0 even when calm | Static is running in "raw" mode with the shared K | D2 |
| TtD is 0 | Off-by-one in TtD counting | D9 |
| α ≈ α_base even during volatility | σ in raw units with small noise; expected under D6 raw mode | D6, Section 6 |
| Results change between identical runs | A global random state is used somewhere | D15 |
| MIS size drops sharply in volatile rounds | Honest edges crossing the fixed θ; expected under D4 | D4 |
| Calibration gives a K that is far from about 9.5 × σ_noise × 1.128 | Calibration run includes attackers or volatility, or uses the wrong window | D1 |
| Numbers "match the paper" suspiciously well | Someone tuned parameters per method | D1, decision log |

Expected magnitudes with the defaults: mean honest-honest pairwise disagreement ≈ 2σ_noise/√π ≈ 0.0226, K ≈ 0.21, θ ≈ 0.067.

---

## 12. Status

| Phase | Status | Notes |
|---|---|---|
| 1 | done | Engine, MIS, calibration and 29 tests pass; seed-42 sanity runs are inside every range (AEWMA TtD 1 vs static 7; 5× FPR 90% vs 0%); see PHASE1_REPORT.md |
| 2 | done | E1–E6 run (8,260 rows, 29 min of compute). Detection claim holds (AEWMA TtD 1.0 vs static 6.6), calm FPR matches, flash-crash recovery matches; FPR at 5× contradicts the paper under both definitions (AEWMA 85% / 4.4% vs static 0%); see PHASE2_REPORT.md |
| 3 | done | 11 ablations, 17,140 runs. AEWMA's 5× FPR is reading-dependent (0% under variance γ, normalized σ or larger K); the paper's static 7.1% appears under no reading; TtD trends appear only with normalized σ; recovery speed vs honest stake lost is a trade-off under every reading; see PHASE3_REPORT.md |
| 4 | done | Intel Lab data, 48 sensors, 7 days, 1,806 runs (19.5 min compute after a 4–70× exact engine speed-up). No real sensor is flagged in normal operation; AEWMA beats static by hours to days on whitewashing, but attackers inflate σ_t in °C and slow AEWMA to 5–25 rounds; nothing below ≈ 8.7 μ (15 °C) is reliably caught (drift, on-off evade); a real 2-h spatial event flags ≈ 10% of honest sensors; see PHASE4_REPORT.md |
| 5 | done | Baseline frozen (`baseline/FROZEN.json`, `tests/test_frozen.py`, git tag `baseline-v1`); Window B prepared (8–15 Mar, 39 sensors, at 80% presence by Kashvi's choice); benchmark harness with B0–B5 on both windows, operating curves and `compare.py` (7,348 runs); all Phase 4 findings hold on Window B except "no false flags in normal operation"; see BASELINE_SUMMARY.md and README.md |
| 6 | done | DTD_FULL_IMPLEMENTATION_CHECKLIST.md: profiles (`historical_v1`, `paper_literal`, `paper_prose_gamma`); exact MIS (always certified); literal Eq. 1 and Eq. 2; censoring-aware metrics; E1–E6 rerun under three profiles (about 30,000 runs); theory checks with counterexamples (Theorems 1, 2, 4 per node; Properties 1, 3; Eq. 3); sensitivity study; baseline-v2 frozen with IoT benchmark variants (8,308 runs); audit (recompute 15/15, mutation 11/11, clean install); 148 tests pass. Under the literal equations the FPR claim is not reproduced (both 0%, or opposite under prose γ) and detection/recovery claims hold; see PHASE6_REPORT.md |

## 14. Findings so far (feeds Phase 5)

- **Robust:** AEWMA detects a large whitewashing attack (δ ≥ 0.3) faster than the static baseline at the default β, under every reading tested (TtD 1–5 vs 6.7). Under normalized σ the margin shrinks, and it reverses for β ≥ 1.5.
- **Robust:** after a 50× flash crash the static baseline never recovers (0 of 30 runs in every configuration).
- **Robust:** flash-crash recovery speed and honest stake lost trade off. No reading gives both recovery within 5 rounds and little stake lost (default 5.2 rounds / 100% lost; variance γ 3.8 / 74%; normalized σ 9.3 / 43%; A11 7.9 / 0%).
- **Robust:** attacks below about K · ln(1/τ) ≈ 9.5 σ_noise are never detected by either method. The paper's Theorem 2 bound assumes this case away (violated in 100% of runs at δ = 0.1).
- **Reading-dependent:** AEWMA's honest FPR at 5× is 86% (D12a) under the literal text (std ×γ, raw σ), but 0% under variance γ (D7), normalized σ (D6), or a larger K (D1). The paper's static FPR of 7.1% appears under no reading.
- **Reading-dependent:** the paper's TtD trends (slower with more attackers or higher β) appear only with normalized σ, where the attackers' own deviation inflates σ_t and suppresses α.
- **Reading-dependent:** the static TtD of 9.0 is reproduced exactly by the authors' per-method K (0.47 / 30). With a shared K it is 3–15 depending on the calm trust target.
- **Robust (mechanism):** the consensus set (MIS) protects honest nodes during attacks (without it, 100% are flagged). Its breakup under volatility is a minor contributor to FPR compared with per-round weight noise.

**IoT (Phase 4, Intel Berkeley Lab temperature/humidity, 48 sensors):**
- **Carries over (stronger):** AEWMA detects whitewashing far faster than static (δ = 20 s: 33 min vs 57 h, static 50% detected; δ = 10 s: 79 min vs never). Static's TtD grows with the length of honest history (slope 0.17–0.53 rounds per round), which is the paper's reputation inertia measured on real data.
- **Carries over:** the detection floor K·ln(1/τ) = 8.7 μ (15.3 °C). A 3.5 °C bias goes undetected 93% of the time; drifts are caught only when the bias reaches 8.3–9.2 s (after 5.6–20 h); on-off attackers with duty × δ below the floor are never caught and sit in C_t for 56–98% of their lying rounds.
- **Reverses (units):** attacker-controlled α appears under raw σ, because σ in °C is not small. α falls 0.38 → 0.036, AEWMA TtD is 5–16 rounds (not 1), and it rises with |A| (15.9 → 25.2). The raw vs normalized distinction (D6) is a units question: β has units 1/σ (humidity TtD 13.6 raw vs 6.9 normalized).
- **Partly:** no honest sensor is flagged in normal operation or in a noise burst (honest disagreement is mostly persistent offsets, already inside K). But a real 2-h spatial gradient event flags ≈ 10% of honest sensors (9.6% stake), while static is unaffected by short events (so "static never recovers" does not carry over).
- **New:** persistent sensor offsets (up to 2.6 s, correlated with position) bring honest sensors within 13% of τ and decide which sub-floor attackers are caught. Daily σ_t cycles (9× range) shrink AEWMA's C_t from 48 to 28 every afternoon.

**Window B check (Phase 5, held-out 8–15 Mar 2004, 39 sensors, computed once):**
- **Held:**
  - AEWMA vs static on whitewashing (20 s: 30 min vs 43 h)
  - the 8.7 s detection floor (5 s: 21%, 10 s: 100%)
  - drift caught at the floor (9.4 / 8.5 s)
  - low-duty on-off evades (1% caught)
  - TtD rises with colluders (1.2 → 2.0 h)
  - the gradient event flags honest sensors (12%)
  - static never flags in events
- **New and held on both windows:** the sign of a bias matters (+5 s: 21% caught vs −5 s: 3–6%), and in a gradient event the sensors that did *not* see the event are flagged far more often (about 60%) than those that did.
- **Did not hold:** "no honest sensor is flagged in normal operation". On Window B, AEWMA (both σ modes) flags honest sensors 21, 24 and 25 (warm west wall) on the afternoon of 11 March: 0.2% of sensor-rounds, 7.7% Eq. 12 stake. Window B's threshold is lower (12.3 °C) and these sensors' offsets are larger (+2.4 to +2.7 °C). Static: 0%.

## 15. Handoff to VAD-Trust

**The frozen baseline.**
- `baseline-v1` (git tag; `baseline/FROZEN.json`) has three variants: `dtd_aewma_raw` (default), `dtd_aewma_norm`, and `dtd_static_mean`.
- All behaviour-relevant decisions are listed there by ID, with calibration values per window and variable, data hashes, and versions.
- `tests/test_frozen.py` fails if any baseline result changes. Do not change `dtd/` or the attack layer's existing behaviour; add new methods next to it.

**The interface (P5-1).** A method is a class in `benchmark/methods/` with:
- `__init__(name, options)`: `options["trust_target"]` is the operating point (0.80–0.97); a new method maps it to its own sensitivity setting
- `calibrate(train_reports, train_available)`: training window only
- `step(reports_t, available_t)`: one round at a time; returns `trust`, `flagged`, `consensus_set` (sorted ids) and `consensus` (float or NaN)

Register it in `benchmark/methods/__init__.py`.

**The comparison rules.**
1. **Strongest baseline per metric:** for every scenario row and metric, compare with the best of the three baseline variants on that metric; the verdict is better / worse / no clear difference by non-overlapping 95% intervals (P2-6, P5-8).
2. **Operating curves:** show the new method on the axes of `results/benchmark/figures/operating_curve.png` and `operating_curve_drift.png`, over a range of its own operating points, never at a single chosen point (P5-7).
3. **Cost to honest sensors** = `honest_flag_share` (the same for every method). Eq. 12 stake is a baseline-only column (P5-2).
4. **Window A / Window B rule:** all design and tuning of VAD-Trust happens on Window A only. Window B is used once, for the final comparison (`compare.py --method NAME --windows=B`). Its baseline results are already computed and are not to be used for tuning.

**Commands.** `benchmark/run_benchmark.py --methods=NAME --windows=A`, then `benchmark/scorecard.py`, then `benchmark/compare.py --method NAME`. See README.md.

**Phase 6 addition.** baseline-v2 (`dtd_v2_*`, `baseline/FROZEN_V2.json`) implements the paper's equations literally: exact MIS and Eq. 1 with denominator |C_t|. On the IoT benchmark it behaves almost identically to v1. `compare.py --baselines=v2` compares against it. Kashvi decides which baseline VAD-Trust is judged against (P6-8), before any tuning.

---

## 16. Phase 6: paper-fidelity completion (DTD_FULL_IMPLEMENTATION_CHECKLIST.md)

**What changed.**
- **New and additive only.** `baseline-v1`, `baseline/FROZEN.json` and the default parameters are unchanged; `tests/test_frozen.py` still passes. The new behaviour sits behind explicit switches, grouped into profiles (`dtd/config.py` `PROFILES`):
  - `historical_v1` = baseline-v1
  - `paper_literal` = the equations as written (primary)
  - `paper_prose_gamma` = paper_literal with γ on the std
- **Where the results are.** All Phase 6 outputs are in `results/v2/`, `results/theory/` and `results/audit/`. The coverage matrix is `PAPER_COVERAGE.md`, the formal checks are `THEORY_VALIDATION.md`, and the estimand rules are `PAPER_VS_OURS_METHODS.md`. The report is `PHASE6_REPORT.md`.

### 16.1 Decision matrix (D1–D15, revisited)

"Impact" refers to one-at-a-time changes from `paper_literal` (`results/v2/sensitivity_influence.csv`; R = 50, E3 R = 30). The three paper conclusions tracked are:
- **C1:** AEWMA detects faster than static (track B)
- **C2:** AEWMA has a lower FPR at 5× than static (track B)
- **C3:** AEWMA recovers from a flash crash in 3–5 rounds and static does not

| ID | Paper text / location | Rule in paper_literal | Alternatives run | Impact (AEWMA vs static) | Test | Result file |
|---|---|---|---|---|---|---|
| D1 K | "K > 0 is a scaling constant" (p. 6), no value | K = μ/(−ln 0.9), μ from a calm AEWMA run (seed 1000), shared by all methods | target 0.8 / 0.95; authors' per-method K (Phase 3 A5b) | target 0.8 **flips C2** (AEWMA D12a at 5× 77% vs static 0%); target 0.95 slows static to 15 rounds | `tests/test_leakage.py` | sensitivity_influence.csv |
| D2 static weights | Eq. 2 (p. 7) | literal raw sums = track A; time-averaged = track B (labelled not literal) | both always reported | track A flags 95% of honest nodes in calm conditions, so C1/C2 are meaningless there; all paper-like comparisons use track B | `tests/test_trust_spec.py` | results/v2/*/raw |
| D3 MIS | "Maximum Independent Set" (Def. 2, p. 6) | exact maximum, lexicographic ties | greedy (v1) | no flips; E1/E2 identical, crash stake lost 74.3% vs 75.4%; runtime 0.020 vs 0.035 s per run | `tests/test_graph_spec.py` | sensitivity row mis_greedy |
| D4 θ | not given | 3μ, fixed | 2μ, 5μ, 10μ | no flips; static delay 6.7 → 7.2 at 10μ | – | sensitivity rows theta_x* |
| D5 Eq. 1 average | w̄ = (1/\|C_t\|) Σ_{j∈C_t} w_ij (p. 6) | literal, w_ii = 0; empty C_t leaves trust undefined | D5 self-excluded with fallback | no flips | `tests/test_trust_spec.py` | sensitivity row average_self_excluded |
| D6 σ units | Eq. 10 (raw) vs "7σ_normal" (p. 19) | raw | normalized | **flips C3** (AEWMA recovery 7 rounds); AEWMA delay 4.95; crash stake lost 0% | – | sensitivity row sigma_normalized |
| D7 γ | Eq. 5 variance ×γ (p. 8) vs "standard deviation increases by γ" (p. 15) | variance (Eq. 5) | std (prose) = profile paper_prose_gamma | **flips C2** (AEWMA 88% vs static 0% at 5×); recovery 4 instead of 3 | `tests/test_theory_checks.py` (Eq. 5) | results/v2/paper_prose_gamma |
| D8 δ, noise | not given | δ = 3, σ_noise = 0.02, truth N(2000, 5) | δ 0.1/0.3/1.0; noise 0.01/0.05 | δ = 0.1 **flips C1** (neither method detects); noise changes only the static delay (3.0 / 17.0) | `tests/test_theorem2_counterexample.py` | sensitivity rows delta_*, noise_* |
| D9 TtD | "rounds required for the trust score … to drop below τ" (p. 15) | first attacked round = 1; never-detected censored at 40 (not a delay) | v1 convention (never = 41) kept as `ttd_v1_convention` | none | `tests/test_metrics_contract.py` | detection_pooled.csv |
| D10 λ | Eq. 12, λ not given | 1/K | ×0.5, ×2 | trust and flags unchanged; crash stake lost 59.9% / 75.4% / 83.6% | `tests/test_algorithm_round.py` | sensitivity rows lambda_* |
| D11 removal | Algorithm 1 line 10 "Slash", no removal | no removal | remove_slashed (P1-7) | no flips; recovery 4 rounds | – | sensitivity row remove_slashed |
| D12 FPR | "% of honest nodes incorrectly flagged" (p. 15), timing undefined | D12a/b/c all reported; D12c primary for rates across rounds; numeric verdicts only for D12a/b | – | – | `tests/test_metrics_contract.py` | paper_vs_ours_*.csv |
| D13 truth | ETH/USD (Sec. 7.1), no dates | synthetic N(2000, 5) | – | trust depends only on pairwise differences | – | – |
| D14 noise | "N(0, σ_noise)" for all honest nodes (p. 15) | homogeneous | heterogeneous [0.5, 2] | **flips C2** (AEWMA 0.6% D12a vs static 0%) | – | sensitivity row heterogeneous_noise |
| D15 seeds | – | explicit seeds; identical reports for every method and profile | – | – | `tests/test_trust_spec.py` (report hashes) | – |

**Which decisions matter.**
- **C2 (the FPR claim) is the fragile one.** Under `paper_literal` it is not reproduced: both methods flag 0%, so there is "no clear difference". It turns into the opposite of the paper's claim under D7 (prose γ), D1 (calm target 0.8) or D14 (heterogeneous noise).
- **C3 depends on D6:** normalized σ slows AEWMA's recovery to 7 rounds.
- **C1 holds unless the attack is below the detection floor (D8).**
- **D3, D4, D5, D10 and D11 flip nothing.**

### 16.2 Limitations and unresolved contradictions

- **Values the paper never gives:** K, θ, λ, δ, the noise parameters, the initial stake, the round indexing (Sec. 3.1 says t ∈ {1, …, T} and an attack "at T_switch + 1"; Sec. 7.1 says t ≥ T_switch) and the MIS tie-break.
- **The FPR measurement is undefined** (window, per node vs per round), so no D12 estimand can be claimed equivalent to the paper's 7.1% and 0.4%.
- **Volatility scaling is contradictory:** Eq. 5 (variance) vs Sec. 7.1 (std), and raw σ vs "7σ_normal" (D6).
- **History normalization is contradictory:** Definition 4 assumes w ≈ t·μ_d with a 1/t effect, which needs time-averaged weights, but Eq. 1 with raw Eq. 2 sums and a fixed K drives all trust to 0.
- **Fig. 2 orders trust before MIS; Algorithm 1 and Eq. 1 need C_t first.** Algorithm 1 is followed (P6-10).
- **Mathematical counterexamples:** Theorem 2 (δ = 0.1), Theorem 1 (stationary mixture), Property 3 / Theorem 4 per node, Theorem 3 under prose γ, and Eq. 3 under literal Eq. 2. See THEORY_VALIDATION.md.
- **Exact MIS is NP-hard.** Every round in every run here was certified optimal (synthetic N ≤ 100, IoT N = 48). The 2,000,000-call budget falls back to greedy and records the round as uncertified; that never happened.

### 16.3 Provenance

| Source | Used for |
|---|---|
| Research Square preprint v1 (this folder) | every numeric target and quote in v2 |
| Published journal version (narrative Sec. 1) | not checked in this phase; not used in v2 (the v1 tables keep a separate `paper_published` column) |
| Authors' repository (Sec. 5) | an account from the start of the project, not independently re-checked; no v2 result depends on it |
| Intel Berkeley Lab data | Phases 4–5 and the v2 benchmark variants, an extension outside the paper |

## 13. Decision log (append only)

| Date | Phase | Decision | Reason |
|---|---|---|---|
| 2026-10-29 | 0 | D1–D15 adopted | Initial plan; see Section 4 |
| 2026-10-29 | 1 | P1-1: initial edge weights w_ij,0 = 0 for both methods | Paper is silent |
| 2026-10-29 | 1 | P1-2: ground truth drawn i.i.d. each round, y_t = 2000 + N(0, 5) | Clarifies D8 |
| 2026-10-29 | 1 | P1-3: per round, draw y_t first, then exactly N standard normals (one per node), whatever the attack state | Same seed gives identical honest reports across methods and across attack on/off (D15) |
| 2026-10-29 | 1 | P1-4: when attack_on is False every node counts as honest (FPR denominator = N) | No attackers exist in no-attack experiments |
| 2026-10-29 | 1 | P1-5: calibration always computes α from raw σ, even in normalized mode | σ_calm is not known yet during calibration; μ barely depends on α |
| 2026-10-29 | 1 | P1-6: stake is slashed in every round a node is below τ | Literal reading of Algorithm 1, line 10 |
| 2026-10-29 | 1 | P1-7: with remove_slashed, a flagged node is excluded from σ_t, the MIS and the consensus from the next round; its trust is still computed | Keeps full trust history (D11) |
| 2026-10-29 | 1 | P1-8: the flash-crash run reuses K and θ from the default calibration (N = 20, T = 140) | One calibration per noise model; whether to recalibrate per configuration is an open Phase 2 question |
| 2026-10-29 | 1 | P1-9: static method also computes and records α_t (unused) | Both methods log the same quantities |
| 2026-10-29 | 1→2 | Recovery (E3) is reported both ways: on the run-averaged mean-honest-trust curve, and per run (mean over the runs that recover, plus the count that never recover) | Kashvi's choice. One run's honest mean wobbles about ±0.012, which is wider than the 0.01 tolerance (PHASE1_REPORT Surprise 3) |
| 2026-10-29 | 1→2 | FPR headline = D12a (ever flagged, over rounds T_switch … T−1); D12b (flagged in the final round) is always reported next to it | Every flagged round slashes stake, so "ever flagged" is the share of honest nodes that lost stake. D12b hides dips the node has recovered from. Kashvi was unsure, so Claude chose; revisit in Phase 3. |
| 2026-10-29 | 1→2 | K and θ come from one calibration at the default N = 20, T = 140 (seed 1000) and are reused for every N, \|A\| and T. Recalibrate only when the honest noise model changes (σ_noise, heterogeneous noise). Never per method. | μ depends only on σ_noise. Calibrating at N = 10/20/50/100 gave K = 0.209/0.209/0.214/0.213, a spread of ≤ 2.4% |
| 2026-10-29 | 2 | P2-1: E5 attacker counts {10: 2, 20: 3, 50: 8, 100: 15}; 15% of 50 = 7.5 is rounded up to 8 | Paper's 15% is not a whole number at N = 50 (PHASE2.md) |
| 2026-10-29 | 2 | P2-2: E6 uses R = 100 | Paper does not give R; matches E1/E2 |
| 2026-10-29 | 2 | P2-3: no speed-up of the engine | Step 0 timing: N = 100 run took 4.65 s, below the 5 s threshold. Experiments were run as parallel processes; run_all.py then resumed and skipped every row |
| 2026-10-29 | 2 | P2-4: E4's two sweeps share one raw CSV with a `sweep` column ("fpr" / "detection"); in the detection sweep, fpr_ever is the honest FPR during the attack | One raw CSV per experiment |
| 2026-10-29 | 2 | P2-5: summary statistics use the sample std (ddof = 1); 95% interval = mean ± 1.96 · std / √n, with n = runs that have a value (E3 recovery is blank when a run never recovers); summaries are in long format, one row per configuration × method × metric | Spell out what PHASE2.md left implicit |
| 2026-10-29 | 2 | P2-6: verdict rules extended: a paper range matches if our interval overlaps it; "< x" matches if our lower bound is below x; level claims with no "better" method get "matches" or "differs (level claim)"; trend claims (β, N, \|A\|) compare the two end settings with the same interval rules; % improvement uses per-seed paired values and a sign rule; the E3 recovery row falls back to the share of runs that recover for the direction | PHASE2.md rules assume one point value and two methods |
| 2026-10-29 | 2 | P2-7: E5 FPR targets "0.4 → 0.8 (static 7.1 → 11.3)" are mapped to N = 10 and N = 100 | Paper does not say which N the endpoints belong to |
| 2026-10-29 | 2 | P2-8: MIS purity = number of rounds in 100–139 in which any attacker is inside C_t | Definition for E1, E5, E6 |
| 2026-10-29 | 2 | P2-9: E3 windows: pre-crash 65–74, crash 75–85, after 86–119; D12a FPR is reported separately for the crash and after windows | Matches PHASE2.md E3 list |
| 2026-10-29 | 2 | P2-10: published % improvement is taken as 100 · (1 − 1.7 / 8.5) = 80% | Published version gives only the two TtDs |
| 2026-10-29 | 2 | P2-11: in E5 the attack run and the 5× run for seed r both use seed r | Common random numbers within a seed |
| 2026-10-29 | 2 | P2-12: `run_simulation` also returns `consensus_sets` (C_t for every round); behaviour unchanged, regression test passes | Needed for MIS purity |
| 2026-10-29 | 2 | P2-13: the E4 row "higher β lowers FPR" is our reading of the paper's mechanism (Section 4.1: low α in volatile periods suppresses false positives), not a numeric claim | Paper reports only the "safe zone" and slower detection at high β |
| 2026-10-30 | 3 | P3-1: A5b (authors' K) keeps the shared calibrated θ = 0.066 for both methods; against static raw sums this collapses static's consensus set to node 0 (D5 fallback) | The brief allows only K per method; no per-method θ |
| 2026-10-30 | 3 | P3-2: with K_by_method, λ = 1/K of that method | D10 applied per method |
| 2026-10-30 | 3 | P3-3: when every node has been removed (remove_slashed), σ_t = 0, C_t is empty (MIS size 0) and the consensus is NaN, excluded from consensus error; trust is still computed with the D5 fallback | Previously this case crashed; it occurs in A8 flash crash. No change for defaults |
| 2026-10-30 | 3 | P3-4: trust_reference "all" averages over all other nodes, including removed ones | A4 is only combined with defaults |
| 2026-10-30 | 3 | P3-5: Phase 3 window metrics use rounds 100–139 for E1/E2/E4d/E6 and 75–119 for E3 (plus D12c separately for 75–85 and 86–119); stake lost is measured at the window end relative to the initial stake | Defines the new Phase 3 metrics |
| 2026-10-30 | 3 | P3-6: Theorem 2 bound per AEWMA attack run: α_min = min α over 100–139, ε̄ = mean honest pairwise \|x_i − x_j\| over rounds 90–99, w̄_pre = −K ln S at round 99; bound = max(1, ⌈(−ln τ − w̄_pre/K) / ((δ − ε̄) α_min / K)⌉), averaged over attackers | Paper gives the formula but not how to estimate its inputs |
| 2026-10-30 | 3 | P3-7: θ is always set to theta_multiplier × μ after building each configuration's parameters; A3 uses the default μ; only A5a and A7 recalibrate | PHASE3.md calibration rule |
| 2026-10-30 | 3 | P3-8: in Phase 3, E4's `run()` runs only the detection sweep; static's TtD is β-independent, so A2's β comparison uses static's E1 TtD on the same seeds | PHASE3.md lists E4d only |
| 2026-10-30 | 3 | P3-9: one raw CSV per (ablation, experiment) holding all of its configurations; the default rerun is labelled ablation "default" | File layout |
| 2026-10-30 | 3 | P3-10: robustness-matrix cells say "holds" / "fails" for the row's statement, with flips relative to the default reading in bold | PHASE3.md asked for holds/flips; this keeps both pieces of information |
| 2026-10-30 | 4 | P4-1: missing data: a value is carried forward for up to 3 rounds; after that the node is absent (excluded from σ_t, MIS, consensus; its pair weights frozen; trust and stake frozen; never flagged). A node that has not reported yet is absent, with trust 1.0. Weight freezing applies only to missing data: nodes removed by `remove_slashed` keep updating as in P1-7 | PHASE4.md rule, plus the two cases it leaves open |
| 2026-10-30 | 4 | P4-2: real-data calibration on training days 1–2 with AEWMA raw σ, no attack: μ = mean over rounds 288–575 of the mean weight over present pairs; K, θ, λ as D1/D4/D10; σ_calm = median σ_t over rounds 0–575; s = μ. Temperature K 16.68, θ 5.27, σ_calm 0.896, s 1.758 °C; humidity 36.73, 11.61, 2.162, 3.870 % | PHASE4.md |
| 2026-10-30 | 4 | P4-3: reference r_t = median of the clean, actually reported readings in round t (carried values not included); NaN rounds are excluded from the consensus error | PHASE4.md, made precise |
| 2026-10-30 | 4 | P4-4: static mean mode with missing data = pair sum / number of rounds both nodes were present (0 if never) | Generalizes D2; identical to sums/t when nothing is missing |
| 2026-10-30 | 4 | P4-5: `run_simulation` now generates its full report matrix in the P1-3 order and calls `run_engine`; `run_engine` returns the same dict with ground_truth None, attackers [], honest = all nodes, seed None, plus `absent`; `reports` holds the carried-forward values | Single engine path; equality and regression tests pass |
| 2026-10-30 | 4 | P4-6: fast engine by default (`ENGINE["fast"]`): numpy MIS degree counting with batched pick of nodes without live conflicts, `np.ix_` sub-matrix, cumsum-ordered D5 averages; loop versions kept as references; all bit-identical | PHASE4.md Step 0; 3.7× / 19× / 66× faster at N = 20 / 50 / 100 |
| 2026-10-30 | 4 | P4-7: humidity cleaning uses [0, 100] % and the same 5-unit rolling-median rule; humidity uses the temperature window and sensors | PHASE4.md says "the same for humidity" without giving its range |
| 2026-10-30 | 4 | P4-8: rounds are clock-aligned 5-min bins from 2004-02-28 00:00; the 7-day window may start at any round; ties broken by highest total coverage of qualifying sensors, then earliest | Selection rule details |
| 2026-10-30 | 4 | P4-9: 48 sensors qualify (brief expected 20–40); all 48 are kept, as the rule specifies | Early-March data is unusually complete |
| 2026-10-30 | 4 | P4-10: IoT metrics over the evaluation window (rounds 576–2015): D12c denominator excludes absent node-rounds; honest stake lost = 1 − stake(end) / stake(round 575); attacker stake lost relative to the round before the attack; TtD per D9 with T_switch = start round (never = T − start + 1); detection uses flags (only while present); MIS purity = share of rounds t ≥ start with any attacker in C_t | Defines the PHASE4.md metrics |
| 2026-10-30 | 4 | P4-11: seed r: rng = default_rng(r) draws attackers (uniform without replacement), then the start round, uniform in [864, 1727] (evaluation days 2–4); I5 draws the start, then the gradient point (uniform in the sensors' bounding box) or the burst noise; same seeds for all three methods | Common random numbers |
| 2026-10-30 | 4 | P4-12: I5 windows: event (24 or 12 rounds), after = next 144 rounds; recovery = first round after the event where mean trust is within 0.01 of the same method's event-free run; baselines for FPR and stake use the same rounds of that run | Real data has daily cycles, so a pre-event level is not a stable target |
| 2026-10-30 | 4 | P4-13: I2 bias at detection = r · (t_detect − start); I3 shares are pooled over attacker node-rounds that are present | Defines the PHASE4.md I2/I3 outputs |
| 2026-10-30 | 4 | P4-14: PHASE4.md mentions "I6" under Runs and seeds but defines none; nothing was run under that name | Brief inconsistency, noted rather than guessed |
| 2026-10-30 | 4 | P4-15: I4's ⌊N/3⌋ = 16 for N = 48 | PHASE4.md |
| 2026-10-30 | 5 | P5-1: method interface as in PHASE5.md, as a class with `__init__(name, options)`, `calibrate`, `step`. The harness passes copies of one round at a time, validates each output, feeds the training rounds through `step` as warm-up (as `run_engine` did in Phase 4), and runs every scenario from a deep copy of the method's state after the shared clean prefix (rounds 0–863, before any attack or event can start; exact for any causal method; the harness checks the prefix is unchanged). Flags are masked by presence, using the P4-1 carry-forward rule on the data (method-independent). The baseline wrappers re-implement `run_engine`'s round loop with the frozen `dtd.core` functions and match it exactly (test) | Makes the brief's interface concrete; the prefix copy halves runtime without changing results |
| 2026-10-30 | 5 | P5-2: `honest_flag_share` = mean over honest sensors of (flagged present rounds ÷ present rounds) over the evaluation window; the baseline's Eq. 12 stake (P4-10 definition) is kept as `honest_stake_lost_eq12` and excluded from comparisons | PHASE5.md stake rule |
| 2026-10-30 | 5 | P5-3: Window B = same rule as Window A with presence ≥ 80% (not 90%), starting ≥ 1 day after Window A: 2004-03-08 08:50 to 03-15 08:45, 39 sensors, 15.2% missing, including a 24 h network-wide outage over evaluation day 1 (ends about round 872, so attack starts in 864–872 can fall in its last hour). Calibrated on its own first 2 days (temperature s = 1.410 °C, K 13.39, θ 4.23, σ_calm 0.615; humidity s = 3.628 %). B4 uses ⌊39/3⌋ = 13 | At 90% only 9 sensors qualify after Window A (motes fail through March); Kashvi chose 80% over 9 sensors or a 5-day window |
| 2026-10-30 | 5 | P5-4: scorecard windows: `honest_fpr_round` is over the evaluation window, except for events (event rounds only); `ttd_hours` never-detected = (T − start + 1) × 5 min; `attacker_in_consensus` is over all rounds ≥ start (for on-off this includes off rounds, unlike Phase 4's on-round share); B0 rows are single deterministic runs (n = 1) | Defines PHASE5.md metrics |
| 2026-10-30 | 5 | P5-5: `consensus_shift` = mean \|ŷ_t(attacked) − ŷ_t(same method, no attack)\| over rounds ≥ start (events: event rounds), skipping NaN rounds. For a common-mode event it equals the real shift (3 s), which is correct behaviour, not an error | PHASE5.md |
| 2026-10-30 | 5 | P5-6: a sensor is "unaffected" by an event if its largest injected shift during the event is below 1 s. Common mode and noise bursts leave (almost) no unaffected sensors, so that column is mainly informative for the gradient event | PHASE5.md |
| 2026-10-30 | 5 | P5-7: operating curves change only K (and λ = 1/K) with the trust target; θ = 3μ does not depend on the target (D4). Targets 0.80/0.85/0.95/0.97 were run; 0.90 reuses the main scorecard rows (same seeds and code path) | PHASE5.md B5 |
| 2026-10-30 | 5 | P5-8: `compare.py` picks the strongest baseline per row and metric by mean, judges by interval overlap (P2-6), defaults to Window A, and needs `--windows=B` explicitly | PHASE5.md B6 and the Window B rule |
| 2026-10-30 | 5 | P5-9: the attack layer takes an optional `spec["sign"]` (default +1) so that −δ biases and negative drifts are possible; Phase 4 behaviour is unchanged (frozen test) | PHASE5.md B1/B2 "both signs"; Phase 4 forbade negative drift rates |
| 2026-10-30 | 5 | P5-10: git repository initialized; `.gitignore` excludes `data/raw/`, `.venv/`, caches and the paper PDF (the publisher's copy, so it is not published by accident); local git identity Kashvi Gupta; tag `baseline-v1` on the freeze commit; nothing pushed | PHASE5.md Part A |
| 2026-10-30 | 5 | P5-11: `load_dataset(name, window="A")`; `prepare_data.py` builds both windows and never rewrites existing prepared files (Window A arrays verified byte-identical after the change) | Window B without touching Window A |
| 2026-10-30 | 5 | P5-12: requirements pinned to the full installed set (`uv pip freeze`) | PHASE5.md Part A |
| 2026-10-31 | 6 | P6-1: `spec_profile` selects one interpretation (`historical_v1`, `paper_literal`, `paper_prose_gamma`; `dtd/config.py`). New switches `mis_solver`, `trust_average` and `check_invariants` default to the v1 values, so `default_params()` and baseline-v1 behave exactly as before. Every v2 raw row records the profile and a configuration hash; resuming refuses rows with a different hash | DTD_FULL_IMPLEMENTATION_CHECKLIST.md Sec. 1 |
| 2026-10-31 | 6 | P6-2: Definition 2 is implemented as an exact maximum independent set (`dtd/mis.py` `exact_mis_search`: branch and bound with a clique-cover bound and forced isolated nodes; first pass finds the size, second pass finds the lexicographically smallest maximum set). Budget 2,000,000 search calls, then greedy fallback recorded as uncertified (never happened). Greedy remains only in `historical_v1` | The audit counterexample shows greedy is maximal, not maximum (3 vs 4 nodes) |
| 2026-10-31 | 6 | P6-3: literal Eq. 1 (`trust_average = "literal"`): w̄_i = Σ_{j∈C_t} w_ij / \|C_t\| with w_ii = 0, the same formula for members and non-members. A singleton member gets w̄ = 0. An empty C_t (all nodes absent or removed) leaves trust undefined: previous scores are held, no one is flagged, `trust_defined` = False | Paper p. 6 |
| 2026-10-31 | 6 | P6-4: two static tracks, both always reported: A = literal Eq. 2 raw sums in both graph and trust; B = time-averaged (labelled not literal). The benchmark adds `dtd_v2_static_raw` and `dtd_v2_static_mean` | Checklist Sec. 2.3 |
| 2026-10-31 | 6 | P6-5: `paper_literal` uses γ on the variance (Eq. 5); the Sec. 7.1 prose reading is the separate profile `paper_prose_gamma`, never mixed into the primary table | D7 |
| 2026-10-31 | 6 | P6-6: v2 metrics: detection from `flagged` with censoring (`dtd/metrics.py` `detection_record`; a never-detected attacker is censored at 40, not a 41-round delay); D12a/b/c with present-node denominators, D12c primary; per-node recovery against the node's own trust at t_start − 1 (Eq. 8), with hold 1 and 3; Kaplan–Meier and the restricted mean for censored delays; paired per-seed differences for method and trend comparisons | Checklist Sec. 4 |
| 2026-10-31 | 6 | P6-7: v2 verdicts are three separate columns (numeric level, direction, trend); estimands that differ from the paper's (D12c) are "not directly comparable"; only preprint targets are used | Checklist Sec. 7 |
| 2026-10-31 | 6 | P6-8: baseline-v2 is a separate frozen record (`baseline/FROZEN_V2.json`, `tests/test_frozen_v2.py`) with four IoT variants (`dtd_v2_aewma_raw`, `dtd_v2_aewma_norm`, `dtd_v2_static_mean`, `dtd_v2_static_raw`). `FROZEN.json` and the `baseline-v1` tag are untouched. `compare.py` still compares with v1 by default; `--baselines=v2` compares with v2. Which baseline VAD-Trust is judged against is Kashvi's decision | Checklist Sec. 9 |
| 2026-10-31 | 6 | P6-9: **corrects P2-7.** The paper places its E5 FPR endpoints explicitly: "0.4% (N = 20) to 0.8% (N = 100)" and static "7.1% at N = 20, increasing to 11.3% at N = 100" (pp. 17–18). `experiments/summarize.py` now uses N = 20 and gives N = 10 no target; `results/phase2/summary/paper_vs_ours.csv` was regenerated from unchanged raw files; the verdicts are unchanged (all still "contradicts"); erratum in PHASE2_REPORT.md | Mis-assignment found in the audit |
| 2026-10-31 | 6 | P6-10: round order follows Algorithm 1 (MIS on this round's weights, then trust for all nodes from that C_t, then slash, then median). Fig. 2 shows trust before MIS, which would need the previous round's C_t; Eq. 1 defines trust from C_t of the same round | Fig. 2 vs Algorithm 1 |
| 2026-10-31 | 6 | P6-11: E5 v2 adds N = 40 (\|A\| = 6) and N = 60 (\|A\| = 9), where 15% is an exact integer; N = 10 and N = 50 use 2 (20%) and 8 (16%) attackers as before | Checklist Sec. 6 |
| 2026-10-31 | 6 | P6-12: theory-check conventions: Property 1 uses S at round 99 and α in the switch round (round 100); Theorem 2 uses α_min over rounds 100–139, w̄_pre = −K ln S_99 and ε̄ = mean honest disagreement over rounds 90–99; Theorem 3 is checked with both σ_normal readings (raw 0.0188, normalized 1); Property 2's c is reported as the smallest c that satisfies Eq. 7 rather than chosen | Checklist Sec. 3, so no constant is picked after seeing results |
| 2026-10-31 | 6 | P6-13: `remove_slashed` semantics documented, not changed: removal takes effect from the next round; removed nodes leave σ_t, the MIS and the consensus; their weights, trust and stake keep updating (they cannot affect others, because trust averages over C_t). Removal stays off in every profile | Checklist Sec. 2.5; changing it would alter Phase 3 A8 |
| 2026-10-31 | 6 | P6-14: the paper PDF was read for this phase with pypdf in a throwaway environment in the session scratchpad, not a project dependency | Needed exact wording of Eqs. 3–8 and 13–17 |
| 2026-10-31 | 6 | P6-15: no PHASE5_REPORT.md exists; Phase 5 is documented by BASELINE_SUMMARY.md, README.md and Sections 14–15 of this file | Checklist Sec. 10 asks not to invent one |
