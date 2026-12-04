# Phase 0 — Published-paper intake and forensic baseline audit

**Status:** complete; **independently reviewed (R0, 2026-11-05): conditional approval to start Phase 1.** No code, test, result or legacy report was modified in this phase. See "Post-review amendments" at the end.

## Published-paper reference

- **PDF:** `dynamic_trust_final_paper.pdf` (repository root), SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`, 2,861,372 bytes, 17 pages.
- **Version:** Ababneh, Almi'ani, Abasi, Kumar, *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, **Cluster Computing (2026) 29:725**, DOI 10.1007/s10586-026-06529-4; received 17 Mar 2026, revised 21 Jun 2026, accepted 19 Aug 2026, published online 5 Sep 2026.
- **Checks required by the brief:** "Cluster Computing (2026) 29:725" in every running head; Table 3 (p. 11) has σ_noise = 0.052, δ = 3.0 and K = 1.19 (AEWMA) / 31.5 (static). All three confirmed. Full record: `PUBLISHED_PAPER_MANIFEST.json`.
- **Read:** all 17 pages, as text and as rendered page images. The PDF's text layer carries only placeholders for every equation, so all equations, Algorithm 1, Tables 2–4 and Listings 1–3 were transcribed from the images. Algorithm 1 was re-read at 300 dpi.
- **Not used:** the earlier preprint PDF in the repository root (hashed only; never opened) and the authors' code repository printed on pp. 10 and 16.

## Exact scope completed

**Created (all new files; nothing existing was edited):**

| File | Content |
|---|---|
| `reports/published/PUBLISHED_PAPER_MANIFEST.json` | PDF hash, metadata, bibliography, brief-vs-PDF corrections, repository state, excluded sources |
| `reports/published/PAPER_TO_CODE_MATRIX.md` | 85 rows: every equation, definition, Algorithm 1 line, table entry, figure, experiment, theorem, quantitative claim and limitation, mapped to legacy code and tests |
| `reports/published/ASSUMPTION_REGISTER.md` | 33 entries (the brief's A-01–A-22 plus A-23–A-33 found in the PDF), with proposed primary choices |
| `reports/published/assumptions.yaml` | machine-readable twin (validated: 33 entries, all fields present) |
| `reports/published/LEGACY_TO_JOURNAL_DIFF.md` | equation renumbering, parameter and target changes, D1–D15 status, code mapping, stale-reference inventory, authors'-repository provenance |
| `reports/published/PHASE0_AUDIT.md` | this report |
| `reports/published/logs/phase0_pytest_before.txt` | full output of the existing test suite before any change |
| `reports/published/logs/phase0_git_status.txt`, `phase0_tracked_changes.patch` | dirty-worktree record |
| `reports/published/logs/phase0_derived_checks.txt` | output of the arithmetic checks below |
| `reports/published/scripts/phase0_*.py` | the PDF extraction, page-crop and derived-check scripts |

**Outside the repository:** `/Users/kashvi/Desktop/dtd_snapshots/dtd_pre_journal_phase0_20261104.tar.gz` (57.6 MB, SHA-256 `83afeafa…5600`): a full snapshot of the dirty worktree (excluding `.venv`, `.git`, caches and the preprint PDF).

**Labels:** this phase produced no implementation. Every proposed choice is labelled PUBLISHED, ASSUMPTION, DERIVED or EXTENSION in the register.

## How to reproduce

Working directory `/Users/kashvi/Desktop/dtd`.

```bash
# existing suite, before any edit
.venv/bin/python -m pytest -q -rA -p no:cacheprovider

# arithmetic checks quoted in this report (project venv: numpy only)
.venv/bin/python reports/published/scripts/phase0_derived_checks.py

# PDF text and page images (needs PyMuPDF 1.26.4 in a separate environment; not a project dependency)
python reports/published/scripts/phase0_extract_pdf.py dynamic_trust_final_paper.pdf <text_dir> <png_dir>
python reports/published/scripts/phase0_crop_page.py dynamic_trust_final_paper.pdf 8 0.08 0.26 0.50 0.44 alg1.png

shasum -a 256 dynamic_trust_final_paper.pdf
```

**Environment:**

| Item | Value |
|---|---|
| Machine | Apple M2, 8 GB RAM |
| OS | macOS 26.5.2 (Darwin 25.5.0) |
| Python | 3.13.5 |
| Python packages | numpy 2.5.4, matplotlib 3.11.2, pytest 9.2.0 |
| Git | HEAD `ff20166efc277885b5651ff3d3949bb73fa347ce` on `main`; dirty (19 tracked files modified, 59 untracked entries: the uncommitted Phase 6 work); tag `baseline-v1` is on b097f11 |

## Verification

**Existing tests, before any change:** `148 passed in 68.77s`, exit code 0, no failures, no skips (`logs/phase0_pytest_before.txt`). These are legacy tests; they say nothing about the journal settings.

**Derived arithmetic (recomputed by `phase0_derived_checks.py`):**

| Paper statement | Recomputed | Agrees? |
|---|---|---|
| Half-life at α = 0.8 is ≈ 0.43 rounds (p. 6) | 0.4307 | yes |
| Theorem 4 example gives 4 rounds (p. 9) | ln(1.19·0.01 / (0.94·2.9)) / ln 0.2 = 3.376 → 4 | yes |
| AEWMA FPR 0.06% ± 0.59% = one honest flag in 100 runs, 17 honest (p. 11) | 1 trial at 1/17: mean 0.0588%, sample SD 0.588% | yes |
| Table 4 CIs | t(99)·SD/√100: [8.38, 8.62], [1.60, 1.80], [5.21, 8.59]; AEWMA FPR [−0.06, 0.18] shown as [0.0, 0.2] | yes (FPR truncated at 0) |
| Improvements 80%, 99%, 81% | 80.0%, 99.1%, 81.3% | yes |
| α < 0.1 only when γ > 7 under normalization (p. 7) | 0.8/(1 + γ) < 0.1 ⇔ γ > 7 | yes |
| 190 × 12,350 ≈ 2.35M (p. 10); 4,950 edges at N = 100 (p. 14) | 2,346,500; 4,950 | yes |
| "α drops to ≈ 0.8/(1 + 5σ_base) ≪ α_base" (p. 12) | 0.635 with raw β = 1 and σ_base = 0.052 | **no** under raw β (holds only if normalized) |

## Findings

### F1. Corrections to the task brief (the PDF wins)

| Brief said | PDF says | Effect |
|---|---|---|
| Algorithm 1 has μ_t ← median(X_t), conflicting with Eq. 10 | Line 1 is **μ_t ← mean(X_t)** (p. 8, read at 300 dpi) | A-08 is resolved; no mean/median conflict exists. Only line 11 uses a median (consensus) |
| "Label public rounds 1..140" | Sec. 7.3 uses "rounds 0–74"; Figs. 3 and 5 plot from 0; Sec. 3.1 uses 1..T | Proposed rounds 0..139 with first malicious round 100 (A-09, key decision) |
| (not covered) | Fig. 5 shows rounds 0 to ~120; the text gives no E3 horizon | New A-24 |
| (not covered) | Fig. 1 draws oracle 20 adversarial and oracles 1–3 and 17 honest | Weak evidence for attackers at the highest indices (A-28) |
| (not covered) | The simulator used NetworkX and NumPy (Sec. 7.1) | A-20 |

The brief's other transcriptions (Eqs. 1–20, Table 2, Table 3, Table 4, E1–E6 targets) agree with the PDF.

### F2. Engine audit (`dtd/`) against the journal

The update rules are already correct; the problems are defaults, calibration and the generator.

| Area | Finding | Matrix row / register |
|---|---|---|
| Eqs. 1, 2, 9, 10, 11, 13 and Alg. 1 order | Implemented as the journal states (literal Eq. 1, raw Eq. 2 mode, population σ about the mean, strict `S < τ`, repeated slashing, median of C_t) | M-04, M-05, M-14, M-18, M-19, M-23–M-31 |
| Table 3 constants | `default_params` has σ_noise = 0.02 and a shared calibrated K ≈ 0.2089; the journal publishes 0.052 and per-method K = 1.19 / 31.5. A `K_by_method` hook exists in `simulation.trust_scale` | M-53f, M-53h |
| Eq. 12 | `sigma_calm` is a **mean** over rounds 70–139 of a calibration run; the journal specifies a **median** over a trailing window | M-21, A-02 |
| MIS | Greedy is correct (min current degree, lowest index on ties). The legacy `paper_literal` profile uses the exact solver, which the journal does not use as its algorithm. Greedy's selection order is not logged | M-28, M-34, A-05 |
| Attack reports | `generate_reports` adds honest-size noise to y + δ; Sec. 3.2.1 gives y_t + δ exactly | M-08, A-10 |
| Validation | No rejection of unknown keys, \|A\| ≥ \|H\|, α_base ∉ (0, 1] or negative noise (only K ≤ 0 is checked) | M-07, M-15, A-21 |
| Determinism | One RNG stream per run; reports are identical across methods for a seed (tested) | A-16 |

`default_params` and `calibrate` are pinned by `tests/test_frozen.py` and `tests/test_regression.py`, and the IoT and benchmark code depend on them. **Journal settings must therefore live in new, separate profiles; legacy defaults stay untouched.**

### F3. Experiment and metric audit (`experiments/v2/`, `dtd/metrics.py`)

- **E2 (legacy):** runs with no attackers (20 honest). Table 4's FPR uses 17 honest nodes (A-13).
- **E3 (legacy):** 30 runs, against the journal's 100; the hard-coded Theorem 4 bound of 3 comes from the earlier formula, while Eq. 18 gives 4 for the paper's example (M-43).
- **TtD metric:** inclusive, as published. It does **not** check whether an attacker was already flagged before the switch, so a pre-flagged attacker would score TtD = 1 (A-23).
- **FPR variants:** D12a/b/c exist. The journal's "0.06% ± 0.59%" is reproduced exactly by a per-trial distinct-node share and not by a node-round share, which identifies the metric family but not the window (A-14).
- **Recovery:** the legacy reference is the mean of rounds 65–74; Eq. 8 uses round t_start − 1 (A-26).
- **E4 and E5:** the E4 grid (β 0.1..2.0 step 0.1 × γ 1..5, 50 runs) already matches Fig. 6's 20 × 5 cells; the E5 grid adds N = 40 and 60 (extension).

### F4. Theory audit (`theory/`)

The legacy checks cover Eqs. 3, 4, 14/15, Theorems 1–4 and Properties 1–3, but:

- they use the earlier numbering (journal Eq. 13 onward shifts by one);
- they use legacy settings;
- they use the earlier Theorem 4 formula.

None of their verdicts may be carried forward (brief, Phase 6). Proposition 1 and the Caro–Wei bound are new in the journal and have no tests.

### F5. Stale earlier-version material

The full inventory is in `LEGACY_TO_JOURNAL_DIFF.md` Sec. 6:

- **Code and data (13 entries):**
  - 12 code files, including `summarize_v2.py` (targets 9.0, 7.1, 0.4, 0.92, 0.78, 2.3, 3.1, 9.2, 11.3), `paper_experiments.py`, `run_theory.py`, `audit/make_manifest.py` and `benchmark/summary_figures.py`. The last of these draws 0.4% / 7.1% and "recovery in 3–5 rounds" on two summary figures.
  - 1 data file: `audit/paper_coverage.csv`.
- **Tests:**
  - Three carry earlier-version targets or numbering: `test_verdicts_v2.py`; the "eq14" name in `test_theory_checks.py`; and the name `test_table3_values_in_every_profile`, which does not check σ_noise or K.
  - Three more pin legacy settings: `test_frozen.py`, `test_frozen_v2.py` and `test_regression.py`.
- **Reports and docs:** all 19 legacy reports.
- **Result tables:** six groups.
- **CI:** the workflow contains no journal expectations.

None was edited.

### F6. Provenance

Legacy decisions D1, D8 and D14 drew on the authors' repository.

- **δ, σ_noise and K:** these now come from Table 3, so the journal profiles do not inherit anything from that repository through them.
- **Surrogate ground truth N(2000, 5):** this is the only remaining trace. It is disclosed (A-11), and it cannot affect any trust-based metric under the published additive noise model.

### F7. Internal inconsistencies in the journal

These are recorded, not resolved by guessing:

1. **What γ multiplies:** Eq. 5 and Sec. 7.3 put γ on the variance; Sec. 7.1, the abstract, Sec. 4.1.1 and the Theorem 3 proof put it on the standard deviation (A-03).
2. **β vs β\*:** Table 3's "β = 1.0" fits Eq. 11 (raw β) in some passages ("α_t remains close to α_base", "decrease slightly") and Eq. 12 (β\*) in others ("7σ_normal", "≪ α_base", the Fig. 6 plateau) (A-01).
3. **"0.8/(1 + 5σ_base) ≪ α_base":** with σ_base = 0.052 this evaluates to 0.635, which is not ≪ 0.8.
4. **Round numbering:** Sec. 3 uses 1-based rounds with the switch at T_switch + 1; Sec. 7 uses 0-based rounds with the switch at T_switch (A-09).
5. **Round order:** Fig. 2 computes trust before the MIS; Algorithm 1 extracts the MIS first (A-07).
6. **E2 design:** Sec. 3.2.2 says the flash-crash scenario has "no malicious actors", but Table 4's FPR uses 17 honest nodes (A-13).
7. **Static volatility normalization:** Sec. 7.4 says the static baseline's "volatility normalization" inflates with more attackers, but Eq. 2 has no volatility term (A-27).
8. **Repeated settings:** the same nominal setting gives E1 TtD 1.7 ± 0.5 and E5 (N = 20) 1.8 ± 0.4; static TtD at \|A\| = 3 is 8.5 in Table 4 and 8.4 in E6. Run counts differ (100 vs 50), so this may just be sampling.
9. **Static storage:** Sec. 4.1 says the static model needs O(t) storage; Table 1 says O(N²); Eq. 2 can be kept as a running sum.
10. **Honest flags during the crash:** Fig. 5's AEWMA mean honest trust dips to ≈ 0.08 during the crash, below τ = 0.4. By Algorithm 1 line 10, honest nodes would then be slashed during the crash; the paper does not discuss this. Theorem 4's E_0 ≈ 2.9 implies the same dip (0.94·e^(−2.9/1.19) ≈ 0.08).
11. **Calm trust levels:** the paper's calm trust (≈ 0.94 AEWMA; static ≈ 0.84 at round 75) implies a mean honest disagreement of ≈ 0.073 per round. Table 3's σ_noise = 0.052 gives 0.0587 under the stated N(0, σ_noise) model (A-33).
12. **SSTORE cost:** Sec. 6.2 says each edge update is one 2,900-gas SSTORE, but the arithmetic multiplies by the 12,350-gas `_updateEdgeWeight` figure.
13. **"Prove":** the contributions say the paper proves that adaptation opens no new attack vector "(Sect. 7.4)"; that section is an experiment, not a proof.

## Comparison with journal

No journal-setting simulation was run in Phase 0. The table below lists **pre-run analytic expectations**:

- They are rough mean-field hand calculations: noise and MIS effects are largely ignored.
- They are recorded **before** any run so they cannot be adjusted later.
- They are **not** used to choose any assumption.

They show which open decisions carry the most weight.

| Metric | Journal | Expectation (DERIVED, approximate) | Main dependence | Same definition? |
|---|---|---|---|---|
| Calm AEWMA honest trust | ≈ 0.94 | ≈ 0.954 | – | yes |
| Static honest trust, round 75 / 100 | ≈ 0.84 (Fig. 5) / ≈ 0.80 (Fig. 3) | ≈ 0.876 / ≈ 0.838 | – | approx. (read from figures) |
| E1 static TtD | 8.5 ± 0.6 | ≈ 8 | A-04, A-09 | yes |
| E1 AEWMA TtD | 1.7 ± 0.5 | raw β: ≈ 1; normalized β: ≈ 12 | **A-01** | yes |
| E2 static FPR at 5× | 6.9% ± 8.5% | ≈ 0% with the 40-round window; ≈ 100% if the whole run is volatile (SD reading) | **A-12**, A-03 | window unknown |
| E2 AEWMA FPR at 5× | 0.06% ± 0.59% | ≈ 0% | A-12 | window unknown |
| E3 AEWMA trust at crash end | ≈ 0.08 (Fig. 5) | 0.11 (raw β, SD × 50); 0.66–0.79 (other three profiles) | **A-01, A-03** | approx. |
| E3 static trust at round 85 | ≈ 0.22 | 0.33 (SD × 50); 0.75 (variance × 50) | A-03 | approx. |

## Unresolved items and assumptions

The full set is in `ASSUMPTION_REGISTER.md` (33 entries). The key decisions, all proposals until approved:

| ID | Proposal | Why it matters |
|---|---|---|
| A-01 / A-03 | Four co-equal journal profiles (raw/normalized β × variance/SD γ); no single "primary" profile | The expectations above differ by profile far more than any other choice |
| A-02 | σ_normal = median over 30 rounds of an independent calm calibration run | Defines normalized β |
| A-04 | θ = 3·μ_d, one absolute θ shared by both methods | Under cumulative weights the static graph becomes complete and greedy then keeps one node; this will be logged, not fixed |
| A-09 | Rounds 0..139, first malicious round 100 | Departs from the brief's 1..140 suggestion |
| A-12 / A-13 | E2 volatility and FPR window = rounds 100–139, with the 3 attackers active (17 honest) | Decisive for the static FPR result |
| A-23 | Attacker flagged in round 99 is excluded from fresh TtD | Required by the brief; affects static TtD if static pre-flags attackers |
| A-28 | Attackers at the highest indices | Interacts with greedy's lowest-index tie-break |

## Scientific integrity checks

| Check | Answer |
|---|---|
| Were paper values used for fitting? | **No.** No journal-setting simulation has been run. Paper values were used only to check the paper's own arithmetic (CIs, 1/17, Theorem 4 example) and to identify what Table 4's FPR can mean. |
| Did any code or metric definition change after inspecting outcomes? | **No.** No code changed. |
| Were failures, missing data and censored trials retained? | Yes. No result file was touched. Legacy counterexamples and results are preserved, and the snapshot holds the full Phase 6 state. |
| Was the earlier preprint consulted? | **No.** Its file was hashed, not opened. Legacy repository files that describe it were read as artifacts under audit. |
| Was the authors' repository consulted? | **No** (its earlier legacy use is disclosed in F6). |

## Requested review

**Phase 0 is complete.** Please share these with your independent reviewer before I proceed:

- `reports/published/PHASE0_AUDIT.md`
- `ASSUMPTION_REGISTER.md` and `assumptions.yaml`
- `PAPER_TO_CODE_MATRIX.md`
- `LEGACY_TO_JOURNAL_DIFF.md`
- the pre-change test log

In particular, please review these decisions:

1. **A-01 / A-03:** the four co-equal journal profiles, with no single "primary" profile.
2. **A-04:** one shared absolute θ = 3·μ_d for both methods, and its logged consequence for the cumulative static graph.
3. **A-12 / A-13:** the E2 window (rounds 100–139) with the 3 attackers active.
4. **A-09:** 0-based rounds with first malicious round 100.

**Repository and scope questions (the user's call):**

5. **Git:** the Phase 6 work is uncommitted on `main`. Before Phase 1 edits code, should I commit it as-is and then create a `published-reproduction` branch, or keep working uncommitted? Nothing has been committed.
6. **Legacy docs:** should each legacy report get a one-line "LEGACY: not a published-paper reproduction" banner at the top (an in-place edit of line 1 only), or should they stay untouched, relying on the index in `LEGACY_TO_JOURNAL_DIFF.md` Sec. 6.4?
7. **Phase 7 (Solidity and Table 2 gas):** in scope or out of scope? It needs a Node/Hardhat toolchain.
8. **A-11:** keep the disclosed synthetic ground truth, or name an ETH/USD source and date range to acquire?

**What Phase 1 depends on:** approval (or changes) of A-01–A-06, A-09, A-10, A-16, A-21, A-28, and answers to questions 5 and 6.

**Phase 1 plan once approved (all additive; legacy modules, defaults and frozen tests unchanged):**

- A new journal configuration module holding the published constants, the A-xx defaults, the four profiles and the diagnostic comparator. It will reject unknown keys and invalid values.
- A greedy MIS that logs its selection order.
- A new report generator: exact y + δ, named RNG streams, γ applied to honest reports only.
- A journal engine path that logs every intermediate value.
- An independent slow reference implementation of one round.
- `tests/published/`, covering the brief's Sec. 4 checks that do not need experiment runs.
- Golden traces for two hand-checked rounds under each β profile.
- `PHASE1_ENGINE.md`.

Expected runtime: tests only, under a minute. No Monte Carlo runs until after the Phase 2 review.

## Decisions received (2026-11-04)

Logged in `DECISIONS.md`:

| Question | Answer | ID | Effect |
|---|---|---|---|
| 5. Commit Phase 6 and branch? | No | J0-1 | Work continues uncommitted on `main`; each code-editing phase first records `git status` and a tracked-diff hash |
| 6. LEGACY banners? | Yes | J0-2 | Banner prepended to the 19 legacy reports listed in `LEGACY_TO_JOURNAL_DIFF.md` Sec. 6.4; nothing else in them changed |
| 7. Phase 7 (Solidity, gas)? | Out of scope for now | J0-3 | Matrix rows M-44–M-48 and M-68 marked accordingly; the final classification will be a simulation-only reproduction |
| 8. Ground truth? | Synthetic | J0-4 | A-11 resolved: disclosed surrogate, no ETH/USD data |

**Still pending:** the reviewer's answers on review items 1–4 and any other register entries (J0-5). Phase 1 has not started.

## Post-review amendments (2026-11-05)

The independent review (R0, `PHASE0_INDEPENDENT_REVIEW.md`) gave conditional approval to start Phase 1. Everything below is logged in `DECISIONS.md`.

| Change | ID |
|---|---|
| Register and YAML rewritten as **frozen v1** with every R0 decision and cross-cutting rules C1–C8; hashes in `FREEZE_LOG.md` | J1-0, J1-6 |
| Experiment design grid v1 (`PRE_REGISTERED_EXPERIMENTS.yaml`): attacker-state × window factorial, θ diagnostics, identity policies, required CSV columns | J1-0 |
| Legacy state committed as `080b5c6` on `legacy-prejournal-snapshot`; journal work on `published-reproduction` (supersedes J0-1) | J1-1 |
| LEGACY banners removed again; legacy files byte-identical to the snapshot; index in `reports/legacy/README.md`; hash manifest enforced by test (supersedes J0-2) | J1-2 |
| Legacy reports not moved (every one is referenced elsewhere) | J1-3 |
| Phase 7 deferred, not dropped (amends J0-3) | J1-4 |
| Synthetic truth approved; authentic-data gap stays open (amends J0-4) | J1-5 |
| Journal PDF added to `.gitignore` | J1-7 |

No journal-setting E1–E6 outcome was run, inspected or consulted for any of these choices.
