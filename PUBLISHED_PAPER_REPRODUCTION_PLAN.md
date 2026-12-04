# Implementation brief: reproduce the **published** Dynamic Trust Decay paper

**Audience:** Coding assistant working in the existing Python research repository  
**Deliverable:** A reproducible, independently validated implementation and experimental reproduction of the *published journal paper*, plus an explicitly scoped on-chain reproduction if authorized.  
**Status of this document:** Instructions and proposed choices, **not** a claim that any code has been executed or audited.  
**Source of truth:** The journal publication, *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, Ababneh et al., **Cluster Computing (2026), 29:725**, DOI **10.1007/s10586-026-06529-4**. The user will place the published PDF in this repository.

> **NON-NEGOTIABLE:** Use the **published journal PDF** as the authoritative specification. Do **not** consult, cite, retrieve, copy equations from, or use the March 2026 Research Square preprint. Existing reports and code were developed against that earlier version; they are historical implementation artifacts to audit, **not** normative specifications. Do not quietly carry forward their assumptions or headline values. Do not tune parameters, change formulas, redefine metrics, or discard runs simply to make results agree with the publication. If the published paper is internally inconsistent or underspecified, expose the ambiguity and run predeclared alternatives.

---

## 0. Operating instructions for the coding assistant

### 0.1 First actions

1. Locate the actual **published** PDF added by the user. Suggested path, if the user has not chosen one: `references/published_dynamic_trust_decay_2026.pdf`. Do not assume this path exists. Search by title and verify that the PDF says **Cluster Computing (2026) 29:725** and contains **published Table 3** with `sigma_noise = 0.052`, `delta = 3.0`, and **method-specific `K = 1.19 / 31.5`**. If the published PDF is missing, **STOP** and request it; **never substitute the preprint**.
2. Record the published PDF's actual path, SHA-256 hash, page count, bibliographic metadata, and any discrepancies between the PDF and this task brief. **If the two disagree, the PDF wins**; record and explain the correction rather than silently following this brief.
3. Inventory the repository before editing: `dtd/`, `experiments/`, `experiments/ablations/`, `tests/`, `iot/`, `benchmark/`, `audit/`, `results/`, `README.md`, `narrative.md`, `PAPER_IMPLEMENTATION_REPORT.md`, all phase reports, frozen baselines, configuration files, and reproducibility scripts, **only insofar as they actually exist**. Do not invent files or assume a report's claims have been verified.
4. Preserve the current reproducible state: capture Git SHA and dirty status; use a new branch or dedicated worktree; do not overwrite old reports, raw results, or frozen baseline outputs. If the worktree is dirty, create a documented snapshot or request direction before modifying any unrelated work.
5. Build a **published-paper traceability matrix** (`reports/published/PAPER_TO_CODE_MATRIX.md`) listing *each published equation, definition, algorithm step, figure, table, experiment, theorem, and limitation*; the corresponding implementation file/function/test; expected output; source page/section; current status; and discrepancy.
6. Design the smallest maintainable changes to the existing engine. Preserve the IoT/VAD-Trust extensions and legacy regressions, but **do not let them influence published-reproduction profiles**.

### 0.2 Rules of evidence

Use four explicit labels in code comments, configuration manifests, and reports:

- **PUBLISHED:** Stated in the journal PDF, with exact page/section/table/equation reference.
- **ASSUMPTION:** Required for execution but not determined by the paper; assign an `A-xx` ID, explanation, and primary/sensitivity variants.
- **DERIVED:** Mathematical consequence computed from the published equations. Show derivation or test.
- **EXTENSION:** Additional experiment, baseline, or engineering feature not claimed by the paper.

Do not label a quantity PUBLISHED just because it appears in existing `narrative.md` or previous phase reports. Distinguish a *reproduced trend* from *reproduced values*. Different random seeds, unavailable historical data, and unstated preprocessing may prevent exact numeric equality.

### 0.3 Completion and honesty requirements

- **Complete implementation** means published computational components, their tests, and (if pursuing full-system coverage) the Solidity contract and gas benchmarks; **not** that the published theorems or numbers necessarily hold.
- **Experimental reproduction** means rerunning the published design with defensible, frozen, documented assumptions and reporting actual outcomes, including negative findings.
- **Theorem validation** is independent from implementing the update rule. A counterexample must be retained, not fixed by editing results.
- Do not use paper results as an optimization objective. No parameter search over `K`, `theta`, `beta`, FPR window, seed sets, or MIS strategy may select the version closest to the paper without declaring that as **post hoc exploratory fitting**; such a fit is **not an independent reproduction**.
- Never present an alternative time-averaged cumulative baseline as the paper's Equation 2.
- Do not silently count a malicious oracle already flagged *before* its attack as newly detected at TtD = 1.
- Every chart/table should be regenerated from stored raw trial-level results, not hand-entered or manually adjusted.
- Do not remove failing tests, counterexamples, old results, or awkward diagnostics to make the reproduction look successful.

---

## 1. Correct published specification and targets

These are **published-version reference points** to check against the actual PDF (the PDF takes precedence if this transcription has a mistake).

### 1.1 Main equations and algorithm

| Published item | Requirement | Publication location |
|---|---|---|
| Eq. (1) | `S_i,t = exp(-wbar_i,t / K)`; `wbar_i,t = (1/|C_t|) * sum_{j in C_t} w_i,j,t` | Section 3.1, PDF page 5 |
| Eq. (2) | **Literal static cumulative:** `w_i,j,t = w_i,j,t-1 + abs(x_i,t - x_j,t)` | Section 3.1, p. 5 |
| Eq. (5) | Flash-crash **variance**: `sigma_crash^2 = gamma * sigma_normal^2` | Section 3.2.2, p. 5 |
| Eq. (9) | AEWMA: `w_i,j,t = (1-alpha_t) * w_i,j,t-1 + alpha_t * abs(x_i,t - x_j,t)` | Section 4.1, p. 6 |
| Eq. (10) | `sigma_t = sqrt((1/N) * sum_k (x_k,t - mean(x_t))^2)`; **population** SD | Section 4.1, p. 6 |
| Eq. (11) | `alpha_t = alpha_base / (1 + beta * sigma_t)` | Section 4.1, p. 6 |
| Eq. (12) | Optional/recommended normalized sensitivity: `beta = beta_star / sigma_normal`, so `alpha_t = alpha_base/(1+beta_star*(sigma_t/sigma_normal))` | Section 4.1.1, p. 7 |
| Eq. (13) | If `S_i,t < tau`, penalty `= Stake_i * (1-exp(-lambda*wbar_i,t))` | Section 4.2, p. 8 |
| Algorithm 1 | Volatility → alpha → all pairwise weights → greedy MIS → trust → thresholded slashing → median of selected reports | Section 4.2, p. 8 |
| Section 4.3 | **Greedy minimum-current-degree independent set**, deterministic node-index tie-break | Section 4.3, pp. 8–9 |
| Eq. (14) | Theorem 1 asserts `lim E[w_i,j,t] = mu_d`; this is a **claim to test**, not an invariant to enforce | Section 5.1, p. 9 |
| Eq. (15) | Theorem 1's unrolled weighted-sum expression | Section 5.1, p. 9 |
| Eq. (16) | Theorem 2's finite TtD upper bound; test for missing conditions | Section 5.1, p. 9 |
| Eq. (17) | Theorem 3's FPR-suppression bound; test proof and counterexamples | Section 5.2, p. 9 |
| Eq. (18) | **Published revised recovery formula involving `K`, `epsilon`, `S_pre`, `E0`** | Section 5.2, p. 9 |
| Eq. (19) | Solidity fixed-point adaptive-alpha form | Section 6.1, p. 10 |
| Eq. (20) | Claimed `O(1)` storage per edge | Section 8.1, p. 14 |

**Algorithm semantics:** The published Definition 2 refers to a *maximum* independent set, but Section 4.3 and Algorithm 1 explicitly implement **greedy minimum-degree extraction**. Use greedy as the **primary reproduction**. Retain exact MIS only as an independently labeled diagnostic/alternative. Log both selected sets, their sizes, membership differences, and downstream trust changes.

**Algorithm inconsistency:** Printed Algorithm 1 contains a step `mu_t <- median(X_t)` whereas Eq. (10) explicitly defines `mu_t` as the **arithmetic mean** for population standard deviation. Also the final consensus is a median. Implement population SD centered at the **mean** as the primary Eq. (10) specification, keep the final consensus **median**, and record a median-centered deviation alternative only as a sensitivity test. Inspect the actual PDF image before coding this conflict.

### 1.2 Published Table 3: default scenario parameters

| Setting | Published value |
|---|---:|
| Number of oracle nodes `N` | **20** |
| Malicious nodes `A` | **3** |
| `alpha_base` | **0.8** |
| Volatility sensitivity `beta` | **1.0** (raw versus `beta_star` is ambiguous; test both) |
| Slashing threshold `tau` | **0.4** |
| Honest report **noise standard deviation** `sigma_noise` | **0.052** |
| Attack magnitude `delta` | **3.0** |
| Trust scaling for AEWMA `K_aewma` | **1.19** |
| Trust scaling for cumulative static `K_static` | **31.5** |
| Attack switch | **Round 100** |
| Simulation length | **140 rounds** |
| Monte Carlo trials | **100** for main comparison |

**Important:** The published Table 3 footnote says `K` is calibrated separately for the two methods so their honest-node baseline trust is comparable. Use the **published numerical constants directly** for primary reproduction, not a new shared `K` formula. You may separately investigate the calibration rationale and its consequences; label this sensitivity analysis. Do not alter the published `K` values to improve agreement.

### 1.3 Published experimental targets (not assertions of success)

| Experiment | Published setup/outcome to compare |
|---|---|
| **E1 / Fig. 3 / Table 4** | Whitewashing at round 100; **static TtD `8.5 ± 0.6`**, **AEWMA `1.7 ± 0.5`** rounds; ~80% reduction. The paper's TtD is **inclusive**: first malicious round means TtD = 1. |
| **E2 / Fig. 4 / Table 4** | Volatility `gamma = 1...5`; at 5×, **static FPR `6.9% ± 8.5%`**, **AEWMA FPR `0.06% ± 0.59%`**. Paper reports near-zero FPR at 1×. |
| **E3 / Fig. 5** | Flash crash over **rounds 75–85**, **50× variance** described in Section 7.3; **100 runs in published version**; AEWMA pre-crash trust ~0.94; reported recovery `4.7 ± 0.8` rounds to tolerance `epsilon=0.01`; static post-crash trust ~`0.22 ± 0.03`. |
| **E4 / Fig. 6** | Sensitivity grid `beta ∈ [0.1, 2.0]`, `gamma ∈ [1, 5]`, **100 combinations**, **50 runs per combination** (5,000 total); paper claims low-FPR plateau around normalized `beta_star ≈ 1`, with a suggested safe region `beta_star ∈ [0.8, 1.3]`. |
| **E5 / scalability** | `N ∈ {10,20,50,100}`, adversary proportion 15%, **50 runs per size**. Published AEWMA TtD **`1.0 ± 0.0`, `1.8 ± 0.4`, `1.7 ± 0.5`, `1.9 ± 0.3`** respectively. FPR at 5× reportedly below 0.15%, including `0.12%` at N=100. Pairwise updates at N=100 = **4,950**. |
| **E6 / coordinated attackers** | `A ∈ {3,5,7}` of 20, attack switch at 100. Published AEWMA TtD **`1.7 ± 0.5`, `2.0`, `2.0`**; static baseline ~`8.4` to `10.7` rounds as attacker count rises. |
| **Table 2 / Solidity** | Published gas measurements under Hardhat / Solidity 0.8.19 / compiler optimizer 200 runs / N=20; see Section 8 below. |

Do **not** reuse the earlier preprint's E1/E2/E3/E5/E6 numerical targets, experiment counts, recovery formula, or equation numbers. This project must report the **journal version** accurately.

---

## 2. Mandatory assumption and ambiguity register

Create `reports/published/ASSUMPTION_REGISTER.md` and a machine-readable `reports/published/assumptions.yaml`. **Do not omit any ambiguity just because an existing implementation chose an answer.** Each assumption must include:

`ID | paper quote/page/figure | why unresolved | exact primary choice | alternatives | justification independent of paper results | code/config key | tests | affected figures/metrics | observed sensitivity | status`.

The following entries are the **minimum register**. Choices below are **provisional instructions**, not statements from the paper. If a closer reading of the supplied PDF resolves an item, replace its ASSUMPTION status with PUBLISHED and cite it.

| ID | Issue | Provisional primary implementation choice | Required alternative/check |
|---|---|---|---|
| **A-01** | Eq. (11) raw `beta=1` vs Eq. (12) normalized `beta_star≈1` and Section 8's normalized-safe-zone language | Two equally important *predeclared published profiles*: `journal_raw_beta` uses `beta=1` directly; `journal_normalized_beta` uses `beta_star=1` and `beta=1/sigma_normal`. Neither can be labeled the paper's actual simulation without evidence. | Record measured alpha distributions under both, including calm-state alpha, and compare E1–E6 without outcome-based selection. |
| **A-02** | Calibration of `sigma_normal` for Eq. (12): historical baseline/window not fixed | Estimate as **median cross-sectional population SD** over a **pre-event, attack-free 30-round calibration prefix**, then freeze during each evaluation. Make 30 rounds an explicit assumption, *not* a claimed paper value (paper gives 30 days only as an example). | Test different nonleaking prefixes/windows; calibration from separate seed/period; preserve exact samples and hashes. Verify no crash/attacker data enters calibration. |
| **A-03** | Eq. (5) multiplies **variance** by `gamma`, while Section 7.1 says **standard deviation** increases by `gamma` | `journal_variance_gamma`: report SD multiplied by `sqrt(gamma)`, literal Eq. (5). | `journal_std_gamma`: report SD multiplied by `gamma`, literal Section 7.1. Report both, independent of beta profile. Distinguish the 50× E3 description from 5× E2. |
| **A-04** | Conflict threshold `theta` is not specified in published Table 3 | Use legacy `theta=3 * mu_d` **only as a clearly labeled predeclared assumption**, with `mu_d` estimated from independent calm baseline reports. Hold the resulting numerical theta fixed throughout each method's run unless PDF instructs otherwise. | Fixed absolute theta vs method-aware/scale-normalized threshold; multiplicative sensitivity (e.g. 2/3/5/10 times calibration disagreement). Do not tune for matching FPR or TtD. Log graph density and MIS size. |
| **A-05** | Definition 2 calls for a maximum independent set, but published algorithm/contract uses greedy minimum-degree | **Greedy minimum-degree** with deterministic node-index tie-breaking for published primary. | Exact maximum independent set as audit only; compare outputs and how selection differences change trust/flags. |
| **A-06** | Trust average includes `j=i` when `i∈C_t`, but self-weight is zero; zero/absent consensus handling unspecified | Implement Eq. (1) literally with denominator `|C_t|` and `w_i,i=0`. For `N>=1` with eligible reports, ensure greedy returns a nonempty set. | Alternative self-excluded denominator only as a sensitivity check. For all-absent input, define and test an explicit no-consensus policy, never silently divide by zero. |
| **A-07** | Figure 2 orders trust before MIS; Algorithm 1 computes MIS before trust | Follow **Algorithm 1**, because Eq. (1) requires `C_t`. | Record figure contradiction; no undocumented cyclic/previous-round consensus substitution. |
| **A-08** | Algorithm 1 says calculate `mu_t` as median, Eq. (10) uses arithmetic mean | Population SD centered at **mean** for volatility; **median** for output consensus. | Median-centered deviation as an explicit extension; never conflate it with Eq. (10). |
| **A-09** | Attack switch: text says `T_switch+1`; experimental text says attack at round 100; Python may be zero-indexed | Label public rounds 1..140; for E1 primary treat **round 100 as first malicious round**, consistent with Figure 3/Table 3; log absolute and post-switch indices. | Also run first malicious round 101 sensitivity. Assert TtD=1 means first *actually malicious* round. |
| **A-10** | Attack reports may be `y+delta` exactly or include per-oracle noise on top | Primary literal Section 3.2: malicious report `y_t+delta` from first attacked round; honest reports `y_t+epsilon`. | Sensitivity `y_t+delta+epsilon` for attackers; clearly label. Coordinated attackers should be aligned in sign by default; vary separately as extension. |
| **A-11** | Historical ETH/USD data: data source named (Chainlink/CoinGecko), but dates, cadence, feed construction, and preprocessing unavailable | Attempt a provenance-preserving reconstruction **without guessing or presenting substitute data as exact**. If unavailable, use clearly labeled deterministic synthetic common ground truth for *simulation-only approximate* reproduction. | Where possible acquire datasets legally, store source/date/units/resampling/missing handling/checksum. Test translation invariance of pairwise differences under purely additive report generation; do not assert data irrelevance under other noise models. |
| **A-12** | How E2 volatility is applied in time and what constitutes its FPR window is not fully specified | For the primary Table 3 / Table 4 scenario, make the volatility episode **public rounds 100–139 inclusive** (the post-switch interval) and compute **per-run percentage of distinct honest oracles ever flagged during that episode**. This window is an **ASSUMPTION, not a published fact**; freeze it before inspecting outcomes. | Also report end-of-episode FPR, per-round mean FPR, fraction of flagged honest-node-rounds, and all-run pooled counts. Predeclare sensitivity windows including rounds 75–85 (E3-style transient event) and a constant-volatility full run (rounds 1–140). Never pick a result-fitting window. |
| **A-13** | E2: Section 3.2.2 describes **no attackers**, but Table 3 uses 3 attackers and Table 4 explains 0.06% with **17 honest oracles** | For reproducing Table 4's denominator, primary E2 profile has **3 designated attacker identities** (17 honest), each switching to `y+delta` on public round **100** and remaining active during the assumed rounds-100–139 FPR window. This joint attack+volatility design is **ASSUMPTION**, not a confirmed paper setup. | Run a separate all-honest `A=0` flash-crash test as Section 3.2.2's literal scenario, and a 3-designated-attacker but *dormant throughout the volatility window* sensitivity. Never mix denominators 17 and 20 without labeling. Check all interpretations before asserting paper's FPR method. |
| **A-14** | FPR statistics: count at least once, end-of-window, or across node-rounds; exact aggregation unspecified | Primary per-trial FPR: `100 * #distinct honest oracles flagged at least once during predefined window / #honest oracles`; average across 100 trials; report trial SD and 95% CI **separately**. | Provide all variants, plus numerator/denominator, flags over time, and stake loss. Paper's `0.06%` can arise from 1 distinct flag among 17 honest nodes in 100 trials, but this does **not** establish the paper's precise time window. |
| **A-15** | `lambda` in Eq. (13), stake initialization, repeated penalties, removal of slashed nodes | Primary simulation: initial numerical stake `1.0`; default `lambda=1/K` **labeled assumption**; apply penalty to the current stake each flagged round; do **not** remove oracles unless the paper/contract explicitly does so. | Compare one-time vs repeated slashing and optional removal as explicit extensions. Log cumulative honest stake loss and any effects on subsequent graph computations. On-chain default min stake = 1 ETH as published. |
| **A-16** | Initial weights, warm-up, truth/noise generation, exact trial seeds | Initialize pairwise weights to zero; fixed independent RNG streams for truth, per-node noise, and attack; predeclare e.g. seeds 0..99. Use matched generated reports for all methods. | Check startup transients and an optional honest burn-in; do not discard first rounds post hoc. |
| **A-17** | Static baseline: Equation 2 vs alternate time-average interpretation in old repository | **Literal cumulative Eq. (2)** with published `K_static=31.5`; no average/decay in the weight update. | Retain a **separately named, non-paper time-averaged baseline** for diagnostic comparison only. Also check whether theta has comparable meaning under cumulative and AEWMA weights; never silently normalize the cumulative baseline. |
| **A-18** | Some published comparisons report FPR against a static baseline that is already flagged during benign training | Always report benign pre-event flag rate and pre-attack trust distribution for both methods, in addition to event FPR. | Show conditional FPR among previously unflagged oracles separately. Do not credit a method with correct detection if it simply flags everyone. |
| **A-19** | `N=10` and `N=50` cannot have exactly 15% integer attackers in E5 | Primary round-half-up: 2 and 8 attackers, with exact realized ratios. | Also evaluate floor counts 1 and 7; give a supplementary `N=40,60` experiment with exactly 15% attackers. Keep extension out of headline paper table. |
| **A-20** | Published source code, exact environment, hardware/seed details not fully specified by narrative | Build independent implementation and pin modern dependencies; record platform, Python, compiler, optimizer, contract EVM/fork, hardware. | Compare against authors' official artifact **only if user separately approves**; never use it as a way to reverse-engineer numerical targets without disclosure. |
| **A-21** | Exact initial trust, penalty rounding, even-member consensus median, no-consensus/absent reports | Start from published formulas; use arithmetic mean of two central observations for even-size median, unless code or PDF states otherwise. Log exceptional states. | Tests for empty input, ties, numerical overflow/underflow, threshold equality, all-disagree graph, and slashing on exact boundary `S=tau` (must **not** slash: condition is `< tau`). |
| **A-22** | Comparison of statistical quantities | Use trial-level arithmetic mean and **sample SD**, label 95% CI method (e.g. Student-t or bootstrap, frozen in advance). | Report per-attacker vs per-trial aggregation distinctly. Censored undetected attackers should not disappear from denominator. Do not confuse SD with CI. |

**Required profiles (factorized rather than combinatorially duplicated source code):**

- `journal_raw_beta__variance_gamma` — literal Eq. (11) with `beta=1`, Eq. (5) variance scaling.
- `journal_raw_beta__std_gamma` — Eq. (11), Section 7.1 standard-deviation scaling.
- `journal_normalized_beta__variance_gamma` — Eq. (12) normalized beta, Eq. (5) variance scaling.
- `journal_normalized_beta__std_gamma` — Eq. (12) normalized beta, Section 7.1 standard-deviation scaling.
- A **non-paper** `diagnostic_time_averaged_static` comparator, only alongside the true published cumulative comparator.

The four journal profiles should use **the same underlying reports where mathematically comparable**, and published `K`/noise/attack values. Produce one summary matrix across profiles. Do not choose a winning profile based solely on numeric closeness to the published chart.

---

## 3. Execution phases and mandatory review checkpoints

Implement sequentially. At the end of **every phase**, write the required report with actual commands, versions, files touched, tests, raw result links, unresolved issues, and the next phase's dependencies. **STOP for a user review after Phases 0, 2, 3, 6, and the optional on-chain phase**. In that message, explicitly ask the user to provide/upload the phase report for independent review before proceeding. If the user has already authorized uninterrupted execution, still produce these reports but do not misrepresent them as reviewed. If a critical issue is unresolved, stop even outside a scheduled gate.

### Phase 0 — Published-paper intake and forensic baseline audit [STOP / REVIEW]

**Tasks**

- Verify exact published PDF and create immutable `reports/published/PUBLISHED_PAPER_MANIFEST.json` with SHA-256, title, DOI, page labels, source filename, Git revision, and extraction date.
- Extract Table 3 and Table 4 reference values directly from the journal PDF. Examine PDF images for Algorithm 1, Figures 3–6, and Table 2; textual extraction alone may miss equations or diagram ordering.
- Build the complete paper-to-code matrix and identify stale preprint references in code defaults, tests, plots, report labels, equations, figure names, and CI expectations. **Do not update the old report in place.** Archive or explicitly mark it `LEGACY: not a published-paper reproduction` where appropriate, keeping provenance.
- Inspect old `narrative.md` decisions D1–D15 (if present), frozen runs, `dtd/config.py`, `dtd/core.py`, `dtd/mis.py`, `dtd/simulation.py`, `experiments/v2/paper_experiments.py`, `theory/`, and tests against the *published* requirements; list every mismatch without assuming it is a defect until audited.
- Run the existing test suite **before editing** and capture the full results, environment, elapsed time, and existing failures. Do not edit unrelated baselines just to satisfy new tests.
- Fill every assumption-register entry above with a code mapping, an affected-claims list, and proposed tests. Add any further ambiguities found in the PDF.

**Deliverables**

- `reports/published/PHASE0_AUDIT.md`
- `reports/published/PUBLISHED_PAPER_MANIFEST.json`
- `reports/published/PAPER_TO_CODE_MATRIX.md`
- `reports/published/ASSUMPTION_REGISTER.md`
- `reports/published/assumptions.yaml`
- `reports/published/LEGACY_TO_JOURNAL_DIFF.md`: equation renumbering, corrected experiments, corrected assumptions, and relevant code/config mappings (do not cite or consult the old preprint; compare only legacy repository artifacts against the journal).

**Acceptance:** Paper verified; all outdated values found; existing state recoverable; assumption list complete enough to implement without hidden guesses. **Stop and request review of `PHASE0_AUDIT.md` and assumption register.**

### Phase 1 — Published-compliant numerical engine and deterministic unit tests

**Tasks**

1. Build clean, explicit config types separating published constants, assumptions, and optional experiments. Reject unknown configuration keys and physically invalid parameters (`K<=0`, invalid `N`, missing calibration, negative noise SD, etc.).
2. Ensure exact Equation (9), population Equation (10), Equation (11), normalized Equation (12), Equation (1), Equation (13), and static Equation (2). Pairwise weights must remain symmetric, finite and nonnegative; diagonal zero; no unintended use of past truth, future reports, or test-set labels.
3. Implement greedy MIS min-degree **on the active thresholded graph**, removing each selected vertex and its current neighbors at each iteration; deterministic numeric node-index tie-break; log selection order. Do not confuse greedy *maximal* with exact *maximum*. Use exact MIS only for audits.
4. Follow Algorithm 1 ordering. Use the **selected consensus set** for trust and final report median; keep self-contribution handling exact. Ensure slashing only after the trust score is computed and only for `S<tau`.
5. Maintain an **independent slow reference implementation** of a round (not calls to the same optimized helpers). Compare every intermediate value in two hand-checked rounds: report vector, volatility, beta, alpha, edge weights, conflict edges, selected set, average weights, trust, flags, per-round slashing, remaining stake, median.
6. Distinguish underlying graph/algorithm effects from trust-scale effects: `theta`, `K_aewma`, and `K_static` must be independent, explicit, and traced.
7. Add tests for: unit/report-scale changes; translating the common truth; alpha monotonicity as volatility rises; beta-normalization behavior; sigma=0; all-equal reports; all-disagree reports; exact threshold ties; permutation behavior and deterministic tie-break; even/odd consensus size; repeated slash; no eligible reports; constant-alpha EWMA; and greedy-vs-exact disagreement cases.
8. Keep all existing IoT code operational. Backward compatibility can be achieved with separate profiles rather than changing legacy test fixtures.

**Deliverables**

- Code/config diff and unit/reference test suite.
- `reports/published/PHASE1_ENGINE.md` containing the exact source equation mapping, at least one full hand-calculated round, and greediest-vs-exact MIS counterexample.
- Machine-readable golden intermediate-round trace under each journal beta profile.

**Acceptance:** All published algorithm steps implemented as specified/explicitly assumed; no old parameter values silently inherited; all new reference checks pass; existing baseline regressions remain either passing or documented with reason.

### Phase 2 — Published data generation, calibration, statistics, and measurement protocol [STOP / REVIEW]

**Tasks**

1. Implement Table 3 defaults **exactly**: `N=20, A=3, alpha_base=0.8, beta or beta_star=1, tau=0.4, sigma_noise=0.052, delta=3, K_aewma=1.19, K_static=31.5, switch=100, T=140, runs=100`.
2. Make beta normalization, gamma semantics, `theta`, and E2 active-attacker count **configuration switches with printed manifest values**, not magic constants.
3. Write a deterministic generator for honest `x_i,t = y_t + epsilon_i,t` with independent Gaussian `epsilon` having **SD 0.052**, and whitewashing/coalition variants. Record whether the bias replaces or augments the noise. Use same per-trial reports across all algorithms within a scenario; tests should compare hashes.
4. Historical ETH/USD reconstruction: identify exact source and sampling details *if possible*. If not, **record unavailability** and maintain the synthetic-truth surrogate with separate provenance. Quantify under what assumptions common ground truth cancels from disagreements; do not assume equivalence if noise scales with price or external shock model is not additive.
5. Freeze seed list, noise generation, report snapshots, pre-event calibration window, threshold derivation, attacker identity selection, trial aggregation, detection censoring, and event/FPR windows **before viewing final E1/E2 outputs**.
6. Implement standardized metric functions with unit tests: inclusive TtD; detection coverage; pre-attack flags; event-ever FPR; endpoint FPR; node-round FPR; FPR by time; per-attacker/per-run denominators; stake lost by honest oracles; average trust and per-node recovery; mean/SD/95% CI.
7. Generate independent verification examples showing that 1 falsely flagged distinct honest oracle out of 17 honest per trial, in exactly 1 of 100 trials, yields mean event FPR approximately `0.0588%` and per-run SD approximately `0.588%`. Treat this as a numerical consistency check, **not** evidence of the authors' window definition.
8. Write validation for event injection: empirical noise variance ratios within sampling error; use known RNG draws scaled deterministically where helpful to compare variance vs SD interpretations.
9. Implement atomic raw result storage keyed by trial seed and exact config/PDF hash; support idempotent re-runs and resumes without silently overwriting old results. Include no-future-data and no-calibration-leakage tests.

**Deliverables**

- `reports/published/PHASE2_PROTOCOL.md`
- `reports/published/PRE_REGISTERED_EXPERIMENTS.yaml`
- `reports/published/REPORT_GENERATOR_CHECKS.md`
- Sample generated reports/traces, test results, and dataset-provenance manifest.

**Acceptance:** All inputs and metric definitions fixed and independently checkable, paper-specific `K` and noise applied, uncertainty explicitly recorded. **Stop and request review of the protocol and assumption choices before headline runs.**

### Phase 3 — Critical headline reproduction: E1 and E2 [STOP / REVIEW]

**E1: Whitewashing/Figure 3/Table 4**

- Execute 100 independent trials for 3 whitewashing attackers in 20 nodes with published settings; separately log first-malicious-round=100 and 101 interpretations.
- Run true cumulative static (Eq. 2, `K=31.5`) and AEWMA (`K=1.19`) on *exactly the same reports*, first with greedy MIS. Keep exact MIS and time-averaged static strictly labeled diagnostics.
- Produce representative individual trust curves, shaded across-run trajectories, threshold crossing markers, attacker-level TtD, per-run means/SD/95% CIs, detection coverage, and **pre-attack honest/attacker flag rates**.
- Compare reference values `8.5 ± 0.6` static and `1.7 ± 0.5` AEWMA. Log whether changes are caused by K, beta, theta, noise, graph membership, data, or off-by-one indexing.
- If static flags attackers before switching, record **pre-existing classification** rather than counting it as a fresh fast detection.

**E2: Volatility/Figure 4/Table 4**

- Execute `gamma=1,2,3,4,5`, 100 trials per gamma per **predeclared** journal profile, including both `A=3` (17 honest) and the separately labeled `A=0` flash-crash variant.
- Hold matching trust scales and report datasets for each algorithm; verify which nodes are honest in each round, and how attack rounds interact with the volatility evaluation window.
- Report, at each gamma: `# flagged honest`, denominator, ever-FPR, endpoint-FPR, node-round FPR, per-run mean/SD/CI, pre-event FPR, min/median trust, average/min alpha, fraction crossing `tau`, and **actual honest stake slashed**.
- Compare journal Table 4 `6.9% ± 8.5%` static vs `0.06% ± 0.59%` AEWMA at 5×; do not conflate with old results.
- Produce a **four-profile comparison matrix** (`beta raw/normalized × gamma variance/SD`), keeping the *same* predeclared `theta` policy. If the result reverses, that is a documented substantive finding.
- Add diagnostics: alpha-vs-volatility curves, weights/trust distributions, conflict density, MIS size and composition, and whether one marginal crossing produces several graph-induced flags.

**Deliverables**

- `reports/published/PHASE3_E1_E2_HEADLINES.md`
- `results/published/<run_id>/e1_trials.csv`, `e2_trials.csv`, `e1_traces/`, `e2_traces/`, per-profile plots, and a summarized comparison CSV.
- `reports/published/E1_E2_DISCREPANCY_ANALYSIS.md`: every difference, strongest supported hypothesis, test separating hypotheses, outcome, unresolved items, confidence level.

**Acceptance:** Correct experimental implementation, reproducible raw data, transparent pre-attack false flags and FPR denominators, all profiles evaluated. **Numerical closeness is NOT an acceptance condition. Stop and request independent review of E1/E2 before continuing.**

### Phase 4 — E3 recovery and E4 beta sensitivity

**E3 / Figure 5**

- Use published `N=20`, crash rounds 75–85, stated **50× variance**, `epsilon=0.01`, and **100 runs**, with predeclared inclusion/exclusion of boundary rounds. If PDF conflicts, log both interpretations. Keep `A=0` no-attacker scenario as the literal flash-crash threat case, plus an additional distinctly labeled E3 stress test with attackers if useful.
- Reproduce the published baseline pre-crash trust (~0.94) and recovery measurement (4.7 ± 0.8 rounds) as **comparison targets**, not fitted outputs. Show pre-crash trust by method and full trust curve.
- Evaluate recovery **both for mean-over-trials trajectory and for each oracle in each trial**; define the exact first round of recovery and whether crossing the tolerance once vs staying within it counts. Report fraction recovering by 3, 4, 5, and 10 rounds, nonrecoveries, and 95% CIs.
- Compare static trust near `0.22 ± 0.03` in the published journal. Diagnose method, window, and calibration discrepancies.
- **Critically:** measure all honest threshold crossings and stake losses during the crash, even if post-crash trust returns to normal; recovered trust must never be equated with restored collateral.

**E4 / Figure 6**

- Generate full 100-cell `(beta, gamma)` grid; 50 runs each, 5,000 runs per required primary grid. Be explicit whether the horizontal beta axis represents raw `beta` or normalized `beta_star`; do not silently mix them.
- Produce FPR heatmaps with fixed axes, confidence/variance summaries, and detection-time curves vs beta under the **same** configs.
- Test whether the paper's proposed low-FPR region near `beta_star≈1` actually minimizes FPR **subject to an acceptable TtD**. Do not declare an optimum using FPR alone.
- Record if TtD is pinned at 1 round for all beta values. Run a **separately labeled EXTENSION** with smaller attack magnitudes to check whether saturation hides a speed trade-off.

**Deliverables:** `PHASE4_E3_E4.md`, all profiles' Figure 5–6 reproductions, recovery-per-node CSV, flag-and-stake harm table, sensitivity grid CSV, and new tests. Do not report an average-curve recovery as a per-node guarantee.

### Phase 5 — E5 scalability and E6 coordinated attacks

**E5**

- Reproduce `N={10,20,50,100}`, 15% adversary target, 50 runs each; document exact integer attacker counts. Primary rounding: `2,3,8,15` (assumption A-19), and report rounding sensitivity.
- Compare journal TtD: `1.0,1.8,1.7,1.9` rounds. At 5×, journal AEWMA FPR reported under 0.15%, specifically 0.12% at N=100.
- Record **pairwise update count** `N(N-1)/2` (=4,950 for N=100), runtime/memory for edge updates, volatility, graph thresholding, greedy MIS, trust, slashing, and whole round. Plot wall-clock time against N and N², with hardware and warm-up detailed.
- Evaluate exact MIS separately. **Do not** claim complete algorithm worst-case `O(N²)` when exact MIS is the primary executed strategy. The published greedy path must be timed distinctly.
- Test honest-group selection and representation; report if attackers enter MIS as N grows.

**E6**

- Reproduce `A={3,5,7}`, `N=20`, switch round 100, matched input reports, 100 independent trials where not otherwise specified.
- Compare journal AEWMA TtD `1.7,2.0,2.0` and static `8.4...10.7` trend; log per-attack-round volatility, alpha, weight, MIS memberships, detection events, pre-attack flags, and attack coverage.
- Evaluate coalition consistency (attackers agreeing with each other), selected consensus group membership, and number of honest oracles falsely slashed. Do not equate large attack detection with Sybil resistance or formal Byzantine fault tolerance.

**Deliverables:** `PHASE5_E5_E6.md`, performance profiles, scaling plots, per-run coordination traces, and published-target comparison CSV.

### Phase 6 — Independently recheck **published** mathematical claims [STOP / REVIEW]

Do not copy verdicts directly from historical `THEORY_VALIDATION.md`. Re-derive the journal statements and correct equation numbering. For each theorem, state the exact quantifiers and assumptions, whether a proof or only a Monte Carlo observation is provided, and create regression tests for counterexamples.

1. **Definition 4 / Eq. (3): Reputation Inertia.** For literal cumulative Eq. (2), check whether the claimed relative trust sensitivity decays like `1/t` or instead remains tied to `exp(-Delta/K)`. Keep time-average as a separate model. If the proof mixes the models, explain mathematically.
2. **Property 1 / Eq. (6): Responsiveness.** Assess bounds for small and large delta; handle negative/log-domain and unspecific epsilon; do not imply arbitrary attacks are detectable.
3. **Property 2 / Eq. (7): Volatility tolerance.** Identify that an existential `c>0` may be insufficient to state a meaningful uniform reduction; evaluate fully specified versions instead of calling a vacuous bound proven.
4. **Property 3 / Eq. (8): Self-healing.** Test per-node recovery, mean trajectory, and noisy no-crash control separately.
5. **Theorem 1 / Eqs. (14–15): AEWMA convergence.** Test constant alpha, adaptive alpha correlated with disagreement, and counterexamples. Under appropriate independent stationary rounds, the stationary expected value can be `E[alpha*d]/E[alpha]`, not `E[d]`. Check the missing initial-state term in finite-horizon unrolling and the claim of a uniform positive `alpha_min` under Gaussian fluctuations.
6. **Theorem 2 / Eq. (16): Bounded TtD.** Build a deterministic low-delta example in which the steady-state trust never crosses `tau`. Note that EWMA increments are `alpha_t*(d_t - w_t-1)`, not an unconditional `alpha_min*delta`. Test any sufficient attack-size and graph assumptions *as new conditional propositions*, not by pretending they appear in the published theorem.
7. **Theorem 3 / Eq. (17): FPR suppression.** Independently inspect the proof: weighting current disagreements less does not imply the same multiplicative bound on a threshold-crossing probability. Also **cumulative** Eq. (2) is not an EWMA with `alpha=1`. Test any counterexample against a clearly specified baseline and FPR metric; distinguish invalid proof, tested violation, and universal mathematical disproof.
8. **Theorem 4 / Eq. (18): Published revised recovery bound.** Use **the journal formula**:

   ```text
   R_recover <= ceil( ln((K*epsilon)/(S_pre*E0)) / ln(1-alpha_base) )
   ```

   The paper's example states approximately `K=1.19`, `epsilon=0.01`, `S_pre=0.94`, `E0=2.9`, `alpha_base=0.8`, giving **4 rounds** for the approximate mean trajectory. Inspect assumptions: alpha after crash not necessarily equal to alpha_base under nonzero normal volatility; finite-round noise prevents deterministic per-node guarantees. Report the paper's observed `4.7 ± 0.8` rounds separately from the claimed theoretical bound.
9. **Proposition 1 / Sec. 4.3.** Verify deterministic cluster-separation assumptions imply greedy MIS selects all honest nodes; test cases outside assumptions and distinguish an independent set that is *maximal* versus *maximum*. Check set membership as well as size.
10. **Complexity/Eq. (20).** Show AEWMA has O(1) stored state **per edge**, but that literal cumulative Eq. (2) also admits a running sum with O(1) per-edge storage. Do not claim it requires O(t) without specifying a stored-history variant.

**Deliverables**

- `reports/published/PHASE6_THEORY.md`
- `reports/published/THEOREM_VERDICT_MATRIX.csv`: statement, publication page/equation, preconditions, proof audit, deterministic counterexample or statistical check, verdict, limitations, test path.
- Minimal standalone scripts/tests for all deterministic counterexamples with printed intermediate values.

**Acceptance:** Every proof and counterexample independently checked and classified. **STOP and request review of this theorem report before writing final scientific claims.**

### Phase 7 — Optional full-system reproduction: Solidity and Table 2 [STOP / REVIEW]

**Scope choice:** Only required if the user's objective includes **complete system/on-chain coverage**, not necessary to honestly report a simulation-only reproduction. If the user wants complete-paper coverage, do this phase; otherwise mark it explicitly out of scope.

- Reproduce Solidity ≥0.8.19 with 18-decimal fixed-point arithmetic, published `computeAlpha`, edge updates, Taylor-series approximation for `exp` in trust/penalty, reporting, registration, staking, complete-round execution, deterministic greedy minimum-degree `extractMIS`, and slashing. Do not copy the authors' code without separate permission; implement from published listings and requirements.
- Build Hardhat deployment/tests and specify exact compiler version, optimizer runs (**200**), Hardhat version, EVM hardfork/fork rules, storage-warmth conditions, and local machine. The gas costs depend on environment; exact equality is not guaranteed.
- Test **on-chain and Python numerical parity** with controlled fixed-point scaling and tolerances, particularly around `tau`, `theta`, and small exponential values. Test repeat slashing, boundary conditions, off-by-one indices, zero-value, ownership/caller restrictions, and event behavior.
- Check every function's mutability, event emission and compiled-bytecode behavior; if the contract as literally shown in the journal cannot compile or behaves inconsistently, document the minimum corrective patch **separately** without claiming the patch is the printed implementation.
- Publish a table against journal Table 2 gas targets:

  | Function | Journal gas |
  |---|---:|
  | `registerOracle()` | 112,450 |
  | `submitReport()` | 64,830 |
  | `_calculateVolatility()` | 48,200 |
  | `_calculateAdaptiveAlpha()` | 5,120 |
  | `_updateEdgeWeight()` | 12,350 |
  | `_calculateTrustScore()` | 8,740 |
  | `_slashOracle()` | 21,600 |
  | `completeRound()` | 2,847,000 |
  | `extractMIS()` | 186,500 |

- Separate gas measurements of individual operations from a full transaction's measured gas; log warm/cold storage effects and compiler changes. Distinguish real gas from off-chain Python operation counts.
- Ensure no hidden requirement to deploy on a public chain; a local reproducible Hardhat environment is adequate for the paper's stated simulation/testnet scope.

**Deliverables:** `reports/published/PHASE7_SOLIDITY.md`, Solidity source, ABI/artifacts, Hardhat tests, `GAS_VS_TABLE2.csv`, detailed compiler/EVM/environment manifest, on-chain/Python parity tests. **Stop and ask for this report to be reviewed.**

### Phase 8 — Final independent reproduction package

- Regenerate all journal comparison figures/tables from raw data; do not hand-edit results or the output of statistical tools.
- Produce `reports/published/FINAL_REPRODUCTION_REPORT.md` containing: exact reference PDF hash; code Git hash; versions; dataset provenance; configurations; assumptions; differences from journal; results by experiment; theorem findings; unresolved issues; statistical uncertainty; matched versus mismatched results; limitations; how to rerun; and whether Solidity was included.
- Summarize **paper claim → exact paper value → our value → absolute/relative error (where meaningful) → CI → same metric? → status**. Never compare FPR figures with different definitions without an explicit warning.
- Include all primary journal profiles in the report, not just the best-looking one. Sensitivity outcomes belong alongside the primary results.
- Perform a clean-room rerun from pinned dependencies. Verify generated plots and tables can be regenerated using only README commands and committed/available input data. Create an auditable run manifest listing hashes for all inputs/outputs.
- Keep existing frozen IoT experiments intact; if they use older assumptions, label them as **extensions**, not evidence that journal E1–E6 match.
- Make your conclusions conservative: `MATCHES`, `APPROXIMATES`, `DIRECTION ONLY`, `DOES NOT REPRODUCE`, `AMBIGUOUS/NOT IDENTIFIABLE`, `NOT RUN`, `OUT OF SCOPE`.

**Deliverables:** final report; all comparison CSVs; figures; raw trial summaries; verified code/test reproducibility instructions; assumptions ledger; theorem verdict matrix; documented changed files; outstanding action list.

---

## 4. Minimum test and audit coverage

A claimed published reproduction requires these checks in addition to whatever tests already exist:

| Check | Required behavior |
|---|---|
| `test_published_table3_defaults` | Exact Table 3 constants, per-method K, proper noise SD and trial counts |
| `test_alpha_raw_vs_normalized` | Correct Eq. (11)/(12) and no accidental mixing of `beta` with `beta_star` |
| `test_gamma_variance_vs_std` | `sqrt(gamma)` vs `gamma` SD multipliers verified empirically/algebraically |
| `test_population_volatility` | Eq. (10) uses denominator `N`, arithmetic mean; median is final consensus |
| `test_greedy_min_degree_tie_break` | Deterministic greedy MIS, output independent in conflict graph |
| `test_greedy_not_exact_general` | Counterexample where greedy and exact maximum MIS differ |
| `test_conflict_boundary` | Conflict edge iff `w_ij >= theta` |
| `test_trust_consensus_average` | Literal denominator `|C_t|`; self-weight zero; finite trust in [0,1] |
| `test_slashing_boundary` | Slash iff `S<tau`; stake updates reproducibly; no negative stake |
| `test_static_is_cumulative` | Eq. (2) does **not** divide by t; baseline not accidentally AEWMA |
| `test_attack_first_round_ttd` | First actual malicious round detection gives TtD=1; no preflag miscount |
| `test_identical_inputs_across_methods` | Serialized report hashes identical across method comparisons |
| `test_e2_denominator` | Honest oracles count 17 when A=3, 20 when A=0 |
| `test_fpr_aggregation` | Every FPR metric's numerator, denominator, and time window independently verified |
| `test_no_training_leakage` | Baseline calibration excludes attack/crash/evaluation data |
| `test_recovery_mean_vs_per_node` | Distinct definitions; check sustained recovery separately |
| `test_ewma_small_attack_counterexample` | A small constant deviation can fail to reach the trust threshold forever |
| `test_theorem3_scope` | Proof critique and counterexample datasets clearly distinguish static comparators |
| `test_published_theorem4_formula` | Includes `K`, `S_pre`, and `E0`; verifies 4-round example under approximation |
| `test_complexity_edges` | Count `N*(N-1)//2`, including N=100 → 4,950 |
| `test_reproducibility` | Same seeds/config/code ⇒ same generated reports, metrics, and figures; resume idempotent |

Provide at least one independent, unoptimized numerical reference path in tests, so tests do not merely call the same implementation twice.

---

## 5. Report templates and review requests

At the end of each phase, create a **standalone** report. Every report must include:

```markdown
# Phase N — <title>
## Published-paper reference
- PDF path / SHA-256 / version
- Sections, pages, equations, tables, figures addressed

## Exact scope completed
- File-by-file code changes
- Config keys and defaults
- Implementation choices (PUBLISHED vs ASSUMPTION vs EXTENSION)

## How to reproduce
- Exact commands and working directory
- Python/Solidity/dependency versions
- Seed list, data files, hashes, hardware if benchmarking

## Verification
- Tests actually executed (pass/fail/skip, counts)
- Independent numeric reference or hand checks
- Raw logs and result locations
- Edge cases and known counterexamples

## Comparison with journal
| Metric | Journal | Ours | Same definition/config? | Difference | Verdict |
| ...    | ...     | ...  | ...                     | ...        | ...     |

## Unresolved items and assumptions
- A-xx with choice and alternatives
- Impact on conclusions and priority

## Scientific integrity checks
- Were paper values used for fitting? (must be no for primary)
- Did any code or metric definition change after inspecting outcomes?
- Were failures, missing data, and censored trials retained?

## Requested review
- Specific decisions to approve or challenge
- What the next phase depends on
```

**At mandatory review gates, the coding assistant should end with a concrete request:**

> "Phase N is complete. Please share `reports/published/PHASEN_....md`, its comparison CSV, the assumption register updates, and any failing-test logs with your independent reviewer before I proceed. In particular, please review [specific two or three decisions]."

Do not just report "all tests pass"; include evidence and exact commands. A phase can be complete in execution while its numerical result remains `DOES NOT REPRODUCE`.

---

## 6. Suggested repo layout and commands (adapt to actual repo)

These names are organizational **suggestions**, not an assertion of existing files:

```text
references/
  published_dynamic_trust_decay_2026.pdf

dtd/
  config.py                 # published constants + named assumptions/profiles
  core.py                   # Eq. 1,2,9–13
  mis.py                    # primary greedy + separately labeled exact audit
  simulation.py             # additive reports, attacks, volatility shocks

experiments/published/
  run_e1.py ... run_e6.py   # thin wrappers, shared engine
  metrics.py                # fixed metric contracts
  runner.py                 # seeds, paired inputs, manifest
  summarize.py              # stats, CIs, paper-vs-ours tables
  figures.py                # Fig. 3–6

reports/published/
  PUBLISHED_PAPER_MANIFEST.json
  PAPER_TO_CODE_MATRIX.md
  ASSUMPTION_REGISTER.md
  assumptions.yaml
  PRE_REGISTERED_EXPERIMENTS.yaml
  PHASE0_AUDIT.md
  PHASE1_ENGINE.md
  PHASE2_PROTOCOL.md
  PHASE3_E1_E2_HEADLINES.md
  PHASE4_E3_E4.md
  PHASE5_E5_E6.md
  PHASE6_THEORY.md
  PHASE7_SOLIDITY.md       # if authorized
  FINAL_REPRODUCTION_REPORT.md

results/published/<run_id>/
  config_snapshot.yaml
  input_manifest.json
  paired_reports/
  raw_trials/
  metrics/
  figures/
  comparison.csv
  sha256_manifest.json

tests/published/
  ...
```

Provide working commands similar to these, but use the repo's actual CLI/Makefile conventions rather than claiming they already exist:

```bash
python -m pytest tests/published -q
python -m experiments.published.runner --experiment e1 --profile journal_raw_beta__variance_gamma
python -m experiments.published.runner --experiment e2 --all-profiles
python -m experiments.published.runner --experiment all --published-config
python -m experiments.published.summarize --run-id <RUN_ID>
```

Separate fast smoke runs from full 5,000-run sweeps. Smoke tests **do not replace** the required published trial counts. Store a manifest for each run and require an explicit flag for overwriting or regenerating identical IDs.

---

## 7. Explicit non-goals and prohibitions

- **Do not consult the preprint** for equations, figures, parameter values, explanatory prose, or code decisions. The user's repo contains historical documents; treat them as legacy artifacts to audit, not source specifications.
- **Do not claim theorem validity because a simulated average looks correct.** Clearly distinguish theorem statements, proof validity, counterexamples, and experiments.
- **Do not claim the FPR inequality of Theorem 3 is proved** merely because some trial gives lower FPR; equally, do not present a counterexample against the time-averaged alternative as direct disproof under the paper's cumulative comparator without the qualification.
- **Do not assert the published Equation 18 omits `E0`.** The journal version includes `E0`, `K`, and `S_pre`.
- **Do not claim the paper predicts 9.0 vs 1.7 TtD or 7.1% vs 0.4% FPR.** Those are not the attached journal Table 4 values.
- **Do not confuse mean vs median in volatility.** The journal's Eq. (10) uses mean-centered population SD; Algorithm 1's median notation is a documented ambiguity.
- **Do not equate `gamma=5` on variance with `gamma=5` on standard deviation.**
- **Do not silently replace published cumulative static with time-averaged static.**
- **Do not call the exact MIS solver the paper's on-chain or asymptotically quadratic algorithm.**
- **Do not pick a threshold, calibration window, or beta interpretation on the basis of which reproduces the published target most closely.**
- **Do not equate trust recovery with reversing an irreversible stake slash.**
- **Do not identify performance as production-grade, Sybil-resistant, or Byzantine-safe beyond measured scenarios.**
- **Do not mark the project fully paper-reproduced if Solidity/gas, data provenance, or major experimental results remain out of scope or unresolved.** Use the completion taxonomy below.

---

## 8. Final acceptance checklist and completion taxonomy

### Mandatory for a defensible **published simulation reproduction**

- [ ] Actual journal PDF verified and hashed; no preprint used as authority.
- [ ] Equation/algorithm matrix complete and all differences audited.
- [ ] Published Table 3 values exactly used in canonical runs.
- [ ] Greedy MIS primary; exact MIS diagnostic only.
- [ ] Eq. (10)/(11)/(12) interpretation and volatility shock semantics explicitly logged.
- [ ] All important assumptions frozen **before** E1/E2 results examined.
- [ ] Literal cumulative static and published method-specific K used for primary comparison.
- [ ] E1–E6 rerun with published experimental counts (including published E3 100 trials and E4 5,000 grid trials).
- [ ] FPR measured with unambiguous denominator and time window, plus sensitivity alternatives.
- [ ] Pre-attack false flags and honest stake losses checked.
- [ ] All mathematical properties/theorems rechecked against **journal** equation numbering and formulations.
- [ ] Raw results, configurations, seeds, data hashes, confidence intervals, and figures reproducible.
- [ ] Disagreements with paper retained and explained, not optimized away.
- [ ] Final comparison uses **published** values, not legacy numbers.

### Additional mandatory for **complete system-level paper reproduction**

- [ ] Solidity contract implemented/tested against journal Section 6.
- [ ] Solidity/Python numerical-parity tests pass within declared fixed-point tolerances.
- [ ] Hardhat gas benchmarks reproduced or the reasons for environmental deviations documented against Table 2.
- [ ] On-chain limitations, ownership/staking/slashing semantics, and approximation effects documented.

**Allowed final classifications:**

- `IMPLEMENTATION VERIFIED` — code matches a stated or openly assumed specification.
- `EXPERIMENT REPRODUCED` — same metric and setup; result agrees within justified stochastic uncertainty.
- `QUALITATIVE ONLY` — trend agrees, published numerical effect does not.
- `NOT REPRODUCED` — comparison does not show published result.
- `UNDER-SPECIFIED` — essential implementation/evaluation detail absent or contradictory.
- `THEOREM COUNTEREXAMPLE` — valid construction demonstrates the theorem, as stated, fails.
- `NOT EVALUATED / OUT OF SCOPE` — no attempt made.

**Final instruction:** Prefer an accurate report saying *"fully implemented but a published security result was not independently reproduced"* over a misleading report that says *"fully reproduced"*. The purpose is to determine what the published paper actually supports, not to force agreement with it.
