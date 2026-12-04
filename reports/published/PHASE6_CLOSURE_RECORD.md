# Phase 6 closure record

**Date:** 2026-11-07. **Branch:** `published-reproduction`. This record is append-only. It doesn't rewrite any earlier evidence.

## Status

**Phase 6 is complete pending final verification of R6c-1.**

- **Journal-claim audit:** accepted conditionally in R6.
- **R6b-1 and R6b-2:** accepted in the final R6b review.
- **R6c-1:** corrected in the commit below.

**Only `phase6` is authorized.** Phase 7 and Phase 8 have not started.

## Commits

| Commit | What it is |
|---|---|
| `2181fe420940bad6bc1e15b6ec7b351238f2d157` | Phase 6 authorization and theory gate |
| `ad82a16669a0c23ff85631ae3324c9262a2ef8e8` | **Accepted R6b baseline:** the full Phase 6 package with R6b corrections |
| `3a4105db97f33c18f33cad62b8456931d095ba74` | Post-commit evidence for `ad82a16` |
| `b5bbcd31fe4cc22daea88ec5a56d76b4adf37376` | **R6c-1 fix:** exact `cumulative_ttd`, with tests and evidence |
| The commit adding this record | Post-commit evidence for `b5bbcd3`, and this record. Its own SHA can't appear inside itself; it's reported in the hand-over |

## Wording in older documents

Three committed files say the work was "uncommitted", or that the theory gate was NOT READY on the clean-tree check:

- `PHASE6_EVIDENCE_INDEX.md`, at commit `ad82a16`
- `PHASE6_R6B_CORRECTIONS.md`
- `phase6_evidence/r6b/frozen_state.txt`

Those statements were **true at the time of writing**, before `ad82a16` existed. They're kept unchanged as versioned evidence, so their committed hashes still verify. The current state is in the post-commit folders:

- `phase6_evidence/r6b/post_commit/` shows a clean tree, READY 17/17 and 534 passed at `ad82a16`.
- `phase6_evidence/r6c/post_commit/` shows a clean tree, READY 17/17 and 538 passed at `b5bbcd3`.

That earlier index's file table also predates R6c. For current hashes, use the table below.

## Verification at `b5bbcd3`

| Check | Result |
|---|---|
| Clean tree before and after the checks | Yes |
| Full suite | **538 passed**, 0 failed |
| Theory gate | **READY, 17 of 17** |
| Simulation gate | Refuses `phase6`, as required: 3 checks fail and the clean-tree check passes |
| R6c and R6b reproducers | Byte-identical to their archives |
| Approvals | `["phase6"]` only |
| Deterministic log | Byte-identical to the R6b log |
| Verdict matrix | Unchanged since `ad82a16` |

## SHA-256 at `b5bbcd3`

| File | SHA-256 |
|---|---|
| `reports/published/PHASE6_R6C_CORRECTION.md` | `4ff1203b309efc128caaa7b386b663115c940412e3297ec993676594279d9d9b` |
| `reports/published/PHASE6_R6B_CORRECTIONS.md` | `a3f7f14cd20eee66df64fb38fbb0a2825cfb5089277cd50817c1960e239e4605` |
| `reports/published/PHASE6_THEORY.md` | `56964ba0becc4960efd637844f60ee30d564f73aec931b0053acb0642629e618` |
| `reports/published/PHASE6_SUMMARY.md` | `47df5c4033a583e6dcf2298111e4af44fa84ecaf6da0c05dd8b2c31831ac624c` |
| `reports/published/THEOREM_VERDICT_MATRIX.csv` | `2a4ec6d563f23239cbef17b0c9042275d3595ba48872a1c7f6bbef43fb09f43b` |
| `reports/published/PHASE6_EVIDENCE_INDEX.md` | `f07b0b9eb39e4f06e52f18ca6f1940949fdbdc6678800f6cad535fb5c1b2a616` |
| `reports/published/DECISIONS.md` | `6b98d07dfddfb5d3b669440c79dfb0e6ed3dd756b2a5d963b50dc121a26c3120` |
| `reports/published/scripts/phase6_r6c_reproduce.py` | `225c1b88836f77164db56961d1e7ff93aeeee1b286c11af5c9da5592c7626b2e` |
| `reports/published/scripts/phase6_r6b_reproduce.py` | `32e1aded42c5b9a08c6d866950cfca282eebb634cc8920da24ef53ae725c7fb8` |
| `reports/published/scripts/phase6_write_matrix.py` | `40040f5ba4f13cb3c8d253349a6afdc6a097618cf2fba3e4693b98b6297f9e51` |
| `theory_published/model.py` | `9b0a4db121274cb11a2ffcf5c7ed6803a1432f59e977d112b478359632ec4afd` |
| `theory_published/claims.py` | `8d9c2e695f24fbb7fb65194c871dc0fa70062722ca7440e9183714a3c319a5ea` |
| `theory_published/monte_carlo.py` | `f8ec77c57ef3b0f961e0ea5f1a608d688c27006710366f3768a7a370c0b155ac` |
| `theory_published/run_phase6.py` | `d430a9b89311d15a25c35c443c2b28469fb2aa03c41f0981ef4e9a58b9d002ff` |
| `theory_published/release_gate.py` | `98c14d47e40c8b95ca5548d6f19dbbf189271922224de9b7ceb070d41443efd6` |
| `tests/published/test_phase6_theory.py` | `2a231eb8208882a3c7d6cda83a7aab27b571642fa5d7b6a8c67e1a9b3da9030c` |
| `tests/published/test_theory_gate.py` | `13deaa3a19f2910e60de553a0b41c91cabfadbd843fda162cd476afd3f3e2248` |
| `reports/published/phase6_evidence/r6c/code_test_r6c.diff` | `60af725a488a9abc611cf09496af275cfeaa164028b8c48fa678fed67f856e71` |
| `reports/published/phase6_evidence/r6c/r6c_reproduction.txt` | `9b434df8bd479687467ea0b6d62b19ae3f3fd34bbd0ad37a20e1fca2325ec311` |
| `reports/published/phase6_evidence/r6c/pytest_regression_r6c.txt` | `2e27cbd1f381734f06d63ac901592a88ae373417c4ca5685ee3b2db3797a7cad` |
| `reports/published/phase6_evidence/r6c/pytest_full_pre_commit_r6c.txt` | `00d3be5ceae0e9c8a19096f1857417d0b4b091f2dc8ccdbc04c9dbec774f5c83` |
| `reports/published/phase6_evidence/r6c/call_sites_and_ceilings.txt` | `c7b243ffe8070b9904f889181d6c18e200e5a9255d634b3b7ae81708fe94776f` |
| `reports/published/phase6_evidence/r6c/deterministic_claims_r6c.txt` | `44d2d6fff71071d83c3167e5e857cf9e007eccc1c1c35b76057c9dbcbdc4eecd` |
| `reports/published/phase6_evidence/r6c/deterministic_compare.txt` | `f16c23af8ccfba1f175257710b6abc6142c66950c32e3e8445a9caa217753cdf` |

Post-commit logs in `reports/published/phase6_evidence/r6c/post_commit/`, written after `b5bbcd3`:

| File | SHA-256 |
|---|---|
| `reports/published/phase6_evidence/r6c/post_commit/approvals_check.txt` | `f63109090b209d7011c8ee54705a4bdb6c789644820795f52d3b46c31c7b9ce6` |
| `reports/published/phase6_evidence/r6c/post_commit/clean_tree.txt` | `f3c3a066bf70173850410967a953705b709e7f0d8485dce6f8a560420c35b7ed` |
| `reports/published/phase6_evidence/r6c/post_commit/pytest_full_post_commit.txt` | `8bba4bd319ccaae7fe796cd91ebfdb9a8a7d56aec2283415b41658a9979c1b00` |
| `reports/published/phase6_evidence/r6c/post_commit/r6b_reproduction_rerun.txt` | `060ca3986aad9aee29467646a2ea8a742dffd5368e5590194fd933b645bfae9b` |
| `reports/published/phase6_evidence/r6c/post_commit/r6c_reproduction_rerun.txt` | `9b434df8bd479687467ea0b6d62b19ae3f3fd34bbd0ad37a20e1fca2325ec311` |
| `reports/published/phase6_evidence/r6c/post_commit/release_check_post_commit.txt` | `9932d6988937e7e5ea49ea24b9bdfe71bd00d336cf77719e0034e12bcefbb93f` |
| `reports/published/phase6_evidence/r6c/post_commit/reproduction_compare.txt` | `06aa130d8de3c8e6cbd4a8b92b79a4c7d00cc44479b91435a9d8760fe3683b8f` |
| `reports/published/phase6_evidence/r6c/post_commit/theory_gate_post_commit.txt` | `45436b9cc254a0872b59d65e0b7e85d915754852a6310505c36b4d68c0de5c83` |
