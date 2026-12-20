#!/bin/bash
# Run from the isolated Linux build root.
set -euo pipefail
export ROOT="$PWD" LEAN_SYSROOT="$PWD/tc" PATH="$PWD/tc/bin:$PATH" TMPDIR="$PWD/tmp" HOME="$PWD/home" LEAN_NUM_THREADS=${LEAN_NUM_THREADS:-2}
mkdir -p "$ROOT"/{tmp,home,proof,logs}
export LEAN_PATH="$ROOT/consumer/out:$ROOT/proof:$ROOT/math/.lake/build/lib/lean"
for p in "$ROOT"/math/.lake/packages/*/.lake/build/lib/lean; do if test -d "$p"; then export LEAN_PATH=$LEAN_PATH:$p; fi; done
[[ $(lean --version) == *'5045d0056413266e57c625dcd7c365b10e377c52'* ]]
test -s "$ROOT/math/.lake/build/lib/lean/Mathlib.olean"
