# Legacy repository vs journal version: differences (Phase 0)

**Purpose.** The repository was built in Phases 1–6 against an earlier version of the paper. This file compares **legacy repository artifacts** (code, tests, results, reports) with the **journal PDF** (Cluster Computing (2026) 29:725, SHA-256 `7d9b05be…c7de`). The earlier version itself was not opened or consulted: every "legacy" value below is read from the repository's own files.

**Nothing in this file has been changed in the code.** It lists what Phase 1+ must handle through new journal profiles, and what must be labelled as legacy.

---

## 1. Equation and element renumbering

The journal inserts Eq. 12 (β normalization), so every legacy equation number from the slashing penalty onward shifts by one. Legacy labels below come from `narrative.md` Sec. 3, `audit/paper_coverage.csv`, `THEORY_VALIDATION.md` and `theory/`.

| Element | Legacy label in repo | Journal label | Content changed? |
|---|---|---|---|
| Trust score | Eq. 1 | Eq. 1 | no |
| Static cumulative update | Eq. 2 | Eq. 2 | no |
| Reputation inertia | Def. 4 / Eq. 3 | Def. 4 / Eq. 3 | no (as far as legacy files describe it) |
| Static delay lower bound | Eq. 4 | Eq. 4 | no |
| Flash-crash variance | Eq. 5 | Eq. 5 | no |
| Properties 1–3 | Eqs. 6–8 | Eqs. 6–8 | no |
| AEWMA update | Eq. 9 | Eq. 9 | no |
| Population σ_t | Eq. 10 | Eq. 10 | no |
| Adaptive α | Eq. 11 | Eq. 11 | no |
| β normalization β = β*/σ_normal, σ_normal = median of per-round SDs | — (legacy "sigma_mode = normalized" used a mean σ_calm) | **Eq. 12 (new)**, Sec. 4.1.1 | **new** |
| Slashing penalty | Eq. 12 | **Eq. 13** | no |
| Theorem 1 limit | "Theorem 1 / Eq. 13" | **Eq. 14** | no |
| Unrolled AEWMA | "Eq. 14" (`theory/checks.py::eq14_rows`, `results/theory/eq14_unrolled_aewma.csv`, `tests/test_theory_checks.py::test_eq14_unrolled_expansion_equals_recursion`) | **Eq. 15** | no |
| Theorem 2 TtD bound | "Theorem 2 / Eq. 15" | **Eq. 16** | as described in legacy files: same form |
| Theorem 3 FPR suppression | "Theorem 3 / Eq. 16" | **Eq. 17** | as described in legacy files: same form |
| Theorem 4 recovery | "Theorem 4 / Eq. 17", ⌈ln ε / ln(1 − α_base)⌉ = 3 (`PAPER_IMPLEMENTATION_REPORT.md`, `theory/run_theory.py`) | **Eq. 18**: ⌈ln(K·ε/(S_pre·E_0)) / ln(1 − α_base)⌉ = 4 in the paper's example | **yes** |
| Solidity α | "Eq. 18" | **Eq. 19** | no |
| O(1) storage | "Eq. 19" | **Eq. 20** | no |
| Greedy MIS analysis, Caro–Wei bound, Proposition 1, 4,200-round greedy-vs-exact check | not present in legacy files | **Sec. 4.3 (new)** | **new** |
| Definition 2 operative algorithm | "Maximum Independent Set" read literally; `paper_literal` uses the exact solver | "obtained in practice via the greedy approximation" (p. 5), greedy in simulation and contract (p. 8) | **yes** |
| Page references | legacy pp. 6–21 | journal pp. 1–17 | every page reference in legacy docs is stale |

## 2. Parameters and settings

| Setting | Legacy value (where) | Journal value (where) | Label |
|---|---|---|---|
| σ_noise | 0.02 (`dtd/config.py::default_params`; legacy D8, taken from the authors' code) | **0.052** (Table 3, p. 11) | PUBLISHED |
| δ | 3.0 (D8, from the authors' code) | 3.0 (Table 3) | PUBLISHED (value unchanged, provenance now the paper) |
| K | one shared K = μ/(−ln 0.9) ≈ 0.2089 (`dtd/calibration.py`; D1, which rejected per-method K) | **1.19 AEWMA / 31.5 static**, per method (Table 3 and footnote 1) | PUBLISHED |
| λ | 1/K (D10) | not given (Eq. 13) | ASSUMPTION A-15 (keep 1/K, now per method) |
| θ | 3·μ (D4) | not given | ASSUMPTION A-04 |
| MIS solver | greedy (v1) / exact (`paper_literal`, `paper_prose_gamma`) | **greedy minimum degree, ties by node index** (Sec. 4.3) | PUBLISHED |
| Eq. 1 averaging | self-excluded (v1, D5) / literal (v2 profiles) | literal formula | PUBLISHED formula; self-term ASSUMPTION A-06 |
| Static weights | time-averaged "mean" (v1 default, D2) / raw (v2 track A) | literal cumulative Eq. 2, K = 31.5 | PUBLISHED |
| σ_normal | mean σ over rounds 70–139 of a calibration run (`calibration.py`) | **median** of per-round SDs over a trailing window (Sec. 4.1.1) | PUBLISHED statistic; window ASSUMPTION A-02 |
| γ | SD (v1, D7) / variance (`paper_literal`) / SD (`paper_prose_gamma`) | both readings present in the PDF | ASSUMPTION A-03 |
| Attack report | y + δ + honest noise (`simulation.generate_reports`) | y_t + δ (Sec. 3.2.1) | ASSUMPTION A-10 (literal primary) |
| Ground truth | i.i.d. N(2000, 5) (D8, from the authors' code) | historical ETH/USD, no details | ASSUMPTION A-11 |
| Honest noise | homogeneous (D14; heterogeneous switch "as in the authors' code") | N(0, σ_noise) for all honest nodes | PUBLISHED (homogeneous) |
| TtD convention | inclusive, first attacked round = 1; censoring at 40 | inclusive, first post-switch round = 1 (Sec. 7.2, Table 4 footnote) | PUBLISHED |
| E2 attackers | none (A = 0, 20 honest) | Table 4 FPR uses 17 honest nodes (p. 11) | PUBLISHED denominator; activity ASSUMPTION A-13 |
| E3 runs | 30 (`paper_experiments.RUNS["e3"]`) | **100** (Sec. 7.3, Fig. 5) | PUBLISHED |
| E3 horizon | 120 (`T_FLASH`) | not stated; Fig. 5 shows 0–~120 | ASSUMPTION A-24 |
| Theorem 4 bound | 3 (`THEOREM4_BOUND`, `run_theory.py`) | Eq. 18; 4 for the paper's example | PUBLISHED |

## 3. Comparison targets

Legacy targets are read from `experiments/v2/summarize_v2.py`, `experiments/summarize.py` and `audit/paper_coverage.csv`. **None of the legacy-only targets may be used again.**

| Claim | Legacy target in repo | Journal value | Journal location |
|---|---|---|---|
| E1 static TtD | 9.0 | **8.5 ± 0.6** [8.4, 8.6] | Table 4, p. 12 |
| E1 AEWMA TtD | 1.7 | **1.7 ± 0.5** [1.6, 1.8] | Table 4 |
| E1 improvement | 81% | **80%** | Table 4, abstract |
| Fig. 3 caption | – | AEWMA crosses τ within 2 rounds, static 9 | p. 12 |
| E2 static FPR at 5× | 7.1% | **6.9% ± 8.5%** [5.2%, 8.6%] | Table 4 |
| E2 AEWMA FPR at 5× | 0.4% | **0.06% ± 0.59%** [0.0%, 0.2%] (one flag in 100 runs) | Table 4, p. 11 |
| E2 FPR improvement | 94% | **99%** | Table 4 |
| E2 at 1× | 0.0% | 0% for both | p. 11 |
| E3 pre-crash AEWMA trust | 0.92 | **≈ 0.94** | p. 12 |
| E3 static pre-crash | – | **≈ 0.85** ("erodes to 0.85") | p. 13 |
| E3 AEWMA recovery | "3–5 rounds" | **4.7 ± 0.8** [4.5, 4.9] measured; bound 4 (Eq. 18) | pp. 9–10, 13 |
| E3 static post-crash | 0.78 | **≈ 0.22 ± 0.03**, below τ | p. 13 |
| E4 safe zone | AEWMA FPR 0.4% at β = 1, 5× | **plateau β* ∈ [0.8, 1.3]**; β < 0.5 under-damped, β > 1.5 over-damped | pp. 7, 13 |
| E5 AEWMA TtD | range 1.7–2.1 | **1.0 ± 0.0, 1.8 ± 0.4, 1.7 ± 0.5, 1.9 ± 0.3** for N = 10, 20, 50, 100 | p. 14 |
| E5 AEWMA FPR at 5× | 0.4% (N = 20), 0.8% (N = 100) | **< 0.15% at every N; 0.12% at N = 100** | p. 14 |
| E5 static FPR at 5× | 7.1% (N = 20), 11.3% (N = 100) | **5.4%–8.7%** across sizes | p. 14 |
| E5 edge count | 4,950 | 4,950 | p. 14 |
| E6 AEWMA TtD | 1.7 / 2.3 / 3.1 | **1.7 ± 0.5 / 2.0 / 2.0** | p. 14 |
| E6 static TtD | 9.2 at \|A\| = 7 | **8.4 at \|A\| = 3 → 10.7 at \|A\| = 7**; 81% at 7 | p. 14 |
| Proposition 1 check | – | greedy optimal size in all 4,200 rounds | pp. 8–9 |
| Table 2 gas | out of scope | nine published values | p. 8 |

The legacy `experiments/summarize.py` already had a separate `paper_published` column with 8.5, 1.7, 80%, "< 0.1" and 6.9; those five values agree with the journal. Everything else in its `paper_preprint` column is legacy-only.

## 4. Corrected or superseded legacy decisions (D1–D15)

| Legacy decision | Journal status | Action for journal profiles |
|---|---|---|
| D1 shared K calibrated to trust 0.9 | **Superseded**: Table 3 publishes per-method K | Use 1.19 / 31.5 (A-33); D1 calibration only as a labelled sensitivity |
| D2 time-averaged static as default | Not Eq. 2 | Primary = cumulative Eq. 2; time-averaged = `diagnostic_time_averaged_static` (A-17) |
| D3 greedy MIS | **Confirmed** by Sec. 4.3 | Greedy primary; exact = audit (A-05). Legacy v2 profiles' exact solver is not the journal's |
| D4 θ = 3μ | Still unspecified | Kept as predeclared ASSUMPTION, μ_d now from the journal noise level (A-04) |
| D5 self-excluded average | Literal formula published | Literal primary (A-06) |
| D6 raw σ | Eq. 12 now gives a normalization procedure | Two β profiles (A-01, A-02) |
| D7 γ on SD | Both readings in the PDF | Two γ profiles (A-03) |
| D8 δ = 3, σ_noise = 0.02, truth N(2000, 5) from the authors' code | **δ and σ_noise now published (σ_noise = 0.052)** | Use Table 3; truth stays a disclosed surrogate (A-11) |
| D9 TtD inclusive, censoring | Inclusive TtD now published | Keep; add the pre-flag rule (A-23) |
| D10 λ = 1/K | Still unspecified | Keep, per method (A-15) |
| D11 no removal | Consistent with Alg. 1 | Keep |
| D12 FPR a/b/c | Table 4's metric is a per-trial distinct-node share (DERIVED from 0.06% ± 0.59%) | Ever-flagged primary; others reported (A-14) |
| D13 synthetic truth | Paper used ETH/USD, details missing | A-11 |
| D14 homogeneous noise | Published N(0, σ_noise) | Keep homogeneous; heterogeneous switch only as a labelled EXTENSION |
| D15 explicit seeds | – | Keep; add named RNG streams for the new generator (A-16) |

## 5. Code and config mapping

| Journal need | Reusable legacy piece | Gap to close in Phase 1–2 (new code, legacy untouched) |
|---|---|---|
| Eqs. 1, 2, 9, 10, 11, 13; Alg. 1 order | `dtd/core.py`, `dtd/simulation.py::run_engine` | none in the formulas; `run_engine` reads one `K` per call via `trust_scale` / `K_by_method` |
| Eq. 12 normalization | `core.effective_sigma` divides by `sigma_calm` | journal calibration routine (median over 30 rounds, A-02) |
| Greedy MIS with order log | `dtd/mis.py::greedy_mis_reference` | return the selection order; keep the fast path's set identical |
| Exact MIS audit | `dtd/mis.py::exact_mis_search` | none |
| Table 3 constants | `default_params` (frozen; must not change) | new journal config module with type checks and rejection of unknown keys |
| Report generator | `simulation.generate_reports` (one RNG stream, noisy attack) | new generator: exact y + δ, named streams, identity rule, volatility on honest only |
| Metrics | `dtd/metrics.py` (inclusive TtD, D12a/b/c, recovery, KM) | pre-flag rule, conditional FPR, per-run TtD aggregation, t-based CI |
| Experiments | `experiments/v2/paper_experiments.py` | new `experiments/published/` runners with journal designs (E2 with 17 honest, E3 100 runs, Eq. 18 bound) |
| Theory | `theory/checks.py` | journal numbering, Eq. 18 formula, Proposition 1 tests |
| IoT / VAD-Trust benchmark | `iot/`, `benchmark/` | **no change**; they keep using legacy profiles and are labelled EXTENSION |

## 6. Stale earlier-version references (inventory)

Every item below stays in place, unmodified, with its provenance preserved.

- **Banners:** a one-line LEGACY banner briefly added under J0-2 was removed again under J1-2, so every file is byte-identical to the Phase 0 snapshot.
- **Where legacy status is stated:** `reports/legacy/README.md`, which indexes the legacy files.
- **Hashes:** the legacy files' hashes are enforced by `reports/legacy/LEGACY_MANIFEST.json` and `tests/published/test_journal_legacy_immutable.py`.
- **Moves:** nothing was moved (J1-3).

### 6.1 Code defaults and labels

| File | Stale content |
|---|---|
| `dtd/config.py` | `default_params`: σ_noise 0.02, shared K, `static_mode` "mean"; `PROFILE_ASSUMPTIONS` says K, δ and σ_noise are "not given by the paper"; `paper_literal` description cites Def. 2 for the **exact** solver |
| `dtd/calibration.py` | shared K target 0.9; σ_calm as a mean |
| `experiments/v2/paper_experiments.py` | `RUNS["e3"] = 30`, `THEOREM4_BOUND = 3`, E2 without attackers |
| `experiments/v2/verdicts_v2.py` | `PAPER_SOURCE` names the earlier version |
| `experiments/v2/summarize_v2.py` | targets 9.0, 81, 7.1, 0.4, 94, 0.92, "3–5", 0.78, E5 1.7–2.1 and 0.4/0.8/7.1/11.3, E6 1.7/2.3/3.1 and 9.2; earlier page numbers |
| `experiments/summarize.py`, `experiments/ablations/summarize_ablations.py` | `paper_preprint` targets (9.0, 7.1, 0.4, 0.92, 0.78, 11.3, 0.8, E6 2.3/3.1, 9.2) |
| `theory/run_theory.py`, `theory/checks.py` | Theorem 4 bound 3; "eq14" name for journal Eq. 15; page refs "p. 16", "p. 19" |
| `audit/make_manifest.py`, `audit/coverage_table.py`, `audit/paper_coverage.csv` | earlier version named as the only source; earlier numbering, pages and Table 4 values |
| `benchmark/summary_figures.py` | plots the 0.4% / 7.1% points at γ = 5 and the text "paper's claim: recovery in 3–5 rounds" |

### 6.2 Tests and CI

| File | What it pins | Journal relevance |
|---|---|---|
| `tests/test_frozen.py`, `tests/test_frozen_v2.py` | legacy defaults, calibrations and regression runs | Legacy regression; keep passing; not evidence about the journal |
| `tests/test_regression.py` | K = 0.2089, seed-42 TtDs [7, 7, 6] and [1, 1, 1] | Legacy settings |
| `tests/test_verdicts_v2.py` | earlier-version targets via `paper_preprint` | Legacy |
| `tests/test_trust_spec.py::test_table3_values_in_every_profile` | N, \|A\|, α_base, β, τ, T_switch, T only | Name overclaims under the journal: σ_noise and K are not checked |
| `tests/test_theory_checks.py::test_eq14_unrolled_expansion_equals_recursion` | the unrolled expansion | journal Eq. 15 |
| `.github/workflows/tests.yml` | smoke tests, `run_phase1.py`, frozen and benchmark tests | Contains no journal expectations; will need a journal job after Phase 1 |

### 6.3 Figures

| Figures | Stale content |
|---|---|
| `results/summary_figures/2_synthetic_fpr_vs_gamma.png`, `3_synthetic_recovery_vs_stake.png` | earlier-version targets drawn on the plot |
| `results/v2/*/figures/fig3–fig6`, `results/phase2/figures`, `results/phase1_*.png` | legacy settings (σ_noise 0.02, shared K); not journal reproductions |

### 6.4 Reports and docs (all LEGACY: not a published-paper reproduction)

`README.md`, `narrative.md`, `PHASE1.md`, `PHASE1_REPORT.md`, `PHASE2.md`, `PHASE2_REPORT.md`, `PHASE3.md`, `PHASE3_REPORT.md`, `PHASE4.md`, `PHASE4_REPORT.md`, `PHASE5.md`, `PHASE6_REPORT.md`, `BASELINE_SUMMARY.md`, `PAPER_IMPLEMENTATION_REPORT.md`, `PAPER_COVERAGE.md`, `PAPER_VS_OURS_METHODS.md`, `THEORY_VALIDATION.md`, `REPRODUCIBILITY.md`, `DTD_FULL_IMPLEMENTATION_CHECKLIST.md`.

### 6.5 Result tables carrying earlier-version targets or numbering

`results/phase2/summary/paper_vs_ours.csv`, `results/phase3/summary/verdicts.csv`, `results/v2/paper_vs_ours_primary.csv`, `results/v2/paper_vs_ours_sensitivity.csv`, `results/theory/*.csv` (Theorem 4 bound 3; "eq14" file name), `results/audit/AUDIT_MANIFEST.json`.

## 7. Provenance warning: the authors' repository in legacy work

`narrative.md` Sec. 5 records that the authors' repository (github.com/papersC/oracleA) was inspected early in the legacy work. Decisions that drew on it:

- **D1:** cites the authors' per-method K values (0.47 / 30) as a reason *against* per-method K.
- **D8:** δ = 3.0, σ_noise = 0.02 and truth N(2000, 5) were taken from it.
- **D14:** the heterogeneous-noise switch copies its U(0.5, 2.0) noise scales.

**For the journal profiles:**

- δ, σ_noise and K now come from Table 3.
- The heterogeneous switch stays out of every journal profile.
- The only value still traceable to the authors' code is the surrogate truth N(2000, 5). It is disclosed in A-11, and under the published additive noise model it does not affect any trust-based metric.

The repository was not consulted in this phase. Per A-20, it will not be consulted without the user's approval.
