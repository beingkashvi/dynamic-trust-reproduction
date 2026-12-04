# Phase 3 release record (E1 and E2)

Written after the runs finished. No outcome was read to produce this file.

| Item | Value |
|---|---|
| Phase 2 commit | `c3a3bfc5b4371271e9f936ff3165781d410887d4` |
| Approval commit (phase3 only), and the commit of every record | `211f483db5e6f3915e4ffbcd56726306fd7b7c54` |
| Raw source hash | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839` |
| Analysis hash | `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254` |
| Published PDF SHA-256 | `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de` |
| Release check before the runs | READY (`release_check_phase3.txt`) |
| Run window (UTC) | 2026-11-05T09:10:20Z to 2026-11-05T09:36:13Z |
| Records | E1 31 cells, 3,100; E2 490 cells, 49,000; all with `git_dirty_at_run` false |
| Provenance check | 0 problems (`phase3_provenance_check.txt`) |

## Open items

- A29 (3 cells, 90 runs) has not been run, so the phase3 stage is incomplete.
- No official summary has been generated.
- After the approval commit the suite is 460 passed, 2 failed (`pytest_approval_commit.txt`). Both failures assert that APPROVALS.json approves nothing. The tests were not edited.
- `.gitignore` gained `results/published/journal_*/` in the Phase 2 commit, an addition not listed in review R2c.
