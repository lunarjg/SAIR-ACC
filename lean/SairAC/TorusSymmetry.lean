import SairAC.TorusEntry

/-! # Transporting the torus-knot test through the two orientation changes -/

namespace SairAC

/-- A word is primitive when it is the image of a free generator in some free basis. -/
def IsPrimitive (w : Word) : Prop := ∃ θ : Word ≃* Word, θ x = w

theorem IsPrimitive.map {u : Word} (h : IsPrimitive u) (θ : Word ≃* Word) :
    IsPrimitive (θ u) := by
  obtain ⟨φ, rfl⟩ := h
  exact ⟨φ.trans θ, rfl⟩

theorem IsPrimitive.inv {u : Word} (h : IsPrimitive u) : IsPrimitive u⁻¹ := by
  obtain ⟨φ, rfl⟩ := h
  exact ⟨invertX.trans φ, by simp⟩

/-- This uses oriented conjugacy so the sign of the degree is retained. -/
def HasPrimitiveConjugate (r w : Word) : Prop :=
  ∃ u : Word, IsPrimitive u ∧ IsConj (project r w) (project r u)

theorem primitive_conjugate_iff_fixed {r w : Word} :
    HasPrimitiveConjugate r w ↔ ∃ u : Word, IsPrimitive u ∧ FixedReachable r w u := by
  constructor
  · rintro ⟨u, hu, h⟩
    exact ⟨u, hu, fixed_of_quotient_conj h⟩
  · rintro ⟨u, hu, h⟩
    rcases fixed_iff_quotient_conj.mp h with h | h
    · exact ⟨u, hu, h⟩
    · exact ⟨u⁻¹, hu.inv, by simpa using conj_of_inverses h⟩

private theorem inverse_primitive_conjugate {r w : Word} (h : HasPrimitiveConjugate r w) :
    HasPrimitiveConjugate r w⁻¹ := by
  obtain ⟨u, hu, h⟩ := h
  exact ⟨u⁻¹, hu.inv, by simpa only [map_inv] using conj_of_inverses h⟩

/-- A primitive candidate for the inverse word gives its inverse as a candidate for the word. -/
theorem primitive_conjugate_inv_iff (r w : Word) :
    HasPrimitiveConjugate r w⁻¹ ↔ HasPrimitiveConjugate r w :=
  ⟨fun h => by simpa only [inv_inv] using inverse_primitive_conjugate h, inverse_primitive_conjugate⟩

theorem swap_powerDifference (p q : ℕ) :
    swapXY (powerDifference p q) = (powerDifference q p)⁻¹ := by
  simp [powerDifference, mul_inv_rev]

private def swapTorus (p q : ℕ) :
    RelatorGroup (powerDifference p q) →* RelatorGroup (powerDifference q p) :=
  QuotientGroup.lift _ ((project (powerDifference q p)).comp swapXY.toMonoidHom) (by
    apply Subgroup.normalClosure_le_normal
    intro w hw
    obtain rfl := Set.mem_singleton_iff.mp hw
    change project (powerDifference q p) (swapXY (powerDifference p q)) = 1
    rw [swap_powerDifference, map_inv, project_relator, inv_one])

private theorem swapTorus_project (p q : ℕ) (w : Word) :
    swapTorus p q (project (powerDifference p q) w) = project (powerDifference q p) (swapXY w) := rfl

private theorem swap_primitive_conjugate {p q : ℕ} {w : Word}
    (h : HasPrimitiveConjugate (powerDifference p q) w) :
    HasPrimitiveConjugate (powerDifference q p) (swapXY w) := by
  obtain ⟨u, hu, h⟩ := h
  exact ⟨swapXY u, hu.map swapXY, by simpa only [swapTorus_project] using (swapTorus p q).map_isConj h⟩

/-- Swapping generators exchanges the two exponents and preserves the primitive-target test. -/
theorem torus_primitive_swap_iff (p q : ℕ) (w : Word) :
    HasPrimitiveConjugate (powerDifference q p) (swapXY w) ↔
      HasPrimitiveConjugate (powerDifference p q) w :=
  ⟨fun h => by simpa only [swapXY_involutive w] using swap_primitive_conjugate h, swap_primitive_conjugate⟩

/-- The degree homomorphism of the torus-knot group, evaluated on free words. -/
def torusDegree (p q : ℕ) : Word →* Multiplicative ℤ :=
  exponentSum q p

@[simp] theorem torusDegree_x (p q : ℕ) : torusDegree p q x = Multiplicative.ofAdd (q : ℤ) := by
  exact exponentSum_x q p

@[simp] theorem torusDegree_y (p q : ℕ) : torusDegree p q y = Multiplicative.ofAdd (p : ℤ) := by
  exact exponentSum_y q p

theorem torusDegree_relator (p q : ℕ) : torusDegree p q (powerDifference p q) = 1 := by
  apply Multiplicative.toAdd.injective
  simp only [powerDifference, map_mul, map_pow, map_inv, torusDegree_x, torusDegree_y,
    toAdd_mul, toAdd_inv, toAdd_pow, Int.nsmul_eq_mul]
  change (p : ℤ) * q + -((q : ℤ) * p) = 0
  rw [mul_comm (p : ℤ) (q : ℤ), add_neg_cancel]

theorem torusDegree_swap (p q : ℕ) (w : Word) : torusDegree q p (swapXY w) = torusDegree p q w :=
  DFunLike.congr_fun (wordHom_ext (f := (torusDegree q p).comp swapXY.toMonoidHom)
    (g := torusDegree p q) (by simp) (by simp)) w

theorem torusDegree_inv (p q : ℕ) (w : Word) :
    (torusDegree p q w⁻¹).toAdd = -(torusDegree p q w).toAdd := by
  rw [map_inv, toAdd_inv]

theorem torus_left_degree (n a b k : ℕ) (hn : n = a * k) :
    (torusDegree k (n + 1) (leftTorusRel a b)).toAdd = -1 := by
  simp only [leftTorusRel, map_mul, map_inv, map_pow, torusDegree_x, torusDegree_y,
    toAdd_mul, toAdd_inv, toAdd_pow, Int.nsmul_eq_mul, Nat.cast_succ]
  change -((n : ℤ) + 1) + -((b : ℤ) * k) + -((n : ℤ) + 1) + (a : ℤ) * k +
    ((n : ℤ) + 1) + (b : ℤ) * k = -1
  rw [hn, Nat.cast_mul]
  ring

theorem torus_right_degree (n a b k : ℕ) (hn : n + 1 = b * k) :
    (torusDegree n k (rightTorusRel a b)).toAdd = 1 := by
  simp only [rightTorusRel, map_mul, map_inv, map_pow, torusDegree_x, torusDegree_y,
    toAdd_mul, toAdd_inv, toAdd_pow, Int.nsmul_eq_mul]
  change (a : ℤ) * k + n + (b : ℤ) * k + -(n : ℤ) + -((a : ℤ) * k) + -(n : ℤ) = 1
  have h : (b : ℤ) * k = (n : ℤ) + 1 := by exact_mod_cast hn.symm
  rw [h]
  ring

/-- The two orientation changes turn the degree `-1` input into a degree `1` input for the
reversed power relation, preserving existence of a primitive target. -/
theorem torus_reorient_negative {p q : ℕ} {w : Word}
    (h : (torusDegree p q w).toAdd = -1) :
    (torusDegree q p (swapXY w⁻¹)).toAdd = 1 ∧
      (HasPrimitiveConjugate (powerDifference q p) (swapXY w⁻¹) ↔
        HasPrimitiveConjugate (powerDifference p q) w) := by
  refine ⟨?_, (torus_primitive_swap_iff p q w⁻¹).trans (primitive_conjugate_inv_iff _ w)⟩
  rw [torusDegree_swap, torusDegree_inv, h, neg_neg]

end SairAC
