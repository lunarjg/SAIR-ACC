# Proof Track manuscripts

The [submission guide](submission_description.md) lists the Proof Track field values and the paper URL. The [description](submission_description.txt) and [references](submission_references.txt) are available as plain text.

*One-sided Andrews–Curtis classes and primitive targets for Miller–Schupp
presentations*, by Jonggeun Kim, Seungwon Kim, Kyoungmin Shin, Minhyuk Lee and Yongwook Lee.
[PDF](main.pdf) · [LaTeX](main.tex)

*An exact divisibility criterion for a Miller–Schupp reduction* is a standalone
paper on the repeated-height reduction. It proves the infinite AC-trivial
families and characterises exactly when this reduction reaches a primitive relator.
[PDF](divisibility.pdf) · [LaTeX](divisibility.tex)

The Lean project covers the fixed-relator lemma, the constructive divisibility
theorem (4.6(i)), and the proof changes recorded in `7b7972c`.
[Lean project and verification commands](../lean/README.md)

Build with TeX Live.

```bash
cd proof-track && latexmk -pdf main.tex divisibility.tex
```

## Contents

1. Presentations and prior work
2. One-sided moves, automorphisms, and primitive relators
3. The exponent lattice, one-sided classes, and sign patterns
4. Two-step and repeated-height reductions, divisibility, and the exact power-quotient test
5. $R(n,1,1)$, $AK(n)$, and the Akbulut–Kirby property
6. Torus-knot quotients, adjacent powers, stable reduction, and the diagonal family
7. Basis changes, length barriers, and bounded AC-triviality
8. Polynomial quotient and near-edge obstructions

Run `python3 -I code/verify_question_quotients.py` to check the finite quotient
certificates. The dataset analyses and search reports are in [results](../results/README.md).

`ac-paths.txt` records three representative paths used to check the reduction method.
`acsearch-paths.txt` records three paths found by `code/acsearch.py`, which interleave AC-moves with
automorphisms; check them with
`python3 -I code/verify_acsearch_paths.py proof-track/acsearch-paths.txt 6,2,4 8,2,6 9,3,6`. Before
committing manuscript changes, check the hypotheses and proof steps, replay any new paths,
verify updated counts against the frozen data, and rebuild the PDF.

The [solved-pool audit](../results/2026-11-27_solved-coverage.md) documents coverage of the
7,443 solved problems and gives the command to replay the 4,390 archived cases.
The [length-barrier audit](../results/2026-11-27_length-barriers.md) gives the finite
length-cap example and its path.

## Before submitting

- [ ] A team member checks every proof (start with Theorem 5.1, then 4.2 and 4.4, then 3.3).
- [x] Codex adversarial review via the Codex CLI: five rounds on 2026-11-27, all findings addressed
      (rounds 4 and 5 found no fatal or serious issues). Repeat for any new proof text.
- [x] Overlap with Shehper et al. v2 and Fagan et al. checked on 2026-11-27 and credited in the
      "Relation to prior work" paragraph: Thm. 3.5 for n = 1, Thm. 4.2 and Cor. 5.2 (R(n,1,1) ~ AK(n))
      are known results.
- [x] Panteleev–Ushakov (arXiv:1609.00325) checked 2026-11-27: Lemma 2.1 is their ACM-move (credited);
      their result on automorphism moves for AK(n) is prior art for the Aut(F)-invariance in Cor. 5.2,
      which the paper derives from Myasnikov–Myasnikov–Shpilrain and Thm. 5.1.
- [ ] Check the bibliography entries.
- [ ] Decide on Proof Track fields: conjecture **AC**, direction **proof** (partial results).

Submission fields (official Proof Track rules): conjecture (AC or Stable AC), direction (proof or
disproof), a required description of what is established and what remains open, optional
paper/arXiv link, optional Lean repository with full commit hash, and the sharing agreement.
Cite all work by others that we use.
