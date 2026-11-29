import SairAC.RankTwo

/-! # Torus-knot entry and the Akbulut–Kirby property on the two edges -/

namespace SairAC

def powerDifference (p q : ℕ) : Word := x ^ p * (y ^ q)⁻¹

private theorem three_relation (a b : ℕ) :
    let π := project (threeRel a b)
    π y ^ a * π x * π y ^ b = (π x) ^ (2 : ℕ) := by
  let π := project (threeRel a b)
  let u := π x
  let v := π y
  have hr : u⁻¹ * u⁻¹ * v ^ a * u * v ^ b = 1 := by
    simpa only [threeRel, zpow_natCast, map_mul, map_inv] using project_relator (threeRel a b)
  change v ^ a * u * v ^ b = u ^ (2 : ℕ)
  calc
    _ = u ^ (2 : ℕ) * (u⁻¹ * u⁻¹ * v ^ a * u * v ^ b) := by group
    _ = _ := by rw [hr, mul_one]

private theorem fixed_left_entry (n a b k : ℕ) (hn : n = a * k) :
    FixedReachable (threeRel a b) (bsRel n) ((x * (y ^ b)⁻¹) ^ k * (y ^ (n + 1))⁻¹) := by
  let π := project (threeRel a b)
  let u := π x
  let v := π y
  have ht : v ^ a * u * v ^ b = u ^ (2 : ℕ) := three_relation a b
  have hr : u⁻¹ * v ^ a * u = u * (v ^ b)⁻¹ := by
    calc
      _ = u⁻¹ * (v ^ a * u * v ^ b) * (v ^ b)⁻¹ := by group
      _ = _ := by rw [ht]; group
  apply fixed_of_quotient_eq
  simp only [bsRel, map_mul, map_inv, map_pow]
  change u⁻¹ * v ^ n * u * (v ^ (n + 1))⁻¹ = (u * (v ^ b)⁻¹) ^ k * (v ^ (n + 1))⁻¹
  have hk : u⁻¹ * v ^ n * u = (u * (v ^ b)⁻¹) ^ k := by
    calc
      _ = (u⁻¹ * v ^ a * u⁻¹⁻¹) ^ k := by rw [conj_pow, inv_inv, hn, pow_mul v a k]
      _ = _ := by rw [inv_inv, hr]
  rw [hk]

private theorem fixed_right_entry (n a b k : ℕ) (hn : n + 1 = b * k) :
    FixedReachable (threeRel a b) (bsRel n) (y ^ n * (((y ^ a)⁻¹ * x) ^ k)⁻¹) := by
  let π := project (threeRel a b)
  let u := π x
  let v := π y
  have ht : v ^ a * u * v ^ b = u ^ (2 : ℕ) := three_relation a b
  have hr : u * v ^ b * u⁻¹ = (v ^ a)⁻¹ * u := by
    calc
      _ = (v ^ a)⁻¹ * (v ^ a * u * v ^ b) * u⁻¹ := by group
      _ = _ := by rw [ht]; group
  have hk : u * v ^ (n + 1) * u⁻¹ = ((v ^ a)⁻¹ * u) ^ k := by
    rw [hn, pow_mul v b k, ← conj_pow, hr]
  apply fixed_of_quotient_conj
  refine isConj_iff.mpr ⟨u, ?_⟩
  simp only [bsRel, map_mul, map_inv, map_pow]
  change u * (u⁻¹ * v ^ n * u * (v ^ (n + 1))⁻¹) * u⁻¹ = v ^ n * (((v ^ a)⁻¹ * u) ^ k)⁻¹
  calc
    _ = v ^ n * (u * v ^ (n + 1) * u⁻¹)⁻¹ := by group
    _ = _ := by rw [hk]

def leftTorusBasis (b : ℕ) : Word ≃* Word :=
  basisChange (substitute (x * y ^ b) y) (substitute (x * (y ^ b)⁻¹) y)
    (by simp [mul_assoc]) (by simp) (by simp [mul_assoc]) (by simp)

@[simp] theorem leftTorusBasis_x (b : ℕ) : leftTorusBasis b x = x * y ^ b := substitute_x _ _
@[simp] theorem leftTorusBasis_y (b : ℕ) : leftTorusBasis b y = y := substitute_y (x * y ^ b) y

def rightTorusBasis (a : ℕ) : Word ≃* Word :=
  basisChange (substitute (x ^ a * y) x) (substitute y ((y ^ a)⁻¹ * x))
    (by simp) (by simp) (by simp) (by simp)

@[simp] theorem rightTorusBasis_x (a : ℕ) : rightTorusBasis a x = x ^ a * y := substitute_x _ _
@[simp] theorem rightTorusBasis_y (a : ℕ) : rightTorusBasis a y = x := substitute_y (x ^ a * y) x

/-- The first torus-knot entry, in the basis `(x*y⁻ᵇ, y)` of the manuscript. -/
theorem torus_entry_left (n a b k : ℕ) (hn : n = a * k) :
    FixedReachable (leftTorusBasis b (threeRel a b)) (leftTorusBasis b (bsRel n))
      (powerDifference k (n + 1)) := by
  simpa [powerDifference, mul_assoc] using
    (fixed_left_entry n a b k hn).map (leftTorusBasis b).toMonoidHom

/-- The second torus-knot entry, in the basis `(y, y⁻ᵃ*x)` of the manuscript. -/
theorem torus_entry_right (n a b k : ℕ) (hn : n + 1 = b * k) :
    FixedReachable (rightTorusBasis a (threeRel a b)) (rightTorusBasis a (bsRel n))
      (powerDifference n k) := by
  simpa [powerDifference] using (fixed_right_entry n a b k hn).map (rightTorusBasis a).toMonoidHom

/-- The cyclic form of the companion relator in the first torus-knot entry. -/
def leftTorusRel (a b : ℕ) : Word := x⁻¹ * (y ^ b)⁻¹ * x⁻¹ * y ^ a * x * y ^ b

/-- The cyclic form of the companion relator in the second torus-knot entry. -/
def rightTorusRel (a b : ℕ) : Word := x ^ a * y * x ^ b * y⁻¹ * (x ^ a)⁻¹ * y⁻¹

theorem torus_entry_left_pair (n a b k : ℕ) (hn : n = a * k) :
    AC.Reachable ((leftTorusBasis b).toMonoidHom ∘ R n a b)
      (pair (powerDifference k (n + 1)) (leftTorusRel a b)) := by
  have h := changeFirst (torus_entry_left n a b k hn)
  have hc : IsConj (leftTorusBasis b (threeRel a b)) (leftTorusRel a b) := by
    refine isConj_iff.mpr ⟨y ^ b, ?_⟩
    simp only [threeRel, zpow_natCast, leftTorusRel, map_mul, map_inv, map_pow, leftTorusBasis_x, leftTorusBasis_y]
    group
  rw [R, map_pair]
  exact h.trans (changeSecond (fixed_of_quotient_conj ((project _).map_isConj hc)))

theorem torus_entry_right_pair (n a b k : ℕ) (hn : n + 1 = b * k) :
    AC.Reachable ((rightTorusBasis a).toMonoidHom ∘ R n a b)
      (pair (powerDifference n k) (rightTorusRel a b)) := by
  have h := changeFirst (torus_entry_right n a b k hn)
  have hc : IsConj (rightTorusBasis a (threeRel a b)) (rightTorusRel a b) := by
    refine isConj_iff.mpr ⟨x ^ a * y * x ^ b, ?_⟩
    simp only [threeRel, zpow_natCast, rightTorusRel, map_mul, map_inv, map_pow, rightTorusBasis_x, rightTorusBasis_y]
    group
  rw [R, map_pair]
  exact h.trans (changeSecond (fixed_of_quotient_conj ((project _).map_isConj hc)))

/-- The uniform basis condition in the manuscript. `fixed_iff_quotient_conj` identifies
the path here with conjugacy up to inversion in the quotient by the second relator. -/
def AkbulutKirbyProperty (a b : ℕ) : Prop :=
  0 < a ∧ 0 < b ∧ ∃ (θ : Word ≃* Word) (n₀ : ℕ), a + 1 ≤ n₀ ∧ b ≤ n₀ ∧
    ∀ n ≥ n₀, FixedReachable (θ (threeRel a b)) (θ (bsRel n)) (powerDifference n (n + 1))

theorem akbulutKirby_left (b : ℕ) (hb : 0 < b) : AkbulutKirbyProperty 1 b := by
  refine ⟨by decide, hb, leftTorusBasis b, max 2 b, le_max_left .., le_max_right .., ?_⟩
  intro n _
  exact torus_entry_left n 1 b n (one_mul n).symm

theorem akbulutKirby_right (a : ℕ) (ha : 0 < a) : AkbulutKirbyProperty a 1 := by
  refine ⟨ha, by decide, rightTorusBasis a, max (a + 1) 1, le_max_left .., le_max_right .., ?_⟩
  intro n _
  exact torus_entry_right n a 1 (n + 1) (one_mul (n + 1)).symm

/-- This property holds along both edges of the positive residue pairs. -/
theorem akbulutKirby_edges (a b : ℕ) (ha : 0 < a) (hb : 0 < b) (h : a = 1 ∨ b = 1) :
    AkbulutKirbyProperty a b := by
  rcases h with rfl | rfl
  · exact akbulutKirby_left b hb
  · exact akbulutKirby_right a ha

end SairAC
