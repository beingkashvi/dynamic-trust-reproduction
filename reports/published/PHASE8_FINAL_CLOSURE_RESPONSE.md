# Phase 8 final closure response

**Paper:** Ababneh et al., *Dynamic Trust Decay: Adaptive Profiling Mechanism for Blockchain Oracles*, *Cluster Computing* 29:725 (2026), PDF SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.
**Branch:** `published-reproduction`. **Date:** 2026-11-07.
**Status:** closure evidence for final independent review. This document doesn't grant approval. Only the independent reviewer can issue a PASS.

## 1. Decision being addressed

The documents are `PHASE8_INDEPENDENT_REVIEW_PRELIMINARY.md` and `PHASE8_INDEPENDENT_REVIEW_LOG_ADDENDUM.md`, both committed unchanged at the repository root.

Their decision is **CONDITIONAL PASS: final release pending provenance verification.** The reviewer found no numerical or reporting defect needing a change to the scientific results. The one blocker, R8-1, is that the Phase 8 deliverables had not been verified at a clean, final Git commit.

This response closes that gap. It doesn't redo Phase 8.

## 2. Commits

| Role | Full SHA |
|---|---|
| Phase 8 gate (pre-work, unchanged) | `57215dd38350d6ad420d12c875327c2ffe0887c2` |
| **Phase 8 package** | **`6379196b085af170ec39b5b45fa629586df232b0`** |
| Closure evidence (this document, its index and logs) | Recorded in the hand-over and in `git log`. A commit can't name its own SHA. |

The package commit adds 33 files and modifies one, `DECISIONS.md` (J8-2 and J8-3 appended). It deletes nothing.

`phase8_evidence/closure/PHASE8_PACKAGE_COMMIT_MANIFEST.csv` lists every one of the 1,686 tracked files at the package commit. Each SHA-256 is computed from the committed blob (`git show <commit>:<path>`), not from the working copy. Each row also says whether the file was added, modified or unchanged in that commit.

## 3. Response to each finding

| Finding | Response | Evidence |
|---|---|---|
| **R8-1:** final Phase 8 provenance missing (blocker) | The package was committed at `6379196…`. At that SHA, with the tree clean, I ran the full test suite, the 20-check final-stage gate, the simulation-check refusal and the approval-state check. Each log records the HEAD SHA, branch and UTC time. | `post_commit_6379196/01`–`05`, `10` |
| **R8-1, gate point in time** | The earlier READY result at `57215dd` is kept unchanged as pre-work evidence. The final-stage gate was rerun at the package commit and gave READY 20/20. It is rerun again at the closure-evidence commit, and that log is supplied outside the repository (Sec. 7). | `03_final_gate_post_commit.txt` |
| **R8-2:** raw-record and clean-room evidence not independently checked (evidence limit) | The limit stands. The 86,550-check recalculation, 4,530 shared-seed agreements, 1,171 seed replays and the archive extraction are project-generated. The reviewer did not run them. What is added: a second project run of the recalculation, from a `git archive` of the committed package, reproduced every output byte for byte. A standard-library-only script also checked all 32 official tables and 7 manifests against their manifests and against the copies inside the three raw archives. Sample raw records already in git: `phase3_evidence/review_response/mechanism_packet/` holds five original compressed E2 raw records, each with its replayed rounds 96–139. The full raw records are in the three archives at the paths in `FINAL_STAGE_GATE.json`; they are not in git and not in the ZIP. | `06`, `08` |
| **R8-2, original failed run** | The first full recalculation run gave **86,658 passed, 1,146 failed**. Its log file was overwritten in the scratch folder by the corrected run, so the full original log no longer exists. The console output captured at the time survives in the session transcript. It is now preserved verbatim, with its provenance and this limit stated. It shows 114 cells × 10 checks (dormant-attacker cells keyed on designated rather than truly malicious attackers) plus 2 paired-TtD comparisons × 3 checks (the identical-eligible-set rule missing). Both definitions were corrected to match `PHASE2_PROTOCOL.md`, giving **86,550 passed, 0 failed**. | `phase8_evidence/logs/independent_aggregation_initial_failed_run_extract.txt`; `FINAL_REPRODUCIBILITY_AUDIT.md` |
| **R8-3:** packet incomplete | Everything the reviewer listed is committed at `6379196…` and is in the hand-over ZIP: the executive summary, the Phase 7 exclusion, the Phase 6 closure, four figures, `recomputed_cells.csv`, `FINAL_STAGE_GATE.json` and all logs. The ZIP also contains a git bundle of the branch, so the commits can be inspected directly. | `PHASE8_CLOSURE_EVIDENCE_INDEX.md` |
| **R8-4:** limitations to retain (nonblocking) | All retained unchanged (Sec. 10). | `FINAL_ASSUMPTION_AND_LIMITATION_REGISTER.md` |
| **Addendum:** gate log ran at `57215dd` | Correct, and still true of that log. The post-commit gate log names `6379196…`. | `03` |
| **Addendum:** 580-test log has no commit identity | Correct, and still true of that log. The post-commit test log names `6379196…`: **580 passed, 0 failed**. | `02_pytest_post_commit.txt` |
| **Addendum:** clean-room table regeneration uses the frozen summarizer | Agreed. It is preservation evidence, not an independent summarizer. The 1,171 seed replays are one seed per cell, not 88,390 fresh runs. Neither was described otherwise. | `FINAL_REPRODUCIBILITY_AUDIT.md` |

## 4. No scientific change to obtain approval

- **Deliverables unchanged.** No result, verdict, comparison row, claim row, figure or report text was changed after the review. The deliverable files at `6379196…` have exactly the SHA-256 values in `FINAL_EVIDENCE_INDEX.md`, which the reviewer checked. The one exception is `DECISIONS.md`, which gained the J8-3 entry describing this commit.
- **Frozen material unchanged.** No file under `dtd/` or `experiments/` changed. The registry, raw records, parameters, official tables and Phase 1–6 results are also unchanged.
- **Stated conclusion:** *The published paper is not reproduced as a whole under the frozen simulation assumptions. The stated method was implemented with documented assumptions, but most headline numerical results were not reproduced, Theorems 1–4 fail as stated, and on-chain claims were excluded from scope. These results do not establish that the authors' private experimental configuration was incorrect.*

## 5. Post-commit verification at `6379196b085af170ec39b5b45fa629586df232b0`

All logs are in `phase8_evidence/closure/post_commit_6379196/`. They were produced by `phase8_evidence/closure/scripts/post_commit_verify.sh`.

| # | Check | Result | Log |
|---|---|---|---|
| 1 | `git status --short` | Empty, with 0 porcelain lines, before and after verification | `01`, `10` |
| 2 | Full pytest | **580 passed, 0 failed** (99.96 s) | `02` |
| 3 | `python -m final_published.release_gate --stage phase8` | **READY, 20/20 PASS**, exit 0, clean tree at `6379196…` | `03` |
| 4 | Simulation check `experiments.published.release_check --stage phase8` | **NOT READY**, exit 1. The 3 intended failures are: stage unknown, approvals invalid for the runner, not approved. The frozen runner still refuses Phase 8, and the gate confirms 7 of 7 simulation types refused. | `04`, `03` |
| 5 | `APPROVALS.json` | `approved_stages` is exactly `["phase8"]`. The word `phase7` appears once in the file, only in the history text that records it as never approved. | `05`, `09` |
| 6 | Frozen hashes | All match the frozen values: raw source `563027…9839`, analysis `ba3f93…8254`, registry JSON `0dfd6a…1d0c`, registry YAML `2b7ebe…bc`, PDF `7d9b05…7de`. The diff of frozen paths from `57215dd` to HEAD is empty. The only previously existing file changed is `DECISIONS.md`. | `03`, `06` |
| 7 | Raw archives | All three match their recorded hashes: Phase 3 `812064…4fb07`, Phase 4 `2bb8ba…ed508`, Phase 5 `0c7e45…dfbe` | `03`, `06` |
| 8 | Official tables | **32 of 32** CSVs equal their manifest hashes and the copies inside the raw archives. All 7 manifests equal their archived copies and carry the frozen hashes and OFFICIAL status. All 3 run folders are read-only. In total, 128 standard-library checks passed and 0 failed. | `06` |
| 9 | Final CSVs | `FINAL_COMPARISON_TABLES.csv` has 110 rows. The claim matrix has 65 rows, and its 34 theorem rows match the closed `THEOREM_VERDICT_MATRIX.csv` one for one. The only change is the declared rename of COUNTEREXAMPLE FOUND to THEOREM COUNTEREXAMPLE. | `07` |
| 10 | Isolated regeneration | A `git archive` of HEAD went into a scratch folder, with the three raw-record folders linked read-only. The committed outputs were removed from that copy before regeneration. Aggregation, comparison and figures were then regenerated there. All **9 outputs are byte-identical** to the committed files: 2 final CSVs, 3 derived files and 4 PNGs. The working tree stayed clean. | `08` |
| 11 | Counts | 1,171 cells, 88,390 raw records, 32 table hash checks, 86 cell pairs, 4,530 equal shared seeds (0 different), and 86,550 checks passed with 0 failed | `08` |
| 12 | Phase 7 | The marker "**Phase 7 is OUT OF SCOPE**" is present at HEAD. There are no tracked or untracked `.sol` files and no Hardhat, Foundry or Truffle files. | `09` |

**Run incidents, preserved:**

- **Before committing:** the final gate failed only on the clean-tree check, because the package wasn't yet committed (`precommit_gate_at_57215dd_dirty.txt`).
- **First verification attempt:** I stopped it during pytest because of a separator-formatting bug in my own script. zsh `print` reads a `----` argument as an option. Nothing had failed. Its two partial logs are kept in `post_commit_6379196/stopped_first_attempt/`. The script was fixed and the full set was rerun at the same commit.

## 6. Clean-room evidence (existing, unchanged)

The Phase 8 clean-room logs are unchanged: `phase8_evidence/logs/cleanroom_archive_and_verify.txt` and `cleanroom_table_regeneration.txt`. They ran against the committed gate code `57215dd` and the archived records, in an isolated folder. They show:

- all three archives match their recorded hashes;
- 89,940 extracted files are identical to the working copies;
- the frozen verifier passed for all seven experiment groups;
- all 32 official tables regenerated byte-identically through the frozen summarizer;
- 88,390 archived records were validated;
- 1,171 seeds were replayed through the frozen engine, one per cell.

**Limits:**

- **Dependencies:** this was not a fresh-dependency rebuild. The machine was offline, and the project's existing `.venv` was used.
- **Simulation:** it was not a rerun of all 88,390 seeds.
- **No new clean-room run:** I didn't rerun the clean room for this closure. The isolated regeneration in Sec. 5 is the new post-commit determinism evidence.

## 7. Point-in-time documents

The following statements were accurate when written and are left unchanged:

- **`FINAL_EVIDENCE_INDEX.md`:** "The Phase 8 package is uncommitted, on top of gate commit `57215dd`."
- **`FINAL_REPRODUCTION_REPORT.md` and `FINAL_EXECUTIVE_SUMMARY.md`:** "awaiting final independent review".
- **`phase8_evidence/logs/final_gate_phase8.txt` and `pytest_final_phase8.txt`:** describe the gate commit and the uncommitted package.

They became committed, unedited, at `6379196…`. This response and `PHASE8_CLOSURE_EVIDENCE_INDEX.md` supersede only their commit status.

Committing this response changes HEAD again. So the final-stage gate is rerun once more at the closure-evidence commit, together with a clean-tree check and a check that only closure-evidence paths changed. That last log can't be inside the commit it describes, so it is supplied in the hand-over ZIP.

## 8. Approval state

- `phase8` is the only approved stage.
- No stage was added or removed for this closure.
- E1–E6 and A29 stay refused by the frozen runner.
- `phase7` is never approved.

## 9. No new work started

I didn't start any new experiment, simulation, parameter change, theorem revision or Solidity work. I didn't start Phase 7 or any other phase, and I authorized nothing.

The only new code is three verification scripts in `phase8_evidence/closure/scripts/`. They read files and write logs only.

## 10. Remaining scientific limitations (unchanged)

1. **Synthetic ground truth.** The historical data are a synthetic surrogate, not the authors' unpublished data.
2. **Unsettled readings.** The paper doesn't settle two readings, and these drive most outcomes: β raw versus normalized, and γ scaling variance versus SD. Both were run, and neither is claimed as the authors'.
3. **Unpublished settings.** θ (frozen at 3μ_d), the FPR window, the slashing rule, attacker placement and tie handling are unpublished. Results are sensitive to them.
4. **Static baseline degeneracy.** Under the frozen θ, the consensus set is a singleton in 0.948 of rounds. Whether the authors' baseline does the same is unknown.
5. **Consensus capture.** Every honest node flagged in 1,148, 713 and 338 runs (E2, E4, E5). This is project-generated replay evidence, and Phase 8 confirmed only the run counts.
6. **Metric distinctions.** Ever-flagged and per-round FPR are different measures. Preregistered and post-hoc diagnostics are kept apart. Sampling is at run level, and pooled honest-node counts are not independent trials.
7. **Confidence intervals.** 18 primary-window ever-FPR t-intervals extend outside 0–100% (E2 3, E3 1, E4 9, E5 5). The Clopper–Pearson intervals are supplementary.
8. **Maximum independent set.** Greedy maximal sets are not exact maximum ones. The exact audit covers only N = 20 without volatility.
9. **Cost evidence.** Computation cost is shown by operation counts and single-machine timing, not by gas or Solidity.
10. **Fig. 3.** Its values can't be recomputed, because only 2 seeds per cell kept per-round traces.
11. **Unexplained gaps.** E1 static 8.04 vs 8.5; E6 static flat vs the paper's rise; E3 recovery SD 2.3–3.0 vs 0.8.
12. **Theorems.** Theorems 1–4 fail as unrestricted statements. This does not show the authors' numerical runs were wrong.
13. **Phase 7 out of scope.** Table 2, gas and the on-chain claims are not evaluated.
14. **Backups.** The Phase 4 and Phase 5 raw archives have no verified off-device backup, and Phase 3's iCloud copy is unverified. This remains a material reproducibility risk, by the user's decision of no backup for now.
15. **Who ran what.** All execution evidence is project-generated. Only the aggregate and log checks were run by the reviewer.
