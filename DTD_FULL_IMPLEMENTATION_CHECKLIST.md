# Dynamic Trust Decay — full simulation-side implementation checklist

**Paper:** Nedal Ababneh et al., *Dynamic Trust Decay: Adaptive Profiling Mechanism for Blockchain Oracles* (Research Square preprint, March 26, 2026; DOI: 10.21203/rs.3.rs-9152119/v1)  
**Project:** `dtd/`, `experiments/`, `iot/`, `benchmark/`, `tests/`, Phases 1–5  
**Prepared from:** independent review of the attached paper, `narrative.md`, implementation, tests, experiment reports, and summary CSVs (October 30, 2026).  
**Document purpose:** an executable work plan, **not** a claim that any unchecked item has already been done.

## 0. Scope and definition of “fully implemented”

The objective is a **complete, auditable, simulation-side implementation** of every implementable component of the supplied preprint, **not** a recreation of its on-chain deployment. The following remain intentionally **out of scope**, and must stay labeled as such rather than counted as deficiencies:

- [ ] Ensure `README.md`, `narrative.md`, `BASELINE_SUMMARY.md`, and final reports prominently say that **Solidity contract, Ethereum/on-chain execution, Table 2 gas-cost benchmarks, and the historical ETH/USD ingestion pipeline are excluded**.
- [ ] State what is evaluated instead: reproducible synthetic oracle reports (and a separately labeled extension on Intel Berkeley Lab IoT data).
- [ ] Keep §6/Table 2 and the historical data pipeline in the coverage matrix as **OUT OF SCOPE**, with a rationale, rather than silently omitting them.

“Fully implemented” within this scope means all of the following:

1. **Specification coverage:** every applicable numbered equation (1–17), Definitions 1–4, Properties 1–3, Theorems 1–4, all 11 lines of Algorithm 1, every Table 3 parameter, Table 4 and Figs. 3–6, scalability, and coordinated attacks have code, a test/check, an exact paper location, and an explicit fidelity verdict.
2. **Correctness:** the equation-faithful mode produces the behaviors actually defined by the paper; deviations are separately named and opt-in. All core functions have deterministic unit tests and independent reference calculations.
3. **Evidence:** every reported figure and number is generated from saved raw runs; the labels and denominators are unambiguous; the results are reproducible in a fresh environment.
4. **Honesty:** where the preprint is contradictory, mathematically unsupported, or does not supply enough information, mark **AMBIGUOUS / NOT PROVABLE / EMPIRICALLY CONTRADICTED** with a counterexample. **Do not massage the code or tune on the evaluation data to reproduce 9.0, 1.7, 7.1%, or 0.4%.**
5. **Baseline integrity:** preserve frozen `baseline-v1` unchanged. If behavior changes, create a new clearly versioned baseline (`baseline-v2`) and regenerate all affected downstream outputs rather than quietly altering the old benchmark.

### Priority and deliverables

- **P0 — blocks a faithful-implementation claim:** exact MIS (or explicit approximation status), literal static Eq. 2 baseline, exact Eq. 1 averaging mode, unbiased metrics, corrected paper-target mapping, transparent volatility specifications, theorem/property checks.
- **P1 — blocks a complete publication-grade reproduction:** all paper experiments from clean runs, fair calibration, statistical checks, coverage matrix, regression and integration tests, environment and provenance.
- **P2 — robustness / extensions:** missing-data and removal semantics, IoT/benchmark integration, stronger scalability studies, documentation and release polish.

---

## 1. Preserve current results and organize the implementation [P0]

- [ ] Do **not** rewrite `baseline/FROZEN.json` or retag `baseline-v1`; retain its three historical variants (`dtd_aewma_raw`, `dtd_aewma_norm`, `dtd_static_mean`) for reproducibility.
- [ ] Record current Git commit, Python version, package versions, input-file hashes, calibrated K/θ/λ/σ values, 100-run seed lists, and CSV hashes in an audit manifest.
- [ ] Add one central configuration field (e.g., `spec_profile`) to distinguish **`paper_literal`** from **`paper_ambiguous_alternative`** and **`historical_v1`**. Never rely on undocumented implicit defaults.
- [ ] Record for each profile: static weight mode; MIS solver and optimality status; Eq. 1 self-edge/denominator policy; γ interpretation; σ units; calibration; slashing/removal; TtD/FPR conventions.
- [ ] Avoid a profile that is called “exact paper” if it mixes assumptions that contradict explicit equations. Where the paper specifies no value, record the selected value as an assumption, not as a paper parameter.
- [ ] Add a machine-readable `paper_coverage.csv` (or `.md`) with columns: **paper element, section/page, status, source file/function, tests, deviation, supporting run/artifact**. Generate the final coverage table from it.
- [ ] Add a brief change-impact log: which Phase 1–5 outputs have to be rerun when each P0 component changes.

**Acceptance:** one command selects an unambiguous interpretation; every output row carries the interpretation/profile version; old baseline-v1 regression tests still pass.

## 2. Correct and verify the core implementation [P0]

### 2.1 Definitions 1–2, conflict graph, and maximum independent set

**Paper:** §3.1, pp. 6–7; Definition 1, Definition 2; Algorithm 1 line 8.  
**Files:** `dtd/core.py:27–43,89–92`, `dtd/mis.py:6–85`, `dtd/simulation.py:96–105,191–192`, `tests/test_mis.py:42–54`.

- [ ] Keep weights nonnegative, finite, symmetric and zero-diagonal; verify these invariants after **every** update in both engines.
- [ ] Explicitly construct the conflict graph with `conflict[i,j] = (w[i,j] >= theta)` for `i != j`; verify exact equality-to-θ behavior and no self-conflicts.
- [ ] **Implement an exact maximum independent set** returning actual node IDs, with deterministic tie-breaking, for normal **N=20** paper experiments. Candidate approaches: branch-and-bound, maximum clique in the complement, or a vetted exact solver (document any dependency). Do **not** confuse *maximal* with *maximum*.
- [ ] Keep `greedy_mis_reference`, `greedy_mis_fast`, and any new greedy solver as a separately named **approximation mode**; do not silently substitute them for Definition 2.
- [ ] Supply an exact-optimum certificate or an independently checked optimum size for each small/medium test graph. For N=50/100, either use a certified exact solver with a feasible runtime or explicitly label and quantify any approximation/optimality gap; if exact cannot finish, report that aspect as **PARTLY** reproduced rather than “fully faithful.”
- [ ] Test tie-breaking, empty graph, clique, bipartite graph, path, disconnected graph, singleton graph, and threshold boundary.
- [ ] **Add the audit counterexample:** nine reports `[-0.9689, -0.0156, 0.2113, -0.4419, 1.4617, 2.4561, -0.4636, 0.0993, -0.9095]`, conflict threshold about `0.532745`: old greedy selects 3 nodes, while a valid independent set has 4. Confirm the optimum with the exact solver; retain it as a permanent test fixture.
- [ ] Change `tests/test_mis.py:42–54`: `len(greedy) <= exact_mis_size(...)` is **not** an optimality check. Compare **exact** solver size with a separate brute-force implementation for small graphs; use `is_independent_set` for both exact and approximate solutions.
- [ ] Test that `run_engine` selects MIS from the updated current-round graph (not lagged weights), and that all selected nodes satisfy `w_ij < theta`.
- [ ] Record how exact versus greedy selection changes **consensus sizes, FPR, TtD, trust, consensus error, and runtime** on common seeds.

**Acceptance:** exact solver returns the true optimum on exhaustive small graphs and the counterexample; default paper-faithful N=20 simulations use exact MIS; any N=100 approximation is disclosed and quantified.

### 2.2 Eq. 1 / Definition 3 — consensus-relative trust

**Paper:** §3.1, p. 6, Eq. 1: `S_i,t = exp(-wbar_i,t/K)`, with `wbar_i,t = (1/|C_t|) sum_{j in C_t} w_ij,t`.  
**Files:** `dtd/core.py:95–147`, `dtd/simulation.py:194–201`.

- [ ] Implement a **literal Eq. 1 mode**: denominator `|C_t|`, with `w_ii = 0` if a node lies in C. Use the same formula for members and non-members.
- [ ] Retain the existing D5 *self-excluded* averaging as a **named alternative**, not the unqualified Eq. 1 implementation.
- [ ] Separate the **singleton-C** case from empty-C. Under literal Eq. 1 a singleton member gets average 0; under D5 the current fallback uses all other nodes. Test and report that substantial difference.
- [ ] Define empty-C behavior explicitly (for all-active graphs an MIS is nonempty; the empty case can arise when all nodes are absent/removed). Use a documented missing/undefined value and do not silently pretend trust was measured.
- [ ] Test exact values for a three-node set: if member `i` has two consensus edges of value K and self-edge zero, literal trust must be `exp(-2/3)`, whereas D5 gives `exp(-1)`.
- [ ] Test all-node and one-node consensus sets, non-members, threshold equality, `K > 0`, extremely large weights and numerical underflow.
- [ ] Verify that **consensus-set weights, not global/all-node weights**, are used in the paper-faithful path.

**Acceptance:** independent hand calculations match every trust score and no undocumented D5 fallback is used in the literal profile.

### 2.3 Eq. 2 — literal static baseline and fair comparator

**Paper:** §3.1, p. 7, Eq. 2; §7.2 says the comparison shares its graph/MIS design and **only the update rule differs**.  
**Files:** `dtd/core.py:39–43,71–86`, `dtd/simulation.py:181–191`, `dtd/config.py:19`.

- [ ] Implement/retain **`static_raw`**: `w_t = w_(t-1) + |x_i-x_j|`; feed those same raw weights into **both** conflict graph and Eq. 1 trust computations (do not divide by t or co-present rounds).
- [ ] Keep existing **`static_mean`** as a separate, useful *normalized cumulative* comparator. **Never label it literal Eq. 2.**
- [ ] Clearly explain that shared K/θ with raw cumulative weights can make honest static trust collapse as history grows. That is a conflict between the paper's literal math and its described behavior, **not** permission to hide a normalization.
- [ ] Define at least two **predeclared, non-cherry-picked** comparison tracks: **(A) literal equations** (same K/θ/graph/MIS rules, only update differs); **(B) matched-operating-point normalized/static alternative** (calibration rule determined using training data only). If track B requires differing scales, disclose the extra difference.
- [ ] Test raw cumulative weights for 1, 2, 100 rounds against direct summation; verify monotonicity (nonnegative disagreement), symmetry, and no off-by-one division.
- [ ] In missing-data cases, test per-pair observation counts for `static_mean`; verify that the paper's all-present synthetic path is unaffected.
- [ ] Plot static raw and static mean separately in sensitivity outputs; do not overwrite the original baseline series in old tables.

**Acceptance:** no paper-faithful computation calls `static_pair_weights(..., 'mean')`; reports compare and transparently label both baseline variants.

### 2.4 Eqs. 9–11 — volatility, α and AEWMA

**Paper:** §4.1, pp. 9–10; Algorithm 1 lines 1–7.  
**Files:** `dtd/core.py:7–36`, `dtd/simulation.py:166–189`.

- [ ] Independently verify round mean and **population** standard deviation `sigma_t = sqrt(sum_i(x_i-mean_t)^2/N)` on all participating synthetic reports. Assert `ddof=0`; check small examples such as `[1,3] -> sigma=1`.
- [ ] Verify `alpha_t = alpha_base/(1 + beta*sigma_t)` against hand calculations; include `sigma=0`, very large sigma, `beta=0` and valid parameter boundaries.
- [ ] Preserve **raw σ** as the Eq. 10/11 literal mode; keep normalized σ as an explicitly different model/ablation, not an alternative transcription of Eq. 10.
- [ ] Confirm AEWMA `w_t = (1-alpha_t)*w_(t-1) + alpha_t*|x_i-x_j|` for every unordered pair, exact update order and symmetric weights. Test hand-computed two- and three-round traces.
- [ ] Cross-check vectorized and reference implementations on random inputs and in every mode (including missing data and extreme numeric values).
- [ ] Make initialization `W_0=0` explicit; test initial vs first-round indexing and `T_switch` transitions.
- [ ] Validate inputs and behavior when there are zero available nodes, one node, NaNs, or missing data. Do not let `np.std` silently evaluate stale/unavailable reports in the default synthetic path.
- [ ] Add an `alpha_effective`, `sigma_raw`, `sigma_effective` trace to raw outputs for debugging and distinguish attacker-induced σ spikes from exogenous volatility.

**Acceptance:** oracle-independent, hand-calculated traces match the exact engine; static and AEWMA consume identical report matrices for a given seed.

### 2.5 Eq. 12 — slashing, consensus, and Algorithm 1 ordering

**Paper:** §4.2, p. 10 and Algorithm 1, p. 11.  
**Files:** `dtd/core.py:150–158`, `dtd/simulation.py:194–218`.

- [ ] Verify `penalty_i,t = stake_i,t * (1 - exp(-lambda*wbar_i,t))` only when `S_i,t < tau`; test **strict** inequality, no penalty at equality, nonnegative residual stake, and repeat-slash behavior.
- [ ] Document λ and initial stake as **unspecified by paper**, with chosen values and sensitivity; retain D10 `lambda=1/K` as an assumption rather than a paper parameter.
- [ ] Decide and test whether the stake input to Eq. 12 is pre-round current stake (current code) and whether the same node can be slashed each subsequent round. Record both choices in the decision log.
- [ ] Verify consensus value is exactly the **median of reports from the current C_t**, including even-size consensus median.
- [ ] Add a step-by-step single-round integration test for every Algorithm 1 action in order: **mean → population std → α → all-pair update → conflict graph / MIS → all-node trust → threshold/slash → median**.
- [ ] Add an explicit test proving that trust in the same round is based on the **new** MIS and **new** weights, not stale ones.
- [ ] Explicitly explain Fig. 2 versus Algorithm 1 ordering conflict and why Algorithm 1/Eq. 1 govern simulation behavior.
- [ ] If `remove_slashed=True`, define *when* removal takes effect and stop removed nodes from unintentionally changing future weights/trust/stakes; distinguish removal from mere stake reduction. Test all-removed and absent cases. Do not change default `remove_slashed=False` without a separately named profile.

**Acceptance:** a small manual one-round oracle example exactly matches the execution trace and every Algorithm 1 line has a corresponding assertion.

---

## 3. Add real checks for every definition, property and theorem [P0]

### Equation-by-equation completion tracker

“Existing” refers to the audited code before implementing this checklist. **Partly** does not mean the numerical result reproduces the paper. Each row is complete only when its implementation/check, assumptions and evidence are recorded in `PAPER_COVERAGE.md`.

| Equation | Current state | What must be completed or verified |
|---|---|---|
| **Eq. 1** — trust | Partly | Add literal `1/|C|` averaging, explicit singleton/empty behavior, and hand-calculated tests (§2.2). |
| **Eq. 2** — static sum | Partly | Make raw accumulation the literal baseline; label normalized mean mode separately (§2.3). |
| **Eq. 3** — reputation inertia | No formal check | Run sensitivity counterexamples against Eqs. 1–2; document mathematical inconsistency (§3). |
| **Eq. 4** — static delay lower bound | No check | Test on controlled histories, explicitly state domain assumptions and counterexamples (§3). |
| **Eq. 5** — crash variance multiplier | Partly | Add equation-literal variance×γ primary and separately labeled std×γ prose variant (§5 D7). |
| **Eq. 6** — responsiveness bound | No bound check | Evaluate on detected and censored attacks; reject invalid-domain comparisons (§3). |
| **Eq. 7** — volatility-tolerance bound | No bound check | Predeclare c and FPR estimator; check empirical inequality (§3). |
| **Eq. 8** — per-node recovery | Partly | Per-honest-node recovery checks, not only mean-curve recovery (§3–4). |
| **Eq. 9** — AEWMA update | Yes, test further | Independent multi-round numeric tests, symmetry, bounds and order (§2.4). |
| **Eq. 10** — population σ | Yes, test further | `ddof=0` hand examples and all-active-node participation (§2.4). |
| **Eq. 11** — adaptive α | Yes, test further | Numeric cases, units and α traces (§2.4). |
| **Eq. 12** — slash penalty | Yes, test further | Strict threshold, current stake, repeated slash and λ semantics (§2.5). |
| **Eq. 13** — convergence | No check | Stationary Monte Carlo expectation test and assumptions audit (§3, Theorem 1). |
| **Eq. 14** — unrolled AEWMA | Partly | Exact finite-history expansion incl. initialization, compare to recurrence (§3, Theorem 1). |
| **Eq. 15** — TtD upper bound | Partly, contradicted | Per-attacker check with censoring and retained δ=0.1 counterexample (§3, Theorem 2). |
| **Eq. 16** — FPR suppression | No inequality check | Evaluate with identical estimands, models and γ interpretation; record violations (§3, Theorem 3). |
| **Eq. 17** — trust recovery bound | No bound check | Check per-node delay with actual post-crash α and initial weight excess (§3, Theorem 4). |

> **Important:** “Implemented theorem” means its stated assertion or bound is actively **tested/checked**, with pass/fail and the applicable assumptions. It does **not** require producing a false success for a mathematically invalid claim. A reproducible failing counterexample is an appropriate completed check.

| Paper element | Required action | Proposed evidence |
|---|---|---|
| **Definition 1** (§3.1) | Assert valid weighted undirected graph; vertices/pairs/weights/diagonal consistent. | `tests/test_graph_spec.py` |
| **Definition 2** (§3.1) | Test **maximum** independent-set cardinality and pairwise `< theta` membership. | Exact solver comparisons and counterexample fixture |
| **Definition 3 / Eq. 1** (§3.1) | Check hand-computed consensus-average trust; literal denominator and alternative separately. | `tests/test_trust_spec.py` |
| **Definition 4 / Eq. 3** (§3.1) | Numerically evaluate the claimed `O(1/t)` sensitivity using *both* written Eqs. 1–2 and normalized weights. Explain if they disagree. | `tests/test_theory_checks.py` + written finding |
| **Property 1 / Eq. 6** (§3.2.2) | Compute the proposed responsiveness bound for each eligible attack, record initial trust, α choice, epsilon, detection/censoring, and bound violation. Inspect its sign/domain (e.g. `ln(tau/S_pre)`, `ln(1-alpha)`). | `results/theory/property1.csv` |
| **Property 2 / Eq. 7** (§3.2.2) | Check FPR under increasing γ and evaluate the bound only with a **predefined** `c` and fixed FPR definition. Do not pick c after observing FPR. | `results/theory/property2.csv` |
| **Property 3 / Eq. 8** (§3.2.2) | Check **each honest node** against its *own pre-event trust*, not only network mean; specify epsilon, event boundary and first sustained recovery round. | `results/theory/property3.csv` |
| **Theorem 1 / Eqs. 13–14** (§5.1) | Test mean AEWMA weight under stationary disagreement (many seeds / long horizons). Implement the finite expansion incl. initialization and test that it matches recursion. Investigate conditioning because α depends on current reports; do not claim convergence to μ_d without the required assumptions. | `tests/test_theory_checks.py`, `results/theory/theorem1.csv` |
| **Theorem 2 / Eq. 15** (§5.1) | Recompute the bound using recorded α_min, pre-attack weight, noise and δ; compare per-attacker actual detection or censoring. **Keep δ=0.1 counterexample**: bound ≈3 rounds but no detection in 40 evaluated rounds (reported trust ≈0.608 >τ). | `tests/test_theorem2_counterexample.py`, `results/theory/theorem2.csv` |
| **Theorem 3 / Eq. 16** (§5.2) | Compare AEWMA and static FPR under **identically defined** populations/windows/γ, with literal and alternative static variants. Log direct inequality violations. | `results/theory/theorem3.csv` |
| **Theorem 4 / Eq. 17** (§5.2) | Test each honest node's recovery to its **own** pre-event trust within ε, compute the claimed ceiling and actual α post-event. Document scale factors not accounted for by the paper's bound. | `results/theory/theorem4.csv` |

Further theory-specific tasks:

- [ ] **Eq. 3 inconsistency:** derive the exact relative trust change from Eqs. 1–2 for a one-round weight increment Δ: `S_new/S_old = exp(-Δ/K)`. With fixed K, it does **not** decay as 1/t. Write this down in `THEORY_VALIDATION.md` and show the numerical counterexample.
- [ ] **Eq. 4:** test the claimed static detection lower bound under explicitly specified scaling and threshold; record that its assumptions/units are not sufficient to infer the reported TtD automatically.
- [ ] **Eq. 6:** distinguish a positive, meaningful response-time bound from bounds whose logarithmic inputs make the statement vacuous or nonsensical; use exact attack-start indexing.
- [ ] **Eq. 14:** include a finite initial-weight remainder in an unrolled recurrence and verify it by direct summation. Explain when the weight coefficients sum to 1 versus less than 1 at finite T.
- [ ] **Theorem 1 assumptions:** distinguish “σ finite in a given round” from a deterministic positive lower bound on α across an unbounded stochastic process. Test constant α and adaptive α separately.
- [ ] **Theorem 2 defect:** the post-attack per-round increment is `alpha*(d - old_weight)`, **not** `alpha*d`; sustained attack disagreement below the trust threshold need never be detected. Do not attempt to make the incorrect bound pass by changing detection semantics.
- [ ] **Theorem 3 defect:** a damping factor on weights is not, by itself, a multiplicative bound on the probability/rate of crossing a nonlinear trust threshold. Provide direct counterexamples when found.
- [ ] **Theorem 4 assumptions:** record how closeness of α to α_base, the initial crash-induced weight excess, the nonlinear trust transformation, and per-node baseline differences affect the bound. Test actual recovery, not just a geometric expression.
- [ ] **Complexity and memory claims:** empirically verify O(N²) pair updates and O(1) stored state **per edge** for both recursive and running-sum implementations; do not repeat the paper's claim that a cumulative sum itself requires O(t) memory unless storing the full history is actually necessary. Check the claimed AEWMA half-life formula against a numerical decay trace.
- [ ] Classify each proof/result as **supported / supported with added assumptions / under-specified / counterexample found**, and keep the resulting theory verdict independent from empirical “matches/same direction” labels.

**Acceptance:** all 4 definitions, 3 properties and 4 theorems have executable checks and a clear verdict, including honest failures, no misleading green-pass test for false mathematical assertions.

---

## 4. Fix detection, FPR, recovery and statistical metrics [P0–P1]

**Files:** `dtd/metrics.py:1–65`, `experiments/common.py:334–447`, `experiments/summarize.py:16–255`, `benchmark/scorecard.py`.

- [ ] Replace `time_to_detection()`'s `T-T_switch+1` return on no detection (`metrics.py:1–6`) with **(detected: bool, observed delay: optional integer, at-risk rounds: int, censoring time: int)** or an equivalent structured record.
- [ ] For the 0-indexed synthetic convention, first attacked round detection = **TtD 1**. Add a separately labeled 0-based convention only if needed to compare with paper/author outputs; do not mix them.
- [ ] For attacks never detected during rounds 100–139, record **40 attack rounds observed, detected=False**; do **not** call 41 an observed detection delay.
- [ ] Report **detection rate** and **conditional TtD among detected attacks**; optionally report restricted mean time-to-event and Kaplan–Meier curves when censoring is common. Document how each summary handles censoring.
- [ ] Keep three distinct FPR definitions, with fully labeled units: **D12a** percent of honest nodes flagged at least once; **D12b** percent flagged in final evaluation round; **D12c** percent of eligible honest node-rounds flagged. Make **D12c primary** for an across-time “false-positive rate”; continue to show D12a/b as secondary.
- [ ] For missing IoT observations, exclude unavailable honest **node-rounds from denominators**; define treatment of carried-forward values and remove-slashed nodes; test that all-present synthetic results remain consistent.
- [ ] Use `flagged` rather than only `trust<tau` where flags can be suppressed for absent/removed nodes; assert equivalence in the all-present synthetic path.
- [ ] Define FPR evaluation window consistently for volatility (e.g. rounds 100–139) and distinguish attack-run honest-node FPR, crash-period FPR, post-event FPR and ordinary normal-operation FPR.
- [ ] Define recovery against per-node *pre-event reference*, with exact crash end, first eligible post-event round, an optional requirement to remain recovered for subsequent rounds, and a no-recovery censoring indicator.
- [ ] Preserve the existing averaged-curve recovery metric for Fig. 5 but label it **recovery of averaged curve**; do not conflate it with **mean per-run recovery** or **per-node Eq. 8 recovery**.
- [ ] Verify rounding for displayed percentages and ± intervals; compute percentages from per-seed raw observations rather than rounded table entries.
- [ ] Use shared random numbers correctly **and analyze matched pairs**: for two-method comparisons calculate per-seed differences and their confidence intervals or a paired bootstrap, not only overlap of marginal 95% CIs.
- [ ] Define separate verdicts for (i) numerical overlap with the paper, (ii) direction of method comparison, (iii) trend, and (iv) theorem/property violation. State explicitly that CI overlap is a descriptive rule, not proof of equality.
- [ ] Maintain method-independent calibration and treatment of evaluation seeds in `experiments/common.py`; add leakage tests so calibration cannot inspect evaluation reports/labels and Windows B cannot influence parameter choices.
- [ ] Add tests for empty honest set, all nodes flagged, one false flag, never detected, detection on last round, crash ending on last round and no post-event recovery data.

**Acceptance:** every CSV/figure says *what population, denominator, time window, units and censoring rule* was used. No undetected attack is presented as an observed detection event.

---

## 5. Resolve every D1–D15 design choice explicitly [P0–P1]

Keep `narrative.md`'s decision log; never silently replace an old decision. For each decision, attach (a) paper quote/location, (b) chosen rule, (c) alternatives, (d) impact on AEWMA versus static, (e) test, (f) results.

| Decision | Required action to close it |
|---|---|
| **D1 — K** | Record that K is unspecified by paper. Pre-register calibration only on calm training data. Run a **shared-K literal comparison** plus transparently labeled matched-operating-point variants; never infer K from target TtDs. Test sensitivity to K and θ jointly. |
| **D2 — static weights** | Make **raw Eq. 2 the literal baseline**; retain time-average as an explicitly nonliteral comparator. Ensure both graph and trust use the chosen form consistently. |
| **D3 — MIS** | Use exact maximum independent set for N=20; preserve greedy as approximate, quantify any gap and effect. |
| **D4 — θ** | Keep θ fixed within each run (compatible with paper), but mark `θ=3μ` as assumed. Sensitivity test θ=2μ,3μ,5μ,10μ and report method-specific graph fragmentation; do not select θ on test data. |
| **D5 — self in C** | Add literal `1/|C|` mode and separately identify self-excluded/singleton-fallback mode. Test both. |
| **D6 — σ units** | Keep raw-population-σ Eq. 10 primary; normalized σ is a new mechanism/ablation. Report alpha traces with units. |
| **D7 — γ** | Run **variance ×γ** as the literal Eq. 5 interpretation and **std ×γ** as a prose-based alternative. Label x-axis meaning and compare. |
| **D8 — synthetic values** | Document δ=3, σ_noise=0.02 and truth `N(2000,5)` as *implementation assumptions*, not Table 3 values. Verify source of any author-repository parameters independently or remove that attribution. Add attack-magnitude/noise sweeps. |
| **D9 — start and TtD** | Document 0-indexed attack at t=100, first-round detection=1. Separate censoring from detected latency and annotate any comparison with an author's 0-based convention. |
| **D10 — λ** | Mark `λ=1/K` as assumed; keep Eq. 12 exact, test nonzero and extreme λ and initial stake. |
| **D11 — removal** | Keep no removal in primary synthetic reproduction (Algorithm 1 does not specify removal); fully test the optional removal alternative. |
| **D12 — FPR** | Show all D12a/b/c; use D12c as the primary across-round rate and explain why paper's undefined measurement cannot be claimed equivalent. |
| **D13 — truth data** | Preserve synthetic-only scope and state limits of replacing historical market data; separate oracle experiments from real IoT extensions. |
| **D14 — noise** | Homogeneous Gaussian noise is compatible with §7.1; retain a separately labeled heterogeneous-noise robustness check. |
| **D15 — seeds** | Log every per-run seed and RNG stream; verify methods receive byte-identical exogenous truth/noise/report sequences; verify no seed selection based on outcomes. |

**Acceptance:** `narrative.md` has an updated decision matrix, no ambiguous profile label, and a compact influence table showing which decisions materially flip paper comparison conclusions (especially D1/D2/D4/D5/D6/D7/D12).

---

## 6. Reproduce **all** in-scope paper experiments from code [P1]

**Baseline parameters from Table 3:** `N=20`, `|A|=3`, `alpha_base=0.8`, `beta=1.0`, `tau=0.4`, `T_switch=100`, `T=140`, `R=100`. Explicitly include each in experiment metadata.

| Requirement | Paper location | Required experiment and output | Code / next action |
|---|---|---|---|
| **Table 3** | §7.1, p. 15 | Exact 8 listed values; calibrated/unspecified values separately disclosed. | `dtd/config.py`, `experiments/common.py`; assert config in tests. |
| **E1 / Fig. 3** | §7.2, p. 16 | Whitewashing at round 100: per-node trust curves, τ line, both methods, fixed representative seed, all 100-run TtD distributions and detection rates. | `e1_whitewashing.py`; regenerate after P0 changes. |
| **Table 4 — TtD** | §7.2, p. 16 | Paper static 9.0, AEWMA 1.7, 81% claim; report ours with CIs and candid verdicts. | `summarize.py`; use actual paired seeds and censoring. |
| **E2 / Fig. 4** | §7.3, p. 17 | `γ=1,2,3,4,5`, 100 runs each, attack **off**; D12a/b/c across correct evaluation window, raw σ and both γ readings. | `e2_fpr_volatility.py`; clear γ units and FPR definition. |
| **Table 4 — FPR** | §7.2, p. 16 | Paper static 7.1%, AEWMA 0.4% at 5×; paper-vs-ours level, direction, CI, sensitivity. | `summarize.py`; do not compare unlike estimands without warning. |
| **E3 / Fig. 5** | §7.3, pp. 17–18 | No attackers, transient crash rounds 75–85, γ=50, 30 runs; mean honest trust curves, pre/post levels, per-run and per-node recovery, averaged-curve recovery. | `e3_flash_crash.py`; separate variance×50 vs std×50. |
| **E4 / Fig. 6** | §7.4, pp. 17–18 | β=0.1…2.0 across γ=1…5; 20×5 grid, 50 seeds/grid cell = 5,000 AEWMA runs; plot FPR heatmap and separate detection-latency sweep. | `e4_beta_sensitivity.py`; test safe-zone and over-damping trend explicitly. |
| **E5 — scalability** | §7.4, pp. 17–18 | N=10,20,50,100; 50 seeds each; TtD, FPR at 5×, `N(N-1)/2` edge counts and actual runtime/memory. | `e5_scalability.py`; document integer attacker ratio approximation; compare exact/approx MIS status. |
| **E6 — coordinated attack** | §7.4, p. 18 | N=20, colluders 3,5,7, switch simultaneously at 100; 100 runs each; TtD and σ/α traces; check paper's 1.7,2.3,3.1 and static 9.2 at 7 attackers. | `e6_coordinated.py`; verify changed group labels and honest majority. |

Experiment implementation checks:

- [ ] Confirm **100 Monte Carlo repetitions** means 100 independent seeds *per configuration*, not 100 pooled rows across methods.
- [ ] For Fig. 3, plot the **same selected attacker and same raw reports** for both methods; disclose representative seed.
- [ ] For Fig. 4, ensure all γ labels say **standard deviation multiplier** or **variance multiplier**, not the ambiguous “volatility ×5.”
- [ ] For Fig. 5, use consistent event duration convention for inclusive rounds 75–85 (**11 rounds**); document whether first recovery round is 86.
- [ ] For Fig. 6, save all 100 cells and their individual seed-level observations, not only the image.
- [ ] For scalability, the paper says 15% adversarial fraction, which is nonintegral for N=10 and N=50. Predeclare integer rounding (current counts 2/3/8/15), show actual percentages, and if needed add a sensitivity comparison with a strictly 15%-representable N grid. The paper gives **0.4% at N=20**, **not N=10**.
- [ ] Check N=100 uses exactly `100*99/2 = 4,950` unordered edge updates per round; report O(N²) storage/time for full graph, and O(1) **per edge** for AEWMA state (avoid claiming O(1) total graph storage).
- [ ] For coordinated attacks, inspect whether attackers' reports are actually correlated/coordinated as intended, not merely simultaneous independent offsets; describe the injected pattern.
- [ ] Save no-attack controls and per-seed raw trust, flags, MIS sizes, σ, α, consensus and stake traces needed to reproduce every figure without a rerun.
- [ ] Run both exact-paper and ambiguity/sensitivity profiles under **identical exogenous inputs**; never make a post-hoc best-of-profiles claim.
- [ ] Compute confidence intervals using raw seed-level replicates; for paired method differences use paired inference.
- [ ] Reconstruct **every paper claim** in a checked `paper_vs_ours.csv` and render new figures/tables with sources, assumptions, error bars where meaningful.

**Acceptance:** each Table 4 entry and Fig. 3–6 is independently regenerable from stored seeds/CSV, and E5/E6 are documented; discrepancies remain visible rather than tuned away.

---

## 7. Repair the comparison/verdict generator [P1]

**Files:** `experiments/summarize.py:185–255,311–441`, `tests/test_verdicts.py`.

- [ ] Fix `claims_e5` (`summarize.py:405–416`): paper's 0.4% AEWMA and 7.1% static FPR are **N=20** data; they cannot be assigned to **N=10**. Replace unsupported N=10 paper numeric target with **NA / not reported**.
- [ ] Keep paper's N=100 0.8% and static 11.3% as properly labeled endpoints; test the qualitative N trend using actual matched settings.
- [ ] Label 1.7/9.0/0.4%/7.1% as **supplied Research Square preprint** targets. Do not silently substitute allegedly different journal values without checking the published source and marking it as a second source.
- [ ] Define `matches`, `same direction`, `no clear difference`, `contradicts`, `different level`, and `not comparable` as separate machine-tested outcomes. A range overlapping a 95% CI is not identical to its point estimate lying within the range.
- [ ] Do not classify a result as a numerical contradiction if the paper and implementation use **different FPR estimands**; include **not directly comparable** and a separate directional finding.
- [ ] Record paper evidence (section, figure/table and printed page) for every claim row, not only a numeric target.
- [ ] Add regression tests to ensure N=20 paper targets are not assigned to N=10, censored values are not interpreted as TtD, γ interpretation and FPR metric are included in claim keys, and the reported formula `100*(static-AEWMA)/static` uses matched observations.
- [ ] Provide one **primary** profile comparison table and a separate sensitivity table, not a mixture of whichever ablation looks most favorable.

**Acceptance:** verdict generation from raw CSVs is reproducible, correctly sourced, explicit about noncomparability and free of unsupported paper targets.

---

## 8. Complete tests and independent verification [P1]

### Unit/property tests

- [ ] Core: examples for σ, α, pair differences, AEWMA, static sum, trust, penalty and median; round-0 initialization; threshold equality; finite/nonnegative/symmetric states.
- [ ] Graph/MIS: exact optimality on small graphs, 9-report counterexample, deterministic ties, exact/approx speed/quality comparisons.
- [ ] Trust: node inside/outside C, C size 1, C size N, empty C, literal Eq. 1 vs D5, K scaling and overflow/underflow.
- [ ] Simulation: step order; both methods receive **identical reports** on the same seed; 0-index attack boundary (99 honest, 100 malicious); empty active set; removal, missing and carry-forward semantics.
- [ ] Metrics: detection vs censoring, D12a/b/c, present-node denominators, per-node and per-curve recovery, CI calculations and paired differences.
- [ ] Theory: all properties/theorems produce auditable test records including explicit counterexamples.
- [ ] Test the **reference and fast** engines against each other after new exact MIS and trust changes, using enough random cases and seed-level end-to-end comparisons to catch subtle ordering changes.

### Independent numeric and experiment checks

- [ ] Run a **fresh** `pytest -q`; record pass/skip/fail with environment versions. The audit's initial run was 76 passed, 1 skipped; it became 77 passed after generating Phase 1 artifacts. These are historical audit results, not a promise for the new code.
- [ ] Run `python run_phase1.py` from a clean output folder and compare every Section 2 number to the newly corresponding report **for the selected profile**; do not require new values to equal baseline-v1 after intentional fixes.
- [ ] Run E1–E6, A1–A11 and both IoT windows **after** core changes; preserve v1 outputs for comparison and save new results in versioned paths.
- [ ] Pick at least five statistics spanning E1, E2, E3, E5 and E6; independently recompute raw → grouped mean → CI → figure/table from a **separate script** (not by calling summarization internals).
- [ ] Recompute each `paper_vs_ours.csv` verdict independently from its documented rule; include unit tests for boundary and unsupported targets.
- [ ] Test common-seed paired inputs by hashing generated reports, not just checking seed IDs.
- [ ] Check no calibration uses evaluation values or attack labels; ensure exploratory tuning and Window B do not affect frozen release parameters.
- [ ] Confirm stable determinism across a clean run and a resumed run; rerunning should neither duplicate rows nor silently reuse incompatible cached outputs from a different profile.
- [ ] Validate output schemas, completeness of seed/config grids, duplicates, NaNs, unknown mode names, and incorrect column units in CI/statistical calculations.

**Acceptance:** a reviewer can reproduce the new figures and numbers from a clean checkout and detect a deliberately introduced core bug with tests.

---

## 9. Bring IoT evaluation and benchmark into line with a corrected baseline [P1–P2]

**Files:** `iot/prepare_data.py`, `iot/calibrate_real.py`, `iot/experiments.py`, `iot/run_all.py`, `benchmark/harness.py`, `benchmark/scorecard.py`, `baseline/FROZEN.json`, `tests/test_frozen.py`.

The real-IoT work is an **extension**, not a missing paper experiment. Still, any correction to trust, MIS or static weights changes its benchmark and must be managed transparently.

- [ ] Keep existing **baseline-v1** frozen and citable. Create a new baseline version for code-corrected profiles; keep v1 versus v2 results separate, with changelog and exact config.
- [ ] Decide whether the VAD-Trust benchmark uses **paper-literal AEWMA**, the pre-existing AEWMA-v1, or both. Do not swap the comparator mid-experiment.
- [ ] Update `benchmark/methods/` variants and the `baseline/FROZEN.json`-style manifest for v2 only, with input hashes and exact calibration data. Do not edit old frozen snapshots in place.
- [ ] Re-evaluate training-only calibration under exact MIS and literal Eq. 1; log new K, θ and σ_calm for temperature, humidity and each window.
- [ ] Validate missing-data behavior: three-round carry-forward, absent nodes, freezing pairs/trust/stakes, all-missing network, and consistent FPR denominators; identify which of these are **IoT design decisions**, not parts of the original oracle paper.
- [ ] Ensure attack/no-attack paired controls on the **same raw sensor readings** and consistent random seeds.
- [ ] Preserve the rule that algorithm selection/hyperparameters are decided on **Window A only**; no VAD-Trust tuning using Window B outcomes. Explicitly disclose that existing Window B preprocessing/calibration may use a Window B training prefix if that is the intended deployment protocol; distinguish that from tuning against its test outcomes.
- [ ] Regenerate I0–I5 findings, the scorecard, operating curves, `BASELINE_SUMMARY.md`, and benchmark comparisons if baseline behavior changes. Never compare v2 proposed results with v1 baseline values as though configurations were identical.
- [ ] Update `tests/test_frozen.py` to validate both snapshots with separate fixtures instead of rewriting v1 expected results.
- [ ] Optionally add held-out sensitivity analyses (temperature vs humidity, heterogeneity, sensor offsets, attacker-inflated σ), clearly labeled as **outside paper reproduction**.

**Acceptance:** baseline-v1 remains reproducible, v2 has its own frozen manifest and outputs, and all downstream changes are traceable to documented implementation differences.

---

## 10. Reproducibility, packaging, and release artifacts [P1–P2]

- [ ] Provide a clean-machine setup command with Python version and `requirements.txt`/lock file; confirm pinned dependencies are actually installable in a clean environment (the audit's offline install could not obtain the pinned versions).
- [ ] Define reproducible commands for each stage, with explicit `--profile`, seed ranges, calibration-input scope and output directory. Keep commands in README and/or a Makefile.
- [ ] Add a small, dependency-light **smoke test** for CI; keep 100-run experiments as reproducible full commands rather than requiring them in every unit-test job.
- [ ] Add CI jobs for unit/property checks, exact MIS small-graph tests, report-grid and CSV-schema tests, one full phase-one smoke run, and frozen snapshot regression tests.
- [ ] Save raw seed-level CSVs, per-round curves, config JSON, input hashes, package versions, output hashes and generation script/commit for every major figure and numerical table.
- [ ] Generate a `THEORY_VALIDATION.md` with **pass/fail/assumptions/counterexample** for Eq. 3/4/6/7/8/13–17, and a `PAPER_COVERAGE.md` with all required rows.
- [ ] Create/update `PHASE1_REPORT.md`–`PHASE4_REPORT.md` and add a real `PHASE5_REPORT.md` or label Phase 5 as documented by `BASELINE_SUMMARY.md` and run manifests; do not invent an existing Phase 5 report.
- [ ] Add a **limitations and unresolved contradictions** section: unknown K, θ, λ, δ, noise parameters, seed conventions, MIS implementation, paper FPR estimator, volatility scaling inconsistency, history normalization contradiction, and mathematical counterexamples.
- [ ] Add a high-level provenance statement: which results use **preprint**, which use any separately verified journal publication, and which use third-party/author code. Never treat the narrative's account of the authors' code as independently verified without obtaining that source.
- [ ] Where exact reproductions cannot be guaranteed because the paper is underspecified or contradictory, say **“complete implementation of the specified simulation logic, with documented interpretation variants”**, not “verified reproduction of every numeric claim.”

### Suggested project outputs

```text
README.md
narrative.md                          # appended choices, never silent overwrite
PAPER_COVERAGE.md                     # 17 equations + 4 definitions + 3 properties + 4 theorems + Algorithm 1 + all experiments
THEORY_VALIDATION.md                  # explicit proof checks and counterexamples
REPRODUCIBILITY.md                    # environment, commands, hashes, profiles, seeds
PAPER_VS_OURS_METHODS.md              # comparable estimands and chosen interpretation
baseline/FROZEN.json                  # old baseline-v1: unchanged
baseline/FROZEN_V2.json               # new version: if behavior changes
results/v2/...
tests/test_graph_spec.py
tests/test_trust_spec.py
tests/test_theory_checks.py
tests/test_theorem2_counterexample.py
tests/test_metrics_contract.py
```

---

## 11. Final acceptance checklist — what must be true before saying “fully implemented”

- [ ] **Coverage completeness:** 17/17 equations accounted for; 4/4 definitions; 3/3 properties; 4/4 theorems; 11/11 Algorithm 1 lines; 8/8 Table 3 settings; every Table 4 metric; Figs. 3–6; scalability and coordination experiments. “Accounted for” includes tested counterexamples, not only passing results.
- [ ] **Core fidelity:** correct population σ; exact Eq. 11 α; Eq. 9 recursion; Eq. 2 raw accumulation in the literal baseline; symmetric weights; fixed, thresholded conflict graph; exact-MIS label accurate; literal Eq. 1 trust mode; Eq. 12 penalty; median consensus; correct round order.
- [ ] **Known blockers closed:** exact-vs-greedy MIS; static raw-vs-mean; Eq. 1 denominator/singleton; variance-vs-standard-deviation γ; paper target wrongly assigned to N=10; never-detected TtD; FPR estimator mismatch.
- [ ] **Theory honestly checked:** Theorems 1–4 and Properties 1–3 have explicit tests or counterexamples; the paper's erroneous claims are not asserted as true.
- [ ] **Numerical provenance:** raw-to-summary recalculations, paired seeds, CIs, source-linked verdicts, and no evaluation leakage.
- [ ] **End-to-end reproduction:** clean setup, tests, Phase 1, E1–E6 and sensitivity, then IoT/benchmark extensions execute with generated files and versioned manifests; results can differ from paper without being classified as implementation failures automatically.
- [ ] **No silent drift:** baseline-v1 preserved; any corrected release is separately versioned and all affected IoT/benchmark results are regenerated or explicitly marked stale.
- [ ] **Scope is honest:** Solidity, Table 2 gas, ETH/USD ingestion are clearly identified as out of scope everywhere.
- [ ] **Final reviewer deliverable:** produce a fresh **coverage matrix + issue log** with all P0 issues either resolved or formally documented as unavoidable paper ambiguity/false proposition; provide citations to exact paper sections and source files/functions/tests.

### Recommended order of execution

1. **Freeze and profile:** §1, decide exact interpretation metadata without altering v1.
2. **Correct core:** §2.1–2.5 (exact MIS; Eq. 1; static raw; sigma/AEWMA; ordering/slashing).
3. **Fix metrics and theory tests:** §§3–4 (detect vs censored, FPR, actual bounds, counterexamples).
4. **Close decisions and summaries:** §§5, 7; make paper targets and comparison estimands accurate.
5. **Regenerate paper experiments:** §6; use fresh versioned raw outputs and independently recompute tables/plots.
6. **Regression and integration:** §§8–9; reconcile frozen v1, v2, IoT, and benchmark.
7. **Release audit:** §10 and final acceptance checklist, with explicit unresolved paper-level limitations.

**Bottom line:** The engine is already a substantial reimplementation. Completing it requires primarily **fidelity fixes, precise measurement contracts, formal check coverage, and rerunning experiments**. It does **not** require implementing the explicitly excluded Solidity/gas/ETH-USD components, nor forcing mathematically unsupported claims to pass.
