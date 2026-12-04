# Graph degeneracy under cumulative Eq. 2 with a constant threshold

**Status:** DERIVED note, written in Phase 2 before any E1–E6 run, as requested by the Phase 1 review (section 3, item 5).

**Scope:** it describes a property of **our** combination, the literal cumulative Eq. 2 plus a constant conflict threshold θ (frozen assumption A-04, θ = 3·μ_d). The paper publishes no θ (Def. 2 only names "a dissimilarity threshold θ"). This note is therefore **not** a statement about the authors' unstated θ policy, and nothing here is used to infer it.

## 1. Claims

**Revision F2b.** The F2 version claimed that every pair crosses any constant θ almost surely. That is not true of the whitewashing model, as independent review R2 pointed out (finding R2-4). The F2 text is archived unchanged at `archive/GRAPH_DEGENERACY_NOTE_F2.md`. θ, the engine and the experiments are not affected.

Static weights are cumulative: w_ij,t = Σ_{s=0}^{t} d_ij,s with d_ij,s = |x_i,s − x_j,s| ≥ 0, so w never decreases.

- **Claim A (pairs that keep disagreeing).** Take a pair whose reports keep independent noise in every round: both nodes honest indefinitely, or an honest node and an attacker. Any constant θ < ∞ is crossed by that pair almost surely as t → ∞, and the pair stays above θ afterwards.
- **Claim B (whole graph, indefinitely honest reports).** If **every** pair is a Claim A pair (attacker states `none` and `dormant`, or attackers with `attack_noise = honest_noise`), the conflict graph is almost surely complete from some finite round T* on. This is a statement about t → ∞. It does not promise completeness within T = 140.
- **Claim C (finite honest prefix followed by identical attack reports).** In the primary whitewashing design, attackers send exactly y_t + δ from the first malicious round F, so two attackers have d = 0 from then on. Their mutual weight stops at w_ij,F−1. Therefore:
  - **If** every pair has crossed θ before round F, the graph is complete from then on, and stays complete.
  - **Otherwise** an attacker pair below θ at round F never crosses it, and the graph stays incomplete among those attackers, however long the run. Eventual completeness has **no probability-one guarantee** in this model.
- **Claim D (greedy on the complete graph).** On a complete graph every vertex has degree N − 1, so the lowest index wins and C_t = {0} (Sec. 4.3).

## 2. Proof sketch

1. **Increments** under the journal report model (Sec. 7.1, A-10, A-32):
   - **Honest pair:** d = σ_s·|z_i,s − z_j,s|, with z i.i.d. N(0, 1) and σ_s = σ_noise × (volatility factor ≥ 1).
   - **Attacker–honest pair after F:** d = |δ − σ_s z_j,s|.
   - **Two attackers sending exact y + δ after F:** d = 0.
2. **Positive means.**
   - For an honest pair, E[d_s] ≥ μ_d = 2σ_noise/√π > 0 in every round, because a volatility factor ≥ 1 only scales |z_i − z_j| up.
   - For an attacker–honest pair, E[d_s] ≥ |E[δ − σ_s z_j,s]| = δ > 0 by Jensen's inequality.
   - In both cases the d_s are independent across rounds, with variances bounded over any registered schedule.
3. **Claim A.** By Kolmogorov's strong law for independent, non-identically distributed terms with bounded variance, w_ij,t / (t + 1) ≥ μ_d − o(1) eventually, almost surely. So w_ij,t → ∞, and τ_ij = inf{t : w_ij,t ≥ θ} is finite almost surely. Because d ≥ 0, the pair stays above θ for all t ≥ τ_ij.
4. **Claim B.** With finitely many pairs, T* = max_ij τ_ij < ∞ almost surely.
5. **Claim C.** For two attackers, w_ij,t = w_ij,F−1 for all t ≥ F. Whether the pair is ever an edge is decided by the F honest rounds alone, and the event w_ij,F−1 < θ has positive probability because the F increments can all be small.

**How likely the exception is (DERIVED; arithmetic in `logs/phase2_r2_validation.txt`).** Take F = 100 honest rounds.

| θ | Chance one attacker pair is still below θ at the switch | Reading |
|---|---|---|
| Primary θ = 0.17426 (≤ 3 × the true mean disagreement 0.05868) | ≤ 2.6 × 10⁻²¹ | Staying below θ needs at most 2 of 100 increments ≥ the mean, and P(d ≥ mean) = 0.4249, giving a binomial tail. Positive but negligible |
| K-scaled θ = 4.613 (DIAGNOSTIC) | ≈ 0.23% per pair (normal approximation: w mean 5.87, SD 0.44), or about 0.7% of runs with 3 attackers | **Not negligible**, so this diagnostic can leave attacker pairs without an edge |

**What greedy does in the exception (DERIVED).** Suppose only attacker pairs lack edges. Those attackers then have the minimum degree, so greedy selects the lowest-index such attacker and removes every honest node, and C_t consists of attackers. This is why the graph columns report attackers in C_t and singleton identities instead of assuming C_t = {0}.

## 3. Size of the effect at the frozen settings (DERIVED, approximate)

| Quantity | Value |
|---|---|
| μ_d (calibrated, N = 20) | 0.05809 |
| θ = 3μ_d (shared, primary assumption) | 0.17426; mean first passage of one honest pair ≈ θ/μ_d ≈ 3 rounds; complete graph needs the slowest of 190 pairs |
| K-scaled θ (diagnostic) = θ·31.5/1.19 | 4.613; mean first passage ≈ 79 rounds |
| Elapsed-rounds-scaled θ(t) = θ·(t + 1) (diagnostic) | Equivalent to thresholding the time average; for honest pairs the average tends to μ_d < 3μ_d, so honest edges vanish almost surely and the graph does **not** degenerate |
| AEWMA | Weights are an exponentially weighted average, not a sum; they stay O(μ_d) for honest pairs, so honest edges stay rare (sparse graph) |

This matches the Phase 1 pre-attack diagnostic, which is kept unchanged as provenance (`results/published/phase1_diagnostics/`):

- **Shared θ:** density ≥ 0.99 by round 6–8 and C_t = {0} at round 99, in all 5 seeds.
- **K-scaled θ:** complete by round 91–98.
- **Elapsed-rounds-scaled θ and AEWMA:** never degenerate.

## 4. Consequences for the static comparator (literal Eq. 1)

- **Node 0's trust.** With C_t = {0}, node 0's average is w_00/1 = 0, so S_0 = 1 in every round. Node 0 can never be flagged by Eq. 1, whatever it reports.
- **Everyone else's trust.** For every other node, w̄_i = w_i0: trust is measured against node 0 alone, so it carries the variance of one pair instead of an average over C_t.
- **Consensus.** ŷ_t = x_0,t, the report of node 0.

## 5. Low-ID stress protocol (A-28, preregistered)

`identity_policy = lowest` puts the attackers at nodes 0, 1, 2. The cells are already in the registry, with paired seeds and original labels and tie-breaking:

- E1 × 3 methods;
- the E2 primary cell × 6 method/reading variants × 5 γ;
- E6 × 3 counts × 3 methods.

**DERIVED expectation for the static comparator, recorded before any run:**

- **Before the attack:** node 0 is in C_t alone from about round 8.
- **From round 100:**
  - Node 0 (an attacker) keeps S = 1. The consensus is y_t + δ.
  - Each honest node's w_i0 grows by about δ = 3 per round from about 5.8. It passes K_static·ln(1/τ) ≈ 28.86 after about 8 rounds, so every honest node would be flagged around round 107.
  - Attackers 1 and 2 add 0 per round against node 0 (identical reports), so they would never be flagged.
- **Net effect:** if this expectation holds, the static comparator inverts: honest FPR near 100%, attacker detection near 0%.

This is a consequence of the A-04 assumption plus the published tie-break, **not** a finding about the paper. It will be reported as the stress case it is, beside every static headline.

## 6. Mandatory reporting (Phase 3 onward)

Every static (and AEWMA) headline table carries, or links, these columns per cell:

- `baseline_graph_degenerate_runs` (out of the defined runs);
- the mean fraction of rounds with a complete graph;
- the mean fraction of rounds with \|C_t\| = 1;
- singleton identities with run counts;
- `node0_designated_runs`;
- singleton-attacker rounds;
- attacker-in-MIS rounds after the switch;
- baseline honest flags;
- attacker pre-switch flags (any, and in the last honest round).

`experiments/published/summarize.py` writes these in `<experiment>_graph_degeneracy.csv`. The θ diagnostics are shown separately, labelled **DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION**, and never substitute for the shared-θ primary result.
