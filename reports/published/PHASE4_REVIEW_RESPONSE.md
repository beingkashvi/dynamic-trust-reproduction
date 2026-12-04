# Response to independent review R4

**Review answered:** `PHASE4_INDEPENDENT_REVIEW.md`.

## 1. Outcome

- **All findings are accepted.** There is no disagreement, and nothing was disregarded.
- **No genuine unresolved scientific or integrity issue blocks closure.** R4 passes the milestone and requires no change to the engine, assumptions, seeds, metrics or registry.
- **The review's figures match the project's data.** 18 checks, 0 failures (`phase4_evidence/review_response/review_crosscheck.txt`). This is the project checking its own copies, not independent verification. R4's own scripts and outputs were not in the repository, so its 25,704 and 636 check totals are taken as reported by R4.
- **Report wording is corrected in `PHASE4_RESULTS_ERRATA.md`,** with 10 qualifications. The official A1 tables and logs are unchanged.

**Classes used below:**

- **Done:** completed in this response or its commit.
- **Carried:** a limitation or prohibition that remains in force.
- **Open:** a recognised gap that stays open and does not block Phase 5.

## 2. Scope and integrity checks

| Ref | Finding | Accept | Cross-check | Action | Class |
|---|---|---|---|---|---|
| Decision, Sec. 8 | Pass for the numerical milestone; no further Phase 4 simulation or tuning | Yes | No simulation or parameter changed. `git diff` against `1d91c8f` shows no change under `dtd/` or `experiments/` | None | Done |
| Sec. 1 | Reviewer had aggregates and logs, not raw records, the repository, derived arrays or authors' code | Yes | Accurately describes the package sent | Keep the evidence boundary | Carried |
| Sec. 1, 2 | Replay of 27,500 and 462 tests are project-reported, not independently rerun | Yes | Report's Sec. 2 lacked this explicit wording | Erratum 10 | Done |
| Sec. 1 | Simulation-only under frozen assumptions; neither confirms nor refutes the authors' implementation | Yes | Report Sec. 1 | Keep | Carried |
| Sec. 2 table | 9/9 CSV hashes; 50/5,000 and 450/22,500; labels 6/20/24 and 400/40/10 | Yes | All recomputed and equal | None | Done |
| Sec. 2 table | 112 + 1,600 paired FPR rows; 800 paired TtD rows, all complete | Yes | Recomputed and equal | None | Done |
| Sec. 2 table | 25,704 field checks, 636 report comparisons, 2,370 CIs, 500/500 window joins | Yes | Not recomputed: R4's scripts are not in the repository. Row counts I could check agree | Reported as R4's own | Carried |
| Sec. 2 note | E4 detection cells use `post_switch`, with empty event fields; not a data defect | Yes | All 40 confirmed | None | Done |
| Sec. 2 | Manifests: A1, clean tree at `1d91c8f`, same hashes, 100 replay seeds per cell | Yes | Confirmed. E4 cells have 50 seeds, so the setting replays all 50 | None | Done |

## 3. E3

| Ref | Finding | Accept | Cross-check | Action | Class |
|---|---|---|---|---|---|
| Sec. 3 | Variance × 50 is the textual reading; SD × 50 must stay visibly secondary | Yes | A-25 anchor; report tables and labels keep it. The cross-reading is prominent in my summary because that's where the catastrophic flags occur, but it's labelled | Keep labels | Carried |
| Sec. 3 table | Six primary outcomes | Yes | All match `E3_cells.csv` | None | Done |
| Sec. 3 | Only the cross-reading raw-β mean is close to 4.7; SD 2.95 vs 0.8 | Yes | Report Sec. 4 and D1 | None | Done |
| Sec. 3, 5.4 | Trust recovery is not stake restoration; 96.74% holds only under A-15, never as a property of the authors' contract | Yes | Report summary didn't state the condition at that point | Erratum 4 | Done |
| Sec. 3, 5.5 | Static's 0% under variance is not evidence of sound consensus; θ and tie-break aren't established | Yes | Singleton share about 0.948; node 0 exception documented | Erratum 8 | Done |
| Sec. 3 | Round 119 static 0.722 and 0.336 vs paper's approximate 0.22 | Yes | Report Sec. 4 | None | Done |
| Sec. 3, 5.7 | Round-level curves and per-node distributions are project-derived | Yes | From `phase4_evidence/derived/`, now committed | Erratum 6. Files available for inspection | Open |

## 4. E4

| Ref | Finding | Accept | Cross-check | Action | Class |
|---|---|---|---|---|---|
| Sec. 4 table | Nine 5× SD values | Yes | All nine recomputed and equal | None | Done |
| Sec. 4 | Raw β = 1.2 is not the paper's β; TtD 1.57 in this grid cell | Yes | My report's 1.59 is the no-volatility detection sweep | Erratum 7 | Done |
| Sec. 4 | Variance grid all zero; β and β* axes kept separate | Yes | 0 pooled flags; A-30 | None | Done |
| Sec. 4 | Directional claims don't hold jointly under one interpretation | Yes | Report Sec. 5.3 | None | Done |
| Sec. 4, 5.7 | 2,975 + 9,146 flags equal 175 + 538 = 713 run equivalents; attackers-only claim stays PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED | Yes | Arithmetic confirmed. The audit's per-run rows are in `derived/` | Erratum 5 | Open |
| Sec. 4 | Static reference 50/50 degenerate, about 94.77% singleton | Yes | Recomputed: 94.77 | None | Done |
| Sec. 4 | 1,600 improvements `UNDEFINED_ZERO_COMPARATOR`; never translate to a numeric reduction | Yes | All 1,600 confirmed | Keep | Carried |
| Sec. 4 | E4's 2% vs E2's 6% at β = 1.0 needn't conflict: different seed counts | Yes | **Checkable here:** E2's flagged seeds are 9, 51, 65, 86, 88, 95, so one lies in seeds 0–49, giving 1 of 50 = 2%. The cross-phase seed match is in `derived/E4_vs_Phase3_seed_agreement.csv` (project-generated) | None | Done |

## 5. Statistical cautions

| Ref | Finding | Accept | Cross-check | Action | Class |
|---|---|---|---|---|---|
| Sec. 5.1 | t-intervals leave 0–100% in 1 E3 and 9 E4 cells; retain them, and add a labelled bounded post-hoc interval | Yes | Exactly 1 and 9. The table below gives all 10 | Erratum 1; `fpr_bounded_intervals_posthoc.csv` | Done |
| Sec. 5.2 | 0/50 upper 7.11%; 0/100 upper 3.62%; correlated nodes aren't independent trials | Yes | Recomputed and equal | Erratum 2 | Done |
| Sec. 5.3 | Grid pattern is descriptive given multiplicity | Yes | Report made no significance claim per cell but didn't say so | Erratum 3 | Done |
| Sec. 5.4 | A-15 dependence; sensitivities shouldn't be conflated with the paper | Yes | Sensitivity table labelled | Erratum 4 | Done |
| Sec. 5.5 | Static outcomes depend on θ and tie-breaking | Yes | A-04, A-05, A-28 | Erratum 8 | Carried |
| Sec. 5.6 | Keep "approximate, visually read" on figure values | Yes | Report marks them; D4 depends on them | Erratum 9 | Carried |
| Sec. 5.7 | Derived mechanism and E3 per-round profiles need independent inspection; not a Phase 5 blocker | Yes | Files are committed with this close | Offer in next package | Open |
| Sec. 5, closing | Do not retune β, γ, θ, attack magnitude or recovery criteria | Yes | Registry and hashes unchanged | Keep | Carried |

**Post-hoc bounded intervals, supplementary only.** The exact interval covers the chance of a run having any honest flag. In all E4 rows below every affected run flags all 17 honest nodes. The E3 row is different: its 2 affected runs flag only some nodes, so the interval there isn't an FPR interval.

| Cell | Setting | FPR % | Frozen t-interval % | Affected runs | Post-hoc exact % |
|---|---|---|---|---|---|
| E3-48e9a48c12 | AEWMA raw β, variance × 50, θ = 5μ_d (diagnostic) | 0.10 | [−0.04, 0.24] | 2 of 100 | [0.24, 7.04] |
| E4-a079f14d3d | Raw β = 1.0, 5× SD | 2 | [−2.02, 6.02] | 1 of 50 | [0.05, 10.65] |
| E4-90ea276177 | Raw β = 1.1, 5× SD | 4 | [−1.63, 9.63] | 2 of 50 | [0.49, 13.71] |
| E4-bb3349102c | β* = 0.2, 4× SD | 4 | [−1.63, 9.63] | 2 of 50 | [0.49, 13.71] |
| E4-ae86ea7038 | β* = 0.6, 4× SD | 4 | [−1.63, 9.63] | 2 of 50 | [0.49, 13.71] |
| E4-bff85ab178 | β* = 0.7, 4× SD | 4 | [−1.63, 9.63] | 2 of 50 | [0.49, 13.71] |
| E4-ccd998d943 | β* = 0.6, 5× SD | 98 | [93.98, 102.02] | 49 of 50 | [89.35, 99.95] |
| E4-60d96c9356 | β* = 0.7, 5× SD | 98 | [93.98, 102.02] | 49 of 50 | [89.35, 99.95] |
| E4-eb3fff7352 | β* = 1.4, 5× SD | 6 | [−0.82, 12.82] | 3 of 50 | [1.25, 16.55] |
| E4-c48ab7c145 | β* = 1.5, 5× SD | 4 | [−1.63, 9.63] | 2 of 50 | [0.49, 13.71] |

## 6. Phase 3 follow-through

| Ref | Finding | Accept | Cross-check | Class |
|---|---|---|---|---|
| Sec. 6 | Phase 3 response and errata are appropriate; 61 of 1,148 correction stands | Yes | `PHASE3_RESULTS_ERRATA.md` | Done |
| Sec. 6 | Highest-ID assignment is A-28, not a paper default | Yes | Erratum 7 of Phase 3 | Done |

## 7. Release and preservation

| Ref | Requirement | Accept | State | Class |
|---|---|---|---|---|
| Sec. 7 | Write this response; correct report wording by erratum; do not alter A1 CSVs or logs | Yes | This file and the errata. `PHASE4_RESULTS.md`, official tables and logs are unchanged | Done |
| Sec. 7 | Preserve outputs, manifests, raw files, scripts, logs and response under a committed evidence index | Yes | `phase4_evidence/README.md`, `RAW_ARCHIVE_STATUS.md`, in the closing commit. Raw folder and archive stay read-only outside Git | Done |
| Sec. 7 | Never rewrite earlier freeze logs or run records | Yes | Only appended to `DECISIONS.md` | Done |
| Sec. 7 | **Phase 4 raw archive has one copy on the Mac.** Off-device copy strongly recommended; if deferred, record the accepted risk and protect from mutation; do not call it a verified backup | Yes | **Deferred by the user; the risk is accepted and recorded.** Archive and run folder are read-only with checksums passing. See `RAW_ARCHIVE_STATUS.md` | Open |
| Sec. 7 | Close Phase 4, update tests without weakening them, authorize only `phase5`, READY on a clean tree before running | Yes | In the separate approval commit after this close | Done |
| Sec. 7 | Check 120/6,000 and 27/2,700 against the frozen registry first | Yes | Checked before the approval commit | Done |
| Sec. 7 | Validate, build A1, verify, rerun, preserve, write `PHASE5_RESULTS.md`, stop; no Phase 6 | Yes | See `PHASE5_RESULTS.md` | Done |
