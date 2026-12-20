#!/bin/bash
set -eu; umask 077; source setup434.sh; date -u +%FT%TZ; lean --version
mkdir consumer; cd consumer; tar -xzf ../v3.tgz; cp -R ../Native ../FinalAudit.lean .
sha256sum ACK/*.lean Bridge/*.lean ACK.lean Audit.lean Native/*.lean FinalAudit.lean family.lock.json build.py prepare.py audit.py
python3 prepare.py --archive ../ten.tgz
sed "s/'lean','-R'/'lean','-DmaxHeartbeats=1600000','-R'/" build.py >build434.py
grep -q 'maxHeartbeats=1600000' build434.py
mkdir out; ACK_JOBS=8 python3 -u build434.py "$PWD/out"
lean -DwarningAsError=true Audit.lean >out/audit.log || { cat out/audit.log; exit 1; }; cat out/audit.log; python3 audit.py out/audit.log
mkdir -p out/Native
lean -DwarningAsError=true -R . -o out/Native/Adapter.olean Native/Adapter.lean
printf 'import Native.Adapter\n#check @ACK.adapt_order\n#print axioms ACK.adapt_order\n' | lean --stdin -DwarningAsError=true | tee out/adapt.log
grep -F "'ACK.adapt_order' depends on axioms: [propext, Classical.choice, Quot.sound]" out/adapt.log >/dev/null
date -u +%FT%TZ; echo 'PASS: 51 modules, 45 axiom checks and the separate conditional adapter. Not the final theorem.'
