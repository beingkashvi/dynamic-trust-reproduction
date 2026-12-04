# Phase 6 — Final independent R6b re-review (R6c finding)

**Decision:** **R6b-1 and R6b-2 ACCEPTED.** The central published-journal theorem audit is conditionally accepted as before. **Phase 7 release remains ON HOLD pending one narrow code correction (R6c-1)** to an analysis-only strict-crossing helper. There is **no recommendation to rerun or modify E1–E6, A29, raw results, simulation equations, registry, or prior official analyses.**

**Scope:** Audit of user-provided updated theory report, summary, 34-row verdict matrix, R6b correction report, evidence index, targeted code/test patch, standalone reproducer, reproduction log, frozen-state transcript, and project-generated post-commit test and release-gate transcripts. The author’s published journal statements were evaluated in the preceding R6 review and are not relitigated here.

## 1. R6b-1 — corrected Proposition C2: PASS

The proof now correctly uses the **strict** flagging condition `S < tau`, equivalent to `w_bar > K ln(1/tau)`, and the smallest integer greater than

`x = log((d_prime - w_star)/(d_prime - w0)) / log(1 - alpha_min)`.

Thus the correct detection bound under the explicitly stated conditions is **`floor(x) + 1`**, not the withdrawn `ceil(x)`. The new conditions include `0 < alpha_min < 1`, `alpha_min <= alpha_t <= 1`, a nonempty consensus subset of honest nodes, sustained lower-bounded attacker/honest disagreements, initial edge weights at least `w0`, and `w0 < w_star < d_prime`. The inductive lower-bound argument is valid under these conditions, even for a changing consensus subset of honest nodes.

Independent checks: (a) exact-equality example `w0=0`, `d'=2w_star`, `alpha_min=1/2` flags at 2 rather than 1; (b) near-equality and noninteger cases; (c) **1,188** independently enumerated rational boundary cases in which the old ceiling is too small and the corrected bound is exact; and (d) **3,564** varying-disagreement/smoothing cases without a bound violation. The project's own implementation was reconstructed from the diff and the prior file and its exact SHA-256 matched the stated new hash `09d776559a738dbe...`. The stated 340 naive-float failures were reproduced using the reconstructed project's family function. The independent checker used a different float computation and found 225; both confirm floating-logarithm evaluation cannot reliably recognize exact crossing boundaries.

**Limitation:** The `crossing_rounds` helper uses exact `Fraction` comparisons on its *supplied input values*, which include any prior floating-point approximation of the logarithmic trust threshold. It is a theory-checking helper, not an arbitrary-precision implementation of the original transcendental equations. The loop may be slow for very small positive `alpha_min`. Neither limitation invalidates the corrected analytical proposition or the registered experiments.

## 2. R6b-2 — corrected conditional Theorem 1: PASS

The updated theorem states, under `alpha_t` in `[0,1]` independent of `(d_t, w_{t-1})` and constant `E[d_t]=mu`, that

`E[w_t] - mu = (E[w_0] - mu) * product_{s<=t}(1-E[alpha_s])`.

- If the initial mean is already `mu`, the error is always zero, regardless of the sum of expected learning rates.
- Divergence of `sum E[alpha_s]` is sufficient for convergence from any initial mean.
- If the initial error is nonzero and all `E[alpha_s] < 1`, divergence is necessary as well.
- A term equal to 1 can collapse the product despite a finite sum.

The proof via the product identity, `1-a <= exp(-a)`, and positivity of the product for a summable sequence with factors strictly below 1 is valid. I independently evaluated the finite-square-summable, harmonic, and one-term-equals-one witnesses. The reconstructed `claims.py` function also passed independent direct execution and exact finite path enumeration. Importantly, the paper's adaptive `alpha_t` generally **does not satisfy** the needed independence from same-round disagreement; the original journal-theorem counterexample and its verdict remain unchanged.

## 3. Code and evidence integrity

| Check | Independent finding |
|---|---|
| Reconstruct patched `model.py`, `claims.py`, and `test_phase6_theory.py` | All three exact SHA-256 values match the evidence index (`09d776...`, `8d9c2...`, `6592be...`) |
| Matrix row identity and verdict preservation | 34 rows; **only `T1-CONDITIONAL` and `T2-CONDITIONAL` changed**; no final status changed |
| Standalone `phase6_r6b_reproduce.py` | Executed independently; stdout byte-identical to supplied `independent_reproduction.txt` |
| Additional independent checks | **40 passed, 0 failed** (arithmetic, matrix, hashes and transcript consistency) |
| Post-commit Git state | Project log identifies `ad82a16669a0c23ff85631ae3324c9262a2ef8e8` and reports a clean working tree; not independently verified against Git repository bytes |
| Post-commit tests | Project log reports **534 passed, 0 failed**; full repository was not independently available to execute |
| Post-commit theory gate | Project log reports **17/17 PASS, READY**; simulation release check correctly reports NOT READY for the theory-only stage |
| Authorizations | Submitted approval check reports **only `phase6`** approved |
| Frozen implementation and registry | Submitted gate/diff logs show frozen hashes unchanged; no independent access to the full Git repository or raw archives |

**Provenance/documentation caveat:** The committed handoff's `PHASE6_EVIDENCE_INDEX.md` and `PHASE6_R6B_CORRECTIONS.md` still use language such as “uncommitted” and “awaiting final approval,” reflecting their creation before commit. The later clean-tree and gate logs clarify the sequence. Preserve these versioned documents and add a dated, append-only Phase 6 closure record referencing the final SHA rather than silently rewriting historical evidence. This is nonblocking documentation hygiene.

## 4. Additional narrow finding: R6c-1 — ANALYSIS HELPER FLOAT PRECISION

**Status: targeted correction required before releasing Phase 7.**

The new `theory_published/model.py::cumulative_ttd(start, delta, target)` computes:

```python
return math.floor((target - start) / delta) + 1
```

Unlike corrected C2, this still relies on floating-point division at an integer crossing. For the **exact values of the supplied IEEE-754 float inputs**, choose:

- `start = 0.06`
- `delta = 0.39`
- `target = 3.96`

The true real-valued strict-crossing ratio from those float input values is

`(Fraction(target)-Fraction(start))/Fraction(delta) = 23418718062326579/2341871806232658`,

which is *strictly below 10*. The first k with `start + k*delta > target` is therefore **k=10**. Floating-point evaluation of `(target-start)/delta` rounds to `10.0`, so the new helper returns **11**. This was independently reproduced against the exact reconstructed R6b `model.py` and by a standalone script.

This is not a failure of Proposition C2 and does not affect the already frozen simulation or any shown journal-target values; it is a precision fault in a newly edited analytical diagnostic. It is particularly relevant because R6b explicitly claims to have corrected the same strict-crossing fault in four static timing calculations using this helper.

**Minimal remedy:** Use an exact comparison for the affine cumulative crossing on the input values, e.g. `Fraction(target)`, `Fraction(start)`, and `Fraction(delta)` for domain-valid inputs (`delta > 0`, not already flagged), then use integer quotient + 1; or a rigorously equivalent procedure. Add regression tests for this case, exact threshold equality, and just-above/just-below cases. Avoid altering the simulation, parameters, prior plots, or Phase 1–5 official outputs. Document whether the helper is meant to model the exact-real equation on binary-float inputs versus round-by-round floating-point accumulation.

## 5. Release action

**Approve the two requested R6b mathematical corrections as final.** Withhold **Phase 7 execution** until the small R6c-1 analytical-helper fix is committed, verified on the reproducer, and accompanied by a clean-tree test and stage-gate log. No new general theorem review is required. Confirm that all 34 journal-theorem verdict statuses remain unchanged and that Phase 7/8 were not started during the fix.

For the final closure record, include both `ad82a16669a0c23ff85631ae3324c9262a2ef8e8` (R6b committed baseline) and the later one-line/targeted fix commit, and document the exception noted above about the versioned evidence-index language.

**Evidence attached:** `PHASE6_R6B_INDEPENDENT_FINAL_CHECKS.txt`, `phase6_r6b_independent_final_checks.py`, `phase6_r6c_precision_reproducer.py`, `PHASE6_R6C_PRECISION_REPRODUCER.txt`. These checks are newly authored and independent of the theory implementation for their arithmetic, but they do not constitute an independent full-project `pytest` run or verify Git hashes without repository access.
