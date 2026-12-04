# Phase 1 Independent Review — Published Dynamic Trust Decay Reproduction

**Decision:** **CONDITIONAL PASS for Phase 1; authorization to begin Phase 2 protocol engineering.**  
**Not authorized:** full E1–E6 result-generating runs or any claim of reproduction of the journal's headline numbers until Phase 2 receives a separate review and approval.  
**Reference:** *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, *Cluster Computing* 29:725 (2026), DOI `10.1007/s10586-026-06529-4`, PDF SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.  
**Review scope:** the supplied `PHASE1_ENGINE.md`, full `phase1_code_diff.patch`, assumption register and YAML, experiment preregistration, freeze log, manifest, six golden traces, full pytest log, graph diagnostic CSVs and image. The repository's base source code, Git history, and full scripts behind some generated reports were **not** supplied. Those reported facts cannot be independently rerun or fully verified from this packet.

## 1. Bottom line

The implementation has an appropriately isolated journal-specific engine and configuration system, correctly uses the published Table 3 parameters, and appears to implement the journal's numerical rules. There is good corroborating evidence: a plain-Python reference independent of `dtd` library imports, six hand-derived golden traces, a reported 272-test passing suite, and tests for the exact boundary of the slashing decision. The phase also preserves preprint artifacts and freezes decisions before results are run.

**No core numerical bug was demonstrated by this review.** There are, however, **three important protocol safeguards** that Phase 2 must implement before full experiments: (i) report and interrogate the collapse of the static conflict graph, (ii) decouple volatility-event timing from FPR scoring windows, and (iii) validate runtime input and experiment definitions so no malformed run silently generates data. These are not reasons to rewrite the AEWMA equation, recalibrate the published K values, or change the frozen primary theta after seeing the graph.

## 2. Evidence directly checked

| Item | Result | Scope of verification |
|---|---|---|
| Frozen register and preregistration checksums | All four hashes match `FREEZE_LOG.md` exactly: assumption register, `assumptions.yaml`, `PRE_REGISTERED_EXPERIMENTS.yaml`, and paper manifest. | Independently computed SHA-256 on uploaded files. |
| Phase 1 patch checksum | `5c552a60ed0528240536469cc3cd314cee808853f129d939cd579f9c33c21e41`. | Independently computed, agrees with report prefix. |
| Published constants | `N=20`, attackers 3, `alpha_base=0.8`, `beta_value=1`, `tau=0.4`, `sigma_noise=0.052`, `delta=3`, `K_aewma=1.19`, `K_static=31.5`, attack round 100, 140 rounds. | Verified in uploaded `dtd/journal_config.py` patch against the paper's Table 3. |
| Journal primary algorithms | Eq. 2 cumulative static, Eq. 9 AEWMA, population-SD Eq. 10, Eq. 11/12 beta interpretations, greedy minimum-degree MIS, literal Eq. 1 averaging, strict `S < tau`, per-method K. | Inspected patch and tests. Legacy `dtd/core.py` not re-executed. |
| Reference independence | `tests/published/journal_reference.py` computes SD, EWMA/static weights, greedy graph selection, trust, penalties and median using its own Python loops and no `dtd` imports. | Verified by inspecting the complete reference source in patch. It nonetheless shares the same *chosen specification* and thus cannot resolve ambiguities by itself. |
| Golden traces | Six valid-looking two-round traces. Independently recomputed the B/raw first-round SD `0.502493781...`, alpha `0.532448127...`, and two flagged nodes' trust `0.363617989...` / `0.326886890...`; all match the provided JSON and report. | Numerical spot-check; not full independent proof of every golden value. |
| Full tests | Log reports `272 passed in 68.04s`: 148 legacy + 124 journal, exit 0. | The uploaded log is internally consistent; this review did **not** execute the full test suite because the repository's complete baseline code was not attached. |
| Mutation test | The first 8/9 result revealed a missing engine-level threshold test, and a new test reportedly raised it to 9/9. | Patch includes the new test. Mutation test execution logs not attached separately. |
| Legacy preservation | The report says legacy artifacts are commit-snapshotted and 783 files hash-checked. | Reasonable practice; Git repository, snapshot and 783-file manifest were not attached, so historical immutability is only reported, not independently established. |
| Graph collapse | Uploaded 25-row summary independently shows static/shared theta reaches density >= 0.99 in rounds 6,8,6,7,6; K-scaled in rounds 91,92,94,98,94; at round 99 both have MIS size 1 in all five seeds. AEWMA remains at 18–20 nodes (raw) or 20 (normalized) at round 99. | Independently parsed supplied CSV and inspected plot. |

## 3. HIGH priority — conflict-graph degeneracy (A-04, A-28)

**Observed:** Primary fixed shared threshold is `theta = 3 * mu_d ~= 0.1743` at `N=20`. Cumulative static weights grow every round under positive disagreement. All 190 static graph edges eventually pass this fixed finite threshold: by round 6–8, the graph is complete, and greedy MIS always selects **node 0 alone**. The K-scaled diagnostic threshold postpones the same collapse to rounds 91–98. This occurs *before any malicious report*. It is not a discovered AEWMA-engine error; it is the expected behavior of a cumulative weight model combined with a fixed threshold.

**Why it matters:** With a one-node MIS, consensus is just the selected oracle's report. With literal Eq. 1, selected node 0 compares to itself, so its average weight is zero and its trust is exactly 1. If node 0 later becomes malicious, the selected trusted oracle and honest-node trust losses may invert. Thus low-index attacker identities are a **first-class robustness dimension**, not a decorative sensitivity. Conversely, the reported zero *pre-attack flags* does **not** establish that the baseline graph is healthy; network consensus has already degenerated.

**Required in Phase 2 / Phase 3:**

1. Keep the pre-frozen shared-theta model as the primary assumption. **Do not select** a larger theta, scaled theta, a different MIS algorithm, or a different K merely to make the paper's figures look better.
2. Every static headline TtD/FPR table must show or link the fraction of rounds with graph density 1, fraction with `|C_t|=1`, selected singleton identity, attacker-in-MIS frequency, and pre-attack flags. Show per-method versions as well.
3. Run the preregistered identity stress cases (highest, random, lowest); preserve the original node labels and tie-breaking. Report whether `node 0` is among attackers and how selection affects TtD/FPR. Pair seed-controlled reports where feasible and don't choose results by closeness to the published table.
4. Show the preregistered shared-theta 2x/5x/10x, K-scaled and horizon-scaled **DIAGNOSTICS** separately, explicitly noting they are not journal-defined alternatives and cannot substitute for the main result.
5. Add a dedicated proof/diagnostic note: for nonnegative cumulative disagreement of positive mean, any *constant* theta is eventually crossed almost surely in this Gaussian setup, producing a complete conflict graph. State that this is a property of the chosen Eq. 2 + threshold combination, not a general indictment of the paper's unstated theta policy.
6. Include a row in every journal result summary marked `baseline_graph_degenerate` or equivalent when relevant; do not infer the paper's exact baseline protocol from our assumptions.

The current uploaded graph is an excellent diagnostic and should be retained unchanged as provenance.

## 4. HIGH priority — E2 experimental design and metric confounding

The preregistered E2 factors use `event_window` equal to `fpr_window` for windows 100–139, 75–85 and 0–139. That is a legitimate set of *different volatility exposure scenarios*, but changing both at the same time **does not isolate the effect of an FPR measurement window**.

**Before any E2 result is generated**, Phase 2 should specify two independently named constructs:

- `volatility_schedule`: exact start/end, gamma definition, and which report streams are affected.
- `fpr_scoring_window`: start/end, denominator, node-unique vs node-round definition, and whether pre-existing flags are counted.

Preserve the original preregistered equal-window cells intact. **Add** a targeted, separately labeled scoring-window sensitivity where the generated report stream/volatility exposure is held fixed and only the score window varies. This can be a small mandatory subset predeclared in a frozen protocol revision, to avoid an enormous cross-product. Likewise, compare active/dormant/none attacker states with explicit counts of designated, truly malicious, and honestly behaving nodes. Avoid calling the 17-honest denominator proof of active attacks: it is an inference from printed FPR granularity, not the paper's complete design.

Full runs must distinguish `ever_flagged`, `end_flagged`, `node_round_FPR`, `preexisting_flags`, `fresh_flags`, `conditional_FPR`, and cumulative stake loss. For TtD, record all initially designated attackers, how many were already flagged, eligibility, detection coverage, fresh detection times, and censored cases; never code preflagged attackers as first-round detections.

**Analytical check to preregister (not a result):** with `K_static=31.5` and `tau=0.4`, static slashing needs average disagreement `> K*ln(1/tau) ~= 28.86`. The frozen register already gives the rough expected honest cumulative disagreement `~17.6` by round 139 under SD x5 for the 100–139 event. That provides a plausible explanation for zero FPR under this particular configuration, but does **not** independently establish a numerical FPR value. Keep the prediction separated from observed results.

## 5. MEDIUM priority — runtime and input validation before Phase 2

The uploaded patch provides good parameter validation but the following guards should be added and tested **before accepting external/manual schedules or running a batch**:

1. `run_journal` checks width `N`, but **does not check `T == params['T']`**, that input has exactly two dimensions, or that all reports are finite. Reject truncated, malformed and NaN/Inf matrices with informative errors. Explicit short traces should have matching `params['T']`; don't silently modify time horizons.
2. `volatility_factors` silently ignores schedule indices outside `[0,T)` and accepts a reversed interval (`end < start`) as an all-calm schedule. Reject invalid schedules, nonnumeric gamma, `gamma <= 0`, out-of-range indices, and `start > end`; test exact inclusion of both endpoints.
3. `run_journal(options)` currently accesses `options['keep_weights']` and `options['audit_exact']` directly; merge partial user options with defaults or reject unknown/missing keys explicitly. Avoid hidden `KeyError`s.
4. Record actual `git_commit` or content hash of journal source, config hash, PDF hash, seed, calibrated values, and exact schedule in each run. `CODE_VERSION='journal-1.0'` is a label, not a substitute for an immutable code revision. Commit Phase 1 work before the Phase 2 freeze, and retain the dirty diff if subsequent edits are made.
5. On the static comparator, alpha and beta may be *computed for logging* but are not used in its weight update. Label these fields `diagnostic_not_applied` (or explicitly annotate) so plots and tables never suggest that the static algorithm used adaptive alpha.

These are **robustness/protocol hardening tasks**, not demonstrated failures in the normal Phase 1 happy-path run.

## 6. A-29 / 4,200-round greedy optimality check

**Approve** the preregistered `30 seeds x 140 rounds`, `N=20`, **AEWMA raw-beta, greedy vs exact MIS** configuration **as one named audit scenario**. The paper does not uniquely determine the raw-vs-normalized beta choice, so this is *not* proof that the authors used identical settings. A separate normalized-beta audit is recommended if computationally affordable; at minimum ensure the single raw profile is labeled unambiguously.

- Assert equality of **size** only if the exact solver returns `certified=true`. If a call is truncated by an exact-solver budget, record `uncertified` and do not count the trial as an optimality match.
- Also report **membership differences** even where sizes match; those can change trust and consensus.
- Report raw number of certified rounds, optimal-size agreement, mismatch count, and runtime/exact-solver budget. Never infer optimality from the heuristic's own set validity.

## 7. Golden traces and independent reference verdict

**Accept as good evidence for Phase 1.** The reference uses separate math and iteration rather than calling the engine's operations, and the golden traces include simple yet discriminating examples: a flag-and-recovery with irreversible slashing, different beta modes, singleton/near-singleton graph selection, and repeated penalties. The B/raw numerical spot-check passes.

Limitations: the reference shares the paper interpretation with the engine, so agreement does not prove that an ambiguous formula or experimental protocol matches the authors' implementation. The six traces are very short and use hand-set `K` and theta, not published Table 3 values. Phase 2 should preserve these tests and add integration tests for the **published Table 3 constants**, fixed report streams, full event windows and summary metric aggregation. These are not a substitute for E1–E6.

## 8. Phase 2 acceptance criteria / stop point

Phase 2 may begin immediately **subject to the safeguards above**. Before starting Phase 3/full runs, request the following review packet:

- `PHASE2_PROTOCOL.md`: per-experiment generation schedules, seeds, attacker states, FPR windows/estimands, TtD censoring/pre-flag policy, recovery and stake-loss contracts, paired-comparison logic, confidence interval formulas, and exactly which units are averaged.
- A **new versioned/frozen** `PRE_REGISTERED_EXPERIMENTS.yaml` if adding the requested decoupled E2 scoring-window sensitivity (keep old F1 hash and versions in the archive), plus `DECISIONS.md` and a new freeze entry explaining what changed and why (before outcomes).
- The Phase 2 runner/parser source diff and configuration manifests, clean and resumed-run equivalence evidence, reject-invalid-schedule tests, and paired-report hash checks.
- Small **non-headline** synthetic hand examples that test FPR counts (distinct nodes vs node-rounds), TtD for preflagged/censored attackers, sustained recovery, per-method trust/stake, and group membership; no trial-data tuning.
- A realistic run budget with number of cells, trials, runtime per cell, resource limits, resume/partition plan, and reproducible commands. The current grid estimates ~110,000 runs: report a staged execution plan and do not silently omit factorial cells.
- Dedicated graph-degeneracy summary and low-ID attacker stress protocol, with results (if run later) reported beside all static headlines.

### Phase 1 review decision

**CONDITIONAL PASS.** No need to redo Phase 1 or rewrite the verified mathematical engine. Authorize Phase 2 *protocol implementation*, not full reproduction experiments. Implement the Phase 2 safeguards and stop for another independent review before running or interpreting journal E1–E6 results. Preserve all frozen primary assumptions and previous legacy artifacts; any new decisions must be preregistered and independently motivated.
