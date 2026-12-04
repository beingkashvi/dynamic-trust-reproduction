# Phase 6 final closure

**Date:** 2026-11-07. **Branch:** `published-reproduction`. **Phase 6 is formally closed.** This record is append-only: it doesn't edit any earlier Phase 6 report, and earlier point-in-time statements stay as written.

## Final independent approval

**PASS. Phase 6 is approved for formal closure.** Source: `PHASE6_FINAL_INDEPENDENT_APPROVAL.md`, SHA-256 `dbba8befc0e4fb8d40af25f88a355b3aad28f3ee0a824c16f4978a2b536788eb`. A copy is in `phase6_evidence/final/`.

| Correction | Status | Where |
|---|---|---|
| R6b-1, strict Prop. C2 bound ⌊x⌋ + 1 | ACCEPTED | `PHASE6_R6B_CORRECTIONS.md`, `PHASE6_THEORY.md` Sec. 4.2 |
| R6b-2, quantified conditional Theorem 1 | ACCEPTED | `PHASE6_R6B_CORRECTIONS.md`, `PHASE6_THEORY.md` Sec. 4.1 |
| R6c-1, exact `cumulative_ttd` | ACCEPTED, verified independently | `PHASE6_R6C_CORRECTION.md` |

The approval's evidence boundary: the reviewer independently ran the R6c helper and checked the hashes of the files supplied. They did not rerun the full test suite, authenticate the git history, examine raw Phase 1–5 archives or rerun the theory gate. Those remain supported by project logs.

## Commits

| Role | Commit |
|---|---|
| Phase 6 authorization and theory gate | `2181fe420940bad6bc1e15b6ec7b351238f2d157` |
| R6b: Phase 6 package with R6b corrections | `ad82a16669a0c23ff85631ae3324c9262a2ef8e8` |
| Post-commit evidence for R6b | `3a4105db97f33c18f33cad62b8456931d095ba74` |
| R6c correction | `b5bbcd31fe4cc22daea88ec5a56d76b4adf37376` |
| Closure and evidence for R6c | `b944c6a721cb0d92b9beb9a2d538fed1d30450ae` |
| This final closure | The commit that adds this file. Its SHA can't appear inside itself; it's recorded in `DECISIONS.md` J6-6 of the next commit and in the hand-over |

## Final mathematical verdicts

`THEOREM_VERDICT_MATRIX.csv` is unchanged since `ad82a16`. It has 34 rows, SHA-256 `2a4ec6d563f23239cbef17b0c9042275d3595ba48872a1c7f6bbef43fb09f43b`.

| Status | Rows |
|---|---:|
| COUNTEREXAMPLE FOUND | 15 |
| VALID WITH ADDITIONAL ASSUMPTIONS | 8 |
| PROVEN AS STATED | 5 |
| INCOMPLETE OR UNSUPPORTED PROOF | 4 |
| EMPIRICALLY CONSISTENT BUT NOT PROVEN | 1 |
| NOT VERIFIABLE FROM THE PUBLISHED SPECIFICATION | 1 |

**In short:**

- **Fail as stated, with deterministic counterexamples:** Definition 4's Eq. 3; Eq. 4; Properties 1–3 (Property 2 is vacuous on a bounded range, and its per-node and decrease readings fail); Theorems 1–4; the "no new attack vector" claim; and "cumulative requires O(t) storage".
- **Proven as stated:** Proposition 1 (both conditions), the Caro–Wei bound, the per-round O(N²) operation count, Eq. 20's O(1) storage per edge, and the Theorem 4 example arithmetic.
- **Valid with added assumptions:** these are new statements of this project, not the authors'. They are Prop. C1–C3, the quantified conditional Theorem 1, the conditional Theorem 4, mean-trajectory recovery, the history-length remark and the greedy running time.

**A failed general theorem doesn't invalidate the authors' reported experiments.** The verdicts keep all their stated qualifications.

## Verification at closure

From `phase6_evidence/final/frozen_state_at_closure.txt`, at `b944c6a`:

- **Frozen hashes:** raw source `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839`, analysis `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254`, registry JSON and YAML. All equal the frozen baseline.
- **Registry:** its code expands to the frozen JSON.
- **PDF:** bytes match `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.
- **Frozen paths:** no diff under `dtd/`, `experiments/`, `theory/` or the frozen registry and config files since `2181fe4`.
- **Approvals:** `["phase6"]` at closure. No simulation ran in Phase 6.
- **At `b5bbcd3`:** 538 tests passed and the theory gate reported READY 17/17 (`r6c/post_commit/`).

## Remaining scientific limitations

- **Bounds rest on their stated assumptions.** They aren't statements about the authors' unstated settings, such as θ, β and γ semantics, consensus membership or report noise.
- **Exact arithmetic versus float accumulation.** Exact threshold arithmetic on binary float inputs can differ from round-by-round float accumulation at exact ties.
- **Finite evidence.** Exhaustive checks stop at N = 7 or 8, grids are finite, and Monte Carlo observations aren't proofs.
- **Unresolved points:**
  - No general corrected form of Theorem 3, and no probabilistic per-node Property 3.
  - The (Δ + 2)/3 source isn't audited.
  - The effect of caps or removal on the volatility-freeze attack isn't examined.
  - The normalized |A| = 5 gap (14 against 14.96) is unexplained.
- **Single-device evidence.** The Phase 4 and Phase 5 raw archives have no verified off-device backup (`RAW_ARCHIVE_STATUS.md`).
- **No on-chain claims.** Table 2 gas isn't verifiable without Phase 7, which is out of scope for this project.

Phase 7 is not approved. Phase 8 had not started at closure.
