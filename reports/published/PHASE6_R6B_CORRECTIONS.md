# Phase 6 R6b corrections

**Both R6 findings are accepted and corrected.** Each was a real error in this project's own new mathematics, reproduced here before any change. No journal verdict changed, and all 34 matrix rows keep their earlier status labels. Only `T1-CONDITIONAL` and `T2-CONDITIONAL` changed, and the corrections await final independent approval. Phase 7 and Phase 8 have not started.

| Finding | Status | Before | After |
|---|---|---|---|
| R6b-1, Prop. C2 | Accepted, corrected | ⌈x⌉, "S ≤ τ" | ⌊x⌋ + 1, strict S < τ |
| R6b-2, conditional Theorem 1 | Accepted, corrected | "if and only if Σ E[α_s] = ∞" | Sufficient always; necessary only if w₀ ≠ μ and every E[α_s] < 1 |

## R6b-1: Proposition C2

**Reproduction.** Take w₀ = 0, d′ = 2w\*, α_min = 1/2, with consensus fixed on honest nodes. Then x = ln(1/2)/ln(1/2) = 1.

| Round | w | S | S < τ? |
|---:|---|---|---|
| 1 | w\* | τ | **No** |
| 2 | 3w\*/2 | τ^(3/2) | Yes |

| Case | Old bound | Corrected bound | True TtD |
|---|---:|---:|---:|
| **Exact equality, d′ = 2w\*** | **1** | **2** | **2** |
| Just above, d′ = 2.001w\* | 1 | 1 | 1 |
| Just below, d′ = 1.999w\* | 2 | 2 | 2 |
| Ordinary, d′ = 3, w\* = 1.09, α_min = 1/10 | 5 | 5 | 5 |

The equality row holds in four separate runs:

- exact rationals;
- IEEE floats at Table 3's K and τ, where S₁ is exactly 0.4 and S₂ is 0.25298;
- the full `model.simulate`, N = 5, with consensus {0, 1, 2, 3};
- the frozen core, replayed by a test without modifying it.

**The reviewer's reasoning holds.** A flag means S < τ, which means w̄ > w\*. A strict inequality needs the smallest integer above x, which is ⌊x⌋ + 1. That equals ⌈x⌉ except when x is an integer, where ⌈x⌉ is one round too small.

**Corrected statement.** Assume d_{ij,t} ≥ d′ on every edge from attacker i to H; C_t ⊆ H nonempty, i ∉ C_t; α_min ≤ α_t ≤ 1, α_min ∈ (0, 1); edges start at or above w₀; and w₀ < w\* < d′. Let x = ln((d′ − w\*)/(d′ − w₀)) / ln(1 − α_min). Then S_{i,t} < τ at every round t ≥ ⌊x⌋ + 1.

**Proof.** Let L_t = d′ − (d′ − w₀)(1 − α_min)^t, so L₀ = w₀ and L_t ≤ d′. If w_{t−1} ≥ L_{t−1}:

w_t = (1 − α_t)w_{t−1} + α_t d_t ≥ (1 − α_t)L_{t−1} + α_t d′ ≥ (1 − α_min)L_{t−1} + α_min d′ = L_t.

The first inequality uses α_t ≤ 1, and the second uses L_{t−1} ≤ d′ and α_t ≥ α_min. So every edge to H stays at or above L_t, and so does any average over C_t ⊆ H. Then L_t > w\* is equivalent to (d′ − w₀)(1 − α_min)^t < d′ − w\*. Because ln(1 − α_min) < 0, this is t > x. The smallest such integer is ⌊x⌋ + 1, and x > 0 because the ratio lies in (0, 1). L_t is increasing, so the flag persists while the assumptions hold. ∎

Under constant α = α_min, d = d′ and all edges starting at w₀, w_t = L_t, so the bound is exact.

**Why the grid missed it, confirmed and extended.** The loop `while weight < target` treated w = w\* as detected, as the reviewer said. Fixing the loop alone wouldn't have exposed the error: under the strict predicate, the withdrawn ceiling still shows **0 violations on all 17,936 float cases**, because that grid never lands on exact equality. So I added a rational family built to land on it:

| Check (exact rationals, strict predicate) | Cases | Result |
|---|---:|---|
| Withdrawn ⌈x⌉ below the true TtD | 1,188 | **All 1,188** |
| ⌊x⌋ + 1 differs from true constant-α TtD | 1,188 | 0 |
| ⌊x⌋ + 1 violated with varying α and reports | 3,564 | 0 |
| Original float grid, strict predicate | 17,936 | 0 violations; exact in all 4,484 constant cases |

## R6b-2: conditional Theorem 1

**Reproduction.** With w₀ = μ, the error is 0 at every t, including under the finite sum Σ 1/(s + 1)². So "tends to 0 if and only if the sum diverges" is false as written. A single round with E[α_s] = 1 also makes the product 0 with a finite sum. The reviewer is right on both points.

| Sequence a_s = E[α_s] | Σ a_s | Product at t | w₀ = 5, μ = 2 | w₀ = μ |
|---|---|---|---|---|
| 1/(s + 1)² | Finite | (t + 2)/(2(t + 1)) → 1/2 | Error → **3/2**: no convergence | 0 at every t |
| 1/(s + 1) | Diverges | 1/(t + 1) → 0 | Error → 0 | 0 at every t |
| a₁ = 1, then 1/(s + 1)² | Finite | 0 from round 1 | **0 from round 1** | 0 at every t |

**Corrected statement.** Let α_t ∈ [0, 1] be independent of (d_t, w_{t−1}), with E[d_t] = μ for every t. Write a_s = E[α_s] and e_t = E[w_t] − μ. Then e_t = e₀ Π_{s≤t}(1 − a_s), and:

1. If e₀ = 0, then e_t = 0 for every t, whatever the sum.
2. If Σ a_s = ∞, then e_t → 0 from every start.
3. If e₀ ≠ 0 and every a_s < 1, then e_t → 0 if and only if Σ a_s = ∞.
4. If a_s = 1 at some round, then α_s = 1 almost surely and e_t = 0 from that round on, with a finite sum allowed.

**Proof.** The identity follows from independence: E[(1 − α_t)w_{t−1}] = (1 − a_t)E[w_{t−1}] and E[α_t d_t] = a_t μ. Parts 1 and 4 follow directly from the product. Part 2 uses 1 − a ≤ e^{−a}. For part 3, if Σ a_s < ∞ then a_s ≤ 1/2 beyond some s₀. On [0, 1/2], −ln(1 − a) ≤ (2 ln 2)a by convexity, so the tail of the product is positive, and the first s₀ factors are positive because each a_s < 1. The product therefore has a positive limit, and e_t tends to a nonzero value. ∎

**Slight widening.** The reviewer stated necessity with factors strictly between 0 and 1. The proof also allows a_s = 0, a factor of 1, so part 3 requires only a_s < 1.

**Table 3.** α_t ≤ 0.8, so part 4 can't occur there. This doesn't bring Eq. 11 under the proposition, because α_t computed from the same reports as d_t isn't independent of d_t. That dependence is the Theorem 1 counterexample, whose verdict stands.

## Beyond the two findings

1. **Added assumption α_t ≤ 1.** The proof needs 1 − α_t ≥ 0, which neither my original statement nor the reviewer's formula listed. Eq. 11 with α_base = 0.8 satisfies it.
2. **Added C_t nonempty, and w₀ < w\* made explicit in the matrix.** The old matrix row said only w₀ ≤ d′.
3. **A float risk in the corrected formula.** Evaluating ⌊x⌋ + 1 directly in floats returned the wrong integer in 340 of the 1,188 family cases, because a rounded x such as 1.9999999999999998 floors low. So `model.crossing_rounds` evaluates the strict inequality in exact rational arithmetic on its inputs, and raises `ValueError` outside the domain. The cost is a loop over rounds, so very small α_min would be slow; that's irrelevant in this phase's ranges.
4. **Sweep for the same fault in my other work:**

| Item | Result |
|---|---|
| Prop. C1 | Already strict. δ = w\* is confirmed never flagged. **No change** |
| Prop. C3, Eq. 18 ceiling | Valid at exact equality, because S_pre(1 − e^{−E/K}) < S_pre·E/K is strict. Test added. **No change** |
| Four static TtD values in `claims.py` | Used a ceiling for a strict crossing. Now `model.cumulative_ttd`. None lands on an integer, so **no printed value changed** |
| `honest_flagged` in `equation4` | Used `>=`. Now `>`. **No printed value changed** |

This sweep was mine alone, so C1 and C3 haven't been independently re-examined for this fault.

## What did not change

- **Journal findings:** every journal-claim row, all counterexamples and all original evidence logs. The matrix still has 15 / 8 / 5 / 4 / 1 / 1 by status. A new test compares every row with the pre-correction snapshot.
- **Deterministic log:** the diff against the original only adds lines; **no original line changed or disappeared** (`deterministic_log_diff.txt`).
- **Frozen project state:** `dtd/`, `experiments/`, `theory/`, registry, parameters, seeds, raw records and Phase 1–5 results. There's no git diff on those paths, and the gate's frozen hash checks all pass (`frozen_state.txt`).
- **Original versions:** because Phase 6 is uncommitted, `phase6_evidence/r6b/pre_correction/` holds the pre-correction files. Their hashes match the earlier evidence index for all seven of those files that it lists.

## Tests

534 passed, 0 failed: the earlier 523 plus 11 new. **No test was deleted or weakened.** Two assertions changed in the existing suite, both tightened: `exact > 0` became `exact == 4484`, and the same test now also requires `formula_differs == 0`.

| New test | Covers |
|---|---|
| `test_corrected_bound_exact_equality_needs_one_more_round` | The (1, 2) to (2, 2) case, rational and float, full model |
| `test_corrected_bound_near_equality_and_ordinary_cases` | Just above, just below, ordinary |
| `test_exact_crossing_family_breaks_the_ceiling_only` | 1,188 and 3,564 rational cases |
| `test_corrected_bound_does_not_rely_on_float_floor` | Exact evaluation at a case that floats misround |
| `test_corrected_bound_rejects_inputs_outside_its_domain` | Domain errors |
| `test_strict_predicate_is_never_flagged_when_delta_equals_threshold` | Prop. C1 boundary |
| `test_cumulative_ttd_is_strict_at_integer_crossings` | Static TtD boundary |
| `test_recovery_bound_is_safe_at_exact_equality` | Prop. C3 boundary |
| `test_conditional_theorem1_quantifiers` | All four parts, with exact witnesses and path enumeration |
| `test_exact_equality_boundary_replays_through_frozen_core` | Boundary through the unmodified frozen core |
| `test_r6b_changes_only_the_two_new_statements_in_the_matrix` | Journal verdicts preserved |

## Limits of this evidence

- **The reproduction isn't independent in the reviewer's sense.** `scripts/phase6_r6b_reproduce.py` uses only the standard library and doesn't import project code, but I wrote it, alongside the corrections.
- **The reviewer's artifacts weren't available.** `phase6_independent_checks.py` and `PHASE6_INDEPENDENT_CHECKS.txt` aren't in this repository, so those 22 checks weren't rerun here.
- **The theory gate currently reports NOT READY on one check.** The clean-tree check fails because Phase 6 is uncommitted; the other 16 pass. The earlier READY transcript stays a point-in-time attestation from before the Phase 6 work. `require_theory_stage` checks only the approved stage and gate record at run time, and doesn't revalidate frozen hashes.
- **The grids and families are finite, and the proofs carry the general claims.** All results are project-generated until reviewed.
- **The work is uncommitted.** R6 lists committing Phase 6 as a condition for releasing Phase 7. It's awaiting your instruction.
