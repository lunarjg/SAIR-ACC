# Proof Track submission — draft description

Fields: **Conjecture:** AC. **Direction:** proof (partial results). **Paper:** `proof-track/main.pdf`
(link to be added). Draft prepared with Claude and Codex, awaiting independent team review.

---

**Partial results on the Andrews–Curtis conjecture for Miller–Schupp presentations and
AC-triviality proofs for a frozen solved benchmark.**

We study the Miller–Schupp presentations MS(n,w) = ⟨x,y | x⁻¹yⁿx = y^(n+1), x = w⟩ (w of
x-exponent sum 0), which make up 3,363 of the 10,115 problems in the challenge pool.

*What is established (proofs in the attached paper):*

1. **One-sided classes.** Keeping r₀ = x⁻¹yⁿxy^−(n+1) fixed, AC moves can replace r₁ by anything
   conjugate to r₁^±1 in BS(n,n+1). Using Britton/Collins in BS(n,n+1), the class of r₁ is given by
   the cyclic x-length k, a sign pattern, and an exponent vector modulo an explicit lattice of index
   (n(n+1))^((k−1)/2). For k = 3 the complete invariant is (a₂ mod n, a₃ mod n+1), so every such
   problem is AC-equivalent to one of the short presentations
   R(n,α,β) = ⟨x,y | x⁻¹yⁿxy^−(n+1), x⁻²y^α x y^β⟩. For AC-triviality alone, the reduction of
   x-length three to these residues is due to Sneiderman (ACC-P000002); the classification for
   k ≥ 5 and the converse (distinct residues give distinct classes) are new.
2. **AC-trivial families.** All classes with k = 1 are AC-trivial, including the n = 1 case
   due to Shehper et al. For k = 3 we prove divisibility criteria for R(n,d,n+1−d),
   R(2m,m,d), and R(2m−1,d,m); they contain R(n,1,n) and R(n,⌊n/2⌋,⌈n/2⌉) as special cases.
   The criteria for R(2m,m,d) and R(2m−1,d,m), and hence R(n,⌊n/2⌋,⌈n/2⌉), were proved first by
   Sneiderman (ACC-P000002, square family G(p,s) with p | s or p | s+1); the criterion for
   R(n,d,n+1−d) is new.
   Two proofs change which relator is fixed to obtain a power-conjugacy relation. An exact
   primitive-target test in that quotient also shows that for words of x-length three,
   two-step reductions with a repeated height give exactly the first criterion.
3. **AK(n).** For n ≥ 2, the automorphism x ↦ xy, y ↦ y maps R(n,1,1) to a presentation AC-equivalent to
   AK(n) (an explicit calculation), so the two have the same AC-triviality status. The genuine
   AC-equivalence comes from Myasnikov–Myasnikov–Shpilrain's AK(n) ~ MS(n, y⁻¹x⁻¹yxy) and item 1;
   together they show that the AC-class of AK(n) is invariant under Aut(F₂), as Panteleev–Ushakov
   proved.
4. **Further reduction tests.** An explicit residue invariant covers the alternating
   sign pattern in every odd x-length. A finite primitive-target test applies in torus-knot
   quotients. The exponent-sum matrix gives an exact key modulo common basis changes.
   A cyclic-overlap criterion characterises when one product can preserve or decrease
   length, including for positive generator weights.

*Computations on the pool (code and frozen data in the team repository):* on the Miller–Schupp
problems, the one-sided class separates solved from unsolved problems exactly (1,536 one-sided classes, none mixed, snapshot
2026-11-26). The 524 unsolved problems with k = 3 fall into 149 classes (83 orbits under the
automorphism y ↦ y⁻¹), each AC-equivalent to a short R(n,α,β); the 159 problems in the orbits
(n,1,1), n = 3,…,10, are AC-equivalent to AK(3),…,AK(10) (by item 3; this also follows from Panteleev–Ushakov's
result on automorphism moves for AK(n)). General proofs cover 36 of the 42 solved orbits with
k = 3 (718 problems). The three paths in `ac-paths.txt` cover another three orbits (54 problems),
and the three paths in `acsearch-paths.txt` (AC-moves interleaved with automorphisms, replayed by
`code/verify_acsearch_paths.py`) cover the last three, so every solved orbit with k = 3 is
accounted for. Both solved orbits with k = 5 have paths to the same power-conjugacy
quotient as the last three k = 3 orbits.

These proofs cover all 1,172 solved Miller–Schupp problems. With the three AK(2)
problems and the 6,268 presentations labelled “other”, they cover all 7,443 solved
problems in the snapshot. The archive provides replayable paths for the 4,390 “other”
cases that go beyond the direct and non-increasing two-product tests. At 119 of their
Whitehead minima every first product increases cyclic length. One of these cases
has least peak 17 from length 14 in the move model allowing common basis changes.

*The unsolved problems:* 80% of them (2,146 of 2,672) are blocked: after basis reduction every
first product increases cyclic length, against 4% of the solved problems. A best-first search
modulo Aut(F₂) with all the endpoints above reaches an endpoint for 400 of 400 sampled solved
problems and for none of 1,403 unsolved targets within length cap L+10. Every solved k = 3 orbit
not covered by the general theorems lies on the boundary of the criterion for R(n,d,n+1−d)
(d ∤ n, d ∤ n+1), where the unsolved family R(n,1,n−1), n ≠ 5, also lies.

*What remains open:* AC-triviality of the unsolved classes, including AK(n) for n ≥ 3,
and whether additional families admit uniform reductions.

*Work by others that we use:* Miller–Schupp (the family; triviality of the group); Collins' lemma
and Britton's lemma (Lyndon–Schupp); Myasnikov–Myasnikov–Shpilrain 2002 (AK(n) ~ MS(n,y⁻¹x⁻¹yxy));
Shehper et al., arXiv:2408.15332 (MS(1,w) and MS(n,y⁻¹xyx⁻¹) AC-trivial; MS(n,y⁻ᵏx⁻¹yxy) all
equivalent); Carreras, arXiv:2607.23611 (n = 3 certificates); Fagan et al., arXiv:2606.21611
(benchmark and class counts); Panteleev–Ushakov, arXiv:1609.00325 (ACM-moves; automorphism moves
for AK(n)); Sneiderman, SAIR ACC-P000002 and github.com/Robby955/ac-square-divisibility
(residue reduction for x-length three, square-family divisibility and height theorems);
github.com/suii00/sair-acc-proof (special cases for n ≤ 4); the SAIR snapshot and official problem
files. AI assistance: the
analysis, proofs and paper were prepared with Claude and Codex.
