#!/bin/zsh
# Phase G: proof that the approved Python reproduction is unchanged.
# Read-only with respect to the original repository. Usage: phase_g_integrity.sh <label>
set -u
LABEL=${1:-check}
R=/Users/kashvi/Desktop/dtd
W=/Users/kashvi/Desktop/dtd-solidity-extension
B=/Users/kashvi/Desktop/dtd_preservation_20261204
E=$W/solidity_extension/evidence
G=$E/phase_g
APPROVED=b073cc1e9e2e17d7539baf91de336a780e499cb5
PACKAGE=6379196b085af170ec39b5b45fa629586df232b0
APPROVED_TREE=029fc39aea7a8c7fe70615eca734c6aab9f2f6a3
MANIFEST=$B/git/TRACKED_FILES_SHA256_at_b073cc1.csv
TMP=$(mktemp -d)
LOG=$G/phase_g_log_$LABEL.txt
FAILS=0
fail() { print -r -- "FAIL: $1"; FAILS=$((FAILS + 1)); }
{
print -r -- "Phase G integrity log ($LABEL)"
print -r -- "date $(date -u +%Y-%m-%dT%H:%M:%SZ)"

print -r -- "---- 1. approved branch and commits"
[ "$(git -C $R rev-parse published-reproduction)" = "$APPROVED" ] && print -r -- "published-reproduction -> $APPROVED" || fail "published-reproduction moved"
[ "$(git -C $R rev-parse --abbrev-ref HEAD)" = "published-reproduction" ] && print -r -- "main checkout is on published-reproduction" || fail "main checkout branch"
git -C $R cat-file -e $PACKAGE^{commit} && git -C $R merge-base --is-ancestor $PACKAGE $APPROVED && print -r -- "package commit $PACKAGE present and an ancestor of the approved commit" || fail "package commit"
[ "$(git -C $R rev-parse $APPROVED^{tree})" = "$APPROVED_TREE" ] && print -r -- "approved tree $APPROVED_TREE (as recorded in Phase A)" || fail "approved tree changed"
print -r -- "published-reproduction reflog:"
git -C $R reflog show --date=iso published-reproduction | head -3
print -r -- "branches containing solidity-extension commits (must not include published-reproduction or main):"
git -C $R branch --contains solidity-extension
git -C $R merge-base --is-ancestor solidity-extension published-reproduction && [ "$(git -C $R rev-parse solidity-extension)" != "$APPROVED" ] && fail "solidity-extension was merged into published-reproduction"
git -C $R merge-base --is-ancestor $APPROVED solidity-extension && print -r -- "solidity-extension descends from the approved commit (no rewrite)" || fail "solidity-extension does not descend from the approved commit"

print -r -- "---- 2. main checkout: clean and byte-identical"
[ -z "$(git -C $R status --porcelain)" ] && print -r -- "git status --porcelain: 0 lines" || fail "main checkout not clean"
/usr/bin/python3 -I $E/phase_a/tracked_manifest.py $R $APPROVED $TMP/manifest_now.csv
cmp -s $TMP/manifest_now.csv $MANIFEST && print -r -- "tracked-file manifest at $APPROVED equals the Phase A manifest (1706 files)" || fail "manifest differs"
/usr/bin/python3 -I $E/phase_a/check_worktree_bytes.py $R $MANIFEST || fail "main working files differ"
NEWER=$(find $R -newer $E/phase_a/phase_a_log.txt -not -path "$R/.git/*" -not -path "$R/.git" -not -name .DS_Store | wc -l | tr -d ' ')
print -r -- "files in the main checkout (outside .git, ignoring .DS_Store) modified after Phase A: $NEWER"
[ "$NEWER" = "0" ] || { find $R -newer $E/phase_a/phase_a_log.txt -not -path "$R/.git/*" -not -name .DS_Store; fail "files modified after Phase A"; }

print -r -- "---- 3. extension worktree touches only solidity_extension/"
OUTSIDE=$(git -C $W diff --name-only $APPROVED HEAD -- . ':(exclude)solidity_extension' | wc -l | tr -d ' ')
print -r -- "committed paths outside solidity_extension/ changed since $APPROVED: $OUTSIDE"
[ "$OUTSIDE" = "0" ] || fail "committed changes outside solidity_extension"
DIRTY=$(git -C $W status --porcelain --ignored -- . ':(exclude)solidity_extension' | wc -l | tr -d ' ')
print -r -- "uncommitted, untracked or ignored paths outside solidity_extension/ in the worktree: $DIRTY"
[ "$DIRTY" = "0" ] || { git -C $W status --porcelain --ignored -- . ':(exclude)solidity_extension'; fail "worktree dirty outside solidity_extension"; }
/usr/bin/python3 -I $E/phase_a/check_worktree_bytes.py $W $MANIFEST || fail "worktree copies of original files differ"
print -r -- "extension commits on solidity-extension:"
git -C $W log --oneline $APPROVED..HEAD

print -r -- "---- 4. PDFs, raw data, raw archives, backup"
for f in dynamic_trust_final_paper.pdf Dynamic_Trust_Decay_Adaptive_Profiling_Mechanism_f.pdf; do
  cmp -s $R/$f $B/untracked/$f && print -r -- "$f equals the write-protected backup copy ($(shasum -a 256 $R/$f | cut -c1-64))" || fail "$f differs from backup"
done
[ "$(shasum -a 256 $R/dynamic_trust_final_paper.pdf | cut -c1-64)" = "7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de" ] && print -r -- "journal PDF equals pinned hash 7d9b05be...7de" || fail "journal PDF hash"
tar -C $R -cf $TMP/data_raw_now.tar data/raw
mkdir -p $TMP/a $TMP/b
tar -C $TMP/a -xf $TMP/data_raw_now.tar
tar -C $TMP/b -xf $B/untracked/data_raw.tar
diff -r $TMP/a $TMP/b > /dev/null && print -r -- "data/raw content equals the backup tar ($(find $TMP/a -type f | wc -l | tr -d ' ') files)" || fail "data/raw differs"
for pair in "phase3_journal_R2_20261105/journal_R2.tar 812064c9f5f93e552a31e4beff158d3fd74460938fbf30577e78a56d4b04fb07" "phase4_journal_R2_phase4_20261105/journal_R2_phase4.tar 2bb8ba18c18355058a8aa64df486dcaddd969a725a5459643c2233ffc19ed508" "phase5_journal_R2_phase5_20261105/journal_R2_phase5.tar 0c7e458325c225958c4f6d5fc4237172747947e92d4a4b1418a738546d54fdbe"; do
  p=${pair% *}; h=${pair#* }
  [ "$(shasum -a 256 /Users/kashvi/Desktop/dtd_snapshots/$p | cut -c1-64)" = "$h" ] && print -r -- "raw archive equals FINAL_STAGE_GATE hash: $p" || fail "archive $p"
done
/usr/bin/python3 -I $E/phase_a/folders_vs_tars.py $R || fail "results folders differ from raw archives"
(cd $B && shasum -a 256 -c BACKUP_SHA256SUMS.txt | grep -v ": OK$"; print -r -- "backup files verified $(wc -l < BACKUP_SHA256SUMS.txt | tr -d ' '); failures listed above (none = all OK)")
ls -ldO $B | grep -q uchg && print -r -- "backup still write-protected (uchg)" || fail "backup lost write protection"

print -r -- "---- 5. frozen source, registry, official tables, approvals, Phase 7 and Phase 8 records"
/usr/bin/python3 -I $G/key_files.py $R $MANIFEST dtd experiments tests reports/published/EXPERIMENT_REGISTRY.json reports/published/PRE_REGISTERED_EXPERIMENTS.yaml reports/published/JOURNAL_CONFIG_MANIFEST.json reports/published/DATA_PROVENANCE.json reports/published/DECISIONS.md reports/published/APPROVALS.json reports/published/FINAL_STAGE_GATE.json reports/published/THEORY_STAGE_GATE.json reports/published/FINAL_COMPARISON_TABLES.csv reports/published/FINAL_CLAIM_VERDICT_MATRIX.csv reports/published/THEOREM_VERDICT_MATRIX.csv reports/published/phase3_evidence/official reports/published/phase4_evidence/official reports/published/phase5_evidence/official reports/published/PHASE7_SCOPE_EXCLUSION.md 'reports/published/PHASE8_*' reports/published/phase8_evidence PHASE6_FINAL_INDEPENDENT_APPROVAL.md 'PHASE8_INDEPENDENT_REVIEW*' > $TMP/key.txt || fail "key file differs"
grep -v "^EQUAL" $TMP/key.txt
print -r -- "(per-file hashes in key_files_$LABEL.txt)"
cp $TMP/key.txt $G/key_files_$LABEL.txt
grep -qF '**Phase 7 is OUT OF SCOPE**' $R/reports/published/PHASE7_SCOPE_EXCLUSION.md && print -r -- "Phase 7 scope-exclusion marker present and record unchanged" || fail "Phase 7 marker"
[ "$(shasum -a 256 $R/PHASE6_FINAL_INDEPENDENT_APPROVAL.md | cut -c1-64)" = "dbba8befc0e4fb8d40af25f88a355b3aad28f3ee0a824c16f4978a2b536788eb" ] && print -r -- "Phase 6 approval equals FINAL_STAGE_GATE hash" || fail "Phase 6 approval hash"
[ "$(shasum -a 256 $R/reports/published/THEOREM_VERDICT_MATRIX.csv | cut -c1-64)" = "2a4ec6d563f23239cbef17b0c9042275d3595ba48872a1c7f6bbef43fb09f43b" ] && print -r -- "theorem verdict matrix equals FINAL_STAGE_GATE hash" || fail "matrix hash"
grep -qF "The published paper is not reproduced as a whole under the frozen simulation assumptions." $R/reports/published/PHASE8_FINAL_CLOSURE_RESPONSE.md && print -r -- "stated conclusion present unchanged in PHASE8_FINAL_CLOSURE_RESPONSE.md" || fail "conclusion text"
grep -rlI "solidity_extension\|DynamicTrustDecay.sol" $R/reports $R/dtd $R/experiments $R/tests > $TMP/mentions.txt
print -r -- "original reports/dtd/experiments/tests files mentioning the extension: $(wc -l < $TMP/mentions.txt | tr -d ' ') (must be 0: no Solidity result was folded into E1-E6 or Phase 8)"
[ -s $TMP/mentions.txt ] && { cat $TMP/mentions.txt; fail "extension referenced from original files"; }

print -r -- "---- result"
if [ $FAILS -eq 0 ]; then print -r -- "PHASE G PASSED ($LABEL)"; else print -r -- "PHASE G FAILED ($LABEL): $FAILS failure(s)"; fi
} 2>&1 | tee $LOG
rm -rf $TMP
