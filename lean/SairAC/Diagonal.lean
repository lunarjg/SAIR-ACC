import SairAC.RankTwo
import SairAC.Stable

/-! # The common pair for the proportional-parameter family at `b = 2` -/

namespace SairAC

open Relation

def diagonal (a b : ℕ) : AC.Relators 2 := R ((b + 1) * a) a (b * a : ℕ)

private def shortFirst (a : ℕ) : Word := x⁻¹ * y ^ a * x ^ (2 : ℕ) * (y ^ (a + 1))⁻¹

private def commonU : Word := y⁻¹ * x⁻¹ * x⁻¹
private def commonP : Word := (y ^ (2 : ℕ))⁻¹ * x⁻¹ * commonU
private def commonQ : Word := commonU ^ (2 : ℕ)

/-- The common pair `(PQ, Z⁻¹QZx)`, with `Z = y^(a-1)`. -/
def commonPair (a : ℕ) : AC.Relators 2 :=
  let Z := y ^ (a - 1)
  pair (commonP * commonQ) (Z⁻¹ * commonQ * Z * x)

private theorem sigma_to_short (a : ℕ) :
    AC.Reachable (R (3 * a) (2 * a : ℕ) (a + 1 : ℕ)) (pair (shortFirst a) (powerRel (2 * a))) := by
  have h₁ : FixedReachable (bsRel (3 * a)) (threeRel (2 * a : ℕ) (a + 1 : ℕ)) (powerRel (2 * a)) := by
    have hk : ((a + 1 : ℕ) : ℤ) + (((3 * a : ℕ) : ℤ) + 1) * -1 = -((2 * a : ℕ) : ℤ) := by
      omega
    simpa only [mul_zero, add_zero, hk, threeRel_power] using
      fixed_residue_shift (3 * a) (2 * a : ℕ) (a + 1 : ℕ) 0 (-1)
  have h₂ : FixedReachable (powerRel (2 * a)) (bsRel (3 * a)) (shortFirst a) := by
    let π := project (powerRel (2 * a))
    let u := π x
    let v := π y
    have hp : v ^ (2 * a) * u * (v ^ (2 * a))⁻¹ = u ^ (2 : ℕ) := power_relation (2 * a)
    apply fixed_of_quotient_eq
    simp only [bsRel, shortFirst, map_mul, map_inv, map_pow]
    change u⁻¹ * v ^ (3 * a) * u * (v ^ (3 * a + 1))⁻¹ =
      u⁻¹ * v ^ a * u ^ (2 : ℕ) * (v ^ (a + 1))⁻¹
    calc
      _ = u⁻¹ * v ^ a * (v ^ (2 * a) * u * (v ^ (2 * a))⁻¹) * (v ^ (a + 1))⁻¹ := by
        rw [show 3 * a + 1 = (a + 1) + 2 * a by omega, show 3 * a = a + 2 * a by omega,
          pow_add v a (2 * a), pow_add v (a + 1) (2 * a)]
        group
      _ = _ := by rw [hp]
  exact (changeSecond h₁).trans (changeFirst h₂)

private theorem choose_signed_forms {r s u v : Word}
    (h₁ : IsConj r u ∨ IsConj r⁻¹ u) (h₂ : IsConj s v ∨ IsConj s⁻¹ v) :
    AC.Reachable (pair r s) (pair u v) := by
  have h {r u : Word} (d : Word) (h : IsConj r u ∨ IsConj r⁻¹ u) : FixedReachable d r u := by
    apply fixed_iff_quotient_conj.mpr
    exact h.imp ((project d).map_isConj) (fun hc => by simpa only [map_inv] using (project d).map_isConj hc)
  exact (changeFirst (h s h₁)).trans (changeSecond (h u h₂))

private theorem multiply_first (r s : Word) : AC.Reachable (pair r s) (pair (r * s) s) :=
  changeFirst (ReflTransGen.single (FixedStep.mul r))

private theorem map_pair_path (θ : Word ≃* Word) {r s u v : Word}
    (h : AC.Reachable (pair r s) (pair u v)) :
    AC.Reachable (pair (θ r) (θ s)) (pair (θ u) (θ v)) := by
  simpa only [map_pair] using map_reachable θ.toMonoidHom h

def commonBasis : Word ≃* Word := (invertBoth.trans invertX).trans invertBoth

private theorem finish_common (Z : Word) :
    AC.Reachable (pair (Z⁻¹ * commonP * Z * x⁻¹) (Z⁻¹ * commonQ * Z * x))
      (pair (commonP * commonQ) (Z⁻¹ * commonQ * Z * x)) := by
  let r := Z⁻¹ * commonP * Z * x⁻¹
  let s := Z⁻¹ * commonQ * Z * x
  apply changeFirst
  have h := append_conj s r x
  have he : r * (x * s * x⁻¹) = Z⁻¹ * (commonP * commonQ) * Z := by
    dsimp [r, s]
    group
  rw [he] at h
  have h' := ReflTransGen.single (FixedStep.conj (r := s) (Z⁻¹ * (commonP * commonQ) * Z) Z)
  exact h.trans (by simpa [mul_assoc] using h')

set_option maxHeartbeats 1200000 in
private theorem common_table (k : ℕ) :
    AC.Reachable (commonBasis.toMonoidHom ∘ pair (shortFirst (k + 1)) (powerRel (2 * (k + 1))))
      (commonPair (k + 1)) := by
  let A := y ^ (k + 1)
  let Z := y ^ k
  let C := y ^ (k + 2)
  let L₁ := x⁻¹ * x⁻¹ * A ^ (2 : ℕ) * x * (A ^ (2 : ℕ))⁻¹
  let R₁ := C * (x ^ (2 : ℕ))⁻¹ * A⁻¹ * x
  have e₁ : powerRel (2 * (k + 1)) = L₁ := by
    dsimp [powerRel, L₁, A]
    rw [← pow_mul, mul_comm (k + 1) 2]
  have e₂ : (shortFirst (k + 1))⁻¹ = R₁ := by
    dsimp [shortFirst, R₁, A, C]
    group
  have h₁ : AC.Reachable (pair (shortFirst (k + 1)) (powerRel (2 * (k + 1)))) (pair (L₁ * R₁) R₁) := by
    rw [← e₂, ← e₁]
    exact ((swapPair _ _).trans (changeSecond (ReflTransGen.single (FixedStep.inv _)))).trans
      (multiply_first _ _)

  let L₂ := x⁻¹ * x⁻¹ * Z⁻¹ * x * A ^ (2 : ℕ) * x⁻¹ * A⁻¹
  let R₂ := A * x * A⁻¹ * x⁻¹ * x⁻¹ * y
  have h₂ : AC.Reachable (pair (invertBoth (L₁ * R₁)) (invertBoth R₁)) (pair (L₂ * R₂) R₂) := by
    refine ReflTransGen.trans ?_ (multiply_first L₂ R₂)
    apply choose_signed_forms
    · right
      refine isConj_iff.mpr ⟨(x * A⁻¹)⁻¹, ?_⟩
      simp only [L₁, R₁, L₂, A, Z, C, map_mul, map_inv, map_pow, invertBoth_x, invertBoth_y, inv_pow, inv_inv]
      group
    · right
      refine isConj_iff.mpr ⟨A, ?_⟩
      simp only [R₁, R₂, A, C, map_mul, map_inv, map_pow, invertBoth_x, invertBoth_y, inv_pow, inv_inv]
      group

  let L₃ := x⁻¹ * A⁻¹ * x ^ (2 : ℕ) * C
  let R₃ := x * y * x ^ (2 : ℕ) * Z⁻¹ * x⁻¹ * A * x
  have h₃ : AC.Reachable (pair (invertX (L₂ * R₂)) (invertX R₂)) (pair (L₃ * R₃) R₃) := by
    have h : AC.Reachable (pair (invertX (L₂ * R₂)) (invertX R₂)) (pair R₃ L₃) := by
      apply choose_signed_forms
      · left
        refine isConj_iff.mpr ⟨x * y, ?_⟩
        simp only [L₂, R₂, R₃, A, Z, pow_two, map_mul, map_inv, map_pow, invertX_x, invertX_y, inv_inv]
        group
      · left
        refine isConj_iff.mpr ⟨A⁻¹, ?_⟩
        simp only [R₂, L₃, A, C, pow_two, map_mul, map_inv, map_pow, invertX_x, invertX_y, inv_inv]
        group
    exact ((h.trans (swapPair R₃ L₃)).trans (multiply_first L₃ R₃))

  have h₄ : AC.Reachable (pair (invertBoth (L₃ * R₃)) (invertBoth R₃)) (commonPair (k + 1)) := by
    have h : AC.Reachable (pair (invertBoth (L₃ * R₃)) (invertBoth R₃))
        (pair (Z⁻¹ * commonP * Z * x⁻¹) (Z⁻¹ * commonQ * Z * x)) := by
      apply choose_signed_forms
      · left
        refine isConj_iff.mpr ⟨x ^ (2 : ℕ) * A⁻¹ * x⁻¹, ?_⟩
        simp only [L₃, R₃, commonP, commonU, A, Z, C, map_mul, map_inv, map_pow,
          invertBoth_x, invertBoth_y, inv_pow, inv_inv]
        group
      · left
        refine isConj_iff.mpr ⟨A⁻¹ * x⁻¹, ?_⟩
        simp only [R₃, commonQ, commonU, A, Z, pow_two, map_mul, map_inv, map_pow,
          invertBoth_x, invertBoth_y, inv_pow, inv_inv]
        group
    exact h.trans (finish_common Z)

  rw [map_pair]
  exact (map_pair_path invertBoth ((map_pair_path invertX ((map_pair_path invertBoth h₁).trans h₂)).trans h₃)).trans h₄

/-- The three-row reduction reaches the common pair from the `y`-inverted class. -/
theorem diagonalSigma_to_common (a : ℕ) (ha : 0 < a) :
    AC.Reachable (commonBasis.toMonoidHom ∘ R (3 * a) (2 * a : ℕ) (a + 1 : ℕ)) (commonPair a) := by
  obtain ⟨k, rfl⟩ := Nat.exists_eq_succ_of_ne_zero (Nat.ne_of_gt ha)
  exact (map_reachable commonBasis.toMonoidHom (sigma_to_short (k + 1))).trans (common_table k)

private theorem sigma_to_inverted_diagonal (a : ℕ) :
    AC.Reachable (R (3 * a) (2 * a : ℕ) (a + 1 : ℕ)) (invertY ∘ diagonal a 2) := by
  have hx : ((2 * a : ℕ) : ℤ) + ((3 * a : ℕ) : ℤ) * -1 = -(a : ℤ) := by omega
  have hy : ((a + 1 : ℕ) : ℤ) + (((3 * a : ℕ) : ℤ) + 1) * -1 = -((2 * a : ℕ) : ℤ) := by omega
  have h : FixedReachable (bsRel (3 * a)) (threeRel (2 * a : ℕ) (a + 1 : ℕ))
      (threeRel (-(a : ℤ)) (-((2 * a : ℕ) : ℤ))) := by
    simpa only [hx, hy] using fixed_residue_shift (3 * a) (2 * a : ℕ) (a + 1 : ℕ) (-1) (-1)
  simpa only [diagonal, R, map_pair, invertY_threeRel] using
    (changeSecond h).trans (changeFirst (fixed_invertY_bs (3 * a) _))

/-- All `R(3a,a,2a)` in the diagonal family reach the common pair in the displayed basis. -/
theorem diagonal_to_common (a : ℕ) (ha : 0 < a) :
    AC.Reachable (invertBoth.toMonoidHom ∘ diagonal a 2) (commonPair a) := by
  have he : (invertYBasis.trans commonBasis).toMonoidHom = invertBoth.toMonoidHom := by
    apply wordHom_ext <;> simp [commonBasis]
  rw [← he]
  exact (map_reachable commonBasis.toMonoidHom (reverse_reachable (sigma_to_inverted_diagonal a))).trans
    (diagonalSigma_to_common a ha)

/-- The exact pair used for the cap-26 computation starts from `R(12,4,8)`. -/
theorem R_12_4_8_to_common :
    AC.Reachable (invertBoth.toMonoidHom ∘ R 12 4 8) (commonPair 4) :=
  diagonal_to_common 4 (by decide)

theorem commonPair_at_four : commonPair 4 =
    pair ((y ^ (2 : ℕ))⁻¹ * x⁻¹ * (y⁻¹ * (x ^ (2 : ℕ))⁻¹) ^ (3 : ℕ))
      ((y ^ (3 : ℕ))⁻¹ * (y⁻¹ * (x ^ (2 : ℕ))⁻¹) ^ (2 : ℕ) * y ^ (3 : ℕ) * x) := by
  have hu : commonU = y⁻¹ * (x ^ (2 : ℕ))⁻¹ := by unfold commonU; group
  simp only [commonPair, commonP, commonQ, hu]
  congr 1

end SairAC
