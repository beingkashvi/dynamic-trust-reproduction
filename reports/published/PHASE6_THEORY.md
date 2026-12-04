# Phase 6: independent audit of the published mathematical claims

**Paper:** Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, Cluster Computing (2026) 29:725. PDF SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.
**Status:** R6 review accepted the journal-claim findings conditionally. Corrections R6b-1 and R6b-2 to this project's own new statements are applied here, and await final independent approval. Phase 7 and Phase 8 have not started.
**Authority:** the published journal PDF only. The earlier preprint, the authors' repository, `theory/` and `THEORY_VALIDATION.md` were not consulted in this phase.

## 1. Summary and method

**The headline theorems do not hold as stated.** Theorems 1, 2, 3 and 4 each have a deterministic counterexample, and Definition 4's Eq. 3 is false for the literal model it cites. Proposition 1 is proven as stated. Each failed theorem has a valid conditional form or a narrower regime, given below.

The paper's numerical results are a separate matter. A false general theorem doesn't show that its experiments are wrong, and nothing here tests the authors' private configuration.

**Method.** Each claim was restated from the PDF, its proof read line by line, and the result re-derived by hand. It was then tested with code that shares no logic with the frozen engine (`theory_published/model.py`). A test confirms this model equals the frozen core on random inputs, and four counterexamples are replayed through the frozen core.

**Levels of evidence, kept separate throughout:**

- **Proof:** a derivation written here.
- **Deterministic counterexample:** specific inputs, printed values, exact fractions where possible.
- **Exhaustive check:** all cases up to a stated size.
- **Monte Carlo:** a seeded observation under stated settings. It proves nothing and is never used as a proof.

**Disclosures:**

- Counterexamples are chosen to break a claim, so they aren't typical cases. Sec. 2 says which fall inside the paper's stated regime.
- The reproduction plan listed several suspected issues in advance (for example α correlated with disagreement and a low-δ case). I tested those rather than assuming them, but the audit was not blind to them.
- All of this is project-generated. The R6 reviewer recalculated the central counterexamples and spot-ran eight functions, but did not rerun the full suite, the Monte Carlo or the graph enumeration.
- R6b changed only Prop. C2 and the conditional Theorem 1, Sec. 4.1 and 4.2. No journal verdict changed. See `PHASE6_R6B_CORRECTIONS.md`.

**Notation.** N oracles, honest H, attackers A. x_{i,t} is a report, d_t = |x_{i,t} − x_{j,t}|. σ_t is the population SD of the round's reports (Eq. 10). α_t = α_base / (1 + βσ_t) (Eq. 11). AEWMA: w_t = (1 − α_t)w_{t−1} + α_t d_t (Eq. 9). Cumulative: w_t = w_{t−1} + d_t (Eq. 2). w̄_{i,t} = (1/|C_t|) Σ_{j∈C_t} w_{ij,t}, S_{i,t} = exp(−w̄_{i,t}/K) (Eq. 1). A node is flagged when S < τ, which means w̄ > **w\* = K ln(1/τ)**.

**Table 3 values used unless stated:** α_base 0.8, β 1.0, τ 0.4, σ_noise 0.052, δ 3.0, K 1.19 (AEWMA) and 31.5 (static), N 20. μ_d = 2σ_noise/√π = 0.05868. "Normalized" means β = β\*/σ_normal with β\* = 1 (Eq. 12), and here σ_normal = 0.052.

**Verdicts:** PROVEN AS STATED; VALID WITH ADDITIONAL ASSUMPTIONS; INCOMPLETE OR UNSUPPORTED PROOF; COUNTEREXAMPLE FOUND; EMPIRICALLY CONSISTENT BUT NOT PROVEN; NOT VERIFIABLE FROM THE PUBLISHED SPECIFICATION. Added conditional results are new statements here and are not attributed to the authors.

## 2. Results at a glance

| Claim | Location | Verdict as stated | What does hold | Counterexample in the paper's stated regime? |
|---|---|---|---|---|
| Def. 4, Eq. 3 | p. 5 | COUNTEREXAMPLE FOUND | Rescaled-K or relative-weight variants | **Yes:** Table 3 static K, δ = 3 |
| Eq. 4 | p. 5 | COUNTEREXAMPLE FOUND | K ∝ history with a suitable constant | Partly: T = 400 is longer than the paper's 100 |
| Property 1, Eq. 6 | p. 5–6 | COUNTEREXAMPLE FOUND | Prop. C1 | Yes at α = 0.8 (RHS below 1); low δ is outside δ = 3 |
| Property 2, Eq. 7 | p. 6 | Vacuous; decrease claim COUNTEREXAMPLE FOUND | A fixed c on a bounded range | No: failures need γ ≥ 10; paper uses γ ≤ 5 |
| Property 3, Eq. 8 | p. 6 | Per-node COUNTEREXAMPLE FOUND | Mean trajectory, noise-free | **Yes:** no-crash control at Table 3 values |
| Theorem 1, Eq. 14 | p. 9 | COUNTEREXAMPLE FOUND | α_t independent of d_t and w_{t−1} | The exact example is small and synthetic; the Gaussian bias at N = 20 is small |
| Theorem 2, Eq. 16 | p. 9 | COUNTEREXAMPLE FOUND | Prop. C2 | **Yes:** δ = 3, normalized β, bound 10, true 12 |
| Theorem 3, Eq. 17 | p. 9 | COUNTEREXAMPLE FOUND | No general form found | Not without attackers at γ ≤ 5; E5 cells do under frozen assumptions |
| Theorem 4, Eq. 18 | p. 9–10 | COUNTEREXAMPLE FOUND | Prop. C3, with applied α | **Yes:** normalized β, bound 4, true 11 |
| Proposition 1 | p. 8 | **PROVEN AS STATED** | – | – |
| Greedy exact outside the transition | p. 8 | INCOMPLETE OR UNSUPPORTED PROOF | Under conditions (i) and (ii) only | – |
| Caro–Wei bound | p. 8 | **PROVEN AS STATED** | – | – |
| (Δ + 2)/3 ratio | p. 8 | EMPIRICALLY CONSISTENT BUT NOT PROVEN | Cited result; Δ ≥ 1 needed | – |
| Per-round O(N²) operations | p. 14 | **PROVEN AS STATED** | An operation count only | – |
| Eq. 20: O(1) storage per edge | p. 14 | **PROVEN AS STATED** | Per edge; Θ(N²) in total | – |
| "Cumulative requires O(t) storage" | p. 6 | COUNTEREXAMPLE FOUND | Only a history-keeping variant | **Yes** |
| "Adaptation opens no new attack vector" | p. 2 | COUNTEREXAMPLE FOUND; no proof in the paper | With report caps or removal, unexamined | Outside the tested attack types, inside the stated protocol |

`THEOREM_VERDICT_MATRIX.csv` has all 34 rows.

## 3. Definition and properties

### 3.1 Definition 4 and Eq. 3: Reputation Inertia (p. 5, Sec. 3.1)

**Statement.** Given Eq. 2, the relative sensitivity of trust to a single-round change decreases as O(1/t). With w_{ij,t} ≈ t·μ_d, the marginal impact of a deviation Δ is ΔS/S ≈ Δ/(t·μ_d·K) ∝ 1/t. As t → ∞ the system becomes insensitive, and honest history is a "massive honesty buffer".

**Assumptions.** Eq. 1, Eq. 2, and w ≈ tμ_d. **Unstated:** whether K depends on t. Table 3 has one fixed K per run.

**Derivation.** Let W = w̄ and W′ = W + Δ. By Eq. 1,

S′/S − 1 = exp(−Δ/K) − 1, which is about −Δ/K for small Δ/K.

This is exact and **contains no t**. Eq. 3's form appears only under other models:

| Model | Relative change, first order | Depends on t? | Matches Eq. 3? |
|---|---|---|---|
| Literal Eq. 1 and Eq. 2, fixed K | −Δ/K | **No** | No |
| Time-averaged weights, fixed K | −Δ/(tK) | 1/t | Form yes, coefficient off by 1/μ_d |
| Literal, with K replaced by t·μ_d·K | −Δ/(tμ_dK) | 1/t | **Yes** |
| Ratio of attacker to honest weight | kΔ/(tμ_d) | 1/t | Different quantity |

**Proof audit.** No derivation is printed. Eq. 3 mixes models.

**Computation (K = 31.5, Δ = 3).** The literal value is −0.09084 at t = 1, 10, 100, 1,000 and 10,000, while Eq. 3's magnitude falls from 1.62 to 0.00016.

**The "buffer" also reverses under the literal model.** Honest weight tμ_d lowers trust, so an honest node crosses τ at t = w\*/μ_d = 491.9 rounds. More history moves a node toward the threshold.

**Verdict: COUNTEREXAMPLE FOUND** for the literal model. The informal concept survives in the variants above, which are different models from the one the definition cites.

### 3.2 Eq. 4: static detection delay (p. 5, Sec. 3.2.1)

**Statement.** Δ_d ≥ ⌈w_adv/(δ − ε̄)⌉, where w_adv = Σ ε_t.

**Audit.** There is no derivation. Under Eq. 2 with fixed K and absolute τ, the attacker crosses when w_adv + kδ > w\*, so the delay is (w\* − w_adv)/δ, which **falls** as w_adv rises.

**Counterexample.** T = 400: w_adv = 23.47 < w\* = 28.86, so honest nodes are still unflagged. The true delay is 2, and Eq. 4 gives 8. At T = 100, delay 8 ≥ bound 2, so it holds there.

**Verdict: COUNTEREXAMPLE FOUND.** Eq. 4 does hold if "detection" means the attacker–honest gap reaches w_adv, which the paper doesn't state.

### 3.3 Property 1 and Eq. 6: responsiveness (p. 5–6)

**Statement.** A mechanism is ε-responsive if TtD(δ) ≤ ln(τ/S_{i,t0})/ln(1 − α_t) + ε. Static "violates this as TtD grows linearly with the honest history". AEWMA "satisfies all three" properties (p. 6, p. 14).

**Unspecified:** which round's α_t, the size of ε, and the range of δ. The right side **has no δ** even though the left side is a function of δ.

**Audit.** The right side solves S₀(1 − α)^k = τ, which assumes trust itself decays geometrically. Eq. 1 with Eq. 9 gives something else: from w₀, under constant α and d = δ,

w_k = δ − (δ − w₀)(1 − α)^k, and S_k = exp(−w_k/K).

So S_k tends to the floor exp(−δ/K), not to 0. Three failures follow:

1. **Low δ.** If δ ≤ w\*, the weight never exceeds w\*. With δ = 1.0 < w\* = 1.0904, TtD is infinite, trust floors at 0.4316 > τ, and the right side is finite.
2. **Right side below 1.** TtD counts inclusively, so TtD ≥ 1. At S₀ = 0.94, τ = 0.4, α = 0.8, the right side is 0.531, so small ε is unsatisfiable by any mechanism. At α = 0.386 (the attack-round value), it's 1.75.
3. **Wrong trajectory.** At α = 0.386, S₀(1 − α) = 0.577, while Eq. 1 with Eq. 9 gives 0.364.

**Static claim.** T = 50, 100, 200, 400 gives TtD 9, 8, 6, 2 with fixed K = 31.5, and 4, 8, 16, 31 with K = 0.315·T. "Grows linearly" needs K ∝ history. Table 3's footnote suggests that scaling, but a single run has one K.

**Verdict.** AEWMA satisfying Eq. 6: **COUNTEREXAMPLE FOUND.** Static claim: **VALID WITH ADDITIONAL ASSUMPTIONS.**

**Prop. C1 (new, proven).** With constant α ∈ (0, 1), constant d = δ, fixed C_t ⊆ H, i ∉ C_t and w₀ < w\*: the attacker is flagged if and only if δ > w\*. Then TtD is the smallest k with (δ − w₀)(1 − α)^k < δ − w\*. *Proof:* the closed form above is increasing in k, with limit δ.

### 3.4 Property 2 and Eq. 7: volatility tolerance (p. 6)

**Statement.** FPR(γ) ≤ c/(1 + βγσ_normal) for some c > 0. "This ensures that FPR decreases inversely with volatility rather than increasing."

**Audit, part 1: vacuous on a bounded range.** With c = 1 + βγ_max·σ_normal, the bound is at least 1 for all γ ≤ γ_max, so **every mechanism satisfies it, including one that flags every honest node**. At Table 3 values on γ ∈ [1, 5], c = 1.26 is enough.

**Part 2: a bound doesn't imply a trend.** An upper bound can decrease while the quantity it bounds rises.

**Part 3: with fixed c and unbounded γ, the claim is false.** Take N = 2 with honest reports +s and −s, so σ = s and d = 2s. One round gives w = 2sα_base/(1 + βs), which tends to 2α_base/β = 1.6 > w\* = 1.09. For s ≥ 2.2 the two nodes conflict, one is the consensus set and the other is flagged. So FPR = 1/2 for every large s, while the bound tends to 0.

**Monte Carlo observation** (Gaussian honest reports, N = 20, no attackers, rounds 100–139, SD reading, θ = 3μ_d, 100 runs):

| γ | 1 | 5 | 10 | 20 | 50 | 100 | 1,000 | 10,000 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AEWMA raw β, FPR % | 0 | 0 | 44.75 | 97.30 | 97.25 | 97.35 | 97.50 | 97.45 |
| AEWMA normalized β, FPR % | 0 | 0 | 0 | 13.60 | 94.00 | 95.00 | 95.00 | 95.00 |
| Static, FPR % | 0 | 0 | 53.35 | 95.00 | 95.00 | 95.00 | 95.00 | 95.00 |

FPR rises with γ. The paper studies γ ≤ 5, where this setup shows 0% for all three. The journal's Fig. 4 also shows FPR not decreasing as γ rises (visual read).

**Eq. 5 mismatch.** Eq. 5 sets σ²_{tc} = γσ²_normal, so σ scales by √γ. Eq. 7 and Eq. 17 use γσ_normal. Sec. 7.1 says the SD scales by γ. These are recorded as A-03.

**Verdict.** The ∃c form: **INCOMPLETE OR UNSUPPORTED** (vacuous). "FPR decreases inversely": **COUNTEREXAMPLE FOUND.**

### 3.5 Property 3 and Eq. 8: self-healing (p. 6)

**Statement.** After a transient event, an honest node's trust recovers within ε of its pre-event value within a bounded number of rounds: |S_{t_end+R} − S_{t_start−1}| < ε.

Three things are tested separately.

**(a) Noise-free mean trajectory: holds.** See Prop. C3. With Table 3 values, E₀ = 2.9 and α = 0.8, recovery takes 4 rounds.

**(b) Per-node with Gaussian reports: no finite deterministic R exists.** *Proof:* for any fixed R, reports at round t_end + R have unbounded support, so with positive probability one report deviates enough to move that node's trust by more than ε. *Example:* one report at distance 4 at N = 3 gives α = 0.277 and moves trust by 0.56.

**(c) No-crash control: Monte Carlo observation** (N = 20, 200 runs, 16,000 node checks per row). With no event at all, the share of honest nodes whose trust is within 0.01 of its value k rounds earlier:

| k rounds later | 1 | 4 | 5 | 10 | 20 |
|---|---:|---:|---:|---:|---:|
| Raw β | 54.3% | 49.2% | 49.1% | 49.0% | 48.1% |
| Normalized β | 82.6% | 64.7% | 63.3% | 62.2% | 60.7% |

So under Eq. 8 at ε = 0.01, about half of raw-β nodes "fail to recover" with no crash having happened. **Any first-passage recovery figure needs this baseline beside it.**

**Verdict.** Per-node: **COUNTEREXAMPLE FOUND.** Mean trajectory: **VALID WITH ADDITIONAL ASSUMPTIONS.**

## 4. Convergence and detection

### 4.1 Theorem 1, Eqs. 14–15 (p. 9, Sec. 5.1)

**Statement.** For any pair (i, j) with a stationary disagreement distribution having mean μ_d and finite variance, lim E[w_{ij,t}] = μ_d.

**Needed but unstated:** α_t independent of d_t and of w_{t−1}, and Σ E[α_t] = ∞.

**Proof audit.** There are three gaps:

1. **The central step is invalid.** The proof takes expectations of Σ (weight_k)·d_{t−k} as if the weights were independent of d. α_t and d_t are functions of the **same round's reports**, and α_t is lower when reports are more dispersed.
2. **Eq. 15 omits the initial state.** Exactly: data weights + Π(1 − α_s) = 1. For α = 4/5, 1/2, 2/5, the data weights sum to 47/50, and the omitted weight is 3/50. It vanishes only if Π(1 − α_s) → 0.
3. **"α_t ≥ α_min > 0 for all t (as σ_t is finite and β is bounded)" doesn't follow.** Finite in each round isn't uniformly bounded. Gaussian reports have unbounded σ_t.

**Derivation.** If rounds are i.i.d., (α_t, d_t) is independent of w_{t−1}, so m_t = (1 − E[α])m_{t−1} + E[αd], and therefore

**lim E[w_t] = E[αd]/E[α] = μ_d + Cov(α, d)/E[α].**

**Counterexample 1 (exact fractions).** N = 2, x = ±d/2, so σ = d/2. d is 1 or 3 with probability 1/2 each; α_base = 4/5 and β = 1.

| Quantity | d = 1 | d = 3 | Combined |
|---|---|---|---|
| α | 8/15 | 8/25 | E[α] = 32/75 |
| α·d | 8/15 | 24/25 | E[αd] = 56/75 |

The limit is (56/75)/(32/75) = **7/4, while μ_d = 2**. Enumerating all 2¹² paths reproduces the recursion exactly at t = 12.

**Counterexample 2 (no uniform α_min).** N = 3; nodes 0 and 1 hold constant disagreement 1, and node 2 reports s² at round s. The pair is stationary, and α_s falls fast enough that Σα_s < ∞. w₀ = 0 gives w → **0.8316, not 1**, and the initial weight stays at 0.1684.

**Size of the effect, for honest pairs** (N = 2 by quadrature, others 2,000,000 seeded samples):

| N | 2 | 5 | 20 | 100 |
|---|---:|---:|---:|---:|
| Bias, raw β | −1.594% | −0.549% | −0.127% | −0.025% |
| Bias, normalized β | −17.667% | −5.917% | −1.307% | −0.253% |

So at N = 20 under calm honest reporting, the error is small. This is a proof failure with a small practical effect in that regime, not a large practical error.

**Prop. (conditional, proven; corrected under R6b-2).** Let α_t ∈ [0, 1] be independent of (d_t, w_{t−1}), let E[d_t] = μ for every t, and write a_s = E[α_s] and e_t = E[w_t] − μ. Then e_t = e₀ Π_{s≤t}(1 − a_s), and:

1. **Start already on target.** If e₀ = 0, then e_t = 0 for every t, whatever Σ a_s is.
2. **Divergence is sufficient.** If Σ a_s = ∞, then e_t → 0 from every start, because 1 − a ≤ e^{−a}.
3. **Divergence is necessary only with qualifiers.** If a_s < 1 for every s and e₀ ≠ 0, then e_t → 0 if and only if Σ a_s = ∞.
4. **The excluded case.** If a_s = 1 at some round, then α_s = 1 almost surely, and e_t = 0 from that round on with a finite sum.

*Proof of 3, necessity:* if Σ a_s < ∞, then a_s ≤ 1/2 for all s > s₀. On [0, 1/2], −ln(1 − a) ≤ (2 ln 2)a by convexity, so the tail of the product is positive. The first s₀ factors are positive because each a_s < 1. So the product has a positive limit, and e_t tends to a nonzero value. ∎

This withdraws the earlier wording, "tends to 0 if and only if Σ E[α_s] = ∞", which is false as an unqualified statement. *Exact witnesses:* a_s = 1/(s + 1)² gives product (t + 2)/(2(t + 1)) → 1/2, so w₀ = 5, μ = 2 leaves an error tending to 3/2, while w₀ = μ gives 0 at every t. a₁ = 1 with the same tail gives 0 from round 1. a_s = 1/(s + 1) gives product 1/(t + 1) → 0.

**Table 3 setting.** α_t ≤ α_base = 0.8, so a_s ≤ 0.8 and case 4 can't occur. This doesn't make the proposition apply to Eq. 11 in general, because α_t computed from the same reports as d_t isn't independent of d_t; that dependence is the Theorem 1 counterexample above.

For constant α, stationary variance is α/(2 − α)·Var(d) when d is uncorrelated, which supports the theorem's closing remark.

**Verdict.** As stated: **COUNTEREXAMPLE FOUND.** α_min step: **COUNTEREXAMPLE FOUND.** Conditional form: **VALID WITH ADDITIONAL ASSUMPTIONS.**

### 4.2 Theorem 2, Eq. 16 (p. 9, Sec. 5.1)

**Statement.** Under AEWMA with α_t ≥ α_min > 0, TtD for a whitewashing attack of magnitude δ satisfies TtD ≤ ⌈(−ln τ − w̄_pre/K) / ((δ − ε̄)·α_min/K)⌉, which equals ⌈(w\* − w̄_pre)/(α_min(δ − ε̄))⌉.

**Needed but unstated:** δ above a threshold, δ > ε̄, and C_t ⊆ H.

**Proof audit.** "The weight increases by at least α_min(δ − ε̄) per round" is **false**. The increment is α_t(d_t − w_{t−1}), which shrinks geometrically: at α = 0.5, δ = 3 it runs 1.5, 0.75, 0.375, 0.1875. The proof also ignores C_t.

**A stronger result: Eq. 16 is a lower bound in its own central case.** Take constant α = α_min and w̄_pre = ε̄ = w₀. Then w_k − w₀ = (δ − w₀)(1 − (1 − α)^k) ≤ (δ − w₀)·kα by Bernoulli's inequality. Crossing needs w_k > w\*, so **k > (w\* − w₀)/(α(δ − ε̄)), the expression inside Eq. 16's ceiling.** So TtD ≥ Eq. 16 always in this case, and it can only match by rounding.

**Grid check (w₀ = 0, 39,501 cases):** Eq. 16 is never above the true TtD. They are equal in 35,759 and Eq. 16 is **strictly below in 3,742**.

**Counterexamples:**

| Case | Setting | Eq. 16 | True TtD |
|---|---|---:|---:|
| Low δ | δ = 1.0, N = 5, 1 attacker, α = 0.571 | 2 | **never**, in 2,000 rounds; trust settles at 0.4316 |
| Near threshold | δ = 1.1, α = 0.8 | 2 | **3** |
| **Paper's δ, normalized β** | δ = 3, N = 20, \|A\| = 3, α = 0.0370 | 10 | **12** |
| Paper's δ, raw β (holds) | Same, α = 0.3862 | 1 | 1 |
| Capture | Below | finite | **never** |

**Capture example (honest majority, large δ).** N = 5, H = {0, 1, 2}, A = {3, 4}, θ = 1. Reports are (−2, 0, 2, 0, 0) for 30 rounds, then (−2, 0, 2, 10, 10). At round 31 the set is {3, 4}: honest degrees are 4 and attacker degrees are 3. The attacker average weight never exceeds 0.18, so attackers are **never flagged**, and all honest nodes are flagged by round 60. Honest disagreement of ±2 is large, and it violates condition (i) of Proposition 1, which is how this happens.

**Prop. C2 (new; proven, replaces Eq. 16; corrected under R6b-1).** Suppose that from the switch on: d_{ij,t} ≥ d′ on every edge from attacker i to H; C_t ⊆ H is nonempty, i ∉ C_t; α_min ≤ α_t ≤ 1 with α_min ∈ (0, 1); every such edge starts at or above w₀; and w₀ < w\* < d′. Let x = ln((d′ − w\*)/(d′ − w₀)) / ln(1 − α_min), so x > 0. Then the strict flag S_{i,t} < τ holds at every round t ≥

⌊x⌋ + 1.

*Proof:* let L_t = d′ − (d′ − w₀)(1 − α_min)^t, so L_t ≤ d′. If w_{t−1} ≥ L_{t−1}, then w_t = (1 − α_t)w_{t−1} + α_t d_t ≥ (1 − α_t)L_{t−1} + α_t d′ ≥ (1 − α_min)L_{t−1} + α_min d′ = L_t. The first inequality uses α_t ≤ 1; the second holds because L_{t−1} ≤ d′ and α_t ≥ α_min. So every edge to H stays at or above L_t, and any average over C_t ⊆ H does too. Now S < τ means w̄ > w\*, and L_t > w\* is (d′ − w₀)(1 − α_min)^t < d′ − w\*. Since ln(1 − α_min) < 0, that is t > x, and the smallest such integer is ⌊x⌋ + 1. L_t is increasing, so the flag persists while the assumptions hold. ∎

**Tightness.** With constant α = α_min, d = d′ and every edge starting at w₀, w_t = L_t, so the bound is the exact TtD.

**What was wrong.** This project first claimed ⌈x⌉ with "S ≤ τ", while a flag requires S < τ. The two differ only when x is an integer, and there ⌈x⌉ is one round too small. Example: w₀ = 0, d′ = 2w\*, α_min = 1/2 gives x = 1, w₁ = w\*, S₁ = τ with no flag, and w₂ = 3w\*/2, S₂ = τ^{3/2} < τ. So (old bound, true TtD) = (1, 2) and (corrected bound, true TtD) = (2, 2). The earlier remark that strict S < τ "may need one more round" didn't make the claimed bound true.

**Checked:**

- **Equality case:** exact rationals; IEEE floats at Table 3's K and τ, where S₁ is exactly 0.4; the full `model.simulate`; and the frozen core. All give no flag at round 1 and a flag at round 2.
- **Exact crossings:** 1,188 rational cases. The ⌈x⌉ form is too small in all 1,188. ⌊x⌋ + 1 equals the true constant-α TtD in all 1,188, with 0 violations across 3,564 varying-α and varying-report cases.
- **Original grid, now with the strict predicate:** 17,936 float cases, 0 violations. **This grid can't test the boundary**: it never lands on exact equality, so ⌈x⌉ also shows 0 violations on it. Its loop also treated w = w\* as detected, which is corrected. Its earlier "0 violations" was never evidence for the boundary case.

**Implementation.** `model.corrected_ttd_bound` tests the strict inequality in exact rational arithmetic on its inputs. Evaluating ⌊x⌋ + 1 directly in floats is unsafe: a rounded x such as 1.9999999999999998 returned the wrong integer in 340 of those 1,188 cases.

**Related checks for the same fault.** Prop. C1 was already strict. Eq. 18's ceiling in Prop. C3 stays valid at exact equality, because S_pre(1 − e^{−E/K}) < S_pre·E/K is itself strict. Four noise-free static TtD computations used a ceiling for a strict crossing and now use ⌊·⌋ + 1; their inputs aren't integer crossings, so **no printed value changed**. Under R6c-1, that helper now computes ⌊·⌋ + 1 by exact rational division on its inputs, because float division misrounds at some crossings (`PHASE6_R6C_CORRECTION.md`).

**Holding pre-attack length out.** "Independent of the pre-attack history length" holds when w̄_pre is stationary: TtD 1, 1, 1 after 10, 100, 10,000 honest rounds, noise-free. **VALID WITH ADDITIONAL ASSUMPTIONS.**

**Verdict.** As stated: **COUNTEREXAMPLE FOUND.** Prop. C2 is new and is not the published theorem.

### 4.3 "The adaptation does not open a new attack vector" (p. 2)

**Statement.** The paper says it adapts the method to an adversarial setting and "prove[s] that the adaptation itself does not open a new attack vector (Sect. 7.4, coordinated attacks)".

**Audit.** Sect. 7.4 is experimental and has no proof. Its coordinated attackers all use the same bias.

**Counterexample: volatility freeze.** Algorithm 1 computes σ_t from all reports, and the paper doesn't cap reports or exclude flagged nodes. N = 5, honest at 0, attacker at δ = 3, plus a sacrificial node at D:

| D | α_t | Attacker edge weight, round 40 | AEWMA flags the attacker at | Sacrificial node flagged at |
|---:|---:|---:|---:|---:|
| 0 | 0.3636 | 3.0000 | 1 | never (it's honest-like) |
| 10 | 0.1640 | 2.9977 | 3 | 1 |
| 100 | 0.0196 | 1.6435 | 23 | 1 |
| 10,000 | 0.0002 | 0.0239 | **not within 40** | 1 |

**Static flags the same attacker at round 10 on the same reports.** Under this attack, then, AEWMA detects later than static, which is specific to the adaptation. If D grows as 10,000t², then w_t ≤ δΣα_s ≤ 0.00099 for all t, against w\* = 1.09, so **detection never happens**.

**Limits.** The sacrificial node is flagged at once, and its stake loss depends on A-15. Removing flagged nodes from σ_t or capping reports would change this attack, and those mitigations were not examined. This also uses a capability the paper's experiments don't test.

**Verdict: COUNTEREXAMPLE FOUND**, and the claimed proof isn't in the paper.

## 5. Theorem 3, Eq. 17: FPR suppression (p. 9, Sec. 5.2)

**Statement.** During a flash crash with multiplier γ, FPR_AEWMA(γ) ≤ FPR_static · 1/(1 + βγσ_normal).

**Proof audit.** The proof fails at four points:

1. **Eq. 2 is not an EWMA with α = 1.** From w = 5, d = 2: EWMA with α = 1 gives 2, and Eq. 2 gives 7. The EWMA with α = 1 has no memory; Eq. 2 has infinite memory.
2. **FPR is not linear in the contribution.** It's a threshold-crossing probability. Scaling a per-round contribution doesn't scale that probability by the same factor.
3. **K is omitted.** The per-round effect on −ln S is α/K_AEWMA for AEWMA and 1/K_static for static. Their ratio is **20.13 at γ = 1 and 16.81 at γ = 5**. Per unit of disagreement, AEWMA reacts about 17–20 times more strongly here, the opposite direction from the claimed suppression.
4. **The steady state isn't considered.** AEWMA's w tends to the current disagreement, whereas the proof compares a single-round increment.

It also uses σ_t = γσ_normal, the SD reading, while Eq. 5 implies √γ.

**Deterministic counterexamples (Table 3 K, τ, α_base, β, no attackers, first round):**

| Reports | α_t | AEWMA node 2 trust | Static node 2 trust | FPR AEWMA | FPR static | Right side of Eq. 17 |
|---|---:|---:|---:|---:|---:|---:|
| (0, 0, 4) | 0.2772 | 0.3938 | 0.8807 | **1/3** | 0 | **0** |
| (0, 0, 40) | 0.0403 | 0.2581 | 0.2809 | **1/3** | 1/3 | **0.0168** |

The second row shows this isn't only a zero-comparator effect.

**Gaussian tested violation** (Sec. 3.4's table, no attackers):

| γ | AEWMA raw β, FPR % | Static, FPR % | Right side of Eq. 17, % | Holds? |
|---:|---:|---:|---:|---|
| 1, 5 | 0 | 0 | 0 | Yes, 0 = 0 |
| 10 | 44.75 | 53.35 | 35.1 | **No** |
| 20 | 97.30 | 95.00 | 46.6 | **No** |
| 1,000 | 97.50 | 95.00 | 1.8 | **No** |

**Three levels of evidence, kept separate:**

- **Invalid proof:** established above.
- **Universal claim false:** established by the deterministic counterexamples, since the theorem has no restriction that excludes them.
- **Tested violation in the paper's own range:** not found here without attackers at γ ≤ 5. Under the project's frozen assumptions, E5 has violations with attackers: raw β at N = 10 is 66% against static's 0% (project data, frozen θ). The journal's own Fig. 4 at 4× shows AEWMA above an apparently zero static bar (**visual read**), which would violate Eq. 17 in the paper's own results.

**This doesn't disprove the authors' reported 0.06% against 6.9%.** Those values satisfy Eq. 17: the raw-β factor at γ = 5 is 0.794, giving a limit of 5.48%. But the theorem doesn't explain them, because the observed ratio of 0.0087 is about 91 times smaller than that factor.

**Verdict: COUNTEREXAMPLE FOUND;** proof **INCOMPLETE OR UNSUPPORTED.** I found no general corrected form, because FPR depends on θ, K and C_t in ways the theorem doesn't capture.

## 6. Theorem 4, Eq. 18: trust recovery (p. 9–10, Sec. 5.2)

**Statement.** With E₀ = w̄_{i,t_end} − w̄_{i,pre}, trust recovers to within ε in R_recover ≤ ⌈ln(Kε/(S_{i,pre}E₀))/ln(1 − α_base)⌉ rounds. For α_base = 0.8, E₀ ≈ 2.9, K = 1.19, S_pre ≈ 0.94, ε = 0.01, the paper states 4 rounds, against measured 4.7 ± 0.8, "consistent with this prediction".

**Paper's example.** Kε/(S_pre·E₀) = 0.004365, ln gives −5.434, ln 0.2 = −1.609, ratio **3.376**, ceiling **4**. The exact first round within ε in the noise-free model is also 4. **The arithmetic is correct.**

**Domain restrictions:**

| Case | Result | Requirement |
|---|---|---|
| E₀ < 0 | Log of a negative number | E₀ > 0 |
| E₀ = 0 | Division by zero | E₀ > 0 |
| E₀ = 0.001 | Bound of −1 | Clip with max(0, ·) |
| α_base = 1 | ln 0 | α_base < 1 |
| α_base = 0 | Division by zero | α_base > 0 |

Eq. 9 allows α ∈ (0, 1], so α_base = 1 isn't excluded by the model. An E₀ < 0 node still recovers in the model (3 rounds at E₀ = −0.5), though Eq. 18 is undefined there.

**Proof audit.**

1. **"Once volatility normalizes, α_t → α_base" is false for σ_normal > 0.** Eq. 11 gives α_t → α_base/(1 + βσ_normal). The closing note calls the gap "marginal", but under the paper's own Eq. 12 normalization, **α is halved at baseline**.
2. **E_k = (1 − α)^k E₀ needs more:** post-event d̄_t exactly equal to w̄_pre, and C_t fixed. Changing C_t alone moves trust by 0.88 here with weights unchanged.
3. **The first-order expansion is harmless, indeed conservative.** For E > 0, 1 − e^{−y} < y gives a rigorous upper bound. This step of the proof can be repaired.

**Prop. C3 (new, proven).** Suppose E₀ > 0; α_t = α_r ∈ (0, 1) in recovery; C_t is fixed; and each post-event d̄_t = w̄_pre. Then for all k ≥ max(0, ⌈ln(Kε/(S_preE₀))/ln(1 − α_r)⌉), |S_k − S_pre| < ε.

*Proof:* E_k = (1 − α_r)^k E₀ > 0. So |S_k − S_pre| = S_pre(1 − e^{−E_k/K}) < S_pre·E_k/K. For k at or above the bound, (1 − α_r)^k ≤ Kε/(S_preE₀), so S_pre·E_k/K ≤ ε. ∎

**Checked:** 1,728 grid cases, 0 violations; exact recovery is earlier than the bound in 174.

**Counterexample to Eq. 18 as stated (noise-free, fixed set; the favourable case):**

| Setting | Applied α | Eq. 18 with α_base | True rounds |
|---|---:|---:|---:|
| Raw β = 1, σ = 0.052 | 0.7605 | 4 | 4 |
| **Normalized β\* = 1** | **0.4000** | **4** | **11** |
| Raw β = 1, σ = 0.5 | 0.5333 | 4 | **8** |

For the paper's example, 4 rounds holds only if βσ ≤ 0.0768.

**Monte Carlo observation** (crash rounds 75–85, N = 20, no attackers, 300 runs, θ = 3μ_d). E₀ is computed from mean trust, so it's approximate (Jensen):

| β | Reading | E₀ equivalent | Eq. 18, α_base | Eq. 18, applied α | Mean trajectory | Per-run first passage, mean ± SD |
|---|---|---:|---:|---:|---:|---:|
| Raw | Variance × 50 | 0.256 | 2 | 3 | 3 | 3.00 ± 1.15 |
| Raw | SD × 50 | 2.088 | 4 | 4 | 4 | 4.45 ± 1.01 |
| Normalized | Variance × 50 | 0.202 | 2 | 6 | 6 | 6.28 ± 1.54 |
| Normalized | SD × 50 | 0.443 | 3 | 7 | 7 | 7.62 ± 1.62 |

In all four, the mean trajectory matches Eq. 18 **with applied α**. With α_base it's too low in three of four. This supports Prop. C3 as a description of the mean trajectory, and it's an observation, not a proof.

**The paper's "consistent" claim.** A mean of 4.7 above an upper bound of 4 doesn't satisfy a per-run reading of the theorem. It fits only the "mean trajectory" reading in the proof, while the theorem itself says "an honest node". Measured first passage is also a different quantity from the bound, and it's affected by the Sec. 3.5 baseline.

**DERIVED, then HYPOTHESIS: E₀ ≈ 2.9.** 50·μ_d = 2.93. In the Monte Carlo, variance × 50 gives E₀ near 0.26, while raw β with SD × 50 gives about 2.09. So E₀ ≈ 2.9 looks closer to SD × 50 than to the "variance spikes by 50×" in Sect. 7.3. That fits the Phase 4 finding. It doesn't establish what the authors ran.

**Verdict.** As stated: **COUNTEREXAMPLE FOUND.** Prop. C3, new: **VALID WITH ADDITIONAL ASSUMPTIONS.** Finite-round noise remains outside it, per Sec. 3.5.

## 7. Proposition 1 and greedy guarantees (p. 8, Sec. 4.3)

**Statement.** Let H, A partition O with |H| > |A|. If (i) w < θ for all i, j ∈ H, and (ii) w ≥ θ for all i ∈ A, j ∈ H, then greedy minimum-degree returns C_t = H.

**Proof audit: correct.** Each honest vertex has degree exactly |A|, since (i) removes honest edges and (ii) forces all attacker edges. (The paper's "at most" is weaker than needed but true.) Each attacker has degree at least |H| > |A|. So the minimum-degree vertex is honest whatever the tie-break, and picking it removes all of A. What remains is H with no edges, and greedy selects all of it. ∎

**Beyond the statement.** Any independent set is a subset of H or of A, because every attacker–honest edge is present, so H is also the unique maximum, since |H| > |A|.

**Exhaustive check.** All labellings with |H| > |A| at N ≤ 8 and every attacker–attacker edge pattern: 917 cases, 0 failures. Membership was checked, not only size.

**Boundaries.** At |H| = |A| = 2 with attackers on the lowest indices, greedy returns A, so the strict inequality is necessary. Outside condition (i), see the capture example.

**Verdict: PROVEN AS STATED.**

**Downstream claim (p. 8): INCOMPLETE OR UNSUPPORTED.** "Condition (ii) is precisely the state that the AEWMA update drives the system toward: by Theorem 2 … outside that window, the separation condition holds and extraction is exact." This relies on Theorem 2, which fails, and doesn't address condition (i) under volatility. In the project's E5 audit, 338 runs have attackers-only sets (**PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED**).

**Caro–Wei: PROVEN AS STATED.** Let f(G) = Σ 1/(d(v) + 1). Pick a minimum-degree v and remove it with its neighbours. The d(v) + 1 removed vertices each have degree ≥ d(v), so together they contribute at most 1 to f. Surviving vertices only lose degree, so f of the rest is at least f(G) − 1. By induction, greedy picks at least f(G). AM–HM gives f(G) ≥ N/(Δ + 1). All labelled graphs to N = 7 (2,131,019 graphs across sizes): 0 failures, and greedy's output is always independent and maximal.

**(Δ + 2)/3: EMPIRICALLY CONSISTENT BUT NOT PROVEN here.** It is a cited external result [31], which I did not re-derive or audit. All labelled graphs with an edge to N = 7: 0 failures. At Δ = 0 the formula gives 2/3, which can't be a bound on a ratio of at least 1, so it needs Δ ≥ 1.

**Maximal is not maximum.** Definition 2 calls C_t "the largest group", while greedy gives maximal only. **Smallest labelled example (N = 6):** edges 0–2, 0–3, 0–4, 0–5, 1–4, 1–5, 2–3. Greedy picks 1, then 0, for size 2. {2, 4, 5} has size 3. Greedy falls below maximum in 471 labelled graphs at N = 6 and 37,825 at N = 7, and in none at N ≤ 5. The paper's 4,200-round audit and this project's A29 are N = 20 only and don't extend to other N.

## 8. Complexity (p. 2, p. 6, p. 8, p. 10, p. 14)

Four quantities stay separate: operation count, asymptotic class, measured time and gas.

| Claim | Location | Analysis | Verdict |
|---|---|---|---|
| Round is O(N²), 4,950 updates at N = 100 | p. 14 | The pair loop is exactly N(N − 1)/2; σ_t Θ(N); α_t O(1); graph Θ(N²); greedy below; trust O(N\|C_t\|) ≤ O(N²); median at most O(N log N). So Θ(N²) | **PROVEN AS STATED** |
| Greedy is O(N²) | p. 8 | True with maintained degree counts on an adjacency matrix: exactly 3N² counted operations on an empty graph and 2N² + N on a complete one, in this implementation. Recomputing degrees at each pick is O(N³) worst case | **VALID WITH ADDITIONAL ASSUMPTIONS** |
| Eq. 20: O(1) storage per edge | p. 14 | One stored number per edge, plus O(1) volatility state. **Whole network: N(N − 1)/2 numbers, Θ(N²).** Assumes fixed-width numbers | **PROVEN AS STATED**, per edge |
| "Cumulative requires O(t) storage" | p. 6 | Eq. 2 is a running sum: one number per edge. O(t) applies only to a variant that stores history, which Eq. 2 doesn't need | **COUNTEREXAMPLE FOUND** |
| Table 1: static O(N²) vs proposed O(1) | p. 2 | Compares a whole-network count with a per-edge count. On the same unit they're equal | **COUNTEREXAMPLE FOUND** (same row) |
| "Cumulative sums risk integer overflow" | p. 14 | uint256 at 18 decimals with disagreement 10⁶ per round overflows after about 10⁵³ rounds. Fixed-point precision wasn't examined | Not practical at those values |
| Table 2 per-operation "O(1)" for trust | p. 8 | O(1) given w̄ as an input, per Fig. 2. Computing w̄ is O(\|C_t\|) | Accepted with that reading |
| Gas values in Table 2 | p. 8 | Not executed. Phase 7 is deferred | **NOT VERIFIABLE** here |

**Phase 5's timing is unaffected.** The slope near 1 at N = 10–100 is an empirical fit, and neither establishes O(N) nor contradicts Θ(N²).

## 9. Arithmetic and internal consistency

**Stated arithmetic is all correct:** half-life −ln 2/ln 0.2 = 0.431; 0.8/2 = 0.4 at γ = 1 and 0.8/8 = 0.1 at γ = 7, under β\* = 1; 30 × 140 = 4,200; 190 × 12,350 = 2,346,500; 1/17 = 5.88%; 1/1,700 = 0.0588%; (8.5 − 1.7)/8.5 = 80%; (10.7 − 2)/10.7 = 81.3%; (6.9 − 0.06)/6.9 = 99.1%. Eq. 11's limits and Eq. 13's range [0, Stake) hold.

**Unresolved internal inconsistencies (NOT VERIFIABLE FROM THE PUBLISHED SPECIFICATION):**

| Topic | One place | Another place | Why it matters |
|---|---|---|---|
| γ | Eq. 5, variance | Sec. 7.1, SD; Eq. 7 and Eq. 17 use γσ | Factor √γ against γ |
| β | Sec. 4.1.1: α is 0.4 at baseline | Sec. 7.2: α is close to 0.8; Table 3: β = 1 | TtD 1 or 12 |
| α below 0.1 | Sec. 7.4: past 7σ_normal | Raw β = 1, σ = 0.052: past 134.6σ_noise | Only true under β\* |
| Storage | p. 6: static O(t) | Table 1: static O(N²) | Different and neither is needed |
| Eq. 13 incentive | "Expected cost exceed potential profit" | No profit model | Can't be evaluated |

## 10. What this means for Phases 1–5

**No Phase 1–5 result is modified.** Official tables, raw records and reports stand. The points below affect interpretation only.

1. **Failing to meet a theorem isn't by itself evidence of an implementation fault.** Normalized-β TtD above Eq. 16 is what a correct implementation should give. D1-type gaps can't be blamed on the code just because Theorem 2 predicted otherwise.
2. **Reproduced TtD follows from Eqs. 1, 9 and 11 directly.** Noise-free values, not fitted (Table 3 values, E6 design):

| \|A\| | α raw | α normalized | Formula raw / normalized / static | E6 official raw / normalized / static |
|---:|---:|---:|---:|---:|
| 3 | 0.3862 | 0.0370 | 1 / 12 / 8 | 1.00 / 12.03 / 8.04 |
| 5 | 0.3480 | 0.0308 | 2 / 14 / 8 | 1.78 / 14.96 / 8.04 |
| 7 | 0.3291 | 0.0281 | 2 / 16 / 8 | 2.00 / 16.00 / 8.03 |

   The exact crossing is α = 0.3508, which agrees with the "about 0.351" in earlier reports. |A| = 5 sits just below it, which fits the mixed raw value of 1.78. The normalized 14 against 14.96 isn't resolved here; a calibrated σ_normal and noise are candidates, and neither was fitted.
3. **Static's flat E6 TtD is what the formula predicts.** Under C_t = {0}, TtD doesn't depend on |A|. The paper's rise from 8.4 to 10.7 stays unexplained (A-27).
4. **FPR capture in E2, E4 and E5 is a Proposition 1 boundary case.** When condition (i) fails, its guarantee no longer applies. That's compatible with the audits, and it doesn't prove the N-dependent rule or the mechanism in every run.
5. **`UNDEFINED_ZERO_COMPARATOR` is consistent with Theorem 3's failure.** Where static FPR is 0, Eq. 17 forces AEWMA to 0, and several E5 cells aren't.
6. **Recovery comparisons need the no-crash baseline.** The Phase 4 cross-reading's closeness to 4.7, and this phase's 4.45 ± 1.01, depend on the SD × 50 reading and first-passage measure, and validate nothing about the authors' run.
7. **Scope.** The theorems being false as stated doesn't show the authors' experiments were wrong, and it doesn't turn this reproduction's mismatches into proof of error by the authors. Ground truth is synthetic and the work is simulation only.

## 11. Limitations and open concerns

**Limitations of this audit:**

- All evidence is project-generated. The R6 reviewer's spot checks are described in Sec. 1.
- Prop. C1–C3 and the conditional Theorem 1 are mine. R6 found errors in C2 and the conditional Theorem 1, both corrected in R6b; the corrections await final independent approval. C1 and C3 have been re-examined only by me for this fault.
- The READY transcript from the theory gate is a point-in-time attestation. At run time `require_theory_stage` checks only the approved stage and gate record; it doesn't rerun the 17 checks or revalidate frozen hashes.
- Monte Carlo uses θ = 3μ_d (A-04) and the frozen assumptions, 100–300 runs per setting, with no multiplicity adjustment. FPR above 90% at huge γ is consistent with a near-complete graph, and it's far outside the paper's γ range.
- Fig. 4's 4× bar is a visual read of a small mark.
- Exhaustive checks stop at N = 7 or 8. Grids are finite.
- The volatility-freeze attack wasn't run through the registered simulation, by design. Four counterexamples replay through frozen core functions, but no new cell was registered.

**Open mathematical concerns:**

1. Whether a general corrected form of Theorem 3 exists.
2. A probabilistic per-node recovery statement, to replace Property 3.
3. What report caps or flagged-node removal do to the volatility freeze.
4. Conditions on θ and noise that make Proposition 1's condition (i) hold, which the paper leaves open.
5. Whether the N-dependent degree rule can be turned into a theorem.
6. The (Δ + 2)/3 source wasn't audited.
7. Whether the normalized 14 vs 14.96 gap has a simple analytic explanation.

**Implementation concerns:** none found in the frozen engine. The frozen reference greedy recomputes degrees, so it isn't O(N²) in the worst case. That reference is used for validation, and the point concerns its running time, not its output.
