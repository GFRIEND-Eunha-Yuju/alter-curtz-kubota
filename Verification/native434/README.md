# Native 4.34.1 verification records

**Entry:** [`ACK.alter_curtz_kubota`](../../Native434/Native/Proof.lean). This is the root-number proof. The only inputs are `n : ℕ` and the stated disjunction of three residue classes. No test on finitely many integers is used in place of the theorem.

## Reading the records

1. [Downstream log](downstream.log): 38 locked analytic ports plus 13 project modules, 45 axiom reports and the separate conditional adapter. The phrase “4.36 port” in the preparation message refers to the source transformation, not the running compiler. This stage alone does **not** prove the final theorem.
2. [Closure](../../Native434/closure.tsv) and [imports](../../Native434/imports.tsv): the 14,694 `OAI` modules reachable from `OAI.NumberTheory.BSD.WeakBSD`, with 39,775 internal and 3,126 external import edges. [Module receipts](times.tsv) record name, elapsed seconds, exit code, and success bit. The sum of elapsed times is neither wall time nor CPU time. The only [nonempty upstream diagnostic](OAI.NumberTheory.BSD.RADCOM.C07.B.Switch.Proof.log) is a tactic suggestion.
3. [Build report](verification.json) and [object manifest](built.sha256): 80,121,115 bytes of upstream source checked against Git blob IDs; five classes of upstream build outputs and 53 consumer `.olean` files (51 plus `Native.Adapter` and `Native.Proof`). The upstream compiler ran on one Linux host. The large import exceeded that host's memory-mapping limit. The objects and receipts were transferred and [rechecked](resume.log) on another host with sufficient mapping capacity, where the consumer and final checks ran. The resume timing is **not** the time taken to compile the upstream library. [Cache report](cache.json) and [cache manifest](cache.sha256) describe the pinned Mathlib sources and 8,908 cached objects, including dependencies. Mathlib was not rebuilt from scratch.
4. [Final log](finalize.log), [exit code](finalize.exit), [Lean output](final-audit.log) and [parsed report](final-report.json): the final stage imported the actual upstream proof and checked a fully expanded [`example`](../../Native434/FinalAudit.lean). All five declarations have only the three standard axioms. An initial text parser expected named binders rather than the `∀` and arrow printed by `#check @name`. The corrected parser compares all three complete signatures modulo whitespace. The repeated Lean audit produced the same bytes; no theorem or proof was changed for the parser.
5. [Independent check](independent.log): [`Statement.lean`](../../Native434/Independent/Statement.lean) first elaborates two targets with only a Mathlib import, excluding ACK and OpenAI objects from its search path. [`Check.lean`](../../Native434/Independent/Check.lean) then instantiates the first target and proves the second with multiplication and `a*b = 2*n`. The two extra objects are outside the count of 53. This checks statement fidelity in the same Lean toolchain, not in a second kernel.

### Pins

| Input | Revision |
|---|---|
| Lean 4.34.1 (Linux x86-64) | `5045d0056413266e57c625dcd7c365b10e377c52` |
| Mathlib | `d13f23b723b8a846827a245b89c10fc7d3f11612` |
| openai/math | `25d68c071b4859f800ddbe07a3d51f37830104d2` |
| tenryu0731/bsd | `6bf1b08eab72e637d0e0411800331673cb6b8caa` |

Run `python3 -I -B verify-native-evidence.py` in this directory to check the records offline. This also checks the downstream and independent transcripts, recomputes the reviewed Nero index using sorted compact JSON, and checks the 34 distributed inputs in its pin list. The external OpenAI file and Nero executable are not part of that offline check. To run Lean on the pinned sources use the [replay instructions](../../Native434/README.md). Files in the two object manifests are not included in the distribution. Hashes identify the recorded run; they are not signatures, a guarantee of bit-identical recompilation, or authentication of the toolchain. This is a targeted Lean build, not the official Comparator procedure.

## Nero-Lean audit

[Graph](nero/graph.json) · [Summary](nero/summary.json) · [Strict output](nero/strict.json) · [Evidence index](nero/evidence-index.json) · [Frozen input digests](nero/pins.json)

The graph describes 30 selected declarations and acceptance tasks with 34 edges, not the complete import graph. `FinalAudit` is an acceptance task, not an extra theorem. All 30 recorded nodes were marked verified against the reviewed evidence; strict mode reported zero findings. Its `ready_for_lean_check` is a dependency status, **not** a kernel verdict. For paths in the frozen input index, map `input/Lean/` to `Lean/`, `input/replay436/` to `Verification/replay436/`, and `input/Native/` and `input/FinalAudit.lean` to their counterparts under `Native434/`. `input/WeakBSD.lean` is the pinned OpenAI source at `lean/OAI/NumberTheory/BSD/WeakBSD.lean`. The Nero script is an external input.

To rerun strict mode from this directory, set `NERO` to an existing checkout of [Nero-Lean](https://github.com/Nero-17/Nero-Lean/tree/18275034af1c8d8142f03514ddb24e9cce0b3839):

```bash
set -euo pipefail
test "$(git -C "$NERO" rev-parse HEAD)" = 18275034af1c8d8142f03514ddb24e9cce0b3839
audit="$NERO/nero-lean/scripts/audit.py"
test "$(sha256sum "$audit" | cut -d' ' -f1)" = af4cb1eb93a280e0703b9a092e250dd4daaf43c0c8a68c6d32800eeac77daa78
python3 -I -B "$audit" nero/graph.json --strict | cmp - nero/strict.json
```
