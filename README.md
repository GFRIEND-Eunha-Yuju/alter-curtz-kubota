# Alter–Curtz–Kubota Conjecture (1972)

**Question.** A right triangle with sides 3, 4 and 5 has area 6. If the sides can be rational numbers, can the area be **any** positive integer that leaves remainder 5, 6 or 7 on division by 8?

**This work.** The paper and Lean proof use the Birch and Swinnerton-Dyer rank formula to show that the answer is yes. The [example for area 45](#proof-in-brief) shows how a rational point on an elliptic curve gives the three sides.

**Taoyu Zhu** · 20 December 2026

1. Biomedical Pioneering Innovation Center (BIOPIC), Peking University, Beijing 100871, China
2. Ourproof

[The Alter–Curtz–Kubota conjecture from the BSD rank formula (PDF)](Paper/main.pdf) · [LaTeX](Paper/main.tex) · [Final Lean theorem](Native434/Native/Proof.lean) · [Build instructions](Native434/README.md) · [Verification records](Verification/native434/README.md)

## Lean statement

The [final theorem](Native434/Native/Proof.lean) in the Lean 4.34.1 build has the following statement in namespace `ACK`:

```lean
theorem alter_curtz_kubota (n : ℕ) (h : n % 8 = 5 ∨ n % 8 = 6 ∨ n % 8 = 7) :
    ∃ a b c : ℚ, 0 < a ∧ 0 < b ∧ 0 < c ∧ a ^ 2 + b ^ 2 = c ^ 2 ∧ a * b / 2 = (n : ℚ)
```

It takes **no BSD hypothesis**. We apply `WeierstrassCurve.Affine.Rat.weakBSD` from [OpenAI's Lean development](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/OAI/NumberTheory/BSD/WeakBSD.lean). The [printed type and axiom reports](Verification/native434/final-audit.log) and [separately elaborated statements](Native434/Independent/Statement.lean) check different things: the first reports the printed types and transitive axioms; the second fixes the meaning of the target before importing the proof. Both the original and doubled-area statements passed; the axiom reports list only `propext`, `Classical.choice` and `Quot.sound`.

## Proof in brief

Write $n=k^2d$ with $d$ squarefree. In these three classes $k$ must be odd, so $d$ has the same residue as $n$. The functional equation of $E_d:y^2=x^3-d^2x$ has sign $-1$ and gives $L(E_d,1)=0$. The point-producing implication of [OpenAI's Theorem 1.3](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf) at $m=1$ gives a point of infinite order. Its ordinate is nonzero. The rational triangle constructed from this point has area $d$; multiplying all three sides by $k$ gives area $n$.

For example, $45=3^2\cdot5$ and $(-4,6)$ lies on $E_5$. The resulting triangle, after dilation, has sides $9/2,20,41/2$ and area $45$.

This is a formalised application of the rank formula, not a new proof of BSD or a claim of priority for the classical reduction. The paper credits Stephens, Birch–Stephens, Tunnell and Conrad. It gives a second written argument via Tunnell's counts. Only the **root-number argument** is formalised end to end: the auxiliary counting route still takes `ACK.CoefficientVanishing` as an input. The final theorem does not use that input.

## Which build should I use?

| Build | Endpoint | What it checks |
|---|---|---|
| [Lean 4.34.1](Native434/README.md), Mathlib `d13f23b723b8` | `ACK.alter_curtz_kubota` | Full proof using OpenAI's native toolchain, with no rank parameter. |
| [Lean 4.36.0](Lean/README.md), Mathlib `fc4f59e577fe` | `ACK.ack_from_universal` | Common downstream library with the rank formula as an explicit argument. [Four replay logs](Verification/replay436/README.md). |

Both builds use the analytic family calculation of [tenryu0731/bsd](https://github.com/tenryu0731/bsd/tree/6bf1b08eab72e637d0e0411800331673cb6b8caa). The 38 source files are reconstructed using the [lock file](Lean/family.lock.json); third-party archives and compiled objects are not redistributed. Do not mix compiled objects from the two toolchains.

### Quick checks of the distributed evidence

Run from the root on Linux with Python 3.9+:

```sh
sha256sum -c SHA256SUMS
python3 -I -B Verification/native434/verify-native-evidence.py
python3 -I -B Verification/replay436/verify.py --project Lean
```

These commands check the files and transcripts; they do **not** run Lean. For a source replay, follow [Native434](Native434/README.md). No official Comparator or second kernel verification is claimed. To compile the paper, run `cd Paper && latexmk -pdf -halt-on-error -interaction=nonstopmode main.tex`.

The paper discloses AI assistance. [Neroli Scientific Writing](https://github.com/Nero-17/neroli-scientific-writing/tree/30754386c9c58ad5e8f6fe9639bd3e38df348c15) guided the manuscript. [Nero-Lean](https://github.com/Nero-17/Nero-Lean/tree/18275034af1c8d8142f03514ddb24e9cce0b3839) was used to audit a selected dependency graph, separately from Lean's proof checking.

## Acknowledgements

The author thanks the contributors to the [Goldbach Open Conjecture Platform](https://www.goldbach.tech/) and the Zhihu AI4S Community. On a personal note, the author is grateful to Sowon, Yerin, Eunha, Yuju, SinB and Umji of GFRIEND for eleven years of companionship through their music.

## Reuse

No separate reuse licence is specified here for the manuscript or the original project files. External sources are identified by revision and remain subject to their own terms. This distribution does not relicense them.
