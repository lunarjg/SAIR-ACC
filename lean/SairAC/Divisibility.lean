import SairAC.FixedRelator
import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic.Group
import Lean.Elab.Tactic.Omega

/-!
# Constructive Miller–Schupp divisibility reduction

This is the positive construction in Theorem 4.6(i) of the Proof Track draft.
Every endpoint is the official ordered standard pair in rank two.
-/

namespace SairAC

open Function Relation

abbrev Word := AC.Word 2

def x : Word := FreeGroup.of 0
def y : Word := FreeGroup.of 1

def pair (r s : Word) : AC.Relators 2 := ![r, s]

@[simp] theorem pair_zero (r s : Word) : pair r s 0 = r := rfl
@[simp] theorem pair_one (r s : Word) : pair r s 1 = s := rfl

@[simp] theorem update_first (r s w : Word) : update (pair r s) 0 w = pair w s := by
  apply funext
  rw [Fin.forall_fin_two]
  exact ⟨rfl, rfl⟩

@[simp] theorem update_second (r s w : Word) : update (pair r s) 1 w = pair r w := by
  apply funext
  rw [Fin.forall_fin_two]
  exact ⟨rfl, rfl⟩

theorem changeFirst {r s w : Word} (h : FixedReachable s r w) :
    AC.Reachable (pair r s) (pair w s) := by
  have hr : FixedReachable ((pair r s) 1) ((pair r s) 0) w := h
  simpa using FixedReachable.toAC (pair r s) (i := 0) (j := 1) (by decide) hr

theorem changeSecond {r s w : Word} (h : FixedReachable r s w) :
    AC.Reachable (pair r s) (pair r w) := by
  have hr : FixedReachable ((pair r s) 0) ((pair r s) 1) w := h
  simpa using FixedReachable.toAC (pair r s) (i := 1) (j := 0) (by decide) hr

private theorem swapPair (r s : Word) : AC.Reachable (pair r s) (pair s r) := by
  have h₁ := changeFirst (ReflTransGen.single (FixedStep.mul (r := s) r))
  have h₂ := changeSecond (append_normalClosure
    (r := r * s) (w := (r * s)⁻¹) (Subgroup.inv_mem _ (Subgroup.subset_normalClosure rfl)) s)
  have e₂ : s * (r * s)⁻¹ = r⁻¹ := by group
  rw [e₂] at h₂
  have h₃ := changeFirst (ReflTransGen.single (FixedStep.mul (r := r⁻¹) (r * s)))
  have h₄ := changeFirst
    (ReflTransGen.single (FixedStep.conj (r := r⁻¹) (r * s * r⁻¹) r⁻¹))
  have e₄ : r⁻¹ * (r * s * r⁻¹) * r⁻¹⁻¹ = s := by group
  rw [e₄] at h₄
  have h₅ := changeSecond (ReflTransGen.single (FixedStep.inv (r := s) r⁻¹))
  rw [inv_inv] at h₅
  exact ((((h₁.trans h₂).trans h₃).trans h₄).trans h₅)

private theorem standard_pair : pair x y = AC.standard 2 := by
  apply funext
  rw [Fin.forall_fin_two]
  exact ⟨rfl, rfl⟩

/-- The first Miller–Schupp relator at parameter `n`. -/
def bsRel (n : ℕ) : Word := x⁻¹ * y ^ n * x * (y ^ (n + 1))⁻¹

/-- The repeated-height representative for the second relator. -/
def powerRel (d : ℕ) : Word := x⁻¹ * x⁻¹ * y ^ d * x * (y ^ d)⁻¹

/-- The primitive target produced by the construction. -/
def finishRel (e : ℕ) : Word := x ^ e * y⁻¹

/-- The short second relator, with integer exponents to allow changes of representative. -/
def threeRel (a b : ℤ) : Word := x⁻¹ * x⁻¹ * y ^ a * x * y ^ b

def R (n : ℕ) (a b : ℤ) : AC.Relators 2 := pair (bsRel n) (threeRel a b)

private theorem conjugation_doubles {G : Type*} [Group G] {a t : G}
    (h : t * a * t⁻¹ = a ^ (2 : ℕ)) (k : ℕ) :
    t ^ k * a * (t ^ k)⁻¹ = a ^ (2 ^ k) := by
  induction k with
  | zero => simp
  | succ k ih =>
      calc
        t ^ (k + 1) * a * (t ^ (k + 1))⁻¹ =
            t * (t ^ k * a * (t ^ k)⁻¹) * t⁻¹ := by
          rw [pow_succ' t k]
          group
        _ = (t * a * t⁻¹) ^ (2 ^ k) := by rw [ih, conj_pow]
        _ = a ^ (2 ^ (k + 1)) := by rw [h, pow_succ' 2 k, pow_mul]

private theorem power_relation (d : ℕ) :
    (project (powerRel d) y) ^ d * project (powerRel d) x *
        ((project (powerRel d) y) ^ d)⁻¹ =
      (project (powerRel d) x) ^ (2 : ℕ) := by
  let a := project (powerRel d) x
  let b := project (powerRel d) y
  have h : a⁻¹ * a⁻¹ * b ^ d * a * (b ^ d)⁻¹ = 1 := by
    simpa only [a, b, powerRel, map_mul, map_inv, map_pow] using
      project_relator (powerRel d)
  change b ^ d * a * (b ^ d)⁻¹ = a ^ (2 : ℕ)
  calc
    b ^ d * a * (b ^ d)⁻¹ = a ^ (2 : ℕ) * (a⁻¹ * a⁻¹ * b ^ d * a * (b ^ d)⁻¹) := by
      group
    _ = _ := by rw [h, mul_one]

/-- The first relator reaches the stated target using moves that leave `powerRel d` fixed. -/
theorem fixed_power_reduction (n d k : ℕ) (hn : n = d * k ∨ n + 1 = d * k) :
    FixedReachable (powerRel d) (bsRel n) (finishRel (2 ^ k - 1)) := by
  let p := project (powerRel d)
  let a := p x
  let b := p y
  let e := 2 ^ k - 1
  have he : (2 : ℕ) ^ k = e + 1 := by
    have hp : 0 < (2 : ℕ) ^ k := Nat.pow_pos (by decide)
    dsimp [e]
    omega
  have hk : b ^ (d * k) * a * (b ^ (d * k))⁻¹ = a ^ (2 ^ k) := by
    rw [pow_mul]
    exact conjugation_doubles (power_relation d) k
  have target : p (finishRel e) = a ^ e * b⁻¹ := by
    simp only [p, finishRel, map_mul, map_pow, map_inv, a, b]
  rcases hn with hn | hn
  · apply fixed_of_quotient_eq
    change p (bsRel n) = p (finishRel e)
    rw [target]
    calc
      p (bsRel n) = a⁻¹ * (b ^ n * a * (b ^ n)⁻¹) * b⁻¹ := by
        simp only [bsRel, map_mul, map_pow, map_inv]
        change a⁻¹ * b ^ n * a * (b ^ (n + 1))⁻¹ = a⁻¹ * (b ^ n * a * (b ^ n)⁻¹) * b⁻¹
        rw [pow_succ b n]
        group
      _ = a ^ e * b⁻¹ := by
        rw [hn, hk, he, pow_succ' a e]
        group
  · have hr : p (bsRel n) = a⁻¹ * b⁻¹ * a ^ (2 ^ k) := by
      calc
        p (bsRel n) = a⁻¹ * b⁻¹ * (b ^ (n + 1) * a * (b ^ (n + 1))⁻¹) := by
          simp only [bsRel, map_mul, map_pow, map_inv]
          change a⁻¹ * b ^ n * a * (b ^ (n + 1))⁻¹ =
            a⁻¹ * b⁻¹ * (b ^ (n + 1) * a * (b ^ (n + 1))⁻¹)
          rw [pow_succ' b n]
          group
        _ = _ := by rw [hn, hk]
    apply fixed_of_quotient_conj
    refine isConj_iff.mpr ⟨a ^ (2 ^ k), ?_⟩
    change a ^ (2 ^ k) * p (bsRel n) * (a ^ (2 ^ k))⁻¹ = p (finishRel e)
    rw [hr, target, he, pow_succ a e]
    group

private theorem finish_power_pair (d e : ℕ) :
    AC.Reachable (pair (finishRel e) (powerRel d)) (AC.standard 2) := by
  let p := project (finishRel e)
  let a := p x
  let b := p y
  have h : a ^ e * b⁻¹ = 1 := by
    simpa only [p, a, b, finishRel, map_mul, map_pow, map_inv] using
      project_relator (finishRel e)
  have hy : b = a ^ e := by
    calc
      b = (a ^ e * b⁻¹) * b := by rw [h, one_mul]
      _ = _ := by group
  have h₁ : AC.Reachable (pair (finishRel e) (powerRel d)) (pair (finishRel e) x⁻¹) := by
    apply changeSecond
    apply fixed_of_quotient_eq
    change p (powerRel d) = p x⁻¹
    simp only [powerRel, map_mul, map_pow, map_inv]
    change a⁻¹ * a⁻¹ * b ^ d * a * (b ^ d)⁻¹ = a⁻¹
    rw [hy]
    group
  let q := project x⁻¹
  have hx : q x = 1 := by
    have hq : (q x)⁻¹ = 1 := by
      simpa only [q, map_inv] using project_relator x⁻¹
    simpa using congrArg Inv.inv hq
  have h₂ : AC.Reachable (pair (finishRel e) x⁻¹) (pair y⁻¹ x⁻¹) := by
    apply changeFirst
    apply fixed_of_quotient_eq
    change q (finishRel e) = q y⁻¹
    simp [finishRel, hx]
  have h₃ : AC.Reachable (pair y⁻¹ x⁻¹) (pair y x⁻¹) := by
    simpa using changeFirst (ReflTransGen.single (FixedStep.inv (r := x⁻¹) y⁻¹))
  have h₄ : AC.Reachable (pair y x⁻¹) (pair y x) := by
    simpa using changeSecond (ReflTransGen.single (FixedStep.inv (r := y) x⁻¹))
  rw [← standard_pair]
  exact (((h₁.trans h₂).trans h₃).trans h₄).trans (swapPair y x)

/-- Either divisibility condition gives an ordinary rank-two path to the standard pair. -/
theorem power_pair_AC_trivial (n d : ℕ) (h : d ∣ n ∨ d ∣ n + 1) :
    AC.Reachable (pair (bsRel n) (powerRel d)) (AC.standard 2) := by
  obtain ⟨k, hk⟩ : ∃ k : ℕ, n = d * k ∨ n + 1 = d * k := by
    rcases h with ⟨k, hk⟩ | ⟨k, hk⟩
    · exact ⟨k, Or.inl hk⟩
    · exact ⟨k, Or.inr hk⟩
  exact (changeFirst (fixed_power_reduction n d k hk)).trans (finish_power_pair d (2 ^ k - 1))

private theorem bs_crossings {G : Type*} [Group G] {a b : G} {m n : ℤ}
    (h : a⁻¹ * b ^ m * a = b ^ n) (k : ℤ) :
    b ^ (m * k) * a = a * b ^ (n * k) ∧
      b ^ (n * k) * a⁻¹ = a⁻¹ * b ^ (m * k) := by
  have hk : a⁻¹ * b ^ (m * k) * a = b ^ (n * k) := by
    calc
      _ = (a⁻¹ * b ^ m * (a⁻¹)⁻¹) ^ k := by rw [conj_zpow, inv_inv, zpow_mul]
      _ = _ := by rw [inv_inv, h, zpow_mul]
  constructor
  · calc
      b ^ (m * k) * a = a * (a⁻¹ * b ^ (m * k) * a) := by group
      _ = _ := by rw [hk]
  · calc
      b ^ (n * k) * a⁻¹ = (a⁻¹ * b ^ (m * k) * a) * a⁻¹ := by rw [hk]
      _ = _ := by group

private theorem bs_relation (n : ℕ) :
    (project (bsRel n) x)⁻¹ * (project (bsRel n) y) ^ (n : ℤ) *
        project (bsRel n) x = (project (bsRel n) y) ^ ((n : ℤ) + 1) := by
  let a := project (bsRel n) x
  let b := project (bsRel n) y
  have h : a⁻¹ * b ^ n * a * (b ^ (n + 1))⁻¹ = 1 := by
    simpa only [a, b, bsRel, map_mul, map_inv, map_pow] using project_relator (bsRel n)
  change a⁻¹ * b ^ (n : ℤ) * a = b ^ ((n : ℤ) + 1)
  rw [show (n : ℤ) + 1 = ((n + 1 : ℕ) : ℤ) by omega, zpow_natCast, zpow_natCast]
  calc
    a⁻¹ * b ^ n * a = (a⁻¹ * b ^ n * a * (b ^ (n + 1))⁻¹) * b ^ (n + 1) := by
      group
    _ = _ := by rw [h, one_mul]

private theorem shift_alpha (n : ℕ) (α β k : ℤ) :
    FixedReachable (bsRel n) (threeRel α β)
      (threeRel (α + (n : ℤ) * k) (β - ((n : ℤ) + 1) * k)) := by
  let p := project (bsRel n)
  let a := p x
  let b := p y
  let m : ℤ := n
  let N : ℤ := m + 1
  have h : a⁻¹ * b ^ m * a = b ^ N := bs_relation n
  apply fixed_of_quotient_eq
  change p (threeRel α β) = p (threeRel (α + m * k) (β - N * k))
  simp only [threeRel, map_mul, map_inv, map_zpow]
  change a⁻¹ * a⁻¹ * b ^ α * a * b ^ β = a⁻¹ * a⁻¹ * b ^ (α + m * k) * a * b ^ (β - N * k)
  symm
  calc
    a⁻¹ * a⁻¹ * b ^ (α + m * k) * a * b ^ (β - N * k) =
        a⁻¹ * a⁻¹ * b ^ α * (b ^ (m * k) * a) * b ^ (β - N * k) := by
      rw [zpow_add]
      group
    _ = a⁻¹ * a⁻¹ * b ^ α * a * (b ^ (N * k) * b ^ (β - N * k)) := by
      rw [(bs_crossings h k).1]
      group
    _ = _ := by rw [← zpow_add, show N * k + (β - N * k) = β by omega]

private theorem shift_beta (n : ℕ) (α β k : ℤ) :
    FixedReachable (bsRel n) (threeRel α β) (threeRel α (β - ((n : ℤ) + 1) * k)) := by
  let p := project (bsRel n)
  let a := p x
  let b := p y
  let m : ℤ := n
  let N : ℤ := m + 1
  have h : a⁻¹ * b ^ m * a = b ^ N := bs_relation n
  have hcomm : m * (N * k) = N * (m * k) := by ac_rfl
  have hcross : b ^ (N * (N * k)) * a⁻¹ * a⁻¹ = a⁻¹ * a⁻¹ * b ^ (m * (m * k)) := by
    rw [(bs_crossings h (N * k)).2, hcomm]
    rw [mul_assoc, (bs_crossings h (m * k)).2, mul_assoc]
  have hN : N * k = m * k + k := by dsimp [N]; rw [add_mul, one_mul]
  have hNk : N * (N * k) = N * (m * k) + N * k := by
    exact (congrArg (fun t : ℤ => N * t) hN).trans (mul_add N (m * k) k)
  have htail : N * (m * k) + β - N * (N * k) = β - N * k := by
    rw [hNk]
    omega
  apply fixed_of_quotient_conj
  refine isConj_iff.mpr ⟨b ^ (N * (N * k)), ?_⟩
  change b ^ (N * (N * k)) * p (threeRel α β) * (b ^ (N * (N * k)))⁻¹ =
    p (threeRel α (β - N * k))
  simp only [threeRel, map_mul, map_inv, map_zpow]
  change b ^ (N * (N * k)) * (a⁻¹ * a⁻¹ * b ^ α * a * b ^ β) * (b ^ (N * (N * k)))⁻¹ =
    a⁻¹ * a⁻¹ * b ^ α * a * b ^ (β - N * k)
  calc
    _ = (b ^ (N * (N * k)) * a⁻¹ * a⁻¹) * b ^ α * a * b ^ β *
        (b ^ (N * (N * k)))⁻¹ := by group
    _ = a⁻¹ * a⁻¹ * b ^ α * (b ^ (m * (m * k)) * a) * b ^ β *
        (b ^ (N * (N * k)))⁻¹ := by
      rw [hcross]
      group
    _ = a⁻¹ * a⁻¹ * b ^ α * a *
        ((b ^ (N * (m * k)) * b ^ β) * (b ^ (N * (N * k)))⁻¹) := by
      rw [(bs_crossings h (m * k)).1]
      group
    _ = _ := by rw [← zpow_add, ← zpow_sub, htail]

/-- Changes by the two moduli lift to a path keeping the Miller–Schupp relator fixed. -/
theorem fixed_residue_shift (n : ℕ) (α β i j : ℤ) :
    FixedReachable (bsRel n) (threeRel α β)
      (threeRel (α + (n : ℤ) * i) (β + ((n : ℤ) + 1) * j)) := by
  let N : ℤ := (n : ℤ) + 1
  have h := (shift_alpha n α β i).trans
    (shift_beta n (α + (n : ℤ) * i) (β - N * i) (-(i + j)))
  have hβ : β - N * i - N * (-(i + j)) = β + N * j := by
    rw [mul_neg, mul_add]
    omega
  change FixedReachable (bsRel n) (threeRel α β)
    (threeRel (α + (n : ℤ) * i) (β - N * i - N * (-(i + j)))) at h
  rwa [hβ] at h

@[simp] theorem threeRel_power (d : ℕ) : threeRel d (-(d : ℤ)) = powerRel d := by
  simp [threeRel, powerRel, zpow_neg]

/-- The short representative reduces to the repeated-height representative in the first quotient. -/
theorem repeated_height_representative (n d : ℕ) :
    FixedReachable (bsRel n) (threeRel d ((n : ℤ) + 1 - d)) (powerRel d) := by
  have h := fixed_residue_shift n d ((n : ℤ) + 1 - d) 0 (-1)
  have hβ : (n : ℤ) + 1 - d + ((n : ℤ) + 1) * (-1) = -(d : ℤ) := by
    rw [mul_neg, mul_one]
    omega
  simpa only [hβ, mul_zero, add_zero, threeRel_power] using h

/-- Theorem 4.6(i), for the actual short presentation `R(n,d,n+1-d)`. -/
theorem R_divisibility (n d : ℕ) (h : d ∣ n ∨ d ∣ n + 1) :
    AC.Reachable (R n d ((n : ℤ) + 1 - d)) (AC.standard 2) :=
  (changeSecond (repeated_height_representative n d)).trans (power_pair_AC_trivial n d h)

private def invertY : Word →* Word := FreeGroup.lift (pair x y⁻¹)

@[simp] private theorem invertY_x : invertY x = x := by simp [invertY, x]
@[simp] private theorem invertY_y : invertY y = y⁻¹ := by simp [invertY, y]

private theorem map_pair (f : Word →* Word) (r s : Word) :
    f ∘ pair r s = pair (f r) (f s) := by
  apply funext
  rw [Fin.forall_fin_two]
  exact ⟨rfl, rfl⟩

private theorem invertY_threeRel (α β : ℤ) :
    invertY (threeRel α β) = threeRel (-α) (-β) := by
  simp only [threeRel, map_mul, map_inv, map_zpow, invertY_x, invertY_y, inv_zpow']

private theorem fixed_invertY_bs (n : ℕ) (s : Word) :
    FixedReachable s (bsRel n) (invertY (bsRel n)) := by
  have h₁ := ReflTransGen.single (FixedStep.inv (r := s) (bsRel n))
  have h₂ := ReflTransGen.single
    (FixedStep.conj (r := s) (bsRel n)⁻¹ (y ^ (n + 1))⁻¹)
  have he : (y ^ (n + 1))⁻¹ * (bsRel n)⁻¹ * (y ^ (n + 1))⁻¹⁻¹ =
      invertY (bsRel n) := by
    simp only [bsRel, map_inv, map_pow, map_mul, invertY_x, invertY_y, inv_pow]
    group
  rw [he] at h₂
  exact h₁.trans h₂

/-- The corresponding `y ↦ y⁻¹` class has an ordinary AC path as well. -/
theorem R_sigma_divisibility (n d : ℕ) (h : d ∣ n ∨ d ∣ n + 1) :
    AC.Reachable (R n ((n : ℤ) - d) d) (AC.standard 2) := by
  let N : ℤ := (n : ℤ) + 1
  have h₀ := fixed_residue_shift n ((n : ℤ) - d) d (-1) (-1)
  have hi : (n : ℤ) - d + (n : ℤ) * (-1) = -(d : ℤ) := by
    rw [mul_neg, mul_one]
    omega
  have hj : (d : ℤ) + ((n : ℤ) + 1) * (-1) = -(N - d) := by
    rw [mul_neg, mul_one]
    omega
  have h₁ : AC.Reachable (R n ((n : ℤ) - d) d)
      (pair (bsRel n) (threeRel (-(d : ℤ)) (-(N - d)))) :=
    changeSecond (by simpa only [hi, hj] using h₀)
  have h₂ := changeFirst (fixed_invertY_bs n (threeRel (-(d : ℤ)) (-(N - d))))
  have h₃ : AC.Reachable (pair (invertY (bsRel n)) (threeRel (-(d : ℤ)) (-(N - d))))
      (pair x y⁻¹) := by
    simpa only [R, ← standard_pair, map_pair, invertY_threeRel, invertY_x, invertY_y] using
      map_reachable invertY (R_divisibility n d h)
  have h₄ : AC.Reachable (pair x y⁻¹) (AC.standard 2) := by
    rw [← standard_pair]
    simpa using changeSecond (ReflTransGen.single (FixedStep.inv (r := x) y⁻¹))
  exact ((h₁.trans h₂).trans h₃).trans h₄

/-- The example reaches `x^15 * y⁻¹` after normalizing its second relator. -/
theorem R_12_3_10_reduction :
    AC.Reachable (R 12 3 10) (pair (finishRel 15) (powerRel 3)) :=
  (changeSecond (repeated_height_representative 12 3)).trans
    (changeFirst (fixed_power_reduction 12 3 4 (Or.inl rfl)))

theorem R_12_3_10 : AC.Reachable (R 12 3 10) (AC.standard 2) := by
  exact R_12_3_10_reduction.trans (finish_power_pair 3 15)

/-- The second branch is exercised by a divisor of `n+1` which does not divide `n`. -/
theorem R_8_3_6 : AC.Reachable (R 8 3 6) (AC.standard 2) := by
  exact R_divisibility 8 3 (Or.inr ⟨3, rfl⟩)

end SairAC
