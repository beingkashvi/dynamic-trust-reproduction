# Graph degeneracy under cumulative Eq. 2 with a constant threshold

**Status:** DERIVED note, written in Phase 2 before any E1–E6 run, as requested by the Phase 1 review (section 3, item 5).

**Scope:** it describes a property of **our** combination, the literal cumulative Eq. 2 plus a constant conflict threshold θ (frozen assumption A-04, θ = 3·μ_d). The paper publishes no θ (Def. 2 only names "a dissimilarity threshold θ"). This note is therefore **not** a statement about the authors' unstated θ policy, and nothing here is used to infer it.

## 1. Claim

Under literal cumulative Eq. 2, any constant θ < ∞ is eventually crossed by every pair, almost surely. After that the conflict graph is complete in every later round, and greedy minimum-degree extraction (Sec. 4.3, lowest index on ties) returns the single node 0.

## 2. Proof sketch

1. **Increments.** For a pair (i, j), the static weight is w_ij,t = Σ_{s=0}^{t} d_ij,s with d_ij,s = |x_i,s − x_j,s| ≥ 0. Under the journal report model (Sec. 7.1, A-10, A-32), each d is one of:
   - **Honest pair:** d = σ_s·|z_i,s − z_j,s|, with z i.i.d. N(0, 1) from the honest-noise stream and σ_s = σ_noise × (volatility factor ≥ 1).
   - **Attacker–honest pair:** d = |δ − σ_s z_j,s|.
   - **Two attackers sending exact y + δ:** d = 0.
2. **Positive mean.** For an honest pair, E[d_s] ≥ μ_d = 2σ_noise/√π > 0 in every round, because a volatility factor ≥ 1 only scales |z_i − z_j| up. The d_s are independent across rounds (independent draws each round), with bounded variance.
3. **Divergence.** By the strong law of large numbers (Kolmogorov's version for independent, non-identically distributed terms with bounded variance), w_ij,t / (t + 1) ≥ μ_d − o(1) eventually, almost surely. So w_ij,t → ∞ almost surely.
4. **First passage.** For any constant θ, the first-passage time τ_ij = inf{t : w_ij,t ≥ θ} is finite almost surely. Because d ≥ 0, w is nondecreasing, so the pair stays above θ for every t ≥ τ_ij.
5. **Pairs involving attackers.** Before the switch these are honest pairs. After it, the increments of an attacker–honest pair have mean ≥ δ − σ_s·E|z| > 0 for the published δ = 3.0. Only pairs of two attackers can stop growing, and those pairs already crossed θ during the honest phase if τ_ij < first_malicious_round.
6. **Complete graph.** With finitely many pairs, T* = max_ij τ_ij < ∞ almost surely. From T* on, every pair is a conflict edge (Def. 2: edge iff w ≥ θ), so the graph is complete.
7. **Greedy on the complete graph.** Every vertex has degree N − 1, so the lowest index wins: node 0 is selected and all its neighbours (everyone else) are removed. C_t = {0}.

**Caveat.** If the two-attacker pairs are still below θ when the attack starts, they never cross, because their increments are 0. The graph is then complete except for edges among attackers. In the primary design every pair, attackers included, crosses θ during the 100 honest rounds, as observed in the Phase 1 diagnostic.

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
