# Independent Review of Phase 0 — Published Journal Reproduction

**Review outcome:** **CONDITIONAL APPROVAL TO START PHASE 1**, subject to the precise register and preregistration amendments below. **No approval to run or interpret E1–E6 headline results until the Phase 2 protocol review.**

**Reviewed material:** `PHASE0_AUDIT.md`, `ASSUMPTION_REGISTER.md`, `PAPER_TO_CODE_MATRIX.md`, `LEGACY_TO_JOURNAL_DIFF.md`, `phase0_pytest_before.txt`, the journal PDF `dynamic_trust_final_paper.pdf`, and the original `PUBLISHED_PAPER_REPRODUCTION_PLAN.md`. The actual repository source, `assumptions.yaml`, manifest JSON, additional phase-zero logs/scripts, and legacy snapshot were **not uploaded** for independent execution, so their contents and code mappings cannot be certified from this review.

**Authoritative paper:** Ababneh et al., *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, *Cluster Computing* (2026) 29:725; DOI 10.1007/s10586-026-06529-4. The reviewed PDF independently hashes to `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.

## 1. Confirmed Phase 0 strengths

1. PDF identity and journal version match. Published Table 3 contains `sigma_noise=0.052`, `delta=3.0`, `K_AEWMA=1.19`, `K_static=31.5`; published Table 4 contains `8.5±0.6` vs `1.7±0.5` TtD and `6.9%±8.5%` vs `0.06%±0.59%` FPR.
2. Page 8 of the published PDF **does** say `mean(X_t)` for volatility in Algorithm 1, with `median` for output consensus. The Phase 0 correction to the earlier brief is right: follow the PDF rather than the brief.
3. Published Equation 12 adds `beta = beta_star/sigma_normal` with median-based baseline calibration; published Equation 18 is the revised recovery formula and yields 4 rounds for its numerical example. The report identifies both.
4. The exact/published-comparator distinction is properly tracked: cumulative static Equation 2, greedy minimum-degree MIS (exact MIS for audit only), and method-specific K constants.
5. The test log independently confirms it **reports** `148 passed in 68.77s`, exit code 0. That is evidence of the unchanged *legacy* suite, not journal-configuration validation; code and environment were not supplied for rerunning it here.
6. The register keeps ambiguity visible, and the audit says no journal-setting simulations were run. Preserve that separation.

## 2. Decisions for the assumption register

| Assumption IDs | Decision | Required qualification or action |
|---|---|---|
| **A-01** (raw vs normalized beta) | **APPROVE** two co-equal beta interpretations | Preserve both; never infer the authors' actual implementation from whichever curve matches best. Log numerical effective beta, sigma_normal and alpha per round. |
| **A-02** (calibration) | **APPROVE AS ASSUMPTION** independent 30-calm-round median | Paper gives a *30-day example*, not a verified 30-round experimental procedure. Predeclare independent calibration and trial-prefix alternatives; validate no event/future leakage. |
| **A-03** (variance vs SD multiplier) | **APPROVE** both interpretations | Also mark the **closest section-specific reading** before running: E2/E4/E5 Section 7.1 and abstract explicitly describe **SD × gamma**; E3 Section 7.3 explicitly describes **variance × 50**. Run cross-readings as sensitivity, without hiding contradictory results. This is a *textual anchor*, not an empirically selected winner. |
| **A-04** (conflict threshold) | **PROVISIONALLY APPROVE** shared fixed `theta=3*mu_d` | The paper has **no published theta**. Mark this prominently as an assumption; the cumulative static graph becoming complete early is a major confounder. Make both method-aware K-scaled and horizon-scaled/static alternatives **mandatory preregistered diagnostics**, not optional after examining outcomes. They are not the published comparator; never replace the shared-theta result with them. Record graph density, MIS size/members, pre-event flags and honest trust trajectories. |
| **A-05, A-06, A-07, A-08** | **APPROVE** | Greedy min-degree + low-index tie, zero self-weight in literal Eq. 1, Algorithm 1 order, mean-centered population SD. For A-06, keep the no-eligible-input error policy in the simulation-only profile; separately document any missing-report extension. |
| **A-09** (round indices) | **APPROVE** first malicious round **100** on 0-based rounds `0..139` | This best matches Section 7 and Fig. 3. Include the `first_malicious_round=101` declared sensitivity; report both index and inclusive TtD. |
| **A-10, A-11** | **APPROVE WITH SCOPE LABEL** | Primary attack reports exactly `y+delta`; noise-augmented attack as sensitivity. Synthetic truth is a **surrogate**, not a replication of the paper's historical ETH/USD dataset. The common truth cancels for additive same-scale pairwise differences; record a test, retain the data-acquisition gap. |
| **A-12, A-13** (E2 design) | **PROVISIONAL; NEEDS MANDATORY FACTORIAL ALTERNATIVES** | Post-switch window 100–139 with three **active** attackers may be used as the *preregistered main assumption*, but **must not be described as the paper's confirmed design**: Section 3.2.2 says the flash-crash scenario has no malicious actors, while Table 4's FPR arithmetic uses 17 honest nodes. Before E1/E2, predeclare and implement **(i) three active attackers/17 honest, (ii) three designated but dormant attackers/17 counted honest, (iii) all 20 honest**, for a fixed window. Also report the predeclared windows (100–139, 75–85, whole run) with exact denominators. Distinguish what has genuinely observed attack labels from merely designated identities. Report a primary assumption by **provenance**, not by matching outcome. |
| **A-14, A-18, A-22** (metrics) | **APPROVE** distinct honest ever-flagged per trial + other metrics | The published 0.06±0.59 FPR is consistent with one trial flagging one of 17 honest nodes. It does **not establish the evaluation time window or whether the flag persisted**. Keep run as aggregation unit, display numerators/denominators, mean/SD/CI, pre-event false flags, endpoint flags, node-round FPR and honest-stake loss. |
| **A-15, A-16, A-17, A-19, A-20, A-21** | **APPROVE WITH ASSUMPTION LABELS** | `lambda=1/K_method`, stake 1, repeated slashing, no removal, zero initial weights, named seed streams, cumulative static Eq. 2 with K=31.5, half-up integer attackers, independent Python simulation. No authors'-code consultation without explicit approval. |
| **A-23** (pre-flagged attackers) | **APPROVE, STRENGTHEN DENOMINATORS** | Never count a pre-flagged attacker as a new one-round detection. Separately report (a) flagged at any point before attack, (b) flagged on last honest round, (c) eligible for fresh TtD, (d) newly detected, (e) censored/never detected. If no attacker is eligible in a trial, the trial's fresh-TtD is **undefined**, never silently dropped or assigned 1. Report coverage against all original attackers too. |
| **A-24, A-25, A-26** (E3) | **APPROVE WITH EXPLICIT HARM METRICS** | T=140 and 0–119 plot, 75–85 inclusive, 100 runs, per-run/per-node recovery, sustained recovery as diagnostic. **Mandatory:** minimum honest trust and threshold crossings during the crash, number of honest nodes slashed, repeated penalties, total honest stake lost, and whether penalties persist after score recovery. Fig. 5 visibly dips below tau=0.4; the narrative alone must not be used to call this harmless. |
| **A-27** | **APPROVE as unexplained published statement** | Do not invent volatility normalization in static Eq. 2. |
| **A-28** (attacker IDs) | **PROVISIONALLY APPROVE** highest IDs | Fig. 1 depicts oracle 20 adversarial but does not identify all three positions. Predeclare a seed-controlled random-ID sensitivity and a low-ID/tie-break stress case; log selected MIS membership by ID. |
| **A-29, A-30, A-31, A-32, A-33** | **APPROVE WITH REPORTING CLARITY** | The published 4,200-round greedy optimal-size claim must be compared on one clearly specified 30×140 scenario; cross-profile/method comparisons are extra audits. Label beta vs beta-star axes; E5 FPR inherits clearly labelled E2 design; volatility scales honest noise only; never recalibrate primary published K values. |

## 3. Critical corrections to make before headline runs

**C1 — Add a preregistered experiment-design grid.** The 4 beta×gamma profiles alone do not resolve E2's unknown episode/attacker assumptions. Document an explicit grid of attacker presence and event windows. Allow a limited predeclared complete subset for cost, but do not choose conditions using published-number proximity. Every CSV row must have `beta_mode`, `gamma_mode`, `attacker_state`, `event_start/end`, `fpr_window_start/end`, `theta_policy`, `identity_policy`, and the PDF/config hash.

**C2 — Guard against hidden graph degeneracy.** At `theta=3*mu_d`, static cumulative weights quickly exceed theta, yielding a nearly complete graph and usually a singleton greedy MIS. Require graph density, `|C_t|`, selected IDs, pre-attack flag status, and conditional FPR in *every* headline result. Include fixed theta sensitivities (2, 5, 10 multiples) plus K-scaled and elapsed-rounds-scaled diagnostics with the labels **NOT THE PAPER'S DEFINED CONFIGURATION**.

**C3 — Do not conflate a table's inferable denominator with its unreported protocol.** `17 honest` follows from the printed FPR granularity; an *active attack at round 100 during a flash crash* does not follow. Do not call A-13 a resolved published detail.

**C4 — Pre-flagged / censored TtD.** Report detection coverage and pre-flag rates on the full original attacker set, in addition to conditional fresh-TtD; do not compute a misleading run mean by discarding all pre-flagged/censored cases without disclosure.

**C5 — Recovery is not economic recovery.** The published Fig. 5 crosses the slashing threshold during the crash. Keep trust-score recovery and irrevocable stake loss separate and evaluate each under the *same* protocol.

**C6 — Preserve the raw vs normalized distinction in every plot/CSV.** The two interpretations can change first-round attack alpha by an order of magnitude. Record per-round sigma, sigma_normal, raw effective beta, beta_star, alpha and calibration provenance. E3 Section 7.3 says **variance** rises 50×, despite the figure looking more like a stronger shock; do not change the variance multiplier to match the plot.

**C7 — Reproducible baseline preservation.** Prior to code edits, capture and commit the current uncommitted research state **on a dedicated archival branch** after inspecting secrets/large artifacts, preserve its commit hash, and branch to `published-reproduction`. Do not rewrite legacy report results or retroactively alter frozen tests. Existing snapshot path/hash should be verified. Keep legacy reports unchanged and add a prominent index/README labeling them legacy (rather than adding banners to 19 files).

**C8 — Evidence limitations.** The current review cannot independently certify code mappings, YAML parity, manifest contents, snapshot completeness, or golden-trace correctness because those artifacts were not in the upload. The coding assistant should include manifest/assumptions YAML, validation output, code diff, and reference traces in the Phase 1 review packet.

## 4. Answers to the coding assistant's eight Phase 0 review questions

1. **A-01/A-03:** Approve all four crossed profiles; add section-specific textual anchors and keep alternatives equally visible.
2. **A-04:** Approve `theta=3*mu_d` as the preregistered *assumption only*. Make cumulative static graph diagnostics and method-aware/horizon-scaled theta sensitivities mandatory.
3. **A-12/A-13:** Permit active attackers and rounds 100–139 as an explicitly assumed scenario, **not a verified original protocol**. Require all-honest and dormant-identity alternatives, plus the preregistered time-window sensitivity.
4. **A-09:** Approve 0-based rounds 0–139; first malicious round 100.
5. **Git:** Make a safe archived commit on a new `legacy-prejournal-snapshot` branch (after checking what will be committed); create `published-reproduction` from that recorded state. Do not silently discard the uncommitted Phase 6 work.
6. **Legacy docs:** Leave originals unchanged; create `reports/published/README.md` explaining legacy status and linking to `LEGACY_TO_JOURNAL_DIFF.md`. New journal reports must be unambiguously separate.
7. **Solidity / Table 2:** Defer the decision and implementation until after the Phase 6 numerical/theory review. It is not needed for E1–E6, but remains necessary for a claim of **full system-level reproduction**. Do not mark the entire paper reproduced if Phase 7 is omitted.
8. **Historical ETH/USD:** Proceed with a clearly labeled deterministic synthetic truth for the initial journal simulation under additive shared-truth assumptions. Keep authentic data provenance an open item; a true historical-data replication cannot be claimed without it.

## 5. Phase 1 approval conditions and next review packet

**Phase 1 may start once** the coding assistant (a) updates `ASSUMPTION_REGISTER.md` and `assumptions.yaml` consistently with C1–C8, (b) records frozen choices with a revision/hash and timestamp, (c) safely commits/preserves the legacy work, and (d) explicitly says no journal E1/E2 outcomes were consulted to choose options.

The coding assistant should then complete the Phase 1 journal-specific engine and deterministic tests. Request these files for the next review:

- `reports/published/PHASE1_ENGINE.md` and a concise `git diff` or patch;
- `reports/published/ASSUMPTION_REGISTER.md`, `assumptions.yaml`, `PUBLISHED_PAPER_MANIFEST.json` and the frozen config/experiment-design manifest;
- complete Phase 1 test output including **legacy regression** and new journal-only tests;
- at least two independently hand-checked golden traces per beta mode, including greedy MIS selection order and intermediate `sigma`, `alpha`, edges, trust, flags and penalties;
- diagnostic example showing cumulative static graph density, MIS membership and pre-attack honest/attacker flags.

**Phase 2 remains a mandatory STOP/REVIEW gate before running E1/E2.** At that point review the entire generated-report protocol, calibration seeds, FPR counting windows, attacker-state alternatives and statistical aggregation. Differences from the paper must be reported, not tuned away.

## 6. Practical scope of this review

This decision approves the *documented Phase 0 research protocol and planned corrections*. It does **not** independently establish that the current Python code reproduces the equations, that historical price data are available, that the new simulations match the paper, or that published Theorems 1–4 are true. Those are later-stage questions.
