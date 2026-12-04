# Errata to PHASE4_RESULTS.md

`PHASE4_RESULTS.md` is kept byte-identical to the version under review (SHA-256 `12167095ca42397f` prefix; the full hash is in `RAW_ARCHIVE_STATUS.md`). Read it together with this page.

**No official number changes, and no experiment was rerun.** These are corrections and qualifications to the report's wording, following independent review R4.

| # | Where | Correction | Source |
|---|---|---|---|
| 1 | All FPR 95% CIs | **Bounded outcome.** The registered t-interval can extend outside 0–100%. It does so in 1 E3 cell and 9 E4 cells. For example, E4 raw β = 1.0 at 5× SD has [−2.02%, 6.02%]. **A negative bound is not a possible FPR.** The frozen intervals are retained for reproducibility. Separately labelled post-hoc exact run-level intervals are in `phase4_evidence/review_response/fpr_bounded_intervals_posthoc.csv`, such as 1 of 50 runs [0.05%, 10.65%]. They are supplementary and do not replace the registered estimator | R4 Sec. 5.1 |
| 2 | Every 0% FPR cell | **A zero is not proof of zero.** With 0 of 50 affected runs, the exact 95% upper limit on the chance of a run being affected is 7.11%; with 0 of 100 it is 3.62%. These apply at run level. Pooled denominators such as 850 or 2,000 are not independent oracle trials | R4 Sec. 5.2 |
| 3 | Sec. 5.1–5.5 | **Descriptive.** The β × γ grid has many correlated cells on shared seeds with no multiplicity adjustment, so its pattern is descriptive and exploratory, even though the grid was frozen beforehand. No cell-by-cell significance claim is made | R4 Sec. 5.3 |
| 4 | Sec. 1, finding 1; Sec. 3.3 | **Stake depends on assumption.** 96.74% and all other stake figures hold only under the frozen slashing assumption A-15, which is not a verified property of the authors' implementation. λ = 1 and slash-once are preregistered sensitivities | R4 Sec. 3, 5.4 |
| 5 | Sec. 1, finding 4; Sec. 5.5 | **Label.** The 713-run attackers-only audit is PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED. The official tables reconcile the count (2,975 / 17 + 9,146 / 17 = 713) but do not show which consensus set was present in each flag round. "EVIDENCED" there means evidenced by project replays | R4 Sec. 4, 5.7 |
| 6 | Sec. 3.2, 3.4, 6 D1 | **Project-derived.** Round-level trust curves, α and σ summaries, and the per-node distributions come from raw records through `phase4_evidence/derived/`. Official cells verify the aggregate recovery statistics, not every plotted round | R4 Sec. 3, 5.7 |
| 7 | Sec. 1, finding 5; Sec. 6 D6 | **Which cell.** TtD 1.59 ± 0.28 at raw β = 1.2 is the detection sweep with no volatility. At 5× SD in the grid, TtD is 1.57 | R4 Sec. 4 |
| 8 | Sec. 3.3, 3.8 | **Static's 0% is not soundness.** Static's 0% FPR under variance × 50 and in E4 does not show sound multi-oracle consensus: the set is node 0 alone for about 95% of rounds, and node 0 can't be flagged in those rounds. This depends on the frozen θ and lowest-index tie-breaking, neither established as the authors' setting | R4 Sec. 3, 5.5 |
| 9 | Sec. 4, 6 | **Visual values.** Paper values such as a trust dip near 0.08 are approximate and read from figures, and carry less precision than tabulated values. D4 relies on them | R4 Sec. 5.6 |
| 10 | Sec. 2 | **Attestation.** The 27,500 replay, the rerun identity and the 462 test passes are project-reported, corroborated by manifests and logs. No reviewer has rerun them | R4 Sec. 1, 2 |
