# Freeze log

Each entry records documents whose choices are frozen. A frozen document changes only through a new version with a logged decision in `DECISIONS.md`; the old hash stays here.

## F1 — register frozen v1 and design grid v1

| Field | Value |
|---|---|
| Timestamp | 2026-11-04T19:05:42Z (2026-11-05 00:35 local, UTC+05:30) |
| Trigger | Independent review R0, conditional approval to start Phase 1; R0 condition (b) |
| Base revision | commit `080b5c68d643cd7b7a02bd542fff91b628c05bc5` (branch `legacy-prejournal-snapshot`); work continues uncommitted on `published-reproduction` |
| Decision | J1-6 |

| Frozen document | SHA-256 |
|---|---|
| `reports/published/ASSUMPTION_REGISTER.md` (frozen v1) | `4a8a6640b28797cd3f567be5c7be272fa2e92b948332949d653e361f91f18e2a` |
| `reports/published/assumptions.yaml` (frozen v1) | `1c9da5093152758f3403afcacca261744594ac252b85a3577ec2bc129f20b750` |
| `reports/published/PRE_REGISTERED_EXPERIMENTS.yaml` (design grid v1; protocol to be completed in Phase 2) | `06c6bd05ea477841d77e63f947d15c457ea229fb982fdb0f0027e33aea9436d6` |
| `reports/published/PUBLISHED_PAPER_MANIFEST.json` (Phase 0, immutable) | `2782073ebcb0f3b3fb4b2e9b519ce1ef419251985b4e0798a09f9d21675ff5df` |
| `reports/legacy/LEGACY_MANIFEST.json` (783 legacy files) | `01e268b9b67fcc7a354e9b6c3906eefb106dc66cd090e8dbeb3ea4ef91ad2bfc` |

**Validation at freeze:** `scripts/check_register_parity.py` reported 33 YAML entries, 33 register index rows and 33 register blocks, with 0 status mismatches (`logs/phase1_register_parity.txt`).

**Statement (R0 condition (d)):** no journal-setting E1–E6 simulation had been run, inspected or consulted when any frozen choice was made. No journal-setting simulation of any kind had been run at freeze time.

## F2 — experiment registry v2 and Phase 2 protocol

| Field | Value |
|---|---|
| Timestamp | 2026-11-05T07:13:50Z (12:43 local, UTC+05:30) |
| Trigger | Phase 1 independent review (CONDITIONAL PASS); protocol revisions J2-1 to J2-6, recorded before any E1–E6 run |
| Base revision | commit `bb0d94cefbc0dcb49edeb09de1d447b4b875fc89` (Phase 0–1, branch `published-reproduction`); Phase 2 changes uncommitted on top; SHA-256 of the tracked diff vs `bb0d94c`: `0527b0fec76a4342a3d47aa426b4b85806d372bccb80704d68f4c8f45d26456a` |
| Journal source content hash (key of every run record) | `76b3a002a428a96095d0aa566ff048240548914cd1aeedc4e2833788555a171a` |
| Decision | J2-7 |

| Frozen document | SHA-256 |
|---|---|
| `reports/published/PRE_REGISTERED_EXPERIMENTS.yaml` (registry v2) | `2b7ebe057001cc95046c63f4452bbe8229ca63378f8d12378bbc09f385aa04bc` |
| `reports/published/EXPERIMENT_REGISTRY.json` (1,171 cells, 88,390 runs) | `0dfd6adb50289575f564ce35b2a8b46ecac998144e6261735ef9a1b36da21d0c` |
| `reports/published/PHASE2_PROTOCOL.md` | `26edb96a9355368c84aabc2fb41e33ef2cf0ffb326862c0fa0eb7e2e198a01fd` |
| `reports/published/GRAPH_DEGENERACY_NOTE.md` | `35b52b9db49eed1a8076c79cf35b0e4972b5e1d680b5559d7fa0ca2ef2f1010a` |
| `reports/published/REPORT_GENERATOR_CHECKS.md` | `556e1629539f5e5d9f1efd8168c30c291fa8a6bf10e1ae520dda7ab250d67d79` |
| `reports/published/DATA_PROVENANCE.json` | `bcdd59cb20957aa4dddb627e455dd4cd14fbdc08623bd6eb720b66afa7847738` |
| `reports/published/APPROVALS.json` (no stage approved) | `da23f58d17da45603b6a201a5ccd1d8730fcbba1fb86caba6a688120b69cd19b` |
| `reports/published/logs/phase2_code_diff.patch` | `cc368639b6cadccbd948b98bb71170a1e9bb2ff5e43185cb9168bac6d0718573` |

**Kept unchanged from F1** (re-hashed at F2):

- register `4a8a6640…8e2a`;
- YAML `1c9da509…b750`;
- design grid v1, archived at `archive/PRE_REGISTERED_EXPERIMENTS_v1.yaml`: `06c6bd05…36d6`, equal to its F1 hash.

**Validation at freeze:**

- Registry parity (YAML v2 ↔ JSON): 0 problems.
- Register parity: 33/33/33, 0 problems.
- Full suite: 345 passed (148 legacy + 197 journal).
- Smoke: clean ≡ resumed, 41 of 41 files byte-identical; idempotent rerun wrote 0 files.

**Statement:** no E1–E6 run under journal settings had been made, inspected or consulted at freeze time. The only journal-setting runs were calm, non-headline smoke cells (seeds ≥ 90000) and equality-only engine-vs-reference tests.

## F2b — corrections after independent review R2

| Field | Value |
|---|---|
| Timestamp | 2026-11-05T07:58:33Z (13:28 local, UTC+05:30) |
| Trigger | Independent review R2 (CONDITIONAL PASS); decisions J2-8 to J2-16 |
| Base revision | commit `bb0d94cefbc0dcb49edeb09de1d447b4b875fc89`; Phase 2 and R2 work uncommitted on top (commit pending the user) |
| Raw source hash (key of every future run record) | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839`. It replaces F2's `76b3a002…171a` because of one approval-gate fix in `runner.py` (J2-14). The other 10 hashed files are unchanged |
| Analysis hash | `ada54e8c85869432b3cf8872184f721f6e94f9e4e7e5a00244a331a740e64e9e` |

**New or revised:**

| Document or code | SHA-256 |
|---|---|
| `reports/published/ANALYSIS_BASELINE.json` | `cfbbc946e16440f221c236f674f14a7f95f39d5bb5993ae6d78a86c8f4ed87f8` |
| `reports/published/PHASE2_PROTOCOL.md` (F2b; adds Sec. 15) | `a7e45b96128510347580e1d758ceb2f82b05b85735d9e6d70b7a8b0141ebccb8` |
| `reports/published/GRAPH_DEGENERACY_NOTE.md` (F2b) | `49a0dcf518da859faf3c6b14d16f4f16c4009a7e212dd4ec42e847f30680ccc6` |
| `experiments/published/summarize.py` | `451d49c5cc2f5526ca1856a2a0eaa3632f0a92e55d623309786be05fc0b84bce` |
| `experiments/published/comparisons.py` | `6421cdc5301dec91479ed5d212fac06ef12244e60bcdf2bb1bfb3f11771ae60f` |
| `experiments/published/validate_results.py` | `d9332bd1d9c73e4c129da5b4d919dd6819d75ead4c0578f6b83264f8124b4fbe` |
| `experiments/published/release_check.py` | `45da48f01e598b64a8557dd4f363c1cb0c1d483425b4902d2523a25dd73d6544` |
| `experiments/published/runner.py` | `1b6ee84bba73c1f4d6961e204a74e81c5a37a70d298b7d1358736b6fa066985e` |

**Unchanged from F2 (re-hashed at F2b):**

| Document | SHA-256 |
|---|---|
| `PRE_REGISTERED_EXPERIMENTS.yaml` (registry v2) | `2b7ebe05…04bc` |
| `EXPERIMENT_REGISTRY.json` (1,171 cells, 88,390 runs) | `0dfd6adb…1d0c` |
| `APPROVALS.json` (no stage approved) | `da23f58d…d19b` |
| `ASSUMPTION_REGISTER.md`, `assumptions.yaml` (frozen v1, F1) | `4a8a6640…8e2a`, `1c9da509…b750` |

**Archived unchanged:**

| Archived file | SHA-256 |
|---|---|
| `archive/PHASE2_PROTOCOL_F2.md` | `26edb96a…01fd`, equal to its F2 hash |
| `archive/GRAPH_DEGENERACY_NOTE_F2.md` | `35b52b9d…010a`, equal to its F2 hash |
| `archive/PRE_REGISTERED_EXPERIMENTS_v1.yaml` | `06c6bd05…36d6`, equal to its F1 hash |

**Validation at freeze:** full suite 436 passed (148 legacy + 288 journal); `logs/phase2_r2_validation.txt` reports 0 failures; mutation check 9 of 9.

**Statement:** no E1–E6 or A29 run or outcome had been produced or consulted at freeze time. Every change in F2b comes from the review or from a defect found while checking it, not from any result.

## F2c — release-integrity corrections after independent review R2b

| Field | Value |
|---|---|
| Timestamp | 2026-11-05T08:25:05Z (13:55 local, UTC+05:30) |
| Trigger | Independent review R2b (conditional acceptance); decisions J2-17 to J2-21 |
| Base revision | commit `bb0d94cefbc0dcb49edeb09de1d447b4b875fc89`; Phase 2, R2 and R2b work uncommitted on top (commit pending the user) |
| Raw source hash | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839`, **unchanged from F2b** |
| Analysis hash | `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254`. It replaces F2b's `ada54e8c…4e9e` because `summarize.py` and `validate_results.py` changed |

**New or revised:**

| Document or code | SHA-256 |
|---|---|
| `reports/published/ANALYSIS_BASELINE.json` | `9bd9ece1a6baa607ccbc603fb04df56e9b9e207138e385f576e5f316587010e4` |
| `experiments/published/summarize.py` | `50de8f958b72372183a9f4a4649ac24d20e51bab4bc2ca460d695aef005bbd51` |
| `experiments/published/validate_results.py` | `babe47343cf15313f64e3b2c4dd50b43fc713a5cd0b8b52da013fedd12f0f48a` |
| `experiments/published/release_check.py` | `35537b5724ac17d8ee0b807ead3d51252e359ef8423a5a7f9a1c53340405f1dd` |

**Unchanged from F2b (re-hashed at F2c):**

| Document or code | SHA-256 |
|---|---|
| `PRE_REGISTERED_EXPERIMENTS.yaml` (registry v2) | `2b7ebe05…04bc` |
| `EXPERIMENT_REGISTRY.json` (1,171 cells, 88,390 runs) | `0dfd6adb…1d0c` |
| `APPROVALS.json` (no stage approved) | `da23f58d…d19b` |
| `PHASE2_PROTOCOL.md` (F2b) | `a7e45b96…ccb8` |
| `experiments/published/comparisons.py` | `6421cdc5…e60f` |
| `experiments/published/runner.py` | `1b6ee84b…985e` |

**Archived unchanged:** `archive/ANALYSIS_BASELINE_F2b.json`, `cfbbc946…87f8`, equal to its F2b hash.

**Validation at freeze:** full suite 462 passed (148 legacy + 314 journal); `logs/phase2_r2b_validation.txt` reports 0 failures; each of 7 fix removals is caught by the new tests (`logs/phase2_r2b_revert_check.txt`).

**Statement:** no E1–E6 or A29 run or outcome had been produced or consulted at freeze time. Every change in F2c comes from review R2b and touches reporting or release-gate code only.
