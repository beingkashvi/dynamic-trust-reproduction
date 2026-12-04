# Final evidence index

**Scope.** Every official result, raw archive, report, independent review, script, figure, log and commit behind the simulation-only reproduction of Ababneh et al., *Cluster Computing* 29:725 (2026). Full SHA-256 values are computed from the files as they stand at hand-over. **The Phase 8 package is uncommitted, on top of gate commit `57215dd`.** This index can't contain its own hash; that is reported in the hand-over.

**Start here:** `FINAL_EXECUTIVE_SUMMARY.md`, then `FINAL_REPRODUCTION_REPORT.md`.

## 1. Reference and frozen identity

| Item | Value |
|---|---|
| Journal PDF | `dynamic_trust_final_paper.pdf`, SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de` (not tracked by git) |
| Raw source hash, frozen engine | `563027245b710312643f2d2278eaa12e88c11e3d23261efaf99c52863b6f9839` |
| Analysis hash, official tables | `ba3f93a4a343a5a3fe3649bbc0cc462c841d126cdc0f9641fd5f184082388254` (version A1) |
| Registry | `EXPERIMENT_REGISTRY.json` SHA-256 `0dfd6adb50289575f564ce35b2a8b46ecac998144e6261735ef9a1b36da21d0c`, version 2, 1,171 cells |
| Published values located in the PDF text | `phase8_evidence/derived/published_value_locations.txt` |

## 2. Git commits

| Role | Commit |
|---|---|
| Phases 0–1: audit, frozen register, engine | `bb0d94cefbc0dcb49edeb09de1d447b4b875fc89` |
| Phase 2: protocol, registry v2 | `c3a3bfc5b4371271e9f936ff3165781d410887d4` |
| Phase 3 approval and execution (E1, E2, A29) | `211f483db5e6f3915e4ffbcd56726306fd7b7c54` |
| Phase 3 closing | `a367021f076df0a6845e0793583c63f63f9ef884` |
| Phase 4 approval and execution (E3, E4) | `1d91c8f8dc8991e6a83b67ea5a3cbeeffdc94450` |
| Phase 4 closing | `307c069cd7eb17403064ff497d2919cbeec36ce5` |
| Phase 5 approval and execution (E5, E6) | `e5e63b24ae3e83a84b75b7bc7e5522835c3ac1ae` |
| Phase 5 closing | `3d7c1b0232ee66600959dae878d1675bbf583c89` |
| Phase 6 authorization and theory gate | `2181fe420940bad6bc1e15b6ec7b351238f2d157` |
| Phase 6 R6b package | `ad82a16669a0c23ff85631ae3324c9262a2ef8e8` |
| Phase 6 R6b post-commit evidence | `3a4105db97f33c18f33cad62b8456931d095ba74` |
| Phase 6 R6c correction | `b5bbcd31fe4cc22daea88ec5a56d76b4adf37376` |
| Phase 6 R6c closure evidence | `b944c6a721cb0d92b9beb9a2d538fed1d30450ae` |
| Phase 6 formal closure | `5b75b49df0132fe384061438257c2c3eb3b697bf` |
| Phase 7 out of scope; Phase 8 approval and final-stage gate | `57215dd38350d6ad420d12c875327c2ffe0887c2` |

## 3. Raw archives and run folders

| Phase | Archive | SHA-256 | Off-device copy |
|---|---|---|---|
| 3 | `/Users/kashvi/Desktop/dtd_snapshots/phase3_journal_R2_20261105/journal_R2.tar` | `812064c9f5f93e552a31e4beff158d3fd74460938fbf30577e78a56d4b04fb07` | iCloud Drive, reported uploaded; **not verified from another device** |
| 4 | `/Users/kashvi/Desktop/dtd_snapshots/phase4_journal_R2_phase4_20261105/journal_R2_phase4.tar` | `2bb8ba18c18355058a8aa64df486dcaddd969a725a5459643c2233ffc19ed508` | **None** |
| 5 | `/Users/kashvi/Desktop/dtd_snapshots/phase5_journal_R2_phase5_20261105/journal_R2_phase5.tar` | `0c7e458325c225958c4f6d5fc4237172747947e92d4a4b1418a738546d54fdbe` | **None** |

Working run folders, read-only and not tracked by git: `results/published/journal_R2` (52,834 files), `journal_R2_phase4` (28,042) and `journal_R2_phase5` (9,064). They are byte-identical to the archives (clean-room check). Status: `RAW_ARCHIVE_STATUS.md`.

## 4. Official tables

All 32 match their manifest hashes. The full list with SHA-256 is in `phase8_evidence/derived/official_file_hashes.csv`. Manifests:

| File | SHA-256 |
|---|---|
| `results/published/journal_R2/official/A29/analysis_A1__ba3f93a4a343/summary_manifest.json` | `a441f8dab8846de6012980913ab4141afc9aacef48c8122f0a52837672d373cd` |
| `results/published/journal_R2/official/E1/analysis_A1__ba3f93a4a343/summary_manifest.json` | `8d77391a4a76ed607960fd793ec133c99ab52daa3b2cd3da818804c8dbf9bd8a` |
| `results/published/journal_R2/official/E2/analysis_A1__ba3f93a4a343/summary_manifest.json` | `4870d04d398af3a36ddc08b9ed61d7a3bd164b5290d32dd5d84a1263f1272e97` |
| `results/published/journal_R2_phase4/official/E3/analysis_A1__ba3f93a4a343/summary_manifest.json` | `61734403d77fdb6b5fac341fa46daa30e50dc2f00c1655732b43ab4d5454194d` |
| `results/published/journal_R2_phase4/official/E4/analysis_A1__ba3f93a4a343/summary_manifest.json` | `7f2452b0b1af4ec9d4a1d2d40855019de28bd1b2bcf7ab84fdf9a7ecd0e49193` |
| `results/published/journal_R2_phase5/official/E5/analysis_A1__ba3f93a4a343/summary_manifest.json` | `c089af2f38ebd955be40dda4b38625851a2faadf809baaaa5a8d9ebf49b93e0a` |
| `results/published/journal_R2_phase5/official/E6/analysis_A1__ba3f93a4a343/summary_manifest.json` | `9926d1774e44d7bbfdedb8763f027da198278c36221e06d3cd4bb1f936f808fb` |

## 5. Phase 8 deliverables

| File | SHA-256 |
|---|---|
| `reports/published/FINAL_EXECUTIVE_SUMMARY.md` | `e4dad6015065233004a8ed07377c8a5597a2310781359ed1ead36942785ea44d` |
| `reports/published/FINAL_REPRODUCTION_REPORT.md` | `73898a1749e3288f37b383314c6f2ce804721bdf7acda1b0bba811f8f36e9949` |
| `reports/published/FINAL_CLAIM_VERDICT_MATRIX.csv` | `af47da0b025a3804019b6eea830de373fb4f6eb4e9b03ebc6bb63440d95e3aea` |
| `reports/published/FINAL_COMPARISON_TABLES.csv` | `456e14cc5bafadc5103431724f31a9e9162fb28ce786c9122519d081f21576e2` |
| `reports/published/FINAL_ASSUMPTION_AND_LIMITATION_REGISTER.md` | `29fb1e20895c1baca4f52808cf48fcbbabd2eb6b2cd3b42aa7a2e3e61c4a7420` |
| `reports/published/FINAL_REPRODUCIBILITY_AUDIT.md` | `405ef2653f775592f50c03e4ca88a231c82fc4efd5b3c876377b98820fa92cb8` |
| `reports/published/PHASE7_SCOPE_EXCLUSION.md` | `d4691ba5d5af869a870fa41dd042249ff1e4c3545f22a5ad38c48325100c0a50` |
| `reports/published/PHASE6_FINAL_CLOSURE.md` | `aa724ff8fe9ee575cc9f1005ee069a2297ecdcf79f444bda0ffdac6c3556c77b` |
| `reports/published/FINAL_STAGE_GATE.json` | `592b62caaebb1471033d7120e610ffb2efcfa468f74c773f4bb18ebc32ac1cd8` |
| `reports/published/APPROVALS.json` | `e483fb2eb8f7db5f809528ac8840a801bc236d409c0c62eeceb315725f0b1a60` |
| `reports/published/DECISIONS.md` | `6f90dea2cd619dd1480692f5211d923aa6c3986fecc987e20122f7f2c50a30aa` |

### Scripts and tests (`final_published/` is separate from the frozen engine and runs no simulation)

| File | SHA-256 |
|---|---|
| `final_published/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `final_published/aggregate.py` | `325c1e4d296967b6899fa08f2fe646fceabc26ee0f4df22889abaeadf0bb6f24` |
| `final_published/claims_matrix.py` | `dcd04f5ef50b32eae86eafa74c580f55ec21fa279d47b5bbf01e06b0716d83b6` |
| `final_published/cleanroom.py` | `88c7d7f78cb911953a1d7a952a76fee5ea294a9d6b2689904e13f68e29b46641` |
| `final_published/cleanroom_tables.py` | `b7b4bfd3d6bfeb2b66e7e6b165e2a6ff274e77be9bd72a026a3ee6eb1494fe3a` |
| `final_published/compare.py` | `7c0b2f6ea9e3cb3f23d1cccea8340e3705d1f9325205d7c2bcc8f5189dbad029` |
| `final_published/figures.py` | `3571bbfa52c2dd440e4766215aadbf3473e20daa93ddd553a8070be4cf6fd663` |
| `final_published/release_gate.py` | `19ebc69210fdf892fa99be7c83f6934007a8d0b9285bf6571f2ff6ee0ce935bf` |
| `final_published/run_phase8.py` | `0a5b54413f35ad320551167b62d9b5e982b24bad1e3d543ef040d365f9a5e59a` |
| `final_published/stats.py` | `6fd18bf88fd71fce984c8af06e0a7b975913d621169a1ced0449cd0e406b9583` |
| `tests/published/test_final_gate.py` | `4bab00cdf85f5168f850e12647990719a94e5a11e5887f1cbc29dce34e205310` |
| `tests/published/test_phase8_final.py` | `c76e9f95eef2edaa8a102e7b3658dbed68c6d9a5789cad5905616a3219ca385c` |

### Derived data, figures and logs

| File | SHA-256 |
|---|---|
| `reports/published/phase8_evidence/derived/independent_aggregation.txt` | `f4bcb0b0d8174f2671a1606a233bee6cff61456516aac73c7fc50611236efe01` |
| `reports/published/phase8_evidence/derived/official_file_hashes.csv` | `7afcddb4b666128aaf5dce6e736037f1071514750a85fd8b0c989cb581c3544c` |
| `reports/published/phase8_evidence/derived/published_value_locations.txt` | `ed5fe2756625f85fb8cd6c6f3716a747631786febf8d69b818fed23ac0b968cb` |
| `reports/published/phase8_evidence/derived/recomputed_cells.csv` | `cbde8f7265cde288cdef54e3ad8f64dc2804966c8cbf0e6f6a6152dd3d2f429b` |
| `reports/published/phase8_evidence/figures/fig_final_e3_recovery_and_stake.png` | `5933d20231e3849b17effb6a25af61c7133f87f6c8d719eef4c62a4f37a21f25` |
| `reports/published/phase8_evidence/figures/fig_final_e4_beta_sensitivity.png` | `52b70936819f4d9ab52983861d209b1fb3c35df02593f68d0925f735909f8874` |
| `reports/published/phase8_evidence/figures/fig_final_fpr_e5_both_readings.png` | `d978a05b923ad3a72c9f7646c83361feec0694d8ad7e349c542f6cb7cda79c77` |
| `reports/published/phase8_evidence/figures/fig_final_ttd_vs_paper.png` | `80954ff64ceb01b16e3a5b09f4b5ecfffc96aae9fb11a4ed18fea65e906b48e7` |
| `reports/published/phase8_evidence/logs/cleanroom_archive_and_verify.txt` | `eb0a58784c68253bbdf5f4035d21b7cbe378f0b0b6705227db6ee8a7701b5e6e` |
| `reports/published/phase8_evidence/logs/cleanroom_table_regeneration.txt` | `bcd9b7cfbdafbde85a700fb954a0c522dd07e1dd1821407076770984a68385a4` |
| `reports/published/phase8_evidence/logs/final_gate_phase8.txt` | `e0f5c63fa7fd4560cd9a1b4f0282a50edd4ce53c55b57d0d254782b174bb7bea` |
| `reports/published/phase8_evidence/logs/independent_aggregation.txt` | `f4bcb0b0d8174f2671a1606a233bee6cff61456516aac73c7fc50611236efe01` |
| `reports/published/phase8_evidence/logs/pytest_at_gate.txt` | `207e33b9ce2a20cc27fd934ba9add56aea733c4353ffdeee573e2ca97798e720` |
| `reports/published/phase8_evidence/logs/pytest_final_phase8.txt` | `4fde51f5c3d523a498633afcec4dbf3789804184576cffaabd1479ea1db3a097` |
| `reports/published/phase8_evidence/logs/release_check_phase8.txt` | `56688f2c1c5ecda815b377ef32ac152981403badcb0de8cbf94b40628c9cc996` |

**How to regenerate:** run `python -m final_published.run_phase8 --part aggregate`, then `--part compare`, then `--part figures`. Each refuses unless `phase8` alone is approved. The gate is `python -m final_published.release_gate --stage phase8`. The clean room is `python final_published/cleanroom.py <new folder> <commit>`, then `final_published/cleanroom_tables.py 1` run from the extracted code folder. A second run of the aggregator, comparison and figures was byte-identical.

## 6. Phase reports, errata and review responses

| File | SHA-256 |
|---|---|
| `reports/published/PHASE0_AUDIT.md` | `e57a9b9de37ee51f0717f575620aab58a62e981fc782a23c9ddbce44e0f372d5` |
| `reports/published/PHASE1_ENGINE.md` | `73f3cd9069c3b01ce44735804e74ec7cf220f771401e5a83a9aecd66fd3975b1` |
| `reports/published/PHASE2_PROTOCOL.md` | `a7e45b96128510347580e1d758ceb2f82b05b85735d9e6d70b7a8b0141ebccb8` |
| `reports/published/PHASE2_R2_FIXES.md` | `93c47e3a68c468fd26adf225bc09ce1c171d57d8d4a01a6d422d86e497270786` |
| `reports/published/PHASE2_R2B_FIXES.md` | `0b0d2b8c8633bd781cc244f53a49c237f19bbe2d5f3612f49655082afd51c4c0` |
| `reports/published/PHASE3_RESULTS.md` | `b688b20d63cd1290ca5f19e3336ab7454bd025635fea1abf71bad1229d846e04` |
| `reports/published/PHASE3_RESULTS_ERRATA.md` | `300ee0c418aa977de6a2a5eadbeab906fc416d4f706748010811cf30e1d7ba98` |
| `reports/published/PHASE3_REVIEW_RESPONSE.md` | `91ce51285e310e056ede3690c499e644f9c358fc01a6e4051975681194ecd304` |
| `reports/published/PHASE4_RESULTS.md` | `12167095ca42397f357f153745ecc6c4efdd7e5736b474fdbba8a31d6335d280` |
| `reports/published/PHASE4_RESULTS_ERRATA.md` | `0f0ce0f73ee90f96d15ea3fdb291e83797b94b8695e9f12b2d4b6d74dc16cd20` |
| `reports/published/PHASE4_REVIEW_RESPONSE.md` | `9e2782b8b303da61ca5547dec753bb0fd77a09ad6bb66fe8ef80c5bec507aa54` |
| `reports/published/PHASE5_RESULTS.md` | `eb8c21f8812a2c3c1a1d664913d18bae27c9160e0e31456f1850e382f05733a2` |
| `reports/published/PHASE5_RESULTS_ERRATA.md` | `5f6ba933c858be4120a99fccd4ce72cf0b7377353722199a0c4e6087ae634112` |
| `reports/published/PHASE5_REVIEW_RESPONSE.md` | `b5aeec943428ccfecf0ef04760a8c4d9d53a7b1534bd8375c6a4494fbc5d2d06` |
| `reports/published/PHASE6_THEORY.md` | `56964ba0becc4960efd637844f60ee30d564f73aec931b0053acb0642629e618` |
| `reports/published/PHASE6_SUMMARY.md` | `47df5c4033a583e6dcf2298111e4af44fa84ecaf6da0c05dd8b2c31831ac624c` |
| `reports/published/PHASE6_R6B_CORRECTIONS.md` | `a3f7f14cd20eee66df64fb38fbb0a2825cfb5089277cd50817c1960e239e4605` |
| `reports/published/PHASE6_R6C_CORRECTION.md` | `4ff1203b309efc128caaa7b386b663115c940412e3297ec993676594279d9d9b` |
| `reports/published/PHASE6_CLOSURE_RECORD.md` | `16c222ccb07448d237dbaa2058086ff031b176027edadb01512005ddf02edc51` |
| `reports/published/PHASE6_EVIDENCE_INDEX.md` | `f07b0b9eb39e4f06e52f18ca6f1940949fdbdc6678800f6cad535fb5c1b2a616` |
| `reports/published/THEOREM_VERDICT_MATRIX.csv` | `2a4ec6d563f23239cbef17b0c9042275d3595ba48872a1c7f6bbef43fb09f43b` |
| `reports/published/ASSUMPTION_REGISTER.md` | `4a8a6640b28797cd3f567be5c7be272fa2e92b948332949d653e361f91f18e2a` |
| `reports/published/assumptions.yaml` | `1c9da5093152758f3403afcacca261744594ac252b85a3577ec2bc129f20b750` |
| `reports/published/PAPER_TO_CODE_MATRIX.md` | `60bacb86cad2387088d0ad7c3eb33b76ad6e98ebae035909850d7f728b598835` |
| `reports/published/GRAPH_DEGENERACY_NOTE.md` | `49a0dcf518da859faf3c6b14d16f4f16c4009a7e212dd4ec42e847f30680ccc6` |
| `reports/published/PUBLISHED_PAPER_MANIFEST.json` | `2782073ebcb0f3b3fb4b2e9b519ce1ef419251985b4e0798a09f9d21675ff5df` |
| `reports/published/DATA_PROVENANCE.json` | `bcdd59cb20957aa4dddb627e455dd4cd14fbdc08623bd6eb720b66afa7847738` |
| `reports/published/RAW_ARCHIVE_STATUS.md` | `96c45581c39d0847ed4fd5c57c3407dadee02aad3e4702a9a133267f9064863c` |
| `reports/published/FREEZE_LOG.md` | `21e0760f76cea1d5d4822874482a7a3367b74479e224d034674d3c86e6e8303a` |
| `reports/published/PRE_REGISTERED_EXPERIMENTS.yaml` | `2b7ebe057001cc95046c63f4452bbe8229ca63378f8d12378bbc09f385aa04bc` |
| `reports/published/EXPERIMENT_REGISTRY.json` | `0dfd6adb50289575f564ce35b2a8b46ecac998144e6261735ef9a1b36da21d0c` |
| `reports/published/ANALYSIS_BASELINE.json` | `9bd9ece1a6baa607ccbc603fb04df56e9b9e207138e385f576e5f316587010e4` |

**Errata.** `PHASE3_RESULTS.md`, `PHASE4_RESULTS.md` and `PHASE5_RESULTS.md` are kept byte-identical to their reviewed versions. Read each with its errata, whose corrections are accepted.

## 7. Independent reviews

| File | SHA-256 |
|---|---|
| `PHASE0_INDEPENDENT_REVIEW.md` | `7fc689aa4157a802faddb53f98c1804e2ff4bfcad3ab878528ad31eb476f5717` |
| `PHASE1_INDEPENDENT_REVIEW.md` | `b65f5428ea7f44eedb5ced299e0fa4061f29d63f0000c50ca54c366285def4c2` |
| `PHASE2_INDEPENDENT_REVIEW.md` | `8d4d5d32780bc873d25b8e1717fb18fb9c18e16cdab02455b147cb904e77bb1a` |
| `PHASE2_R2_INDEPENDENT_REVIEW.md` | `eced9b53f28e6d963fbc7494ef9be5aa1a91207858f394ebf5b5f65d3c6920f6` |
| `PHASE2_FINAL_INDEPENDENT_APPROVAL.md` | `2810fb10b595d303cd9e0fc2251c7254cfff2ed278c2294e98c391b9c72a73bd` |
| `PHASE3_INDEPENDENT_REVIEW.md` | `c78f0b61d641aad446f02b46e16d397e8abed4a00b8b8ed8a87f2920fd18ec6d` |
| `PHASE3_MECHANISM_INDEPENDENT_ADDENDUM.md` | `36b4fe1446e7497ab8d5fde259c6837f8a8216e52ebdaa9133a9b3029162df75` |
| `reports/published/PHASE4_INDEPENDENT_REVIEW.md` | `20fe0704c29fc3c7ac1e82fff011e05736f5978ea41c8a473a675a6e9c3a8919` |
| `reports/published/PHASE5_INDEPENDENT_REVIEW.md` | `74a624bd99a60da7d5f45a8cde2bfd56798a870214fd4549e8e4dc1d90fbf56f` |
| `PHASE6_INDEPENDENT_REVIEW.md` | `f8dc14e5494433ed7a94cf75b1b5358aee964ce859380b6c66fd7f409ea85336` |
| `PHASE6_R6B_FINAL_INDEPENDENT_REVIEW.md` | `baa73f79680290be45a2cedab9ba64ec2f5e988592e4ff40c7009bcb8a207778` |
| `PHASE6_FINAL_INDEPENDENT_APPROVAL.md` | `dbba8befc0e4fb8d40af25f88a355b3aad28f3ee0a824c16f4978a2b536788eb` |

**No independent review of Phase 8 exists yet.**

## 8. Earlier figures and evidence folders

| File | SHA-256 |
|---|---|
| `reports/published/phase3_evidence/figures/fig_E1_trust_seed0.png` | `b7f2f8a879cfdf9179381ba32aacc78eaa5829bd32dd1cd551b04b7edb238ea7` |
| `reports/published/phase3_evidence/figures/fig_E2_consensus_capture.png` | `d3b19950459907f4dd2ed74132349deb51a81b28054483b1d1b80271a34087d4` |
| `reports/published/phase3_evidence/figures/fig_E2_fpr_primary.png` | `394c54f6a6023e00db39cd4268228d70d33c6d19d5f6003288dfd83f9e5d372f` |
| `reports/published/phase4_evidence/figures/fig_E3_trust_recovery.png` | `1acb674ff764277e7c855750fe46b5f32a452f63b0965019e2627364dab5cea4` |
| `reports/published/phase4_evidence/figures/fig_E4_detection_vs_beta.png` | `d42ab4c0a24009bd9b28838418016ed99e26fdedbfa3619f9b74393c0520d141` |
| `reports/published/phase4_evidence/figures/fig_E4_fpr_heatmaps.png` | `7143ea44f7b5792032915a120fc2be82936ef0ee5c98d02598da55fcb0f644e8` |
| `reports/published/phase5_evidence/figures/fig_E5_scaling_ttd_fpr.png` | `ae2efce9c5b2c1bdeb1cb7de493a15fc480eb2680d93c26f3e04aec73a1e3263` |
| `reports/published/phase5_evidence/figures/fig_E6_coordinated_ttd.png` | `cd1ed1ca06b191b94b3d2a6f5927f16cfa1ca89ee3b20a608d782f3bfab3e18c` |
| `reports/published/phase5_evidence/figures/fig_timing_vs_N.png` | `1e10d10d500c475ab49a033547c3ffbcf4eaae5c7c9f481b2e9b4571c434ce6a` |

**Evidence folders.** Each has its own README and hashes: `phase3_evidence/`, `phase4_evidence/`, `phase5_evidence/` and `phase6_evidence/` (including `r6b/`, `r6c/` and `final/`). The generators are in `reports/published/scripts/`.

## 9. Known evidence gaps

- **Unverified backups.** Phases 4 and 5 have no verified off-device backup, and Phase 3's iCloud copy isn't verified from another device.
- **No Phase 7 evidence.** Phase 7 is out of scope.
- **Project-generated audits.** The capture audits are project-generated; Phase 8 reconciled only their run counts.
- **Limited traces.** Per-round traces exist for 2 seeds per E1, E2, E5 and E6 cell.
- **No fresh-dependency rerun.** The machine was offline.
- **Reviewer scripts absent.** The independent reviewers' own scripts aren't in the repository.
