#!/bin/zsh
R=/Users/kashvi/Desktop/dtd
S=/private/tmp/claude-501/-Users-kashvi-Desktop-dtd/87fdcfb7-eed8-48a3-816d-5d8f01a04080/scratchpad/p8close
L=$S/logs
rm -rf $L $S/iso
mkdir -p $L
cd $R
HEAD_SHA=$(git rev-parse HEAD)
hdr() { print -r -- "HEAD $HEAD_SHA"; print -r -- "branch $(git rev-parse --abbrev-ref HEAD)"; print -r -- "date $(date -u +%Y-%m-%dT%H:%M:%SZ)"; print -r -- "command $1"; print -r -- "----"; }

{ hdr "git status --short"; git status --short; print -r -- "---- end of status (empty above means clean)"; print -r -- "porcelain line count $(git status --porcelain | wc -l | tr -d ' ')"; } > $L/01_clean_tree.txt 2>&1

{ hdr ".venv/bin/python -m pytest -q"; .venv/bin/python -m pytest -q -p no:cacheprovider; print -r -- "pytest exit $?"; } > $L/02_pytest_post_commit.txt 2>&1

{ hdr ".venv/bin/python -m final_published.release_gate --stage phase8"; .venv/bin/python -m final_published.release_gate --stage phase8; print -r -- "gate exit $?"; } > $L/03_final_gate_post_commit.txt 2>&1

{ hdr ".venv/bin/python -m experiments.published.release_check --stage phase8"; .venv/bin/python -m experiments.published.release_check --stage phase8; print -r -- "release_check exit $?"; } > $L/04_simulation_check_refuses_phase8.txt 2>&1

{ hdr "approval state"; cat reports/published/APPROVALS.json; print -r -- "----"; .venv/bin/python -I -c "
import json
d = json.load(open('reports/published/APPROVALS.json'))
print('approved_stages', d['approved_stages'])
print('only phase8', d['approved_stages'] == ['phase8'])
print('phase7 absent', 'phase7' not in d['approved_stages'])
"; } > $L/05_approval_state.txt 2>&1

{ hdr "frozen paths and hashes"; print -r -- "diff of frozen paths from gate commit 57215dd to HEAD (empty = none):"; git diff --stat 57215dd38350d6ad420d12c875327c2ffe0887c2 HEAD -- dtd experiments reports/published/EXPERIMENT_REGISTRY.json reports/published/PRE_REGISTERED_EXPERIMENTS.yaml reports/published/APPROVALS.json reports/published/FINAL_STAGE_GATE.json reports/published/THEOREM_VERDICT_MATRIX.csv; print -r -- "---- end"; print -r -- "files changed from 57215dd to HEAD that already existed at 57215dd (modified or deleted):"; git diff --name-status --diff-filter=MDR 57215dd38350d6ad420d12c875327c2ffe0887c2 HEAD; print -r -- "---- end"; .venv/bin/python -I $S/official_and_archive_check.py $R; print -r -- "official/archive check exit $?"; } > $L/06_frozen_official_archive_hashes.txt 2>&1

{ hdr "row counts and theorem carry-forward"; .venv/bin/python -I -c "
import csv
comparison = list(csv.DictReader(open('reports/published/FINAL_COMPARISON_TABLES.csv', newline='')))
matrix = list(csv.DictReader(open('reports/published/FINAL_CLAIM_VERDICT_MATRIX.csv', newline='')))
theorems = list(csv.DictReader(open('reports/published/THEOREM_VERDICT_MATRIX.csv', newline='')))
print('comparison rows', len(comparison), 'expected 110', len(comparison) == 110)
math_rows = {}
for row in matrix:
    if row['claim_id'].startswith('MATH-'):
        math_rows[row['claim_id'][5:]] = row['final_verdict']
print('claim matrix rows', len(matrix), 'math rows', len(math_rows), 'phase6 rows', len(theorems))
same = 0
for row in theorems:
    expected = row['final_status']
    if expected == 'COUNTEREXAMPLE FOUND':
        expected = 'THEOREM COUNTEREXAMPLE'
    if math_rows.get(row['claim_id']) == expected:
        same = same + 1
    else:
        print('MISMATCH', row['claim_id'], row['final_status'], math_rows.get(row['claim_id']))
print('phase6 theorem rows carried unchanged', same, 'of', len(theorems), same == 34 and len(theorems) == 34)
"; } > $L/07_row_counts_and_theorem_rows.txt 2>&1

{ hdr "isolated regeneration from git archive of HEAD"; mkdir -p $S/iso; git archive HEAD | tar -x -C $S/iso; for run in journal_R2 journal_R2_phase4 journal_R2_phase5; do ln -s $R/results/published/$run $S/iso/results/published/$run; done; ln -s $R/.venv $S/iso/.venv; ls -l $S/iso/results/published | grep journal; print -r -- "isolated tree $S/iso (raw-record folders are read-only symlinks to the originals)"; print -r -- "---- committed outputs are moved aside inside the isolated copy before regeneration"; mkdir -p $S/committed; cp $S/iso/reports/published/FINAL_COMPARISON_TABLES.csv $S/iso/reports/published/FINAL_CLAIM_VERDICT_MATRIX.csv $S/committed/; cp -R $S/iso/reports/published/phase8_evidence/derived $S/committed/derived; cp -R $S/iso/reports/published/phase8_evidence/figures $S/committed/figures; rm -f $S/iso/reports/published/FINAL_COMPARISON_TABLES.csv $S/iso/reports/published/FINAL_CLAIM_VERDICT_MATRIX.csv $S/iso/reports/published/phase8_evidence/derived/recomputed_cells.csv $S/iso/reports/published/phase8_evidence/derived/independent_aggregation.txt $S/iso/reports/published/phase8_evidence/derived/official_file_hashes.csv $S/iso/reports/published/phase8_evidence/figures/*.png; cd $S/iso; print -r -- "---- aggregate"; ./.venv/bin/python -m final_published.run_phase8 --part aggregate; print -r -- "aggregate exit $?"; print -r -- "---- compare"; ./.venv/bin/python -m final_published.run_phase8 --part compare; print -r -- "compare exit $?"; print -r -- "---- figures"; ./.venv/bin/python -m final_published.run_phase8 --part figures; print -r -- "figures exit $?"; cd $R; print -r -- "---- byte comparison of regenerated outputs against the committed outputs"; for f in FINAL_COMPARISON_TABLES.csv FINAL_CLAIM_VERDICT_MATRIX.csv; do if cmp -s $S/committed/$f $S/iso/reports/published/$f; then print -r -- "IDENTICAL $f $(shasum -a 256 $S/iso/reports/published/$f | cut -c1-64)"; else print -r -- "DIFFERENT $f"; fi; done; for f in recomputed_cells.csv independent_aggregation.txt official_file_hashes.csv; do if cmp -s $S/committed/derived/$f $S/iso/reports/published/phase8_evidence/derived/$f; then print -r -- "IDENTICAL derived/$f $(shasum -a 256 $S/iso/reports/published/phase8_evidence/derived/$f | cut -c1-64)"; else print -r -- "DIFFERENT derived/$f"; fi; done; for f in $S/committed/figures/*.png; do b=$(basename $f); if cmp -s $f $S/iso/reports/published/phase8_evidence/figures/$b; then print -r -- "IDENTICAL figures/$b $(shasum -a 256 $f | cut -c1-64)"; else print -r -- "DIFFERENT figures/$b"; fi; done; print -r -- "---- counts from the regenerated aggregation log"; grep -E "total cells|cross-experiment|checks passed|hash-checked" $S/iso/reports/published/phase8_evidence/derived/independent_aggregation.txt; print -r -- "---- working tree after isolated run"; git status --short; print -r -- "---- end of status"; } > $L/08_isolated_regeneration_and_byte_compare.txt 2>&1

{ hdr "phase 7 scope"; print -r -- "marker present at HEAD:"; git show HEAD:reports/published/PHASE7_SCOPE_EXCLUSION.md | grep -c "\*\*Phase 7 is OUT OF SCOPE\*\*"; print -r -- "tracked Solidity or contract files (*.sol, hardhat, foundry, truffle):"; git ls-files | grep -i -E "\.sol$|hardhat|foundry\.toml|truffle" ; print -r -- "---- end"; print -r -- "untracked Solidity files anywhere in the working tree outside .venv:"; find . -path ./.venv -prune -o -name "*.sol" -print; print -r -- "---- end"; print -r -- "phase7 in APPROVALS.json:"; grep -c phase7 reports/published/APPROVALS.json; } > $L/09_phase7_scope.txt 2>&1

{ hdr "final status"; git status --short; print -r -- "---- end of status"; git log --oneline -3; } > $L/10_status_after_verification.txt 2>&1
print done
