# Dynamic Trust Decay: full implementation report

**Paper:** Nedal Ababneh, Khaled Almi'ani, Ammar Kamal Abasi and Vikram Kumar, *"Dynamic Trust Decay: Adaptive Profiling Mechanism for Blockchain Oracles"*, Research Square preprint v1, 26 March 2026, DOI [10.21203/rs.3.rs-9152119/v1](https://doi.org/10.21203/rs.3.rs-9152119/v1).

**Implementation:** this repository, written by Kashvi Gupta (B.Tech CSE, MNIT Jaipur) as the baseline for VAD-Trust, Phases 1–6 (October 2026). It was written from the paper's equations, not from the authors' code.

**Page numbers** below are the preprint's printed page numbers.

---

## 1. Summary

Everything in the paper that can be simulated is implemented and tested:

- **the mechanism:** Eqs. 1, 2 and 9–12, Definitions 1–3 and all 11 lines of Algorithm 1
- **all six experiments,** with the paper's run counts
- **every formal claim** (Definition 4, Properties 1–3, Theorems 1–4, Eqs. 3–8 and 13–17), evaluated by an executable check

What is **not** implemented is the blockchain side:

- the Solidity contract
- the gas-cost measurements (Table 2)
- on-chain execution
- the historical ETH/USD price feed

These were excluded on purpose, because the project is a simulation study (Section 7 gives the reasons).

| | Count |
|---|---|
| Paper elements tracked | 54 |
| Implemented, with tests | 25 |
| Formal claims checked (supported / with extra assumptions / counterexample / under-specified) | 13 |
| Experiments and figures reproduced from code | 9 |
| Self-contradictory points, with the choice recorded | 1 |
| Out of scope (blockchain side) | 5 |
| Extensions beyond the paper | 1 (the IoT evaluation) |

**Headline results under the literal equations:**

| Paper claim | Paper | Ours | Verdict |
|---|---|---|---|
| AEWMA detects whitewashing faster than static | 1.7 vs 9.0 rounds (81% faster) | 1.0 vs 6.6 rounds (85% faster) | direction holds; the exact numbers do not |
| AEWMA has far fewer false positives at 5× volatility | 0.4% vs 7.1% | 0% vs 0% (literal reading of γ); 87% vs 0% (prose reading) | **not reproduced** under any reading |
| AEWMA recovers from a flash crash in 3–5 rounds; static never recovers | 3–5 rounds; static stuck at about 0.78 | 3–4 rounds; static never recovers (ends at 0.59–0.85) | holds |
| Theorems 1–4 | proved | Theorem 2 fails below a detection floor; Theorems 1 and 4 need assumptions the paper does not state; Theorem 3 depends on the reading of γ | **partly** |

---

## 2. How to read this report

| Status | Meaning |
|---|---|
| **IMPLEMENTED** | code exists and is tested against hand calculations or an independent reference |
| **CHECKED** | a formal statement (theorem, property, bound) is evaluated by code against simulation runs. The suffix gives the verdict: *holds*, *holds with added assumptions*, *counterexample*, or *under-specified* |
| **REPRODUCED** | a paper experiment is rerun from code. The suffix says how our numbers compare: *matches*, *different level* (same direction, different value), *reading-dependent* (the result flips with an interpretation choice) |
| **AMBIGUOUS** | the paper contradicts itself; the choice we made is recorded |
| **NOT IMPLEMENTED / OUT OF SCOPE** | deliberately left out, with the reason |
| **EXTENSION** | work beyond what the paper describes |

### Interpretation profiles

Where the paper can be read in more than one way, every run uses one named **profile** (`dtd/config.py`):

| Profile | What it is |
|---|---|
| `paper_literal` (**primary**) | the equations exactly as written: exact maximum independent set, Eq. 1 averaged over \|C_t\|, raw Eq. 2 sums, volatility γ applied to the variance (Eq. 5) |
| `paper_prose_gamma` | the same, but γ multiplies the standard deviation, as the Sec. 7.1 prose says |
| `historical_v1` | the frozen Phase 1–5 baseline (`baseline-v1`): greedy MIS, self-excluded average, time-averaged static weights, γ on the std |

### Two static comparators

The paper's static baseline is reported two ways, always side by side:

- **Track A (literal Eq. 2):** raw cumulative sums.
- **Track B (time-averaged):** sums divided by the number of rounds. This is **not** literal, and is labelled that way everywhere.

---

## 3. What the paper claims

The paper (p. 2) lists four contributions:

1. **Formalizes "Reputation Inertia":** cumulative trust lets an honest-looking node build a buffer that hides a later attack (whitewashing), while static models also misread market volatility as misbehaviour.
2. **Proposes Dynamic Trust Decay:** an Adaptive EWMA in which the learning rate α_t falls when network volatility σ_t rises.
3. **Provides a Solidity smart contract** showing on-chain feasibility with O(1) storage per edge.
4. **Validates the method with 100-run Monte Carlo simulations:** 81% faster detection (9.0 → 1.7 rounds) and a near-zero false-positive rate at 5× volatility (0.4% vs 7.1%).

| Contribution | Status in this project |
|---|---|
| 1. Reputation Inertia | **CHECKED.** Implemented and tested. Definition 4's 1/t law holds only for time-averaged weights (Section 4.2) |
| 2. AEWMA mechanism | **IMPLEMENTED** in full |
| 3. Solidity contract | **OUT OF SCOPE** (Section 7) |
| 4. Simulation results | **REPRODUCED.** Detection and recovery hold; the FPR result does not (Section 6) |

---

## 4. Section-by-section coverage

### 4.1 Sections 1–2: Introduction and related work (pp. 1–5)

| Element | Status | Notes |
|---|---|---|
| Literature review, the oracle problem, DeFi attack context | not applicable | descriptive text, nothing to implement |
| Table 1: comparison of voting, static graph and Dynamic Trust Decay | **partly checked** | <ul><li>"Volatility awareness (α-scaling)": implemented.</li><li>"Storage O(1) (recursive)" vs "O(N²)" for static: checked. AEWMA stores 1 number per edge; so does a running sum for static (Section 4.4).</li><li>Sybil resistance and on-chain columns: not testable in simulation.</li></ul> |
| The voting/median baseline in Table 1 | **EXTENSION** | `benchmark/methods/median_only.py` (consensus = median, no trust), used as a demo comparator on IoT data |

### 4.2 Section 3.1: system model (pp. 5–7)

| Element | Paper (page) | Status | Where | What we found |
|---|---|---|---|---|
| **Definition 1:** weighted undirected graph of oracles | p. 6 | **IMPLEMENTED** | `dtd/core.py`; test `tests/test_graph_spec.py` | weights are checked to stay finite, nonnegative and symmetric, with a zero diagonal, after every round in both engines |
| **Definition 2:** consensus set C_t = **Maximum** Independent Set of the conflict graph (w_ij ≥ θ = conflict) | p. 6 | **IMPLEMENTED** | `dtd/mis.py` `exact_mis_search`; test `tests/test_graph_spec.py` | <ul><li>Exact solver (branch and bound); ties go to the lexicographically smallest node list.</li><li>Agrees with brute force on 400 random graphs and on all 1,024 five-node graphs.</li><li>Certified optimal in every round of about 30,000 synthetic runs and every IoT run.</li><li>The greedy heuristic in baseline-v1 is only *maximal*: on the audit graph it picks 3 nodes where 4 are possible.</li></ul> |
| **Definition 3 / Eq. 1:** S_i,t = exp(−w̄_i,t / K), w̄ = (1/\|C_t\|) Σ_{j∈C_t} w_ij | p. 6 | **IMPLEMENTED** | `dtd/core.py` `average_weights_literal`; tests `tests/test_trust_spec.py`, `tests/test_algorithm_round.py` | <ul><li>Literal denominator \|C_t\| with self-weight 0: a node with two consensus edges of weight K gets exp(−2/3), as hand-calculated.</li><li>An empty C_t (only possible when every node is absent or removed) leaves trust undefined; it is held, and nobody is flagged.</li><li>baseline-v1's variant (exclude self, fall back to all nodes) is kept as an alternative.</li></ul> |
| **Eq. 2:** static cumulative update w_t = w_{t−1} + \|x_i − x_j\| | p. 7 | **IMPLEMENTED** | `dtd/core.py` `update_static_sums`; test `tests/test_trust_spec.py` | used literally (track A) for both the conflict graph and Eq. 1. With a fixed K, raw sums grow without limit, every pair conflicts within a few rounds, the consensus set shrinks to 1 node, and **95% of honest nodes are flagged even in calm conditions**. This is what the equations say |
| **Definition 4 / Eq. 3:** Reputation Inertia, ΔS/S ≈ Δ/(t·μ_d·K) ∝ 1/t | p. 7 | **CHECKED: counterexample** | `theory/checks.py` `eq3_rows`; test `tests/test_theory_checks.py` | <ul><li>Under Eqs. 1–2 as written, one deviation changes trust by exp(−Δ/K) whatever the history length t.</li><li>Measured log-trust drop: 14.4 at t = 10 and 14.4 at t = 400. No 1/t effect.</li><li>The 1/t law holds only for time-averaged weights: 1.30 at t = 10, 0.034 at t = 400.</li><li>Eq. 3 is not dimensionless (units of 1/value).</li></ul> |
| Fig. 1: system architecture (off-chain nodes, on-chain contract and trust registry) | p. 6 | **OUT OF SCOPE** (on-chain part) | – | the off-chain computation is fully simulated |
| Fig. 2: sequence diagram (trust computed *before* the MIS) | p. 7 | **AMBIGUOUS** | narrative.md P6-10 | Algorithm 1 extracts the MIS first, and Eq. 1 needs C_t to compute trust. We follow Algorithm 1 |

### 4.3 Section 3.2: threat model and security properties (pp. 8–9)

| Element | Paper (page) | Status | Where | What we found |
|---|---|---|---|---|
| Honest majority \|H\| > \|A\| | p. 8 | **IMPLEMENTED** | `dtd/config.py` `attacker_ids` | attackers are the last \|A\| node ids; up to 7 of 20 in E6 |
| Whitewashing (sleeper) attack: honest until T_switch, then reports y_t + δ | p. 8 | **IMPLEMENTED** | `dtd/simulation.py` `generate_reports`; test `tests/test_trust_spec.py` | round 99 honest, round 100 attacking (rounds start at 0). δ is not given; we use δ = 3 plus a sweep (0.1–3.0) |
| **Eq. 4:** static detection delay Δ_d ≥ ⌈w_adv / (δ − ε̄)⌉ | p. 8 | **CHECKED: holds with added assumptions** | `results/theory/eq4_static_lower_bound.csv` | <ul><li>Holds for time-averaged static at every history length (0 of 450 attackers below it).</li><li>Very loose: bound 1–3.6 rounds, actual delay 2–25 rounds.</li><li>Contains no τ or K, so it cannot produce the paper's 9.0.</li><li>Fails under literal Eq. 2, where the attacker is already flagged before the switch.</li></ul> |
| Flash crash scenario | p. 8 | **IMPLEMENTED** | `experiments/v2/paper_experiments.py` `run_e3` | no attackers; volatility spike in rounds 75–85 |
| **Eq. 5:** σ²_crash = γ·σ²_normal (γ multiplies the **variance**) | p. 8 | **IMPLEMENTED** (and **AMBIGUOUS**) | `dtd/simulation.py` `gamma_factor`; test `tests/test_theory_checks.py` | <ul><li>Variance reading: the measured variance ratio is exactly γ.</li><li>Sec. 7.1 says the *standard deviation* increases by γ, so the two disagree.</li><li>Both readings run as separate profiles, and they lead to opposite FPR conclusions.</li></ul> |
| **Property 1 / Eq. 6:** responsiveness, TtD ≤ ln(τ/S_t0)/ln(1−α_t) + ε | p. 8 | **CHECKED: counterexample** | `results/theory/theorem2_property1_summary.csv` | <ul><li>The bound has no δ in it, so it cannot hold for small attacks.</li><li>δ = 0.1: never detected (100% violated).</li><li>With ε = 0, even 1-round detection exceeds the bound at δ = 0.3–1.0 (bound 0.6–0.9 rounds).</li><li>Holds for δ = 3, and with ε = 1 for δ ≥ 0.3. ε is never specified.</li></ul> |
| **Property 2 / Eq. 7:** volatility tolerance, FPR(γ) ≤ c/(1 + β·γ·σ_normal) for *some* c > 0 | p. 9 | **CHECKED: under-specified** | `results/theory/property2_volatility_tolerance.csv` | <ul><li>Because c is existential, a large enough c always works, so the inequality says nothing as written.</li><li>The stated intent ("FPR decreases with volatility") holds trivially under the literal reading (FPR is 0 everywhere).</li><li>It is contradicted under the prose reading: AEWMA FPR rises from 0% to 87%.</li></ul> |
| **Property 3 / Eq. 8:** self-healing, \|S_i,t_end+R − S_i,t_start−1\| < ε per node | p. 9 | **CHECKED: counterexample** | `results/theory/property3_theorem4_summary.csv` | <ul><li>Each honest node compared with its own trust before the crash, with ε = 0.01.</li><li>Only 39% of nodes are within ε after 3 rounds (literal reading), and 9% (prose).</li><li>Even with **no crash**, only 55% are: per-round noise in trust is larger than 0.01.</li></ul> |

### 4.4 Section 4: the proposed method (pp. 9–11)

| Element | Paper (page) | Status | Where | Notes |
|---|---|---|---|---|
| **Eq. 9:** AEWMA w_t = (1 − α_t)·w_{t−1} + α_t·\|x_i − x_j\| | p. 9 | **IMPLEMENTED** | `dtd/core.py` `update_aewma_weights`; tests `tests/test_core.py`, `tests/test_algorithm_round.py`, `tests/test_phase4_engine.py` | initial weights 0; a fast version and a loop reference agree bit for bit |
| **Eq. 10:** σ_t = population standard deviation of the round's reports | p. 10 | **IMPLEMENTED** | `dtd/core.py` `compute_volatility`; test `tests/test_algorithm_round.py` | divides by N (ddof = 0), checked on [1, 3] → 1. Computed over the nodes taking part in the round |
| **Eq. 11:** α_t = α_base / (1 + β·σ_t) | p. 10 | **IMPLEMENTED** | `dtd/core.py` `compute_alpha`; tests | raw σ (literal). A normalized σ (σ/σ_calm) is kept as an ablation because the paper's text implies it in places (Section 5) |
| Half-life τ½ = −ln 2 / ln(1 − α) (0.43 rounds at α = 0.8) | pp. 9–10 | **CHECKED: holds** | `results/theory/halflife.csv` | 0.4307 rounds; formula and numerical decay agree to 1e-15 |
| "Recursive update needs O(1) storage; cumulative needs O(t)" | p. 9 | **CHECKED: partly** | `results/theory/complexity.csv` | AEWMA: 1 number per edge, independent of t (holds). But the Eq. 2 running sum is also 1 number per edge, so the O(t) claim for static is wrong |
| "α ≈ α_base when calm; α → 0 under high volatility" | p. 10 | **IMPLEMENTED** | traces in `results/v2/*/traces/` | calm α ≈ 0.78. At 5× with raw σ, α only falls to 0.77, because σ in raw units is small |
| **Eq. 12:** Penalty = Stake × (1 − e^(−λ·w̄)) when S < τ | p. 10 | **IMPLEMENTED** | `dtd/core.py` `compute_penalty`; test `tests/test_algorithm_round.py` | <ul><li>Strict S < τ (tested: equality does not slash).</li><li>Slashed again every flagged round, using the current stake.</li><li>λ and the initial stake are not given: we use λ = 1/K and stake = 1, with a λ sweep.</li></ul> |
| **Algorithm 1**, line 1: network mean | p. 11 | **IMPLEMENTED** | inside `compute_volatility` | |
| line 2: standard deviation | p. 11 | **IMPLEMENTED** | `compute_volatility` | |
| line 3: α_t | p. 11 | **IMPLEMENTED** | `compute_alpha` | |
| lines 4–7: update every pair | p. 11 | **IMPLEMENTED** | `update_aewma_weights` | vectorized, with a loop reference |
| line 8: C_t ← MIS(G_t) | p. 11 | **IMPLEMENTED** | `dtd/simulation.py` `consensus_selection` | uses this round's updated weights (tested) |
| line 9: trust for **all** nodes | p. 11 | **IMPLEMENTED** | `core.trust_averages` | uses the new weights and the new C_t (tested) |
| line 10: slash nodes with S < τ | p. 11 | **IMPLEMENTED** | `run_engine` | nodes are slashed, not removed (removal is an optional switch) |
| line 11: consensus ŷ_t = median of C_t's reports | p. 11 | **IMPLEMENTED** | `core.consensus_value` | an even-sized set takes the average of the middle two (tested) |
| Whole round, end to end | – | **IMPLEMENTED** | `tests/test_algorithm_round.py` | an independent pure-Python oracle reproduces every value of two rounds exactly: σ, α, weights, C_t, trust, flags, stake and median |

### 4.5 Section 5: theoretical analysis (pp. 10–12)

Full tables are in [THEORY_VALIDATION.md](THEORY_VALIDATION.md).

| Element | Paper (page) | Status | What we found |
|---|---|---|---|
| **Theorem 1 / Eq. 13:** E[w_ij,t] → μ_d (mean disagreement) | p. 11 | **CHECKED: holds with added assumptions** | <ul><li>Holds for constant α.</li><li>With adaptive α, α_t is computed from the same reports as the disagreement, so the weight converges to E[α·d]/E[α], not μ_d.</li><li>In a stationary noise mixture this is **35% below μ_d** (1.29 vs 1.97).</li><li>The proof also assumes α_t ≥ α_min > 0 always, which Gaussian reports cannot guarantee.</li></ul> |
| **Eq. 14:** unrolled AEWMA, coefficients summing to 1 | p. 11 | **CHECKED: holds with added assumptions** | exact (to 1e-16) once the initial-weight term Π(1 − α)·w₀ is included. At finite t the coefficients sum to less than 1 (0.58 after 1 round) |
| **Theorem 2 / Eq. 15:** TtD ≤ ⌈(−ln τ − w̄_pre/K) / ((δ − ε̄)·α_min/K)⌉ | p. 11 | **CHECKED: counterexample** | <ul><li>At δ = 0.1 the bound says 3.1 rounds, but **0 of 300 attackers are flagged in 40 rounds**; their trust settles at about 0.62 > τ.</li><li>The proof assumes the weight grows by α·δ every round. In reality the EWMA levels off at about δ.</li><li>Missing precondition: δ − ε̄ > K·ln(1/τ). Above that floor the bound holds in 98–100% of cases.</li><li>Kept as a permanent test (`tests/test_theorem2_counterexample.py`).</li></ul> |
| **Theorem 3 / Eq. 16:** FPR_AEWMA ≤ FPR_static / (1 + β·γ·σ_normal) | p. 12 | **CHECKED: counterexample (reading-dependent)** | <ul><li>Literal reading: holds trivially, because AEWMA's FPR is 0.</li><li>Prose reading, against time-averaged static: violated at γ = 3, 4 and 5, where AEWMA flags 2–87% of honest nodes and static flags 0%.</li><li>Proof flaw: damping the weights by α does not bound the probability of crossing a threshold by the same factor.</li></ul> |
| **Theorem 4 / Eq. 17:** recovery within ⌈ln ε / ln(1 − α_base)⌉ = 3 rounds (ε = 0.01) | p. 12 | **CHECKED: holds for the averaged curve only** | <ul><li>The trust curve averaged over 30 runs recovers in exactly 3 rounds (literal reading). That holds.</li><li>Per node, which is how the theorem is stated, only 39% recover within 3 rounds.</li><li>The proof drops the size of the crash-induced excess weight; putting it back predicts 2.7–4.3 rounds.</li><li>The paper's own text reports "3–5 rounds" against a bound of 3.</li></ul> |
| "α drops below 0.1 only when volatility exceeds 7σ_normal" | p. 19 | **CHECKED: under-specified** | true only with normalized σ. With raw σ (Eq. 10) the threshold is σ > 7 report units, which is 372 σ_normal |
| "At 5×, α ≈ 0.8/(1 + 5σ_base) ≪ α_base" | p. 16 | **CHECKED: under-specified** | raw σ gives 0.73 (not much smaller than 0.8); normalized σ gives 0.13 |

### 4.6 Section 6: smart contract implementation (pp. 12–14)

| Element | Paper (page) | Status | Reason |
|---|---|---|---|
| Solidity contract `DynamicTrustDecay.sol` (Solidity ≥ 0.8.19) | p. 12 | **NOT IMPLEMENTED** (out of scope) | simulation-only project |
| Eq. 18: α in 18-decimal fixed point | p. 12 | **NOT IMPLEMENTED** (out of scope) | the same formula as Eq. 11, which is implemented in floating point |
| Listing 1: `computeAlpha` | p. 13 | **NOT IMPLEMENTED** | on-chain code |
| Listing 2: `updateEdgeWeight` | p. 13 | **NOT IMPLEMENTED** | on-chain code; the arithmetic is Eq. 9 |
| Listing 3: `applySlashing` with a Taylor-series exp | pp. 13–14 | **NOT IMPLEMENTED** | on-chain code; the arithmetic is Eq. 12 (exact exp used) |
| Oracle lifecycle: registration with a 1 ETH stake, report submission | p. 13 | **NOT IMPLEMENTED** | needs a blockchain. Stake is modelled as a number (initial 1.0) |
| Gas optimizations (packed keys, SSTORE, batching, Newton square root) | p. 14 | **NOT IMPLEMENTED** | EVM-specific |
| **Table 2:** gas cost per operation (Hardhat, N = 20) | p. 14 | **NOT IMPLEMENTED** | needs an EVM testnet; measures the contract, not the trust mechanism |
| Table 2 "extractMIS O(N²)" | p. 14 | **checked indirectly** | an exact maximum independent set is NP-hard in general; an O(N²) routine can only be a heuristic. Our exact solver takes 2 ms per round at N = 100 in calm conditions |

**Side note.** narrative.md records, from the start of the project, that the authors' published contract does not compile (`extractMIS()` is declared `view` but emits an event) and has numerical errors. This was not re-checked in Phase 6.

### 4.7 Section 7: experiments (pp. 14–19)

**Setup (Sec. 7.1, Table 3).**

| Element | Paper | Status | Notes |
|---|---|---|---|
| N = 20 | Table 3 | **IMPLEMENTED** | tested in every profile |
| \|A\| = 3 | Table 3 | **IMPLEMENTED** | |
| α_base = 0.8 | Table 3 | **IMPLEMENTED** | |
| β = 1.0 | Table 3 | **IMPLEMENTED** | |
| τ = 0.4 | Table 3 | **IMPLEMENTED** | |
| T_switch = 100 | Table 3 | **IMPLEMENTED** | rounds start at 0; attack from round 100. Sec. 3.1–3.2 count rounds from 1 with the attack at T_switch + 1, which the paper does not reconcile |
| T = 140 | Table 3 | **IMPLEMENTED** | |
| 100 Monte Carlo runs | Table 3 | **IMPLEMENTED** | 100 independent seeds per configuration and method (E1, E2, E6); the paper's own 30 (E3) and 50 (E4, E5) |
| Honest noise N(0, σ_noise), same for all honest nodes | p. 15 | **IMPLEMENTED** | σ_noise is not given: 0.02 used. A heterogeneous-noise variant is a sensitivity check |
| Attack magnitude δ | p. 15 | **IMPLEMENTED** (value assumed) | not given: δ = 3, with a sweep 0.1 / 0.3 / 1.0 / 3.0 |
| Historical ETH/USD ground truth (Chainlink, CoinGecko) | pp. 14–15 | **NOT IMPLEMENTED** | no date range given. Trust depends only on the *differences* between reports, so the price path cannot change TtD or FPR. Synthetic truth N(2000, 5) used |
| "Python (NetworkX and NumPy)" | p. 14 | **implemented differently** | NumPy only; the MIS is written by hand (no NetworkX) |

**The experiments.** Ours are under `paper_literal` unless stated; full tables in `results/v2/paper_vs_ours_primary.csv` and `..._sensitivity.csv`.

| Experiment | Paper | Status | Our result |
|---|---|---|---|
| **E1, Fig. 3:** whitewashing trust curves | Fig. 3, p. 16 | **REPRODUCED** | `results/v2/paper_literal/figures/fig3_whitewashing.png`: seed 0, attacker 17, the same reports for every method |
| **E1, Table 4:** TtD 9.0 vs 1.7 (81% better), 100 runs | p. 16 | **REPRODUCED: different level** | <ul><li>AEWMA: 1.0 round, 100% detected.</li><li>Time-averaged static: 6.62 [6.56, 6.67]. Improvement 84.9%: same direction, bigger.</li><li>Literal static: also 1.0, but only because it flags everyone; it flags 86% of honest node-rounds *before* the attack.</li></ul> |
| **E2, Fig. 4:** FPR vs γ = 1–5, no attack, 100 runs | p. 17 | **REPRODUCED: reading-dependent** | <ul><li>At 1×, all 0% except literal static (95%).</li><li>Literal γ (variance): AEWMA 0% at every γ.</li><li>Prose γ (std): AEWMA 0, 0, 2.3, 37.4, 87.3% (D12a) and up to 5.3% of node-rounds (D12c).</li><li>Time-averaged static: 0% at every γ.</li></ul> |
| **E2, Table 4:** FPR at 5×, 7.1% (static) vs 0.4% (AEWMA), 94% better | p. 16 | **not reproduced under any reading** | <ul><li>Literal: 0% vs 0% (no difference).</li><li>Prose: 0% (static) vs 87% (AEWMA), the opposite direction.</li><li>Literal Eq. 2: 95% vs 0%. The paper's 7.1% matches none of these.</li><li>The paper never defines its FPR, so three definitions are reported.</li></ul> |
| **E3, Fig. 5:** flash crash at rounds 75–85, 50×, 30 runs, T = 120 | pp. 16–18 | **REPRODUCED: matches** | <ul><li>Pre-crash trust 0.905 (paper about 0.92).</li><li>AEWMA recovers in **3 rounds** (literal) or 4 (prose), inside the paper's 3–5.</li><li>Time-averaged static never recovers, ending at 0.85 (literal) or 0.59 (prose); the paper says about 0.78.</li><li>Not mentioned by the paper: under the literal reading, AEWMA flags 86.5% of honest nodes during the crash and they lose 75% of their stake.</li></ul> |
| **E4, Fig. 6:** β = 0.1–2.0 × γ = 1–5, 50 runs per cell (5,000 runs) | pp. 17–19 | **REPRODUCED: reading-dependent** | <ul><li>All 100 cells saved, plus a detection sweep over β.</li><li>"Safe zone at β = 1": literal reading 0% FPR everywhere; prose reading 88% at 5×.</li><li>"Higher β lowers FPR": holds under prose (92% → 80%).</li><li>"Higher β slows detection": not seen (TtD = 1 at every β).</li></ul> |
| **E5:** scalability, N = 10, 20, 50, 100 at 15% attackers, 50 runs | pp. 17–18 | **REPRODUCED: different level** | <ul><li>TtD 1.0 at every N (paper 1.7–2.1).</li><li>FPR at 5×: literal 0% at every N. Prose 88% (N = 20) → 76% (N = 100): it falls, while the paper says it rises from 0.4% to 0.8%.</li><li>4,950 edge updates at N = 100: matches.</li><li>15% is not a whole number at N = 10 and 50, so 2 and 8 attackers are used; N = 40 and 60 were added, where 15% is exact.</li></ul> |
| **E6:** coordinated attack, \|A\| = 3, 5, 7 of 20, 100 runs | p. 18 | **REPRODUCED: different level** | <ul><li>AEWMA TtD 1.0 / 1.0 / 1.0 (paper 1.7 / 2.3 / 3.1).</li><li>Time-averaged static 6.63 at \|A\| = 7 (paper 9.2).</li><li>The mechanism the paper describes is present: σ at the attack round rises (1.07 → 1.43) and α falls (0.39 → 0.33). It is just not enough to slow detection at δ = 3.</li></ul> |
| "Experimental results validate all three security properties" | pp. 18–19 | **CHECKED** | Properties 1 and 3 have counterexamples; Property 2 is vacuous (Section 4.3) |

### 4.8 Sections 8–9: discussion, limitations and conclusion (pp. 19–21)

| Element | Paper (page) | Status | Notes |
|---|---|---|---|
| Eq. 19: AEWMA storage O(1) per edge | p. 19 | **CHECKED: holds** | the "static needs O(t)" contrast does not hold (Section 4.4) |
| O(N²) cost per round; 4,950 updates at N = 100 | pp. 18, 20 | **CHECKED: holds** | the update time grows about 3.5× from N = 100 to N = 200 |
| Hybrid architecture: off-chain graph and MIS, on-chain verification | p. 20 | **NOT IMPLEMENTED** (out of scope) | deployment design, not part of the trust mechanism |
| Assumes the MIS consists of honest nodes; Sybil resistance via stake | p. 20 | **partly** | with an honest majority, the MIS never contained an attacker at δ = 3 (E6). Sybil attacks were not modelled |
| Limitation: "all oracles report every round" | p. 21 | **EXTENSION: implemented** | the IoT work handles missing reports: carry a value forward for up to 3 rounds, then mark the node absent (decision P4-1) |
| Limitation: β needs tuning per asset class | p. 21 | **EXTENSION: explored** | the β sweep (E4), a normalized-σ variant and operating curves on IoT data; VAD-Trust targets this gap |
| Future work: ZKP integration | p. 21 | **NOT IMPLEMENTED** | outside the scope of this project |
| Future work: gradual drift attacks, coordinated Sybil campaigns | p. 21 | **EXTENSION: drift implemented** | drift, on-off, collusion and negative bias attacks are tested on IoT data; drifts are caught only once the bias reaches about 9 s |
| Conclusion: 81% faster detection and 94% lower FPR | p. 21 | **see Section 6** | the detection direction holds; the FPR claim does not |

---

## 5. What the paper leaves unspecified, and what we chose

The paper leaves these points open. Each choice is logged with an ID in [narrative.md](narrative.md), and the main alternatives were run (sensitivity study, `results/v2/sensitivity_influence.csv`).

| ID | Missing from the paper | Our choice | Does changing it flip a paper conclusion? |
|---|---|---|---|
| D1 | the trust scale K | K = μ/(−ln 0.9): calm honest trust about 0.9, calibrated once, shared by both methods | **yes:** a calm-trust target of 0.8 reverses the FPR comparison |
| D2 | how static trust avoids decaying to 0 | report literal sums (track A) and time-averaged sums (track B) | track A flags most honest nodes regardless |
| D3 | which MIS algorithm | exact maximum; greedy kept for v1 | no |
| D4 | the conflict threshold θ | θ = 3μ, fixed | no (2μ, 5μ and 10μ tested) |
| D5 | whether a node counts itself in Eq. 1 | literal: yes, with weight 0 | no |
| D6 | the units of σ | raw (Eq. 10) | **yes:** normalized σ slows recovery to 7 rounds |
| D7 | γ on the variance or the std | variance (Eq. 5); std as a second profile | **yes:** the std reading reverses the FPR comparison |
| D8 | δ, the noise level, the ground truth | δ = 3, σ_noise = 0.02, truth N(2000, 5) | **yes:** δ = 0.1 is below the detection floor, and neither method detects it |
| D9 | how TtD is counted | first attacked round = 1; never detected = censored | no |
| D10 | λ in Eq. 12 | 1/K | no (changes stake lost only) |
| D11 | whether slashed nodes are removed | no | no |
| D12 | the FPR definition and window | report all three: ever flagged, flagged at the end, share of node-rounds | – |
| D13 | which ETH/USD data | synthetic | – |
| D14 | per-node noise levels | equal | **yes:** heterogeneous noise reverses the FPR comparison |
| D15 | seeds | fixed seeds; every method sees identical reports (tested by hashing) | – |

**Takeaway.** The detection result is robust. The FPR result is fragile: no reading reproduces it, and several readings reverse it.

---

## 6. Paper vs ours: all headline numbers

Ours are the mean with a 95% interval where one applies. "Static B" is time-averaged; "static A" is literal Eq. 2.

| Claim | Paper | paper_literal | paper_prose_gamma | historical_v1 (baseline-v1) |
|---|---|---|---|---|
| TtD, AEWMA | 1.7 | 1.0 | 1.0 | 1.0 |
| TtD, static B | 9.0 | 6.62 | 6.62 | 6.62 |
| TtD improvement | 81% | 84.9% | 84.9% | 84.9% |
| FPR at 1×, AEWMA / static B | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% |
| FPR at 5×, AEWMA (honest nodes ever flagged) | 0.4% | 0% | 87.3% | 85.2% |
| FPR at 5×, static B | 7.1% | 0% | 0% | 0% |
| FPR at 5×, static A | – | 95% | 95% | 100% |
| Pre-crash trust | 0.92 | 0.905 | 0.905 | 0.901 |
| AEWMA recovery (averaged curve) | 3–5 rounds | 3 | 4 | 4 |
| Static B after the crash | about 0.78 | 0.85, never recovers | 0.59, never recovers | 0.57, never recovers |
| E5 TtD across N | 1.7–2.1 | 1.0 | 1.0 | 1.0 |
| E5 AEWMA FPR at 5×, N = 20 → 100 | 0.4% → 0.8% (rises) | 0% → 0% | 88% → 76% (falls) | 86% → 73% (falls) |
| E6 TtD at \|A\| = 3 / 5 / 7 | 1.7 / 2.3 / 3.1 | 1.0 / 1.0 / 1.0 | same | same |
| E6 static B at \|A\| = 7 | 9.2 | 6.63 | 6.63 | 6.63 |

How each number is defined, and the verdict rules, are in [PAPER_VS_OURS_METHODS.md](PAPER_VS_OURS_METHODS.md).

---

## 7. Everything not implemented, and why

| Item | Paper | Why not |
|---|---|---|
| Solidity contract, Listings 1–3, Eq. 18 | Sec. 6 | the project is simulation-only by design (narrative.md, Section 9). The mechanism's arithmetic (Eqs. 9, 11, 12) is implemented exactly in floating point |
| On-chain execution, oracle registration, staking in ETH | Secs. 3, 6 | needs a blockchain; stake is modelled as a number |
| Table 2 gas costs | Sec. 6.2 | needs an EVM testnet and measures the contract, not the trust mechanism |
| Historical ETH/USD ground truth | Sec. 7.1 | no dates or source details given; trust and flags depend only on differences between reports, so synthetic ground truth gives the same TtD and FPR |
| Hybrid off-chain/on-chain architecture, ZK proofs | Secs. 8.1, 8.3 | deployment design and future work |
| Sybil attacks | Sec. 8.2 | the paper does not evaluate them either; out of scope |
| The journal version's numbers (TtD 8.5, FPR 6.9% / < 0.1%) | – | the published version is not in the project folder, so only preprint numbers are used |
| The authors' code as a source for δ = 3 and σ_noise = 0.02 | – | project rule: do not use the authors' repository. Both are labelled as our assumptions, and both are swept |
| Full per-round traces for every run | – | stored for seed 0 of E1 and E3. Per-seed curves and metrics are stored for all runs, which is enough to regenerate every figure |
| Rerunning the Phase 3 ablations and Phase 4 IoT experiments under the literal profile | – | replaced by the Phase 6 sensitivity study and the v2 IoT benchmark, which cover the same questions |

---

## 8. Beyond the paper

| Extension | Where | Main result |
|---|---|---|
| Real sensor data: Intel Berkeley Lab, 48 sensors, 7 days, temperature and humidity | `iot/`, PHASE4_REPORT.md | <ul><li>No honest sensor is flagged in normal operation.</li><li>Whitewashing is caught in about 33 minutes (AEWMA) vs about 2 days (static).</li><li>Nothing below about 8.7 s (15 °C) is reliably caught.</li><li>On-off attacks evade; drifts are caught only at about 9 s.</li><li>A real 2-hour warm-spot event flags about 10% of honest sensors.</li></ul> |
| Missing-data handling | `dtd/simulation.py` `carry_forward` | the paper lists this as future work |
| Held-out second data window (Window B, 39 sensors) | BASELINE_SUMMARY.md | all findings hold except "no false flags in normal operation" (0.2–0.25% on Window B) |
| Benchmark harness for comparing new methods (scenarios B0–B5, operating curves, `compare.py`) | `benchmark/`, README.md | ready for VAD-Trust; can compare against baseline-v1 or v2 |
| Literal-equation IoT baseline (baseline-v2) | `baseline/FROZEN_V2.json` | behaves almost the same as v1 on real data; literal Eq. 2 flags about 98% of honest sensors |

---

## 9. How we know the implementation is right

| Check | Result |
|---|---|
| Unit and spec tests | **148 pass** (`pytest -q`, 70 s); they also pass in a fresh install from `requirements.txt` |
| Hand-calculated Algorithm 1 oracle | matches the engine exactly for every value over two rounds |
| Exact MIS vs brute force | identical on 400 random graphs and all 1,024 five-node graphs |
| Fast vs reference engine | bit-identical |
| baseline-v1 regression (`tests/test_frozen.py`) | unchanged since the Phase 5 freeze |
| baseline-v2 regression (`tests/test_frozen_v2.py`) | 16 frozen runs |
| Independent recomputation (`audit/recompute_stats.py`) | 15 of 15 agree: headline statistics, all 216 verdicts, data-format checks, and per-seed equality with the original Phase 2 results |
| Planted bugs (`audit/mutation_check.py`) | 11 of 11 caught by the tests |
| Clean vs interrupted-and-resumed runs | byte-identical outputs |
| No calibration leakage | calibration never sees evaluation data (`tests/test_leakage.py`) |
| Provenance | `results/audit/AUDIT_MANIFEST.json`: versions, input hashes, calibrations, seeds, hashes of all 355 result files |

---

## 10. Where to find things

| Want | File |
|---|---|
| Every paper element with code and tests (generated) | [PAPER_COVERAGE.md](PAPER_COVERAGE.md) |
| The theorem and property checks in detail | [THEORY_VALIDATION.md](THEORY_VALIDATION.md) |
| How numbers are compared with the paper | [PAPER_VS_OURS_METHODS.md](PAPER_VS_OURS_METHODS.md) |
| Every decision and its reason | [narrative.md](narrative.md) |
| Phase reports | PHASE1_REPORT.md – PHASE4_REPORT.md, [PHASE6_REPORT.md](PHASE6_REPORT.md); Phase 5 is [BASELINE_SUMMARY.md](BASELINE_SUMMARY.md) |
| Install and rerun commands | [README.md](README.md), [REPRODUCIBILITY.md](REPRODUCIBILITY.md), `Makefile` |
| Figures 3–6, regenerated | `results/v2/<profile>/figures/` |
| Paper vs ours tables | `results/v2/paper_vs_ours_primary.csv`, `results/v2/paper_vs_ours_sensitivity.csv` |

**Quick start:**

```
make install && make test            # set up and run all tests
make v2 PROFILE=paper_literal        # rerun E1–E6 under the literal equations (about 13 min)
make v2-summary && make theory       # tables, figures, theory checks
```
