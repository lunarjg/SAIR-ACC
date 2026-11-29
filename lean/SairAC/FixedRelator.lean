import AC

/-!
# Moves with one relator fixed

A path on one word lifts to the official ordinary AC relation. Its orbits are
the conjugacy classes up to inversion in the quotient by the fixed relator.
-/

namespace SairAC

open Function Relation

variable {n : ℕ}

/-- One move on the recipient. The donor `r` stays fixed throughout. -/
inductive FixedStep (r : AC.Word n) : AC.Word n → AC.Word n → Prop
  | inv (u : AC.Word n) : FixedStep r u u⁻¹
  | mul (u : AC.Word n) : FixedStep r u (u * r)
  | conj (u g : AC.Word n) : FixedStep r u (g * u * g⁻¹)

abbrev FixedReachable (r : AC.Word n) := ReflTransGen (FixedStep r)

theorem FixedReachable.toAC (R : AC.Relators n) {i j : Fin n} (hij : i ≠ j)
    {v : AC.Word n} (h : FixedReachable (R j) (R i) v) :
    AC.Reachable R (update R i v) := by
  have liftStep {a b : AC.Word n} (hab : FixedStep (R j) a b) :
      AC.Step (update R i a) (update R i b) := by
    cases hab with
    | inv => simpa using AC.Step.inv (update R i a) i
    | mul =>
        simpa [update_of_ne hij.symm] using AC.Step.mulRight (update R i a) i j hij
    | conj g => simpa using AC.Step.conj (update R i a) i g
  have liftPath {a b : AC.Word n} (hab : FixedReachable (R j) a b) :
      AC.Reachable (update R i a) (update R i b) := by
    induction hab with
    | refl => exact ReflTransGen.refl
    | tail _ hab ih => exact ReflTransGen.tail ih (liftStep hab)
  simpa using liftPath h

theorem append_conj (r u g : AC.Word n) :
    FixedReachable r u (u * (g * r * g⁻¹)) := by
  have h₁ := ReflTransGen.single (FixedStep.conj (r := r) u g⁻¹)
  have h₂ := ReflTransGen.single (FixedStep.mul (r := r) (g⁻¹ * u * g⁻¹⁻¹))
  have h₃ := ReflTransGen.single (FixedStep.conj (r := r) (g⁻¹ * u * g⁻¹⁻¹ * r) g)
  have he : g * (g⁻¹ * u * g⁻¹⁻¹ * r) * g⁻¹ = u * (g * r * g⁻¹) := by
    simp [mul_assoc]
  rw [he] at h₃
  exact (h₁.trans h₂).trans h₃

private theorem append_inv {r w : AC.Word n}
    (append : ∀ u, FixedReachable r u (u * w)) (u : AC.Word n) :
    FixedReachable r u (u * w⁻¹) := by
  have h₁ := ReflTransGen.single (FixedStep.inv (r := r) u)
  have h₂ := append u⁻¹
  have h₃ := ReflTransGen.single (FixedStep.inv (r := r) (u⁻¹ * w))
  have h₄ := ReflTransGen.single (FixedStep.conj (r := r) (u⁻¹ * w)⁻¹ w)
  have he : w * (u⁻¹ * w)⁻¹ * w⁻¹ = u * w⁻¹ := by simp
  rw [he] at h₄
  exact ((h₁.trans h₂).trans h₃).trans h₄

/-- Append any element of the normal closure of the donor. -/
theorem append_normalClosure {r w : AC.Word n}
    (hw : w ∈ Subgroup.normalClosure ({r} : Set (AC.Word n))) (u : AC.Word n) :
    FixedReachable r u (u * w) := by
  revert u
  rw [Subgroup.normalClosure] at hw
  induction hw using Subgroup.closure_induction with
  | mem a ha =>
      intro u
      obtain ⟨b, hb, hc⟩ := Group.mem_conjugatesOfSet_iff.mp ha
      rw [Set.mem_singleton_iff] at hb
      subst b
      obtain ⟨g, rfl⟩ := isConj_iff.mp hc
      exact append_conj r u g
  | one =>
      intro u
      simpa using (ReflTransGen.refl : FixedReachable r u u)
  | mul a b _ _ ha hb =>
      intro u
      simpa only [mul_assoc] using (ha u).trans (hb (u * a))
  | inv _ _ ha => exact append_inv ha

/-- The quotient group with a single relator. -/
abbrev RelatorGroup (r : AC.Word n) := AC.Word n ⧸ Subgroup.normalClosure ({r} : Set (AC.Word n))

def project (r : AC.Word n) : AC.Word n →* RelatorGroup r :=
  QuotientGroup.mk' (Subgroup.normalClosure {r})

@[simp] theorem project_relator (r : AC.Word n) : project r r = 1 :=
  (QuotientGroup.eq_one_iff r).mpr (Subgroup.subset_normalClosure rfl)

theorem fixed_of_quotient_eq {r u v : AC.Word n} (h : project r u = project r v) :
    FixedReachable r u v := by
  obtain ⟨w, hw, hw_eq⟩ := (QuotientGroup.mk'_eq_mk' _).mp h
  rw [← hw_eq]
  exact append_normalClosure hw u

theorem fixed_of_quotient_conj {r u v : AC.Word n} (h : IsConj (project r u) (project r v)) :
    FixedReachable r u v := by
  obtain ⟨c, hc⟩ := isConj_iff.mp h
  obtain ⟨g, rfl⟩ := QuotientGroup.mk'_surjective (Subgroup.normalClosure {r}) c
  change project r g * project r u * (project r g)⁻¹ = project r v at hc
  exact (ReflTransGen.single (FixedStep.conj u g)).trans
    (fixed_of_quotient_eq (by simpa only [map_mul, map_inv] using hc))

theorem conj_of_inverses {G : Type*} [Group G] {a b : G} (h : IsConj a b) :
    IsConj a⁻¹ b⁻¹ := by
  obtain ⟨g, hg⟩ := isConj_iff.mp h
  exact isConj_iff.mpr ⟨g, by rw [← conj_inv, hg]⟩

/-- The fixed-relator lemma in Section 2 of the Proof Track draft. -/
theorem fixed_iff_quotient_conj {r u v : AC.Word n} :
    FixedReachable r u v ↔
      IsConj (project r u) (project r v) ∨ IsConj (project r u)⁻¹ (project r v) := by
  constructor
  · intro h
    induction h with
    | refl => exact Or.inl (IsConj.refl _)
    | @tail a _ _ step ih =>
        cases step with
        | inv =>
            rcases ih with h | h
            · exact Or.inr (by simpa using conj_of_inverses h)
            · exact Or.inl (by simpa using conj_of_inverses h)
        | mul => simpa using ih
        | conj g =>
            have hc : IsConj (project r a) (project r (g * a * g⁻¹)) :=
              isConj_iff.mpr ⟨project r g, by simp⟩
            exact ih.imp (fun hu => hu.trans hc) (fun hu => hu.trans hc)
  · rintro (h | h)
    · exact fixed_of_quotient_conj h
    · exact (ReflTransGen.single (FixedStep.inv (r := r) u)).trans
        (fixed_of_quotient_conj (by simpa using h))

/-- A substitution transports one-sided paths to paths with the substituted donor. -/
theorem FixedReachable.map (f : AC.Word n →* AC.Word n) {r u v : AC.Word n}
    (h : FixedReachable r u v) : FixedReachable (f r) (f u) (f v) := by
  induction h with
  | refl => exact ReflTransGen.refl
  | @tail a _ _ step ih =>
    apply ReflTransGen.tail ih
    cases step with
    | inv => simpa only [map_inv] using FixedStep.inv (r := f r) (f a)
    | mul => simpa only [map_mul] using FixedStep.mul (r := f r) (f a)
    | conj g => simpa only [map_mul, map_inv] using FixedStep.conj (r := f r) (f a) (f g)

/-- Applying a free-group endomorphism sends each official move to an official move. -/
theorem map_reachable (f : AC.Word n →* AC.Word n) {R S : AC.Relators n}
    (h : AC.Reachable R S) : AC.Reachable (f ∘ R) (f ∘ S) := by
  have mapStep {R S : AC.Relators n} (hs : AC.Step R S) :
      AC.Step (f ∘ R) (f ∘ S) := by
    cases hs with
    | inv i => simpa [comp_update] using AC.Step.inv (f ∘ R) i
    | mulRight i j hij =>
        simpa [comp_update] using AC.Step.mulRight (f ∘ R) i j hij
    | conj i g => simpa [comp_update] using AC.Step.conj (f ∘ R) i (f g)
  induction h with
  | refl => exact ReflTransGen.refl
  | tail _ hs ih => exact ReflTransGen.tail ih (mapStep hs)

end SairAC
