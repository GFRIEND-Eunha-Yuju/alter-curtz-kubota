#!/usr/bin/env bash
# Run from a provisioned Native434 root, after the main verification.
set -euo pipefail
source setup434.sh
umask 077
mkdir -p isolated/Independent
sha256sum Independent/{Statement,Check}.lean
mathpath=${LEAN_PATH#*:}; mathpath=${mathpath#*:}
LEAN_PATH="$mathpath" lean -DwarningAsError=true -R . -o isolated/Independent/Statement.olean Independent/Statement.lean
test -s consumer/out/Native/Proof.olean
export LEAN_PATH="$PWD/isolated:$LEAN_PATH"
lean -DwarningAsError=true -R . -o isolated/Independent/Check.olean Independent/Check.lean | tee isolated/result.log
for name in checked doubled; do
  grep -Fxq "'TriangleSpec.$name' depends on axioms: [propext, Classical.choice, Quot.sound]" isolated/result.log
done
sha256sum isolated/Independent/*.olean
echo 'PASS: independently elaborated statement and doubled-area formulation.'
