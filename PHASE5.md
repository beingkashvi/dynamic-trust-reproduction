# Phase 5 brief for Claude Code: Freeze the baseline, build the benchmark, write the handoff

## Before you start

1. Read `narrative.md` in full (Sections 12–14 and the whole decision log). Then read `PHASE4_REPORT.md` Sections 3–6, and skim PHASE1–3 reports for anything you need to cite.
2. Follow narrative.md Section 10 (code style) strictly.
3. **No new method and no change to the baseline's behaviour.** Phase 5 packages what exists, closes a few open questions from Phase 4, and builds the harness that VAD-Trust will later be evaluated in. New decisions get IDs P5-1, P5-2, …
4. If anything conflicts with the code, or a step would change a Phase 1–4 result, stop and ask me.

## Goal of Phase 5

Three deliverables:
1. **A frozen baseline**: the paper's method (three variants) with locked settings, calibration values, data hashes and a reproducible run, so the numbers can't drift later.
2. **A benchmark harness**: fixed scenarios, a fixed scorecard and a plug-in interface, so any new method (VAD-Trust) can be dropped in and compared fairly against the frozen baseline with one command.
3. **BASELINE_SUMMARY.md**: a plain-language summary of everything found, for Kashvi to present to her project guide as the motivation for VAD-Trust.

## Part A: Freeze the baseline

1. Create `baseline/FROZEN.json` with everything needed to rerun the baseline exactly:
   - the three variants (AEWMA-raw, AEWMA-norm, Static-mean) and every parameter value
   - D1–D15 and every P-decision that affects behaviour, referenced by ID
   - calibration values per data window and variable (μ, K, θ, λ, σ_calm, s)
   - SHA-256 of the raw data files and of the prepared .npz files
   - the engine mode (fast) and the Python, numpy and matplotlib versions
2. Pin exact package versions in `requirements.txt` (the versions currently installed).
3. Add `tests/test_frozen.py`. It loads FROZEN.json, reruns a small fixed set of runs (Phase 1 seed-42 whitewashing, Phase 4 I0 for temperature, and I1 at δ = 20 s for seeds 0–2) and checks the outputs equal stored values. This is the guard that the baseline never changes.
4. If the project is a git repository: commit everything and tag it `baseline-v1`. Do not push. If it isn't a repository, initialize one first (with a sensible .gitignore that excludes `data/raw/`, `.venv/` and caches), then commit and tag.

## Part B: The benchmark harness

### B1. Method interface (P5-1)

Every method, baseline or new, implements the same small interface in `benchmark/methods/`:

- `calibrate(train_reports, train_available)`: sees **only** the training window. Returns nothing; the method stores what it needs.
- `step(reports_t, available_t)`: called once per round, in order. It returns a dict with `trust` (length N), `flagged` (bool, length N), `consensus_set` (sorted list of node ids) and `consensus` (a float, or NaN if none).

The method must not see future rounds; the harness enforces this by only ever passing one round.

Stake (P5-2): Eq. 12 depends on K, which differs between methods, so it can't be used to compare them. Instead, **the harness measures the cost to honest nodes as the share of rounds each one is flagged**, computed the same way for every method. For the baseline variants only, the baseline's own Eq. 12 stake numbers are kept as a separate column.

Wrap the existing engine as three methods: `dtd_aewma_raw`, `dtd_aewma_norm`, `dtd_static_mean`. Add a test that, on the Phase 4 temperature data, the step-by-step wrappers give exactly the same trust, flags, consensus sets and consensus values as `run_engine` for I0 and for I1 seeds 0–2.

Also add a trivial reference method, `median_only` (trust always 1, never flags, consensus = median of all available reports). It is a sanity floor: any trust method should beat it on attack scenarios.

### B2. Data windows (P5-3)

- **Window A (development)**: the Phase 4 window, unchanged.
- **Window B (held-out test)**: a second 7-day window chosen by the same rule as Phase 4, restricted to start at least 1 day after Window A ends. Use the same cleaning. Its sensor set may differ. Calibrate on its own first 2 days.
- Record both in FROZEN.json and write `data/prepared/WINDOW_B_NOTES.md`.
- **Rule for later**: design choices for VAD-Trust may only be tuned on Window A. Window B is used once, for the final comparison. Write this rule in the README and in narrative.md.

### B3. Fixed scenarios

All attack and event scenarios use R = 30 seeds (0–29) and the Phase 4 attack layer and seed rules (P4-11). Each scenario runs on both windows. s is the window's own μ.

| ID | Scenario | Settings | Variables |
|---|---|---|---|
| B0 | No attack | – | temperature, humidity |
| B1 | Constant bias | δ/s ∈ {2, 5, 10, 20}, **both signs** (+δ and −δ), \|A\| = 3 | temperature; humidity at ±5 and ±20 |
| B2 | Drift | reaches 20s after 12 h, and after 48 h; both signs; \|A\| = 3 | temperature; humidity (+ only) |
| B3 | On-off | δ = 10s; (k, m) ∈ {(1, 1), (1, 3), (1, 10)}; \|A\| = 3 | temperature |
| B4 | Collusion | δ = 10s; \|A\| ∈ {3, 8, ⌊N/3⌋} | temperature |
| B5 | Events | common mode +3s for 2 h (sanity); spatial gradient g = 20s for 2 h; noise burst 5s for 1 h | temperature |

These close Phase 4 open questions 3 (a second window), 4 (negative biases) and 5 (humidity for drift).

### B4. The scorecard (P5-4)

For every (scenario setting, variable, window, method), one row with mean and 95% interval (P2-5) for:

| Metric | Meaning | Better |
|---|---|---|
| detection_rate | share of attackers ever flagged after the start | higher |
| ttd_hours | TtD (D9) in hours; never detected = time to end | lower |
| bias_at_detection_s | drift only: injected bias when first flagged, in units of s | lower |
| honest_fpr_round | D12c: honest node-rounds flagged ÷ present honest node-rounds | lower |
| honest_flag_share | the harness's method-independent "stake lost": mean share of rounds an honest node is flagged | lower |
| attacker_in_consensus | share of attack rounds with any attacker in the consensus set | lower |
| consensus_shift | **new (P5-5)**: mean \|ŷ_t(attacked run) − ŷ_t(same method, same seed, no attack)\| over attack rounds. Measures how far the attack moved the method's own output, without favouring large consensus sets (Phase 4 open question 7). | lower |
| event_flag_share_strict | events: share of honest sensors flagged during the event + 12 h | lower |
| event_flag_share_unaffected | events: the same, counting only sensors whose injected shift was below 1s (P5-6). The difference from "strict" shows how much flagging goes to sensors that really read a local event, which is Phase 4 open question 6. Report both; VAD-Trust's objective decides which matters. | lower |
| recovery_rounds | events: as P4-12 | lower |

Write `benchmark/scorecard.py`, which produces `results/benchmark/scorecard.csv` for every method present.

### B5. Operating curves (P5-7)

Phase 4 showed that the detection floor is set by the calibration rule (threshold = 8.7 μ at trust target 0.9), and Phase 3 A5a showed that K moves floor and false flags together. So a fair comparison must not depend on one arbitrary operating point.

- For each baseline variant, sweep trust_target ∈ {0.80, 0.85, 0.90, 0.95, 0.97} (recalibrating K and θ on the training window each time).
- At each operating point, run on Window A temperature: B0, B1 (+δ at 2, 5, 10), B2 (12 h, +), B5 gradient.
- Plot `operating_curve.png`: x = honest_fpr_round under B5 gradient (and B0 as a second panel), y = detection_rate at δ = 5s, plus a second figure with y = bias_at_detection_s for drift. One line per method, one point per trust target.
- A new method should later be shown on the same axes. Write this requirement into the README's comparison rules.

### B6. Comparison tool (P5-8)

`benchmark/compare.py --method NAME` compares a method's scorecard against the **strongest baseline per metric**: for each row, the baseline variant with the best mean on that metric. Verdict per row, using the interval rules from P2-6: **better**, **worse**, **no clear difference**. Output a CSV and a short markdown table. Run it once now with `median_only` as the "new method", to show it works.

### B7. Runtime

Estimate first. If the whole of Part B is over 60 minutes, tell me and propose which scenarios or R to reduce. Never change R silently. Make everything resumable, as in earlier phases.

## Part C: Figures for the summary

Regenerate a small set of clean, consistently styled figures into `results/summary_figures/` (reuse existing data; rerun nothing beyond Part B):
1. Synthetic: E1 whitewashing (attacker trust over rounds, AEWMA vs static)
2. Synthetic: FPR vs γ under the default reading and the paper-favourable reading (A11)
3. Synthetic: the recovery-speed vs honest-stake-lost trade-off across readings (one point per reading)
4. IoT: detection rate vs δ/s, both signs, both windows
5. IoT: drift bias at detection
6. IoT: operating curve (from B5)
7. IoT: the I0 timeline (σ_t, α, consensus-set size over days)

## Part D: BASELINE_SUMMARY.md

Audience: Kashvi's B.Tech project guide, who has not read the earlier reports. Plain language, about 4–6 pages, figures embedded. Structure:

1. **The paper in one paragraph**, and what it claims (with its numbers).
2. **What we did**: reimplemented from the equations; why not the authors' code (one neutral sentence); the 15 decisions (one short table, linking to narrative.md); synthetic reproduction, ablations, then real IoT data.
3. **What holds, what depends on interpretation, what we could not reproduce** — three short lists, each item with one number and a figure reference. Neutral wording throughout; no accusations.
4. **What happens on real IoT data**: the Phase 4 carry-over table, simplified to about 8 rows, plus the Window B check from Part B (does each main finding hold on the held-out window?).
5. **The gaps** that motivate VAD-Trust, with evidence (from Phase 4 Section 5, updated with Part B). Gaps only; no solution.
6. **The benchmark**: what a new method must report, the comparison rules (strongest baseline per metric, operating curves, Window B used once), and how to run it.
7. **Limitations**: synthetic oracle setting; one building and two windows; our decisions where the paper is silent; temperature and humidity only; no on-chain part.
8. **Talking points**: 6–8 one-line bullets Kashvi can say aloud to explain the work in 2 minutes.

## Part E: README.md

Replace or create the project README: what the project is, how to install (pinned requirements), how to rerun each phase, how to run the benchmark and compare a new method, the Window A / Window B rule, and the total runtime of each part.

## Rules

- Do not change the baseline's behaviour. The frozen test and all earlier tests must pass.
- No tuning on Window B. Window B results for the baselines are computed once and reported as they come out.
- Report results plainly, including any finding that does **not** hold on Window B.

## Definition of done

- [ ] `pytest` passes: all earlier tests, plus the frozen test, the wrapper-equality test and harness tests (causality: a method only ever receives one round at a time; scorecard metrics on a small hand-made example)
- [ ] `baseline/FROZEN.json`, pinned `requirements.txt`, and the git tag `baseline-v1`
- [ ] Window B prepared and documented
- [ ] `results/benchmark/scorecard.csv` for the three baseline variants and `median_only`, on both windows
- [ ] Operating-curve figures; `compare.py` demo output for `median_only`
- [ ] The 7 summary figures
- [ ] `BASELINE_SUMMARY.md` (8-part structure) and `README.md`
- [ ] narrative.md updated: Phase 5 status; P5 decisions in the decision log; a new Section 15 "Handoff to VAD-Trust" with the interface, the comparison rules and the Window A / B rule; Section 14 gets a short "Window B" note saying which findings held
