# Phase 6 summary: are the paper's mathematical claims valid?

**The four theorems do not hold as stated, and neither does Definition 4's Eq. 3.** Each has a reproducible counterexample, and each theorem's proof has a specific error. Proposition 1 and the classical greedy bound do hold. Corrected versions exist for most claims, but they need assumptions the paper doesn't state.

The Phase 1–5 results don't change, and this doesn't show the authors' experiments were wrong. All of this is project-generated. The independent review accepted these journal-claim findings conditionally and found two errors in my own new results (Prop. C2 and the conditional Theorem 1). Both are now corrected and await final approval; no verdict below changed.

## Verdicts

| Claim | Verdict | The key fact |
|---|---|---|
| **Definition 4, Eq. 3** (sensitivity ∝ 1/t) | Counterexample | Under Eq. 1 and Eq. 2 with fixed K, relative sensitivity is exp(−Δ/K) − 1, with no t at all |
| **Property 1, Eq. 6** (responsiveness) | Counterexample | The bound has no δ. Below δ = K ln(1/τ), an attacker is never flagged |
| **Property 2, Eq. 7** (volatility tolerance) | Vacuous, and its trend claim fails | On γ ≤ 5, c = 1.26 is met even by flagging everyone. With fixed c and unbounded γ, FPR doesn't fall |
| **Property 3, Eq. 8** (self-healing) | Per-node: counterexample. Mean: valid with assumptions | With no crash at all, only about 49% of raw-β nodes are within 0.01 of their value 5 rounds earlier (Monte Carlo) |
| **Theorem 1** (convergence to μ_d) | Counterexample | Exact: limit 7/4 against μ_d = 2. α_t and d_t share a round's reports. The error at N = 20 under calm reporting is small (−0.13% raw, −1.31% normalized) |
| **Theorem 2** (bounded TtD) | Counterexample | At δ = 3 with normalized β: bound 10, true 12. In its central case Eq. 16 can never exceed the true TtD, so it isn't an upper bound there |
| **Theorem 3** (FPR suppression) | Counterexample; proof invalid | AEWMA 1/3 against a right side of 0. Eq. 2 isn't an EWMA with α = 1, and AEWMA reacts about 17–20× more per round once K is included |
| **Theorem 4** (recovery, journal formula) | Counterexample | Example arithmetic is right (3.376, so 4). Under normalized β: bound 4, true 11, because α_t never reaches α_base |
| **Proposition 1** | **Proven as stated** | Checked by proof and over 917 exhaustive cases |
| Greedy exact outside the transition | Unsupported | Relies on Theorem 2 and doesn't address honest disagreement |
| **Caro–Wei bound** | **Proven as stated** | Re-derived and exhaustive to N = 7 |
| (Δ + 2)/3 ratio | Consistent, not proven here | Cited result. It can't hold at Δ = 0 |
| **Per-round O(N²) operations** | **Proven as stated** | An operation count, not time or gas |
| **Eq. 20, O(1) storage per edge** | **Proven as stated** | Per edge. The whole network is Θ(N²) |
| "Cumulative needs O(t) storage" | Counterexample | Eq. 2 is a running sum, one number per edge |
| "No new attack vector" (p. 2) | Counterexample; no proof in the paper | A sacrificial outlier suppresses α_t, so AEWMA misses an attacker that static flags at round 10 |

## How much these failures matter

Not all counterexamples sit in the paper's working range:

- **Inside it:** Eq. 3, Theorem 2 and Theorem 4 under normalized β, the per-node part of Property 3 and the storage claim.
- **Outside it:** Theorem 3 and the Property 2 trend at γ ≥ 10, against the paper's γ ≤ 5. My no-attacker Monte Carlo shows 0% at γ ≤ 5. E5 does show violations with attackers under frozen assumptions, and the journal's Fig. 4 appears to at 4× (visual read).
- **Small in practice:** Theorem 1's bias for honest pairs at N = 20.
- **Paper's raw-β case:** at δ = 3, Eq. 16 and the true TtD are both 1, and Eq. 18's value of 4 holds. So the formulas can work in that reading. The proofs still don't establish that.

## Corrected results (new, not the authors')

- **Prop. C1:** exact TtD under constant α. Flagged if and only if δ > K ln(1/τ).
- **Prop. C2 (corrected):** the strict flag S < τ occurs by round ⌊x⌋ + 1, where x = ln((d′ − w\*)/(d′ − w₀))/ln(1 − α_min), given a sustained disagreement floor, C_t ⊆ H, α_min ≤ α_t ≤ 1 and w₀ < w\* < d′. My earlier ⌈x⌉ form is withdrawn: at exact equality it gives 1 where the true TtD is 2.
- **Prop. C3:** Eq. 18 with the applied α, noise-free, with a fixed set and E₀ > 0.
- **Theorem 1, conditional (corrected):** with α_t independent of d_t and w_{t−1}, divergence of Σ E[α_t] is sufficient for convergence of the mean from any start. It is necessary only if w₀ ≠ μ and every E[α_t] < 1. If w₀ = μ, the mean is on target at every t, and one round with E[α_t] = 1 also gives convergence with a finite sum. My earlier "if and only if" is withdrawn.

## What this changes in how to read Phases 1–5

No result is modified. Interpretation changes in four ways:

1. **Exceeding a theorem's bound isn't evidence of an implementation fault.** Normalized TtD above Eq. 16 is expected.
2. **Reproduced TtD follows directly from Eqs. 1, 9 and 11.** Noise-free values of 1/2/2 (raw), 12/14/16 (normalized) and 8/8/8 (static) sit next to E6's 1.00/1.78/2.00, 12.03/14.96/16.00 and about 8.03. Nothing was fitted, and the gap at |A| = 5 is not fully explained.
3. **Consensus capture is a boundary case of Proposition 1.** It occurs when honest edges cross θ. That fits the audits, and doesn't prove the N-dependent rule.
4. **Recovery figures need a no-crash baseline.** Closeness to 4.7 validates nothing about the authors' run.

The mismatches with the journal stand. So do all limits: synthetic ground truth, simulation only, and frozen assumptions that aren't known to be the authors'.

## Open concerns

1. The corrected Prop. C2 and conditional Theorem 1 await final independent approval. Prop. C1 and C3 have been re-examined only by me for the same fault.
2. No general corrected form of Theorem 3 was found.
3. No probabilistic per-node replacement for Property 3 has been written.
4. Report caps or flagged-node removal might stop the volatility freeze. Neither was examined.
5. Conditions making Proposition 1's condition (i) hold are open.
6. The (Δ + 2)/3 source was not audited.
7. The normalized |A| = 5 gap (14 against 14.96) has no analytic explanation here.
8. The gamma and beta inconsistencies in the paper can't be resolved from its text.
