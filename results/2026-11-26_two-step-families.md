# Two-step reductions: two infinite AC-trivial families

- Author: lunarjg (with Claude)
- Date: 2026-11-26
- Tool: Claude (Claude Code)
- Related problems: k = 3 classes (1, n) and (⌊n/2⌋, ⌈n/2⌉) of R(n, α, β); Theorems 3, 4
- Status: unverified — proofs written with Claude, not yet checked by a team member; search
  results from `code/run_twostep.py` (settings in its docstring)

Notation as in [2026-11-26_one-sided-classes.md](2026-11-26_one-sided-classes.md).
Write x_j = y^j x y^−j.

## Method

1. **Choose r₁ inside its class** (Lemma A, r₀ fixed): take a representative
   x^e₁y^a₁⋯x^e_ky^a_k with a₁ + ⋯ + a_k = 0. Then r₁ = Π x_{h_i}^{e_i} with heights
   h₁ = 0, h_{i+1} = h_i + a_i, and in G₁ = F/⟨⟨r₁⟩⟩ every shift of this relation holds.
2. **Reduce r₀ in G₁** (Lemma A, roles swapped): r₀ = x⁻¹yⁿxy^−(n+1) = x₀⁻¹ x_n y⁻¹. Conjugating by
   y shifts every index by one; conjugating g·y⁻¹ by h gives h g (y⁻¹h⁻¹y) y⁻¹. If r₀ becomes
   x_j^m y⁻¹, it is conjugate to x^m y⁻¹, which is primitive, so the class is AC-trivial (Lemma B).

When the lowest and highest heights occur once, G₁ is free-by-cyclic (F_s ⋊ ℤ) and step 2 is a
twisted-conjugacy problem in a free group; `code/twostep.py` searches it with a bounded
best-first search.

## Theorem 3

For every n ≥ 2, the class (α, β) = (1, n) is AC-trivial (equivalently (n−1, 1), its image
under σ: y ↦ y⁻¹).

*Proof.* r₁ = x⁻²yxy⁻¹ lies in the class (a = (0, 1, −1)). In G₁, yxy⁻¹ = x², so x_j = x^(2^j)
and r₀ = x₀⁻¹x_n y⁻¹ = x^(2ⁿ−1) y⁻¹, which is primitive. ∎

**Prior work:** the class contains MS(n, y⁻¹xyx⁻¹) (exponent vector (0, −1, 1), residues (n−1, 1), the
σ-image of (1, n)), so Theorem 3 is equivalent to Shehper et al. (arXiv:2408.15332 v2) Thm. 3.

The best-known path lengths of this class in the pool are 206, 358, 604, 1084 for n = 7, 8, 9, 10,
roughly 2ⁿ: the exponential Dehn function of BS(1, 2) at work.

## Theorem 4

For every n ≥ 2, the class (α, β) = (⌊n/2⌋, ⌈n/2⌉) is AC-trivial.

*Proof.* Let m = ⌊n/2⌋ ≥ 1 and r₁ = x⁻¹yx⁻¹y^m x y^−(m+1) (a = (1, m, −(m+1))). Then
b = m ≡ ⌊n/2⌋ (mod n) and c = −(m+1) ≡ ⌈n/2⌉ (mod n+1), so r₁ is in the class. In heights,
r₁ = x₀⁻¹x₁⁻¹x_{m+1}, so G₁ satisfies x_{j+m+1} = x_{j+1}x_j for all j; with j = −1 this gives
x_{−1} = x₀⁻¹x_m.

- n = 2m: x_n = x_m x_{m−1}, so r₀ = x₀⁻¹x_m x_{m−1} y⁻¹. Conjugating by y gives
  x₁⁻¹x_{m+1}x_m y⁻¹ = x₀x_m y⁻¹; conjugating by x₀ gives x₀·x₀x_m·x_{−1}⁻¹ y⁻¹ = x₀³ y⁻¹.
- n = 2m+1: x_n = x_{m+1}x_m = x₁x₀x_m, so r₀ = x₀⁻¹x₁x₀x_m y⁻¹. Conjugating by x₀ gives
  x₁x₀x_m·x_{−1}⁻¹ y⁻¹ = x₁x₀² y⁻¹; conjugating by x₁⁻¹ gives x₀²·x₀ y⁻¹ = x₀³ y⁻¹.

In both cases r₀ is conjugate in G₁ to x³y⁻¹, which is primitive. ∎

For n = 2 the class (1, 1) is R(2, 1, 1), which is AK(2) by
[Theorem 5](2026-11-26_Rn11-is-AKn.md); so Theorem 4 gives a short proof that AK(2) is AC-trivial
(known: Myasnikov 1999, by computer search).

## Search over all classes (bounded; "no hit" proves nothing)

| x-length | method | solved classes hit | unsolved classes hit |
|---|---|---|---|
| k = 3 (125 classes) | grid of 25 representatives, 4000 nodes each | 7 / 42 | 0 / 83 |
| k = 5 (666 classes, not merged under σ) | ≤ 10 smallest representatives in [−8, 8]⁵, 2500 nodes each | 0 / 4 | 0 / 662 |

All 7 hits are the Theorem 4 family (n = 2..8). The (1, n) classes of Theorem 3 use a = 0, where
two heights coincide, and are outside this search.

## Consequence

Two-step reductions explain part of the solved classes but crack none of the unsolved ones.
For the largest unsolved family, [2026-11-26_Rn11-is-AKn.md](2026-11-26_Rn11-is-AKn.md) shows why:
it is AK(n).
