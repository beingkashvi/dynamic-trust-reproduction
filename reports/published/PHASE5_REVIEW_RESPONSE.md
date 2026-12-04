# Response to independent review R5

**Review answered:** `PHASE5_INDEPENDENT_REVIEW.md` (byte-identical copy in `phase5_evidence/review_response/`).

## 1. Outcome

- **Every finding was checked, not just accepted.** The cross-check script is `scripts/phase5_review_crosscheck.py`, with output in `phase5_evidence/review_response/review_crosscheck.txt`: **117 checks passed, 0 failed, 2 rounding differences.**
- **All findings are accepted except for one number in R5's table.** That number is disputed below with reproducible evidence, and it changes no conclusion. A second rounding point corrects my own report as well as R5's wording.
- **No blocking integrity or mathematical problem exists.** Nothing requires a rerun, retuning or a registry change.
- **The cross-check is project-generated.** It went further than R5 could by reading all 8,700 raw records and recomputing the paired intervals from per-seed values. It is still the project checking its own data, not independent verification.
- **Report wording is corrected in `PHASE5_RESULTS_ERRATA.md`.** `PHASE5_RESULTS.md` is byte-identical to the reviewed version (SHA-256 `eb8c21f8812a2c3c1a1d664913d18bae27c9160e0e31456f1850e382f05733a2`), and the official tables and logs are unchanged.

**Classes:** **DONE** means completed in this response or its commit. **NONBLOCKING** means a limit or risk that stays open and doesn't block Phase 6. **OPTIONAL** means possible further work that isn't required. **BLOCKING** means it must be resolved first; **no finding has this class.**

## 2. Disputed or corrected numbers

| R5 location | R5 says | Project data | How to reproduce | Conclusion |
|---|---|---|---|---|
| Sec. 2, E5 TtD table, N = 100 static | **8.02** | **8.0147**, which rounds to **8.01** | `official/E5/E5_cells.csv`, cell `E5-a4a57db505`, `fresh_ttd_run_mean_mean` = 8.014666666666665 | **Disputed, narrowly.** The report's 8.01 stands. R5's reconciliation at this rounding would need 8.01. It may be a transcription slip, but R5's scripts aren't in this repository, so I can't confirm the cause. No conclusion changes |
| Sec. 2, E6, normalized β at \|A\| = 7 | "around 99.2% slower" | **−99.2528%**: −99.3 at one decimal | `official/E6/E6_paired_ttd.csv`, cell `E6-2c411ec7b4`, `paper_style_reduction_pct` | **Accepted in substance, corrected in precision.** R5's "around" is fair. My report is inconsistent: Sec. 1 and 6 say −99.2, while Sec. 4.1 says −99.3. **Erratum 2.** My Phase 5 hand-over message also said −99.2 |

## 3. Section 1: evidence boundary

| Finding | Accept | Cross-check and evidence | Action | Class |
|---|---|---|---|---|
| R5 is an analysis of supplied aggregates, not a rerun of the repository or the raw records | Yes | Matches the package sent. R5's audit script and check output (`phase5_independent_audit.py`, `PHASE5_OFFICIAL_AUDIT_CHECKS.txt`) are not in this repository, so I couldn't rerun them | Report R5's totals as R5's | NONBLOCKING |
| Replay, test, release and archive statements remain project attestations | Yes | The logs exist and agree, but they are the project's own | Erratum 9 | DONE |
| Derived timing, capture files, exact-MIS certificates and raw records weren't checked by R5, and those checks must not be attributed to R5 | Yes | No project document attributes them to R5. All `derived/` files are committed at closure for later inspection | Keep labels | NONBLOCKING |

## 4. Section 2: integrity and numbers

| Finding | Accept | Cross-check and evidence | Action | Class |
|---|---|---|---|---|
| E5: 120 cells, 6,000 records. E6: 27 cells, 2,700 records | Yes | CSV rows and `trials_found` sums match. All 8,700 raw records read | None | DONE |
| 10 of 10 official CSV hashes match | Yes | Manifest, run-folder file and evidence copy agree for all 10 | None | DONE |
| One code and registry identity; raw source and analysis hashes as stated | Yes | One identity per experiment. Every raw record has commit `e5e63b2`, `git_dirty_at_run` false and the frozen source hash | None | DONE |
| 15,824 aggregate checks, 0 failures | Yes, as R5's | Not recomputed, because R5's script isn't in the repository | Reported as R5's | NONBLOCKING |
| 1,419 Student-t recomputations consistent | Yes | My scope is wider: all 2,586 interval columns with n = 50 or 100 agree. R5's count has its own scope, which I can't reconcile without its script | None | DONE |
| Appendix reconciles 147 cells; comparison CSV has 41 rows | Yes | Both counts confirmed. I confirmed each cell is present, while R5 compared values too | None | DONE |
| Paired tables consistent; paired CI variance not reproducible from aggregates | Yes | **Now reproduced from raw per-seed values:** 392 paired FPR and 108 complete paired TtD intervals, all agreeing | Closes this gap at project level | DONE |
| Exactly one primary scoring row per cell; sensitivity windows are not extra trials | Yes | 147 cells, one primary row each | None | DONE |
| 462 tests, verify and rerun logs | Yes | Logs say so. R5 did not execute them | Erratum 9 | DONE |
| E5 TtD table | Yes, except N = 100 static | Other 15 values match. See Sec. 2 of this response | None | DONE |
| Raw β support for fast detection is directional; N = 20, 50, 100 values not reproduced; normalized β much slower | Yes | Raw 1.00 at all N; paper 1.8 / 1.7 / 1.9 | Erratum 4 | DONE |
| 20% attackers at N = 10, 16% at N = 50 | Yes | A-19 integer counts. Floor-rounding cells stay sensitivities | None | DONE |
| E5 primary 5× SD FPR numerators | Yes | All 12 match the official counts, and raw flags match official numerators in all 147 cells | None | DONE |
| All primary 5× variance cells have 0 flags; no relative advantage is established | Yes | 12 active-attacker variance cells, 0 flags | Keep | DONE |
| 320 paired rows `UNDEFINED_ZERO_COMPARATOR` | Yes | 320 of 320, none with a numeric improvement | Keep the status | DONE |
| 0 of 50 upper limit 7.11%; pooled denominators aren't independent | Yes | Recomputed. Flags are clustered by run | Erratum 3 | DONE |
| 338 flagged runs consistent with numerators, but attackers-only rounds not verified by R5 | Yes | Numerators give 338. The audit's run list equals the flagged runs in the raw records, and all 338 audit rows show attackers-only sets at every flag round. This remains the project's own replay | Label stays **PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED**. Erratum 5 | NONBLOCKING |
| E6 TtD table | Yes | All 9 match | None | DONE |
| 75.1% at \|A\| = 7, not about 81% | Yes | (8.03 − 2.00) / 8.03 = 75.09% | Keep 75.1% | DONE |
| Static stays near 8 rather than rising 8.4 → 10.7 | Yes | 8.04 / 8.04 / 8.03 | Keep | DONE |
| E6 reproduced in part for raw β, not jointly with E5 FPR | Yes | Raw β has FPR 66 / 2 / 0 / 0%, against paper values under 0.15% | Keep | DONE |
| E6 static identity table | Yes | All 9 values match | Keep | DONE |
| All primary static runs degenerate; singleton about 94.8% | Yes | 0.948 in all three cells | Keep | DONE |
| Unconditional reductions only for `COMPLETE_COMPARABLE` | Yes | 12 complete, 12 conditional, 12 not comparable. No non-complete row has a paper-style reduction | Keep | DONE |

## 5. Section 3: qualifications

| Ref | Finding | Accept | Cross-check and evidence | Action | Class |
|---|---|---|---|---|---|
| 3.1 | Five E5 ever-FPR intervals leave 0–100%; six cells across all percentage metrics; the sixth is `end_pct` in `E5-ba4f26d737` | Yes | **Exactly five and six,** both confirmed. "Primary" here means each cell's primary window: of the five, three are PRIMARY-BY-PROVENANCE, `E5-39efb49ca1` is a floor-rounding sensitivity and `E5-617642adad` is an extension. No E6 cell has one | Erratum 1, new table `review_response/fpr_bounded_intervals_posthoc.csv` | DONE |
| 3.1 | Not a numerical bug; retain frozen intervals, and add a caveat and labelled bounded intervals | Yes | Frozen values unchanged. The new intervals are labelled post-hoc and describe runs, not pooled oracles | Erratum 1 | DONE |
| 3.2 | Multiplicity and dependence; no sweeping superiority; exact intervals are supplementary | Yes | Report Sec. 8 says this for E5 and E6. Shared seeds confirmed by the paired tables | Erratum 3 | DONE |
| 3.3 | Capture mechanism and N-dependent rule remain project-generated, and the rule is a hypothesis where applicable | Yes | The report labels the rule DERIVED and its explanation HYPOTHESIS, but finding 4 in its Sec. 1 reads too strongly. **The rule is a necessary condition under stated graph assumptions, not a proven account of every outcome.** The rule doesn't predict rates | Erratum 5 | DONE |
| 3.4 | 4,950 exact; timing is project-generated; a slope near 1 doesn't prove O(N) or contradict O(N²); report CPU and gas separately | Yes | Slope 1.007 and MIS share 88.1% recomputed from the project's profile. Its raw timing has not been independently checked. The report's "hide the N² growth" states an unmeasured cause | Erratum 6 separates the four quantities. Gas is Phase 7 | DONE |
| 3.5 | Don't generalize A29's N = 20 exact-MIS audit to N = 50 or 100; this doesn't make Phase 5 incomplete | Yes | All 147 cells: `mis_solver` greedy, `audit_exact` False | Erratum 7 | DONE |
| 3.6 | Unspecified θ, identity, integer counts, β, report stream and FPR window; synthetic-truth simulation; Solidity and gas deferred | Yes | All 147 cells have θ = 3.0μ_d and no attack noise. See Sec. 7 of this response | Erratum 8 | NONBLOCKING |
| 3.7 | Single-device archive risk; R5 couldn't restore it | Yes | Tar hash matches, and the archive and all run-folder files are read-only. **No off-device copy exists,** by the user's decision (J4-1) | `RAW_ARCHIVE_STATUS.md` | NONBLOCKING |

## 6. Section 4: release conditions

| Item | Requirement | Accept | State | Class |
|---|---|---|---|---|
| Decision | Pass; no change to E5/E6; E5 FPR superiority not reproduced; a valid mixed result, **not a universal refutation** | Yes | No rerun. Erratum 4 states this directly | DONE |
| 4.1 | Write this response, keeping A1 tables and prior reports unchanged | Yes | This file and the errata | DONE |
| 4.2 | Commit the report, summaries, manifests, response and index; record the closing SHA without rewriting history | Yes | In the closing commit. The SHA is recorded in the next commit, because a commit can't contain its own hash. Execution commit `e5e63b2` is untouched | DONE |
| 4.3 | Inspect the frozen plan and journal statements rather than preprint-era files | Yes | Done before the gate. `theory/` and `THEORY_VALIDATION.md` are not used | DONE |
| 4.4 | Authorize only `phase6`, keep negative tests, run the suite, clean tree, release check or a versioned theory gate | Yes | See `PHASE6_EVIDENCE_INDEX.md` | DONE |
| 4.5, 4.6 | Re-derive every claim and produce the Phase 6 deliverables, then stop | Yes | See `PHASE6_THEORY.md` | DONE |

## 7. Your specific items

| Item | Requirement | State |
|---|---|---|
| A | E5 120 / 6,000 | Confirmed |
| A | Raw and normalized β kept separate | Separate in every table and in the errata |
| A | E5 false-positive advantage not reproduced | Retained |
| A | `UNDEFINED_ZERO_COMPARATOR` | Retained, 320 of 320 |
| A | Five versus six | Erratum 1 |
| A | Student-t kept; post-hoc separately labelled | Erratum 1 |
| A | Pooled observations aren't Monte Carlo trials | Erratum 3 |
| B | E6 27 / 2,700 | Confirmed |
| B | Raw β partial agreement; static mismatch; 75.1% | Retained |
| B | Complete, censored and pre-flagged kept distinct | Across 27 cells: 2,310 complete runs, 390 partial, 0 none eligible; 1,996 censored attacker-runs, 0 pre-flagged. All censoring is in static random- and low-ID cells |
| B | Degeneracy and identity sensitivity | Retained |
| C | Capture label; rule not proven; four timing quantities; no O(N) inference; A29 not generalized | Errata 5, 6 and 7 |
| D | All differences from the journal retained | Report Sec. 6 and 7 are unchanged |
| D | Synthetic truth; simulation only; Solidity and gas deferred | Errata 8 and 4 |
| D | Single-device risk disclosed | `RAW_ARCHIVE_STATUS.md` |

**The authors' protocol against our frozen assumptions:**

| Specified by the journal | Our frozen assumption, not stated by the authors |
|---|---|
| Eqs. 1, 2, 9, 10, 11, 13 and Algorithm 1 | θ = 3μ_d (A-04), provisional |
| Greedy minimum degree, ties by node index | Lowest index wins ties (A-05) |
| N values, about 15% attackers | Integer counts 2, 3, 8, 15 (A-19) |
| \|A\| values, N = 20 and switch at round 100 in E6 | Highest-ID attackers (A-28); exact y + δ attack (A-10) |
| β\* normalization and a raw β value, without saying which was used | Both run as co-equal readings (A-01) |
| γ, ambiguous between SD and variance | Both run, with textual anchors (A-03) |
| FPR at 5×, with no window or attacker state | Rounds 100–139, active attackers, others reported (A-12, A-13, A-14, A-31) |
| Eq. 13 penalty, with no λ or removal rule | λ = 1/K, stake 1, repeated slashing, no removal (A-15) |
| Historical price data | Synthetic surrogate (A-11) |

## 8. Preservation

| Item | State |
|---|---|
| 8,700 raw records | Read-only, 0 writable files, unchanged |
| Official A1 tables, manifests, logs, figures, derived evidence | Unchanged. Only `review_response/` is new |
| Execution commit | `e5e63b24ae3e83a84b75b7bc7e5522835c3ac1ae`, preserved |
| Archive | SHA-256 `0c7e458325c225958c4f6d5fc4237172747947e92d4a4b1418a738546d54fdbe`, read-only |
| Off-device backup | **None verified for Phase 5** |
