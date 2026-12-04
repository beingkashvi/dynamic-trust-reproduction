# Phase 6 — Independent Mathematical Review (R6)

**Project:** Simulation-only reproduction of Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, *Cluster Computing* 29:725 (2026).  
**Authority:** the uploaded published journal PDF, SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.  
**Decision:** **CONDITIONAL ACCEPTANCE of the main Phase 6 mathematical audit; HOLD Phase 7 pending two focused R6b corrections to newly proposed mathematical results.** No modification or rerun of Phases 1–5 is called for.

## 1. What was independently examined

I read the journal's definitions, Algorithm 1 and Proposition 1, and the printed Theorems 1–4 on pages 5–10 of the 17-page PDF; reviewed `PHASE6_THEORY.md`, `PHASE6_SUMMARY.md`, all 34 rows of `THEOREM_VERDICT_MATRIX.csv`, the submitted isolated model and proof-check code, the two gate logs, and the available test and deterministic/Monte Carlo logs. The journal PDF checksum matches the pinned identity.

I independently derived the core algebra and recalculated counterexamples **without relying on the project's own formulas**, using `phase6_independent_checks.py`. Its 22 checks passed: the journal PDF and 12 uploaded file hashes match the evidence index; the 34-entry matrix has unique claim IDs; and the central counterexamples recalculate. I also imported and executed eight submitted proof-check functions in an isolated temporary package without their original repository. **This is not an independent execution of the full 523-test suite** or the original repository, and I did not rerun the seeded Monte Carlo or the several-million-graph exhaustive enumeration.

The logs provided by the project report: the original simulation release gate refuses `phase6` (as intended), the separate theory gate passes **17/17**, and the full project's test suite passes **523** tests. Those are **project-generated attestations**, not independent rerun results. The theory-stage gate's configuration JSON and full Git history were not supplied, so their authenticity and before-work timing cannot be independently verified here. The Phase 6 work is still uncommitted at hand-over.

## 2. Mathematical decisions on the journal's claims

| Journal claim | Independent conclusion | Essential evidence / qualification |
|---|---|---|
| Definition 4, Eq. 3, sensitivity decreases as `1/t` | **Counterexample corroborated** | Literal Eqs. 1–2, fixed K: relative score change is `exp(-Δ/K)-1`, independent of `t`. Different time-normalized models can exhibit `1/t`. |
| Eq. 4, cumulative detection-delay lower bound | **Not generally valid under fixed K** | With cumulative weights and an absolute trust threshold, more prior honest disagreement brings the node **closer**, not farther, to the threshold. The cited `t=400` counterexample is outside the paper's primary 100-round history; keep that caveat. |
| Property 1, Eq. 6, responsiveness | **Not implied by the update rule** | Its formula uses geometric decay of *trust*, although the update smooths *edge weight*. A disagreement below `K ln(1/τ)` can avoid detection forever. |
| Property 2, Eq. 7, volatility tolerance | **Vacuous on a bounded range; does not imply monotonic FPR** | `FPR≤1` means a sufficiently large existential `c` makes the formula automatic for bounded γ. Counterexamples to the monotonic interpretation are outside the journal's normal γ range. |
| Property 3, Eq. 8, per-node self-healing | **Deterministic guarantee unsupported** | Noise can move an individual node after the event. Noise-free mean recovery needs additional conditions. The project's no-crash Monte Carlo is a diagnostic, not a proof. |
| Theorem 1, convergence | **Counterexample independently reproduced** | With stationary disagreements `d∈{1,3}` (equally likely) and adaptive α from the same reports, `lim E[w] = E[αd]/E[α] = 7/4`, while `E[d]=2`. The proof ignores contemporaneous covariance. |
| Theorem 2, upper bound on TtD | **Counterexample independently reproduced** | At the listed normalized-β scenario, Eq. 16 gives `10`, actual strict-threshold crossing occurs in `12` rounds. Weight increments are not bounded below by a constant; they shrink toward steady state. The role of the consensus set is essential. |
| Theorem 3, FPR suppression | **Universal claim false** | For honest reports `(0,0,4)`, `K_AEWMA=1.19`, `K_static=31.5`, α from Eq. 11: AEWMA flags one of three, static flags none. Eq. 2 is *not* EWMA with α=1. This witness is not an in-range no-attacker γ≤5 result. |
| Theorem 4, recovery bound | **Counterexample independently reproduced** | Eq. 18 gives `4` with α_base=0.8; with normalized-β post-event α=0.4, the same noise-free excess requires `11` rounds. At nonzero baseline σ, Eq. 11 does not give α=α_base. |
| Proposition 1, honest/attacker graph separation | **Proof valid** | Under both stated cross-edge and honest-edge conditions, all honest vertices have degree `|A|`, all attackers degree at least `|H|>|A|`; greedy chooses an honest vertex and then all of H. This says nothing about when the conditions hold. |
| Caro–Wei bound | **Proof acceptable** | Minimum-degree greedy induction gives `|C|≥Σ_v 1/(d(v)+1)`. The project's large enumeration and the cited `(Δ+2)/3` result have not been independently re-executed or source-audited. |
| Complexity and storage | **Main distinction correct** | Pair updates require Θ(N²) total per round. State is O(1) **per edge** but Θ(N²) for the network. The cumulative recurrence itself requires only one running sum per edge, not O(t) history storage. |
| “No new attack vector” | **Unsupported universal claim, plausible counterexample** | An extreme sacrificial report can lower α and delay attacker detection. It depends on whether outliers remain eligible for volatility calculation and whether reports are capped; the paper does not settle those implementation choices. Do not claim a universal exploit in the authors' actual contract. |

**Scientific interpretation:** The absence of general proofs does **not** refute the authors' particular experimental measurements. Keep every finding qualified by the source's actual assumptions, the ambiguity of β and γ, and the absence of the authors' exact configuration. Earlier frozen results must stay unchanged.

## 3. Two mandatory corrections to the Phase 6 *replacement results*

These findings are **not defects in the journal's already audited statements**. They are mistakes in the coding assistant's new proposed theorems/wording, and must be fixed before Phase 6 is described as closed or Phase 7 is released.

### R6b-1 — Proposition C2 is false at exact threshold equality (blocking)

`PHASE6_THEORY.md`, Sec. 4.2, and `PHASE6_SUMMARY.md` claim that, under sustained disagreement lower bound `d′`, consensus restricted to honest nodes, and α≥α_min, the first strict flag occurs no later than

`ceil( ln((d′ − w*)/(d′ − w0)) / ln(1 − α_min) )`, where `w*=K ln(1/τ)`.

But the project defines a flag as **`S < τ`, equivalently `w > w*`**, not `w ≥ w*`. At exact equality, the claimed upper bound can be one round too small.

**Independent exact boundary case:** Set `w0=0`, `d′=2w*`, `α_min=1/2`, and keep the honest consensus fixed. The formula gives **1**. After round 1, `w1=w*` and `S1=τ`, so there is **no flag**. At round 2, `w2=3w*/2`, `S2=τ^(3/2)<τ`, so true TtD is **2**. All listed conditions of C2 are satisfied.

For `d′>w*>w0` and α_min∈(0,1), a uniformly valid integer upper bound for a **strict** flag is

`floor( ln((d′ − w*)/(d′ − w0)) / ln(1 − α_min) ) + 1`.

This equals the original ceiling except at exact integer crossings. The report already hints that “strict S<τ may need one more round,” but it must **correct the theorem statement**, implementation, and regression checks; that caveat does not make the current claimed bound true.

**Specific bug in the validation grid:** `claims.py::corrected_grid()` terminates on `while weight < target` instead of `while weight <= target`. Its test therefore treats `weight == target` as detected, unlike the actual `model.constant_alpha_ttd()` implementation, which checks `weight > target`. Change the test to use the real strict predicate. Add the equality case above, a just-above-equality case, and an ordinary non-integer case. Update `model.corrected_ttd_bound`, Secs. 2/4.2 of the theory report, the summary and `T2-CONDITIONAL` row of the verdict matrix. Do **not** change the frozen simulation threshold.

### R6b-2 — The conditional Theorem 1 uses an overstrong “if and only if” (wording correction)

Sec. 4.1 of `PHASE6_THEORY.md` states:

`E[w_t]−μ=(w0−μ)Π_s(1−E[α_s])`, which “tends to 0 **if and only if** `Σ_s E[α_s]=∞`.”

The equivalence is not unconditional. For example, if `w0=μ`, the expected weight already equals μ for **every** t, even if `Σ E[α_s]` is finite. The divergence condition is **sufficient**, and can be necessary for convergence from an arbitrary non-target initialization when all factors are strictly between 0 and 1. State these quantifiers and conditions precisely, including the degenerate initial case. Also note that allowing `E[α_s]=1` at one round would make the product zero without an infinite sum (though α_base=0.8 rules that out in the tabulated setting).

Update the report, summary, conditional row of the matrix and tests. No journal theorem verdict needs to change; this affects only the newly proposed corrected theorem.

## 4. Independent verification and residual scope

`phase6_independent_checks.py` performs **22 independently authored checks** and reports **22 PASS, 0 FAIL**, including the two newly discovered boundary failures (they are expected facts, not passing theorem claims). I independently executed the uploaded `definition4`, `property1`, `property2`, `property3`, `theorem1`, `theorem3`, `theorem4`, and `proposition1` functions in a temporary isolated Python package; all returned without errors. This is **spot execution**, not full validation of their complete test suite or independent rerunning of all counterexamples through the frozen engine.

The gate design preserves the appropriate separation: the *simulation* gate rejects Phase 6 while the *theory* gate reports READY. However, `release_gate.require_theory_stage()` as supplied checks the approved stage and gate record, rather than rerunning all 17 prework checks on each invocation. Therefore the prework READY transcript is a **point-in-time attestation**, not evidence that every later theory execution occurred on a clean tree. This is acceptable if clearly disclosed; do not describe the simple runtime guard as continuously revalidating every frozen hash.

Neither the original Git repository, `THEORY_STAGE_GATE.json`, full journal experiment code, nor full raw trial archives were in this packet. The reported 523 passing tests, 17/17 theory gate, 2.1-million-graph enumeration, Monte Carlo, cross-core comparisons, Git ancestry and archive preservation cannot be independently certified from these uploads alone.

## 5. Disposition and next steps

**Accepted:** The substance of the four negative theorem findings, the distinction between proof and simulation, Proposition 1, and the principal storage/complexity analysis. The author's reported numbers are not to be rewritten or tuned. No full mathematical rewrite is warranted.

**Not yet accepted as written:** The two new conditional statements identified in R6b-1 and R6b-2. They are focused mathematical corrections, not reasons to rerun Phases 1–5.

**Next response packet from the coding assistant:**

1. `reports/published/PHASE6_R6B_CORRECTIONS.md` responding to these two findings, with exact proof and reason for the strict-bound change.
2. Revised `PHASE6_THEORY.md`, `PHASE6_SUMMARY.md`, and `THEOREM_VERDICT_MATRIX.csv` that preserve the journal verdicts and distinguish corrections from original approved evidence.
3. Code/test diff specifically covering `corrected_ttd_bound`, the boundary-test bug, and the initial-state convergence condition.
4. Full new test log and targeted reproducer showing old C2 produces `(bound=1, actual=2)` while corrected C2 gives `(bound=2, actual=2)`.
5. Fresh evidence index and hashes, consistent versioning, unchanged simulation hashes, and a statement that no Phase 7 or Phase 8 work was started.

**Release:** Keep **Phase 7 on HOLD** until these targeted corrections are reviewed and accepted, Phase 6 work is committed, and any appropriate next-stage approval procedure is checked. Do **not** change `dtd/`, `experiments/`, preregistered results, prior raw records or E1–E6 official summaries. Preserve Phase 6's original counterexamples and negative results.

## Audit artifacts

- `phase6_independent_checks.py` — independent, standard-library-only mathematics and SHA-256 checks; does not import the project's model.
- `PHASE6_INDEPENDENT_CHECKS.txt` — 22/22 passing checks, including demonstrations that the replacement C2 upper bound and an unconditional conditional-T1 equivalence are false.

*Verdict applies only to the materials inspected in this packet, not to a full independent reconstruction of the authors' code or the original repository.*
