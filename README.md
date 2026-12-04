# Dynamic Trust Decay: reimplementation, IoT evaluation and benchmark

This repository reimplements the trust mechanism of Ababneh, Almi'ani, Abasi and Kumar, *"Dynamic Trust Decay: Adaptive Profiling Mechanism for Blockchain Oracles"* (Research Square preprint, 2026; Cluster Computing 29:725, 2026). It was written from the paper's equations, not from the authors' code, as the baseline for a B.Tech project on trust management for IoT (VAD-Trust, by Kashvi Gupta, MNIT Jaipur).

- **What was found:** [BASELINE_SUMMARY.md](BASELINE_SUMMARY.md) (start here)
- **Every decision and its reason:** [narrative.md](narrative.md) (single source of truth)
- **Phase reports:** [PHASE1_REPORT.md](PHASE1_REPORT.md), [PHASE2_REPORT.md](PHASE2_REPORT.md), [PHASE3_REPORT.md](PHASE3_REPORT.md), [PHASE4_REPORT.md](PHASE4_REPORT.md)
- **The frozen baseline:** [baseline/FROZEN.json](baseline/FROZEN.json), git tag `baseline-v1`
- **Phase 6, paper fidelity:**
  - [PHASE6_REPORT.md](PHASE6_REPORT.md): report
  - [PAPER_COVERAGE.md](PAPER_COVERAGE.md): every paper element, its status, code and tests
  - [THEORY_VALIDATION.md](THEORY_VALIDATION.md): theorems and properties checked, with counterexamples
  - [PAPER_VS_OURS_METHODS.md](PAPER_VS_OURS_METHODS.md): estimands and verdict rules
  - [REPRODUCIBILITY.md](REPRODUCIBILITY.md)
  - [baseline/FROZEN_V2.json](baseline/FROZEN_V2.json): baseline-v2

## Scope

This is a complete implementation of the paper's specified simulation logic, with documented interpretation variants. It is not a verified reproduction of every number in the paper.

Excluded on purpose:

- the Solidity contract (Sec. 6)
- Ethereum / on-chain execution
- the Table 2 gas-cost benchmarks
- the historical ETH/USD ingestion pipeline (Sec. 7.1)

What is evaluated instead: reproducible synthetic oracle reports, plus a separately labelled extension on Intel Berkeley Lab IoT data.

Each run uses one interpretation profile (`dtd/config.py`):

| Profile | What it is |
|---|---|
| `historical_v1` | baseline-v1, frozen |
| `paper_literal` | the equations as written: exact MIS, Eq. 1 averaged over \|C_t\|, raw Eq. 2 sums, γ on the variance |
| `paper_prose_gamma` | `paper_literal` with γ on the standard deviation |

## Install

Python 3.13 (tested with 3.13.5). With [uv](https://docs.astral.sh/uv/):

```
uv venv .venv --python 3.13
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m pytest -q
```

Or `make install` then `make test`. Any virtual environment works; `requirements.txt` pins exact versions (numpy 2.5.4, matplotlib 3.11.2, pytest 9.2.0 and their dependencies). The test suite includes `tests/test_frozen.py`, which reruns a fixed set of baseline runs and fails if any result differs from `baseline/FROZEN.json`.

## Layout

| Folder | Contents |
|---|---|
| `dtd/` | The method: equations (`core.py`), greedy MIS (`mis.py`), calibration, the engine (`simulation.py`: `run_simulation` for synthetic data, `run_engine` for any report matrix) |
| `experiments/` | Phase 2 (paper experiments E1–E6) and Phase 3 (`ablations/`) |
| `iot/` | Phase 4: Intel Berkeley Lab data preparation, real-data calibration, attack layer, experiments I0–I5 |
| `baseline/` | The frozen baseline records (v1 and v2) and the scripts that write them |
| `experiments/v2/` | Phase 6: E1–E6 per profile, sensitivity study, summaries, verdicts, figures |
| `theory/` | Phase 6: executable checks of Eqs. 3–8, 13–17, Theorems 1–4, Properties 1–3 |
| `audit/` | Phase 6: coverage matrix source, independent recomputation, mutation check, manifest |
| `benchmark/` | Phase 5 harness: method interface, scenarios B0–B5, scorecard, operating curves, comparison tool, summary figures |
| `tests/` | pytest suite (all phases) |
| `data/` | `raw/` (downloaded, git-ignored) and `prepared/` (Window A and B arrays, notes) |
| `results/` | Raw CSVs, summaries and figures for every phase |

## Rerun each phase

All runners resume: rows already in a raw CSV are skipped. To recompute from scratch, delete that phase's `results/.../raw/` folder first. The times below are total compute on an 8-core Apple laptop; the runners were split over parallel processes. Phases 2 and 3 were timed before the Phase 4 engine speed-up (3.7–70× faster, bit-identical), so they now run faster.

| Phase | Command | Compute |
|---|---|---|
| 1. Engine sanity runs | `.venv/bin/python run_phase1.py` | < 1 min |
| 2. Paper experiments E1–E6 | `.venv/bin/python experiments/run_all.py` | 29 min (before speed-up) |
| 3. Ablations A1–A11 | `.venv/bin/python experiments/ablations/run_ablations.py`, then `summarize_ablations.py` and `make_ablation_figures.py` in the same folder | 27 min (before speed-up) |
| 4. IoT data and experiments | `.venv/bin/python iot/run_all.py` (downloads the data on first use, about 1 min to prepare) | 19.5 min |
| 5. Benchmark | see below | 7,348 runs: about 35 min estimated on one core. As run (10 processes on 8 cores), 91 min of process time and 11.5 min wall-clock |
| Frozen record | `.venv/bin/python baseline/make_frozen.py` (only when deliberately releasing a new baseline version) | < 1 min |
| 6. E1–E6 per profile | `make v2 PROFILE=paper_literal` (also `paper_prose_gamma`, `historical_v1`), then `make v2-summary` | about 13 min compute per profile (38 min for all three; 6 min wall in 9 processes) |
| 6. Theory checks | `make theory` | 1.5 min |
| 6. Sensitivity (one change at a time from `paper_literal`) | `make sensitivity` | 7 min compute |
| 6. Benchmark v2 variants | `run_benchmark.py --methods=dtd_v2_aewma_raw` (etc.), `--scope=operating --methods=...` | see PHASE6_REPORT.md |
| 6. Audit | `make audit`, `make coverage` | about 2 min |
| baseline-v2 record | `make frozen-v2` (only when releasing a new v2 version) | 1 min |

## The benchmark

```
.venv/bin/python benchmark/run_benchmark.py                      # B0–B5, all registered methods, Windows A and B
.venv/bin/python benchmark/run_benchmark.py --scope=operating    # baseline operating curves (Window A)
.venv/bin/python benchmark/scorecard.py                          # results/benchmark/scorecard.csv, operating_points.csv
.venv/bin/python benchmark/operating_curves.py                   # results/benchmark/figures/
.venv/bin/python benchmark/compare.py --method NAME              # NAME vs the strongest baseline, Window A
.venv/bin/python benchmark/summary_figures.py                    # results/summary_figures/
```

Useful options for `run_benchmark.py`: `--methods=a,b`, `--windows=A` (or `A,B`), `--targets=0.8,0.95` (operating scope).

### Adding a new method (for example VAD-Trust)

1. Create `benchmark/methods/my_method.py` with a class that has:
   - `__init__(self, name, options)`. `options["trust_target"]` carries the operating point. A new method maps this value (0.80–0.97) to its own sensitivity setting, so that it can be drawn on the same operating-curve axes.
   - `calibrate(self, train_reports, train_available)`. It receives **only** the training window (the first 2 days, T × N arrays).
   - `step(self, reports_t, available_t)`. It is called once per round, in order, with one round only (length-N arrays). It returns a dict with `trust` (length N), `flagged` (bool, length N), `consensus_set` (sorted list of node ids) and `consensus` (float, or NaN).
2. Register the class in `benchmark/methods/__init__.py` (`METHODS["my_method"] = MyClass`).
3. Run `run_benchmark.py --methods=my_method --windows=A`, then `run_benchmark.py --scope=operating --methods=my_method`, then `scorecard.py`, then `compare.py --method my_method`.
4. `compare.py` compares with baseline-v1 by default. `compare.py --method my_method --baselines=v2` compares with the baseline-v2 variants (exact MIS, literal Eq. 1; `dtd_v2_*`). Choose one before tuning, and never switch comparators midway.

The harness checks every output and passes copies of one round at a time, so a method cannot see future data. Runs share a clean prefix (rounds 0–863, before any attack or event can start). This is exact for any method whose state depends only on the rounds it has seen.

### Comparison rules

1. **Strongest baseline per metric.** For every scenario row and metric, the new method is compared with whichever of the three baseline variants (AEWMA raw σ, AEWMA normalized σ, static mean) has the best mean on that metric. The verdict is *better*, *worse* or *no clear difference*, using non-overlapping 95% intervals (rule P2-6).
2. **Operating curves.** Floor and false flags move together with the calibration (trust target). A new method must be shown on the same axes as `results/benchmark/figures/operating_curve.png` and `operating_curve_drift.png`, over a range of its own operating points, not at a single chosen point.
3. **Cost to honest sensors** is measured the same way for every method: the share of rounds an honest sensor is flagged (`honest_flag_share`). The baseline's own stake (Eq. 12) depends on its K, so it is kept only as a separate column for the baseline.
4. **Window A / Window B rule.** Every design choice for a new method (thresholds, window lengths, any tuning) may be made **only on Window A** (29 Feb – 7 Mar 2004, 48 sensors). **Window B** (8–15 Mar 2004, 39 sensors, includes a 24 h network outage) is the held-out test. It is used **once**, for the final comparison: `compare.py --method NAME --windows=B`. Its baseline results are already computed and must not be used for tuning.

### Scorecard metrics

| Metric | Meaning | Better |
|---|---|---|
| detection_rate | % of attackers ever flagged after the attack starts | higher |
| ttd_hours | time to detection (never = time to the end of the run) | lower |
| bias_at_detection_s | drift: injected bias when first flagged, in units of s | lower |
| honest_fpr_round | honest sensor-rounds flagged ÷ present honest sensor-rounds (events: during the event) | lower |
| honest_flag_share | mean share of rounds an honest sensor is flagged (evaluation window) | lower |
| attacker_in_consensus | % of attack rounds with any attacker inside the consensus set | lower |
| consensus_shift | mean \|attacked output − same method's no-attack output\| over attack (or event) rounds | lower |
| event_flag_share_strict / _unaffected | events: % of sensors flagged during the event + 12 h; all sensors / only those shifted by less than 1 s | lower |
| recovery_rounds | events: rounds until mean trust is within 0.01 of the no-event run | lower |

s is the window's own calibration unit μ (Window A temperature: 1.758 °C; Window B: 1.410 °C).
