# Congruent numbers — Lean 4.36.0 community edition

**This edition proves central vanishing for the relevant squarefree twists. It does not prove the Alter–Curtz–Kubota conjecture unconditionally.** The step from a zero to a rational point of infinite order remains an explicit input. The project does not import a proof of weak BSD from `openai/math`.

## Replay the build and audit

Run the commands **from this directory**, in a writable copy. The recorded platform is Linux x86-64. Use Bash, Python 3.9 or later (standard library), `mktemp`, `sha256sum` or `shasum`, and Git for revision checks. Keep the supplied lock files unchanged.

| Input | Required version or revision |
|---|---|
| [Lean toolchain](lean-toolchain) | `leanprover/lean4:v4.36.0`, compiler `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9` |
| Mathlib ([Lake configuration](lakefile.toml), [dependency manifest](lake-manifest.json)) | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` |
| Analytic sources ([family lock](family.lock.json)) | `tenryu0731/bsd` at `6bf1b08eab72e637d0e0411800331673cb6b8caa` |

Choose **one** of the following routes. Both require built Mathlib and transitive dependencies for this exact toolchain. `prepare.py` prepares only the analytic sources; `check.sh` does not build Mathlib.

### A. Existing package cache and source archive (offline)

This is the explicit-cache workflow used for the recorded replays. Set the three paths to local absolute paths. `LEAN_ROOT` contains `bin/lean`. `PACKAGES` is the **parent** of `mathlib` and its sibling dependencies, each with `.lake/build/lib/lean/` populated. `ARCHIVE` is the original GitHub codeload tarball for the analytic revision above, with top-level directory `bsd-<full commit>/`.

```bash
set -euo pipefail
LEAN_ROOT=/absolute/path/to/lean-4.36.0-linux
PACKAGES=/absolute/path/to/lean436/packages
ARCHIVE=/absolute/path/to/bsd-6bf1b08eab72e637d0e0411800331673cb6b8caa.tar.gz
test -x "$LEAN_ROOT/bin/lean"
test -d "$PACKAGES/mathlib/.lake/build/lib/lean/Mathlib"
python3 prepare.py --archive "$ARCHIVE"
ACK_JOBS=5 bash check.sh "$LEAN_ROOT" "$PACKAGES"
```

### B. Project-local Lake environment

Use the pinned Lean and Lake on `PATH` (for example, through elan). Start with a clean project environment, without overrides from other toolchains. The first command downloads the pinned analytic archive. The Lake cache command needs network access and the pinned dependencies; if the binary cache is unavailable, provision matching built dependencies before checking. Do not update the manifest to another revision.

```bash
set -euo pipefail
python3 prepare.py
lake exe cache get
ACK_JOBS=5 bash check.sh
```

With no arguments, `check.sh` uses `lake env printenv LEAN_PATH` and looks under `.lake/packages`. Either preparation mode can be paired with either check mode. Keep the default preparation destination `.lake/ack-family/`: the checker reads that path. The lock specifies the source slices and SHA-256 digests before and after porting. Preparation checks both sets of hashes.

### What counts as success

Require exit status zero and the final line `CLEAN FAMILY BUILD AND AUDIT PASSED`. Each run leaves a fresh `work/replay.XXXXXX/` directory with module logs, generated `.olean` files and `audit.log`. For lower memory use, reduce `ACK_JOBS` (default 5) and `LEAN_NUM_THREADS` (default 4). If a build stops, inspect the corresponding module log before retrying.

[build.py](build.py) checks the local import closure and builds 51 modules (13 project modules and 38 analytic ports). [Audit.lean](Audit.lean) runs separately. [audit.py](audit.py) requires exactly 45 distinct requested axiom reports and rejects dependencies outside `propext`, `Classical.choice` and `Quot.sound`. **Explicit hypotheses do not appear in `#print axioms`.** Read the printed theorem types as well. A normal library build alone does not perform this audit.

## Mathematical interface

Use `import ACK` in a configured 4.36.0 project. For the curve `E_d : y² = x³ − d²x`, `ACK.Target n` means that `n` is 5, 6 or 7 modulo 8. `ACK.Congruent n` asks for positive rational sides `a, b, c` with `a² + b² = c²` and `ab/2 = n`.

| Declaration in [Bridge/Family.lean](Bridge/Family.lean) | Scope and input |
|---|---|
| `ACK.family_equation` | Signed functional equation for every positive squarefree `d`, without a BSD input. The scale factors are not claimed to be minimal conductors. |
| `ACK.central_zero` | Given `Squarefree d` and `ACK.Target d`, produces an entire continuation `L` agreeing with the series on `Re(s) > 3/2`, with `L 1 = 0`. |
| `ACK.ack_from_points` | For every target `n`, obtains the triangle assuming `ACK.PointsFromVanishing`: a central zero on a positive squarefree twist gives a point of infinite order. |
| `ACK.ack_from_rank` | Same conclusion from `ACK.RankFormula` for all positive family parameters with elliptic curve, not only squarefree ones. |
| `ACK.ack_from_universal` | Takes `bsd` for all elliptic curves over the rationals: a meromorphic continuation agreeing with the series on `Re(s) > 3/2` whose order at 1 equals the integer-module rank of the rational points. Returns the three sides and both identities. |

[ACK/Main.lean](ACK/Main.lean) specializes the universal formula to the family and derives the one-point implication. [ACK/Analytic.lean](ACK/Analytic.lean) distinguishes entire from meromorphic continuation. The alternative counting route also needs `ACK.CoefficientVanishing`; the counting identities alone do not supply Tunnell's central-value implication.

## Four recorded replays and their limits

The [four-run evidence package](../Verification/replay436/README.md) records matching module inventories, 60 source and support file hashes, the Lean executable digest, three sampled Mathlib `.olean` digests and 45 declaration reports. Runs A, C and D report the pinned Mathlib HEAD. **Run B is cache-only**: its Git HEAD is unknown. The checker rejects a readable mismatched HEAD but permits a missing one. It prints the sampled digests; it does not authenticate an entire cache.

To compare the archived transcripts against this project's checked files **without running Lean**, use:

```bash
python3 -B ../Verification/replay436/verify.py --project .
# With ARCHIVE set as in route A, also reconstruct the 38 ports in memory:
python3 -B ../Verification/replay436/verify.py --project . --archive "$ARCHIVE"
```

These commands check the archived evidence, not a new run's output. **Lean 4.34.1 is a separate toolchain requiring independent verification.** Nothing here establishes its status. Keep its project tree, package builds, generated files and `LEAN_PATH` separate. Never reuse `.olean` files across the two versions.

## Credits

Taoyu Zhu selected the classical root-number argument and initiated the formalization. OpenAI Codex assisted with the literature review and drafted the manuscript and Lean proofs. The analytic proofs in `BSDTrackA` and `BsdB`, including the odd and even family results, are due to `tenryu0731` and contributors. This edition selects and ports those sources, reconciles the signs and normalizations in [Bridge/Normalization.lean](Bridge/Normalization.lean), and connects the family results to the squarefree reduction and rational-triangle construction. We thank the Lean and Mathlib contributors, and GFRIEND for the music and encouragement.
