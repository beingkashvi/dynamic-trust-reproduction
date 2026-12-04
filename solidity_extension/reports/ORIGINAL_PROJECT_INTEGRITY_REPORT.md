# Original project integrity report (Phase G)

Written for: you and your independent reviewer.

**Conclusion: the approved Python reproduction is unchanged.** Every check below passed before and after the extension commit. No approved commit was rewritten, nothing was merged, and nothing was pushed.

## 1. Identifiers

| Item | Value |
|---|---|
| Approved baseline (`published-reproduction`) | `b073cc1e9e2e17d7539baf91de336a780e499cb5`, tree `029fc39aea7a8c7fe70615eca734c6aab9f2f6a3` |
| Phase 8 package commit (ancestor of the baseline) | `6379196b085af170ec39b5b45fa629586df232b0` |
| Extension plan commit | `5900371c99c39d37f9b05330517e0ffe7d7f794f` |
| **Extension implementation commit** | **`0c8a8b704025891ddcbf047545f5da1a68713420`** |
| Extension integrity commit | the commit adding this report and the post-commit logs. It touches only `solidity_extension/reports/` and `solidity_extension/evidence/` |
| Extension branch / worktree | `solidity-extension` at `/Users/kashvi/Desktop/dtd-solidity-extension` |
| Write-protected backup | `/Users/kashvi/Desktop/dtd_preservation_20261204` (`uchg`; same disk, not off-device) |

## 2. All refs, compared with the Phase A bundle

| Ref | Now | In Phase A bundle |
|---|---|---|
| `refs/heads/published-reproduction` | `b073cc1e…` | `b073cc1e…` |
| `refs/heads/main` | `ff20166e…` | `ff20166e…` |
| `refs/heads/legacy-prejournal-snapshot` | `080b5c68…` | `080b5c68…` |
| `refs/tags/baseline-v1` | `6838f69e…` | `6838f69e…` |
| `refs/heads/solidity-extension` | `0c8a8b70…` (new) | — |

The `published-reproduction` reflog's last entry is still the 2026-11-07 Phase 8 commit. `solidity-extension` descends from `b073cc1`, and no other branch contains its commits. No remote is configured.

## 3. Checks (`evidence/phase_g/phase_g_integrity.sh`)

| # | Check | Pre-commit | Post-commit `0c8a8b7` |
|---|---|---|---|
| 1 | `published-reproduction` → `b073cc1`; main checkout on that branch; package commit present and an ancestor; tree equals the Phase A record | PASS | PASS |
| 2 | Main checkout `git status --porcelain` is empty | PASS | PASS |
| 3 | Tracked-file manifest regenerated at `b073cc1` is byte-identical to the Phase A manifest (1,706 files) | PASS | PASS |
| 4 | All 1,706 working files in the main checkout hash-equal the manifest | PASS | PASS |
| 5 | Files in the main checkout modified since Phase A (outside `.git`): 0 | PASS | PASS |
| 6 | Committed paths outside `solidity_extension/` changed since `b073cc1`: 0 | PASS | PASS |
| 7 | Untracked or ignored paths outside `solidity_extension/` in the worktree: 0 (see Sec. 4) | PASS, after removal | PASS |
| 8 | Both PDFs byte-equal the backup copies; the journal PDF equals the pinned `7d9b05be…c7de` | PASS | PASS |
| 9 | `data/raw` content equals the backup tar | PASS | PASS |
| 10 | Raw archives equal the `FINAL_STAGE_GATE.json` hashes; results folders equal their archives (52,834 + 28,042 + 9,064 files) | PASS | PASS |
| 11 | All 54 backup files verify against `BACKUP_SHA256SUMS.txt`; the backup is still write-protected | PASS | PASS |
| 12 | 181 key files equal the manifest: `dtd/`, `experiments/`, `tests/`, experiment registry, pre-registered experiments, config manifest, data provenance, `DECISIONS.md`, `APPROVALS.json`, both stage gates, final comparison tables, claim and theorem verdict matrices, the official E1–E6 tables, the Phase 7 scope record, the Phase 8 reports and evidence, the Phase 6 approval and the Phase 8 review files | PASS | PASS |
| 13 | Phase 7 marker `**Phase 7 is OUT OF SCOPE**` present; Phase 6 approval and theorem matrix equal the `FINAL_STAGE_GATE.json` hashes | PASS | PASS |
| 14 | Stated conclusion present and unchanged in `PHASE8_FINAL_CLOSURE_RESPONSE.md`: *"The published paper is not reproduced as a whole under the frozen simulation assumptions."* | PASS | PASS |
| 15 | No file under the original `reports/`, `dtd/`, `experiments/` or `tests/` mentions the extension. No Solidity result was folded into the E1–E6 or Phase 8 tables | PASS | PASS |

Logs:

- `evidence/phase_g/phase_g_log_precommit.txt` and `phase_g_log_postcommit_0c8a8b7.txt`;
- per-file hashes in `key_files_*.txt`;
- Phase A: `evidence/phase_a/phase_a_log.txt`, including the bundle recovery demonstration.

## 4. One event to note

The first pre-commit Phase G run failed check 7. It found `dtd/__pycache__/` in the **extension worktree**, created at 17:56:51 by one early exploratory Python import that ran without `PYTHONDONTWRITEBYTECODE=1`.

- **What it was:** six bytecode files, git-ignored, with no source change. The main checkout was never affected (checks 4–5).
- **What was done:** its listing and hashes were recorded in `evidence/phase_g/removed_worktree_pycache.txt`, the cache was deleted from the worktree, and the check was rerun and passed.
- **Since then:** no cache has reappeared (checks 7 and 15 post-commit).
- **The failing log was not kept.** The rerun used the same label and overwrote `phase_g_log_precommit.txt`. The failure is documented only here and in `removed_worktree_pycache.txt`. The failing run's output read: `uncommitted, untracked or ignored paths outside solidity_extension/ in the worktree: 1`, `!! dtd/__pycache__/`, `FAIL: worktree dirty outside solidity_extension`, `PHASE G FAILED (precommit): 1 failure(s)`. Every other check in that run passed.

## 5. Reproducibility of the extension commit

A clean `git clone` of `solidity-extension` at `0c8a8b7` was taken into scratch space. In it:

- `npm ci`, `npx hardhat test`, the fixture run, the comparison and the gas benchmark all exited 0, with 37 tests passing;
- the regenerated Solidity outputs, comparison and gas files were byte-identical to the commit (`git status` empty).

Evidence: `evidence/post_commit_0c8a8b7/`.

## 6. What was not done

- **No Python reruns.** No original Python experiment was rerun.
- **No approved files or results touched.** No approved file was edited, regenerated or reinterpreted, and no result was overwritten. The Phase 7 scope-exclusion record was not modified.
- **No history changes.** No rebase, amend, squash, reset or force-push was performed.
- **No merge.** `solidity-extension` was not merged into `published-reproduction` or `main`.
- **No push.**
- **No approval claimed.** The extension is not declared independently approved.
