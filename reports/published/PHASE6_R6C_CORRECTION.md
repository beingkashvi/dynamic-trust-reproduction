# Phase 6 R6c-1 correction: exact `cumulative_ttd`

**R6c-1 is accepted and corrected.** `theory_published/model.py::cumulative_ttd` now finds the first strict crossing by exact rational division on its inputs, not float division. No printed value, journal verdict, Monte Carlo output or Phase 1–5 result changed. The fix is committed separately from the accepted R6b commit `ad82a16669a0c23ff85631ae3324c9262a2ef8e8`. Phase 7 and Phase 8 have not started.

## Reproduction

| Input start = 0.06, delta = 0.39, target = 3.96 | Result |
|---|---|
| Float (target − start)/delta | 10.0 |
| Exact ratio on the float inputs | 23418718062326579/2341871806232658, which is **below 10** |
| Old helper, float ⌊·⌋ + 1 | **11** |
| Exact first k with start + k·delta > target | **10** |
| Round-by-round float accumulation | 10 |
| Corrected helper | **10** |

The reviewer's counterexample is reproduced exactly. The reviewer's attached scripts aren't in this repository, so this reproduction is mine (`scripts/phase6_r6c_reproduce.py`, standard library only).

## Correction

```python
def cumulative_ttd(start, delta, target):
    origin = Fraction(start)
    step = Fraction(delta)
    goal = Fraction(target)
    if step <= 0:
        raise ValueError("delta must be positive")
    if origin > goal:
        raise ValueError("start already exceeds target")
    return int((goal - origin) // step) + 1
```

For delta > 0 and start ≤ target, the smallest integer k with start + k·delta > target is ⌊(target − start)/delta⌋ + 1. Python's `Fraction` floor division computes that quotient exactly.

**What the helper models.** It models the exact real-valued equation on the binary values of its float inputs, the same convention the corrected C2 helper uses. It does **not** model round-by-round float accumulation. On the decimal grid below, the two differ in 8,515 of 24,780 cases, all at exact or near-exact crossings. A float simulation can therefore differ from this helper by one round at an exact tie. That is a property of float simulation, not of the theory. This phase didn't examine how often a tie occurs in noisy registered runs.

## Regression tests

| Test | Covers |
|---|---|
| `test_cumulative_ttd_r6c_float_division_case` | The R6c example: float ratio exactly 10.0, exact ratio below 10, helper returns 10 |
| `test_cumulative_ttd_exact_equality_and_neighbours` | Exact equality (0.5, 0.25, 1.0) gives 3; the next float below gives 2 and above gives 3; 3.96 and both neighbours match an exact reference |
| `test_cumulative_ttd_matches_exact_reference_on_decimal_grid` | 24,780 decimal cases agree with an exact loop. The naive formula disagrees in some, 7,618 by the reproducer |
| `test_cumulative_ttd_rejects_inputs_outside_its_domain` | delta ≤ 0 and start > target raise |
| `test_cumulative_ttd_is_strict_at_integer_crossings` (existing, unchanged) | Integer cases |

## Call sites and assumptions

All four call sites are noise-free static TtD values in `claims.py` (`equation4` twice, `equation4` history, `ttd_table`):

- **start** is the cumulative honest weight before the attack, t·μ_d;
- **delta** is δ = 3 > 0, a positive increment;
- **target** is K ln(1/τ) with K fixed or scaled.

Every call has start < target, and each ratio is at least 0.17 from an integer, so the old and new helpers agree on all of them (`r6c/call_sites_and_ceilings.txt`). The new domain checks would have raised on any call outside these assumptions; none did.

**Related ceilings, not changed.** `eq16_bound` and `eq18_bound` evaluate the journal's printed formulas, so their ceilings are part of reproducing the paper, not strict-crossing helpers.

- **Eq. 16 grid:** none of the 39,501 raw values comes within 1e-9 of an integer; the nearest is 8.1e-7 away.
- **Eq. 18 recovery grid:** six raw values lie on integers. All six are −1, clamped to 0, and each recovers at round 0. That grid also checks trust directly at the bound, with 0 violations.

## What did not change

- **Deterministic log:** byte-identical to the R6b log (`r6c/deterministic_compare.txt`).
- **Monte Carlo:** doesn't call this helper, and its code is unchanged.
- **Verdict matrix:** unchanged, all 34 rows.
- **Frozen project state:** no file under `dtd/`, `experiments/` or `theory/` changed, and neither did the registry, parameters, seeds, raw records or official outputs.
- **Earlier text:** `PHASE6_THEORY.md` gains one sentence pointing here. `PHASE6_R6B_CORRECTIONS.md` and the earlier evidence index stay as committed.
