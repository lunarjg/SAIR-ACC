# One-sided classes of Miller–Schupp problems

- Author: lunarjg (with Claude)
- Date: 2026-11-26
- Tool: Claude (Claude Code)
- Related problems: all 3,363 MS(n, w) problems in the pool; Lemmas A, B; Theorems 1, 2
- Status: unverified — proofs written with Claude, not yet checked by a team member; numbers
  reproduced with `code/02_ms_classes.py` and `code/03_report.py` on the 2026-11-26T07:05Z snapshot

## Setting

MS(n, w) has relators r₀ = x⁻¹yⁿxy^−(n+1) and r₁ = x⁻¹w, where w has x-exponent sum 0.
G₀ = F(x, y)/⟨⟨r₀⟩⟩ is the Baumslag–Solitar group BS(n, n+1).

## Lemma A (one-sided moves)

Keeping r₀ fixed, AC moves can replace r₁ by any word whose image in F/⟨⟨r₀⟩⟩ is conjugate to
the image of r₁ or of r₁⁻¹.

*Proof.* Conjugate r₀ by a word g letter by letter, multiply r₁ by r₀^±1, and undo the
conjugation; this is r₁ ↦ r₁ · g r₀^±1 g⁻¹. Repeating gives r₁ ↦ r₁c for every c ∈ ⟨⟨r₀⟩⟩.
Conjugating and inverting r₁ are moves. ∎ The same holds with the roles of r₀ and r₁ swapped.
These are the "ACM-moves" of Panteleev–Ushakov (arXiv:1609.00325, §1.2).

## Lemma B (primitive relator)

If a balanced 2-generator presentation of the trivial group has a relator that is primitive in
F(x, y), it is AC-trivial.

*Proof.* AC-triviality is invariant under Aut(F₂): apply the automorphism to a whole AC
sequence; the end point (φ(x), φ(y)) is a basis, which Nielsen moves (themselves AC moves)
bring back to (x, y). So assume r₁ = x. The group is trivial, so r₀ maps to y^±1 in
F/⟨⟨x⟩⟩ ≅ ℤ, i.e. r₀ = y^±1 c with c ∈ ⟨⟨x⟩⟩. Lemma A (roles swapped) turns r₀ into y^±1. ∎

For the competition's move set (no automorphism moves), a path for φ(P) becomes a path for P by
applying φ⁻¹ to every move and appending Nielsen moves at the end.

## Theorem 1 (classification of one-sided classes)

Write the cyclic Britton reduction of x⁻¹w in BS(n, n+1) as the cyclic word
x^e₁ y^a₁ x^e₂ y^a₂ ⋯ x^e_k y^a_k (k = x-length, e_i = ±1, Σe_i = −1).

1. k and the e-pattern up to rotation depend only on the one-sided class (Collins' lemma).
2. Let u_i = −p_i·(slot i−1) + q_i·(slot i), with (p_i, q_i) = (n+1, n) if e_i = −1 and
   (n, n+1) if e_i = +1, and L = ⟨u₁, …, u_k⟩ ⊂ ℤ^k. If two problems with the same n have the
   same k, the same e-pattern and vectors (a_i) congruent modulo L, they are one-sided
   equivalent, hence AC-equivalent. (Each u_i is the identity y^(n+1)x⁻¹ = x⁻¹yⁿ or yⁿx = xy^(n+1)
   in BS(n, n+1); the one through x^e₁ is a conjugation.)
3. |ℤ^k / L| = (n(n+1))^((k−1)/2). So for each (n, k) there are finitely many classes.
4. For k = 3 (pattern x⁻¹y^a₁x⁻¹y^a₂xy^a₃), (a₂ mod n, a₃ mod n+1) is a complete invariant of the
   coset; the word is cyclically reduced iff both residues are nonzero. Hence every MS(n, w) with
   k = 3 is AC-equivalent to

   **R(n, α, β) = ⟨x, y | x⁻¹yⁿxy^−(n+1), x⁻²y^α x y^β⟩**, 1 ≤ α ≤ n−1, 1 ≤ β ≤ n.

*Proof of 3.* L has the cyclic bidiagonal matrix with diagonal q_i and off-diagonal −p_i, so
|det| = |Πq_i − Πp_i|. The pattern has (k+1)/2 letters x⁻¹ and (k−1)/2 letters x, giving
n^((k+1)/2)(n+1)^((k−1)/2) − (n+1)^((k+1)/2)n^((k−1)/2) = −(n(n+1))^((k−1)/2).

*Proof of 4.* For the pattern (−1, −1, +1) the generators are (n, 0, −(n+1)), (−(n+1), n, 0) and
(0, −n, n+1). The map (a₁, a₂, a₃) ↦ (a₂ mod n, a₃ mod n+1) kills all three and is onto a group
of order n(n+1) = |ℤ³/L|, so it is an isomorphism. A pinch x⁻¹y^a₂x needs n | a₂, and
x y^a₃ x⁻¹ needs (n+1) | a₃. ∎

The manuscript (`proof-track/main.tex`, Theorem 3.3) also proves the converse of part 2
(conjugate ⇒ vectors congruent modulo L after a rotation), using HNN normal forms and Collins'
lemma; this was added after Codex's review (2026-11-27).

## Theorem 2 (x-length 1)

If k = 1, then MS(n, w) is AC-trivial.

*Proof.* x⁻¹w is conjugate to some x⁻¹y^m, and y^−(n+1)(x⁻¹y^m)y^(n+1) = x⁻¹y^(m+1), so it is
conjugate to x⁻¹. By Lemma A, r₁ becomes x⁻¹, which is primitive; apply Lemma B. ∎

For n = 1 the normal closure of y in BS(1, 2) is abelian (≅ ℤ[1/2]), so every w has k = 1:
**every MS(1, w) is AC-trivial.** This case is known: Shehper et al. (arXiv:2408.15332 v2) Thm. 2,
proved there by substitutions.

## Data (snapshot 2026-11-26T07:05Z)

Classes are keyed by (n, k, e-pattern, vector mod L), merged with the key of σ(w),
σ: y ↦ y⁻¹ (an automorphism, so it preserves AC-triviality).

| k | solved classes (problems) | unsolved classes (problems) |
|---|---|---|
| 1 | 10 (355) | 0 |
| 3 | 42 (800) | 83 (524) |
| 5 | 2 (17) | 377 (1,016) |
| 7 | 0 | 458 (606) |
| 9, 11, 13, 15 | 0 | 21 (45) |

**993 σ-orbits; none contains both a solved and an unsolved problem.** Without merging under σ there
are 1,536 one-sided classes (k = 3: 84 solved / 149 unsolved; k = 5: 4 / 662; k = 7: 0 / 586;
k ≥ 9: 0 / 41), again none mixed. Only problems in the same one-sided class are proved
AC-equivalent; the two classes of a σ-orbit only share their AC-triviality status. Since problems in a class
are AC-equivalent, solved status in the pool is constant on these classes, and x-length predicts
difficulty: all k = 1 solved, k = 3 mostly solved, k ≥ 5 almost all unsolved.

### Unsolved k = 3 classes, as R(n, α, β) with number of problems

| n | classes (α, β): problems |
|---|---|
| 3 | (1,1):42 |
| 4 | (1,1):29 (1,2):18 (1,3):18 |
| 5 | (1,1):19 (1,2):12 (2,1):16 (2,2):8 (2,5):16 |
| 6 | (1,1):16 (1,2):10 (1,3):8 (1,4):8 (1,5):10 (2,1):12 (2,2):6 (2,3):2 (2,6):12 |
| 7 | (1,1):23 (1,2):10 (1,3):6 (1,5):6 (1,6):10 (2,1):10 (2,2):6 (2,3):2 (2,5):2 (2,7):10 (3,1):8 (3,2):2 (3,6):2 (3,7):8 |
| 8 | (1,1):10 (1,2):6 (1,3):2 (1,4):2 (1,5):2 (1,6):2 (1,7):6 (2,1):6 (2,2):2 (2,3):1 (2,8):6 (3,1):2 (3,2):1 (3,7):1 (3,8):2 |
| 9 | (1,1):10 (1,2):6 (1,3):2 (1,4):1 (1,6):2 (1,7):2 (1,8):6 (2,1):6 (2,2):2 (2,3):1 (2,7):1 (2,9):6 (3,1):2 (3,2):1 (3,8):1 (3,9):2 (4,1):1 (4,9):1 |
| 10 | (1,1):10 (1,2):6 (1,3):2 (1,4):1 (1,7):2 (1,8):2 (1,9):6 (2,1):6 (2,2):2 (2,3):1 (2,8):1 (2,10):6 (3,1):2 (3,2):1 (3,9):1 (3,10):2 (4,1):1 (4,10):1 |

Solving one R(n, α, β) solves every problem in its class (paths are concatenations of a
one-sided reduction and the path for R).

## Open points

- Prior work (checked 2026-11-27): neither Shehper et al. v2 nor Fagan et al. uses BS(n, n+1)
  conjugacy or a lattice invariant; Fagan et al. reduce 550 unsolved MS presentations (n ≤ 7) to
  261 classes without describing an invariant. Comparing their classes with ours is a good cross-check.
- No explicit move sequences yet; a compiler from one-sided reductions to verifier moves is the
  next step for certificates.
