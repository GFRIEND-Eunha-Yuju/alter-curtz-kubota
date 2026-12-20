#!/usr/bin/env bash
# Invoke in an isolated replay directory, after upstream.py and downstream.sh.
set -euo pipefail
umask 077
source setup434.sh
exec 9>final.lock; flock -n 9
sha256sum -c <<'LOCK'
33692cc47b4ef3cfa446d549def04449e7f19a811dc7bc4d018db99ed4451ed5  closure.tsv
d651067683ec30e6eb64969552d5fcfeb9cf9edcf575f4dfc5cdd489c58d0330  imports.tsv
70c9c322caa96d5a19a4318578be03f3bea033196053c3263092d52be7137d4d  consumer/Native/Adapter.lean
8ab22f2ea4ab7021a06156623f08c542d63e633114db4c9225dfb3239c761115  consumer/Native/Proof.lean
7a93f1ccc36271221a4f695a059b124a2f72791de4539a14d3dc399b5e51d7bf  consumer/FinalAudit.lean
LOCK
test -s proof/OAI/NumberTheory/BSD/WeakBSD.olean
test -s logs/OAI.NumberTheory.BSD.WeakBSD.pass
test -s consumer/out/Native/Adapter.olean
test "$(find logs -name '*.pass' |wc -l)" -eq 14694
cd consumer
lean --version
date -u +%FT%TZ
python3 audit.py out/audit.log
lean -DwarningAsError=true -R . -o out/Native/Proof.olean Native/Proof.lean
sha256sum out/Native/{Adapter,Proof}.olean
lean -DwarningAsError=true FinalAudit.lean 2>&1 | tee out/final-audit.log
python3 ../check_final.py out/final-audit.log | tee out/final-report.json
date -u +%FT%TZ
echo 'PASS: Lean checked the expanded target and all five axiom lists.'
