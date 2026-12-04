# Phase 6 — Final independent approval (R6c)

**Date:** 2026-11-07  
**Decision:** **PASS — Phase 6 mathematical audit may be formally closed.**  
**Review scope:** Final review of R6c-1, together with the previously accepted R6b corrections. This is **not** authorization to execute Phase 7, Phase 8, or new simulations.

## 1. Summary of verdict

The previously identified precision bug in `theory_published/model.py::cumulative_ttd` is corrected. Given valid `start <= target` and `delta > 0`, the helper now returns the smallest nonnegative integer `k` satisfying the **strict** inequality

`start + k * delta > target`

using exact rational arithmetic on the *binary values of its input floats*. The correction is mathematically valid and its implementation passes independent inspection and execution. The distinction from *round-by-round floating-point accumulation* is correctly disclosed. **No remaining mandatory R6c correction was found.**

The original R6b changes — strict detection bound in Proposition C2 and corrected quantifiers for the conditional Theorem 1 — were independently accepted in the preceding review and are unchanged by the R6c code patch.

## 2. Independently executed checks

The attached `phase6_r6c_independent_verifier.py` imports the exact uploaded `model(1).py` rather than relying on the project's output logs. It compares the function against a separately authored, iterative exact-rational reference.

| Check | Outcome |
|---|---|
| Primary counterexample `start=0.06, delta=0.39, target=3.96` | Fixed: **10** rather than 11 |
| Exact ratio on binary float inputs | `23418718062326579/2341871806232658` — just **below 10** |
| Exact equality and adjacent-float boundary tests | PASS |
| Invalid-domain cases (`delta <= 0`, `start > target`) | PASS |
| Full 24,780-case decimal grid | **0 mismatches** against independent exact-rational reference |
| Naïve floating-point quotient discrepancies in that grid | **7,618**, confirming the withdrawn approach is unsafe |
| Round-by-round float accumulation discrepancies in that grid | **8,515**; a separately disclosed numerical-model difference, not a failed exact-rational test |
| 10,000 additional reproducible valid inputs | **0 mismatches** |
| All independent checks, including integrity/transcripts | **10,040 passed; 0 failed** |

The sample-space counts were independently recomputed; the 24,780 and 10,000 inputs are not all mathematically independent random trials, and should not be presented as probabilistic evidence of correctness. The proof is the elementary strict-inequality derivation, with tests as regression corroboration.

### Exact derivation

For positive `delta` and `start <= target`, let `r = (target - start) / delta`. The detection condition is `k > r`; the smallest integer satisfying it is `floor(r) + 1`. Converting binary float operands to `fractions.Fraction` *before arithmetic* avoids spurious ties introduced by intermediate floating-point subtraction/division. This is what the uploaded implementation does. At an already-flagged start, the helper deliberately rejects the input rather than returning zero; none of the reported theory call sites depend on that excluded domain.

## 3. Code and file-integrity review

- Reapplied the uploaded `code_test_r6c.diff` to the **previously reviewed R6b baseline** of `theory_published/model.py` and `tests/published/test_phase6_theory.py`. The resulting file bytes match the two uploaded corrected files **exactly**.
- The patch changes **only** those two files: a strict-crossing helper replacement, plus four new targeted regression tests and an exact reference helper. It does not change the frozen simulation engine or any experiment-specific parameter in the supplied diff.
- Independently recomputed SHA-256 for the two code files, correction report, closure record, code diff, and all eight supplied post-commit logs. **All 13 files match their listed hashes** from `PHASE6_CLOSURE_RECORD.md`.
- The closure record itself hashes to `16c222ccb07448d237dbaa2058086ff031b176027edadb01512005ddf02edc51`.
- The submitted closure history identifies the accepted R6b baseline commit `ad82a16669a0c23ff85631ae3324c9262a2ef8e8`, the targeted fix commit `b5bbcd31fe4cc22daea88ec5a56d76b4adf37376`, and the subsequent evidence/closure commit `b944c6a721cb0d92b9beb9a2d538fed1d30450ae`.

## 4. What the release and test transcripts establish

The **project-supplied** post-commit logs report:

- `538 passed`, `0 failed` (full project `pytest`, exit code 0).
- A clean worktree at `b5bbcd31fe4cc22daea88ec5a56d76b4adf37376`.
- **Theory-stage gate: 17/17 PASS, READY**.
- The **simulation** release check continues to refuse `phase6` as expected (`NOT READY` with three checks failed). This is deliberate fail-closed behavior, not an R6c failure.
- `approved_stages == ["phase6"]` only, with seven simulation experiment types refused.
- Both R6b and R6c reproducer reruns are reported byte-identical to their archives.
- The raw source, analysis, registry, and PDF hashes still match the frozen baselines *according to the release logs*.

**Evidence boundary:** I independently executed the isolated mathematical helper and recomputed attached-file hashes, but did **not** rerun the entire 538-test repository suite, independently connect to the developer's Git repository to authenticate its commits and cleanliness, examine raw Phase 1–5 archives, or independently rerun the full theory gate. Statements about the complete project and its immutable history remain supported by its signed-off logs rather than independent repository execution. The unchanged 34-row theorem matrix and unchanged numerical outputs were reported and are plausible from the focused patch, but the **current full matrix and Phase 1–5 raw outputs were not re-supplied for a fresh byte comparison**.

These limitations **do not block this focused Phase 6 review**. Do not upgrade them into claims of full raw-data, Git-remote, Solidity, or author-code verification.

## 5. Final scientific status

- **R6b-1 (strict Proposition C2): ACCEPTED**, previously independently reviewed.
- **R6b-2 (conditional Theorem 1): ACCEPTED**, previously independently reviewed.
- **R6c-1 (floating-point quotient crossing helper): ACCEPTED**, now independently verified.
- **Phase 6 overall: PASS / APPROVED FOR FORMAL CLOSURE.**
- The original journal-theorem verdicts from the earlier mathematical review **remain the conclusions under review**, and must retain their qualifications; no journal theorem was fixed by the R6c implementation patch.
- No additional changes to E1–E6, A29, frozen registry, or official outputs are warranted by this review.

### Outstanding nonblocking limitations

- Exact threshold arithmetic on binary float input values can differ from repeatedly accumulating binary floats one round at a time; document that distinction when citing theoretical versus simulated TtD.
- Theoretical bounds rely on their explicit assumptions and are not statements about the authors' unstated implementation settings.
- Raw-data archives for Phases 4 and 5 have no confirmed independent off-device backup per the previously reviewed preservation status. This is an avoidable evidence-loss risk.

## 6. Next-stage decision

**Phase 6 is accepted; do not automatically change approval state or start later work.** The user's frozen reproduction plan describes **Phase 7 as optional**, needed only for Solidity/on-chain/Table 2 coverage. The project was explicitly scoped **simulation-only**, so the appropriate default is to mark Phase 7 **OUT OF SCOPE**, with a clear note that Solidity and gas targets were not reproduced.

The next recommended stage is **Phase 8 — final reproduction package**, contingent on a *separate* explicit approval and a clean, fail-closed gate appropriate to that stage. Before starting Phase 8, record this independent Phase 6 approval in a new append-only entry; preserve the older point-in-time closure record and reports. If the user expands the project to include on-chain functionality, they may instead explicitly authorize Phase 7 and its separate release gate.

**For Phase 8:** generate the cross-phase comparison tables/figures from unchanged raw/official data, preserve all negative results, theorem verdicts and caveats, document the synthetic-data and simulation-only scope, reconcile exact metric definitions, and perform a clean-room reproducibility pass where the existing evidence archives permit it. No retuning to published values.

---

**Artifacts:** `PHASE6_R6C_INDEPENDENT_CHECKS.txt`, `phase6_r6c_independent_verifier.py`. All verification conclusions are scoped to the supplied evidence as specified above.
