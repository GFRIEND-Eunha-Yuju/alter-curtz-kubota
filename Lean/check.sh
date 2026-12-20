#!/usr/bin/env bash
# Run in this directory. Use Lake's environment, or pass a Lean root and a package cache.
set -euo pipefail
export LEAN_NUM_THREADS=${LEAN_NUM_THREADS:-4}
mkdir -p work
build=$(mktemp -d "$PWD/work/replay.XXXXXX")
test -d .lake/ack-family || { echo "Run python3 prepare.py first"; exit 2; }
export TMPDIR="$build"
if [[ $# == 2 ]]; then
  export LEAN_SYSROOT="$1" PATH="$1/bin:$PATH"
  packages=$2
  export LEAN_PATH="$build"
  for i in "$packages"/*/.lake/build/lib/lean; do export LEAN_PATH="$LEAN_PATH:$i"; done
elif [[ $# == 0 ]]; then
  packages="$PWD/.lake/packages"
  export LEAN_PATH="$build:$(lake env printenv LEAN_PATH)"
else
  echo 'Usage: bash check.sh [lean-sysroot package-cache]' >&2; exit 2
fi
hash(){ if command -v sha256sum >/dev/null; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
date -u +%FT%TZ
version=$(lean --version); echo "$version"
[[ "$version" == *'4.36.0,'* && "$version" == *'611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9'* ]]
hash "$(lean --print-prefix)/bin/lean" | cut -d' ' -f1
if [[ -e "$packages/mathlib/.git" ]] && rev=$(git -C "$packages/mathlib" rev-parse --verify HEAD 2>/dev/null); then
  echo "mathlib HEAD: $rev"; [[ "$rev" == 'fc4f59e577feb1a4956671bc04ac18aaaf8cd842' ]]
else echo 'Cache only: no readable Mathlib git HEAD; compare binary fingerprints.'; fi
(cd "$packages/mathlib/.lake/build/lib/lean" && hash Mathlib/{Data/Nat/Squarefree,AlgebraicGeometry/EllipticCurve/LFunction,Analysis/SpecialFunctions/Gamma/Basic}.olean)
hash ACK/*.lean Bridge/*.lean ACK.lean Audit.lean lean-toolchain lakefile.toml lake-manifest.json audit.py check.sh family.lock.json build.py prepare.py
python3 build.py "$build"
lean -DwarningAsError=true Audit.lean > "$build/audit.log" || { cat "$build/audit.log"; exit 1; }
cat "$build/audit.log"
python3 audit.py "$build/audit.log"
date -u +%FT%TZ
echo 'CLEAN FAMILY BUILD AND AUDIT PASSED'
