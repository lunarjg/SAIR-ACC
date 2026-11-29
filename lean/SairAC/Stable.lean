import SairAC.FixedRelator

/-! # Stable Andrews–Curtis equivalence with the official moves -/

namespace SairAC

open Function Relation

private theorem reverse_step {n : ℕ} {R S : AC.Relators n} (h : AC.Step R S) : AC.Reachable S R := by
  cases h with
  | inv i =>
    apply ReflTransGen.single
    simpa using AC.Step.inv (update R i (R i)⁻¹) i
  | mulRight i j hij =>
    let T := update R i (R i * R j)
    have hd : (R j)⁻¹ ∈ Subgroup.normalClosure ({R j} : Set (AC.Word n)) :=
      Subgroup.inv_mem _ (Subgroup.subset_normalClosure rfl)
    have h' : FixedReachable (T j) (T i) (R i) := by
      simpa [T, update_of_ne hij.symm] using append_normalClosure hd (R i * R j)
    simpa [T] using h'.toAC T hij
  | conj i w =>
    apply ReflTransGen.single
    simpa [← mul_assoc] using AC.Step.conj (update R i (w * R i * w⁻¹)) i w⁻¹

theorem reverse_reachable {n : ℕ} {R S : AC.Relators n} (h : AC.Reachable R S) :
    AC.Reachable S R := by
  induction h with
  | refl => exact ReflTransGen.refl
  | tail _ hs ih => exact (reverse_step hs).trans ih

private theorem reverse_stable_step {P Q : AC.Presentation} (h : AC.StableStep P Q) :
    AC.StableReachable Q P := by
  cases h with
  | ac h => exact (reverse_step h).stable
  | stabilize R g i => exact ReflTransGen.single (AC.StableStep.destabilize R g i)
  | destabilize R g i => exact ReflTransGen.single (AC.StableStep.stabilize R g i)

theorem reverse_stable {P Q : AC.Presentation} (h : AC.StableReachable P Q) :
    AC.StableReachable Q P := by
  induction h with
  | refl => exact ReflTransGen.refl
  | tail _ hs ih => exact (reverse_stable_step hs).trans ih

/-- Finite paths of ordinary moves, isolated insertions, and their reverses give an equivalence. -/
theorem stable_equivalence : Equivalence AC.StableReachable where
  refl _ := ReflTransGen.refl
  symm := reverse_stable
  trans := ReflTransGen.trans

end SairAC
