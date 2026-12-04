#!/bin/zsh
set -u
R=/Users/kashvi/Desktop/dtd
B=/Users/kashvi/Desktop/dtd_preservation_20261204
S=/private/tmp/claude-501/-Users-kashvi-Desktop-dtd/87fdcfb7-eed8-48a3-816d-5d8f01a04080/scratchpad/sol
APPROVED=b073cc1e9e2e17d7539baf91de336a780e499cb5
PACKAGE=6379196b085af170ec39b5b45fa629586df232b0
LOG=$S/phase_a_log.txt
fail() { print -r -- "STOP: $1"; exit 1; }
{
print -r -- "Phase A preservation log"
print -r -- "date $(date -u +%Y-%m-%dT%H:%M:%SZ)"
print -r -- "---- 1. branch, commits, clean tree"
cd $R
[ "$(git rev-parse --abbrev-ref HEAD)" = "published-reproduction" ] || fail "branch is not published-reproduction"
print -r -- "branch published-reproduction"
[ "$(git rev-parse published-reproduction)" = "$APPROVED" ] || fail "published-reproduction does not point to $APPROVED"
print -r -- "published-reproduction -> $(git rev-parse published-reproduction)"
git merge-base --is-ancestor $PACKAGE $APPROVED || fail "package commit not an ancestor"
print -r -- "package commit $PACKAGE is an ancestor of $APPROVED"
[ -z "$(git status --porcelain)" ] || fail "working tree is not clean"
print -r -- "working tree clean (porcelain lines 0)"
print -r -- "approved tree $(git rev-parse $APPROVED^{tree})"
git fsck --no-dangling 2>&1 | tail -3
print -r -- "git fsck exit $?"
[ ! -e $B ] || fail "$B already exists; refusing to overwrite"
mkdir -p $B/git $B/untracked $B/snapshots
print -r -- "---- 2. tracked-file manifest at the approved commit"
/usr/bin/python3 -I $S/tracked_manifest.py $R $APPROVED $B/git/TRACKED_FILES_SHA256_at_b073cc1.csv
print -r -- "---- 3. git bundle of all refs"
git bundle create $B/git/dtd_all_refs.bundle --all 2>&1 | tail -1
git bundle verify $B/git/dtd_all_refs.bundle 2>&1 | grep -v "^[0-9a-f]\{40\} " | tail -2
git bundle list-heads $B/git/dtd_all_refs.bundle
git bundle list-heads $B/git/dtd_all_refs.bundle | grep -q "^$APPROVED refs/heads/published-reproduction$" || fail "bundle lacks the approved head"
print -r -- "---- 4. untracked research artifacts"
cp -p $R/dynamic_trust_final_paper.pdf $R/Dynamic_Trust_Decay_Adaptive_Profiling_Mechanism_f.pdf $B/untracked/
tar -C $R -cf $B/untracked/data_raw.tar data/raw
cp -Rp /Users/kashvi/Desktop/dtd_snapshots/. $B/snapshots/
print -r -- "copied: two PDFs, data/raw as tar, all of /Users/kashvi/Desktop/dtd_snapshots"
print -r -- "results/published/journal_R2*, journal_R2_phase4, journal_R2_phase5 are covered by the three snapshot tars; working folders are compared to them below"
/usr/bin/python3 -I $S/folders_vs_tars.py $R || fail "working results folders differ from the raw archives"
print -r -- "---- 5. expected hashes"
shasum -a 256 $B/untracked/dynamic_trust_final_paper.pdf | grep -q "^7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de " || fail "PDF copy hash"
print -r -- "PDF copy equals pinned 7d9b05be...7de"
for pair in "phase3_journal_R2_20261105/journal_R2.tar 812064c9f5f93e552a31e4beff158d3fd74460938fbf30577e78a56d4b04fb07" "phase4_journal_R2_phase4_20261105/journal_R2_phase4.tar 2bb8ba18c18355058a8aa64df486dcaddd969a725a5459643c2233ffc19ed508" "phase5_journal_R2_phase5_20261105/journal_R2_phase5.tar 0c7e458325c225958c4f6d5fc4237172747947e92d4a4b1418a738546d54fdbe"; do
  p=${pair% *}; h=${pair#* }
  [ "$(shasum -a 256 $B/snapshots/$p | cut -c1-64)" = "$h" ] || fail "archive copy $p"
  [ "$(shasum -a 256 /Users/kashvi/Desktop/dtd_snapshots/$p | cut -c1-64)" = "$h" ] || fail "original archive $p"
  print -r -- "archive original and copy equal recorded hash: $p $h"
done
for d in $B/snapshots/phase*_*/; do (cd $d && shasum -a 256 -c SHA256SUMS 2>&1 | sed "s#^#$(basename $d): #"); done
print -r -- "---- 6. backup checksum list"
(cd $B && find . -type f ! -name BACKUP_SHA256SUMS.txt | sort | while read f; do shasum -a 256 "$f"; done > BACKUP_SHA256SUMS.txt)
(cd $B && shasum -a 256 -c BACKUP_SHA256SUMS.txt | grep -v ": OK$"; print -r -- "files failing verification above (none listed = all OK); files listed $(wc -l < BACKUP_SHA256SUMS.txt | tr -d ' ')")
print -r -- "---- 7. recovery demonstration"
rm -rf $S/recover
git clone -q --no-checkout $B/git/dtd_all_refs.bundle $S/recover
cd $S/recover
git checkout -q $APPROVED
print -r -- "recovered HEAD $(git rev-parse HEAD)"
print -r -- "recovered tree $(git rev-parse HEAD^{tree})"
[ "$(git rev-parse HEAD^{tree})" = "$(git -C $R rev-parse $APPROVED^{tree})" ] || fail "recovered tree differs"
git fsck --no-dangling 2>&1 | tail -2
/usr/bin/python3 -I $S/tracked_manifest.py $S/recover $APPROVED $S/recover_manifest.csv
cmp -s $S/recover_manifest.csv $B/git/TRACKED_FILES_SHA256_at_b073cc1.csv && print -r -- "recovered checkout: every tracked file hash equals the original manifest" || fail "recovered manifest differs"
/usr/bin/python3 -I $S/check_worktree_bytes.py $S/recover $B/git/TRACKED_FILES_SHA256_at_b073cc1.csv || fail "recovered working files differ"
cd $R
print -r -- "---- 8. write-protect the backup"
chmod -R a-w $B
chflags -R uchg $B
ls -ldO $B
print -r -- "backup location $B (same disk as the repository; not an off-device copy)"
print -r -- "PHASE A PASSED"
} 2>&1 | tee $LOG
