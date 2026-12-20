# The Alter–Curtz–Kubota conjecture from the BSD rank formula

**Taoyu Zhu · 20 December 2026**  
[Paper (PDF)](Paper/main.pdf) · [LaTeX source](Paper/main.tex) · [Lean 4.36.0](Lean/README.md) · [Four replay logs](Verification/replay436/README.md)

Every positive integer congruent to 5, 6 or 7 modulo 8 is the area of a right triangle with three positive rational sides. This note gives the classical deduction using the one-point case of [OpenAI's preprint, Theorem 1.3](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf). It is a downstream application, not a new proof of the BSD rank formula or a priority claim for the reduction.

Write $n=k^2d$ with $d$ squarefree. The three residue classes force $k$ to be odd, so $d$ has the same residue as $n$. The functional equation for $E_d:y^2=x^3-d^2x$ has sign $-1$, forcing a central zero. The cited result supplies a point of infinite order. Its ordinate cannot be zero, so the rational triangle construction is defined. Dilation by $k$ restores area $n$. The paper also gives the argument via Tunnell's counts, with attribution to Stephens, Tunnell and Conrad.

## Verification in this edition

`ACK.central_zero` proves central vanishing on the indicated squarefree twists. `ACK.ack_from_universal` constructs the three positive rational sides **given** the universal BSD rank formula. The latter is an explicit argument of that theorem; an axiom check alone cannot discharge it. The alternative counting route also needs the coefficient-to-central-value implication. This edition does not claim an end-to-end Lean verification of the conjecture.

See [the replay instructions](Lean/README.md) for the toolchain, locked Mathlib revision, reconstruction of 38 modules from [tenryu0731/bsd](https://github.com/tenryu0731/bsd/tree/6bf1b08eab72e637d0e0411800331673cb6b8caa), and audit commands. The third-party source archives, caches and compiled objects are not bundled. Rebuild the paper with `cd Paper && latexmk -pdf -halt-on-error -interaction=nonstopmode main.tex`.

The paper discloses the use of AI assistance and thanks GFRIEND. The file `SHA256SUMS` covers this distribution except for itself.
