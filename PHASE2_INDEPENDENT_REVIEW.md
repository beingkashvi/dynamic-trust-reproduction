# Phase 2 — Independent Reproduction-Protocol Review (R2)

**Decision: CONDITIONAL PASS — release Phase 3 only after the mandatory safeguards below are implemented and tested.**

**Reviewed:** `PHASE2_PROTOCOL.md`, `PRE_REGISTERED_EXPERIMENTS(1).yaml` (registry v2), `PRE_REGISTERED_EXPERIMENTS_v1.yaml`, `EXPERIMENT_REGISTRY.json`, `GRAPH_DEGENERACY_NOTE.md`, `REPORT_GENERATOR_CHECKS.md`, `DATA_PROVENANCE.json`, `DECISIONS.md`, `FREEZE_LOG(1).md`, `phase2_code_diff.patch`, five uploaded test files, `phase2_pytest_full.txt`, `phase2_smoke_evidence.txt`, and `phase2_budget.txt`. Compared against the journal-version specification and prior R0/R1 decisions. **No author preprint is an authority for this review.**

## 1. Evidence and review limits

The documentation says no headline E1–E6 outcomes have been run or inspected. I saw no contradictory evidence in the submitted package. The tests in the supplied log report **345 passed, zero failed**, but I could not execute the entire repository: the complete current codebase, its environment, and `APPROVALS.json` were not provided. Thus that is **reported test evidence**, not an independent 345-test rerun.

I independently:

- Verified SHA-256 hashes of the uploaded registry v2, archived registry v1, expanded JSON, protocol, graph note, provenance JSON, and patch against Freeze F2. They match.
- Reconstructed the executable cell registry from the supplied `experiments/published/registry.py` patch using its documented 15%-attacker rounding rule; compared all generated entries with `EXPERIMENT_REGISTRY.json`. **All 1,171 cells matched exactly**, with unique cell IDs and a total of **88,390 runs**.
- Inspected the actual added implementations of `dtd/journal_metrics.py`, `experiments/published/{records,registry,runner,summarize}.py` and the supplied tests, rather than relying only on phase-report claims.
- Checked that the primary paper parameter and ambiguity decisions have not been silently replaced by outcome fitting; E2 active/dormant/none and both β/γ readings are preregistered, and alternative θ policies are explicitly marked non-paper diagnostics.

## 2. Strengths — accept as implemented in the submitted patch

1. **Preregistration and provenance:** Retained old frozen F1 register/grid; logged F2 changes before headline outcomes; frozen JSON matches executable registry; paper hash and code/config hashes recorded per run.
2. **Experimental coverage:** E1 (3,100 runs), A29 (90), E2 (49,000), E3 (5,000), E4 (22,500), E5 (6,000), E6 (2,700). Duplicate static β cells are appropriately suppressed.
3. **Evaluation transparency:** FPR ever/end/node-round/fresh/conditional forms; exact honest denominators; pre-existing flags; stake loss; TtD coverage and censoring; recovery per node, per run, and on the mean curve.
4. **Adversarial alternatives:** E2 active/dormant/none, 3 volatility-event windows, raw/normalized β, variance/SD γ, identity-position stress, θ diagnostics and time-averaged static labeled diagnostic.
5. **Safety of stored runs:** `runner.py` checks the stage approval before starting, includes version/provenance keys, writes deterministic gzip with atomic rename, and refuses to overwrite existing files with a different key.
6. **Graph degeneracy:** The fixed shared θ and cumulative Eq. 2 produce a nearly immediately complete static conflict graph in Phase 1 diagnostics. The protocol preserves—not hides—this result and includes graph density, singleton consensus, and attacker-location information.

## 3. Mandatory corrections before Phase 3 (release blockers)

### R2-1 — Fail closed when a headline summary is incomplete or its input records are inconsistent

**Code:** `experiments/published/summarize.py`, especially `load_cell_records()`, `cell_row()`, and `main()`.

**Observed in patch:** `load_cell_records` returns both found records and missing seed indices. `cell_row` records `trials_found` and `missing_seeds`, but `main` still writes ordinary `<experiment>_cells.csv` and `<experiment>_graph_degeneracy.csv` and exits successfully even when a cell has missing trials. On loading, the summarizer does not independently verify each record's provenance key against the registered `cell`, calibrated configuration, paper hash, source hash, and actual filename seed. `runner.py` does check keys when *resuming a run*; this does not make the separately callable summarizer safe.

**Required:** For *official headline* summaries, require **100% of registered cells and seeds**, validate every stored record's key, seed, group/count invariants, and configuration, and fail with a nonzero exit code on any missing, duplicated, malformed, wrong-source or wrong-cell record. A separate explicitly named `--allow-partial-preview` mode is fine for diagnosis, but its output must carry an unmistakable `INCOMPLETE — NOT A REPRODUCTION RESULT` label and must never overwrite official summaries. Treat records with mismatched source hashes as invalid even if the gzip parses.

**Required tests:** Missing last seed; missing whole cell; wrong source hash; wrong PDF hash; wrong cell ID; wrong seed inside a correctly named file; malformed gzip; extra unintended seed; current summarizer refusing to emit an official headline table in every case. Confirm full completed test cells aggregate successfully. Also test that a finished stage cannot be summarized in a different code/registry version without explicit versioned analysis metadata.

**Why mandatory:** A 99-cell/100-cell result can look like a valid published summary under the current CLI, and a copied file could be included without a provenance error.

### R2-2 — Restrict paired comparisons to genuinely comparable populations and report censoring honestly

**Code:** `experiments/published/summarize.py::paired_comparison()` and Phase 3 comparison-generation code.

**Observed in patch:** The helper requires matching seed/report hashes, which is good, but identical report matrices do **not** imply identical evaluation populations. For example, E2's dormant and no-attacker variants can generate identical all-honest reports but use different denominators (17 designated-excluded versus 20 counted). Likewise, comparisons using different primary FPR windows or different at-risk attacker sets cannot be automatically interpreted as a method effect. `improvement_from_means` also currently calculates a ratio of available, non-`None` means without requiring matched eligible/detected attackers.

**Required:** Before producing a paper-style AEWMA-versus-static effect or CI, assert the same experiment, seed, report hash, designated identities, genuinely malicious identities, counted honest set, volatility schedule, and **same metric/window/denominator definition**. The compared methods may differ; predeclared β/θ/method variants may differ when explicitly labeled, but never treat changed populations as a paired method effect. For TtD, compute the paper-style percentage reduction only when both arms have complete, comparable detection in the same eligible trials/attackers. Otherwise mark the ratio *conditional/non-comparable* or *N/A*, and lead with detection coverage and a correctly defined restricted-mean detection time with censoring.

**Required tests:** `dormant` vs `none` same report hash but different honest sets must be refused as a method comparison; different scoring windows refused; different attacker sets refused; one arm with censored TtD and one fully detected must not produce an unqualified headline percentage improvement. Matched eligible and fully detected arms should pass, and CI should use paired differences on precisely the same seeds.

**Why mandatory:** This directly affects whether the reported 80% TtD improvement or 99% FPR reduction is meaningful.

### R2-3 — Freeze the analysis code separately from engine code and identify both in outputs

**Code:** `experiments/published/runner.py::SOURCE_FILES` and `experiments/published/summarize.py`.

**Observed in patch:** The source hash identifies 11 engine/run-side files and appropriately includes `dtd/journal_metrics.py` and `experiments/published/records.py`, but **not `experiments/published/summarize.py`**, which determines headline aggregation, TtD handling, comparisons, CIs, and exported tables. It is possible to change the report-generation logic after a run without the resulting CSV identifying that change.

**Required:** Leave the raw simulation records keyed to the frozen engine hash. Additionally generate an **analysis-code hash** over the reporting/aggregation code and metric definitions; store it in a `summary_manifest.json` and in every official summary/table or adjacent manifest, along with raw source hash, registry v2 hash, PDF hash, input run ID, and completeness validation outcome. Produce versioned official tables, not silent overwrites if only summary code changes. This need not invalidate or rerun the 88,390 raw simulations.

**Required tests:** Modify reporting code on a scratch copy and verify summary-analysis provenance changes; reject a stale official summary manifest; rerunning identical analysis must produce identical numerical contents; recorded provenance should distinguish changed analysis code from unchanged simulation code.

**Why mandatory:** An independent reviewer must be able to reproduce *the published numerical claims*, not just reproduce raw JSON files.

## 4. Important clarification / documentation correction

### R2-4 — Correct the almost-sure graph-completion statement

**Document:** `GRAPH_DEGENERACY_NOTE.md` §1–2.

It currently says that *every* pair eventually crosses any finite θ almost surely under the attack model, then acknowledges that two attackers who submit exactly the same biased report can have **zero subsequent mutual disagreement**. These statements cannot both hold without a further condition. The initial 100 honest rounds make crossing very likely in this calibration, but **not probability one**: a pair can remain below θ at switching time and never cross afterward.

**Required correction:** Scope the almost-sure completeness theorem to pairs that continue to have sufficiently persistent positive disagreement (e.g. indefinitely honest independent Gaussian reports). For the finite-honest-prefix whitewashing model, state the conditional result: *if all pairs have crossed θ before the coordinated attack begins, then completeness persists thereafter*; otherwise the static graph may remain incomplete among identically reporting attackers. Keep the actual five-seed graph-collapse observation unchanged. This is a documentation/theorem-precision correction, **not** a reason to change θ, the engine, or experimental assumptions.

### R2-5 — Do not call each secondary scoring window a new experiment

The extra `pre_event`, `post_event`, `pre_switch`, `post_switch`, `full_run`, and endpoint windows are good **within-run scoring sensitivities**, because the same report stream is used. In official tables, identify the predeclared **primary window**, label secondary windows as *SCORING-WINDOW-SENSITIVITY*, and avoid counting the resulting multiple correlated estimates as additional independent Monte Carlo runs.

### R2-6 — Specify release-time safeguards and archive outputs

Before actual Phase 3 execution, commit the Phase 2 code and note the commit SHA. Verify `APPROVALS.json` is valid and initially has no approved stages (not uploaded here), then explicitly approve `phase3` only after R2-1 through R2-3 are implemented. Execute E1/A29/E2 under the frozen v2 registry, without changing assumptions after seeing outcomes. Keep per-cell failures and missing trials visible. The ≈84-minute overall runtime and ≈350–400 MB storage budget are estimates only; check free disk space and allow variance, particularly for exact-MIS audits.

## 5. Decisions on the four questions asked in PHASE2_PROTOCOL.md

**(1) A-23 eligibility — ACCEPT WITH TRANSPARENCY.** Using “not flagged in the last pre-attack round” as the primary *fresh-eligibility* rule is reasonable for switch-round detection, given that `preflag_any` and `preflag_last` are separately reported. A previously flagged attacker who recovers before switching is not equivalent to a never-flagged attacker, so also give the stricter never-preflagged sensitivity when interpreting security claims. Do not drop zero-eligible or censored cases or assign TtD = 1 to them.

**(2) Scoring windows — ACCEPT.** The primary event-equals-scoring-window remains preregistered, with separate fixed-exposure scoring analyses. Distinguish them in reporting; do not multiply the nominal sample size by the number of windows.

**(3) `baseline_graph_degenerate` — ACCEPT AS A SENTINEL.** “Any complete conflict graph OR any singleton MIS before perturbation” is a conservative, frozen diagnostic. It is **not** equivalent to proof of unsound consensus; retain fractions, first occurrence, singleton identity, and attacker overlap to interpret it. The significance is especially high for the cumulative-static comparator.

**(4) Budget/staging/commit — ACCEPT AFTER R2-1 TO R2-3.** Phase 3 E1/A29/E2, then stop for review. Run primary cells first for operational debugging, but make no interpretive claim until all preregistered alternatives have finished and passed integrity validation. Commit code before execution; preserve freeze hashes and output manifests. Phase 7 is deferred, not implicitly completed.

## 6. Acceptance checklist to return with R2 revision

Provide a short `PHASE2_R2_FIXES.md` that states, for each R2-1 to R2-4, the file/line changed and precise test name. Include:

- [ ] Strict official-summary completion and raw-record provenance checks; negative tests for tampering/missing data.
- [ ] Paired-comparison population/window/eligibility checks and censor-aware reporting, with negative tests.
- [ ] Separately hashed, versioned summary-generation provenance; no silent re-analysis overwrite.
- [ ] Corrected graph-degeneracy proof scope with the empirical observations preserved.
- [ ] Original F1/F2 files archived unchanged; document any F2-revised analysis protocol in F2b, `DECISIONS.md`, and `FREEZE_LOG.md`, before looking at headline outcomes.
- [ ] All legacy plus journal tests pass; provide full output and new tests.
- [ ] Explicit statement that no E1–E6 headline outcomes were consulted during R2 fixes.
- [ ] `APPROVALS.json` content or its reviewed hash and `phase3` approval event, added **after** the corrections are checked.

**Decision rule:** If every mandatory item is verified, **Phase 2 is APPROVED and Phase 3 may run**. Do not change the frozen experimental cells, θ, β/γ readings, published K values, or the public numeric targets merely to make the results look better. If the authors' reported 80% / 99% advantages are not reproduced, that is a valid outcome.

## 7. A short instruction for the coding assistant

> Phase 2 received a conditional pass. Read `PHASE2_INDEPENDENT_REVIEW.md` and implement R2-1, R2-2 and R2-3 before unlocking Phase 3; correct the scope of the graph-degeneracy mathematical note under R2-4. Preserve the original frozen F1/F2 artifacts, record a versioned F2b correction and decision, and add targeted failing-before/fixed-after tests. Do not run E1/A29/E2 until the updated completion/provenance gates pass and the `phase3` stage is explicitly approved. Return `PHASE2_R2_FIXES.md`, the patch, new tests, test logs, relevant manifest hashes, and the still-unmodified approved experiment registry. Do not retune any assumptions or configurations against the journal's expected results.
