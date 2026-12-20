# Lean 4.36.0: comparison of four ACK replay logs

**Result: all four transcripts agree on the checked evidence. The downstream ACK theorem remains conditional on BSD.** This audit compared existing logs and source files offline. It did not start Lean, recheck proof terms, or establish an unconditional proof of the Alter–Curtz–Kubota conjecture.

## What matched

| Evidence per run | Finding |
|---|---|
| Build | Each of the 51 expected modules passed exactly once: 13 project modules and 38 analytic ports. Parallel completion order varies. All runs report final success. |
| SHA-256 | All 60 file digests agree: 51 module sources, the separate `Audit.lean`, and 8 support files. Both project snapshots matched the 22 project files. All 38 original source hashes and all 38 reconstructed port hashes matched the lock. |
| Lean | Same Linux x86-64 release, compiler commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`, and executable digest. |
| Mathlib | A, C and D report HEAD `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`. B records **cache only**; its HEAD is unknown. All four match on the three sampled `.olean` files: `Squarefree`, `LFunction` and `Gamma/Basic`. These samples do not establish whole-cache identity. |
| Axioms | All 45 named reports match `Audit.lean` and agree across runs. 44 list `propext`, `Classical.choice`, `Quot.sound`; `ACK.residue_of_square` lists only `propext` and `Quot.sound`. The complete printed audit block also matches. |

## Scope of the theorem

Lines 229–230 of each sanitized log show the family equation and central vanishing for squarefree arguments in the target residue classes. Lines 231–239 show that `ACK.ack_from_universal` **takes** `bsd`, a universal continuation and rank formula for elliptic curves over the rationals. `ACK.ack_from_rank` takes the family rank formula instead (see `Bridge/Family.lean`). The axiom report does not list explicit theorem parameters. These transcripts do not supply the BSD argument.

## Recheck from this directory

Use Python 3 with the standard library. The first command needs only this directory. The second also reads the project. The optional third requires the original `tenryu0731/bsd` source archive at commit `6bf1b08eab72e637d0e0411800331673cb6b8caa`; it reconstructs the ports in memory without running upstream code.

```sh
python3 -B verify.py
python3 -B verify.py --project ../../Lean
python3 -B verify.py --project ../../Lean --archive /path/to/pinned-archive.tar.gz
```

`manifest.json` records the common inventories, SHA-256 digests, declaration-to-axiom mapping, and per-run evidence. The verifier compares each transcript against the expected structure and recomputes the manifest. `SHA256SUMS` covers the distributed files except itself; it is not a signature or an attestation of host provenance.

The logs use aliases A–D. UTC timestamps, Python version banners and one shell-library warning containing a local path (B) were removed. The remaining lines retain their original order, including B's cache-only notice. The original logs were not modified.
