# Raw archive and backup status

Raw trial records are deliberately outside Git. Git holds the code, reports, official tables and logs. **Last checked 2026-11-06.**

| Phase | Local archive (read-only) | Archive SHA-256 | Independent copy |
|---|---|---|---|
| 3 (E1, E2, A29) | `/Users/kashvi/Desktop/dtd_snapshots/phase3_journal_R2_20261105/journal_R2.tar` | `812064c9f5f93e552a31e4beff158d3fd74460938fbf30577e78a56d4b04fb07` | **In iCloud Drive,** `dtd_reproduction_backups/phase3_journal_R2_20261105/`. macOS reports it uploaded and local checksums pass. **Not confirmed by downloading it from another device** |
| 4 (E3, E4) | `/Users/kashvi/Desktop/dtd_snapshots/phase4_journal_R2_phase4_20261105/journal_R2_phase4.tar` | `2bb8ba18c18355058a8aa64df486dcaddd969a725a5459643c2233ffc19ed508` | **None.** One archive copy on this Mac's disk, plus the working folder on the same disk |
| 5 (E5, E6) | `/Users/kashvi/Desktop/dtd_snapshots/phase5_journal_R2_phase5_20261105/journal_R2_phase5.tar` | `0c7e458325c225958c4f6d5fc4237172747947e92d4a4b1418a738546d54fdbe` | **None.** One archive copy on this Mac's disk, plus the working folder on the same disk |

**Accepted risk.** The user deferred further backups on 2026-11-05 (`DECISIONS.md` J4-1). Independent reviews R3, R3-M and R4 recommend an off-device copy. A disk failure would lose the byte-identical Phase 4 and Phase 5 records until one exists. Rerunning could regenerate equivalent records from the commit and seeds, but that would be a new execution rather than the reviewed evidence. **There is no verified off-device backup of Phase 4 or Phase 5.**

**Protection.** All three archives and all three run folders (`results/published/journal_R2`, `journal_R2_phase4`, `journal_R2_phase5`) are set read-only. All three archives pass `shasum -a 256 -c SHA256SUMS`.

Reviewed report hashes: `PHASE3_RESULTS.md` `b688b20d63cd1290ca5f19e3336ab7454bd025635fea1abf71bad1229d846e04`; `PHASE4_RESULTS.md` `12167095ca42397f357f153745ecc6c4efdd7e5736b474fdbba8a31d6335d280`; `PHASE5_RESULTS.md` `eb8c21f8812a2c3c1a1d664913d18bae27c9160e0e31456f1850e382f05733a2`.
