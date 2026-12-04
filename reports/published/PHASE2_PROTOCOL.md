# Phase 2 — Data generation, calibration, metrics and measurement protocol

**Status:** complete in execution, revised as F2b after independent review R2 (Sec. 15). **STOP for independent review.** No E1–E6 run has been made. The runner refuses every non-smoke cell until a stage is approved in `APPROVALS.json`, which currently approves nothing. The F2 text is archived unchanged at `archive/PHASE2_PROTOCOL_F2.md`.

## Published-paper reference

- `dynamic_trust_final_paper.pdf`, SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`, Cluster Computing (2026) 29:725.
- **Addressed:** Table 3 (defaults); Sec. 3.2 and 7.1 (report model); Sec. 7.2 (TtD and FPR definitions); Table 4 (reporting: mean ± SD and 95% CI over 100 runs); Sec. 7.3 and Fig. 5 (crash, recovery); Sec. 7.4 and Fig. 6 (grid, scalability, coordination); Sec. 4.3 (greedy MIS claim); Eq. 8 and Theorem 4 (recovery definitions).

## 1. Scope and preconditions

| Item | State |
|---|---|
| Phase 1 review | CONDITIONAL PASS; Phase 2 protocol engineering authorised; no E1–E6 runs (`PHASE1_INDEPENDENT_REVIEW.md`) |
| Phase 0–1 work committed before the Phase 2 freeze (review §5.4) | Commit `bb0d94cefbc0dcb49edeb09de1d447b4b875fc89` on `published-reproduction` |
| Frozen assumption register | **Unchanged**: frozen v1 (F1), SHA-256 `4a8a6640…8e2a` (register) and `1c9da509…b750` (YAML); parity re-checked (33/33/33, 0 problems) |
| Design grid v1 | Archived unchanged: `archive/PRE_REGISTERED_EXPERIMENTS_v1.yaml`, SHA-256 `06c6bd05…36d6`, equal to F1 |
| Phase 1 evidence | Unchanged: engine numbers, golden traces, reference agreement, diagnostic CSVs and figure; all 124 Phase 1 tests still pass unchanged |
| E1–E6 outcomes consulted | **None.** The only journal-setting runs in Phase 2 are calm, non-headline smoke cells (seeds 90000+) and equality-only engine-vs-reference tests |

## 2. Review safeguards → implementation → evidence

| Review item | Implementation | Evidence |
|---|---|---|
| §3.1 keep shared θ primary; no re-tuning | Unchanged frozen A-04; θ variants only as DIAGNOSTIC cells | `test_diagnostics_are_never_primary` (156 diagnostic cells, none primary) |
| §3.2 degeneracy fields with every static headline | Run records carry a `graph` block; summaries carry degeneracy columns; a dedicated `<exp>_graph_degeneracy.csv` | `test_graph_accounting_by_hand`, `test_graph_degeneracy_table_has_the_required_columns` |
| §3.3 identity stress (highest, random, lowest), paired seeds | Registered for E1, the E2 primary cell (all γ, all variants) and E6; original labels and tie-breaking kept; `node0_designated` recorded | `test_identity_stress_and_named_audit_are_registered` |
| §3.4 θ diagnostics shown separately | Label "DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION" on 156 cells | registry tests |
| §3.5 proof note | `GRAPH_DEGENERACY_NOTE.md` | – |
| §3.6 `baseline_graph_degenerate` in every summary | Defined in Sec. 6.4; a column in every cell row | runner and summary tests |
| §4 separate `volatility_schedule` from `fpr_scoring_window`; keep v1 cells; add scoring-window sensitivity | Separate constructs; every run is scored on up to seven predeclared windows with its report stream fixed; v1 equal-window cells kept as the primary window | `test_scoring_windows_and_baseline_rule`, `test_records_separate_schedule_from_scoring_windows_and_count_groups` |
| §4 designated / truly malicious / honestly behaving counts | `groups` block in every record | `test_records_…`, `test_dormant_and_none_states_and_static_alpha_label` |
| §4 ever, end, node-round, pre-existing, fresh, conditional FPR; stake | `fpr_window` contract | `test_fpr_window_counts_distinct_nodes_node_rounds_and_fresh_flags` |
| §4 TtD: designated, pre-flagged, eligible, coverage, fresh, censored; never a pre-flag counted as TtD = 1 | `detection_accounting` | `test_detection_accounting_never_codes_a_preflagged_attacker_as_detected`, `test_detection_status_categories` |
| §4 analytical check preregistered, kept separate | Sec. 9 | – |
| §5.1 reject wrong T, non-2-D and non-finite input | `journal_engine.validated_reports` | `test_reports_must_match_the_horizon_exactly`, `test_reports_must_be_two_dimensional_and_finite` |
| §5.2 reject invalid schedules; both endpoints included | `journal_reports.validate_schedule` | 13 invalid cases; `test_schedule_endpoints_are_both_included` |
| §5.3 merge partial options; reject unknown options | `journal_engine.resolve_options` | `test_partial_options_are_merged_and_unknown_options_rejected` |
| §5.4 record git commit or content hash, config hash, PDF hash, seed, calibration, schedule per run | Every record's key holds registry version, cell id, config hash, **journal source content hash** (SHA-256 over 11 source files) and PDF hash; provenance holds seed, report hash, schedule, calibration and git commit/dirty at run time | `test_records_…` |
| §5.5 static α/β labelled `diagnostic_not_applied` | Engine `alpha_role`; summary column names carry the role | `test_static_alpha_is_labelled_diagnostic_not_applied` |
| §6 A-29 rules | Size agreement counted only in certified rounds; uncertified counted; membership differences reported; solver budget recorded; named raw-β scenario plus normalized and static extra audits | `audit_summary` in `records.py`; registry test |
| §7 integration tests with published constants, fixed streams, full windows, aggregation | Full-horizon engine-vs-reference agreement for 4 profiles × {E1, E2 primary} × {AEWMA, static} with Table 3 constants (equality only); 7 pinned report-stream hashes; every registered schedule checked; summary aggregation tested on stored runs | `test_journal_integration.py`, `test_summary_rows_and_paired_comparison` |
| §8 clean/resumed equivalence, paired-report hash checks, hand examples, budget, staged plan | Sections 8, 10 and 11 | `logs/phase2_smoke_evidence.txt` |

## 3. Protocol revisions relative to frozen v1 (all before any outcome)

Logged as J2-1 to J2-6 in `DECISIONS.md`. Registry v2 is in `PRE_REGISTERED_EXPERIMENTS.yaml`, with every cell expanded in `EXPERIMENT_REGISTRY.json`.

1. **J2-1 Scoring windows separated from exposure.** E2's v1 cells (event window = FPR window) are unchanged and remain each cell's primary window. Every run is also scored on the other predeclared windows: same report stream, different score window.
2. **J2-2 Degeneracy reporting is mandatory** (definition in Sec. 6.4).
3. **J2-3 Cells added from register alternatives that grid v1 omitted:**
   - A-06 self-excluded average (E1, E2 primary cell);
   - A-15 λ = 1 and slash-once (E3; stake metrics only);
   - A-25 crash window 75–84 (E3);
   - A-28 identity stress (E6);
   - A-29 extra audits (normalized β, static).
4. **J2-4 Static cells once per γ reading.** Static weights do not depend on β, so static cells are run once per γ reading instead of once per β reading. Their α and β fields are labelled `diagnostic_not_applied`.
5. **J2-5 Metric contracts fixed** (Sec. 6).
6. **J2-6 Execution interlock and storage format** (Sec. 8).

No primary assumption, published constant, θ, K, solver or metric definition of the frozen register changed.

## 4. Generation schedules per experiment

Common to all experiments:

- **Published constants:** N = 20, \|A\| = 3, α_base 0.8, β/β* 1.0, τ 0.4, σ_noise 0.052, δ 3.0, K 1.19/31.5, T 140.
- **Rounds:** 0..139, first malicious round 100.
- **Defaults:** highest attacker IDs; exact y + δ attacks; θ = 3μ_d shared; greedy MIS; literal Eq. 1; λ = 1/K_method, stake 1, repeated slashing, no removal.

| Exp. | Volatility schedule | Attacker state | Varied factors | Trials (seeds) | Primary window | Cells / runs |
|---|---|---|---|---|---|---|
| E1 | none | active | method × β reading; sensitivities; θ diagnostics | 100 (0–99) | post_switch [100, 139] | 31 / 3,100 |
| A29 | none | active | named: AEWMA raw β with exact audit; extra: normalized, static | 30 (0–29) | post_switch | 3 / 90 |
| E2 | {[100, 139], [75, 85], [0, 139]} × γ 1..5 | {active, dormant, none} | 4 profiles + static per γ reading; diagnostics and sensitivities on the primary cell | 100 (0–99) | event (= schedule) | 490 / 49,000 |
| E3 | [75, 85] (sensitivity [75, 84]), γ 50 | none | 4 profiles + static per γ reading (anchor: variance); θ diagnostics; λ, slash-once; trial-prefix | 100 (0–99) | event [75, 85] | 50 / 5,000 |
| E4 | [100, 139], γ 1..5 | active | β or β* 0.1..2.0 × β reading × γ reading; static reference; detection sweep (no schedule) | 50 (0–49) | event; detection: post_switch | 450 / 22,500 |
| E5 | none (TtD); [100, 139] γ 5 (FPR) | active (TtD); active / dormant / none (FPR) | N ∈ {10, 20, 50, 100} with 2, 3, 8, 15 attackers; floor sensitivity; N = 40, 60 extension | 50 (0–49) | post_switch / event | 120 / 6,000 |
| E6 | none | active, \|A\| ∈ {3, 5, 7} | methods; identity random and lowest | 100 (0–99) | post_switch | 27 / 2,700 |
| **Total** | | | | | | **1,171 / 88,390** |

**Profiles and labels:**

- Profiles are the four frozen ones, β raw/normalized × γ variance/std.
- **Textual anchors:** E2, E4 and E5 → std; E3 → variance. The other reading is labelled CROSS-READING.
- **Primary-by-provenance cells:**
  - E2: active attackers × [100, 139];
  - E1, E3, E5, E6: their main cells.
- No cell is described as the paper's confirmed design.

## 5. Seeds, streams, calibration, pairing

- **Trial seeds:** `seed_start .. seed_start + trials − 1`, with `seed_start = 0` for every E1–E6 and A29 cell.
- **Streams:** `SeedSequence(seed).spawn(4)` gives truth, honest_noise, attack_noise and identity.
- **Calibration:**
  - Seed 900000, an independent calm run of 30 rounds.
  - σ_normal is the median of per-round population SD; μ_d is the mean pairwise disagreement; θ = 3μ_d.
  - Run once per cell and recorded in every record.
  - Pinned at N = 20: σ_normal 0.0502774, μ_d 0.0580858, θ 0.1742575.
- **Pairing:**
  - **Which cells pair:** two cells pair only if they share every report-generating factor: N, \|A\|, attacker state, identity policy, first malicious round, attack noise, schedule and γ reading.
  - **What differs:** a paired cell differs only in method, β reading, θ policy or trust averaging.
  - **Hash check:** `summarize.paired_comparison` checks `report_hash` equality seed by seed and **stops on any mismatch** (`test_summary_rows_and_paired_comparison`).

## 6. Estimands and metric contracts (`dtd/journal_metrics.py`)

### 6.1 Detection (TtD) — per run, full original attacker set

The first malicious round is F (100). For each designated attacker:

| Field | Definition |
|---|---|
| `preflag_any` | flagged in any round 0..F − 1 |
| `preflag_last` | flagged in round F − 1 |
| `eligible` | not `preflag_last` (A-23 primary). Alternative: not `preflag_any`, computable from the stored fields |
| `detection_round` | first round t ≥ F with a flag (whether or not eligible) |
| `fresh_ttd` | eligible and detected: t − F + 1, **inclusive** (detection in round F gives 1) |
| `censored` | eligible and never detected in F..T − 1 (at-risk horizon T − F = 40) |

Run summary:

- **Counts:** total, preflag_any, preflag_last, eligible, detected_fresh, censored, detected_any_post.
- **Coverage:** `coverage_all_pct` = detected_any_post / total; `coverage_eligible_pct` = detected_fresh / eligible.
- **Status:** `complete` (every eligible attacker detected), `partial_censored`, `none_eligible` (fresh TtD **undefined**, never dropped silently, never set to 1) or `no_attackers`.
- **Run TtD:**
  - `run_ttd_mean` is the mean fresh TtD, defined only if the status is complete.
  - `run_ttd_mean_detected` is the conditional mean over detected attackers.

A pre-flagged attacker can never produce TtD = 1 (`test_detection_accounting_never_codes_a_preflagged_attacker_as_detected`).

### 6.2 FPR — per run, per scoring window [s, e]

The honest denominator H is the non-designated nodes (active, dormant) or all N (none).

| Estimand | Definition |
|---|---|
| `ever_pct` (**primary**, A-14) | 100 × #{h ∈ H flagged in any round of [s, e]} / \|H\| |
| `end_pct` | flagged in round e |
| `node_round_pct` | 100 × flagged (h, t) pairs / (\|H\| × (e − s + 1)) |
| `preexisting_count` | h flagged in round s − 1 (0 if s = 0) |
| `fresh_pct` | flagged in [s, e] and not pre-existing, over \|H\| |
| `conditional_pct` | fresh / (\|H\| − pre-existing); undefined if the denominator is 0 |
| `honest_stake_lost_window_pct` | mean over H of (stake at s − 1 − stake at e) / initial stake |
| `honest_stake_lost_cumulative_pct` | mean over H of (1 − stake at e / initial stake) |
| `slashed_nodes_in_window` | h whose stake fell in some round of [s, e] |

**Windows computed for every run:**

- `event` = schedule;
- `pre_event`, `post_event`;
- `post_switch` = [F, T − 1], `pre_switch` (if attackers are active);
- `full_run`, `endpoint` [T − 1, T − 1].

The cell's primary window is `event` for E2, E3, E4 and E5-FPR, and `post_switch` otherwise. All others are scoring-window sensitivities on the same exposure.

### 6.3 Benign pre-event flags (A-18)

`baseline_flags` applies the FPR contract to [0, baseline_last], where baseline_last = min(F if active, schedule start if any, T) − 1. Attackers' pre-switch flags are in 6.1.

### 6.4 Graph degeneracy (C2)

Per run:

- **Complete-graph and singleton rounds:** `complete_rounds` (edges = N(N − 1)/2), `singleton_rounds` (\|C_t\| = 1), their fractions, and the first round of each.
- **Singleton identities:** `singleton_ids`, and `singleton_attacker_rounds` (the singleton is a designated attacker).
- **Attackers in the consensus set:** `attacker_in_mis_rounds`, overall and after the switch.
- **Node 0:** `node0_designated`.
- **Density and set size:** density mean and max; \|C_t\| mean and min.
- **Baseline:** `baseline_graph_degenerate`, defined in the next bullet.

**`baseline_graph_degenerate`** = true if any round in [0, baseline_last] has a complete graph or \|C_t\| = 1. It is null if baseline_last < 0, as for the E2 [0, 139] schedule. The definition is predeclared and not tuned.

### 6.5 Recovery and harm (E3; A-26, C5)

**Recovery.** The reference is the value at round start − 1 (74), and recovery requires strict \|S − S_ref\| < ε = 0.01, counted from round end + 1 = 1.

| Measure | Definition |
|---|---|
| Per run | honest-mean trust curve; R = first k ≥ 1 within ε (one crossing) |
| Sustained | within ε for 3 consecutive rounds |
| Mean trajectory | the curve averaged over the cell's runs, same rule (summary level) |
| Per node | Eq. 8 literal, using each node's own round-74 trust; shares recovered within 3, 4, 5 and 10 rounds; never-recovered count |

**Harm metrics (mandatory).** During the crash:

- minimum honest trust;
- minimum mean honest trust;
- honest nodes flagged;
- honest flag node-rounds;
- the maximum number of penalties per honest node.

At crash end and at the horizon: honest stake lost (%), and the number of nodes whose **trust recovered while their stake did not**. Trust recovery and stake loss are always separate columns.

### 6.6 Parameter bookkeeping (C6)

Each record holds:

- `alpha_role` (applied or `diagnostic_not_applied`) and `beta_role`;
- the β reading and the configured β value;
- σ_normal at the first and last round, the effective β, and β*;
- α and σ summaries over the whole run and the primary window;
- α and σ at the first malicious round;
- θ at the first and last round.

Summary column names carry the α role.

### 6.7 A-29 audit

Per round:

- greedy size and exact size, with the certification flag;
- `size_equal_rounds` and `size_mismatch_rounds` (certified rounds only), plus `uncertified_rounds` counted separately;
- `membership_differs_rounds`, even when sizes match;
- the solver budget (2,000,000 calls).

Optimality is never inferred from the greedy set's validity.

## 7. Aggregation and statistics

| Item | Rule |
|---|---|
| Unit | The run (A-22). Per-attacker summaries are reported separately |
| Summary | Mean, sample SD (ddof = 1), 95% CI = mean ± t₀.₉₇₅,ₙ₋₁ × SD / √n. The t quantile is implemented with `math.lgamma` and Simpson integration, and tested against reference values for df 1, 3, 9, 29, 49 and 99 to 1e-6 |
| Undefined values | Counted (`_n_undefined`), never imputed: TtD of incomplete runs, conditional FPR with a zero denominator, recovery never reached |
| TtD headline | Mean of `run_ttd_mean` over complete runs, **always beside** the status counts, `coverage_all_pooled_pct`, pre-flag totals and the Kaplan–Meier restricted mean over pooled per-attacker fresh TtD with censoring at the 40-round horizon |
| Pooled counts | Every FPR estimand also has pooled numerators and denominators (`_total_` columns) |
| Paired comparisons | Seed-matched differences with a report-hash check; mean difference ± t-CI. "Improvement" in the paper's convention = 100 × (1 − mean_new / mean_old), labelled DERIVED |
| 1-in-17 check | 100 runs with one at 1/17 give mean 0.0588% and SD 0.588% (`test_one_flag_in_seventeen_in_one_of_one_hundred_runs`). This is a consistency check, not evidence of the paper's window |

## 8. Storage, idempotency, reproducibility

- **Layout:** `results/published/<run_id>/`
  - `raw_trials/<exp>/<cell_id>/cell.json` holds the cell, its key and the calibrated parameters.
  - `raw_trials/<exp>/<cell_id>/seed_NNNNNN.json.gz` holds one record per run.
  - `traces/…/seed_NNNNNN.json.gz` holds full per-round traces. These are kept only for the first 2 seeds of primary, audit and smoke cells.
  - `manifests/` holds run manifests; `logs/timing.csv` holds timing.
  - `official/<exp>/analysis_<version>__<hash>/` holds the official tables and `summary_manifest.json` (Sec. 15); `preview/<exp>/` holds diagnostic tables labelled INCOMPLETE.
- **Atomicity:** each file is written to a temp file, then fsynced and renamed into place. The gzip output is deterministic (mtime 0, no file name).
- **Key:** registry version, cell id, config hash, journal source hash, PDF hash and code version.
  - An existing file with the same key is **skipped**.
  - A different key **raises and is never overwritten**; the same applies to `cell.json`.
  - Code changes therefore require a new run id.
- **Records carry no timestamps or timings**, so reruns are byte-identical.
- **Smoke evidence** (`logs/phase2_smoke_evidence.txt`; calm, non-headline):
  - **Clean vs interrupted-and-resumed:** 41 of 41 files byte-identical.
  - **Idempotent rerun:** wrote 0 files.
  - **Summary:** 205 columns.
- **Interlock:** `runner.require_approval` refuses any cell whose stage is not in `APPROVALS.json`. The check happens before anything is written (tested; a manual check exited with code 1 and created no directory).

## 9. Preregistered analytical checks (DERIVED, not results)

All rough mean-field hand calculations, recorded before any run.

| Check | Expectation | Source |
|---|---|---|
| Static slashing level | w̄ ≥ K_static·ln(1/τ) = 31.5 × 0.9163 = 28.86 | Eqs. 1, 13 |
| E2 static, [100, 139], std × 5 | Mean honest w̄ at round 139 ≈ 17.6 ± about 1.5 (single-pair variance because C_t = {0}), well below 28.86, so static FPR ≈ 0% | Phase 0, review §4 |
| E2 static, [0, 139], std × 5 | ≈ 41: near 100% | Phase 0 |
| E2 static, [75, 85], std × 5 | ≈ 10.8: ≈ 0% | – |
| E1 AEWMA | raw β ≈ 1 round; normalized β ≈ 12 rounds; static ≈ 8 | Phase 0 |
| Low-ID static stress | honest FPR near 100% from about round 107; attackers never flagged | `GRAPH_DEGENERACY_NOTE.md` Sec. 5 |
| Degeneracy | shared θ: complete graph within about 6–8 rounds; K-scaled about 80–100; elapsed-rounds-scaled never | `GRAPH_DEGENERACY_NOTE.md` |

These may be wrong; observed results will be reported as observed, and the predictions will not be adjusted.

## 10. Verification

**Commands** (working directory `/Users/kashvi/Desktop/dtd`, branch `published-reproduction`):

```bash
.venv/bin/python -m pytest -q -rA -p no:cacheprovider                       # full suite
make test-published                                                         # journal tests
.venv/bin/python reports/published/scripts/phase1_mutation_check.py
.venv/bin/python reports/published/scripts/phase2_smoke_evidence.py         # calm smoke: clean, resumed, idempotent, timing, samples
.venv/bin/python reports/published/scripts/phase2_write_registry.py         # EXPERIMENT_REGISTRY.json
python reports/published/scripts/phase2_check_registry_parity.py           # needs PyYAML (separate env)
python reports/published/scripts/check_register_parity.py                  # needs PyYAML
.venv/bin/python -m experiments.published.runner --experiment E2 --run-id journal_R2 --plan    # prints cells; runs nothing
```

**Results:**

| Check | Result | Log |
|---|---|---|
| Full suite | **345 passed** in 73.2 s, 0 failed, 0 skipped, exit 0: 148 legacy (unchanged) + 197 journal; journal source hash `76b3a002…171a` | `logs/phase2_pytest_full.txt` |
| Journal tests by file | config 27, reports 16, MIS 7, engine 18, reference agreement 54, legacy immutability 2 (Phase 1, unchanged: 124); validation 22, metrics 12, registry 10, runner 12, integration 17 (Phase 2: 73); journal total 197 | same |
| Mutation check | 9 of 9 seeded engine bugs caught | `logs/phase2_mutation_check.txt` |
| Registry parity (YAML v2 ↔ JSON) | 7 experiments, totals 1,171 / 88,390, 12 labels documented, 0 problems | `logs/phase2_registry_parity.txt` |
| Register parity (frozen v1) | 33 / 33 / 33, 0 problems | `logs/phase2_register_parity.txt` |
| Smoke clean / resumed / idempotent | identical / identical / 0 writes | `logs/phase2_smoke_evidence.txt` |
| Legacy immutability | 783 files unchanged | test |

## 11. Execution plan and budget

**Per-run cost** (Apple M2, single process, calm reports): engine 0.009–0.019 s (N = 10–100 static) and 0.019–0.19 s (N = 10–100 AEWMA), plus about 0.02 s for metrics and the gzip write; the exact-MIS audit adds about 0.05 s (`logs/phase2_budget.txt`, `logs/phase2_smoke_evidence.txt`). Calm AEWMA graphs are the sparsest, so these are upper estimates for greedy; allow ±50%.

| Stage (gate) | Experiments | Cells | Runs | Estimated time | Storage (gzip records + traces) |
|---|---|---:|---:|---:|---:|
| phase3 | E1, A29, E2 | 524 | 52,190 | ≈ 45 min | ≈ 190 MB |
| phase4 | E3, E4 | 500 | 27,500 | ≈ 28 min | ≈ 100 MB |
| phase5 | E5, E6 | 147 | 8,700 | ≈ 10 min | ≈ 80 MB (N = 100 traces are the largest files) |
| **Total** | | **1,171** | **88,390** | **≈ 84 min (1–2 h)** | **≈ 350–400 MB** |

Storage is estimated from the smoke files: gzip records average about 4.5 KB; traces about 170 KB at N = 20 and larger at N = 100.

**Resource limits:**

- one process;
- under 300 MB of memory (weights are not kept);
- disk as in the table;
- no network.

**Partition and resume:**

- Each stage runs per experiment. Within E2 the order is: primary-by-provenance cells, then mandatory alternatives, then sensitivities, then diagnostics (`--label` filters).
- An interrupted run is resumed by rerunning the **same command with the same run id**: finished seeds are skipped, and the key check refuses mixing code versions.
- **Rule:** a stage is reported only after its complete cell list has run. No factorial cell is omitted, and a cell that fails is reported as failed, not dropped.

**Commands once a stage is approved:**

1. The work is committed and `python -m experiments.published.release_check --stage phase3` reports READY once the stage is approved (Sec. 15).
2. The user adds the stage to `approved_stages` in `APPROVALS.json`.
3. Run, then summarise:

```bash
.venv/bin/python -m experiments.published.runner --experiment E1 --run-id journal_R2
.venv/bin/python -m experiments.published.runner --experiment A29 --run-id journal_R2
.venv/bin/python -m experiments.published.runner --experiment E2 --run-id journal_R2 --label PRIMARY-BY-PROVENANCE
.venv/bin/python -m experiments.published.runner --experiment E2 --run-id journal_R2
.venv/bin/python -m experiments.published.summarize --experiment E1 --run-id journal_R2 --analysis-version A1
.venv/bin/python -m experiments.published.summarize --experiment A29 --run-id journal_R2 --analysis-version A1
.venv/bin/python -m experiments.published.summarize --experiment E2 --run-id journal_R2 --analysis-version A1
```

**Before Phase 3 runs:**

- I recommend committing the Phase 2 work, so that every run's `git_commit_at_run` is clean.
- Until then, every record carries the journal source content hash, which identifies the code exactly; the Phase 2 diff is kept in `logs/phase2_code_diff.patch`.

## 12. Comparison with the journal

None. No E1–E6 outcome exists.

## 13. Scientific integrity checks

| Check | Answer |
|---|---|
| Were paper values used for fitting? | No |
| Did any assumption or metric change after seeing outcomes? | No outcomes exist. Every change in Sec. 3 is motivated by the review or by the frozen register. |
| Were frozen versions preserved? | Yes: the register v1 hashes are unchanged; grid v1 is archived; the Phase 1 evidence and tests are unchanged |
| Legacy artifacts | Unchanged (test) |
| Earlier preprint or authors' code consulted | No |

## 14. Requested review

**Phase 2 is complete.** Please share these with your independent reviewer before any E1–E6 run:

- `reports/published/PHASE2_PROTOCOL.md`
- `PRE_REGISTERED_EXPERIMENTS.yaml` (v2), `EXPERIMENT_REGISTRY.json`, `archive/PRE_REGISTERED_EXPERIMENTS_v1.yaml`
- `GRAPH_DEGENERACY_NOTE.md`, `REPORT_GENERATOR_CHECKS.md`, `DATA_PROVENANCE.json`
- `DECISIONS.md`, `FREEZE_LOG.md` (F2)
- `logs/phase2_code_diff.patch`
- the metric tests (`tests/published/test_journal_metrics.py`, `test_journal_runner.py`, `test_journal_validation.py`, `test_journal_integration.py`, `test_journal_registry.py`)
- `logs/phase2_pytest_full.txt`
- the smoke evidence and budget logs

In particular, please review:

1. **A-23 eligibility.** "Not flagged in the last honest round" is primary, with "never flagged before the switch" computable from the stored fields. Is that eligibility rule and the five-way TtD accounting acceptable for the headline?
2. **Scoring windows.** The seven predeclared windows computed from the same run, with the v1 equal-window cell as each cell's primary window: is this an acceptable reading of review §4?
3. **The `baseline_graph_degenerate` definition** (any complete graph or singleton set before the first perturbation).
4. **The execution plan:** stage gates, run order inside E2, the run budget, and whether to commit the Phase 2 work before Phase 3.

**After approval:** the user adds `phase3` to `APPROVALS.json`, and Phase 3 runs E1, A29 and E2 completely, then stops for review (plan: STOP after Phase 3).

## 15. Revision F2b (after independent review R2)

Finding-by-finding detail and evidence are in `PHASE2_R2_FIXES.md`. Nothing here changes a cell, θ, a β or γ reading, K, the engine's numbers or a metric definition. Registry v2 is byte-identical to F2.

**Official summaries fail closed (R2-1).** `summarize --analysis-version <label>` validates, before aggregating:

- every registered cell and seed exists, with no unregistered cell folder or unexpected file;
- every record's key (source hash, PDF hash, cell id, config hash, registry version), seed, labels, schedule and calibration match the registered cell;
- the report hash matches a regenerated report stream;
- group, FPR, detection, trace and audit counts are internally consistent;
- one seed per cell is re-executed and compared with the stored record (`--replay-seeds-per-cell`).

Any problem gives a nonzero exit and no official table. `--allow-partial-preview` writes only under `preview/`, with files and every row labelled **INCOMPLETE — NOT A REPRODUCTION RESULT**.

**Paired comparisons (R2-2, `comparisons.py`).**

- **Population:** the arms must share experiment, exact seed set, report hash, schedule, attacker state, designated, truly malicious and counted honest sets, and, for FPR, metric, window bounds and denominator. Otherwise the comparison is refused.
- **Which pairs are generated:** only AEWMA vs static cells with identical factors. No dormant-vs-none comparison can be generated.
- **FPR improvement:** a status is always given: `DEFINED`, `UNDEFINED_ZERO_COMPARATOR`, `CONDITIONAL_SOME_PAIRS_UNDEFINED` or `UNDEFINED_NO_DEFINED_PAIRS`.
- **TtD:** detection coverage, pre-flag and censoring counts and the restricted mean come first. `paper_style_reduction_pct` is given only when every seed has identical eligible attackers and complete detection in both arms (`COMPLETE_COMPARABLE`). Otherwise it is empty, and any percentage on the comparable seeds is `conditional_reduction_pct`.
- **Restricted mean:** the per-attacker mean of min(TtD, 40), with censored attackers at 40; paired differences use per-seed values on seeds with identical eligible attackers.
- **A-23 sensitivity (R2 answer 1):** the never-preflagged eligibility rule is reported beside the primary rule, in `<exp>_cells.csv` and `<exp>_paired_ttd.csv`.

**Analysis provenance (R2-3).**

- Raw records stay keyed to the simulation source hash.
- A separate analysis hash covers `summarize.py`, `comparisons.py`, `validate_results.py`, `dtd/journal_metrics.py` and `dtd/metrics.py`.
- `summary_manifest.json` and the cell rows record the analysis hash, raw source hash, registry hashes, PDF hash, run id, input digest and validation outcome.
- Tables live in a folder named by version and hash. A version label cannot be reused with different code, and an existing folder is never overwritten.
- `--verify <folder>` rejects stale summaries, edited tables and changed raw records.
- Any difference from `ANALYSIS_BASELINE.json` (simulation code, analysis code or registry) is refused without explicit metadata (`--analysis-metadata`: version, decision id, reason, raw source hash, registry hash, analysis hash), which the manifest records as `declared_reanalysis`.

**Scoring windows (R2-5).** `<exp>_cells.csv` holds only the primary window. `<exp>_scoring_windows.csv` labels the others SCORING-WINDOW-SENSITIVITY, with `n_independent_runs` equal to the number of trials.

**Graph note (R2-4).** `GRAPH_DEGENERACY_NOTE.md` now states precisely when completion is guaranteed. `baseline_graph_degenerate` is a conservative sentinel, not proof of unsound consensus (R2 answer 3).

**Approval gate and release check (R2-6, plus one defect found during this review).**

- **The defect:** `require_approval` used Python's `in` on whatever `approved_stages` held, so `{"phase3": false}` or the string `"not phase3 yet"` approved phase 3. It now requires a list of known stage names.
- **Consequence:** this one change to `runner.py` moves the raw source hash from `76b3a002…171a` to the F2b value in `FREEZE_LOG.md`. No E1–E6 record exists under either.
- **Release check:** `python -m experiments.published.release_check --stage <stage>` runs nothing. It requires valid approvals, an approved stage, a clean committed tree, hashes equal to the baseline, the registry expansion unchanged, and free disk of at least twice the estimate.
