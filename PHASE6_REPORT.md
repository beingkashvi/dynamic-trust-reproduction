# Phase 6 report: completing the paper-faithful implementation

This phase works through `DTD_FULL_IMPLEMENTATION_CHECKLIST.md`.

**The goal.** The goal is a complete, auditable implementation of everything in the preprint that can be simulated. That means every equation, definition, property, theorem and experiment has code, a test or check, a paper location and a verdict. Where the paper is wrong or self-contradictory, the result is recorded with a counterexample; nothing was tuned to make it pass.

**baseline-v1 is untouched:**
- `baseline/FROZEN.json` is unchanged and the `baseline-v1` tag stays where it was.
- `tests/test_frozen.py` passes.
- Every Phase 1–5 raw result is unchanged.

**What is new** sits behind explicit switches:
- three interpretation profiles
- a new versioned baseline (baseline-v2, `baseline/FROZEN_V2.json`)
- new output folders `results/v2/`, `results/theory/` and `results/audit/`

## 1. What changed in the implementation

| Paper element | baseline-v1 | paper_literal (new primary) | Why |
|---|---|---|---|
| Def. 2: consensus set = **maximum** independent set | greedy minimum-degree heuristic (a maximal set) | exact maximum independent set (branch and bound), ties to the lexicographically smallest node list | greedy can miss the optimum: on the audit's 9-report graph it picks 3 nodes where 4 are possible (`tests/test_graph_spec.py`) |
| Eq. 1: w̄ = (1/\|C_t\|) Σ_{j∈C_t} w_ij | average over C_t without the node itself; fall back to all nodes if empty (D5) | literal: denominator \|C_t\|, w_ii = 0, the same formula for every node; empty C_t → trust undefined (held, never flagged) | the paper's formula |
| Eq. 2: w_t = w_{t−1} + \|x_i − x_j\| | time-averaged sums w/t ("mean", D2) | **track A**: raw sums in both the graph and Eq. 1. **Track B**: time-averaged, labelled not literal. Both are always reported | the paper's formula; track B kept as the fair comparator |
| Eq. 5 vs Sec. 7.1: γ | multiplies the std (prose) | multiplies the variance (Eq. 5). The prose reading is the separate profile `paper_prose_gamma` | the two readings give opposite FPR conclusions |
| TtD for an attacker never detected | counted as 41 rounds | detected yes/no, delay only if detected, censored at 40 observed rounds; Kaplan–Meier and restricted mean | a never-detected attacker is not a 41-round detection |
| FPR | D12a/D12b from trust < τ | D12a/b/c from flags, with present-node denominators; D12c (node-round rate) primary | the paper never defines its FPR |

**How the new switches behave.**
- **Defaults are unchanged.** `mis_solver`, `trust_average` and `check_invariants` default to the v1 values, so `default_params()` reproduces baseline-v1 exactly.
- **Profiles select interpretations.** `profile_params("paper_literal")` and `profile_params("paper_prose_gamma")` pick the new readings. Every v2 raw row records its profile and a configuration hash.
- **The exact solver never fell back.** It certified the optimum in every round of every run: synthetic N up to 100 and IoT N = 48, about 30,000 runs. It is 1.7× slower than greedy per synthetic run (0.035 s vs 0.020 s) and about 2.5× slower on IoT runs.

## 2. The paper's experiments under the literal equations

Full tables:
- `results/v2/paper_vs_ours_primary.csv`: `paper_literal`, 72 claims
- `results/v2/paper_vs_ours_sensitivity.csv`: the other two profiles

Figures: `results/v2/<profile>/figures/fig3`–`fig6`. Estimands and verdict rules are defined in PAPER_VS_OURS_METHODS.md. The table gives the means with 95% intervals. Track A is literal Eq. 2; track B is time-averaged.

| Paper claim (preprint) | paper_literal | paper_prose_gamma | historical_v1 |
|---|---|---|---|
| E1 TtD: static 9.0 vs AEWMA 1.7 (81% faster) | AEWMA 1.0 (100% detected). Track B 6.62 [6.56, 6.67]: 84.9% faster. Track A 1.0, but it flags 86% of honest node-rounds before the attack | same (no volatility in E1) | AEWMA 1.0, track B 6.62 |
| E2 FPR at 5×: static 7.1% vs AEWMA 0.4% | **AEWMA 0%, track B 0%** (no clear difference). Track A 95% (100% in v1) at every γ, including 1× | **AEWMA 87.3% D12a / 5.3% D12c vs track B 0%** (opposite direction) | AEWMA 85.2% / 4.8%, track B 0% |
| E2 FPR at 1×: 0% for both | AEWMA 0%, track B 0% (matches); track A 95% | same | same |
| E3 pre-crash trust 0.92 | 0.905 (AEWMA), 0.903 (track B) | same | 0.901 / 0.898 |
| E3 AEWMA recovers in 3–5 rounds (averaged curve) | **3 rounds** (matches) | **4 rounds** (matches) | 4 rounds |
| E3 static stays at about 0.78 | track B 0.853, does not recover; track A 0.05 throughout | track B 0.588 | 0.568 |
| E4 β = 1 "safe zone" at 5× | AEWMA FPR 0% at every β and γ | 88.1% D12a at β = 1 | 85.9% |
| E4 higher β lowers FPR at 5× | no clear trend (all 0) | same trend (92.0% → 80.4%, β 0.1 → 2.0) | same trend |
| E4 higher β slows detection | no clear trend (TtD 1 at every β) | same | same |
| E5 TtD 1.7–2.1 at N = 10–100 | 1.0 at every N (different level) | same | same |
| E5 FPR at 5×, AEWMA: 0.4% (N = 20) → 0.8% (N = 100) | 0% at every N | 88.1% → 76.2% D12a: falls (opposite trend) | 85.9% → 72.6% |
| E5 edges at N = 100: 4,950 | 4,950 (matches) | same | same |
| E6 TtD 1.7 / 2.3 / 3.1 at \|A\| = 3 / 5 / 7; static 9.2 at 7 | AEWMA 1.0 / 1.0 / 1.0; track B 6.63 at 7 | same | same |
| E6 σ at the attack round rises with \|A\| and α falls | same trend (σ 1.07 → 1.43; α 0.39 → 0.33) | same | same |

**What the literal equations change:**
- **Detection speed holds in every profile.** AEWMA catches every attacker (δ = 3) in the first attacked round, and time-averaged static takes 6.6 rounds. The paper's exact values (1.7, 2.3, 3.1, 9.0) are not reproduced under any reading, and the trends with β and |A| do not appear in TtD.
- **The FPR claim is not reproduced under any reading:**
  - With literal γ (variance), AEWMA and time-averaged static both flag 0% at every γ.
  - With prose γ, AEWMA flags 87% of honest nodes (D12a) and static none: the opposite of the paper.
  - Literal Eq. 2 with the shared K flags 95% of honest nodes even in calm conditions, so the paper's 7.1% cannot come from it either.
- **Flash-crash recovery matches.** It takes 3 rounds under literal γ and 4 under prose γ. But under `paper_literal`, AEWMA flags 86.5% of honest nodes during the crash and they lose 75% of their stake. Time-averaged static flags none and loses nothing, but never recovers.
- **The exact MIS changes almost nothing.** In synthetic runs, exact and greedy give the same E1/E2/E3 numbers to three decimals (Section 4). The difference is fidelity to Definition 2, not the results.
- **E5 FPR targets.** The paper's 0.4% / 7.1% belong to N = 20, not N = 10. The v1 verdict table had placed them at N = 10 (decision P2-7). That is corrected (P6-9); the verdicts are unchanged.

## 3. Theory

See THEORY_VALIDATION.md for the tables. In short:

**Counterexamples found:**
- **Theorem 2:** at δ = 0.1 the bound says 3.1 rounds, but 0 of 300 attackers are flagged in 40 rounds. The proof's per-round increment is wrong: the EWMA saturates at δ.
- **Property 1:** its bound has no δ in it.
- **Property 3 / Theorem 4, per node:** only 39% of honest nodes are within 0.01 of their own pre-crash trust after 3 rounds, and only 55% with no crash at all.
- **Definition 4 / Eq. 3 under literal Eq. 2:** there is no 1/t effect; the 1/t law needs time-averaged weights.

**Holds only with assumptions the paper does not state:**
- **Theorem 1:** with adaptive α the weight converges to E[αd]/E[α]; in a stationary noise mixture that is 35% below μ_d.
- **Eq. 4:** holds for time-averaged static, but is loose by 2–7×.
- **Eq. 14:** exact only once the initial-weight remainder is included.

**Depends on the γ reading:** Theorem 3 holds trivially with literal γ and is violated at γ = 3–5 with prose γ.

**Under-specified:**
- Property 2 is vacuous, because c is existential.
- "α < 0.1 only above 7σ_normal" and "at 5×, α ≪ α_base" are true only with normalized σ.

**Supported:** the half-life formula, Eq. 5 (variance reading), O(N²) work per round, and O(1) storage per edge. But a running sum for Eq. 2 is also O(1) per edge, so the paper's "O(t) storage" for static is wrong.

## 4. Which decisions matter (one change at a time from `paper_literal`)

`results/v2/sensitivity_influence.csv`; R = 50 (E3: 30). The full matrix with paper quotes is in narrative.md Section 16.1.

| Change | C1 AEWMA faster | C2 AEWMA lower FPR at 5× | C3 recovery 3–5 rounds, static never |
|---|---|---|---|
| none (paper_literal) | same direction | no clear difference (both 0%) | holds (3 rounds) |
| greedy MIS (D3) | same | same | same |
| D5 averaging | same | same | same |
| θ = 2μ / 5μ / 10μ (D4) | same | same | same |
| calm target 0.95 (D1) | same | same | same |
| λ ×0.5 / ×2 (D10), removal (D11) | same | same | same (removal: 4 rounds) |
| noise 0.01 / 0.05 (D8) | same | same | same |
| **γ on the std (D7)** | same | **opposite** (88% vs 0%) | holds (4 rounds) |
| **calm target 0.8 (D1)** | same | **opposite** (77% vs 0%) | holds |
| **heterogeneous noise (D14)** | same | **opposite** (0.6% vs 0%) | holds |
| **normalized σ (D6)** | same (AEWMA 4.95 rounds) | same | **does not hold** (7 rounds) |
| **δ = 0.1 (D8)** | **no clear difference** (neither detects) | same | holds |

C2 is the fragile conclusion: it can only go against the paper.

## 5. IoT extension: baseline-v2 on the benchmark

**The variants.** baseline-v2 adds four IoT variants with an exact MIS and literal Eq. 1 (`benchmark/methods/dtd_methods.py`):

| Variant | Description |
|---|---|
| `dtd_v2_aewma_raw` | AEWMA, raw σ |
| `dtd_v2_aewma_norm` | AEWMA, normalized σ |
| `dtd_v2_static_mean` | static, track B |
| `dtd_v2_static_raw` | static, track A (literal Eq. 2) |

**What was run.** Each variant ran on the same B0–B5 scenarios with R = 30 on both windows; Window B ran once and nothing was tuned. The three non-degenerate variants also ran the operating-curve targets on Window A.

**Cost and output.** The run took 8,308 runs, about 330 min of process time and 34 min wall-clock in 11 processes on 8 cores, close to the 300 min estimate. Every v1 row in `scorecard.csv` (232) and `operating_points.csv` (90) is unchanged. The v2 rows are added alongside, along with the new figures `results/benchmark/figures/operating_curve_v2.png` and `operating_curve_drift_v2.png`.

**Like-for-like comparison of v2 against v1** (same scenario, same seeds; 340 metric cells per variant, counted as different only when the 95% intervals do not overlap):

| Variant pair | Cells that differ | What differs |
|---|---|---|
| static mean, v1 → v2 | 0 of 340 | nothing |
| AEWMA normalized σ, v1 → v2 | 12 of 340 | Window B: honest false-flag share in normal operation 0.225% → 0.232%; consensus shift smaller (better) by 0.01–0.02 s |
| AEWMA raw σ, v1 → v2 | 50 of 340 | Window B honest false-flag share 0.20–0.22% → 0.25–0.27% in every temperature scenario; consensus shift mostly smaller (better), larger for 12-h drifts. **Detection rate, TtD, bias at detection and event flag shares: no difference** |
| static raw (track A) | – | flags 97.9% (Window A) and 97.4% (Window B) of honest sensor-rounds in normal operation; detects 98–99% of attackers only because it flags everyone. A comparator in name only |

**Every Phase 4–5 finding about the baseline carries over to v2:**
- whitewashing caught in 0.56 h vs 51 h for static
- the 8.7 s detection floor (+5 s: 21% detected; −5 s: 3–4%)
- drift caught at about 9.2 s
- on-off attacks evade
- a gradient event flags about 11% of sensors, mostly unaffected ones (55–62%)
- Window B's normal-operation false flags, now 0.25% instead of 0.20%
- the operating-curve trade-off: no target catches most 5 s attacks without false flags

Under `compare.py --baselines=v2`, the median-only demo is worse in 90 cells, better in 1 and not clearly different in 73. Against v1 it was 79 / 1 / 84.

## 6. Audit and reproducibility

**Independent recomputation** (`audit/recompute_stats.py`, standard library only, without the summarizers): 15 checks, 0 disagreements.
- Five headline statistics (E1, E2, E3, E5, E6) and the Fig. 5 recovery.
- All 216 claim verdicts across the three profiles, re-derived from the documented rules.
- Raw-file schema checks: row counts, duplicates, NaN values, method names and a single configuration hash per file.
- Per-seed equality between the original Phase 2 raw files and the new harness run under `historical_v1`, for 1,200 seed-level rows. The new code reproduces v1 exactly.

**Mutation check** (`audit/mutation_check.py`): 11 planted core bugs, and the fast tests catch every one.
- σ with ddof = 1
- α ignoring σ
- swapped AEWMA weights
- `>` instead of `≥ θ`
- the Eq. 1 denominator
- `≤ τ` instead of `< τ`
- over-aggressive MIS pruning
- a delay off by one
- FPR ignoring absence
- λ ignored
- mean instead of median

The unmutated copy passes.

**Determinism.** A clean run and an interrupted-then-resumed run write byte-identical CSVs. Rows from a different configuration, and duplicate rows, are refused (`tests/test_v2_runner.py`).

**Leakage.** Synthetic calibration does not depend on attack or volatility settings. IoT calibration reads only the training days. The calibration seed (1000) is outside every evaluation range (`tests/test_leakage.py`).

**Clean environment.** The pinned `requirements.txt` installs from scratch, without a cache. The test results in that environment are reported in Section 7.

**Manifest.** `results/audit/AUDIT_MANIFEST.json` records the commit, versions, input hashes, calibrations, seed lists and a SHA-256 of every result CSV.

## 7. Tests

`pytest -q`: **148 passed** in 70 s in the project environment. In the fresh clean environment (pinned requirements, no cache), the suite before the last added test passed: 147 tests in 189 s. `make smoke`: 88 fast tests in under 20 s.

| New test file | What it checks |
|---|---|
| `test_graph_spec.py` | Def. 1 invariants every round in both engines; exact MIS vs brute force (400 random graphs; all 1,024 five-node graphs); the audit counterexample; named graphs; tie-breaks; the threshold equality; the MIS taken from the current round's graph |
| `test_trust_spec.py` | literal Eq. 1 (exp(−2/3) vs exp(−1)); singleton and empty C_t; underflow; K > 0; profiles and Table 3 values; literal Eq. 2 in graph and trust; identical reports across methods (byte hashes); the round-100 attack boundary; fast and reference engines equal |
| `test_algorithm_round.py` | an independent pure-Python oracle for every line of Algorithm 1 over two rounds; trust from the new weights and new C_t; strict τ; repeat slashing on the current stake; even-size median; W₀ = 0 and round-0 indexing; population σ examples |
| `test_metrics_contract.py` | detection vs censoring; D12a/b/c denominators with absences; empty honest set; per-node recovery (hold, an event ending in the last round); Kaplan–Meier; restricted mean; paired differences |
| `test_verdicts_v2.py` | verdict rules; no N = 10 target (v1 and v2 summarizers); estimand and profile in claim keys; censored ≠ delay; matched improvement formula |
| `test_v2_runner.py` | clean run = resumed run; configuration-hash guard; duplicate guard |
| `test_theory_checks.py`, `test_theorem2_counterexample.py` | Eq. 14, half-life, Eq. 3, Theorem 1, Eq. 5, Property 1, storage; the δ = 0.1 counterexample |
| `test_leakage.py` | calibration independent of evaluation settings and IoT evaluation days |
| `test_benchmark_v2.py`, `test_frozen_v2.py` | v2 wrappers equal `run_engine`; v1 comparator unchanged; baseline-v2 regression record |

Two tests were corrected after their first run. Both were my own new tests, and in both the expectation was wrong, not the code:
- I expected Property 1's bound to be below 1 round, but α in the switch round is about 0.39 (the attackers inflate σ_t), not 0.8.
- I expected each attacker's final trust at δ = 0.1 to be at least 0.55; it ranges from 0.51 to 0.7, and 0.62 is the mean.

No existing test was changed.

## 8. Checklist items not done, or only partly done

| Checklist item | Status | Why |
|---|---|---|
| Change `time_to_detection()` (Sec. 4) | new function instead | `detection_record` is used everywhere in v2; the old function is kept because baseline-v1 and its frozen test depend on it |
| Change `tests/test_mis.py` (Sec. 2.1) | not changed; new optimality tests added | the old test correctly checks that greedy is a valid independent set; changing an existing test is against the project rules. Optimality is tested in `tests/test_graph_spec.py` |
| Save full per-seed traces (Sec. 6) | partly | full traces (trust, flags, stake, α, σ raw and effective, MIS size, consensus, reports) for seed 0 of E1 and E3; per-seed curves and per-seed metrics for every run, which is enough to regenerate every figure. All 140 × 20 matrices for every run were not stored (size) |
| Rerun Phase 3 ablations A1–A11 and Phase 4 I0–I5 under v2 (Sec. 8) | replaced | the one-at-a-time sensitivity study from `paper_literal` covers the same decisions; the IoT side is covered by the v2 benchmark (B0–B5, both windows) |
| Regenerate BASELINE_SUMMARY.md for v2 (Sec. 9) | not done | it describes baseline-v1, which is unchanged; an addendum points here |
| CI (Sec. 10) | workflow written, never run | `.github/workflows/tests.yml` needs a remote; nothing was pushed |
| Check the journal version's numbers (Sec. 7) | not done | the published version is not in the folder; v2 uses only preprint targets |
| Verify the authors'-repository source of δ = 3 and σ_noise = 0.02 (Sec. 5, D8) | not done | the project rules say not to look at the authors' repository; both values are labelled implementation assumptions, with δ and noise sweeps |
| Rewrite PHASE1–4 reports | only the Phase 2 erratum | the other reports describe baseline-v1, which is unchanged |
| Solidity, gas, ETH/USD | out of scope | listed as OUT OF SCOPE in PAPER_COVERAGE.md |

## 9. Decisions for Kashvi

1. **Which baseline should VAD-Trust be judged against?** v1 (as frozen in Phase 5), v2 (literal equations), or both. `compare.py` defaults to v1; `--baselines=v2` uses v2. It has to be fixed before any tuning.
2. **Should this work be committed?** Nothing is committed yet. The `baseline-v1` tag is unchanged. A natural next step is a commit plus a `baseline-v2` tag, which I haven't done because you haven't asked.
