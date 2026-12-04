# Executive summary: reproduction of "Dynamic trust decay" (Cluster Computing 29:725, 2026)

**Status:** final package, awaiting independent review. Simulation only, with synthetic ground truth. Solidity and gas are out of scope.

## Bottom line

**This is not a full reproduction of the paper.** The method was implemented from the journal text and every published experiment was run at the published trial counts. Most of the paper's quantitative results were not reproduced. Its four theorems don't hold as stated. The on-chain claims weren't evaluated.

## What was reproduced

- **The method itself:** Eqs. 1, 2, 9–13, Algorithm 1 and greedy minimum-degree extraction. All 1,171 registered cells and 88,390 runs are recomputed from raw records, with 0 discrepancies.
- **Near-zero false positives for both methods at 1× volatility** (E2).
- **AEWMA mean trust returning to its pre-crash level** after a flash crash, under every reading (E3).
- **Detection that doesn't depend on network size** (E5), under raw β only. It sits at 1.0 round against the paper's 1.0–1.9.
- **Coordinated-attacker detection of 1.78 and 2.00 rounds at |A| = 5 and 7** (E6), under raw β, against the paper's 2.0 and 2.0.
- **4,950 pairwise updates at N = 100**, the O(N²) operation count, and O(1) storage per edge.
- **Proposition 1 and the Caro–Wei bound**, proven.

## What was not reproduced

- **Table 4.**
  - Static TtD is 8.04 against the paper's 8.5.
  - AEWMA TtD is 1.00 under raw β or 12.03 under normalized β, against 1.7.
  - At 5× volatility, static FPR is 0% against 6.9%.
  - At 5× volatility, AEWMA FPR is 6% or 74% under the paper's "5× standard deviation" wording, against 0.06%. **That reverses the paper's ordering.** It is 0% under the variance reading, where the claimed 99% reduction is undefined.
- **E3 recovery of 4.7 ± 0.8.** The mean matches only under SD × 50 with raw β. That reading has 3.7 times the SD, and AEWMA flags 97% of honest nodes, which lose 97% of stake under the frozen slashing rule.
- **The E4 "safe zone" at β ≈ 1 and the β* plateau.** Neither appears under any reading.
- **E5 false positives below 0.15% and static at 5.4–8.7%.**
- **E6 static TtD rising from 8.4 to 10.7.** It stays flat near 8.03.
- **Theorems 1–4, Definition 4's Eq. 3, Properties 1–3, and "no new attack vector"** all have counterexamples as stated.

## What remains uncertain

- **Two readings the paper doesn't settle decide most outcomes.** Is Table 3's β raw or normalized? Does γ scale variance or standard deviation? Both were run, and neither is claimed as the authors' choice.
- **θ, the FPR window, the slashing rule, attacker placement and the historical data are unpublished.** The frozen θ makes the static baseline degenerate: its consensus set is node 0 in 95% of rounds. It also enables "consensus capture", where identical attackers form the consensus set and every honest node is flagged. **Whether the authors' setup has either property is unknown.**
- **Stake-loss figures rest on an assumed slashing rule,** not on the authors' contract.

## How strong the evidence is

**Strong for:**

- what this implementation does under its frozen assumptions;
- the theorem counterexamples, which are deterministic and accepted in independent review.

**Moderate for:**

- **Comparisons with the paper's values.** They depend on unpublished settings.
- **The capture mechanism.** The evidence is project-generated replay.

**Not evidence that the authors' experiments were wrong.** A different reading of the paper's unstated details could give different numbers. None of the tested alternatives reproduced the paper's results as a set.

## Where to look

| Need | File |
|---|---|
| Full report | `FINAL_REPRODUCTION_REPORT.md` |
| Every comparison with the paper | `FINAL_COMPARISON_TABLES.csv` |
| Claim-by-claim verdicts | `FINAL_CLAIM_VERDICT_MATRIX.csv` |
| Assumptions and limitations | `FINAL_ASSUMPTION_AND_LIMITATION_REGISTER.md` |
| Recomputation, clean-room and archive checks | `FINAL_REPRODUCIBILITY_AUDIT.md` |
| Everything, with hashes | `FINAL_EVIDENCE_INDEX.md` |
