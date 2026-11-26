# Proof Track manuscript

`main.tex` / `main.pdf`: *Miller–Schupp presentations, Baumslag–Solitar conjugacy, and the
Akbulut–Kirby family* (draft, 7 pages).

Build (TeX Live with `amsart`, `booktabs`, `enumitem`, `hyperref`):

```bash
cd proof-track && latexmk -pdf main.tex
```

## Contents

1. Introduction and summary of results (A)–(D)
2. One-sided moves, automorphisms, primitive relators (Lemmas 2.1–2.3)
3. Classification of one-sided classes via BS(n, n+1) (Theorem 3.3); x-length 1 (Theorem 3.5)
4. Two-step reductions: the families (1, n) and (⌊n/2⌋, ⌈n/2⌉) (Theorems 4.2, 4.3)
5. R(n,1,1) is AK(n) (Theorem 5.1); AK-like families
6. Data from the challenge pool
7. Questions

## Before submitting

- [ ] A team member checks every proof (start with Theorem 5.1, then 4.2–4.3, then 3.3).
- [ ] Check overlap with Shehper et al. (arXiv:2408.15332 v2), Fagan et al. (arXiv:2606.21611),
      Panteleev–Ushakov (arXiv:1609.00325), and credit anything already known.
- [ ] Fill in author names (`\author`) and check the bibliography entries.
- [ ] Decide on Proof Track fields: conjecture **AC**, direction **proof** (partial results).

Submission fields (official Proof Track rules): conjecture (AC or Stable AC), direction (proof or
disproof), a required description of what is established and what remains open, optional
paper/arXiv link, optional Lean repository with full commit hash, and the sharing agreement.
Cite all work by others that we use.
