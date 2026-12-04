# Response to independent reviews R3 and R3-M

**Reviews answered:** `PHASE3_INDEPENDENT_REVIEW.md` (R3) and `PHASE3_MECHANISM_INDEPENDENT_ADDENDUM.md` (R3-M).

## 1. Outcome

- **All findings are accepted.** There is no disagreement with any finding, and nothing was disregarded.
- **Neither review reports a mandatory unresolved scientific or integrity issue.** R3 passes the numerical milestone and calls the remaining items nonblocking. R3-M accepts the mechanism evidence with limits. Phase 4 may proceed through its own release gate.
- **The review figures match the project's data.** 22 checks, 0 failures (`phase3_evidence/review_response/review_crosscheck.txt`). This is the project checking its own copies, not independent verification.
- **Checking against the reviews found errors in my own report.** R3-M's caution about event order was right: the report's "same round" claim fails in 61 of 1,148 runs. Ten corrections are in `PHASE3_RESULTS_ERRATA.md`. No official number changes.
- **The independent backup is partly met.** The user decided not to make further backups for now. A Phase 3 copy made before that decision has since reached iCloud, by macOS's report. The Phase 4 archive has no independent copy (Sec. 5).

**Classes used below:**

- **Done:** action completed in this response or its commits.
- **Carried:** a limit or prohibition that remains in force, with no action possible or needed now.
- **Optional:** follow-up that nothing depends on.
- **Open:** still unmet, including items the user deferred.

No finding required a change to code, parameters, records or official tables.

## 2. Numerical reproduction

| Ref | Finding | Accept | Cross-check against implementation and results | Action | Class |
|---|---|---|---|---|---|
| R3 decision, Sec. 6 | Phase 3 numerics, comparisons, table reproducibility and A29 summary approved; no numerical error shown | Yes | All values below reconcile | None | Done |
| R3 decision, Sec. 6, do-not-claim (a) | Table 4 not reproduced; this is a valid negative finding, not an automatic implementation failure; no retuning | Yes | `PHASE3_RESULTS.md` Sec. 1 and 6 say so. Registry and source hashes are unchanged at closure | Keep visible; no tuning | Carried |
| R3 do-not-claim (b); R3-M scope | Paper not disproved; the authors' setup is unknown | Yes | Report Sec. 1 and 7 say this; θ, FPR window and attacker state are unstated in the PDF | Keep the wording in all later reports | Carried |
| R3 Sec. 1 | Reviewer had summaries only: no raw records, repository or certificates; manifest flags are attestations | Yes | Reviewer's scope accurately describes what was sent | Never describe the project's replay as independent | Carried |
| R3 Sec. 1 | `pytest_final.txt` (462 passed) was not rerun by the reviewer | Yes | Log is `phase3_evidence/logs/pytest_final.txt` | Report it as project-run | Carried |
| R3 Sec. 2 | 13 CSVs match manifests; 524 cells and 52,190 trials present | Yes | `review_crosscheck.txt`: 13 tables; 31/3,100, 490/49,000, 3/90 | None | Done |
| R3 Sec. 2 | Graph tables match cells; pooled FPR and CIs recompute | Yes | Generated from the same rows in `summarize.degeneracy_rows`; reviewer's recomputation is the stronger check | None | Done |
| R3 Sec. 2 | 72 and 1,200 paired-FPR rows agree | Yes | Row counts confirmed | None | Done |
| R3 Sec. 2 | Scoring-window rows 31+93, 490+2,090, 3+9; secondaries are not extra trials | Yes | Counts confirmed; each row has `same_report_streams_as_primary_window` and role | None | Done |
| R3 Sec. 2 | Paired TtD statuses 28/4/4 and 272/48/40; undefined cases get no reductions | Yes | Counts confirmed. **Report note:** Sec. 4.5 of the report quotes the primary-rule half (136/24/20); the review counts both eligibility rules. The two agree | None | Done |
| R3 Sec. 2 | Manifests attest replay of all 52,190 | Yes | Manifests record `seeds_replayed` 3,100, 49,000, 90 | Attested by the project only | Carried |
| R3 Sec. 2, Sec. 5; R3-M action 1 | Manifests show `git.dirty: true`; runs were from clean `211f483`; keep the disclosure | Yes | Every record has `git_dirty_at_run: false` (`logs/phase3_complete_check.txt`). Manifests and `logs/phase3_tree_at_summary.txt` are unchanged | Preserved, not rewritten | Done |
| R3 Sec. 2.1 | E1 values and reductions 87.56%, −49.7%; all 300 detections uncensored | Yes | `E1_cells.csv`, `E1_paired_ttd.csv` | None | Done |
| R3 Sec. 2.2 | E2 at 5× values; the 99% reduction is undefined, not 0% | Yes | 102, 1,258, 0 of 1,700. `improvement_status` is `UNDEFINED_ZERO_COMPARATOR` | None | Done |
| R3 Sec. 2.2 | Unit is the run; exact intervals [2.23, 12.60] and [64.27, 82.26]; sign test 0.03125; caution on multiplicity | Yes | All three recomputed and equal. My report's "significantly worse" lacked this caution | Erratum 6 | Done |
| R3 Sec. 5 | t-CIs are poor at extremes; exact or bootstrap intervals are allowed as labelled post-hoc | Yes | Frozen estimator kept; exact intervals in erratum 6. No bootstrap computed | Bootstrap not needed now | Optional |
| R3 Sec. 5 | Synthetic truth and unreported choices remain assumptions | Yes | A-11 and the register | Keep the labels | Carried |

## 3. Consensus capture

The reviewers could not establish event order across all 1,148 runs from aggregate tables. Each of those seeds can be replayed, so I audited them all with frozen code, requiring each replay to equal its stored record exactly (`scripts/phase3_capture_audit.py`).

**This audit is post-hoc and project-generated. It is not independent verification and does not address the authors' implementation.**

| Audit result, 19,000 AEWMA E2 active-attacker runs | Count |
|---|---|
| Runs with an honest flag in the primary window | 1,148 |
| Of those: every honest-flag round has an attackers-only consensus set | 1,148 |
| Of those: consensus error at first flag within 0.5 of +3 | 1,148 |
| Of those: honest-flag round with a mixed set, or with no attacker | 0 |
| Of those: **all** honest nodes flagged in the first flag round | 1,087 |
| Of those: some attackers-only round flags no honest node | 40 |
| Runs with an attacker present and no honest flag | 3,099 |
| Of those: runs with an attackers-only round | 0 |
| Of those: mixed-set rounds with an honest flag | 0 |

So, in this configuration, an honest flag was only ever seen with an attackers-only set, but neither attacker presence nor an attackers-only round guarantees a flag.

| Ref | Finding | Accept | Cross-check | Action | Class |
|---|---|---|---|---|---|
| R3 Sec. 4 | All-or-none pattern across 310 cells implies 1,148 trials; official tables alone do not show same-round flagging or attacker membership at the flag | Yes | 1,148 confirmed. Ever-flagged is all-or-none, but same-round is **false in 61 runs** | Erratum 1 | Done |
| R3 Sec. 4 | Causal claim is author-supported, not independently verified, until records are inspected | Yes | R3-M later corroborated sampled trajectories and the aggregate association only | Report it that way (erratum 5) | Carried |
| R3 Sec. 4; R3-M action 3 | Compact mechanism packet requested | Yes | Provided: seed 9 raw β, seed 0 normalized β, an unflagged control for each, and a present-not-flagged control. Each has the original raw record, `cell.json`, and rounds 96–139 with report arrays, set members, greedy order, consensus, flags, trust and stake | `review_response/mechanism_packet/` | Done |
| R3-M obs. 1 | 490 cells, each partitions 100 trials | Yes | Same table | None | Done |
| R3-M obs. 2 | 1,148 all-flagged, 0 partial; matches official counts; event order not certifiable from aggregates | Yes | 0 cells disagree in `review_crosscheck.txt`. Event order now audited by the project | Audit above | Done |
| R3-M obs. 3 | Primary SD × 5: 6, 74, 0; 80 present; **presence not sufficient**, six normalized runs have it with no flag | Yes | Confirmed: 74, 80, 6. Across all cells the same is true of 3,099 runs, all mixed sets. My report's "capture and no-flag can coexist" was wrong | Erratum 3 | Done |
| R3-M obs. 4 | Same-round capture in seed 9 at round 139 and seed 0 at round 138; next-round reversion; ever-flagged and stake must not be confused with persistent capture | Yes | Packet confirms. Seed 9's capture is at the last round, so its after-effects are unobserved | Keep the distinction | Carried |
| R3-M obs. 5 | Controls: one attacker in set without flags; static singleton without flags | Yes | `mechanism/E2_replayed_round_traces.csv` | None | Done |
| R3-M obs. 6 | E1 margins 1.1955, 0.1638, 8.7939 | Yes | Recomputed | None | Done |
| R3-M scope | Strongest defensible claim is sampled trajectories plus aggregate association | Yes | For **independent** corroboration, yes. The project's audit is broader but has the same generating code | Claims stay separated | Carried |
| R3-M scope; R3 do-not-claim (d) | Do not extend to the paper's implementation or claim independent proof of all 1,148 | Yes | Report Sec. 1 and 7 keep this; erratum 5 tightens Sec. 4.5 | Keep | Carried |

## 4. Static degeneracy and A29

| Ref | Finding | Accept | Cross-check | Action | Class |
|---|---|---|---|---|---|
| R3 Sec. 2.3 | Static consensus is node 0 for about 94.8% of rounds; its 0% FPR does not show robust multi-oracle consensus | Yes | `frac_rounds_singleton_mis` 0.948; all primary runs degenerate | Preserved in report Sec. 5 | Carried |
| R3 Sec. 2.3 | Identity is decisive: 100% FPR and 0% detection when node 0 is malicious; 19% at random IDs | Yes | Tables in Sec. 5.2 | Preserved | Carried |
| User instruction | Do not describe the threshold policy as the authors' intended one | Yes | A-04 is **provisional** and the PDF names no θ. Erratum 7 corrects a related slip on attacker IDs | Keep | Carried |
| R3 Sec. 2.3 | Self-excluded 5.88235% lies in the paper's static CI; do not hide it; not a paper-primary success | Yes | Disclosed in report Sec. 4.8 and 6.3, where only node 0 is flagged through a fallback rule | Preserved | Carried |
| R3 Sec. 2.3 | Longer exposure gives near-100% static FPR | Yes | 94.12% on [0, 139] at 5× SD | Preserved | Carried |
| R3 Sec. 2.3 | Normalized β lowers α sharply; this is sensitivity to an ambiguity, not proof of either reading | Yes | α_100 0.386 vs 0.0358 | Preserved | Carried |
| R3 Sec. 3 | A29 counts 4,200/0/23, 4,200/0/0, 4,197/3/45 | Yes | Recomputed | None | Done |
| R3 Sec. 3, do-not-claim (c) | Cardinality-optimal on recorded states only; equal size is not equal membership; the static mismatches block generalizing | Yes | Report's wording tightened | Erratum 8 | Done |
| R3 Sec. 3 | Exact-solver certificates were not attached or inspected | Yes | Records hold counts, not certificates. Certification comes from the project's solver within a 2,000,000-call budget, all rounds certified | Treat certification as project-reported | Carried |
| Report limit | A29 does not cover high-volatility capture rounds | – | Project's own limit. An exact-MIS audit there would need a new preregistered decision | Not run | Optional |

## 5. Preservation, backup and release conditions

| Ref | Requirement | Accept | State | Class |
|---|---|---|---|---|
| R3 Sec. 5; R3-M action 2 | Keep raw archive read-only | Yes | Archive and `results/published/journal_R2` set read-only. Hash `812064c9…fb07` rechecked. Raw snapshot had 0 differences | Done |
| R3 Sec. 5; R3-M action 2 | **Second independent checksummed copy** | Yes | **Phase 3: copy in iCloud.** `iCloud Drive/dtd_reproduction_backups/phase3_journal_R2_20261105/`. All 14 checksums pass on the local copy, and macOS reports the checked files as uploaded after an earlier upload error cleared. It has not been downloaded from another device to confirm it. **Further backups deferred by the user on 2026-11-05** | **Partly met** |
| R3 Sec. 5 | Commit or snapshot report, logs, plots, manifests under a referenced commit | Yes | In the Phase 3 closing commit. Its SHA is recorded in `DECISIONS.md` J3-7 and the approval history, because a commit cannot contain its own hash | Done |
| R3 Sec. 5 | `RELEASE_RECORD.md` is point-in-time; do not rewrite it | Yes | Byte-identical, SHA-256 `2cdb1486…d39e` | Done |
| R3 Sec. 6; R3-M action 4 | Authorize only `phase4`; keep Phase 3 approval in Git history; correct tests without weakening | Yes | Done in the separate approval commit, which replaces the list. `211f483` is unchanged | Done |
| R3 Sec. 6; R3-M action 5 | Clean tree and READY before any run | Yes | Done before Phase 4; see `PHASE4_RESULTS.md` | Done |
| R3-M actions 6, 7 | Run all E3 and E4 cells, then stop | Yes | See `PHASE4_RESULTS.md`. Phase 5 is not approved | Done |
| R3 Sec. 6; R3-M action 3 | Provide the packet before claiming independent verification, ideally before Phase 8 | Yes | Packet is ready. **No such claim is made**, and it stays unverified until a reviewer inspects it | Open for reviewer |

**Backup status for the reviewers.** R3 classes this as nonblocking. The Phase 3 iCloud copy was made before the user deferred further backups, and it uploaded by itself when the connection recovered. The user can remove it. The Phase 4 raw archive is on this machine's disk only.
