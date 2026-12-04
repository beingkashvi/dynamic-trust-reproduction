# Journal reproduction — reports

This folder holds the reproduction of the **published journal paper** only:

Ababneh, Almi'ani, Abasi, Kumar, *Dynamic trust decay: adaptive profiling mechanism for blockchain oracles*, **Cluster Computing (2026) 29:725**, DOI 10.1007/s10586-026-06529-4. Reference PDF `dynamic_trust_final_paper.pdf`, SHA-256 `7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de`.

## Legacy status of everything else

All other reports in this repository (the root-level `PHASE*`, `narrative.md`, `BASELINE_SUMMARY.md`, `PAPER_*`, `THEORY_VALIDATION.md`, `REPRODUCIBILITY.md`, `README.md`, …) and all results outside `results/published/` are **LEGACY: not a published-paper reproduction**. They were built against an earlier version of the paper. They are indexed, unmodified and hash-frozen in [`../legacy/README.md`](../legacy/README.md). What changed between them and the journal is in [`LEGACY_TO_JOURNAL_DIFF.md`](LEGACY_TO_JOURNAL_DIFF.md).

## Files here

| File | Phase | Content |
|---|---|---|
| `PUBLISHED_PAPER_MANIFEST.json` | 0 | PDF hash, metadata, verification, repository state |
| `PHASE0_AUDIT.md` | 0 | Phase 0 audit (independently reviewed: conditional approval) |
| `PAPER_TO_CODE_MATRIX.md` | 0, updated | Every published element mapped to code and tests |
| `ASSUMPTION_REGISTER.md`, `assumptions.yaml` | 0, frozen v1 | Ambiguities, frozen choices, review R0 decisions |
| `PRE_REGISTERED_EXPERIMENTS.yaml` | design grid v1 | Experiment factors, labels and required output columns (protocol completed in Phase 2) |
| `FREEZE_LOG.md` | – | Hashes and timestamps of every frozen document |
| `DECISIONS.md` | – | Append-only decision log (J0-x, J1-x, …) |
| `LEGACY_TO_JOURNAL_DIFF.md` | 0 | Legacy repository vs journal |
| `PHASE1_ENGINE.md` | 1 | Journal engine, reference checks, golden traces, legacy reuse table |
| `JOURNAL_CONFIG_MANIFEST.json` | 1 | Configuration as implemented in `dtd/journal_config.py`, calibration values per N, config hashes |
| `PHASE2_PROTOCOL.md` | 2 | Generation schedules, seeds, metric contracts, statistics, storage, execution plan and budget |
| `PRE_REGISTERED_EXPERIMENTS.yaml` | registry v2 (F2) | Frozen experiment registry; v1 archived in `archive/` |
| `EXPERIMENT_REGISTRY.json` | 2 | Every one of the 1,171 cells, expanded from `experiments/published/registry.py` |
| `GRAPH_DEGENERACY_NOTE.md` | 2 | Why a constant θ makes the cumulative static graph complete; low-ID stress protocol |
| `REPORT_GENERATOR_CHECKS.md`, `DATA_PROVENANCE.json` | 2 | Input-generation checks and provenance |
| `APPROVALS.json` | 2 | Run interlock: stages approved for full runs (none yet) |
| `PHASE2_R2_FIXES.md` | 2, F2b | Response to independent review R2, finding by finding |
| `PHASE2_R2B_FIXES.md` | 2, F2c | Response to independent review R2b: the three release-integrity corrections |
| `ANALYSIS_BASELINE.json` | F2c | Frozen identity of simulation code, analysis code and registry for official summaries; F2b version in `archive/` |
| `archive/` | – | F1, F2 and F2b versions of revised documents, unchanged |
| `logs/`, `scripts/` | – | Raw logs and the scripts that produced them |

## Labels used throughout

- **PUBLISHED**: stated in the journal PDF.
- **ASSUMPTION** (A-xx): needed but not determined by the paper.
- **DERIVED**: follows mathematically from published equations.
- **EXTENSION**: not claimed by the paper.

Findings are marked as follows:

- **Legacy:** from legacy runs under legacy settings. Never journal evidence.
- **Journal:** from journal-setting runs.
- **DERIVED:** pre-run hand calculations.
