# Proof Track manuscripts

`submission_description.md`: draft text for the required description field.

`main.tex` / `main.pdf`: *Miller–Schupp presentations, Baumslag–Solitar conjugacy, and the
Akbulut–Kirby family* (draft).

*An exact divisibility criterion for a Miller–Schupp reduction* is a standalone
paper on the repeated-height reduction. It proves the infinite AC-trivial
families and characterises exactly when this reduction reaches a primitive relator.
[PDF](divisibility.pdf) · [LaTeX](divisibility.tex)

The Lean project covers the fixed-relator lemma, the constructive divisibility
theorem (4.6(i)), and the proof changes recorded in `7b7972c`.
[Lean project and verification commands](../lean/README.md)

Build (TeX Live with `amsart`, `booktabs`, `enumitem`, `hyperref`):

```bash
cd proof-track && latexmk -pdf main.tex divisibility.tex
```

## Contents

1. Introduction and summary of results (A)–(E)
2. One-sided moves, automorphisms, primitive relators (Lemmas 2.1–2.3)
3. Classification of one-sided classes via BS(n, n+1) (Theorem 3.3); x-length 1 (Theorem 3.5)
4. Two-step reductions, three divisibility criteria, and an exact power-quotient test
5. R(n,1,1) and AK(n) (Theorem 5.1, Corollary 5.2); the Akbulut–Kirby property (Proposition 5.4)
6. Torus-knot reductions, sign patterns, adjacent powers, and a stable reduction to AK(b)
7. Basis changes, overlap, and length bounds for two Baumslag–Solitar relators
8. Frozen challenge data and solved-pool coverage
9. Answers to the extent established, with finite conjugacy obstructions and exact bounded search

Run `python3 -I code/verify_question_quotients.py` to replay the finite quotient calculations
in Section 9.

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
- [ ] Fill in author names (`\author`) and check the bibliography entries.
- [ ] Decide on Proof Track fields: conjecture **AC**, direction **proof** (partial results).

Submission fields (official Proof Track rules): conjecture (AC or Stable AC), direction (proof or
disproof), a required description of what is established and what remains open, optional
paper/arXiv link, optional Lean repository with full commit hash, and the sharing agreement.
Cite all work by others that we use.
