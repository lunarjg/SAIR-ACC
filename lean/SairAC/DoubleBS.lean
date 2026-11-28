import SairAC.RankTwo

/-! # Triviality of the group in the two Baumslag–Solitar relator proposition -/

namespace SairAC

private theorem conjugate_power {G : Type*} [Group G] {u v : G} {m n : ℕ}
    (h : u⁻¹ * v ^ m * u = v ^ n) (k : ℕ) :
    u⁻¹ * v ^ (m * k) * u = v ^ (n * k) := by
  calc
    _ = (u⁻¹ * v ^ m * u⁻¹⁻¹) ^ k := by rw [conj_pow, inv_inv, pow_mul v m k]
    _ = _ := by rw [inv_inv, h, pow_mul v n k]

private theorem conjugate_power_iterate {G : Type*} [Group G] {u v : G} {n : ℕ}
    (h : u⁻¹ * v ^ n * u = v ^ (n + 1)) (k : ℕ) :
    (u ^ k)⁻¹ * v ^ (n ^ k) * u ^ k = v ^ ((n + 1) ^ k) := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [pow_succ u k, pow_succ n k, pow_succ (n + 1) k]
    calc
      _ = u⁻¹ * ((u ^ k)⁻¹ * v ^ (n ^ k * n) * u ^ k) * u := by group
      _ = u⁻¹ * v ^ ((n + 1) ^ k * n) * u := by rw [conjugate_power ih n]
      _ = _ := by
        rw [mul_comm ((n + 1) ^ k) n, conjugate_power h ((n + 1) ^ k), mul_comm (n + 1)]

private theorem eq_one_of_successor_power {G : Type*} [Group G] {u v : G} {n : ℕ}
    (h : u⁻¹ * v ^ n * u = v ^ (n + 1)) (k : ℕ) (hk : v ^ ((n + 1) ^ k) = 1) :
    v = 1 := by
  induction k with
  | zero => simpa using hk
  | succ k ih =>
    apply ih
    have hc := conjugate_power h ((n + 1) ^ k)
    rw [← pow_succ' (n + 1) k, hk] at hc
    have hn : v ^ (n * (n + 1) ^ k) = 1 := by
      calc
        _ = u * (u⁻¹ * v ^ (n * (n + 1) ^ k) * u) * u⁻¹ := by group
        _ = 1 := by rw [hc]; simp
    calc
      _ = v ^ ((n + 1) ^ (k + 1)) * (v ^ (n * (n + 1) ^ k))⁻¹ := by
        rw [pow_succ' (n + 1) k, add_mul, one_mul, pow_add]
        group
      _ = 1 := by rw [hk, hn]; simp

/-- Both generators vanish under the two adjacent-power conjugation relations. -/
theorem trivial_of_doubleBS {G : Type*} [Group G] {u v : G} {n p : ℕ}
    (h₁ : u⁻¹ * v ^ n * u = v ^ (n + 1))
    (h₂ : v * u ^ p * v⁻¹ = u ^ (p + 1)) : u = 1 ∧ v = 1 := by
  have hp := conjugate_power_iterate h₁ p
  have hnext := conjugate_power_iterate h₁ (p + 1)
  have he : v ^ ((n + 1) ^ (p + 1)) = v ^ ((n + 1) ^ p * n) := by
    calc
      _ = (u ^ (p + 1))⁻¹ * v ^ (n ^ (p + 1)) * u ^ (p + 1) := hnext.symm
      _ = v * ((u ^ p)⁻¹ * v ^ (n ^ (p + 1)) * u ^ p) * v⁻¹ := by
        rw [← h₂]
        group
      _ = v * v ^ ((n + 1) ^ p * n) * v⁻¹ := by
        rw [pow_succ n p, conjugate_power hp n]
      _ = _ := by group
  have hk : v ^ ((n + 1) ^ p) = 1 := by
    calc
      _ = v ^ ((n + 1) ^ (p + 1)) * (v ^ ((n + 1) ^ p * n))⁻¹ := by
        rw [pow_succ (n + 1) p, mul_add, mul_one, pow_add]
        group
      _ = 1 := by rw [he, mul_inv_cancel]
  have hv := eq_one_of_successor_power h₁ p hk
  have hu : u ^ p = u ^ (p + 1) := by simpa only [hv, one_mul, inv_one, mul_one] using h₂
  rw [pow_succ] at hu
  exact ⟨mul_left_cancel (hu.symm.trans (mul_one _).symm), hv⟩

/-- The pair of the two Baumslag–Solitar relators in the manuscript. -/
def doubleBSPair (n p : ℕ) : AC.Relators 2 :=
  pair (bsRel n) ((x ^ (p + 1))⁻¹ * y * x ^ p * y⁻¹)

/-- The Miller–Schupp word in Claude's revision and its zero `x`-exponent sum. -/
theorem doubleBS_millerSchupp (n p : ℕ) :
    ∃ w : Word, (exponentSum 1 0 w).toAdd = 0 ∧ doubleBSPair n p = pair (bsRel n) (x⁻¹ * w) := by
  refine ⟨(x ^ p)⁻¹ * y * x ^ p * y⁻¹, ?_, ?_⟩
  · simp [map_mul, map_inv, map_pow, ← ofAdd_nsmul]
  · unfold doubleBSPair
    congr 1
    rw [pow_succ x p]
    group

/-- The pair presents the trivial group, as asserted in Claude's revision. -/
theorem doubleBS_presentsTrivialGroup (n p : ℕ) : AC.PresentsTrivialGroup (doubleBSPair n p) := by
  let rels := Set.range (doubleBSPair n p)
  let π := PresentedGroup.mk rels
  let u := π x
  let v := π y
  have h₁ : u⁻¹ * v ^ n * u * (v ^ (n + 1))⁻¹ = 1 := by
    have h := PresentedGroup.one_of_mem (rels := rels) ⟨0, rfl⟩
    change π (bsRel n) = 1 at h
    simpa only [bsRel, map_mul, map_inv, map_pow] using h
  have h₂ : (u ^ (p + 1))⁻¹ * v * u ^ p * v⁻¹ = 1 := by
    have h := PresentedGroup.one_of_mem (rels := rels) ⟨1, rfl⟩
    change π ((x ^ (p + 1))⁻¹ * y * x ^ p * y⁻¹) = 1 at h
    simpa only [map_mul, map_inv, map_pow] using h
  have h₁' := eq_of_mul_inv_eq_one h₁
  have h₂' : v * u ^ p * v⁻¹ = u ^ (p + 1) := by
    symm
    apply eq_of_inv_mul_eq_one
    simpa only [mul_assoc] using h₂
  obtain ⟨hu, hv⟩ := trivial_of_doubleBS h₁' h₂'
  have hgen : ∀ i : Fin 2, (PresentedGroup.of i : PresentedGroup rels) ∈ (⊥ : Subgroup _) := by
    rw [Fin.forall_fin_two]
    exact ⟨Subgroup.mem_bot.mpr hu, Subgroup.mem_bot.mpr hv⟩
  refine ⟨fun a b => ?_⟩
  have ha := Subgroup.mem_bot.mp (PresentedGroup.generated_by rels ⊥ hgen a)
  have hb := Subgroup.mem_bot.mp (PresentedGroup.generated_by rels ⊥ hgen b)
  exact ha.trans hb.symm

end SairAC
