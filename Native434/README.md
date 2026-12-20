# Native434: rebuild and check the ACK theorem on Linux

The target is `ACK.alter_curtz_kubota` with no BSD argument. `downstream.sh` alone checks only the conditional development and its adapter. `finalize.sh` connects that adapter to the proof in `OAI.NumberTheory.BSD.WeakBSD`, not a challenge statement. **Provisioning does not verify the proof.** The last step checks the theorem against a separately elaborated statement, not a second proof.

## Required inputs

Start at the root of a trusted release with `Native434/` and `Lean/` side by side. Preserve LF line endings. The helper checks SHA-256 pins for `closure.tsv`, `imports.tsv`, `Native/{Adapter,Proof}.lean`, `FinalAudit.lean`, `Independent/{Statement,Check}.lean` and `independent.sh`. It also copies six drivers as supplied: `setup434.sh`, `downstream.sh`, `upstream.py`, `finalize.sh`, `check_final.py` and `verify_build.py`. Keep these from the same trusted release. Do not mix in Lean 4.36 objects: `Lean/` contributes source and support files only. Its Lake configuration does not select the native compiler.

Use case-sensitive Linux, Bash, Python 3.9+ with standard library, Git, GNU core utilities, tar, gzip, grep, sed, find and `flock`. Use a fresh private directory outside all inputs with no colon or newline in its absolute path.

| Input | Required version |
|---|---|
| Lean | `leanprover/lean4:v4.34.1`, compiler `5045d0056413266e57c625dcd7c365b10e377c52`; real toolchain root containing `bin/lean`, not a shim |
| Mathlib | `d13f23b723b8a846827a245b89c10fc7d3f11612` with `.lake/build/lib/lean/Mathlib.olean` and matching dependencies under `.lake/packages/*/.lake/build/lib/lean` |
| `openai/math` | `25d68c071b4859f800ddbe07a3d51f37830104d2`; pass the checkout root, **not** `lean/` |
| `tenryu0731/bsd` | `6bf1b08eab72e637d0e0411800331673cb6b8caa`; checkout or local codeload tarball rooted at `bsd-6bf1b08eab72e637d0e0411800331673cb6b8caa/` |

### Optional online preparation from public repositories

Skip this block if inputs are already available. It requires `elan`, a Git client supporting sparse checkout and a network connection. Fetches and the Mathlib cache can be large. Use a new `BASE` on a sufficiently large volume. Run the blocks in one Bash session. The example uses the matching Mathlib binary cache; it does **not** rebuild Mathlib from source.

```bash
set -euo pipefail
umask 077
BASE="$PWD/ack434-inputs"
mkdir "$BASE"
unset LEAN_PATH LEAN_SYSROOT LEAN_SRC_PATH PYTHONOPTIMIZE PYTHONPATH
export ELAN_TOOLCHAIN=leanprover/lean4:v4.34.1
elan toolchain install "$ELAN_TOOLCHAIN"
TC=$(lean --print-prefix)
"$TC/bin/lean" --version | grep -F 5045d0056413266e57c625dcd7c365b10e377c52
pinned_checkout() {
  local dir=$1 repo=$2 rev=$3
  git init -q "$dir"
  git -C "$dir" remote add origin "https://github.com/$repo.git"
  if [[ $repo == openai/math ]]; then
    git -C "$dir" sparse-checkout init --cone
    git -C "$dir" sparse-checkout set lean
  fi
  git -C "$dir" fetch --depth=1 --no-tags origin "$rev"
  git -C "$dir" checkout --detach "$rev"
  test "$(git -C "$dir" rev-parse HEAD)" = "$rev"
}
pinned_checkout "$BASE/mathlib4" leanprover-community/mathlib4 d13f23b723b8a846827a245b89c10fc7d3f11612
pinned_checkout "$BASE/openai-math" openai/math 25d68c071b4859f800ddbe07a3d51f37830104d2
pinned_checkout "$BASE/bsd" tenryu0731/bsd 6bf1b08eab72e637d0e0411800331673cb6b8caa
(cd "$BASE/mathlib4" && PATH="$TC/bin:$PATH" "$TC/bin/lake" exe cache get)
```

### Offline provisioning

If skipping online preparation, set `BASE` and `TC` to the corresponding absolute paths or replace the arguments below. The destination must not exist; its parent must exist. Default mode requires both Git HEADs. Use pristine checkouts, not local edits. Replace `--ten-checkout "$BASE/bsd"` with `--ten-archive "$BASE/bsd-pinned.tar.gz"` to use a local archive.

```bash
set -euo pipefail
umask 077
RUN="$PWD/ack434-run"
python3 -B Native434/provision.py --dest "$RUN" \
  --toolchain "$TC" --mathlib "$BASE/mathlib4" \
  --oai "$BASE/openai-math" --ten-checkout "$BASE/bsd"
for f in independent.sh Independent/{Statement,Check}.lean; do
  cmp "Native434/$f" "$RUN/$f"
done
```

For **two non-Git source exports only**, add `--source-snapshots` to the Python command. This mode rejects `.git` at either root. It checks both toolchain files and Lake manifests byte-for-byte by SHA-256, and the pinned path-to-Git-blob map of 9,112 Mathlib `.lean` files outside `.lake/`. The OAI export needs only `lean/{lean-toolchain,lake-manifest.json}` and the closure under `lean/OAI/`. This mode verifies those inputs, not repository history. The `bsd` input options are unchanged.

Both modes run `lean --version`, link `tc` and `math`, and copy exactly 14,694 OAI sources (80,121,115 bytes) into `src/OAI/`, checking each length and Git blob ID including the Git header. `v3.tgz` contains 22 pinned project files at archive root. `ten.tgz` contains 38 original analytic inputs; both original and reconstructed port hashes are checked. No downloads or builds occur in the helper. The compiler, dependencies and cached binaries remain trusted; version and layout checks do not authenticate them. Keep inputs and links unchanged. Do not distribute the generated workspace.

## Build and main acceptance

Budget hours or longer, tens of GiB of additional storage and headroom for compiler workers and artifact hashing. These are estimates. `downstream.sh` uses eight jobs. `upstream.py` has a 900-second timeout per invocation and stops scheduling below **12 GiB free disk** or **36 GiB MemAvailable**. These are reserves, not capacity estimates. Check container limits separately.

**Check `vm.max_map_count` before building.** Large imports can exhaust per-process mappings even with free RAM. Consult the upstream `lean/README.md` mmap note and the host administrator if the limit is low. The helper does not change system settings.

```bash
set -euo pipefail
cd "$RUN"
cat /proc/sys/vm/max_map_count
unset PYTHONOPTIMIZE PYTHONPATH LEAN_PATH LEAN_SYSROOT LEAN_SRC_PATH CAP REPORT
export LEAN_NUM_THREADS=2
bash downstream.sh 2>&1 | tee downstream.log
WORKERS=4 THREADS=2 python3 -u upstream.py 2>&1 | tee upstream.log
bash finalize.sh 2>&1 | tee finalize.log
PYTHONPATH="$PWD" python3 -B verify_build.py > verification.json
sha256sum -c built.sha256 > artifact-check.log
```

Require zero exits with `pipefail`. Keep Python assertions enabled. The scoped `PYTHONPATH` lets the verifier import the sibling `check_final.py` even with `PYTHONSAFEPATH=1`. Use it only in this trusted root. Inspect `consumer/out/final-audit.log`, `consumer/out/final-report.json` and `verification.json`: the three signatures, five axiom reports, 14,694 upstream and 53 consumer `.olean` files, `previous_failed_attempts` and `nonempty_compiler_logs`. A manifest produced by the same run checks local consistency, not independent provenance.

After interruption, resume only the upstream command in the same trusted, unchanged workspace with matching receipts. `logs/times.tsv` retains attempt history. `downstream.sh` requires `consumer/` not to exist. Start fresh after any input change.

## Independent statement acceptance

After main acceptance, run from the same replay root. Keep these two objects separate from `built.sha256` and the 53 consumer objects.

```bash
set -euo pipefail
cd "$RUN"
test -s consumer/out/Native/Proof.olean
bash independent.sh 2>&1 | tee independent.log
grep -Fx 'PASS: independently elaborated statement and doubled-area formulation.' independent.log
sha256sum isolated/Independent/{Statement,Check}.olean > independent.sha256
sha256sum -c independent.sha256
```

`Independent/Statement.lean` first elaborates `TriangleSpec.Target` and `TriangleSpec.DoubledArea` with consumer and OAI proof directories removed from `LEAN_PATH`. Both quantify over every natural number `n` congruent to 5, 6 or 7 modulo 8 and require positive rational sides. The first uses `a ^ 2 + b ^ 2 = c ^ 2` and `a * b / 2 = n`; the second uses multiplication and `a * b = 2 * n`.

`Independent/Check.lean` then imports the statement and `Native.Proof`, assigns `@ACK.alter_curtz_kubota` directly to `Target`, and derives the doubled-area version. Inspect the printed definitions in `isolated/result.log`. Require both exact lines below, the PASS line above and successful exits. This is a separate statement check using the same proof and Lean kernel, not an independent kernel or comparator replay.

```text
'TriangleSpec.checked' depends on axioms: [propext, Classical.choice, Quot.sound]
'TriangleSpec.doubled' depends on axioms: [propext, Classical.choice, Quot.sound]
```
