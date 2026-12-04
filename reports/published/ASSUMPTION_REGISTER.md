# Assumption and ambiguity register (journal version) — frozen v1

**Reference:** Cluster Computing (2026) 29:725, DOI 10.1007/s10586-026-06529-4, `dynamic_trust_final_paper.pdf`, SHA-256 `7d9b05be…c7de`. Pages are the journal's printed page numbers.
**Machine-readable twin:** `assumptions.yaml` (same IDs, choices and statuses). **Experiment design grid:** `PRE_REGISTERED_EXPERIMENTS.yaml`.
**Version:** frozen v1, 2026-11-05, after independent review R0 (`PHASE0_INDEPENDENT_REVIEW.md`, conditional approval to start Phase 1). File hashes and timestamp: `FREEZE_LOG.md`. Base revision: commit `080b5c6` (branch `legacy-prejournal-snapshot`; work continues on `published-reproduction`).
**Statement required by R0 condition (d):** no journal-setting E1–E6 simulation had been run, inspected or consulted when any choice below was made or frozen. The only numbers used are the paper's own printed values (to check its arithmetic) and rough hand calculations labelled DERIVED.

## How to read this register

- Every choice is labelled PUBLISHED, ASSUMPTION, DERIVED or EXTENSION. A frozen choice can only change through a new register version with a logged decision (`DECISIONS.md`); it never changes because a result looks better.
- **Evidence labels.** In "Evidence so far" every statement is prefixed:
  - **Legacy:** from legacy runs (σ_noise = 0.02, one shared K, earlier paper version). This is never journal evidence.
  - **DERIVED:** a rough pre-run hand calculation, recorded so it cannot be adjusted later. The arithmetic is in `logs/phase0_derived_checks.txt`.
  - **Journal:** a result from journal-setting runs. There are none yet.
- **Configuration keys** are those of `dtd/journal_config.py` (created in Phase 1). Legacy `dtd/config.py` defaults stay untouched (`tests/test_frozen.py` pins them).
- **Run labels** (C1, C2): every row of every journal results CSV carries one of:
  - PRIMARY-BY-PROVENANCE
  - TEXTUAL-ANCHOR
  - CROSS-READING
  - SENSITIVITY
  - DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION

**Frozen-status vocabulary:**

| Status | Meaning |
|---|---|
| APPROVED (PUBLISHED) | The PDF settles it. |
| APPROVED (ASSUMPTION) | Reviewer-approved assumption. |
| PROVISIONALLY APPROVED (ASSUMPTION) | Usable as the preregistered main assumption, never described as the paper's design; its mandatory alternatives must be run. |
| APPROVED (REPORTING RULE) | No ambiguity in the paper; the review fixes how results are reported. |
| RECORDED (NOT IDENTIFIABLE) | The paper gives no way to decide; recorded only. |

## Cross-cutting rules from review R0 (apply to every phase)

| Rule | Requirement | Where enforced |
|---|---|---|
| C1 design grid | Explicit grid of β mode × γ mode × attacker state × event/FPR window × θ policy × identity policy, predeclared. Every CSV row carries `beta_mode`, `gamma_mode`, `attacker_state`, `event_start`, `event_end`, `fpr_window_start`, `fpr_window_end`, `theta_policy`, `theta_multiplier`, `identity_policy`, `first_malicious_round`, `attack_noise`, `method`, `mis_solver`, `run_label`, `config_hash`, `pdf_sha256`. Conditions are never chosen by closeness to published numbers. | `PRE_REGISTERED_EXPERIMENTS.yaml`; Phase 2 runner |
| C2 graph degeneracy | Every headline result also reports graph density, \|C_t\|, selected IDs, pre-attack flag status and conditional FPR. θ diagnostics (multiples 2, 5, 10; K-scaled; elapsed-rounds-scaled) are mandatory, labelled DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION, and never replace the shared-θ result. | engine logs (Phase 1); summaries (Phase 3+) |
| C3 inferred vs reported | A denominator inferred from printed granularity (17 honest) is not a reported protocol. A-13 is not a resolved published detail. | A-13 |
| C4 TtD denominators | Detection coverage and pre-flag rates on the full original attacker set, plus conditional fresh TtD; nothing discarded without disclosure. | A-23 |
| C5 recovery ≠ economic recovery | Trust recovery and irreversible stake loss are reported separately, under the same protocol. | A-26, A-15 |
| C6 β bookkeeping | Per round: σ_t, σ_normal, raw effective β, β*, α_t, calibration provenance, in every CSV and plot. E3 uses the variance multiplier the text states; it is not changed to look like the figure. | engine logs; A-01, A-03 |
| C7 legacy preservation | Legacy state committed (`080b5c6`), legacy files unchanged, index in `reports/legacy/README.md`, hashes enforced by test. | J1-1 to J1-3 |
| C8 evidence for review | Each review packet includes the manifest, YAML, validation output, code diff and reference traces. | every phase report |

## Index

| ID | Topic | Frozen choice (v1) | Review R0 | Status |
|---|---|---|---|---|
| A-01 | β raw vs normalized | Two co-equal readings, both always run | Approve | APPROVED (ASSUMPTION) |
| A-02 | σ_normal calibration | Median of per-round population SD, 30 rounds, independent calm calibration run; trial-prefix alternative predeclared | Approve as assumption | APPROVED (ASSUMPTION) |
| A-03 | γ on variance or SD | Two readings; textual anchors: E2/E4/E5 → SD × γ, E3 → variance × 50 | Approve both, add anchors | APPROVED (ASSUMPTION) |
| A-04 | Conflict threshold θ | θ = 3·μ_d shared by both methods; mandatory θ diagnostics | Provisionally approve | PROVISIONALLY APPROVED (ASSUMPTION) |
| A-05 | Greedy vs exact MIS | Greedy minimum degree, lowest index wins ties, order logged; exact = audit | Approve | APPROVED (PUBLISHED) |
| A-06 | Eq. 1 self-term, empty C_t | Literal \|C_t\|, w_ii = 0; empty C_t is an error | Approve | APPROVED (ASSUMPTION) |
| A-07 | Fig. 2 vs Alg. 1 order | Algorithm 1 | Approve | APPROVED (ASSUMPTION) |
| A-08 | Mean vs median in σ_t | Mean (Alg. 1 line 1, Eq. 10) | Approve | APPROVED (PUBLISHED) |
| A-09 | Rounds and first malicious round | Rounds 0..139, first malicious round 100; 101 as declared sensitivity | Approve | APPROVED (ASSUMPTION) |
| A-10 | Attack report | Exactly y_t + δ; noise-augmented as sensitivity | Approve with scope label | APPROVED (ASSUMPTION) |
| A-11 | Ground truth | Synthetic surrogate; data gap stays open | Approve with scope label | APPROVED (ASSUMPTION); user decision J1-5 |
| A-12 | E2 event and FPR window | 100–139 as preregistered main assumption; 75–85 and 0–139 mandatory | Provisional, mandatory factorial | PROVISIONALLY APPROVED (ASSUMPTION) |
| A-13 | E2 attacker state | Active (3 attack, 17 honest) as main assumption; dormant and none mandatory | Provisional, mandatory factorial | PROVISIONALLY APPROVED (ASSUMPTION) |
| A-14 | FPR statistic | Distinct honest ever flagged per trial; all variants reported | Approve | APPROVED (ASSUMPTION) |
| A-15 | λ, stake, slashing, removal | λ = 1/K_method, stake 1, repeated, no removal | Approve with label | APPROVED (ASSUMPTION) |
| A-16 | Initial state and seeds | w = 0, seeds 0..R−1, named spawned streams | Approve with label | APPROVED (ASSUMPTION) |
| A-17 | Static comparator | Cumulative Eq. 2, K = 31.5; time-averaged diagnostic | Approve with label | APPROVED (PUBLISHED) |
| A-18 | Benign pre-event flags | Always reported | Approve | APPROVED (REPORTING RULE) |
| A-19 | Integer attackers in E5 | Round half up: 2, 3, 8, 15 | Approve with label | APPROVED (ASSUMPTION) |
| A-20 | Environment, authors' code | Independent NumPy implementation; authors' code not consulted | Approve with label | APPROVED (ASSUMPTION) |
| A-21 | Edge cases | numpy median, strict S < τ, underflow allowed, invalid configs rejected | Approve with label | APPROVED (ASSUMPTION) |
| A-22 | Statistics | Unit = run; mean, sample SD, Student-t CI; numerators and denominators shown | Approve | APPROVED (ASSUMPTION) |
| A-23 | Pre-flagged attackers | Five-way accounting; undefined fresh TtD never imputed | Approve, strengthen | APPROVED (ASSUMPTION) |
| A-24 | E3 horizon | T = 140, plots 0–119 | Approve with harm metrics | APPROVED (ASSUMPTION) |
| A-25 | E3 window and γ | 75–85 inclusive, A = 0, 100 runs; anchor variance × 50 | Approve with harm metrics | APPROVED (ASSUMPTION) |
| A-26 | Recovery definition | Per-run, mean-trajectory, per-node, sustained; harm metrics mandatory | Approve with harm metrics | APPROVED (ASSUMPTION) |
| A-27 | Static "volatility normalization" | Eq. 2 literal | Approve as unexplained statement | RECORDED (NOT IDENTIFIABLE) |
| A-28 | Attacker identities | Highest indices; random-ID and low-ID stress mandatory | Provisionally approve | PROVISIONALLY APPROVED (ASSUMPTION) |
| A-29 | Proposition 1 check | One specified 30 × 140 scenario; others are extra audits | Approve with clarity | APPROVED (ASSUMPTION) |
| A-30 | E4 grid semantics | Each β reading sweeps its own quantity; axes labelled | Approve with clarity | APPROVED (ASSUMPTION) |
| A-31 | E5 FPR protocol | Inherits the labelled E2 design | Approve with clarity | APPROVED (ASSUMPTION) |
| A-32 | Volatility on honest only | Yes | Approve with clarity | APPROVED (ASSUMPTION) |
| A-33 | Per-method K | 1.19 / 31.5, never recalibrated for primary | Approve with clarity | APPROVED (PUBLISHED) |

---

## A-01 · β raw vs normalized

| Field | Content |
|---|---|
| Paper quotes | Table 3 (p. 11): "Volatility Sensitivity (β) 1.0". Eq. 11 (p. 6): α_t = α_base / (1 + β·σ_t). Eq. 12 (p. 7): "β = β*/σ_normal, β* ≈ 1.0"; "the learning rate is halved at baseline volatility (γ = 1) and falls below 0.1 only when volatility exceeds 7× its baseline level". Sec. 4.1.1 (p. 7): plateau "around β* ∈ [0.8, 1.3]". Fig. 6 (p. 13): axis "Beta Value (β)", marker "β = 1.0 (Optimal)". Sec. 7.4 (p. 14): "β = 1.0 … α_t drops below 0.1 only when network volatility exceeds 7σ_normal". Sec. 7.3 (p. 12): "0.8/(1 + 5σ_base) ≪ α_base". Sec. 7.2 (p. 11): "α_t remains close to α_base = 0.8". Sec. 7.4 (p. 14): α_t "decrease slightly via Eq. 19". Theorem 3 proof (p. 9): α_t = α_base/(1 + βγσ_normal). |
| Why unresolved | Table 3 does not say whether 1.0 is raw β (Eq. 11) or β* (Eq. 12); the text supports both. |
| Frozen choice | Two co-equal readings, `beta_mode = raw` (β = 1.0 in Eq. 11) and `beta_mode = normalized` (β* = 1.0, β = 1/σ_normal). Both are run and reported side by side in every experiment. |
| Predeclared alternatives | β or β* swept 0.1..2.0 in E4 (A-30). |
| Justification | Both readings are textually supported; choosing would require outcome information. Neither reading is ever inferred from which curve matches the paper (R0). |
| Config key | `beta_mode`, `beta_value` |
| Tests | `test_alpha_raw_vs_normalized`, α monotone in σ, α = α_base/2 at σ = σ_normal (normalized) |
| Affects | All AEWMA results, Fig. 3–6, Table 4, Theorems 2–4 |
| Evidence so far | Legacy: normalized σ changed the legacy recovery verdict. DERIVED: at the E1 switch round σ_t ≈ 1.07; raw α ≈ 0.39 (TtD ≈ 1); normalized α ≈ 0.036 (≈ 12 rounds). Calm α: raw ≈ 0.76, normalized 0.40. Journal: none. |
| Review R0 | APPROVE two co-equal interpretations. Log numerical effective β, σ_normal and α per round (C6). |
| Status | APPROVED (ASSUMPTION) |

## A-02 · σ_normal calibration

| Field | Content |
|---|---|
| Paper quotes | Sec. 4.1.1 (p. 7): σ_normal is "estimated as the median of the per-round report standard deviations over a trailing calibration window (e.g., 30 days of rounds)"; recalibrate "periodically (e.g., weekly)". |
| Why unresolved | No simulation window, data source or recalibration schedule. The paper gives a 30-*day* example, not a verified 30-round procedure. |
| Frozen choice | `calibration_source = independent`: σ_normal = **median** over **30 rounds** of the per-round population SD (Eq. 10) of an independent calm calibration run (N honest nodes, γ = 1, no attackers, dedicated `calibration_seed` = 900000, outside every trial-seed range), computed once per N and frozen for all trials, methods and profiles. The same run gives μ_d for θ (A-04). |
| Predeclared alternatives | `calibration_source = trial_prefix`: the trial's own causal trailing median over rounds 0..min(t, 29), frozen from round 29 on (rounds 0–29 are attack-free and crash-free in every design). Windows 10 / 100 / 1,000 rounds. Mean instead of median (legacy). |
| Justification | No leakage; identical across trials, so paired comparisons are clean; 30 copies the example count without claiming 30 days. |
| Config key | `calibration_source`, `sigma_normal_rounds`, `sigma_normal_statistic`, `calibration_seed` |
| Tests | `test_journal_calibration_*` (no leakage from attack, volatility or trial seeds; trial-prefix uses only rounds ≤ t; median recomputed independently) |
| Affects | Normalized-β profiles; θ (A-04) |
| Evidence so far | Legacy: normalized mode used a mean over rounds 70–139. Journal: none. |
| Review R0 | APPROVE AS ASSUMPTION; predeclare independent and trial-prefix alternatives; validate no event or future leakage. |
| Status | APPROVED (ASSUMPTION) |

## A-03 · γ on variance vs standard deviation

| Field | Content |
|---|---|
| Paper quotes | Eq. 5 (p. 5): σ²_{t_c} = γ·σ²_normal; Sec. 3.2.2: "the variance of honest reports σ²_t increases". Sec. 7.1 (p. 11): "the standard deviation of honest reports increases by factor γ ∈ [1, 5]". Abstract (p. 1): "(5× standard deviation)". Sec. 4.1.1 (p. 7): β·σ_t = β*γ. Theorem 3 proof (p. 9): disagreement "increases by factor γ". Sec. 7.3 (p. 12): "honest report variance spikes by 50×"; Fig. 5 (p. 13): "50× volatility". |
| Why unresolved | The two readings are both explicit in the PDF, in different sections. |
| Frozen choice | Two readings, `gamma_mode = variance` (SD × √γ) and `gamma_mode = std` (SD × γ), crossed with A-01 into four profiles: `journal_raw_beta__variance_gamma`, `journal_raw_beta__std_gamma`, `journal_normalized_beta__variance_gamma`, `journal_normalized_beta__std_gamma`. **Section-specific textual anchors**, declared before any run: E2, E4 and E5 → **SD × γ** (Sec. 7.1, abstract); E3 → **variance × 50** (Sec. 7.3). Runs with the anchored reading are labelled TEXTUAL-ANCHOR; the other reading is labelled CROSS-READING and is reported equally visibly, including contradictory results. |
| Predeclared alternatives | The cross-readings above. |
| Justification | Anchors follow the wording of the section that describes each experiment; they are not empirically selected winners (R0). Identical z draws are scaled deterministically, so readings differ only in the multiplier. |
| Config key | `gamma_mode` |
| Tests | `test_gamma_variance_vs_std` |
| Affects | E2–E5, Fig. 4–6, Theorems 3–4 |
| Evidence so far | Legacy: the SD reading changed the legacy E2 verdict. DERIVED (recorded, not used for selection): Theorem 4's example E_0 ≈ 2.9 is near the rough expectation for SD × 50 with raw β (≈ 2.7) and far from the other combinations (0.24–0.46). Journal: none. |
| Review R0 | APPROVE both; mark the closest section-specific reading; run cross-readings as sensitivity without hiding contradictory results. |
| Status | APPROVED (ASSUMPTION) |

## A-04 · Conflict threshold θ

| Field | Content |
|---|---|
| Paper quotes | Def. 2 (p. 5): edge iff w_ij,t ≥ θ "for a dissimilarity threshold θ". Sec. 3.2.2 (p. 5): "fixed thresholds for edge creation". Sec. 7.2 (p. 11): "Both methods share the same graph-based architecture and MIS extraction logic". No θ in Table 3. |
| Why unresolved | **The paper publishes no θ.** No rule for cumulative weights that grow like t·μ_d. |
| Frozen choice | **ASSUMPTION:** θ = 3·μ_d (μ_d = mean \|x_i − x_j\| in the A-02 calibration run, ≈ 0.0587, so θ ≈ 0.176), one absolute θ for both methods, fixed for the run (`theta_policy = shared`, `theta_multiplier = 3`). |
| Predeclared alternatives | **Mandatory DIAGNOSTICS — NOT THE PAPER'S DEFINED CONFIGURATION**, run for every headline experiment and never substituted for the shared-θ result: multipliers 2, 5, 10 (shared); `k_scaled` (θ_static = θ·K_static/K_aewma ≈ 26.5θ); `horizon_scaled` (θ_static(t) = θ·(t + 1), equivalent to thresholding time-averaged weights). |
| Justification | 3× mean calm disagreement was predeclared (legacy D4) before any journal comparison; a shared θ is the literal reading of "same … MIS extraction logic". |
| Known consequence (DERIVED) | Under a shared θ a typical honest pair's cumulative static weight passes θ after ≈ 3 rounds, so the static conflict graph becomes nearly complete early and greedy then keeps one node. This is a **major confounder**: it is logged in every run (graph density, \|C_t\|, members, pre-event flags, honest trust trajectories), never "fixed". |
| Config key | `theta_policy` ∈ {shared, k_scaled, horizon_scaled}, `theta_multiplier` |
| Tests | `test_conflict_boundary`, `test_theta_policies`, θ derived from calibration only |
| Affects | MIS, Eq. 1 averages, consensus, all trust metrics, especially static |
| Evidence so far | Legacy: 2μ/5μ/10μ changed no legacy verdict (time-averaged static). Journal: none. |
| Review R0 | PROVISIONALLY APPROVE as assumption only; K-scaled and horizon-scaled diagnostics mandatory and preregistered; record graph density, MIS size and members, pre-event flags, honest trust trajectories (C2). |
| Status | PROVISIONALLY APPROVED (ASSUMPTION) |

## A-05 · Greedy vs exact MIS

| Field | Content |
|---|---|
| Paper quotes | Def. 2 (p. 5): "C_t is obtained in practice via the greedy approximation algorithm analyzed in Sect. 4.3". Sec. 4.3 (p. 8): greedy minimum-degree heuristic in both simulation and contract; "Ties are broken deterministically by node index". |
| Why unresolved | Only the tie direction. |
| Frozen choice | Greedy minimum degree on the current thresholded graph, one vertex at a time; **lowest index wins ties**; selection order logged. Exact maximum MIS only as a labelled audit (A-29). |
| Predeclared alternatives | None for headline runs. |
| Config key | `mis_solver` ∈ {greedy, exact} |
| Tests | `test_greedy_min_degree_tie_break`, `test_greedy_not_exact_general`, Caro–Wei bound |
| Evidence so far | Legacy: greedy vs exact changed no legacy verdict. Journal: none. |
| Review R0 | APPROVE. |
| Status | APPROVED (PUBLISHED); tie direction ASSUMPTION |

## A-06 · Eq. 1 self-term and empty consensus set

| Field | Content |
|---|---|
| Paper quotes | Eq. 1 (p. 5): w̄_i,t = (1/\|C_t\|) Σ_{j∈C_t} w_ij,t. Def. 1 (p. 4): E_t has no self-edges. |
| Frozen choice | Literal denominator \|C_t\|, w_ii = 0. An empty C_t, or a round with no eligible input, raises an error (simulation-only profile). Missing reports are not supported in the journal engine; the legacy IoT carry-forward is a separately documented EXTENSION. |
| Predeclared alternatives | Self-excluded denominator \|C_t\| − 1 (sensitivity). |
| Config key | `trust_average` ∈ {literal, self_excluded} |
| Tests | `test_trust_consensus_average`, `test_empty_consensus_raises` |
| Evidence so far | Legacy: no legacy verdict changed. Journal: none. |
| Review R0 | APPROVE; keep the no-eligible-input error policy; document any missing-report extension separately. |
| Status | APPROVED (ASSUMPTION) |

## A-07 · Fig. 2 order vs Algorithm 1

| Field | Content |
|---|---|
| Paper quotes | Fig. 2 (p. 7): trust (3), slash (4), extractMIS (5). Algorithm 1 (p. 8): MIS (line 8), trust (9), slash (10). |
| Frozen choice | Algorithm 1 order (Eq. 1 needs C_t). |
| Tests | trust at round t uses C_t of round t |
| Review R0 | APPROVE. |
| Status | APPROVED (ASSUMPTION) |

## A-08 · Mean vs median in σ_t

| Field | Content |
|---|---|
| Paper quotes | Algorithm 1 line 1 (p. 8, read at 300 dpi): "μ_t ← mean(X_t)". Eq. 10 (p. 6): population SD about the mean. Line 11: consensus = median. |
| Frozen choice | Population SD about the arithmetic mean; consensus = median of C_t. (The brief's "median on line 1" is not in the PDF.) |
| Tests | `test_population_volatility` |
| Review R0 | APPROVE. |
| Status | APPROVED (PUBLISHED) |

## A-09 · Round indexing and first malicious round

| Field | Content |
|---|---|
| Paper quotes | Sec. 3.1 (p. 4): t ∈ {1, …, T}. Sec. 3.2.1 (p. 5): honest for t ∈ [0, T_switch], switch at T_switch + 1. Sec. 7.1 (p. 11): honest for t < T_switch, bias at t ≥ T_switch. Table 3: "Round 100". Fig. 3 (p. 12): switch at t = 100. Sec. 7.3: "rounds 0–74"; Fig. 5 from 0. Sec. 7.4: "at round T_switch = 100". |
| Frozen choice | Rounds 0..139; first malicious round **100** (100 honest, 40 malicious). Every TtD row reports both the absolute round index and the inclusive post-switch TtD. |
| Predeclared alternatives | **Declared sensitivity:** `first_malicious_round = 101` (Sec. 3.2.1 literal). Rounds 1..140 with first malicious round 100 (optional). |
| Justification | Sec. 7 and Fig. 3 define the reported numbers; this departs from the brief's 1..140 suggestion. |
| Config key | `first_malicious_round` |
| Tests | `test_attack_first_round` (generator), TtD contract (Phase 2) |
| Evidence so far | DERIVED: one honest round changes the static attacker's pre-switch weight by ≈ 1%. Journal: none. |
| Review R0 | APPROVE; include the 101 sensitivity; report both index and inclusive TtD. |
| Status | APPROVED (ASSUMPTION) |

## A-10 · Attack report

| Field | Content |
|---|---|
| Paper quotes | Sec. 3.2.1 (p. 5): x_adv = y_t + δ. Sec. 7.1 (p. 11): "inject an error bias δ". |
| Frozen choice | Exactly y_t + δ, all attackers +δ (`attack_noise = none`). Consequence: coordinated attackers agree exactly with each other. |
| Predeclared alternatives | `attack_noise = honest_noise`: y_t + δ + σ_noise·z (SENSITIVITY). |
| Config key | `attack_noise` |
| Tests | `test_attack_reports_exact`, `test_attack_noise_sensitivity` |
| Evidence so far | Journal: none. |
| Review R0 | APPROVE WITH SCOPE LABEL. |
| Status | APPROVED (ASSUMPTION) |

## A-11 · Ground truth

| Field | Content |
|---|---|
| Paper quotes | Sec. 7.1 (p. 11): ETH/USD from Chainlink and CoinGecko; no dates, cadence or preprocessing; Data availability (p. 16) gives no dataset citation. |
| Frozen choice | Synthetic **surrogate** y_t i.i.d. N(2000, 5) from its own seeded stream, labelled "surrogate, not the paper's historical data". Provenance disclosed: legacy D8 took it from the authors' code. **The authentic-data gap remains an open item**: no historical-data replication can be claimed. |
| Justification | Under additive, same-scale noise, pairwise differences and σ_t do not depend on y_t, so weights, trust, flags, TtD and FPR are invariant to it; only the consensus error depends on it (DERIVED; tested). |
| Config key | `truth_mean`, `truth_sd` |
| Tests | `test_translation_invariance` |
| Evidence so far | Legacy D13: same argument. Journal: none. |
| Review R0 | APPROVE WITH SCOPE LABEL; record a test; retain the data-acquisition gap. User decisions J0-4 and J1-5. |
| Status | APPROVED (ASSUMPTION); data gap OPEN |

## A-12 · E2 volatility episode and FPR window

| Field | Content |
|---|---|
| Paper quotes | Sec. 7.2 (p. 11): FPR "during high-volatility events". Sec. 7.3 (pp. 11–12): five levels, 100 runs, no timing stated. |
| Why unresolved | Episode timing and measurement window are not given. |
| Frozen choice | **Preregistered main assumption** (PRIMARY-BY-PROVENANCE, not the paper's confirmed design): event and FPR window = rounds **100–139**. |
| Predeclared alternatives | **Mandatory:** windows 75–85 and 0–139 (event and FPR window equal in each), each crossed with every attacker state of A-13. Every result shows exact numerators and denominators. |
| Justification | Provenance: Table 4 reports TtD and FPR for one Table 3 scenario (attack at 100); the post-switch interval is the only stated interval linking them. |
| Config key | `event_start`, `event_end`, `fpr_window_start`, `fpr_window_end` (experiment level) |
| Tests | FPR window contract (Phase 2) |
| Evidence so far | DERIVED: mean honest static w̄ at round 139 ≈ 17.6 under SD × 5 vs the slashing level 28.9 (static FPR ≈ 0% in this window); ≈ 41 if the whole run is volatile (near 100%). Journal: none. |
| Review R0 | PROVISIONAL; mandatory factorial alternatives; never described as the paper's confirmed design. |
| Status | PROVISIONALLY APPROVED (ASSUMPTION) |

## A-13 · E2 attacker state

| Field | Content |
|---|---|
| Paper quotes | Sec. 3.2.2 (p. 5): the flash-crash scenario "involves no malicious actors". Sec. 7.2 (p. 11): "with 17 honest nodes, a single flagged node corresponds to 1/17 ≈ 5.9% … a single honest-node flag across all 100 runs". |
| Why unresolved | The 17-honest denominator is **inferred from printed granularity**; whether the three attackers attack during the volatility event is **not reported**. This is not a resolved published detail (C3). |
| Frozen choice | **Preregistered main assumption** (PRIMARY-BY-PROVENANCE): `attacker_state = active`, 3 designated attackers reporting y_t + δ from round 100 through the window; 17 honest nodes are the denominator. |
| Predeclared alternatives | **Mandatory, for every window of A-12:** `dormant`: 3 designated attackers that never attack, 17 nodes counted honest, 20 honest-behaving reporters; `none`: all 20 honest, 20 counted. Results always distinguish nodes with genuinely malicious reports (observed attack labels) from merely designated identities. |
| Config key | `attacker_state` ∈ {active, dormant, none} |
| Tests | `test_attacker_states_and_denominators` |
| Evidence so far | Legacy: legacy E2 used A = 0. Journal: none. |
| Review R0 | PROVISIONAL; implement (i) active/17, (ii) dormant/17, (iii) none/20, for fixed windows; report a primary by provenance, not outcome. |
| Status | PROVISIONALLY APPROVED (ASSUMPTION) |

## A-14 · FPR statistic

| Field | Content |
|---|---|
| Frozen choice | Per trial: 100 × (distinct honest nodes flagged at least once in the window) / (honest nodes); mean, sample SD and CI reported separately. Always also: numerator, denominator, end-of-window share, node-round share, pre-event false flags, honest stake lost. |
| DERIVED evidence | Table 4's "0.06% ± 0.59%" equals one trial at 1/17 and 99 at 0 (mean 0.0588%, SD 0.588%); a node-round metric would give 0.0015% ± 0.015%. This identifies a per-trial distinct-node metric, but **not the window, nor whether the flag persisted** (R0). |
| Config key | `fpr_primary` = ever (experiment level) |
| Tests | FPR contract and the 1/17 example (Phase 2) |
| Review R0 | APPROVE. |
| Status | APPROVED (ASSUMPTION) |

## A-15 · λ, stake, repeated slashing, removal

| Field | Content |
|---|---|
| Paper quotes | Eq. 13 (p. 8); λ undefined. Listing 3 (p. 10): `o.stake -= penalty`. Sec. 6.2: default minimum stake 1 ETH. Alg. 1 line 10 every round. |
| Frozen choice | **ASSUMPTION:** stake 1.0; λ = 1/K_method (penalty = Stake·(1 − S)); applied to the current stake in every flagged round; no removal. Stake loss is reported separately from trust (C5). |
| Predeclared alternatives | λ = 1; λ × 0.5, × 2; `slash_policy = once`; removal only as an EXTENSION (not implemented in the journal engine). |
| Config key | `initial_stake`, `lambda_rule` ∈ {inverse_k, unit}, `slash_policy` ∈ {repeat, once} |
| Tests | `test_slashing_boundary`, `test_repeat_and_once_slashing` |
| Evidence so far | Legacy: λ × 0.5 / × 2 left legacy trust and flags unchanged. Journal: none. |
| Review R0 | APPROVE WITH ASSUMPTION LABEL. |
| Status | APPROVED (ASSUMPTION) |

## A-16 · Initial state, seeds and RNG streams

| Field | Content |
|---|---|
| Frozen choice | **ASSUMPTION:** w_ij = 0 before round 0 (no burn-in discarded); trial seeds 0..R−1 per experiment; streams `truth`, `honest_noise`, `attack_noise`, `identity` spawned from `numpy.random.SeedSequence(seed)`; the same seed gives the same report draws for every method and profile; `calibration_seed = 900000`. |
| Config key | `calibration_seed` (trial seeds are experiment level) |
| Tests | `test_identical_inputs_across_methods_and_profiles`, `test_reproducibility` |
| Review R0 | APPROVE WITH ASSUMPTION LABEL. |
| Status | APPROVED (ASSUMPTION) |

## A-17 · Static comparator

| Field | Content |
|---|---|
| Paper quotes | Sec. 7.2 (p. 11): comparator uses Eq. 2. Table 3 footnote: static weights "grow with the horizon". |
| Frozen choice | Literal cumulative Eq. 2, no division by t, K_static = 31.5 (`method = static`). |
| Predeclared alternatives | `method = static_time_averaged` (weights / rounds elapsed, K = 1.19): DIAGNOSTIC — NOT THE PAPER'S DEFINED CONFIGURATION; never reported as Eq. 2. |
| Tests | `test_static_is_cumulative`, `test_time_averaged_diagnostic` |
| Evidence so far | Legacy: with one shared K ≈ 0.21 the literal static flagged 95% of honest nodes when calm (not applicable with K = 31.5). DERIVED: calm static trust ≈ 0.876 at round 75, ≈ 0.838 at round 100. Journal: none. |
| Review R0 | APPROVE WITH ASSUMPTION LABEL. |
| Status | APPROVED (PUBLISHED) |

## A-18 · Benign pre-event flags (reporting rule)

| Field | Content |
|---|---|
| Rule | For every experiment and method: honest flag rate and trust distribution before the event; attacker flag status before the switch; conditional FPR among honest nodes unflagged at window start; a method flagging most honest nodes is reported as degenerate. |
| Review R0 | APPROVE. |
| Status | APPROVED (REPORTING RULE) |

## A-19 · Integer attackers in E5

| Field | Content |
|---|---|
| Frozen choice | floor(0.15·N + 0.5): 2, 3, 8, 15 (realised 20%, 15%, 16%, 15%). |
| Predeclared alternatives | Floor: 1, 3, 7, 15. N = 40 and 60 (exact 15%) as EXTENSION outside the headline table. |
| Config key | helper `attackers_for(N, rule)` |
| Review R0 | APPROVE WITH ASSUMPTION LABEL. |
| Status | APPROVED (ASSUMPTION) |

## A-20 · Environment and the authors' artifact

| Field | Content |
|---|---|
| Frozen choice | Independent Python 3.13.5 / NumPy 2.5.4 implementation (no NetworkX). The authors' repository is not consulted without the user's explicit approval. |
| Review R0 | APPROVE WITH ASSUMPTION LABEL. |
| Status | APPROVED (ASSUMPTION) |

## A-21 · Edge cases

| Field | Content |
|---|---|
| Frozen choice | Even-size median = mean of the two middle reports; S = τ not slashed; exp(−w̄/K) may underflow to 0; trust first defined at round 0. Rejected: unknown keys, K ≤ 0, N < 2, \|A\| ≥ \|H\|, negative noise, α_base ∉ (0, 1], β < 0, τ ∉ (0, 1), σ_normal ≤ 0 under normalized β, missing calibration. |
| Tests | `test_journal_config_validation_*`, edge-case engine tests |
| Review R0 | APPROVE WITH ASSUMPTION LABEL. |
| Status | APPROVED (ASSUMPTION) |

## A-22 · Statistics and aggregation unit

| Field | Content |
|---|---|
| Paper quotes | Sec. 7.1 (p. 11): mean ± 1 SD over 100 runs, with 95% CI for the mean. |
| Frozen choice | Unit = run; mean, sample SD (ddof = 1), Student-t 95% CI; numerators and denominators displayed; per-attacker summaries separately. |
| DERIVED evidence | Table 4 CIs equal mean ± t·SD/√100; a per-attacker unit (n = 300) rounds to the same TtD intervals, so the CIs do not identify the unit; only the wording supports per-run. |
| Review R0 | APPROVE. |
| Status | APPROVED (ASSUMPTION) |

## A-23 · Attackers already flagged before the switch

| Field | Content |
|---|---|
| Frozen choice | Never count a pre-flagged attacker as a new one-round detection. For every trial report, over the **full original attacker set**: (a) flagged at any point before the attack; (b) flagged in the last honest round; (c) eligible for fresh TtD (not flagged in the last honest round); (d) newly detected, with inclusive TtD; (e) censored, never detected. A trial with no eligible attacker has an **undefined** fresh TtD: never dropped silently, never assigned 1. Coverage is also reported against all original attackers. |
| Predeclared alternatives | Eligibility = not flagged in any pre-switch round. |
| Tests | TtD contract (Phase 2) |
| Review R0 | APPROVE, STRENGTHEN DENOMINATORS (C4). |
| Status | APPROVED (ASSUMPTION) |

## A-24 · E3 horizon

| Field | Content |
|---|---|
| Frozen choice | T = 140 (Table 3), Fig. 5 reproductions plotted over rounds 0–119; static post-crash trust reported at rounds 119 and 139. Rounds 0–119 are identical under T = 120 (causal engine, round-by-round streams; tested). |
| Review R0 | APPROVE WITH EXPLICIT HARM METRICS (see A-26). |
| Status | APPROVED (ASSUMPTION) |

## A-25 · E3 crash window and γ semantics

| Field | Content |
|---|---|
| Paper quotes | Sec. 7.3 (p. 12): crash at rounds 75–85, "honest report variance spikes by 50×"; "normal operation (rounds 0–74)". Fig. 5 (p. 13): "50× volatility". |
| Frozen choice | Rounds 75–85 inclusive (11 rounds); `attacker_state = none`; 100 trials; γ = 50 with **textual anchor variance × 50** (A-03); SD × 50 as CROSS-READING. The variance multiplier is never changed to resemble the figure (C6). |
| Predeclared alternatives | Rounds 75–84; attackers-present stress test (EXTENSION). |
| Review R0 | APPROVE WITH HARM METRICS. |
| Status | APPROVED (ASSUMPTION) |

## A-26 · Recovery definition and harm metrics

| Field | Content |
|---|---|
| Paper quotes | Eq. 8 (p. 6); Theorem 4 (pp. 9–10): "recovery of the mean trajectory within 4 rounds; the measured per-run recovery of 4.7 ± 0.8 rounds"; Sec. 7.3 (p. 13): 4.7 ± 0.8 [4.5, 4.9]. Fig. 5 dips below τ = 0.4 during the crash. |
| Frozen choice | Recovery: (1) per run, the run's honest-mean curve vs its own round-74 value, strict < ε = 0.01, first crossing, round 86 = 1; (2) mean trajectory across runs, same rule; (3) per node per run (Eq. 8), shares recovered by 3, 4, 5 and 10 rounds and non-recoveries; (4) sustained 3-round version (diagnostic). **Mandatory harm metrics:** minimum honest trust and threshold crossings during the crash; number of honest nodes slashed; repeated penalties per node; total honest stake lost; whether penalties persist after trust recovers. Trust recovery and stake loss are reported side by side and never merged (C5). |
| Predeclared alternatives | Reference = mean of rounds 65–74; "≤ ε". |
| Review R0 | APPROVE WITH EXPLICIT HARM METRICS; the narrative alone must not be used to call the dip harmless. |
| Status | APPROVED (ASSUMPTION) |

## A-27 · Static "volatility normalization"

| Field | Content |
|---|---|
| Paper quotes | Sec. 7.4 (p. 14): static degrades because "the larger coordinated deviation also inflates the volatility normalization". |
| Frozen choice | Eq. 2 literal; no normalization invented. |
| Review R0 | APPROVE as an unexplained published statement. |
| Status | RECORDED (NOT IDENTIFIABLE) |

## A-28 · Attacker identities

| Field | Content |
|---|---|
| Paper quotes | Fig. 1 (p. 4): oracle 20 drawn adversarial; oracles 1–3 and 17 honest. |
| Frozen choice | **ASSUMPTION:** highest indices (N − \|A\| … N − 1, 0-based), `identity_policy = highest`. MIS membership logged by ID every round. |
| Predeclared alternatives | **Mandatory:** `random` (seed-controlled, `identity` stream) as SENSITIVITY; `lowest` as a tie-break stress case. |
| Justification | Fig. 1 shows oracle 20 adversarial but does not fix all three positions; identities interact with the lowest-index tie-break. |
| Tests | `test_identity_policies` |
| Review R0 | PROVISIONALLY APPROVE; predeclare random-ID sensitivity and low-ID stress case. |
| Status | PROVISIONALLY APPROVED (ASSUMPTION) |

## A-29 · Proposition 1 verification (4,200-round claim)

| Field | Content |
|---|---|
| Paper quotes | pp. 8–9: "across 4,200 simulated rounds of the whitewashing scenario (30 runs × 140 rounds, N = 20), greedy extraction returned an independent set of optimal size in every round". |
| Frozen choice | **The one compared scenario:** E1 primary design (N = 20, \|A\| = 3, highest IDs, active from round 100, no volatility, shared θ), seeds 0–29, 140 rounds, **AEWMA with `beta_mode = raw`**; per round, greedy size vs exact maximum size and membership. The raw reading is used here only to fix one scenario: Sec. 7.2 describes α_t "close to α_base = 0.8" during this experiment, which only the raw reading gives in calm rounds (0.76 vs 0.40). This does not change A-01's co-equal status. |
| Predeclared alternatives | Extra audits, labelled as such: the normalized reading, the static method, the other profiles. |
| Review R0 | Compare on one clearly specified 30 × 140 scenario; cross-profile and method comparisons are extra audits. |
| Status | APPROVED (ASSUMPTION); the scenario specification is flagged for Phase 1 review |

## A-30 · E4 grid semantics

| Field | Content |
|---|---|
| Frozen choice | Each β reading sweeps its own quantity (raw β or β*) over 0.1..2.0 step 0.1 × γ 1..5 (textual anchor SD × γ), 50 trials per cell (seeds 0–49), E2 primary-by-provenance design; plus detection latency per β at γ = 1 (E1 design, same seeds). Every axis is labelled "raw β" or "β*". |
| Review R0 | APPROVE; label β vs β* axes. |
| Status | APPROVED (ASSUMPTION) |

## A-31 · E5 FPR protocol

| Field | Content |
|---|---|
| Frozen choice | For each N, the clearly labelled E2 design (primary-by-provenance cell plus the mandatory attacker-state and window alternatives as declared in the grid) at γ = 5; denominator N − \|A\| (active, dormant) or N (none); 50 trials; TtD from the E1 design. |
| Review R0 | APPROVE; E5 FPR inherits the clearly labelled E2 design. |
| Status | APPROVED (ASSUMPTION) |

## A-32 · Volatility applies to honest reports only

| Field | Content |
|---|---|
| Frozen choice | γ scales honest noise only; malicious reports (y_t + δ) are unaffected; designated attackers' honest rounds and dormant attackers receive the honest scaling. |
| Tests | `test_volatility_only_honest` |
| Review R0 | APPROVE. |
| Status | APPROVED (ASSUMPTION) |

## A-33 · Per-method K constants

| Field | Content |
|---|---|
| Paper quotes | Table 3 (p. 11): K = 1.19 (AEWMA) / 31.5 (static); footnote 1. |
| Frozen choice | Published constants used directly, **never recalibrated** for primary results. |
| Predeclared alternatives | K recomputed from our own calm model (derived calibration), SENSITIVITY only. |
| Evidence so far | DERIVED: calm AEWMA trust ≈ 0.954 vs the paper's ≈ 0.94; static ≈ 0.876 at round 75 vs ≈ 0.84; the paper's levels imply a mean honest disagreement ≈ 0.073 vs 0.0587 from Table 3. Recorded only. Journal: none. |
| Review R0 | APPROVE; never recalibrate primary published K. |
| Status | APPROVED (PUBLISHED) |
